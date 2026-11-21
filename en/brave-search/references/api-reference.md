# Brave Search API Reference

Companion reference for the `brave-search` skill. All details have been verified against live API responses with a working key.

## Contents

- Base Information and Authentication
- Endpoints (`web/search`, `news/search`, `images/search`, `videos/search`, `llm/context`)
- API Errors
- curl Examples (fallback without Python and Node.js)
- Additional Notes

## Base Information

- Base URL: `https://api.search.brave.com/res/v1`
- Authentication: `X-Subscription-Token: <key>` header; pass the key ONLY via the `BRAVE_API_KEY` environment variable (`scripts/brave_search.py` and `scripts/brave_search.mjs` also support the `BRAVE_SEARCH_API` and `BRAVE_KEY_API` aliases; never store the key in files, code, or logs).
- Request headers: `Accept: application/json`, `Accept-Encoding: gzip` (responses are gzip-compressed; use `--compressed` in curl, and decompress based on `Content-Encoding` in Python/Node.js).
- Pricing: ~$5 per 1,000 requests, with $5 in free monthly credits (Search plan). Conserve requests.
- Verified availability on the Search plan: `web`, `news`, `images`, `videos`, `llm-context` work. `suggest/search`, `spellcheck/search`, `chat/completions` (Answers), and summarizer are unavailable (`OPTION_NOT_IN_PLAN` error or missing summary data).

## Endpoints

### web/search — General Web Search

| Parameter | Values | Notes |
|---|---|---|
| `q` | string | required |
| `count` | 1–20 (default 20) | `count=21` → 422 error |
| `offset` | 0–9 | pagination |
| `country` | `US`, `RU`, … | country code |
| `search_lang` | `en`, `ru`, … | content language |
| `ui_lang` | `en-US`, `ru-RU`, … | UI language |
| `safesearch` | `off` / `moderate` / `strict` | content filter |
| `freshness` | `pd` / `pw` / `pm` / `py` or `YYYY-MM-DDtoYYYY-MM-DD` | verified range: `2026-09-01to2026-10-08` |
| `text_decorations` | `true` / `false` | `<strong>` highlighting in descriptions |
| `spellcheck` | `true` / `false` | query spellcheck |
| `result_filter` | CSV: `web,news,videos,images,discussions,faq,infobox,locations` | sections to return |
| `extra_snippets` | `true` / `false` | extra snippets |
| `goggles` | URL/name | custom ranking |
| `units` | `metric` / `imperial` | measurement units |

Response keys: `type`, `query`, `mixed`, `web.results[]`, plus `news`, `videos`, `faq`, `infobox`, `discussions` sections (depending on query).

Fields in `web.results[]`: `title`, `url`, `description` (contains `<strong>` HTML tags), `age`, `page_age`, `language`, `profile{name,url,long_name,img}`, `meta_url`, `thumbnail`, `extra_snippets`, `subtype`, `family_friendly`.

### news/search — News

`q`, `count` 1–100 (default 20), `offset` 0–9, `country`, `search_lang`, `ui_lang`, `freshness` (`pd`…`py` or date range), `safesearch`, `spellcheck`, `extra_snippets`, `goggles`.

Response: `type`, `query`, `results[]` (top-level!): `title`, `url`, `description`, `age`, `page_age`, `meta_url`, `thumbnail`, `profile`, `extra_snippets`.

### images/search — Images

`q`, `count` 1–200 (default 50), `country`, `search_lang`, `safesearch` (`off` / `strict`, default `strict`), `spellcheck`.

Response: `results[]`: `title`, `url` (page hosting the image), `source`, `page_fetched`, `thumbnail.src`, `properties.url` (direct image URL), `properties.placeholder`, `meta_url`, `confidence`.

### videos/search — Videos

`q`, `count` 1–100 (default 20), `offset` 0–9, `country`, `search_lang`, `ui_lang`, `freshness`, `safesearch`, `spellcheck`.

Response: `results[]`: `title`, `url`, `description`, `age`, `page_age`, `video{duration,views,creator,publisher,requires_subscription,tags,author}`, `meta_url`, `thumbnail`.

