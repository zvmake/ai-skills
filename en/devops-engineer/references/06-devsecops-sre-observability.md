# 06. Observability, Security (DevSecOps), and Reliability (SRE)

> **Universal Principle:** The practices below apply to any monitoring stack (Prometheus, VictoriaMetrics, Thanos, Mimir, Zabbix, Datadog), logging stack (Grafana Loki, ELK / OpenSearch, ClickHouse, Graylog, FluentBit, Vector), tracing stack (OpenTelemetry, Jaeger, Grafana Tempo, Zipkin), and secrets management solution (HashiCorp Vault, OpenBao, SOPS + age/KMS, External Secrets Operator, Sealed Secrets, cloud KMS).

---

## 1. Observability: Metrics, Visualization, Logging, and Tracing

### 1.1. The Three Pillars of Observability and the Four Golden Signals

Instrument every service and infrastructure node using two complementary models:
- **RED Method (for client-facing and microservice APIs / Four Golden Signals):**
  1. **Latency:** response time distribution (`p50`, `p95`, `p99`) tracked separately for successful (`2xx`) and failed (`5xx`) requests! (Fast `500` errors returning in 1 ms skew average latency if aggregated together with `200` responses).
  2. **Traffic (Rate):** request throughput per second (RPS, TPS, gRPC calls/s, queue messages/s).
  3. **Errors:** failure rate — both explicit (HTTP `5xx`, gRPC `UNAVAILABLE`/`INTERNAL`, unhandled exceptions) and implicit (`200 OK` with an empty/corrupted payload or violated business invariant).
  4. **Saturation:** how close the system is to capacity limits (DB connection pool utilization, worker queue depth, container CPU throttling, RAM/disk utilization).
- **USE Method (for OS, hardware, storage, and networking):** **U**tilization, **S**aturation, **E**rrors (detailed in `references/01-os-networking-git.md`).

### 1.2. Metrics Collection and Visualization (Prometheus / VictoriaMetrics + Grafana)

1. **High Cardinality Prevention:**
   - **NEVER** put unbounded values into metric labels: `user_id`, `email`, `ip_address`, `request_id`, full `url` with query parameters, or raw error strings! Doing so causes a Time Series Explosion and triggers OOM crashes in Prometheus/VictoriaMetrics.
   - Restrict labels strictly to bounded enumerations: `service`, `env`, `method`, normalized route template (`/api/v1/orders/:id`), and `status_code`.
2. **Grafana Dashboard Design Principles:**
   - **Dashboard Hierarchy (Overview → Service → Instance/Pod):**
     1. Top level (SRE Executive / SLO Overview): remaining Error Budget, current Burn Rate, and Golden Signals health across all critical services.
     2. Service level (RED Dashboard): RPS, error percentage, `p50/p95/p99` latency (via `histogram_quantile`), DB/cache connection pools, pod CPU/Memory/Throttling.
     3. Node/DB level (USE Dashboard): granular host and engine metrics from `node_exporter` / `postgres_exporter`.
   - Automatically overlay vertical annotations for CI/CD deployments and firing alerts across all panels so engineers can immediately spot correlations between rollouts and regressions.

### 1.3. Logging Stack (Loki / ELK / OpenSearch / ClickHouse + Vector / FluentBit)

1. **Structured JSON Logging:**
   - Applications write logs to `stdout`/`stderr` strictly as single-line JSON containing mandatory fields: `timestamp` (ISO-8601 UTC), `level` (`ERROR`, `WARN`, `INFO`, `DEBUG`), `service`, `env`, `trace_id`, `span_id`, `message`.
2. **PII and Secret Scrubbing at the Collector Layer (Vector / FluentBit):**
   - Node-level log collectors must strip or mask tokens (`Authorization: Bearer ***`), payment card numbers (PAN), passwords, and personal data before shipping logs to central storage.
   - Configure `disk buffer` queues and `backpressure` handling on collectors so temporary Elasticsearch/Loki outages neither drop logs nor cause OOM kills on worker nodes.

