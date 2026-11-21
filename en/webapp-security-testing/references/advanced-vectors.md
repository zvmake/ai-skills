# Advanced and Niche Vectors (Beyond OWASP Top 10)

OWASP Top 10 consists of broad risk categories rather than an exhaustive list of attack vectors. This file covers vectors that regularly appear in real-world AppSec audits without having a dedicated Top 10 category. For each vector: what to look for in source code (SAST) and how to confirm it against a running application (DAST); payloads are in `payloads.md`.

This document is split into two parts:
- **"Always Check"** — applicable to any web application regardless of stack.
- **"Conditional Modules"** — check only if the component actually exists in the project (see Phase 0 in `SKILL.md`). Do not spend time on GraphQL-specific tests if the project does not use GraphQL — that creates unnecessary noise and is irrelevant to the scope.

## Always Check

### Business Logic / Race Conditions (TOCTOU)

- **Code**: non-atomic "check-then-act" operations — balance/status checks and subsequent updates are executed separately (without a transaction, `SELECT ... FOR UPDATE`, or a database-level unique constraint).
- **Confirmation**: send the same state-changing request concurrently (10–20 simultaneous requests via `asyncio.gather`/`Promise.all`, snippet in `payloads.md`; on `prod`, do this only with explicit approval and against test resources) — for example, redeeming a promo code multiple times, spending the same bonus balance repeatedly, or confirming a single order twice. Compare the final resource state against the expected outcome (there must be exactly one successful application).
- Also test multi-step workflow bypasses — calling the final step endpoint directly (payment confirmed / order created) without completing prerequisite steps.

### HTTP Parameter Pollution (HPP) and CSV / Formula Injection

- **HPP**: passing duplicate query/form parameters (`?userId=A&userId=B`) or an array instead of a string — check whether values diverge between the authorization layer (takes the first element) and business logic (takes the last element or the array).
- **CSV / Formula Injection**: if the application exports data to CSV/XLSX, check whether user-controlled fields starting with `=`, `+`, `-`, `@`, `\t`, `\r` (for example, `=1+1`) are properly escaped.

### Prototype Pollution (Applicable to JavaScript / TypeScript)

- **Code**: deep recursive object merging (`lodash.merge`, `_.defaultsDeep`, custom deep-merge) with user-supplied JSON without filtering out `__proto__`, `constructor`, and `prototype` keys.
- **Confirmation**: send `{"__proto__": {"polluted": "1"}}` to a route that merges objects; verify whether the `polluted` property appears on an unrelated object.
- Especially critical where a polluted prototype property affects authorization or serialization (`isAdmin`, `role`).

### JWT / OAuth — Algorithmic Attacks and Authorization Flows

See `owasp-top10.md` → sections "JWT — Deep-Dive Attacks" and "OAuth2 / OIDC / SSO" (A02/A07) for the complete list: `alg=none`, RS256→HS256 key confusion, `kid` injection, weak secret, missing `aud`/`iss` validation, unvalidated `redirect_uri`, missing `state`/PKCE, and `id_token` without signature/`nonce` verification. Payloads and step-by-step instructions for `alg=none` are in `payloads.md`.

### Open Redirect

- **Code**: `redirect`/`next`/`returnUrl`/`redirect_uri` parameters passed to `res.redirect()`/`window.location` without checking against a domain allowlist.
- **Confirmation**: supply `//evil.example`, `{protocol}://{domain}@evil.example`, and variants from `payloads.md` — check where the redirect actually lands.
- Risk: used as a stepping stone in phishing campaigns and for bypassing `redirect_uri` checks in OAuth flows.

### Clickjacking (Active PoC, Not Header Check Alone)

- **Code**: missing CSP `frame-ancestors` directive (and `X-Frame-Options` header for backward compatibility) on pages with sensitive actions (changing email/password, deleting an account, confirming a payment). In ASVS L2 mode, `frame-ancestors` is specifically required.
- **Confirmation**: do not stop at checking headers — build an actual HTML PoC with a transparent `<iframe>` (snippet in `payloads.md`) and verify that the target button can be clicked through the overlay.

### Session Fixation

- **Code**: the session ID is not regenerated after a successful login (`req.session.regenerate()` is missing), or the application accepts a client-supplied session ID prior to authentication (for example, via a `sessionId=` query parameter).
- **Confirmation**: record the session ID before logging in (obtain the cookie as an anonymous user), log in, and check whether the exact same ID remains active and bound to the authenticated session. If so, an attacker who plants a known session ID on a victim gains access to their session once they log in.

### Web Cache Poisoning / Cache Deception

- **Code**: using `X-Forwarded-Host`, `X-Forwarded-Proto`, or `Host` headers without validation when building absolute URLs (password reset emails, links in responses); presence of a reverse proxy/CDN caching responses using an incomplete cache key (ignoring unkeyed headers that influence the response).
- **Confirmation**: send a request with a spoofed `X-Forwarded-Host: evil.example` header — check whether that domain appears in the response body (for example, inside a password reset link) or whether the poisoned response gets cached for subsequent users. For cache deception, append a non-existent static extension to a dynamic path (`/profile/.css`) and check whether a private response gets cached as public.

### HTTP Request/Response Smuggling (Brief)

