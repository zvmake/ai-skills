#!/usr/bin/env bash
# fetch.sh — fetch a URL by trusting a non-standard CA (national, corporate,
# or test) without -k. Certificates are NOT stored in the skill:
# the trust anchor is obtained on the fly and verified cryptographically.
#
# Trust anchor resolution order (universal):
#   1) CA_PEM (environment variable) — explicit PEM file, if set;
#   2) cache of previously verified CAs (opencode-ca-cache subdirectory in system temp; overridable via CA_CACHE_DIR);
#   3) CA_URL (if set), otherwise the issuer URL from the leaf's AIA (CA Issuers):
#      the candidate is downloaded and verified with: openssl verify -partial_chain;
#   4) issuer certificate from the server's TLS chain (TOFU), or the leaf itself
#      if it is self-signed (TOFU);
#   5) otherwise — error with instructions (iterating over candidates from the CA directory).
#
# Usage: bash fetch.sh <URL> [output-file]
# Variables: CA_PEM — explicit PEM; CA_URL — URL to download a candidate;
#            CA_CACHE_DIR — anchor cache directory (default: temp/opencode-ca-cache);
#            UA — User-Agent (defaults to browser UA; update the version periodically).
# HTTP responses >= 400 are treated as errors (exit != 0).
# Note: uses an empty array under set -u — requires bash >= 4.4 (git-bash 5.x on Windows).
set -euo pipefail

URL="${1:?Specify URL: bash fetch.sh <URL> [output-file]}"
OUT="${2:-}"

# Parse host/port (userinfo is stripped; IPv6 literals are not supported)
HOST="$(printf '%s' "$URL" | sed -E 's#^https?://([^/@]*@)?##; s#/.*$##; s#:.*$##')"
PORT="$(printf '%s' "$URL" | sed -nE 's#^https?://([^/@]*@)?[^:/]+:([0-9]+).*#\2#p')"
PORT="${PORT:-443}"

UA="${UA:-Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36}"
# Temp directory: TMPDIR → TEMP → TMP → /tmp (Windows paths normalized to forward slashes); cache overridable via CA_CACHE_DIR
TMP_BASE="${TMPDIR:-${TEMP:-${TMP:-/tmp}}}"
TMP_BASE="$(printf '%s' "$TMP_BASE" | tr '\\' '/')"
TMP_BASE="${TMP_BASE%/}"
CACHE_DIR="${CA_CACHE_DIR:-$TMP_BASE/opencode-ca-cache}"
mkdir -p "$CACHE_DIR" 2>/dev/null || true
WORK="$TMP_BASE/opencode-fetch-$$"
mkdir -p "$WORK"
trap 'rm -rf "$WORK"' EXIT

fp_of() { openssl x509 -in "$1" -noout -fingerprint -sha256 2>/dev/null | sed 's/.*=//' | tr -d ':' | tr 'a-f' 'A-F'; }

is_selfsigned() {  # 0 — self-signed: subject == issuer AND signature verifies with its own key
  local s i
  s="$(openssl x509 -in "$1" -noout -subject 2>/dev/null | sed 's/^subject=//')"
  i="$(openssl x509 -in "$1" -noout -issuer 2>/dev/null | sed 's/^issuer=//')"
  [ -n "$s" ] && [ "$s" = "$i" ] || return 1
  openssl verify -CAfile "$1" "$1" >/dev/null 2>&1
}

# 0) leaf and server chain
SNI_OPT=()
case "$HOST" in *[!0-9.]*) SNI_OPT=(-servername "$HOST") ;; esac
echo | openssl s_client -connect "$HOST:$PORT" "${SNI_OPT[@]}" -showcerts 2>/dev/null > "$WORK/schain.txt" || true
awk -v d="$WORK" '
  /BEGIN CERTIFICATE/ {n++}
  /BEGIN CERTIFICATE/,/END CERTIFICATE/ {print > (d "/cert-" n ".pem")}
