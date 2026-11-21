#!/usr/bin/env python3
"""Generates and updates an OWASP ASVS working checklist for a given level and chapters.

Requirements source (by priority):
1. CSV of the latest stable release from https://github.com/OWASP/ASVS/tags
   (tags matching vX.Y.Z or vX.Y.Z_release; the `latest` bleeding-edge tag is ignored);
2. if downloading or parsing the CSV fails — local fallback `references/owasp-asvs.csv`
   (or a custom path passed via `--csv`).

Python 3.8+ standard library only. Cross-platform (Linux, macOS, Windows).

Checklist generation examples:
    python scripts/asvs_requirements.py --level 2 --out ./asvs-checklist-L2.md
    python scripts/asvs_requirements.py --level 1 --chapters V6-V8 --out ./asvs-L1.md
    python scripts/asvs_requirements.py --level 3 --offline --force --out ./asvs-L3.md

Batch status update example on an existing checklist (without rewriting the file by hand):
    python scripts/asvs_requirements.py --update ./asvs-checklist-L2.md \\
        --set "V6.2.1|SAST + DAST|Pass|src/auth/dto.ts:18 — minLength(12)" \\
        --set "V6.2.4|SAST|Fail|See finding [MEDIUM] Missing breached-password list check"
"""

import argparse
import csv
import datetime
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

REPO_API = "https://api.github.com/repos/OWASP/ASVS"
ALLOWED_HOSTS = {
    "api.github.com",
    "github.com",
    "objects.githubusercontent.com",
    "release-assets.githubusercontent.com",
    "raw.githubusercontent.com",
}
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)(?:[_-]release)?$", re.IGNORECASE)
CHAPTER_TOKEN_RE = re.compile(r"^[vV]?(\d+)(?:\s*[-–—]\s*[vV]?(\d+))?$")
CODE_TOKEN_RE = re.compile(r"'([A-Za-z0-9_./:\\-]+_[A-Za-z0-9_./:\\-]*)'")
REQUIRED_COLUMNS = {
    "chapter_id",
    "chapter_name",
    "section_id",
    "section_name",
    "req_id",
    "req_description",
    "L",
}
VALID_STATUSES = {"—", "Pass", "Fail", "N/A", "Not verified"}
SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLED_CSV = os.path.join(SKILL_DIR, "references", "owasp-asvs.csv")
TIMEOUT = 20
MAX_BYTES = 10 * 1024 * 1024


def configure_stdio():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def validate_github_url(url):
    parsed = urllib.parse.urlparse(url)
    host = (parsed.hostname or "").lower()
    if parsed.scheme != "https" or host not in ALLOWED_HOSTS:
        raise ValueError(f"disallowed URL (only https on GitHub domains is permitted): {url}")


class SafeGitHubRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_github_url(newurl)
        new_req = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new_req is not None and urllib.parse.urlparse(newurl).hostname != "api.github.com":
            new_req.headers.pop("Authorization", None)
            new_req.unredirected_hdrs.pop("Authorization", None)
        return new_req


