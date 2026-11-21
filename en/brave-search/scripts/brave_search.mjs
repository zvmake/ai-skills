#!/usr/bin/env node
/**
 * CLI for Brave Search API: web, news, images, videos, llm-context.
 * Zero-dependency script for Node.js 18+ (ESM, standard library only).
 * Exact counterpart to scripts/brave_search.py — used when Python is missing
 * or the Python script fails to run (incompatible interpreter version, ssl error, etc.).
 *
 * The API key must be passed via the BRAVE_API_KEY environment variable
 * (aliases BRAVE_SEARCH_API and BRAVE_KEY_API are also supported).
 * This script never stores the key or writes it to files.
 *
 * Examples:
 *   node brave_search.mjs --type web --query "python asyncio" --count 5
 *   node brave_search.mjs --type news --query "ai agents" --count 5 --freshness pd --country US --search-lang en --ui-lang en-US
 *   node brave_search.mjs --type images --query "lake baikal" --count 3
 *   node brave_search.mjs --type videos --query "lake baikal" --count 2
 *   node brave_search.mjs --type llm-context --query "what is asyncio" --tokens 4096 --json
 */

import https from 'node:https';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import zlib from 'node:zlib';

const BASE_URL = 'https://api.search.brave.com/res/v1';
const API_KEY_ENV = 'BRAVE_API_KEY';
const API_KEY_ENVS = ['BRAVE_API_KEY', 'BRAVE_SEARCH_API', 'BRAVE_KEY_API'];
const TIMEOUT_MS = 30_000;
const UA = 'brave-search-skill/1.1';

const ENDPOINTS = {
  web: 'web/search',
  news: 'news/search',
  images: 'images/search',
  videos: 'videos/search',
  'llm-context': 'llm/context',
};

const LIMITS = {
  web: { count: [1, 20], offset: [0, 9] },
  news: { count: [1, 100], offset: [0, 9] },
  images: { count: [1, 200] },
  videos: { count: [1, 100], offset: [0, 9] },
  'llm-context': { count: [1, 50], tokens: [1024, 32768] },
};

const SAFESEARCH_CHOICES = new Set(['off', 'moderate', 'strict']);

const HTML_ENTITIES = {
  amp: '&',
  lt: '<',
  gt: '>',
  quot: '"',
  apos: "'",
  '#39': "'",
  nbsp: ' ',
  mdash: '—',
  ndash: '–',
  laquo: '«',
  raquo: '»',
  hellip: '…',
  copy: '©',
  reg: '®',
};

function die(message, code = 1) {
  process.stderr.write(`${message}\n`);
  process.exit(code);
}

function unescapeHtml(str) {
  return str.replace(/&(#x[0-9a-fA-F]+|#\d+|[a-zA-Z0-9]+);/g, (full, entity) => {
    if (entity.startsWith('#x') || entity.startsWith('#X')) {
      const cp = Number.parseInt(entity.slice(2), 16);
      return Number.isFinite(cp) && cp > 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : full;
    }
    if (entity.startsWith('#')) {
      const cp = Number.parseInt(entity.slice(1), 10);
      return Number.isFinite(cp) && cp > 0 && cp <= 0x10ffff ? String.fromCodePoint(cp) : full;
    }
    const lower = entity.toLowerCase();
    return Object.prototype.hasOwnProperty.call(HTML_ENTITIES, lower) ? HTML_ENTITIES[lower] : full;
  });
}

function cleanText(value) {
  if (!value) return '';
  const withoutTags = String(value).replace(/<[^>]+>/g, '');
  return unescapeHtml(withoutTags).replace(/\s+/g, ' ').trim();
}

function truncate(value, limit) {
  const cleaned = cleanText(value);
  if (cleaned.length <= limit) return cleaned;
  return `${cleaned.slice(0, limit - 3).trimEnd()}...`;
}