### 1.4. Distributed Tracing (OpenTelemetry / Jaeger / Grafana Tempo)

- **End-to-End Context Propagation (`W3C Trace Context` — `traceparent` header):**
  - The edge load balancer (Nginx / HAProxy / Envoy) generates or propagates `traceparent` across all internal HTTP/gRPC calls, message broker headers (Kafka headers), and SQL query comments (`sqlcommenter`).
- **Tail-Based Sampling on the OpenTelemetry Collector:**
  - Instead of blindly keeping 1% of all traces at ingress (Head Sampling, which misses rare outages), use **Tail Sampling**: retain **100% of error traces (`status=ERROR`, HTTP `5xx`) and 100% of slow traces (`latency > p99`)**, alongside 1–5% of normal successful traffic.
- **Exemplars (Linking Metrics → Traces → Logs):**
  - Attach `trace_id` as an Exemplar to Prometheus histogram buckets so an on-call engineer can jump with a single click from a latency spike in Grafana directly to the exact trace in Tempo/Jaeger and its correlated log lines in Loki/OpenSearch.

---

## 2. Security (DevSecOps): Secrets Management and Vulnerability Scanning

### 2.1. Secrets Management Architecture

| Scenario | Reference Solution | Strictly Forbidden |
|---|---|---|
| **Application secrets in Kubernetes / VMs** | **HashiCorp Vault / OpenBao** + **External Secrets Operator (ESO)** or `vault-agent-injector` (dynamic secrets with TTL and auto-rotation) | Storing unencrypted `Secret` manifests in Git (base64 is encoding, not encryption!). |
| **Storing secrets in a GitOps repository** | **Mozilla SOPS** (encrypting only YAML/JSON value fields via **age** or cloud KMS) or **Sealed Secrets** | Committing `.env`, plaintext passwords in `terraform.tfvars`, or raw private SSH/TLS keys. |
| **CI/CD runner access to clouds and Vault** | **OIDC (OpenID Connect)** federation issuing short-lived job tokens (`TTL 15–30 min`) | Long-lived static credentials (`AWS_SECRET_ACCESS_KEY`, service account JSON keys) stored in CI secrets. |
| **Secrets required during Docker image builds** | `RUN --mount=type=secret,id=...` (in-memory `tmpfs` BuildKit Secret Mount) | Passing `ARG TOKEN` / `ENV TOKEN` or `COPY .npmrc` without removing it in the very same layer. |

**Incident Protocol for a Secret Leaked into Git:**
Deleting the file in a new commit (`git rm`) **DOES NOT remove the secret**, because it remains in `.git` history! Follow this exact sequence:
1. **Immediately revoke and rotate** the compromised key, password, or certificate.
2. Audit access logs associated with the leaked credential for unauthorized activity.
3. Purge repository history using `git filter-repo` and enforce pre-commit + CI secret-scanning gates (`gitleaks`).

### 2.2. Shift-Left Vulnerability Scanning Gates in CI/CD

Every pipeline enforces 5 automated security verification layers with strict blocking criteria (`Quality & Security Gate`):

| Verification Layer | Example Tools | What It Checks | Pipeline Blocking Condition (`exit 1`) |
|---|---|---|---|
| **1. Secret Scanning** | `gitleaks`, `trufflehog` | Private keys, tokens, and passwords in diffs and full Git history (`fetch-depth: 0`) | Any leaked secret detected (`> 0 findings`). |
| **2. SAST (Code)** | `semgrep`, `CodeQL`, `sonarqube`, `gosec`, `bandit` | SQLi, Command Injection, SSRF, and insecure cryptography in source code | Any `ERROR` / `CRITICAL` / `HIGH` finding. |
| **3. IaC & Manifest Scan** | `trivy config`, `checkov`, `kubeconform`, `hadolint` | Privileged containers, DB/SSH ports open to `0.0.0.0/0`, missing resource limits or health probes | Any `CRITICAL` / `HIGH` misconfiguration. |
| **4. SCA & Container Scan** | `trivy image`, `grype`, `osv-scanner` | Known CVEs in OS packages and language dependencies (`go.mod`, `package-lock.json`, `requirements.txt`) | Any `CRITICAL` or `HIGH` CVE with an upstream fix available (`--ignore-unfixed`). |
| **5. SBOM, Sign & DAST** | `syft` (SBOM), `cosign` (signing), `OWASP ZAP` / `nuclei` (DAST on staging) | Software supply-chain integrity (SLSA) and dynamic runtime probing against staging | Missing valid cryptographic image signature enforced by cluster Admission Controller (`Kyverno` / `Gatekeeper`). |