' "$WORK/schain.txt"
if [ ! -f "$WORK/cert-1.pem" ]; then
  echo "ERROR: failed to retrieve TLS certificate for $HOST:$PORT" >&2
  exit 1
fi
LEAF="$WORK/cert-1.pem"
LEAF_FP="$(fp_of "$LEAF")"

verify_candidate() {  # 0 — signs leaf; 2 — candidate matches the leaf itself (not an issuer)
  [ "$(fp_of "$1")" = "$LEAF_FP" ] && return 2
  openssl verify -partial_chain -CAfile "$1" "$LEAF" >/dev/null 2>&1
}

CA=""; SRC=""
use_ca() {  # $1 — verified candidate; $2 — how it was obtained
  CA_CACHE="$CACHE_DIR/$(fp_of "$1").pem"
  [ -f "$CA_CACHE" ] || cp "$1" "$CA_CACHE"
  CA="$CA_CACHE"
  SRC="$2"
}

try_url_candidate() {  # $1 — URL; $2 — source label; 0/1
  local u="$1" label="$2" cand="$WORK/candidate.pem" rc_local
  if curl -fsSL --max-time 30 -o "$cand" "$u"; then
    rc_local=0
    verify_candidate "$cand" || rc_local=$?
    if [ "$rc_local" -eq 0 ]; then
      use_ca "$cand" "$label"
      echo "Trust anchor obtained via $label: $u" >&2
      return 0
    fi
    if [ "$rc_local" -eq 2 ]; then
      echo "Candidate from $label matches the leaf itself — not an issuer: $u" >&2
    else
      echo "Candidate from $label does not verify the leaf signature: $u" >&2
    fi
  else
    echo "Failed to download candidate from $label: $u" >&2
  fi
  return 1
}

# 1) explicit PEM
if [ -n "${CA_PEM:-}" ]; then
  rc=0
  verify_candidate "$CA_PEM" || rc=$?
  if [ "$rc" -eq 2 ]; then
    if ! is_selfsigned "$LEAF"; then
      echo "ERROR: CA_PEM matches the leaf itself, and the leaf is not self-signed — not an issuer." >&2
      exit 1
    fi
  elif [ "$rc" -ne 0 ]; then
    echo "ERROR: $CA_PEM does not verify as the issuer of the leaf for $HOST" >&2
    exit 1
  fi
  use_ca "$CA_PEM" "CA_PEM"
fi