function whenText(item) {
  const pageAge = String(item?.page_age || '').trim();
  const age = String(item?.age || '').trim();
  if (pageAge) {
    let stamp = pageAge.replace('T', ' ');
    if (stamp.length > 16) stamp = stamp.slice(0, 16);
    let result = `Date: ${stamp}`;
    if (age) result += ` · ${age}`;
    return result;
  }
  return age ? `Age: ${age}` : '';
}

function printHelp() {
  const help = [
    `Search via Brave Search API. Key is read from ${API_KEY_ENV} (aliases: BRAVE_SEARCH_API, BRAVE_KEY_API).`,
    '',
    'Usage:',
    '  node brave_search.mjs -q "<query>" [options]',
    '',
    'Options:',
    '  -t, --type <type>           Search type: web (default), news, images, videos, llm-context',
    '  -q, --query <string>        Search query (required)',
    '  -n, --count <number>        Number of results (web <= 20, news <= 100, images <= 200, videos <= 100, llm-context <= 50)',
    '  -o, --offset <number>       Pagination offset (0-9, web/news/videos)',
    '      --country <code>        Country code (e.g., US, DE, RU)',
    '      --search-lang <code>    Content language (e.g., en, de, ru)',
    '      --ui-lang <code>        UI language (e.g., en-US, de-DE, ru-RU)',
    '      --freshness <period>    Freshness: pd, pw, pm, py, or YYYY-MM-DDtoYYYY-MM-DD',
    '      --safesearch <mode>     Content filter: off, moderate, strict',
    '      --extra-snippets        Extra snippets (web/news)',
    '      --result-filter <csv>   Comma-separated result sections (web), e.g.: web,news',
    '      --tokens <number>       Maximum context tokens (llm-context, 1024-32768)',
    '  -j, --json                  Print raw API JSON response',
    '  -h, --help                  Show this help message',
  ].join('\n');
  process.stdout.write(`${help}\n`);
}

function parseStrictInt(raw, flagName) {
  if (!/^-?\d+$/.test(String(raw).trim())) {
    die(`Option ${flagName} requires an integer, got: ${raw}`, 2);
  }
  return Number.parseInt(String(raw).trim(), 10);
}

function parseArgs(argv) {
  const args = {
    type: 'web',
    query: null,
    count: null,
    offset: null,
    country: null,
    searchLang: null,
    uiLang: null,
    freshness: null,
    safesearch: null,
    extraSnippets: false,
    resultFilter: null,
    tokens: null,
    json: false,
  };

  for (let i = 0; i < argv.length; i += 1) {
    const token = argv[i];
    if (token === '-h' || token === '--help') {
      printHelp();
      process.exit(0);
    }

    let flag = token;
    let inlineVal = undefined;
    const eqIdx = token.indexOf('=');
    if (token.startsWith('-') && eqIdx > 0) {
      flag = token.slice(0, eqIdx);
      inlineVal = token.slice(eqIdx + 1);
    }

    const nextVal = () => {
      if (inlineVal !== undefined) return inlineVal;
      if (i + 1 >= argv.length) {
        die(`Missing value for option ${flag}.`, 2);
      }
      i += 1;
      return argv[i];
    };

    switch (flag) {
      case '-t':
      case '--type':
        args.type = nextVal();
        break;
      case '-q':
      case '--query':
        args.query = nextVal();
        break;
      case '-n':
      case '--count':
        args.count = parseStrictInt(nextVal(), flag);
        break;
      case '-o':
      case '--offset':
        args.offset = parseStrictInt(nextVal(), flag);
        break;
      case '--country':
        args.country = nextVal();
        break;
      case '--search-lang':
        args.searchLang = nextVal();
        break;
      case '--ui-lang':
        args.uiLang = nextVal();
        break;
      case '--freshness':
        args.freshness = nextVal();
        break;
      case '--safesearch':
        args.safesearch = nextVal();
        break;
      case '--extra-snippets':
        if (inlineVal !== undefined) die(`Flag ${flag} does not take a value.`, 2);
        args.extraSnippets = true;
        break;
      case '--result-filter':
        args.resultFilter = nextVal();
        break;
      case '--tokens':
        args.tokens = parseStrictInt(nextVal(), flag);
        break;
      case '-j':
      case '--json':
        if (inlineVal !== undefined) die(`Flag ${flag} does not take a value.`, 2);
        args.json = true;
        break;
      default:
        die(`Unknown option: ${token}. Use --help for usage.`, 2);
    }
  }

  if (!Object.prototype.hasOwnProperty.call(ENDPOINTS, args.type)) {
    die(
      `Invalid --type value: ${args.type}. Allowed: ${Object.keys(ENDPOINTS).join(', ')}.`,
      2,
    );
  }
  if (args.query === null) {
    die('Required option -q/--query is missing. Use --help for usage.', 2);
  }
  if (args.safesearch !== null && !SAFESEARCH_CHOICES.has(args.safesearch)) {
    die(
      `Invalid --safesearch value: ${args.safesearch}. Allowed: off, moderate, strict.`,
      2,
    );
  }
  return args;
}