### 2.3. Cluster Admission Control and Runtime Security

1. **Policy-as-Code (Kyverno / OPA Gatekeeper):**
   CI/CD checks can be bypassed by a manual `kubectl apply`. Enforce validating Admission Controller policies inside the Kubernetes cluster itself to **physically block** pod creation whenever:
   - the image uses the `:latest` tag or lacks a valid `cosign` signature;
   - `securityContext.runAsNonRoot: true`, `readOnlyRootFilesystem: true`, or `resources.limits` are missing;
   - a container requests `privileged: true` or mounts `hostPath` / `/var/run/docker.sock`.
2. **Runtime Security (Falco / Cilium Tetragon):**
   Monitor kernel syscalls in real time via eBPF to immediately detect container compromise: interactive shell spawns (`bash`/`sh`) inside a pod, reads of `/etc/shadow`, outbound connections to anomalous external IPs, or container escape attempts.
3. **Reference Secret Delivery in Kubernetes via External Secrets Operator (ESO):**
   ```yaml
   apiVersion: external-secrets.io/v1beta1
   kind: ExternalSecret
   metadata:
     name: payment-service-db-credentials
     namespace: payments-prod
   spec:
     refreshInterval: 1h
     secretStoreRef:
       name: vault-backend
       kind: ClusterSecretStore
     target:
       name: payment-db-secret
       creationPolicy: Owner
     data:
       - secretKey: DATABASE_URL
         remoteRef:
           key: kv/data/production/payments/database
           property: connection_uri
   ```

---

## 3. Site Reliability Engineering (SRE) Principles

### 3.1. Availability Math (SLI / SLO / SLA) and Error Budgets

- **SLI (Service Level Indicator):** a precise quantitative measure of user-perceived service health.
  - *Availability SLI:* ratio of successful requests (e.g., `good_events / valid_events`, where `good` means non-`5xx` responses).
  - *Latency SLI:* fraction of requests completing faster than a target threshold (e.g., `% of requests with response time <= 250ms`).
- **SLO (Service Level Objective):** internal engineering reliability target for an SLI over a rolling window (typically 28 or 30 days), e.g., `99.9%`.
- **SLA (Service Level Agreement):** external legal contract with customers carrying financial penalties (always set looser than the internal SLO — e.g., `SLO = 99.9%` vs. `SLA = 99.5%` — giving engineering headroom to react before breaching contractual terms).
- **Error Budget:** `100% - SLO`. The allowable margin of unreliability that teams can spend on shipping features, running migrations, and conducting chaos experiments.

| Target SLO | Error Budget (%) | Allowed Downtime (30 Days) | Allowed Downtime (Per Year) | Allowed Failed Requests (per 10M reqs) |
|---|---|---|---|---|
| **99.0%** (Two Nines) | `1.0%` | `7h 12m` | `3d 15h 36m` | `100,000` errors |
| **99.5%** | `0.5%` | `3h 36m` | `1d 19h 48m` | `50,000` errors |
| **99.9%** (Three Nines) | `0.1%` | `43m 12s` | `8h 45m 36s` | `10,000` errors |
| **99.95%** | `0.05%` | `21m 36s` | `4h 22m 48s` | `5,000` errors |
| **99.99%** (Four Nines) | `0.01%` | `4m 19s` | `52m 34s` | `1,000` errors |