### llm/context — Context for LLM/RAG

Parameters: `q`; `country`; `search_lang`; `count` (1–50, verified: 51 → 422); `freshness`; `maximum_number_of_tokens` (1024–32768); `maximum_number_of_urls` (1–50); `maximum_number_of_snippets` (1–256); `maximum_number_of_tokens_per_url` (512–8192); `maximum_number_of_snippets_per_url` (1–100); `context_threshold_mode` (`disabled`/`strict`/`lenient`/`balanced`); `goggles`; `spellcheck`; `enable_local`; `enable_source_metadata`.

Verified: `maximum_number_of_urls=3`, `maximum_number_of_snippets=5`, `maximum_number_of_tokens_per_url=1024`, `context_threshold_mode=balanced`, `maximum_number_of_tokens=1024` → HTTP 200.

Response: `grounding.generic[]` `{url, title, snippets[]}`, `grounding.map[]`, `sources` `{url: {title, hostname, age[], snippet}}` (`age` is a 3-element array; the third element is `"N days ago"`).

## Errors

Format: `{"type":"ErrorResponse","error":{"id","status","detail","meta","code"},"time"}`

Verified cases:

- 422 `VALIDATION` — e.g. `"Count should be less than or equal to 20"` (web, `count=21`); field-level details are in `meta.errors[]`
- 422 `SUBSCRIPTION_TOKEN_INVALID` — `"The provided subscription token is invalid."` (invalid API key)
- 400 `OPTION_NOT_IN_PLAN` — `"The option is not included in the plan."` (endpoint not included in current plan)
- 429 — rate limit exceeded: slow down (no more than 1 request/sec during bursts) and retry later

## curl Examples (for Environments Without Python and Node.js)

bash / zsh:

```bash
export BRAVE_API_KEY="<key>"

# web
curl -s --compressed "https://api.search.brave.com/res/v1/web/search?q=python+asyncio&count=5" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# localized news (URL-encode query via -G --data-urlencode)
curl -s --compressed -G "https://api.search.brave.com/res/v1/news/search" \
  --data-urlencode "q=AI agents" -d "count=5" -d "freshness=pd" -d "country=US" -d "search_lang=en" -d "ui_lang=en-US" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# images
curl -s --compressed -G "https://api.search.brave.com/res/v1/images/search" \
  --data-urlencode "q=Lake Baikal" -d "count=3" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# videos
curl -s --compressed -G "https://api.search.brave.com/res/v1/videos/search" \
  --data-urlencode "q=Lake Baikal" -d "count=2" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# llm-context
curl -s --compressed -G "https://api.search.brave.com/res/v1/llm/context" \
  --data-urlencode "q=what is asyncio" -d "maximum_number_of_tokens=4096" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"
```

PowerShell (important: `curl.exe` is real curl; `curl` without `.exe` is an alias for `Invoke-WebRequest` with different syntax):

```powershell
$env:BRAVE_API_KEY = "<key>"
curl.exe -s --compressed "https://api.search.brave.com/res/v1/web/search?q=test&count=5" -H "Accept: application/json" -H "X-Subscription-Token: $env:BRAVE_API_KEY"
```

## Additional Notes

- Web and news descriptions contain `<strong>` HTML tags — strip them before presenting to the user (the bundled skill scripts do this automatically).
- Web response sections can be restricted with `result_filter` to save context tokens.
- Limits are verified against live API responses (news/videos `count=101` → 422 `"less than or equal to 100"`, `offset=10` → 422 `"less than or equal to 9"`); the bundled scripts reject out-of-range values locally before sending a request, so no credits are spent.
- Localized results: pass matching `country`, `search_lang`, and `ui_lang` (e.g., `country=DE`, `search_lang=de`, `ui_lang=de-DE`) — otherwise results and UI default to English.
- Official interactive documentation: https://api-dashboard.search.brave.com/documentation
- Endpoint parameters from Brave's official repository: https://github.com/brave/brave-search-mcp-server