function validateArgs(args) {
  if (args.tokens !== null && args.type !== 'llm-context') {
    die(`Option --tokens is only valid with --type llm-context, not --type ${args.type}.`);
  }
  const limits = LIMITS[args.type] || {};
  for (const [name, value] of [
    ['count', args.count],
    ['offset', args.offset],
    ['tokens', args.tokens],
  ]) {
    if (value === null || !(name in limits)) continue;
    const [low, high] = limits[name];
    if (value < low || value > high) {
      die(
        `Option --${name} for --type ${args.type}: allowed ${low} to ${high}, got ${value}.\n` +
          'No API request was made; no credits were spent.',
      );
    }
  }
}

function resolveApiKey() {
  for (const envName of API_KEY_ENVS) {
    const key = (process.env[envName] || '').trim();
    if (key) return { envName, key };
  }
  die(
    'Brave Search API key is not set.\n' +
      `Set the ${API_KEY_ENV} environment variable (BRAVE_SEARCH_API and BRAVE_KEY_API are also supported) and try again.\n` +
      `  bash:       export ${API_KEY_ENV}="<your key>"\n` +
      `  PowerShell: $env:${API_KEY_ENV}="<your key>"\n` +
      'Get a key at https://api-dashboard.search.brave.com/\n' +
      'Never hardcode the key in skill files, code, or logs.',
    2,
  );
}

function buildParams(args) {
  const params = new URLSearchParams({ q: args.query });
  if (args.count !== null) params.set('count', String(args.count));
  if (args.offset !== null) params.set('offset', String(args.offset));
  if (args.country) params.set('country', args.country);
  if (args.searchLang) params.set('search_lang', args.searchLang);
  if (args.uiLang) params.set('ui_lang', args.uiLang);
  if (args.freshness) params.set('freshness', args.freshness);
  if (args.safesearch) params.set('safesearch', args.safesearch);
  if (args.extraSnippets) params.set('extra_snippets', 'true');
  if (args.resultFilter) params.set('result_filter', args.resultFilter);
  if (args.tokens !== null) params.set('maximum_number_of_tokens', String(args.tokens));
  return params;
}

