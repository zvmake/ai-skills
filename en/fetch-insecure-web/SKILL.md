---
name: fetch-insecure-web
description: 'HTTPS requests to a site fail with TLS trust errors — ERR_CERT_AUTHORITY_INVALID, SEC_E_UNTRUSTED_ROOT, "unable to verify the first certificate", "signed by an untrusted certificate authority", "revocation status is unknown", webfetch "Transport error" — and the site certificate is issued by a non-standard CA: a national CA, corporate, test, or self-signed. Use this skill in that case. Keywords — certificate, TLS, CA, curl --cacert, openssl s_client, NODE_EXTRA_CA_CERTS, custom CA. Without an official source, establish trust only after user confirmation.'
metadata:
  author: zvmake - https://victorz.ru/about
---

# Connecting to Sites with a Non-Standard CA (National, Corporate, Test)

## Overview

The site is signed by a CA that is not in the system trust store. Order of operations: **identify the issuer → obtain the right CA certificate from a trustworthy source → attach it as trusted strictly for the duration of a specific request**.

Never guess URLs of trustworthy sources — they are specified in the certificates themselves: the **AIA (CA Issuers)** and **CRL Distribution Points** extensions show where the CA operator publishes its chain.

Forbidden: `-k/--insecure`, `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`, installing a certificate into the system trust store without user consent, or a PEM from a random source. TLS verification remains enabled at all times.

## When to Apply

TLS trust errors on an HTTPS request: `ERR_CERT_AUTHORITY_INVALID`, `SEC_E_UNTRUSTED_ROOT`, `"unable to verify the first certificate"`, `"signed by an untrusted certificate authority"`, `schannel: the revocation status is unknown`, webfetch `"Transport error"` — and the site is signed by a non-standard CA: a national CA, corporate/internal, or test.

Caution: if a public site is unfamiliar and there is no official source for the certificate — do not establish trust silently; ask the user.

## Workflow

1. **Diagnostics** — leaf issuer, chain completeness, and where the CA operator publishes its chain (AIA/CDP):
```bash
echo | openssl s_client -connect HOST:443 -servername HOST -showcerts 2>/dev/null > sc.txt
grep -c "BEGIN CERTIFICATE" sc.txt                                          # how many certificates the server sends
awk '/BEGIN CERTIFICATE/{n++} n==1{print} /END CERTIFICATE/{if(n==1) exit}' sc.txt > leaf.pem
openssl x509 -in leaf.pem -noout -subject -issuer                           # leaf subject and its issuer
openssl x509 -in leaf.pem -noout -text | grep -A1 -iE "CA Issuers|CRL Distribution"
```
2. **Obtain the leaf issuer's certificate** (there may be multiple candidates — see step 3), by source priority:
   - a) an explicitly passed `CA_PEM` or an already verified local PEM (script cache, file from a trusting machine, etc.);
   - b) official publication by the CA operator — **take the URL from the leaf's AIA/CDP** (typically a directory like `.../cdp/` with a file listing); you may set `CA_URL` manually, but never guess it from search results;
   - c) from the server's own chain, if the server sends it: `bash scripts/extract-chain-ca.sh HOST 443 ca.pem`. This is Trust On First Use (TOFU): acceptable for internal/test resources, whereas for important public services prefer an official source;
   - d) from a machine where the server is already trusted (ask the user to export the certificate).

   **How to trace up to the root CA source (universal).** Each certificate's AIA (CA Issuers) points to its issuer's certificate URL — walk up step by step: leaf → intermediate → its AIA → … → until you reach a **self-signed** certificate (`subject == issuer`) — that is the root.
```bash
openssl x509 -in cert.pem -noout -text | grep -A1 -i "CA Issuers"   # URL of the next level up
openssl x509 -in root.pem -noout -subject -issuer                    # root: subject == issuer
openssl verify -CAfile root.pem root.pem                             # expected OK (self-signed)
openssl verify -CAfile root.pem intermediate.pem                     # expected OK (root signed intermediate)
```
   If AIA is empty or unreachable (common with internal/corporate CAs) — check the operator's official directory/CDP, CA documentation, or export the root from a machine where trust is already configured (Windows: `certutil -store Root`; Linux: `/etc/ssl/certs`).
   **How to assemble the trust anchor for the request:** build `ca.pem` from the verified chain — **self-signed root + intermediates** (if the server does not send them, append them to the file manually). Not all runtimes accept a standalone intermediate as an anchor: `curl` on Windows/Schannel and `openssl ... -partial_chain` do; Node.js/Python and OpenSSL builds of `curl` do not (they require a self-signed root in the file). For a self-signed leaf, the leaf itself is the anchor (TOFU).
3. **Identify the CA certificate and verify it** — cryptography identifies it, not the filename; operator directories typically hold multiple generations/branches with the same subject alongside unrelated files (CRL/OCSP):
   - if there is a URL from the leaf's AIA — fetch the file at that URL: the filename can be anything, as this URL points to the issuer of this exact leaf;
   - if there is no AIA — iterate over candidates from the directory in a single loop:
