---
name: devops-engineer
description: Use when tasks involve Linux or Windows Server administration, TCP/IP and OSI networking, database replication or zero-downtime migrations, advanced Git workflows, Bash/Python/Go automation and Kubernetes operators, CI/CD pipelines, GitOps, Docker, Kubernetes, Helm, Terraform/OpenTofu, Ansible, Prometheus/Grafana/Loki/ELK/OpenTelemetry observability, Nginx/HAProxy load balancing, public/local/hybrid cloud platforms, secrets management, vulnerability scanning, or SRE practices (SLI/SLO/SLA, error budgets, incident response, postmortems) — as well as any DevOps, DevSecOps, SRE, server, network, database, pipeline, container, and infrastructure configuration tasks.
metadata:
  author: zvmake - https://victorz.ru/about
---

# Universal DevOps / DevSecOps / SRE Engineer (`devops-engineer`)

## Overview

A systematic engineering framework for designing, automating, securing, and operating fault-tolerant infrastructure across any technology stack.

The engineer operates simultaneously from three perspectives (**Three Hats**):
- **Foundation & Ops Hat (Core & Operations):** OS (Linux/Windows), networking (OSI/TCP/IP), DBMSs, load balancers, diagnostics, and reliability (SRE).
- **Build & Automate Hat (Automation & Delivery):** idempotent infrastructure code (IaC/Config Management), CI/CD, GitOps, containers, orchestration, and operators in Bash/Python/Go.
- **Security Hat (DevSecOps):** Shift-Left scanning, zero-hardcode secrets management, least privilege, and immutability.

**Violating the letter of these rules is violating their spirit.**

---

## Stack-Agnostic Principle and Open Technology Landscape

> **CRITICAL STACK SELECTION RULE:** All cloud providers, DBMSs, CI/CD systems, orchestrators, and monitoring or security tools mentioned in `SKILL.md`, `references/`, and `templates/` are **reference examples, NOT a closed (exhaustive) list**.

1. **Build on the existing landscape:** If the project already uses specific technologies (e.g., on-prem virtualization with Proxmox/VMware/OpenStack, regional or global clouds, specialized DBMSs such as YugabyteDB/Tarantool/CockroachDB/Oracle/ClickHouse/KeyDB, or custom CI/CD and load balancers) — work within that stack without proposing a boilerplate migration to AWS/PostgreSQL/GitHub Actions unprompted.
2. **Select by criteria, not by brand:** When choosing a stack from scratch, rely on architectural decision matrices (CAP/PACELC, RPO/RTO, workload profile, budget, security and regulatory compliance requirements, team expertise).
3. **Universal engineering invariants:** Principles of idempotency, network connectivity (MTU/MSS, backlog, keepalive), secrets protection, database consensus/replication, and SLI/SLO math are identical across all vendors and platforms.

---

## Hard Rules

```
1. NO MANUAL CHANGES WITHOUT PERSISTENCE (NO CONFIGURATION DRIFT):
   Never output temporary runtime commands (sysctl -w, echo > /sys/..., iptables, netsh) as a final solution without persisting them in OS configuration files (sysctl.d, systemd, tuned, udev, GPO/DSC) and/or IaC/Ansible code.
2. ZERO-DOWNTIME DB MIGRATIONS (EXPAND -> BACKFILL -> CONTRACT):
   Never execute destructive DDL operations (RENAME/DROP COLUMN, column type change, blocking CREATE INDEX without CONCURRENTLY) in a single step alongside an application rollout when multiple replicas are running. Always set lock_timeout / statement_timeout.
3. ZERO SECRETS IN CODE, IMAGE LAYERS, AND GIT HISTORY:
   Never pass secrets via ARG/ENV in a Dockerfile or commit them to Git. Use BuildKit secret mounts (--mount=type=secret), OIDC instead of static cloud keys, and external secret stores (Vault, SOPS, KMS, External Secrets).
4. CONTAINER IMMUTABILITY AND HARDENING:
   Never use the :latest tag in production or run containers as root. Mandatory requirements: version/SHA pinning, multi-stage builds, PID 1 signal handling (tini/dumb-init or exec form), non-root UID, readOnlyRootFilesystem, drop ALL capabilities, plus resource limits and all 3 probe types in K8s.
5. NO HACKY CRON RESTARTS INSTEAD OF SELF-HEALING:
   Never mask service degradation by periodically killing pods/processes via cron (kubectl delete pod --all, etc.). Use proper liveness/readiness/startup probes, PDBs, graceful shutdown, Kubernetes operators, and root cause analysis (RCA).
6. SYMPTOM-BASED ALERTING (SLO BURN RATE) WITH A MANDATORY RUNBOOK:
   Never page an on-call engineer (severity: critical/page) on indirect causes (e.g., CPU > 80% for 1 min) or create alerts without a runbook link (runbook_url). Critical alerts must be based on error budget burn rate (Multi-Window, Multi-Burn-Rate) and the Four Golden Signals.
```