function explainHttpError(status, payload, rawBody, keyEnvName) {
  const err = payload?.error || {};
  const detail = err.detail || rawBody.subarray(0, 300).toString('utf-8');
  const code = err.code || '';
  if (code === 'SUBSCRIPTION_TOKEN_INVALID' || (status === 422 && String(detail).toLowerCase().includes('token'))) {
    die(`Error 422: invalid Brave API key. Check the value of ${keyEnvName}.`);
  }
  if (code === 'OPTION_NOT_IN_PLAN' || String(detail).includes('not included in the plan')) {
    die(`Endpoint is not included in the current Brave Search API plan (OPTION_NOT_IN_PLAN): ${detail}`);
  }
  if (code === 'VALIDATION' || status === 422) {
    let extra = '';
    const metaErrors = err?.meta?.errors;
    if (Array.isArray(metaErrors) && metaErrors.length > 0) {
      extra = ' | ' + metaErrors.map((item) => String(item?.msg ?? JSON.stringify(item))).join('; ');
    }
    die(`Error ${status}: invalid request parameters: ${detail}${extra}`);
  }
  if (status === 429) {
    die('Rate limit exceeded (HTTP 429). Wait and retry later at a lower request rate.');
  }
  if (status === 401 || status === 403) {
    die(`Error ${status}: access denied. Check your Brave Search API key and plan.`);
  }
  die(`HTTP ${status}: ${detail}`);
}

function braveRequest(endpoint, params, apiKey, keyEnvName) {
  const url = `${BASE_URL}/${endpoint}?${params.toString()}`;
  return new Promise((resolve) => {
    const req = https.get(
      url,
      {
        headers: {
          Accept: 'application/json',
          'Accept-Encoding': 'gzip',
          'X-Subscription-Token': apiKey,
          'User-Agent': UA,
        },
        timeout: TIMEOUT_MS,
      },
      (res) => {
        const chunks = [];
        res.on('data', (chunk) => chunks.push(chunk));
        res.on('end', () => {
          let body = Buffer.concat(chunks);
          const encoding = String(res.headers['content-encoding'] || '').toLowerCase();
          if (encoding.includes('gzip') && body.length > 0) {
            try {
              body = zlib.gunzipSync(body);
            } catch {
              // keep raw body if server returned an uncompressed error payload
            }
          }
          let payload = null;
          try {
            payload = JSON.parse(body.toString('utf-8'));
          } catch {
            payload = null;
          }
          const status = res.statusCode || 0;
          if (status >= 200 && status < 300 && payload !== null) {
            resolve({ status, data: payload });
            return;
          }
          if (status >= 400) {
            explainHttpError(status, payload, body, keyEnvName);
            return;
          }
          die('Invalid JSON in Brave Search API response.');
        });
      },
    );

    req.on('timeout', () => {
      req.destroy();
      die('Brave Search API request timed out (30 s). Try again later.');
    });

    req.on('error', (error) => {
      die(`Network error while calling Brave Search API: ${error.message}`);
    });
  });
}

function headerLine(args, kind) {
  return `${kind}: "${cleanText(args.query)}"`;
}

function formatWeb(data, args) {
  const results = data?.web?.results || [];
  if (!results.length) {
    return `${headerLine(args, 'Search results (web)')} — nothing found.`;
  }
  const lines = [`${headerLine(args, 'Search results (web)')} — ${results.length} items`, ''];
  results.forEach((item, idx) => {
    lines.push(`${idx + 1}. ${cleanText(item?.title)}`);
    lines.push(`   ${item?.url || ''}`);
    const description = cleanText(item?.description);
    if (description) lines.push(`   ${description}`);
    for (const rawExtra of (item?.extra_snippets || []).slice(0, 2)) {
      const extra = truncate(rawExtra, 300);
      if (extra) lines.push(`   Extra: ${extra}`);
    }
    const when = whenText(item);
    if (when) lines.push(`   ${when}`);
    lines.push('');
  });
  return lines.join('\n').trimEnd();
}

function formatNews(data, args) {
  const results = data?.results || [];
  if (!results.length) {
    return `${headerLine(args, 'News')} — nothing found.`;
  }
  const lines = [`${headerLine(args, 'News')} — ${results.length} items`, ''];
  results.forEach((item, idx) => {
    lines.push(`${idx + 1}. ${cleanText(item?.title)}`);
    lines.push(`   ${item?.url || ''}`);
    const description = cleanText(item?.description);
    if (description) lines.push(`   ${description}`);
    for (const rawExtra of (item?.extra_snippets || []).slice(0, 2)) {
      const extra = truncate(rawExtra, 300);
      if (extra) lines.push(`   Extra: ${extra}`);
    }
    const when = whenText(item);
    if (when) lines.push(`   ${when}`);
    lines.push('');
  });
  return lines.join('\n').trimEnd();
}

