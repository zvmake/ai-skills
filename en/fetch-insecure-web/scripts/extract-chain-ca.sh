#!/usr/bin/env bash
# extract-chain-ca.sh — extract from the server's TLS chain the CA certificate
# that CRYPTOGRAPHICALLY signed the leaf certificate (candidate for --cacert).
# A candidate is accepted only after verify -partial_chain passes, not by name.
#
# Warning: this is Trust On First Use (TOFU) — acceptable for internal and test
# resources; for important public services, prefer an official CA source.
#
# Usage: bash extract-chain-ca.sh <host> [port] [output-file]
# Note: uses an empty array under set -u — requires bash >= 4.4 (git-bash 5.x on Windows).
set -euo pipefail

HOST="${1:?Specify host: bash extract-chain-ca.sh <host> [port] [file]}"
PORT="${2:-443}"
OUT="${3:-chain-ca.pem}"

# Temp directory: TMPDIR → TEMP → TMP → /tmp (Windows paths normalized to forward slashes)
TMP_BASE="${TMPDIR:-${TEMP:-${TMP:-/tmp}}}"
TMP_BASE="$(printf '%s' "$TMP_BASE" | tr '\\' '/')"
TMP_BASE="${TMP_BASE%/}"
WORK="$TMP_BASE/opencode-extract-$$"
mkdir -p "$WORK"
trap 'rm -rf "$WORK"' EXIT

# Send SNI only for hostnames (invalid for an IP address)
SNI_OPT=()
case "$HOST" in *[!0-9.]*) SNI_OPT=(-servername "$HOST") ;; esac

# s_client exit code is non-fatal: the server may close the connection without close_notify
# ("unexpected eof while reading") after a valid handshake — validate by output contents
echo | openssl s_client -connect "$HOST:$PORT" "${SNI_OPT[@]}" -showcerts 2>/dev/null > "$WORK/sclient.txt" || true

# Split output into separate PEM files (cert-1 = leaf, followed by intermediates/root)
awk -v d="$WORK" '
  /BEGIN CERTIFICATE/ {n++}
  /BEGIN CERTIFICATE/,/END CERTIFICATE/ {print > (d "/cert-" n ".pem")}
' "$WORK/sclient.txt"

if [ ! -f "$WORK/cert-1.pem" ]; then
  echo "ERROR: server did not respond or returned no certificates (check host/port)" >&2
  exit 1
fi
LEAF="$WORK/cert-1.pem"

cert_fp() { openssl x509 -in "$1" -noout -fingerprint -sha256 2>/dev/null | sed 's/.*=//' | tr -d ':' | tr 'a-f' 'A-F'; }
LEAF_FP="$(cert_fp "$LEAF")"

for f in "$WORK"/cert-*.pem; do
  [ "$(basename "$f")" = "cert-1.pem" ] && continue
  [ "$(cert_fp "$f")" = "$LEAF_FP" ] && continue
  if openssl verify -partial_chain -CAfile "$f" "$LEAF" >/dev/null 2>&1; then
    cp "$f" "$OUT"
    echo "CA extracted from server chain (leaf signature verified): $OUT"
    echo "Warning: TOFU (Trust On First Use) trust — for internal/test resources." >&2
    openssl x509 -in "$OUT" -noout -subject -fingerprint -sha256
    exit 0
  fi
done

# Self-signed leaf case (subject == issuer): the anchor is the leaf itself (TOFU certificate pinning)
LEAF_SUBJ="$(openssl x509 -in "$LEAF" -noout -subject | sed 's/^subject=//')"
LEAF_ISSR="$(openssl x509 -in "$LEAF" -noout -issuer | sed 's/^issuer=//')"
if [ -n "$LEAF_SUBJ" ] && [ "$LEAF_SUBJ" = "$LEAF_ISSR" ] && openssl verify -CAfile "$LEAF" "$LEAF" >/dev/null 2>&1; then
  cp "$LEAF" "$OUT"
  echo "Leaf is self-signed — anchor: leaf itself (TOFU certificate pinning): $OUT"
  echo "Warning: TOFU (Trust On First Use) trust — for internal/test resources." >&2
  openssl x509 -in "$OUT" -noout -subject -fingerprint -sha256
  exit 0
fi

echo "ERROR: no certificate in the server chain cryptographically verifies the leaf signature." >&2
echo "An external PEM is needed: official CA operator source (URL in leaf AIA/CDP) or a machine where the certificate is trusted." >&2
exit 1
