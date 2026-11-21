# fetch-insecure-web

An AI agent skill for safely downloading pages from websites whose TLS certificates are not recognized by the default system trust store. Designed for working with resources signed by national, corporate, test, or self-signed certificate authorities (CAs).

## Why This Is Needed

Standard utilities and browser engines block such sites with typical TLS trust errors:

* `ERR_CERT_AUTHORITY_INVALID` (in browsers);
* `SEC_E_UNTRUSTED_ROOT` / "signed by an untrusted certificate authority" (in `curl`);
* `unable to verify the first certificate` (in Node.js);
* `Transport error` (in the built-in `webfetch` tool).

A common but dangerous workaround is silencing verification with `curl -k`. This skill solves the problem safely: **it attaches the required CA certificate strictly for the duration of a specific request**. The system trust store remains clean, and TLS verification is never disabled.

## How It Works

1. **Diagnostics:** the script inspects the certificate issuer, chain completeness, and CA certificate publication URLs via the AIA (`CA Issuers`) and CRL Distribution Points extensions.
2. **Trust anchor discovery:** the certificate is resolved through a strict priority order:
   `CA_PEM` (explicit local file) → local cache → `CA_URL` (direct URL) → AIA URL from the certificate itself → server chain (TOFU).
3. **Cryptographic verification:** a candidate is accepted only after validating the leaf certificate's signature (`openssl verify -partial_chain`). Matching names, dates, or domains alone is ignored.
4. **Isolated request:** the request is made with per-request trust (`curl --cacert …`, `NODE_EXTRA_CA_CERTS`, `REQUESTS_CA_BUNDLE`, or `SSL_CERT_FILE`) and HTTP status code checking.

If no verified trust anchor can be found, the script exits with a clear error and remediation instructions instead of falling back to an insecure bypass.

## Usage

```bash
# Automatic discovery, trust anchor verification, and page download
bash scripts/fetch.sh "https://example.org/page" out.html

# Download with an explicitly specified local CA certificate
CA_PEM=/path/to/ca.pem bash scripts/fetch.sh "https://example.org/"

# Extract a CA certificate from the server chain (for internal and test environments)
bash scripts/extract-chain-ca.sh example.org 443 ca.pem
```

### Environment Variables

* `CA_PEM` — direct path to the trust anchor PEM file (disables automatic discovery).
* `CA_URL` — direct URL for manually downloading the CA certificate.
* `CA_CACHE_DIR` — directory for caching verified trust anchors (defaults to the `opencode-ca-cache` folder in the system temp directory).
* `UA` — custom User-Agent (defaults to an up-to-date browser header).

> `fetch.sh` returns a non-zero exit code if trust anchor validation fails or the server responds with an HTTP status `>= 400`.

## Security Rules

* **Complete ban on insecure flags:** no `-k / --insecure`, `verify=False`, or `NODE_TLS_REJECT_UNAUTHORIZED=0`.
* **Clean OS trust store:** certificates are never imported into the operating system's trust store.
* **Strict cryptography:** trust relies solely on mathematical verification of the leaf signature.
* **Controlled TOFU:** on first encounter with an unknown certificate (Trust On First Use), the agent warns the user and requires explicit confirmation for sensitive operations.

## System Requirements and Platform Notes

* **Environment:** `bash >= 4.4`, `openssl`, `curl`. Linux, macOS, and Windows (via Git Bash) are supported.
* **Temporary files:** the temp directory path is resolved via `TMPDIR → TEMP → TMP → /tmp` (Windows paths are automatically normalized to UNIX format).
* **Windows/Schannel specifics:** the `schannel: the revocation status is unknown` error is bypassed with `--ssl-no-revoke` (only revocation checking is disabled; the trust chain itself remains active). For Node.js and Python, the trust anchor file must contain the full bundle: root + intermediate certificates.
* **Agent tooling:** because built-in browser engines and `webfetch` do not support swapping CAs dynamically on the fly, requests are executed via shell and `curl`.