function formatImages(data, args) {
  const results = data?.results || [];
  if (!results.length) {
    return `${headerLine(args, 'Images')} — nothing found.`;
  }
  const lines = [`${headerLine(args, 'Images')} — ${results.length} items`, ''];
  results.forEach((item, idx) => {
    lines.push(`${idx + 1}. ${cleanText(item?.title)}`);
    lines.push(`   Page: ${item?.url || ''}`);
    const imageUrl = item?.properties?.url;
    if (imageUrl) lines.push(`   Image: ${imageUrl}`);
    if (item?.source) lines.push(`   Source: ${item.source}`);
    lines.push('');
  });
  return lines.join('\n').trimEnd();
}

function formatVideos(data, args) {
  const results = data?.results || [];
  if (!results.length) {
    return `${headerLine(args, 'Videos')} — nothing found.`;
  }
  const lines = [`${headerLine(args, 'Videos')} — ${results.length} items`, ''];
  results.forEach((item, idx) => {
    lines.push(`${idx + 1}. ${cleanText(item?.title)}`);
    lines.push(`   ${item?.url || ''}`);
    const video = item?.video || {};
    const meta = [];
    if (video.creator) meta.push(String(video.creator));
    if (video.duration) meta.push(String(video.duration));
    if (video.views !== undefined && video.views !== null) meta.push(`${video.views} views`);
    if (meta.length) lines.push(`   ${meta.join(' | ')}`);
    const when = whenText(item);
    if (when) lines.push(`   ${when}`);
    const description = truncate(item?.description, 300);
    if (description) lines.push(`   ${description}`);
    lines.push('');
  });
  return lines.join('\n').trimEnd();
}

function formatLlmContext(data, args) {
  const generic = data?.grounding?.generic || [];
  if (!generic.length) {
    return `${headerLine(args, 'Context (llm-context)')} — nothing found.`;
  }
  const lines = [`${headerLine(args, 'Context (llm-context)')} — sources: ${generic.length}`, ''];
  generic.forEach((item, idx) => {
    lines.push(`${idx + 1}. ${cleanText(item?.title)}`);
    lines.push(`   ${item?.url || ''}`);
    for (const rawSnippet of (item?.snippets || []).slice(0, 2)) {
      const snippet = truncate(rawSnippet, 300);
      if (snippet) lines.push(`   ${snippet}`);
    }
    lines.push('');
  });
  const sources = data?.sources || {};
  const entries = Object.entries(sources);
  if (entries.length) {
    lines.push('Source metadata:');
    for (const [url, meta] of entries) {
      const age = meta?.age;
      const ageNote = Array.isArray(age) && age.length >= 3 ? ` | ${age[2]}` : '';
      lines.push(`- ${meta?.hostname || url}${ageNote}`);
    }
  }
  return lines.join('\n').trimEnd();
}

const FORMATTERS = {
  web: formatWeb,
  news: formatNews,
  images: formatImages,
  videos: formatVideos,
  'llm-context': formatLlmContext,
};

async function main() {
  const args = parseArgs(process.argv.slice(2));
  validateArgs(args);
  const { envName, key } = resolveApiKey();
  const endpoint = ENDPOINTS[args.type];
  const params = buildParams(args);
  const { data } = await braveRequest(endpoint, params, key, envName);
  if (args.json) {
    process.stdout.write(`${JSON.stringify(data, null, 2)}\n`);
  } else {
    process.stdout.write(`${FORMATTERS[args.type](data, args)}\n`);
  }
}

export { FORMATTERS, cleanText, parseArgs, truncate, validateArgs, whenText };

const isDirectRun =
  process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href;

if (isDirectRun) {
  main();
}