- Relevant when a reverse proxy/load balancer (nginx, ALB, Envoy) sits in front of the application server with desynchronized handling of `Content-Length`/`Transfer-Encoding`.
- **Confirmation** is an advanced technique requiring caution (it can affect other users' requests over a shared backend connection); perform it only with explicit permission in an isolated environment, never in production without approval. Typically out of scope for a standard gray-box application audit — record it as a theoretical risk if the front-end infrastructure is unknown.

## Conditional Modules (Only If Present in the Stack)

### XXE (If the Application Accepts or Parses XML / SOAP / SVG / DOCX)

- **Code**: XML parsing without explicitly disabling `DTD` and external entities (`resolve_entities`, `FEATURE_SECURE_PROCESSING`, `disallow-doctype-decl`).
- **Confirmation**: send XML declaring an external entity instead of a normal request body; for blind XXE, trigger an out-of-band request to your local listener (`payloads.md`). Details — `attack-surface.md` (Section 3d).

### SSTI (If Server-Side Templating Is Used for Pages / Emails / PDFs / Reports)

- **Code**: template engines (Jinja2, Twig, Thymeleaf, FreeMarker, EJS, Handlebars, Nunjucks, Pug, ERB, Razor, Tera, etc.) where user input is concatenated into the template string *before* compilation rather than passed as data context.
- **Confirmation**: inject a benign expression `${7*7}` / `{{7*7}}` / `<%= 7*7 %>` into a field rendered in a template — if `49` is rendered (or `'7777777'` for `{{7*'7'}}` in Jinja2), the engine evaluates expressions from user input (`payloads.md`). Details — `attack-surface.md` (Section 3d).

### GraphQL (If the Project Has a GraphQL Server or Schema)

- Introspection and playground are disabled in production.
- Authorization is enforced on every resolver and field resolver — not solely on the root route or module.
- Query depth and complexity limits (depth limit, query complexity) are enforced — protection against alias/batching DoS.
- Verbose errors (stack traces in `extensions`) do not leak in production.
- Details and payloads — `attack-surface.md` (Section 3c) and `payloads.md`.

### WebSocket / Real-Time Gateways (If the Project Uses WebSocket / Socket.IO / SignalR, etc.)

- Authorization is enforced on the handshake **and** separately on each event/message handler.
- Permissions are verified before joining a room or broadcast group.
- Incoming message payloads are validated as strictly as HTTP DTOs.
- Message rate limits and connection limits per client/IP are enforced.
- Details — `attack-surface.md` (Section 3b).

### File Storage / S3-Compatible (If Presigned URLs or Public Buckets Are Used)

- Presigned URL TTL and scope — expiration time is reasonably short and bound to a specific object/operation.
- No public ACLs on buckets holding private data; verify via an anonymous request to the direct object URL.
- `Content-Type`/`Content-Disposition` and `X-Content-Type-Options: nosniff` when serving user-uploaded files — preventing XSS caused by serving `.html`/`.svg` as `text/html` (must enforce `Content-Disposition: attachment` or a safe MIME type).

### Incoming Webhooks and Payment Callbacks (If the Application Receives Events from External Services)

- **Code**: check whether the cryptographic signature of the request (e.g., HMAC-SHA256 over the raw request body using constant-time comparison) is verified before processing the event; check whether `timestamp` and a unique event identifier (`event_id` / `idempotency_key`) are validated to prevent replay attacks.
- **Confirmation**: send a request to the webhook endpoint without a signature header, with a modified body and an old signature, and replay a previously captured valid request.

### LLM / AI Agent Integrations (If the Application Includes LLM-Powered Features)

- **Prompt Injection and System Context**: check whether system instructions and user input are separated, whether secrets are stored inside the system prompt, and whether untrusted external content (web pages, emails, other users' documents) enters the model context where it could override instructions (Indirect Prompt Injection).
- **Data Isolation (RAG / Memory)**: check whether vector search documents and conversation history are filtered server-side by the current user's permissions and `tenantId` before being passed to the model.
- **Insecure Output Handling**: check whether LLM output is escaped/sanitized before rendering as HTML/Markdown (preventing XSS and hidden image tags exfiltrating data via URLs) and before passing it to SQL queries, OS commands, or HTTP clients.
- **Tool Calling / Excessive Agency**: every tool invoked by the model on behalf of a user (reading data, modifying records, sending requests) must enforce server-side authorization for the current user, and sensitive actions must require explicit user confirmation.
- **Unbounded Consumption / Denial of Wallet**: check for limits on input prompt length, `max_tokens`, and rate limits on paid calls to the LLM provider.
- Details — `attack-surface.md` (Section 3f).

### Multi-Tenancy / Cross-Tenant Isolation (If B2B / SaaS with Organization/Tenant Separation)

- **Code**: check whether ownership of the requested object, search filter, report export, cache key, and background job is bound to the `tenantId` / `organizationId` derived from the current user's server-side session rather than from the request body or headers.
- **Confirmation**: create two test organizations (Tenant A and Tenant B), take a resource identifier or `tenantId` belonging to Tenant B, and attempt to read, modify, or export it as a user of Tenant A.
- Details — `attack-surface.md` (Section 3h).

### SSR / Server Actions / BaaS (If Using Next.js, Nuxt, Remix, SvelteKit, Supabase, PostgREST)

- **Server Actions (`'use server'`)**: invoke the function directly via POST bypassing the UI — check whether session/authorization and argument schemas are validated inside the function itself rather than only in the UI or `layout.tsx`.
- **SSR / RSC Payload Serialization (`__NEXT_DATA__`, RSC Flight)**: inspect the page HTML source — check whether excess database fields (`passwordHash`, `secret`, other users' fields) are serialized into client components.
- **Row Level Security (Supabase / PostgREST)**: test direct queries to REST/GraphQL tables using the public `ANON_KEY` — verify that RLS is enabled and other users' rows cannot be read or modified.
- Details — `attack-surface.md` (Section 3i).

## Reporting Findings

Findings from this file follow the exact same report template as all other findings (see `SKILL.md`, Phase 4): severity, file/lines, PoC request, vulnerable snippet, and remediation. For conditional modules, explicitly state in the report that the module is present in the project to justify including the check.