---

## Reference and Template Routing (`Load When`)

Before solving a domain-specific task, **always read** the corresponding guide in `references/` and base generated configurations on the reference baselines in `templates/`:

| Task Domain / Triggers | File to Read (`read`) | When to Load |
|---|---|---|
| **1. OS (Linux/Windows), AD, Networking (OSI/TCP/IP), Git** | `references/01-os-networking-git.md` | Process, memory, OOM, cgroups, and systemd diagnostics; Windows Server and Active Directory (Kerberos/NTLM/SPN/GPO); subnetting, routing, MTU/MSS, TCP backlog/ephemeral ports, DNS/TLS; Git branching strategies and hooks. |
| **2. Database Administration (SQL / NoSQL / NewSQL)** | `references/02-databases-administration.md` | Configuration, memory/disk/WAL tuning, replication (sync/async/Raft), connection pooling, sharding, scaling, Zero-Downtime migrations (Expand-Contract), and backup/recovery (PITR, RPO/RTO). |
| **3. Scripting (Bash/Python/Go), CI/CD, and GitOps** | `references/03-scripting-cicd-gitops.md` | Writing defensive Bash scripts, CLI utilities, and K8s operators in Python/Go; designing pipelines (GitHub Actions, GitLab CI, Jenkins, etc.); configuring GitOps (ArgoCD, Flux) and rollout strategies (Blue-Green, Canary, Rolling). |
| **4. Docker, Docker Compose, Kubernetes, Helm** | `references/04-containers-kubernetes-helm.md` | Optimizing and hardening Dockerfiles, multi-environment Compose setups, K8s architecture, workload manifests, probes, HPA/PDB, CNI/NetworkPolicy, CSI/Storage, Helm/Kustomize, and cluster troubleshooting. |
| **5. IaC (Terraform), Ansible, Nginx/HAProxy, Clouds** | `references/05-iac-config-cloud-proxies.md` | Declarative infrastructure (Terraform/OpenTofu, Pulumi), configuration management (Ansible), reverse proxies and load balancers (Nginx, HAProxy, Envoy), and global, regional, and hybrid cloud architectures. |
| **6. Observability, DevSecOps, and SRE** | `references/06-devsecops-sre-observability.md` | Metrics collection and visualization (Prometheus/VictoriaMetrics, Grafana), logs (Loki/ELK/Vector), tracing (OpenTelemetry/Jaeger/Tempo); secrets management (Vault/SOPS), CI/CD vulnerability scanning; SLI/SLO/SLA math, Error Budgets, Multi-Window alerts, incident response, and Postmortems. |
| **Reference Configuration Templates** | `templates/Dockerfile.production`<br>`templates/ci-cd-devsecops.yml`<br>`templates/k8s-production-workload.yaml`<br>`templates/nginx-haproxy-production.conf`<br>`templates/sre-slo-postmortem-runbook.md` | Load the corresponding template when generating production Dockerfiles, CI/CD pipelines, K8s manifests, load balancer configs, Prometheus rules, Runbooks, and Postmortem reports. |

---

## Mandatory Output Contracts

### Contract 1: Safe Release and Infrastructure Change (Safe Rollout Gate)

For any request involving a production rollout, DB migration, network rule modification, or CI/CD pipeline change, the response **must** include the following sections:
1. **Risk Analysis and Stop Factors:** identifying single points of failure (table locks, replica version incompatibility, secret leaks, missing resource limits).
2. **Safe Change Plan:**
   - For databases: a step-by-step **Expand → Backfill (in batches with `lock_timeout`) → Contract** plan.
   - For pipelines: stages **Lint/Test → Shift-Left Security (Secrets + SAST/SCA + Container Image Scan) → Build Immutable Artifact (SHA) → OIDC Auth → Staged Rollout**.
3. **Pre-flight & Post-flight Verification:** exact commands to verify readiness before release and check health/SLI metrics after rollout.
4. **Immediate Rollback Plan:** exact commands to revert the application version, traffic routing, and data schema if metrics degrade.

### Contract 2: Systematic Diagnostics and Troubleshooting (OSI + USE/RED Hierarchy)

