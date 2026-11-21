# Attack Surface Map (Stack-Agnostic Reference)

Reference guide to common web application components for Phases 0–1 (stack detection and route mapping) and Phase 3 (code review and live verification against a running target).

In Phase 0, identify the stack from project manifests (`package.json`, `pyproject.toml`/`requirements.txt`, `pom.xml`/`build.gradle`, `go.mod`, `composer.json`, `Gemfile`, `*.csproj`, `Cargo.toml`) and map the universal concepts below to the constructs of the specific framework.

---

## 1. Cross-Ecosystem Construct Matrix

| Inspection Node | Node.js / TS (Express, NestJS, Fastify, Next.js) | Python (Django, FastAPI, Flask) | Java / Kotlin (Spring Boot) | .NET (ASP.NET Core) | Go (net/http, Gin, Echo) | PHP (Laravel, Symfony) | Ruby (Rails) | Rust (Axum, Actix-web) |
|---|---|---|---|---|---|---|---|---|
| **Entry point & global middleware** | `main.ts`, `app.ts`, `middleware.ts`, `app.use(...)` | `settings.py`, `MIDDLEWARE`, `FastAPI()` | `SecurityFilterChain`, `@Configuration` | `Program.cs`, `Startup.cs`, `app.Use*` | `main.go`, `r.Use(...)` | `Kernel.php`, `bootstrap/app.php` | `config/application.rb`, `config/environments/*` | `main.rs`, `Router::layer`, `App::wrap` |
| **Routes & controllers** | `@Controller`, `router.get/post`, `app/**/route.ts`, `'use server'` | `urls.py`, `@app.get/post`, `views.py` | `@RestController`, `@RequestMapping`, `@GetMapping` | `[ApiController]`, `[HttpGet/Post]`, `MapGet` | `r.GET/POST`, `http.HandleFunc` | `routes/web.php`, `routes/api.php`, `#[Route]` | `config/routes.rb`, `ApplicationController` | `Router::route`, `#[get/post]`, `web::resource` |
| **Access control (Guards / Filters)** | `@UseGuards`, auth middleware | `@login_required`, `Depends(...)`, `permission_classes` | `@PreAuthorize`, `@Secured`, `SecurityFilterChain` | `[Authorize]`, `[AllowAnonymous]`, Policies | auth middleware on route group | `middleware('auth')`, Gates, Policies | `before_action :authenticate_*`, Pundit/CanCanCan | Extractor / Tower Layer / `FromRequestParts` |
| **Schemas & input validation (DTO)** | `class-validator`, `zod`, `joi`, `ValidationPipe` | `Pydantic` (`BaseModel`), `Serializer`, `Form` | `@Valid`, `jakarta.validation` (`@NotNull`, `@Size`) | DataAnnotations, `FluentValidation` | `validator/v10`, `ShouldBindJSON` | `FormRequest`, `$request->validate()` | Strong Parameters (`params.require.permit`) | `serde` (`deny_unknown_fields`), `validator`, `garde` |
| **Database layer & raw queries (Raw SQL)** | `$queryRaw`, `$executeRaw`, `sequelize.query`, `knex.raw` | `cursor.execute`, `RawSQL`, `.raw()`, `text()` | `JdbcTemplate.query`, `createNativeQuery`, `@Query(nativeQuery=true)` | `FromSqlRaw`, `ExecuteSqlRaw`, `SqlCommand` | `db.Query`, `db.Exec`, `gorm.Raw` | `DB::raw`, `DB::select`, `whereRaw` | `find_by_sql`, `where("...")`, `connection.execute` | `sqlx::query(&format!(...))`, `Statement::from_string` |
| **OS / interpreter execution** | `child_process.exec/spawn`, `eval`, `new Function` | `subprocess.*(shell=True)`, `os.system`, `eval`, `exec` | `Runtime.exec`, `ProcessBuilder`, `ScriptEngine` | `Process.Start` | `exec.Command("sh", "-c", ...)` | `exec`, `shell_exec`, `system`, `proc_open`, `eval` | `system`, `` `...` ``, `Open3`, `eval`, `send` | `std::process::Command::new("sh").arg("-c")` |
| **Outbound HTTP requests (SSRF)** | `fetch`, `axios`, `got`, `http.request` | `requests`, `httpx`, `urllib.request`, `aiohttp` | `HttpClient`, `RestTemplate`, `WebClient` | `HttpClient` | `http.Get`, `http.Client` | `Http::get`, `curl_exec`, `file_get_contents` | `Net::HTTP`, `Faraday`, `HTTParty` | `reqwest::Client`, `ureq`, `hyper` |
| **Templating (SSTI)** | EJS, Handlebars, Nunjucks, Pug | Jinja2, Mako, Django Templates | Thymeleaf, FreeMarker, Velocity, SpEL | Razor | `html/template`, `text/template` | Blade, Twig | ERB, Slim, Haml | `Tera`, `Askama`, `Handlebars` |
| **Unsafe client-side rendering (XSS)** | `dangerouslySetInnerHTML`, `bypassSecurityTrust*`, `v-html`, `innerHTML` | `\|safe`, `mark_safe` | `th:utext` | `@Html.Raw` | `template.HTML(...)` | `{!! $var !!}`, `\|raw` | `raw`, `.html_safe` | `\|safe` (Tera/Askama) |
| **Deserialization / Memory** | `node-serialize`, `js-yaml.load` (legacy) | `pickle`, `yaml.load` (without `SafeLoader`), `marshal` | `ObjectInputStream.readObject`, `XMLDecoder`, Jackson polymorphic | `BinaryFormatter`, `NetDataContractSerializer`, `TypeNameHandling` | `gob`, custom unmarshalers | `unserialize`, Phar | `Marshal.load`, `YAML.load` | `unsafe` blocks, `bincode`/`rmp-serde` with untrusted size |