def http_get(url, accept="application/vnd.github+json"):
    validate_github_url(url)
    headers = {"Accept": accept, "User-Agent": "webapp-security-testing-skill"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and urllib.parse.urlparse(url).hostname == "api.github.com":
        headers["Authorization"] = f"Bearer {token}"
    opener = urllib.request.build_opener(SafeGitHubRedirectHandler)
    req = urllib.request.Request(url, headers=headers)
    with opener.open(req, timeout=TIMEOUT) as resp:
        data = resp.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise RuntimeError("response size exceeds the 10 MB limit")
        return data


def find_csv_asset(release):
    for asset in release.get("assets") or []:
        name = asset.get("name", "")
        if re.search(r"[_-]en\.csv$", name, re.IGNORECASE) and "legacy" not in name.lower():
            return asset
    return None


def iter_stable_releases():
    releases = json.loads(http_get(f"{REPO_API}/releases?per_page=100"))
    candidates = []
    for rel in releases:
        if rel.get("draft") or rel.get("prerelease"):
            continue
        tag = rel.get("tag_name", "")
        m = TAG_RE.match(tag)
        if m:
            ver = tuple(int(x) for x in m.group(1, 2, 3))
            candidates.append((ver, tag, rel))
    candidates.sort(key=lambda item: item[0], reverse=True)
    return candidates


def download_latest():
    errors = []
    for ver, tag, rel in iter_stable_releases():
        asset = find_csv_asset(rel)
        if not asset:
            errors.append(f"{tag}: no *_en.csv asset")
            continue
        url = asset.get("browser_download_url", "")
        try:
            raw = http_get(url, accept="application/octet-stream")
            text = raw.decode("utf-8-sig")
            rows = parse(text)
            version_str = ".".join(map(str, ver))
            return rows, version_str, f"downloaded latest stable release ({version_str}, tag {tag}): {url}"
        except Exception as exc:
            errors.append(f"{tag}: {exc}")
    detail = "; ".join(errors) if errors else "no stable releases with CSV found"
    raise RuntimeError(detail)


def parse(text):
    reader = csv.DictReader(io.StringIO(text))
    fieldnames = {name.strip() for name in (reader.fieldnames or []) if name}
    missing = REQUIRED_COLUMNS - fieldnames
    if missing:
        raise RuntimeError(f"unexpected CSV format, missing columns: {', '.join(sorted(missing))}")
    rows = []
    for idx, raw_row in enumerate(reader, start=2):
        row = {(k.strip() if k else ""): (v.strip() if isinstance(v, str) else "") for k, v in raw_row.items()}
        if not any(row.values()):
            continue
        if row.get("L") not in {"1", "2", "3"}:
            raise RuntimeError(
                f"row {idx}: unexpected level L='{row.get('L')}' for requirement '{row.get('req_id')}'"
            )
        if not row.get("chapter_id") or not row.get("req_id") or not row.get("req_description"):
            raise RuntimeError(f"row {idx}: empty required fields")
        rows.append(row)
    if not rows:
        raise RuntimeError("CSV contains no requirements")
    return rows


def load(offline, csv_path):
    if csv_path:
        if not os.path.isfile(csv_path):
            raise RuntimeError(f"file not found: {csv_path}")
        with open(csv_path, encoding="utf-8-sig") as f:
            rows = parse(f.read())
        return rows, "custom CSV", f"local file {csv_path} (--csv specified)"

    reason = "--offline specified"
    if not offline:
        try:
            return download_latest()
        except Exception as exc:
            reason = f"failed to download latest release ({exc})"
            print(f"Warning: {reason}. Falling back to bundled CSV.", file=sys.stderr)

    if not os.path.isfile(BUNDLED_CSV):
        raise RuntimeError(f"fallback file not found: {BUNDLED_CSV}")
    with open(BUNDLED_CSV, encoding="utf-8-sig") as f:
        rows = parse(f.read())
    return rows, "bundled CSV", f"bundled CSV references/owasp-asvs.csv; reason: {reason}"


def parse_chapters(spec):
    if not spec or not spec.strip():
        return set()
    result = set()
    for part in spec.split(","):
        token = part.strip()
        if not token:
            continue
        m = CHAPTER_TOKEN_RE.match(token)
        if not m:
            raise RuntimeError(
                f"invalid chapter format '{token}' (expected e.g. V6, V6,V7,V8, or V6-V8)"
            )
        start = int(m.group(1))
        end = int(m.group(2)) if m.group(2) else start
        if start < 1 or end < start or end > 99:
            raise RuntimeError(f"invalid chapter range '{token}'")
        for num in range(start, end + 1):
            result.add(f"V{num}")
    return result


def chapter_sort_key(ch_id):
    num = ch_id[1:] if ch_id.upper().startswith("V") else ch_id
    return (0, int(num), ch_id) if num.isdigit() else (1, 0, ch_id)


def cell(text):
    cleaned = " ".join(str(text).split()).replace("|", "\\|")
    return CODE_TOKEN_RE.sub(r"`\1`", cleaned)


def render(rows, version_label, source, level, chapters):
    chapter_filtered = [r for r in rows if not chapters or r["chapter_id"] in chapters]
    selected = [r for r in chapter_filtered if int(r["L"]) <= level]
    by_level = {lvl: sum(1 for r in selected if int(r["L"]) == lvl) for lvl in (1, 2, 3)}
    chapters_str = (
        ", ".join(sorted(chapters, key=chapter_sort_key)) if chapters else "all"
    )
    out = [
        f"# OWASP ASVS Working Checklist ({version_label}) — Level L{level}",
        "",
        f"- Requirements source: {source}",
        f"- Generated on: {datetime.date.today().isoformat()}",
        f"- Chapters: {chapters_str}",
        f"- Requirements: {len(selected)} (L1: {by_level[1]}, L2: {by_level[2]}, L3: {by_level[3]})",
        "- Statuses: `—` (not yet verified) → `Pass` / `Fail` / `N/A` / `Not verified`. Method: `SAST` / `DAST` / `CFG` / `DOC` (see references/owasp-asvs.md).",
        "- Requirements text license: CC BY-SA 4.0, © OWASP Foundation (https://owasp.org/www-project-application-security-verification-standard/).",
        "",
    ]

    if not selected:
        higher = len(chapter_filtered)
        out.append(
            f"> No level L{level} requirements exist in the selected chapters ({chapters_str}) "
            f"(higher-level requirements in these chapters: {higher})."
        )
        out.append("")
        return "\n".join(out), 0, by_level

    chapters_order = []
    by_chapter = {}
    for r in selected:
        cid = r["chapter_id"]
        if cid not in by_chapter:
            chapters_order.append((cid, r["chapter_name"]))
            by_chapter[cid] = []
        by_chapter[cid].append(r)

    for cid, cname in chapters_order:
        out += [
            f"## {cid} {cell(cname)}",
            "",
            "| ID | Section | L | Requirement | Method | Status | Evidence / Reason |",
            "|---|---|---|---|---|---|---|",
        ]
        for r in by_chapter[cid]:
            section_label = f"{cell(r['section_id'])} {cell(r['section_name'])}"
            out.append(
                f"| {cell(r['req_id'])} | {section_label} | {r['L']} | {cell(r['req_description'])} | | — | |"
            )
        out.append("")
    return "\n".join(out), len(selected), by_level


def update_checklist(path, updates):
    if not os.path.isfile(path):
        raise RuntimeError(f"checklist file not found: {path}")
    parsed_updates = {}
    for item in updates:
        parts = item.split("|", 3)
        if len(parts) != 4:
            raise RuntimeError(
                f"invalid --set format '{item}' (expected 'REQ_ID|METHOD|STATUS|EVIDENCE')"
            )
        req_id, method, status, evidence = (p.strip() for p in parts)
        if status not in VALID_STATUSES:
            raise RuntimeError(
                f"invalid status '{status}' for {req_id} (allowed: {', '.join(sorted(VALID_STATUSES))})"
            )
        parsed_updates[req_id.upper()] = (cell(method), status, cell(evidence))

    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()

    updated_ids = set()
    new_lines = []
    for line in lines:
        if line.startswith("| ") and not line.startswith("| ID |") and not line.startswith("|---"):
            cols = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip()[1:-1])]
            if len(cols) == 7 and cols[0].upper() in parsed_updates:
                req_key = cols[0].upper()
                method, status, evidence = parsed_updates[req_key]
                cols[4] = method
                cols[5] = status
                cols[6] = evidence
                line = "| " + " | ".join(cols) + " |"
                updated_ids.add(req_key)
        new_lines.append(line)

    missing_ids = set(parsed_updates.keys()) - updated_ids
    if missing_ids:
        raise RuntimeError(f"IDs not found in checklist: {', '.join(sorted(missing_ids))}")

    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(new_lines) + "\n")
    print(f"Updated entries in {os.path.abspath(path)}: {len(updated_ids)}")