```bash
for c in candidates/*.pem; do
  openssl verify -partial_chain -CAfile "$c" leaf.pem >/dev/null 2>&1 && echo "leaf issuer: $c"
done
```
   - Python equivalent (without `openssl`): `ca.public_key().verify(leaf.signature, leaf.tbs_certificate_bytes, padding.PKCS1v15(), leaf.signature_hash_algorithm)` (for EC keys — `ec.ECDSA(leaf.signature_hash_algorithm)`);
   - check subject/validity dates and record SHA-256: **a certificate's identity is its fingerprint, not its filename**. Fingerprint changed (rotation)? Confirm with the user;
   - Note: "connection succeeded" ≠ "anchor is valid" — some TLS stacks (observed on Windows Schannel) accept even a mismatched anchor; when in doubt, verify cryptographically.
4. **Request with per-request trust** (TLS verification enabled):
```bash
curl -sSL --cacert ca.pem -A "<browser UA>" -o page.html -w "HTTP %{http_code}\n" "https://HOST/PATH"
# Windows/Schannel: "schannel: the revocation status is unknown" — CRL/OCSP is unreachable for a private CA;
# fixed with --ssl-no-revoke (removes only revocation checking; the chain is still verified). For the anchor
# file, "self-signed root + intermediates" is most reliable (required by Node.js/Python and OpenSSL builds of
# curl); Schannel also accepts an intermediate alone; on failure, fall back to an OpenSSL runtime or add the
# root to the system store with user consent.
```
Other runtimes: `NODE_EXTRA_CA_CERTS=ca.pem node …`; `REQUESTS_CA_BUNDLE=ca.pem python …`; for stdlib `ssl` — `SSL_CERT_FILE=ca.pem`.

Quick start: `bash scripts/fetch.sh <URL> [file]` — the script automatically obtains the trust anchor (`CA_PEM` → cache in the system temp directory, subdirectory `opencode-ca-cache` (overridable via `CA_CACHE_DIR`) → `CA_URL` → leaf AIA → server chain / self-signed leaf), verifies it against the leaf signature, and prints the certificate used; **no certificates are stored inside the skill**, and HTTP ≥ 400 responses are treated as errors (exit ≠ 0).

## Common Pitfalls

| Symptom | Cause / Solution |
|---|---|
| webfetch `"Transport error"`; browser tool `ERR_CERT_AUTHORITY_INVALID` | custom CAs cannot be passed to these channels, and bypassing their verification is forbidden — work via shell + `curl` |
| `schannel: the revocation status is unknown` | CRL/OCSP is unreachable for a private CA (`curl` on Windows/Schannel): fixed with `--ssl-no-revoke` (removes only revocation checking; the chain is verified regardless of `ca.pem` composition). Anchor file composition: "self-signed root + intermediates" is most reliable; Node.js/Python and OpenSSL builds of `curl` require a root in the file, while Schannel also accepts an intermediate; on failure, fall back to an OpenSSL runtime (`NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`/`SSL_CERT_FILE`) |
| "TLS passed" ≠ "anchor verified" | Windows Schannel may accept a connection with a mismatched anchor (observed during intermediate CA rotation) — verify with: `openssl verify -partial_chain -CAfile ca.pem leaf.pem` |
| Server sends only the leaf | `extract-chain-ca.sh` will not work: obtain the PEM from an official source (URL in AIA/CDP) or from a machine where the server is trusted |
| `curl` without UA → HTTP 403 "Forbidden" | some sites block non-browser clients — add a browser `-A` and `Accept-Language: en-US,en;q=0.9` |

## Common Rationalizations — Do Not Do This

| Temptation | Reality |
|---|---|
| "`curl -k` already works — I'll leave it like that" | that is how an agent acts without this skill (recorded in testing); `-k` disables authenticity verification (MITM risk). The right path is `--cacert` with a verified CA |
| "The PEM was verified once — it's good forever" | operators rotate intermediate CAs; periodically verify that the anchor still signs the current leaf |
| "I'll install the CA into the system store — more reliable" | unnecessary and modifies the user's system without consent; a per-request anchor is safer |
| "I'll grab a PEM from web search / a forum" | the fingerprint cannot be trusted; the source must be official (URL from AIA/CDP) or already verified (bundled) |
| "It's self-signed, so `-k` is fine" | for an internal/test resource, use the TOFU path from the workflow (extract/verify); `-k` gives nothing except lost verification |
| "The site is down since webfetch returned an error" | the site is reachable; the error is about trust, not availability |

## Red Flags — Stop and Re-Read the Skill

- `-k`, `--insecure`, `verify=False`, `NODE_TLS_REJECT_UNAUTHORIZED=0`
- Modifying the system certificate store without explicit user consent
- CA not from an official/verified source, fingerprint not checked
- Trust anchor not cryptographically verified as the signer of the current leaf
- Silently establishing trust for an unfamiliar public site without a TOFU warning

## Verifying the Result

HTTP 200 and expected content (title/text sanity check), with zero commands having disabled TLS verification.
