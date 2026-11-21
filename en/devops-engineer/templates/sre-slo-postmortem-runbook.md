# Reference SRE Templates: Multi-Window Burn Rate Alerting, Runbook, and Blameless Postmortem

---

## 1. Prometheus Rules: Multi-Window, Multi-Burn-Rate (SLO = 99.9%, Error Budget = 0.1%)

> **CRITICAL RULE:**
> - Paging the on-call engineer (`severity: critical`) is permitted ONLY when the error budget burn rate simultaneously exceeds the threshold across **both the long and short windows** (`1h` + `5m` at `14.4x`, or `6h` + `30m` at `6x`).
> - Every alert rule must include `annotations.runbook_url` and `annotations.dashboard_url`.
> - Resource-level signals (node CPU, container throttling) belong in `severity: warning` (ticket / diagnostic signal).

```yaml
groups:
  - name: payments-sli-recording-rules
    interval: 30s
    rules:
      # 5xx error ratio across 5m, 30m, 1h, and 6h windows (Availability SLI Error Ratio)
      # The `or 0 * ...` pattern guarantees returning 0 (instead of an empty vector) when there are zero 5xx responses,
      # while the `> 0` denominator filter prevents division by zero without distorting low-traffic services (RPS < 1)
      - record: job:http_requests_error_ratio:rate5m
        expr: |
          (
            sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod", status=~"5.."}[5m]))
            or
            0 * sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[5m]))
          )
          /
          (sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[5m])) > 0)

      - record: job:http_requests_error_ratio:rate30m
        expr: |
          (
            sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod", status=~"5.."}[30m]))
            or
            0 * sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[30m]))
          )
          /
          (sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[30m])) > 0)

      - record: job:http_requests_error_ratio:rate1h
        expr: |
          (
            sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod", status=~"5.."}[1h]))
            or
            0 * sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[1h]))
          )
          /
          (sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[1h])) > 0)

      - record: job:http_requests_error_ratio:rate6h
        expr: |
          (
            sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod", status=~"5.."}[6h]))
            or
            0 * sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[6h]))
          )
          /
          (sum by (namespace, service) (rate(http_requests_total{namespace="payments-prod"}[6h])) > 0)

  - name: payments-slo-burn-rate-alerts
    rules:
      # 1. CRITICAL (Page): Fast Burn 14.4x (consumes 2% of the monthly error budget in 1 hour)
      # At SLO 99.9% (budget 0.001), threshold = 14.4 * 0.001 = 0.0144 (1.44% error ratio)
      - alert: PaymentsSLOFastBurnCritical
        expr: |
          job:http_requests_error_ratio:rate1h{namespace="payments-prod"} > (14.4 * 0.001)
          and
          job:http_requests_error_ratio:rate5m{namespace="payments-prod"} > (14.4 * 0.001)
        for: 2m
        labels:
          severity: critical
          slo: availability
        annotations:
          summary: "[CRITICAL] {{ $labels.service }}: fast Error Budget burn (14.4x)"
          description: "5xx error ratio exceeded 1.44% simultaneously over 1h and 5m (current: {{ $value | humanizePercentage }}). At this pace, the entire 30-day budget will be exhausted in 50 hours."
          runbook_url: "https://runbooks.internal/payments/slo-fast-burn"
          dashboard_url: "https://grafana.internal/d/payments-red/payments-slo-overview"

      # 2. CRITICAL (Page): Medium Burn 6x (consumes 5% of the monthly error budget in 6 hours)
      - alert: PaymentsSLOMediumBurnCritical
        expr: |
          job:http_requests_error_ratio:rate6h{namespace="payments-prod"} > (6 * 0.001)
          and
          job:http_requests_error_ratio:rate30m{namespace="payments-prod"} > (6 * 0.001)
        for: 5m
        labels:
          severity: critical
          slo: availability
        annotations:
          summary: "[CRITICAL] {{ $labels.service }}: sustained Error Budget burn (6x)"
          description: "5xx error ratio exceeded 0.6% over both 6h and 30m windows."
          runbook_url: "https://runbooks.internal/payments/slo-fast-burn"
          dashboard_url: "https://grafana.internal/d/payments-red/payments-slo-overview"

      # 3. CRITICAL (Page): Latency SLO Burn (p99 > 2.5s simultaneously on 1h and 5m)
      - alert: PaymentsLatencySLOBurnCritical
        expr: |
          histogram_quantile(0.99, sum by (le, service) (rate(http_request_duration_seconds_bucket{namespace="payments-prod"}[5m]))) > 2.5
          and
          histogram_quantile(0.99, sum by (le, service) (rate(http_request_duration_seconds_bucket{namespace="payments-prod"}[1h]))) > 2.0
        for: 3m
        labels:
          severity: critical
          slo: latency
        annotations:
          summary: "[CRITICAL] {{ $labels.service }}: Latency SLO degradation (p99 > 2.5s)"
          runbook_url: "https://runbooks.internal/payments/high-latency-triage"
          dashboard_url: "https://grafana.internal/d/payments-red/payments-slo-overview"

      # 4. WARNING (Ticket / Diagnostic): Container CPU throttling (common root cause of p99 spikes)
      - alert: PaymentsContainerCPUThrottlingWarning
        expr: |
          sum by (namespace, pod, container) (rate(container_cpu_cfs_throttled_periods_total{namespace="payments-prod", container!="", container!="POD"}[5m]))
          /
          sum by (namespace, pod, container) (rate(container_cpu_cfs_periods_total{namespace="payments-prod", container!="", container!="POD"}[5m])) > 0.25
        for: 10m
        labels:
          severity: warning
        annotations:
          summary: "[WARNING] Pod {{ $labels.pod }} (container {{ $labels.container }}) is experiencing CPU throttling (> 25%)"
          runbook_url: "https://runbooks.internal/k8s/cpu-throttling"
          dashboard_url: "https://grafana.internal/d/k8s-pods/pod-resources"
```