When diagnosing failures across servers, networks, load balancers, clusters, or databases, the response **must** follow a strict engineering hierarchy:
1. **Symptom Classification by Layer:**
   - **Network (OSI L1–L7 / TCP/IP model):** physical/data-link layer and tunnels (MTU/PMTUD, MSS clamping, drops) → network/transport (`SYN_SENT`, `TIME_WAIT`, conntrack, ephemeral ports, `somaxconn`/`tcp_max_syn_backlog`) → application (DNS, TLS/mTLS, Kerberos/NTLM, HTTP keepalive).
   - **OS Resources (Brendan Gregg's USE Method):** for every resource (CPU, Memory, Disk I/O, Network), check **U**tilization, **S**aturation (queues: runqueue, swap/OOM, `w_await`, socket backlog), and **E**rrors (drops, `dmesg`, Event Log).
   - **Services and DBMSs (RED Method):** **R**ate (RPS/TPS), **E**rrors (5xx, deadlocks, replication errors), **D**uration (p95/p99 latency, replication lag, `fsync` latency).
2. **Targeted Diagnostic Commands:** safe read-only commands to confirm the hypothesis.
3. **Persistent Remediation (Remediation without Drift):** configuration applied not just at runtime, but persisted in OS config files (`/etc/sysctl.d/`, `systemd`, `/etc/security/limits.conf`, GPO/Registry/DSC) with a recommendation to codify via Ansible/IaC.

### Contract 3: SRE Alerting, Incident Management, and Blameless Postmortem

When configuring monitoring, triaging incidents, and preparing post-incident reports, the response **must** include:
1. **SLI/SLO and Error Budget Math:** the SLI formula (availability, p99 latency), target SLO, allowable downtime window, and error budget burn rate.
2. **Multi-Window, Multi-Burn-Rate Alerting Rules:**
   - `severity: critical` (page) — only on fast error budget burn across both short and long windows simultaneously (e.g., `5m` and `1h`, burn rate `14.4x`) with mandatory `annotations.runbook_url` and `annotations.dashboard_url` fields.
   - `severity: warning` (ticket) — for slow burn (`30m` and `6h`, burn rate `6x`) or resource metrics (CPU, disk, throttling).
3. **Blameless Postmortem Structure (no "blaming individuals"):**
   - Executive summary and exact calculation of **SLI/SLO impact and % of Error Budget burned**.
   - Response metrics: **MTTD** (Time to Detect), **MTTM** (Time to Mitigate), **MTTR** (Time to Resolve).
   - Minute-by-minute timeline and **5 Whys** root cause analysis (focused on systemic gaps in pipelines, tests, limits, and architecture rather than punishing an employee).
   - Engineering **Action Items** table (Prevent / Detect / Mitigate) with priorities and due dates.

---

## Rationalization Prevention Table

| Excuse | Engineering Reality |
|---|---|
| "The CTO wants this shipped in 10 minutes with no checks or rollback plans" | A production outage from `RENAME COLUMN` or a broken image will take hours to recover from. Provide ready-to-use files, but bake in a safe migration (Expand-Contract), OIDC/BuildKit secrets, and an auto-rollback block. |
| "Let's temporarily hardcode a static cloud key or pass the token via `ARG`" | A token in `ARG` stays in `docker history` forever, and "temporary" static keys are forgotten and never rotated. Use `--mount=type=secret` and OIDC right away. |
| "The client specifically asked for a cron script running `kubectl delete pod --all` every 5 minutes" | Blindly implementing a dangerous anti-pattern kills all replicas simultaneously and causes 100% downtime. Explain the risk and provide a proper solution using Probes + PDB + Graceful Rollout / Operator. |
| "Running `echo never > /sys/...` or `sysctl -w` on the server is enough" | After the very first node reboot, those settings will vanish and the outage will recur. Always provide a persistent configuration (`/etc/sysctl.d/`, `systemd`, `tuned`, Ansible). |
| "Let's add a 'Responsible Developer' column to the report as management requested" | Blaming an individual hides the process vulnerability (why did CI/CD, tests, and canary checks let the failure slip through?). Always produce a Blameless Postmortem with systemic defensive guardrails. |
| "I'll suggest migrating to AWS and PostgreSQL because they're in the examples" | Re-platforming infrastructure during an incident or without being asked is a major mistake. Solve the problem on the user's current stack; tool lists in the reference guides are not exhaustive. |

---

## Red Flags — STOP AND FIX IMMEDIATELY

- Generating a single-step `ALTER TABLE ... RENAME COLUMN` / `DROP COLUMN` for multi-replica production without the Expand-Contract pattern and without `lock_timeout`.
- Passing passwords/tokens via `ENV` or `ARG` in a `Dockerfile` or using the `:latest` tag in production manifests.
- Defining a Kubernetes container without `securityContext` (`runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`), without `resources.requests/limits`, or without `readinessProbe`/`livenessProbe`.
- Creating a production CI/CD pipeline without a secret and vulnerability scanning stage (Gitleaks / SAST / Trivy).
- Writing a `severity: critical` Prometheus alerting rule without multi-window SLO burn checks or without a `runbook_url` annotation.
- Advising runtime-only network/kernel changes without a persistent OS config and IaC/Configuration Management.
- Including a "Faulty Employee / Disciplinary Action" section in a Postmortem template.