# 2) cache
if [ -z "$CA" ] && [ -d "$CACHE_DIR" ]; then
  for f in "$CACHE_DIR"/*.pem; do
    [ -e "$f" ] || continue
    if verify_candidate "$f"; then use_ca "$f" "cache"; break; fi
  done
fi

# 3) CA_URL, otherwise leaf AIA (official issuer publication URL)
if [ -z "$CA" ] && [ -n "${CA_URL:-}" ]; then
  try_url_candidate "$CA_URL" "CA_URL" || true
fi
if [ -z "$CA" ]; then
  AIA_URL="$(openssl x509 -in "$LEAF" -noout -text 2>/dev/null | grep -A1 -i "CA Issuers" | grep -oE 'https?://[^ ]+' | head -1 || true)"
  if [ -z "$AIA_URL" ]; then
    echo "Leaf has no http(s) AIA (CA Issuers) URL." >&2
  else
    try_url_candidate "$AIA_URL" "leaf AIA" || true
  fi
fi

# 4) server TLS chain (TOFU), or the leaf itself if self-signed (TOFU)
if [ -z "$CA" ]; then
  for f in "$WORK"/cert-*.pem; do
    [ "$(basename "$f")" = "cert-1.pem" ] && continue
    [ "$(fp_of "$f")" = "$LEAF_FP" ] && continue
    if verify_candidate "$f"; then
      use_ca "$f" "TLS chain (TOFU)"
      echo "Trust anchor taken from server TLS chain (TOFU)" >&2
      break
    fi
  done
fi
if [ -z "$CA" ] && is_selfsigned "$LEAF"; then
  use_ca "$LEAF" "self-signed leaf (TOFU)"
  echo "Leaf is self-signed — anchor: leaf itself (TOFU certificate pinning)" >&2
fi

if [ -z "$CA" ]; then
  {
    echo "ERROR: could not obtain issuer certificate for $HOST."
    echo "Follow the skill workflow: CA operator directory → download candidates → identify by loop:"
    echo '  for c in candidates/*.pem; do openssl verify -partial_chain -CAfile "$c" leaf.pem >/dev/null 2>&1 && echo "issuer: $c"; done'
    echo "Or pass a ready PEM: CA_PEM=/path/to/ca.pem bash fetch.sh ..."
    echo "The operator directory URL is often listed in the leaf's own AIA/CDP."
  } >&2
  exit 1
fi

echo "Trust anchor ($SRC): $(openssl x509 -in "$CA" -noout -subject 2>/dev/null | sed 's/subject=//') [$CA]" >&2
echo "SHA-256: $(fp_of "$CA")" >&2
if [ "$SRC" != "CA_PEM" ]; then
  echo "If the fingerprint has not been verified against a known reference, this is TOFU: confirm with the user for important operations." >&2
fi

# Request with per-request trust (TLS verification enabled).
# Body is always written to a file, status to stdout via -w (checked for < 400).
errf1="$WORK/curl1.err"
errf2="$WORK/curl2.err"
BODY="$WORK/body.out"
do_fetch() {  # $1 — extra curl flags; intentional word splitting (flags contain no spaces)
  local extra="$1"
  curl -sSL --cacert "$CA" $extra -A "$UA" -H "Accept-Language: en-US,en;q=0.9" \
    -o "$BODY" -w "HTTP %{http_code} (%{size_download} bytes)\n" "$URL"
}

check_success() {  # $1 — do_fetch output: 0 if 100 <= HTTP < 400
  local res="$1" code
  code="$(printf '%s' "$res" | sed -nE 's/^HTTP ([0-9]{3}).*/\1/p')"
  [ -n "$code" ] && [ "$code" -lt 400 ]
}

print_out() {  # $1 — status line; outputs result to file or stdout
  if [ -n "$OUT" ]; then
    mv "$BODY" "$OUT"
    printf '%s -> %s\n' "$1" "$OUT"
  else
    cat "$BODY"
  fi
}

res=""; rc=0
res="$(do_fetch "" 2>"$errf1")" || rc=$?
if [ "$rc" -eq 0 ]; then
  if check_success "$res"; then
    print_out "$res"
    exit 0
  fi
  [ -n "$res" ] && printf '%s\n' "$res" >&2
  echo "ERROR: response is not successful (expected HTTP < 400)." >&2
  exit 1
fi

if grep -qi "revocation status is unknown" "$errf1"; then
  echo "Note: revocation check (CRL/OCSP) unavailable for private CA — retrying with --ssl-no-revoke." >&2
  rc=0
  res="$(do_fetch "--ssl-no-revoke" 2>"$errf2")" || rc=$?
  if [ "$rc" -eq 0 ]; then
    if check_success "$res"; then
      print_out "$res"
      exit 0
    fi
    [ -n "$res" ] && printf '%s\n' "$res" >&2
    echo "ERROR: retry returned an unsuccessful response (expected HTTP < 400)." >&2
    echo "--- First error (cleared by --ssl-no-revoke retry):" >&2
    cat "$errf1" >&2
    exit 1
  fi
fi

echo "--- First error:" >&2
cat "$errf1" >&2
if [ -s "$errf2" ]; then
  echo "--- Retry error (--ssl-no-revoke):" >&2
  cat "$errf2" >&2
fi
exit 1
