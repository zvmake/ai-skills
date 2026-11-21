#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CLI for Brave Search API: web, news, images, videos, llm-context.

The API key must be passed via the BRAVE_API_KEY environment variable
(aliases BRAVE_SEARCH_API and BRAVE_KEY_API are also supported).
This script never stores the key or writes it to files.

Examples:
    python brave_search.py --type web --query "python asyncio" --count 5
    python brave_search.py --type news --query "ai agents" --count 5 --freshness pd --country US --search-lang en --ui-lang en-US
    python brave_search.py --type images --query "lake baikal" --count 3
    python brave_search.py --type videos --query "lake baikal" --count 2
    python brave_search.py --type llm-context --query "what is asyncio" --tokens 4096 --json
"""

import argparse
import gzip
import html
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://api.search.brave.com/res/v1"
API_KEY_ENV = "BRAVE_API_KEY"
API_KEY_ENVS = ("BRAVE_API_KEY", "BRAVE_SEARCH_API", "BRAVE_KEY_API")
TIMEOUT_SECONDS = 30
UA = "brave-search-skill/1.1"

ENDPOINTS = {
    "web": "web/search",
    "news": "news/search",
    "images": "images/search",
    "videos": "videos/search",
    "llm-context": "llm/context",
}

LIMITS = {
    "web": {"count": (1, 20), "offset": (0, 9)},
    "news": {"count": (1, 100), "offset": (0, 9)},
    "images": {"count": (1, 200)},
    "videos": {"count": (1, 100), "offset": (0, 9)},
    "llm-context": {"count": (1, 50), "tokens": (1024, 32768)},
}

TAG_RE = re.compile(r"<[^>]+>")


def ensure_utf8_stdout():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def clean_text(value):
    """Strips HTML tags (<strong>, etc.) and collapses extra whitespace."""
    if not value:
        return ""
    return re.sub(r"\s+", " ", html.unescape(TAG_RE.sub("", str(value)))).strip()


def truncate(value, limit):
    value = clean_text(value)
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def when_text(item):
    """Formats exact timestamp (page_age) and relative age on a single line."""
    page_age = str(item.get("page_age") or "").strip()
    age = str(item.get("age") or "").strip()
    if page_age:
        stamp = page_age.replace("T", " ")
        if len(stamp) > 16:
            stamp = stamp[:16]
        result = f"Date: {stamp}"
        if age:
            result += f" · {age}"
        return result
    return f"Age: {age}" if age else ""


def die(message, code=1):
    print(message, file=sys.stderr)
    sys.exit(code)


def read_response_body(response_or_error):
    body = response_or_error.read()
    encoding = (response_or_error.headers.get("Content-Encoding") or "").lower()
    if "gzip" in encoding and body:
        try:
            body = gzip.decompress(body)
        except Exception:
            pass
    return body


def resolve_api_key():
    for env_name in API_KEY_ENVS:
        key = os.environ.get(env_name, "").strip()
        if key:
            return env_name, key
    die(
        "Brave Search API key is not set.\n"
        f"Set the {API_KEY_ENV} environment variable (BRAVE_SEARCH_API and BRAVE_KEY_API are also supported) and try again.\n"
        "  bash:       export " + API_KEY_ENV + '="<your key>"\n'
        "  PowerShell: $env:" + API_KEY_ENV + '="<your key>"\n'
        "Get a key at https://api-dashboard.search.brave.com/\n"
        "Never hardcode the key in skill files, code, or logs.",
        code=2,
    )


def build_params(args):
    params = {"q": args.query}
    if args.count is not None:
        params["count"] = str(args.count)
    if args.offset is not None:
        params["offset"] = str(args.offset)
    if args.country:
        params["country"] = args.country
    if args.search_lang:
        params["search_lang"] = args.search_lang
    if args.ui_lang:
        params["ui_lang"] = args.ui_lang
    if args.freshness:
        params["freshness"] = args.freshness
    if args.safesearch:
        params["safesearch"] = args.safesearch
    if args.extra_snippets:
        params["extra_snippets"] = "true"
    if args.result_filter:
        params["result_filter"] = args.result_filter
    if args.tokens is not None:
        params["maximum_number_of_tokens"] = str(args.tokens)
    return params


def validate_args(args):
    if args.tokens is not None and args.type != "llm-context":
        die(f"Option --tokens is only valid with --type llm-context, not --type {args.type}.")
    limits = LIMITS.get(args.type, {})
    for name, value in (("count", args.count), ("offset", args.offset), ("tokens", args.tokens)):
        if value is None or name not in limits:
            continue
        low, high = limits[name]
        if value < low or value > high:
            die(
                f"Option --{name} for --type {args.type}: allowed {low} to {high}, got {value}.\n"
                "No API request was made; no credits were spent."
            )


def brave_request(endpoint, params, api_key, key_env_name=API_KEY_ENV):
    url = BASE_URL + "/" + endpoint + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "X-Subscription-Token": api_key,
            "User-Agent": UA,
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = read_response_body(response)
            return response.status, json.loads(body.decode("utf-8"))
    except urllib.error.HTTPError as error:
        raw = read_response_body(error)
        payload = None
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception:
            pass
        explain_http_error(error.code, payload, raw, key_env_name)
    except urllib.error.URLError as error:
        die(f"Network error while calling Brave Search API: {error.reason}")
    except (TimeoutError, socket.timeout):
        die("Brave Search API request timed out (30 s). Try again later.")


def explain_http_error(status, payload, raw_body, key_env_name=API_KEY_ENV):
    err = (payload or {}).get("error") or {}
    detail = err.get("detail") or raw_body[:300].decode("utf-8", "replace")
    code = err.get("code", "")
    if code == "SUBSCRIPTION_TOKEN_INVALID" or (status == 422 and "token" in str(detail).lower()):
        die("Error 422: invalid Brave API key. Check the value of " + key_env_name + ".")
    if code == "OPTION_NOT_IN_PLAN" or "not included in the plan" in str(detail):
        die("Endpoint is not included in the current Brave Search API plan (OPTION_NOT_IN_PLAN): " + str(detail))
    if code == "VALIDATION" or status == 422:
        extra = ""
        meta_errors = (err.get("meta") or {}).get("errors")
        if meta_errors:
            extra = " | " + "; ".join(str(item.get("msg", item)) for item in meta_errors)
        die(f"Error {status}: invalid request parameters: {detail}{extra}")
    if status == 429:
        die("Rate limit exceeded (HTTP 429). Wait and retry later at a lower request rate.")
    if status in (401, 403):
        die(f"Error {status}: access denied. Check your Brave Search API key and plan.")
    die(f"HTTP {status}: {detail}")


def header_line(args, kind):
    return f'{kind}: "{clean_text(args.query)}"'


def format_web(data, args):
    results = (data.get("web") or {}).get("results") or []
    if not results:
        return f'{header_line(args, "Search results (web)")} — nothing found.'
    lines = [f'{header_line(args, "Search results (web)")} — {len(results)} items', ""]
    for index, item in enumerate(results, 1):
        lines.append(f"{index}. {clean_text(item.get('title'))}")
        lines.append(f"   {item.get('url', '')}")
        description = clean_text(item.get("description"))
        if description:
            lines.append(f"   {description}")
        for extra in (item.get("extra_snippets") or [])[:2]:
            extra = truncate(extra, 300)
            if extra:
                lines.append(f"   Extra: {extra}")
        when = when_text(item)
        if when:
            lines.append(f"   {when}")
        lines.append("")
    return "\n".join(lines).rstrip()


def format_news(data, args):
    results = data.get("results") or []
    if not results:
        return f'{header_line(args, "News")} — nothing found.'
    lines = [f'{header_line(args, "News")} — {len(results)} items', ""]
    for index, item in enumerate(results, 1):
        lines.append(f"{index}. {clean_text(item.get('title'))}")
        lines.append(f"   {item.get('url', '')}")
        description = clean_text(item.get("description"))
        if description:
            lines.append(f"   {description}")
        for extra in (item.get("extra_snippets") or [])[:2]:
            extra = truncate(extra, 300)
            if extra:
                lines.append(f"   Extra: {extra}")
        when = when_text(item)
        if when:
            lines.append(f"   {when}")
        lines.append("")
    return "\n".join(lines).rstrip()


def format_images(data, args):
    results = data.get("results") or []
    if not results:
        return f'{header_line(args, "Images")} — nothing found.'
    lines = [f'{header_line(args, "Images")} — {len(results)} items', ""]
    for index, item in enumerate(results, 1):
        lines.append(f"{index}. {clean_text(item.get('title'))}")
        lines.append(f"   Page: {item.get('url', '')}")
        image_url = (item.get("properties") or {}).get("url")
        if image_url:
            lines.append(f"   Image: {image_url}")
        if item.get("source"):
            lines.append(f"   Source: {item['source']}")
        lines.append("")
    return "\n".join(lines).rstrip()


def format_videos(data, args):
    results = data.get("results") or []
    if not results:
        return f'{header_line(args, "Videos")} — nothing found.'
    lines = [f'{header_line(args, "Videos")} — {len(results)} items', ""]
    for index, item in enumerate(results, 1):
        lines.append(f"{index}. {clean_text(item.get('title'))}")
        lines.append(f"   {item.get('url', '')}")
        video = item.get("video") or {}
        meta = []
        if video.get("creator"):
            meta.append(str(video["creator"]))
        if video.get("duration"):
            meta.append(str(video["duration"]))
        if video.get("views") is not None:
            meta.append(f"{video['views']} views")
        if meta:
            lines.append("   " + " | ".join(meta))
        when = when_text(item)
        if when:
            lines.append(f"   {when}")
        description = truncate(item.get("description"), 300)
        if description:
            lines.append(f"   {description}")
        lines.append("")
    return "\n".join(lines).rstrip()


def format_llm_context(data, args):
    generic = (data.get("grounding") or {}).get("generic") or []
    if not generic:
        return f'{header_line(args, "Context (llm-context)")} — nothing found.'
    lines = [f'{header_line(args, "Context (llm-context)")} — sources: {len(generic)}', ""]
    for index, item in enumerate(generic, 1):
        lines.append(f"{index}. {clean_text(item.get('title'))}")
        lines.append(f"   {item.get('url', '')}")
        for snippet in (item.get("snippets") or [])[:2]:
            snippet = truncate(snippet, 300)
            if snippet:
                lines.append(f"   {snippet}")
        lines.append("")
    sources = data.get("sources") or {}
    if sources:
        lines.append("Source metadata:")
        for url, meta in sources.items():
            age = meta.get("age") or []
            age_note = f" | {age[2]}" if isinstance(age, list) and len(age) >= 3 else ""
            lines.append(f"- {meta.get('hostname') or url}{age_note}")
    return "\n".join(lines).rstrip()


FORMATTERS = {
    "web": format_web,
    "news": format_news,
    "images": format_images,
    "videos": format_videos,
    "llm-context": format_llm_context,
}


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description=(
            "Search via Brave Search API. Key is read from "
            + API_KEY_ENV
            + " (aliases: BRAVE_SEARCH_API, BRAVE_KEY_API)."
        ),
    )
    parser.add_argument("-t", "--type", choices=list(ENDPOINTS), default="web",
                        help="Search type: web (default), news, images, videos, llm-context")
    parser.add_argument("-q", "--query", required=True, help="Search query")
    parser.add_argument("-n", "--count", type=int,
                        help="Number of results (web <= 20, news <= 100, images <= 200, videos <= 100, llm-context <= 50)")
    parser.add_argument("-o", "--offset", type=int, help="Pagination offset (0-9, web/news/videos)")
    parser.add_argument("--country", help="Country code (e.g., US, DE, RU)")
    parser.add_argument("--search-lang", help="Content language (e.g., en, de, ru)")
    parser.add_argument("--ui-lang", help="UI language (e.g., en-US, de-DE, ru-RU)")
    parser.add_argument("--freshness", help="Freshness: pd, pw, pm, py, or YYYY-MM-DDtoYYYY-MM-DD")
    parser.add_argument("--safesearch", choices=["off", "moderate", "strict"], help="Content filter")
    parser.add_argument("--extra-snippets", action="store_true", help="Extra snippets (web/news)")
    parser.add_argument("--result-filter", help="Comma-separated result sections (web), e.g.: web,news")
    parser.add_argument("--tokens", type=int, help="Maximum context tokens (llm-context, 1024-32768)")
    parser.add_argument("-j", "--json", action="store_true", help="Print raw API JSON response")
    return parser.parse_args(argv)


def main(argv=None):
    ensure_utf8_stdout()
    args = parse_args(argv)
    validate_args(args)
    key_env_name, api_key = resolve_api_key()
    endpoint = ENDPOINTS[args.type]
    params = build_params(args)
    status, data = brave_request(endpoint, params, api_key, key_env_name)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(FORMATTERS[args.type](data, args))
    return 0


if __name__ == "__main__":
    sys.exit(main())