**Composite (End-to-End) Architecture Availability Formulas:**
- **Serial dependency ($A \to B \to C$):** $A_{\text{total}} = A_1 \times A_2 \times A_3$. (Three sequential `99.9%` services yield a combined ceiling of only $0.999^3 \approx 99.7\%$).
- **Parallel redundancy (Active-Active / independent replicas):** $A_{\text{total}} = 1 - (1 - A_1) \times (1 - A_2)$. (Two independent `99.0%` paths achieve $1 - 0.01^2 = 99.99\%$ combined availability).

### 3.2. Multi-Window, Multi-Burn-Rate Alerting

A **Burn Rate = 1x** means the service is consuming its monthly error budget at a pace that will exhaust 100% of the budget in exactly 30 days (for `SLO = 99.9%`, an error rate of `0.1%`).
Following the **Google SRE Workbook** standard, to eliminate alert flapping while catching real outages within minutes, an alert fires **only when both the long window and short window exceed the burn-rate threshold simultaneously**:

| Severity | Burn Rate | Error Threshold at `SLO = 99.9%` (`14.4 * 0.001`) | Long Window | Short Window | Time to Exhaust 30-Day Budget | Action |
|---|---|---|---|---|---|---|
| **`critical` (Page)** | **14.4x** | `> 1.44%` (`0.0144`) | `1h` | `5m` | **2% of budget in 1 hour** (100% in 50 hours) | Immediate phone/pager call to on-call + `runbook_url` |
| **`critical` (Page)** | **6.0x** | `> 0.60%` (`0.0060`) | `6h` | `30m` | **5% of budget in 6 hours** (100% in 5 days) | Page on-call engineer + `runbook_url` |
| **`warning` (Ticket)** | **1.0x – 3.0x** | `> 0.10% – 0.30%` | `24h` / `3d` | `2h` / `6h` | **10% of budget in 1–3 days** | Business-hours ticket; never wake on-call at night |

*(See `templates/sre-slo-postmortem-runbook.md` for production-ready PromQL rules.)*

### 3.3. Error Budget Release Governance Policy

- **Remaining budget > 50% (Green Zone):** all standard feature releases, architectural migrations, and Chaos Engineering experiments proceed normally.
- **Remaining budget 20% – 50% (Yellow Zone):** mandatory SRE release risk review and mandatory Canary progressive delivery.
- **Remaining budget <= 0% (Red Zone / Feature Freeze):** automatic freeze on new product feature rollouts! Only P0 security hotfixes, reliability improvements, technical debt remediation, and open Postmortem Action Items may be deployed.

### 3.4. Incident Response and Blameless Postmortems

1. **Priority #1 During an Incident Is Mitigation (Restoring Service), Not Code Debugging:**
   - Stop the bleeding first: **Roll back the release (`Rollback`) → Disable the offending Feature Flag → Shift traffic away (Failover / Drain degraded AZ) → Scale horizontally/vertically → Enable Rate Limiting / Load Shedding for non-critical traffic**.
   - Deep-dive code Root Cause Analysis (RCA) happens **after** SLIs stabilize.
2. **Major Incident Roles (SEV1 / SEV2):**
   - **Incident Commander (IC):** coordinates response, authorizes mitigation actions, tracks the timeline, and stays hands-off-keyboard during active firefighting.
   - **Operations Lead:** executes hands-on technical changes (rollbacks, scaling, DB failovers).
   - **Communications Lead:** posts regular status-page updates and keeps stakeholders and customer support informed.
3. **Blameless Postmortem Culture:**
   - **Human error is never the Root Cause of an incident.** If an engineer could bring down production with a single command or commit, the true root cause is the **absence of systemic technical guardrails** (why did CI/CD, linters, peer review, RBAC boundaries, Canary analysis, or `lock_timeout` allow that action to succeed?).
   - Postmortem documents strictly forbid fields such as "Employee at Fault" or "Penalties / Reprimands". Every postmortem concludes with concrete engineering **Action Items** categorized by type (`Prevent`, `Detect`, `Mitigate`), each assigned an owner and due date.