def main():
    configure_stdio()
    parser = argparse.ArgumentParser(description="OWASP ASVS checklist: generation and updates")
    parser.add_argument("--level", type=int, choices=(1, 2, 3), help="ASVS level (cumulative)")
    parser.add_argument(
        "--chapters",
        default="",
        help="filter by chapters: list or range, e.g. V6,V7,V8 or V6-V8",
    )
    parser.add_argument("--out", default="", help="output path for the generated working checklist (.md)")
    parser.add_argument("--offline", action="store_true", help="do not download; use the bundled CSV")
    parser.add_argument("--csv", default="", help="path to a custom ASVS CSV file")
    parser.add_argument("--force", action="store_true", help="overwrite an existing --out file")
    parser.add_argument("--update", default="", help="path to an existing checklist for batch row updates")
    parser.add_argument(
        "--set",
        action="append",
        default=[],
        help="update a row in --update mode: 'REQ_ID|METHOD|STATUS|EVIDENCE' (can be specified multiple times)",
    )
    args = parser.parse_args()

    try:
        if args.update:
            if not args.set:
                sys.exit("Error: specify at least one --set argument when using --update")
            update_checklist(args.update, args.set)
            return

        if not args.level or not args.out:
            sys.exit("Error: specify --level {1,2,3} and --out <path> to generate a checklist")

        out_abs = os.path.abspath(args.out)
        if os.path.exists(out_abs) and not args.force:
            sys.exit(
                f"Error: checklist file already exists: {out_abs}\n"
                "Use --update to record results in the existing file, or --force to overwrite it."
            )

        chapters = parse_chapters(args.chapters)
        rows, version_label, source = load(args.offline, args.csv)
        available_chapters = {r["chapter_id"] for r in rows}
        unknown = chapters - available_chapters
        if unknown:
            sys.exit(
                f"Error: the selected ASVS dataset ({version_label}) does not contain chapters: "
                f"{', '.join(sorted(unknown, key=chapter_sort_key))}"
            )

        text, total, by_level = render(rows, version_label, source, args.level, chapters)
        os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
        with open(out_abs, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

        print(
            f"ASVS ({version_label}), level L{args.level}: {total} requirements "
            f"(L1: {by_level[1]}, L2: {by_level[2]}, L3: {by_level[3]})"
        )
        print(f"Source: {source}")
        print(f"Checklist: {out_abs}")
    except Exception as exc:
        sys.exit(f"Error: {exc}")


if __name__ == "__main__":
    main()