---

## 2. Backend and API (Core Nodes)

### Entry Points and Routing
- **Global configuration**: API prefix settings, CORS, security headers, validation pipes/interceptors, global authorization guards, and error handlers. This is where protections are most often weakened globally.
- **Route declarations**: all public and private HTTP methods (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`). For every route, verify authentication, authorization, and a strict input schema.
- **Auth-bypass decorators/annotations** (`@Public`, `@AllowAnonymous`, `@SkipAuth`, `permission_classes = [AllowAny]`): verify that no sensitive or state-changing routes are marked with them.

### Authentication and Access Control (AuthN / AuthZ)
- **Route-level access control**: presence of middleware/guard/filter on all private and state-changing operations.
- **BOLA / IDOR**: places where a resource or user identifier is taken from request parameters (`params`, `query`, `body`) and used to fetch/modify a record without verifying ownership (`ownerId === currentUser.id`) or tenant membership.
- **BFLA (function-level access)**: administrative and privileged operations must explicitly verify roles/privileges on the server rather than relying on hidden UI buttons.
- **Tokens and sessions**: signing algorithm, expiration (`exp`), issuer (`iss`), and audience (`aud`) validation, absence of hardcoded secrets, session ID regeneration on login, and proper server-side invalidation on logout.

### Input Validation and Mass Assignment
- Incoming data structures must be validated against a strict schema that strips or rejects undeclared fields (field allowlisting).
- Directly binding a request body to a database model or entity (`Object.assign(entity, req.body)`, `Model.create(req.body)`, `update_attributes(params)`) without field filtering allows overwriting privileged attributes (`role`, `isAdmin`, `balance`, `isVerified`, `tenantId`).

### Injections and Data Handling
- **SQL / NoSQL / ORM Operator Injection**: string concatenation or interpolation of user input in database queries, dynamic column names and sort order (`ORDER BY`) without an allowlist, and passing unvalidated JSON objects/dictionaries directly into ORM filters (e.g., `{"$ne": null}` in Mongo, `where: { token: req.body.token }` with `{"not": null}`/`{"startsWith": "..."}` in Prisma/Sequelize, or `Model.objects.filter(**request.data)` with `__regex`/`__startswith` in Django ORM).
- **Command execution and eval**: passing unvalidated parameters to an OS shell or dynamic expression evaluator.
- **File operations (Path Traversal / Zip Slip)**: constructing file paths from user input without canonicalization and verifying containment within an allowed base directory; inspect both file read/write operations and archive extraction.

### Outbound Requests (SSRF)
- Any feature accepting a URL, domain, or webhook from a user (link previews, import-by-URL, avatar fetching, integrations, HTML-to-PDF conversion) must:
  1. validate the scheme (`http`/`https`) and host against an allowlist;
  2. block private, loopback, link-local, CGNAT, and cloud metadata ranges in both IPv4 (`0.0.0.0/8`, `127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16` including `169.254.169.254`, `100.64.0.0/10`) and IPv6 (`::1`, `fc00::/7`, `fe80::/10`, IPv4-mapped `::ffff:0:0/96`);
  3. defend against **DNS rebinding** (resolve the domain name to an IP once, validate that IP against the blocklist, and connect directly to the validated IP) and avoid automatically following HTTP redirects (`301`/`302`/`307`/`308`) without re-validating the target address.

### Configuration and Resilience
- **CORS**: allowing arbitrary origins (`*`, reflecting the `Origin` header, allowing `Origin: null`, or flawed `startsWith`/`endsWith`/unescaped-dot regex checks) combined with `Access-Control-Allow-Credentials: true`.
- **Security headers and cookies**: presence of `Strict-Transport-Security`, `Content-Security-Policy` (`frame-ancestors`), `X-Content-Type-Options: nosniff`, `Referrer-Policy`, `X-Frame-Options`, and `Cache-Control: no-store` on private responses; presence of `HttpOnly`, `Secure`, `SameSite` flags (and `__Host-`/`__Secure-` prefixes) on session cookies.
- **Resource limits**: limits on request body size, uploaded file size, JSON nesting depth, and request rates on sensitive routes (login, registration, account recovery, OTP dispatch, expensive reports, paid LLM calls).
- **Secrets**: absence of API keys, passwords, and private certificates in source code, commit history (`git log`), configuration files, Docker images (check `.dockerignore` when `COPY . .` is used), and client bundles.

---

## 3. Conditional Modules (Check When Present in the Project)

### 3a. OAuth 2.0 / OIDC / SAML / SSO
- **Account linking**: linking an external profile to a local account by email without checking whether the provider verified the email (`email_verified`) or without proving ownership of the local account.
- **`redirect_uri` / `callbackURL`**: strict exact-match validation against an allowlist of registered URLs, with no dynamic overrides from request parameters.
- **`state` and `PKCE`**: mandatory validation binding `state` to the user session and enforcing PKCE for the authorization code flow.
- **Provider token verification**: cryptographic verification of signature, expiration, `iss`, `aud`, and `nonce` on `id_token` / SAML Assertions.
- **Token delivery to the client**: never passing `access_token` or `refresh_token` in URL query strings (leaks via browser history, server logs, and the `Referer` header).

### 3b. WebSocket / Real-Time Gateways
- **Connection authentication**: validating the token or session during the handshake and checking `Origin`.
- **Per-message authorization**: enforcing separate permission checks for each event type and command rather than only at connection setup.
- **Channel and room isolation**: verifying user permissions before subscribing to a channel/room containing resources of other users or tenants.
- **Validation and rate limits**: validating incoming message schemas and throttling message frequency per client.

### 3c. GraphQL
- **Introspection and IDE in production**: disabling schema introspection and built-in playgrounds in production unless the API is intentionally public.
- **Resolver- and field-level authorization**: enforcing permission checks in every query/mutation and inside nested field resolvers that could otherwise bypass root query checks.
- **Complexity limits**: enforcing limits on query nesting depth, query cost, and alias/batching counts within a single HTTP request.
- **Error handling**: ensuring stack traces and internal database details do not leak in the response `extensions` block.

### 3d. Template Engines, XML, and Object Merging
- **XXE**: when parsing XML, SOAP, SVG, or XML-based office documents, external entities and DTDs must be explicitly disabled in parser settings.
- **SSTI**: user data must be passed into templates strictly as variable context, never concatenated into the template source string prior to compilation.
- **Prototype Pollution (JS/TS)**: deep recursive merging of user-controlled JSON objects without filtering `__proto__`, `constructor`, and `prototype` keys.

### 3e. Incoming Webhooks and Payment Callbacks
- **Signature verification**: verifying the provider's HMAC/cryptographic signature over the raw request body using constant-time comparison before executing business logic.
- **Replay protection and idempotency**: enforcing an acceptable `timestamp` tolerance window and atomically recording each unique event identifier (`event_id`).

### 3f. LLM / AI Agent Integrations
- **Context separation and RAG**: filtering retrieved documents and conversation history by `userId`/`tenantId` on the server before prompt construction.
- **Output handling and Tool Calling security**: sanitizing HTML/Markdown in model responses prior to rendering; enforcing server-side authorization for the current user whenever the model invokes functions or tools.

### 3g. File Storage (S3-Compatible / Presigned URLs)
- **Presigned URLs**: short expiration time (TTL), bound to a specific object key, HTTP method (`GET` vs `PUT`), and expected `Content-Type`/file size.
- **Bucket access permissions**: no public read/write access on private buckets; verify by requesting direct unsigned object URLs.
- **Safe delivery of user files**: enforcing `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff` (or serving from an isolated sandbox domain) to prevent Stored XSS via uploaded `.html`, `.svg`, or `.xml` files.

### 3h. Multi-Tenancy (Cross-Tenant Isolation in B2B/SaaS)
- **Query isolation**: all queries, mutations, searches, exports, and background jobs must filter data by `tenantId` / `organizationId` derived from the server-side authentication context rather than from the request body or an unverified header without checking user membership in that tenant.
- **Caches and queues**: server cache keys and queued background payloads must scope data by tenant identifier.

### 3i. SSR / Fullstack Frameworks (Next.js, Nuxt, Remix, SvelteKit) and BaaS (Supabase, PostgREST, Firebase)
- **Server Actions (`'use server'` in Next.js / form actions in SvelteKit/Remix)**: every exported function becomes a public HTTP POST endpoint invokable directly without the UI; verify server-side session/permission checks and strict argument validation inside every function.
- **Bypassing `layout` and `middleware` checks**: checking authorization solely inside `layout.tsx` does not protect API Route Handlers (`app/api/**/route.ts`) or Server Actions; authorization must be enforced in the Data Access Layer and every handler. Also verify protection against spoofing internal proxy/middleware headers (`x-middleware-subrequest`).
- **Field leakage in SSR/RSC serialization (`__NEXT_DATA__`, RSC Flight payload, `window.__NUXT__`)**: passing a full database user/entity object from a Server Component to a Client Component serializes all fields (`passwordHash`, `secret`, internal flags) into the HTML response even if the component renders only a display name.
- **BaaS and Row Level Security (Supabase / PostgREST / Firebase)**: when a public client key (`NEXT_PUBLIC_SUPABASE_ANON_KEY`) is used, verify that `RLS` is enabled on all tables with proper `SELECT/INSERT/UPDATE/DELETE` policies, and ensure the privileged service key (`SUPABASE_SERVICE_ROLE_KEY`) never leaks into client code.

---

## 4. Frontend and Client Side

- **Contextual escaping and DOM XSS**: locate places where built-in framework escaping is explicitly bypassed or where data from `location`, `postMessage`, or browser storage flows directly into DOM sinks (`innerHTML`, `outerHTML`, `document.write`, `eval`).
- **Secrets in client bundles**: inspect environment variables bundled into client builds (`VITE_*`, `NEXT_PUBLIC_*`, `REACT_APP_*`, `environment.*.ts`) to ensure no private keys or server tokens are exposed.
- **Token and sensitive data storage**: evaluate `localStorage`/`sessionStorage` usage versus `HttpOnly; Secure; SameSite` cookies; verify state cleanup on logout.
- **Client-side routing**: client-side role checks (`RouteGuard`, `canActivate`, private SPA routes) exist strictly for UX and must always be backed by server-side enforcement.

---

## 5. Data Layer and Infrastructure

- **Database response serialization**: user and entity models must never expose password hashes, MFA secrets, reset tokens, or internal metadata in API responses; use explicit field selection or output DTOs.
- **Containers and orchestration (`Dockerfile`, `docker-compose.yml`, K8s manifests)**: avoid running containers as `root`, keep database and internal queue ports unexposed externally, and eliminate default passwords and hardcoded secrets.
- **Dependencies (SCA)**: audit the dependency tree using the ecosystem's native vulnerability scanner and verify that a committed lockfile is present.

---

## 6. Framework-Specific Pitfalls and Search Patterns (Phase 1)

When analyzing a specific stack, watch out for its characteristic configuration pitfalls and run targeted search patterns (`rg` / `grep -rn`):

### Node.js / TypeScript (NestJS, Express, Fastify, Angular, React, Prisma)
- **NestJS**: a global `ValidationPipe` without `whitelist: true, forbidNonWhitelisted: true` enables Mass Assignment; `@UseGuards` applied on a controller or GraphQL `@Resolver` but omitted on an individual handler, `@ResolveField`, or WebSocket `@SubscribeMessage`; `@Public()` / `@SkipAuth()` decorators placed on state-changing routes.
- **Prisma**: `$queryRaw` / `$executeRaw` with tagged templates `` $queryRaw`... ${id}` `` is parameterized and safe, whereas `$queryRawUnsafe` / `$executeRawUnsafe` or string concatenation is vulnerable to SQLi; returning models without `select`/`omit` leaks `passwordHash`, `refreshToken`, and `twoFactorSecret`.
- **Angular / React / Vue**: `bypassSecurityTrustHtml`/`bypassSecurityTrustScript`/`bypassSecurityTrustUrl` (`DomSanitizer`), `dangerouslySetInnerHTML`, or `v-html` without `DOMPurify`; secrets in `environment.prod.ts` / `NEXT_PUBLIC_*` / `VITE_*`; role checks enforced solely in client-side `canActivate`.
- **Search patterns**:
  ```bash
  rg -n "\$queryRaw|\$executeRaw|sequelize\.query|knex\.raw"
  rg -n "exec\(|execSync\(|spawn\(|eval\(|new Function"
  rg -n "bypassSecurityTrust|dangerouslySetInnerHTML|v-html|innerHTML"
  rg -n "@UseGuards|@Public|@SkipAuth|enableCors|origin:\s*['\"\*]|origin:\s*true"
  rg -n "rejectUnauthorized:\s*false|ignoreExpiration:\s*true"
  rg -n "merge\(|defaultsDeep|__proto__|prototype\["
  ```

### Python (Django, FastAPI, Flask, SQLAlchemy)
- **Django / DRF**: `permission_classes = [AllowAny]` or missing `get_queryset()` scoped to the current user/tenant; `extra()`, `RawSQL`, `.raw()`, `mark_safe`, and the `|safe` template filter; `DEBUG = True` and `CORS_ALLOW_ALL_ORIGINS = True` in `settings.py`.
- **FastAPI / Pydantic**: endpoints missing `Depends(get_current_user)`; returning ORM models directly without `response_model` (leaking hashes and internal fields); `render_template_string(user_input)` in Flask/Jinja2 (SSTI).
- **Search patterns**:
  ```bash
  rg -n "raw\(|RawSQL|cursor\.execute|text\("
  rg -n "subprocess\.|os\.system|os\.popen|eval\(|exec\(|pickle\.loads|yaml\.load\("
  rg -n "mark_safe|\|safe|render_template_string|verify\s*=\s*False"
  rg -n "AllowAny|csrf_exempt|CORS_ALLOW_ALL_ORIGINS"
  ```

### Java / Kotlin (Spring Boot, Hibernate / JPA)
- **Spring Security**: overly broad `permitAll()` prefixes in `SecurityFilterChain`, disabled CSRF with cookie-based sessions, missing `@PreAuthorize` / `@Secured` on controller methods; `@Query(value = "...", nativeQuery = true)` with concatenation, `JdbcTemplate` with raw strings; `SpelExpressionParser` on user input; externally exposed Actuator endpoints (`/actuator/env`, `/actuator/heapdump`).
- **Search patterns**:
  ```bash
  rg -n "createNativeQuery|nativeQuery\s*=\s*true|JdbcTemplate"
  rg -n "Runtime\.getRuntime\(\)\.exec|ProcessBuilder|SpelExpressionParser|ObjectInputStream|XMLInputFactory"
  rg -n "permitAll\(\)|@CrossOrigin|th:utext|management\.endpoints\.web\.exposure"
  ```

### Go, .NET, PHP, Ruby, Rust (Key Markers)
- **Go**: `db.Query`/`db.Exec`/`gorm.Raw` with `fmt.Sprintf`, `template.HTML(...)`, `InsecureSkipVerify: true`, `exec.Command("sh", "-c", ...)`.
- **.NET**: `FromSqlRaw` / `ExecuteSqlRaw` with unparameterized string interpolation, `[AllowAnonymous]`, `@Html.Raw(...)`, `BinaryFormatter` / `TypeNameHandling.All`.
- **PHP (Laravel/Symfony)**: `DB::raw` / `whereRaw` with string interpolation, `$guarded = []` (Mass Assignment), `{!! $var !!}` / `|raw`, `unserialize()`, `shell_exec`/`exec`.
- **Ruby on Rails**: `where("... #{params[:x]}")`, `find_by_sql`, `params.permit!`, `.html_safe` / `raw`, `YAML.load` / `Marshal.load`, `skip_before_action :verify_authenticity_token`.
- **Rust (Axum/Actix/SQLx/SeaORM)**: `sqlx::query(&format!(...))`, `Statement::from_string`, `unsafe` blocks, missing `#[serde(deny_unknown_fields)]` on sensitive DTOs, the `|safe` filter in Tera/Askama templates, `danger_accept_invalid_certs(true)` in `reqwest`.