---

## 2. Operational Runbook Template (On-Call Alert Response Guide)

```markdown
# Runbook: PaymentsSLOFastBurnCritical / PaymentsLatencySLOBurnCritical

## 1. 2-Minute Triage (Pinpointing the Failure Point)
1. Check recent deployments and config changes (within the last 30 minutes):
   `kubectl rollout history deployment/payment-service -n payments-prod`
2. Check pod statuses, restarts, and OOM events:
   `kubectl get pods -n payments-prod -o wide`
   `kubectl get events -n payments-prod --sort-by='.lastTimestamp' | tail -n 20`
3. Check the downstream dependencies dashboard (DB, connection pooler, external payment gateways):
   - If `upstream_response_time` to the acquiring bank spiked -> external gateway degradation.
   - If `PgBouncer` pool shows `cl_waiting > 0` -> database bottleneck or lock contention.

## 2. Immediate Mitigation (Restore Service First!)
- **Scenario A: Degradation started immediately after a release** -> Immediate rollback:
  `kubectl rollout undo deployment/payment-service -n payments-prod`
  `kubectl rollout status deployment/payment-service -n payments-prod --timeout=120s`
- **Scenario B: A subset of pods hung/degraded (no recent release)** -> Zero-downtime rolling restart (respecting PDB and Readiness):
  `kubectl rollout restart deployment/payment-service -n payments-prod`
- **Scenario C: Traffic surge / worker exhaustion** -> Scale out replicas:
  `kubectl scale deployment/payment-service -n payments-prod --replicas=12`
```

---

## 3. Blameless Postmortem Template (Incident Review Report Without Blame)

```markdown
# Postmortem: [Incident ID] Payment Service Degradation [Date]

- **Severity:** SEV-1 / SEV-2
- **Incident Commander:** @ic_handle
- **Status:** Completed, Action Items Scheduled

## 1. Executive Summary & Business / SLI / SLO Impact
- **Incident Window:** YYYY-MM-DD HH:MM – HH:MM UTC (total duration: XX min).
- **User Impact:** elevated payment processing latency (p99 rose from 120 ms to 3.0 s), X.X% of requests failed with HTTP 502/504 (~N transactions affected).
- **SLO and Error Budget Impact:**
  - Target Availability SLO: `99.9%` (monthly error budget: `43.2 min`).
  - Budget consumed during incident: **XX.X% of monthly Error Budget** (remaining budget: YY.Y%).
- **Operational Response Metrics (SRE Metrics):**
  - **MTTD (Time to Detect):** X min (from degradation onset to alert firing).
  - **MTTM (Time to Mitigate):** Y min (from alert firing to SLI recovery via rollback/mitigation).
  - **MTTR (Time to Resolve):** Z min (until full remediation of the underlying root cause).

## 2. Minute-by-Minute Timeline (UTC)
- **HH:MM** — [Trigger event: release deployment / traffic spike / upstream dependency failure].
- **HH:MM** — `PaymentsSLOFastBurnCritical` alert fires; on-call SRE joins incident channel.
- **HH:MM** — Fault isolated via OpenTelemetry traces and DB connection pool metrics.
- **HH:MM** — Mitigation executed (`kubectl rollout undo` / traffic failover).
- **HH:MM** — p99 latency and 2xx success ratio return within SLO bounds.

## 3. Blameless Root Cause Analysis ("5 Whys")
> Note: Under SRE standards, human error is never treated as a root cause. We look for systemic gaps in automation, testing, and architectural guardrails.

1. **Why did users receive HTTP 502/504 errors?** — Service workers exhausted their connection pool and exceeded the load balancer response timeout.
2. **Why was the connection pool exhausted?** — Outbound calls to an external API / DB hung indefinitely without an explicit client timeout (`context.WithTimeout`).
3. **Why did code missing a timeout reach production?** — No static analysis (SAST/linter) rule enforced client timeouts, and staging lacked upstream-degradation load/chaos tests.
4. **Why did the rollout impact 100% of traffic immediately?** — Standard RollingUpdate was used instead of progressive Canary delivery with automated SLI-based rollback.
5. **Why didn't the degradation self-heal automatically?** — Both a Circuit Breaker and an automated rollback controller (Argo Rollouts) were absent.

## 4. What Went Well / Where Blind Spots Existed
- **What helped:** low-latency log and trace ingestion, and a pre-tested one-command rollback procedure.
- **What needs improvement:** noisy node-CPU alerts failed to signal p99 latency degradation; automated Canary gating was missing.

## 5. Systemic Engineering Action Items
| ID | Type (Prevent / Detect / Mitigate) | Engineering Guardrail | Owner | Priority | Due Date |
|---|---|---|---|---|---|
| AI-1 | **Prevent** | Enforce mandatory HTTP/DB client timeouts + Circuit Breaker + CI Semgrep rule | @backend-lead | P0 | YYYY-MM-DD |
| AI-2 | **Detect** | Migrate alerting to Multi-Window SLO Burn Rate (14.4x / 6x) and add CFS CPU Throttling alert | @sre-team | P0 | YYYY-MM-DD |
| AI-3 | **Mitigate** | Configure Canary progressive delivery (5% -> 25% -> 100%) with auto-rollback on 5xx > 1% | @devops-team | P1 | YYYY-MM-DD |
```
