# 03. Scripting, Software Engineering (Bash / Python / Go), CI/CD, and GitOps

> **Universality Principle:** The patterns in this guide apply across all CI/CD platforms (GitHub Actions, GitLab CI, Jenkins, TeamCity, Azure Pipelines, Tekton, Woodpecker, Drone) and GitOps engines (ArgoCD, Flux, werf).

---

## 1. Scripting and Automation Tooling

### 1.1. Automation Language Selection Matrix

| Task | Recommended Tool | Why |
|---|---|---|
| Short CLI command glue (< 100 lines), init scripts, deployment wrappers | **Bash / POSIX Shell** (`shellcheck`-compliant) | Available everywhere without external runtimes; ideal for command pipelines. |
| Complex logic (> 100 lines), REST/GraphQL API clients, JSON/YAML parsing, dynamic inventories, CLI utilities | **Python 3.11+** (`typer`/`argparse`, `httpx`, `pydantic`, `subprocess` without `shell=True`) | Readability, strict schema validation, comprehensive unit testing (`pytest`). |
| High-performance CLIs, Terraform/kubectl plugins, **Kubernetes Operators / Controllers**, network agents | **Go (Golang)** (`cobra`, `client-go`, `controller-runtime`, `kubebuilder`) | Compiles statically into a single zero-dependency binary; native Cloud Native ecosystem language (K8s, Docker, Terraform, and Prometheus are written in Go). |

### 1.2. Defensive Production Bash Script Standard

Every Bash script must be idempotent, protected against race conditions, clean up temporary files on exit, and never expand unquoted variables:

```bash
#!/usr/bin/env bash
# Strict mode: exit on error (-e), undefined variable (-u), or pipeline failure (-o pipefail)
set -Eeuo pipefail
IFS=$'\n\t'

readonly SCRIPT_NAME="${BASH_SOURCE[0]##*/}"
readonly LOCK_FILE="/var/lock/${SCRIPT_NAME}.lock"
TMP_DIR=""

log_info()  { printf '[%s] [INFO]  %s\n' "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" "$*" >&2; }
log_error() { printf '[%s] [ERROR] %s\n' "$(date -u +'%Y-%m-%dT%H:%M:%SZ')" "$*" >&2; }

cleanup() {
  local exit_code=$?
  if [[ -n "${TMP_DIR:-}" && -d "${TMP_DIR}" ]]; then
    rm -rf -- "${TMP_DIR}"
  fi
  if (( exit_code != 0 )); then
    log_error "Script exited with error code ${exit_code}"
  fi
}
trap cleanup EXIT

# Prevent concurrent execution (flock)
exec 9>"${LOCK_FILE}"
if ! flock -n 9; then
  log_info "Another instance of ${SCRIPT_NAME} is already running. Exiting."
  exit 0
fi

TMP_DIR="$(mktemp -d)"
```

### 1.3. Developing Kubernetes Operators and Controllers (Go / Python)

When built-in Kubernetes primitives (`Deployment`, `StatefulSet`, `CronJob`) are insufficient (e.g., automating database primary failover, schema provisioning, external key rotation, or self-healing a stateful cluster based on domain metrics) — build a **Kubernetes Operator** around the **Reconcile Loop** pattern:

1. **Golden Rules of the Reconcile Loop (Go `controller-runtime` / `kubebuilder` or Python `kopf`):**
   - **Level-Triggered, Not Edge-Triggered Logic:** `Reconcile(ctx, req)` does not rely on individual event types ("created" / "updated"); instead, on every invocation it compares the cluster's current `Actual State` against the desired `Spec` in the Custom Resource and takes one idempotent step toward convergence.
   - **No Hacky Workarounds:** instead of cron jobs running `kubectl delete pod`, an operator watches pod health, custom metrics, and `PodDisruptionBudget`, performing controlled draining and replacing one node/pod at a time.
   - **Update `.status` and `Conditions`:** always record progress in `status.conditions` (`Ready`, `Degraded`, `Progressing`) and `status.observedGeneration` so external GitOps controllers (ArgoCD/Flux) accurately report resource health.
   - **Finalizers:** use finalizers to guarantee deterministic cleanup of external resources (databases, S3 buckets, DNS records) before a Custom Resource is deleted from etcd.

```go
// Idempotent Reconcile skeleton in Go (controller-runtime)
func (r *DatabaseClusterReconciler) Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error) {
    log := ctrl.LoggerFrom(ctx)

    var cluster v1alpha1.DatabaseCluster
    if err := r.Get(ctx, req.NamespacedName, &cluster); err != nil {
        return ctrl.Result{}, client.IgnoreNotFound(err)
    }

    // 1. Handle deletion via Finalizer
    if !cluster.ObjectMeta.DeletionTimestamp.IsZero() {
        return r.reconcileDelete(ctx, &cluster)
    }

    // 2. Idempotently reconcile child resources (StatefulSet, Service, PDB)
    if err := r.ensureStatefulSet(ctx, &cluster); err != nil {
        meta.SetStatusCondition(&cluster.Status.Conditions, metav1.Condition{
            Type: "Ready", Status: metav1.ConditionFalse, Reason: "SyncFailed", Message: err.Error(),
        })
        _ = r.Status().Update(ctx, &cluster)
        return ctrl.Result{RequeueAfter: 30 * time.Second}, err
    }

    return ctrl.Result{RequeueAfter: 5 * time.Minute}, nil
}
```

### 1.4. Python Automation Tools, Plugins, and K8s Operators

- **Safe CLI and Plugin Development Rules in Python (`kubectl-*`, Ansible modules, CI utilities):**
  - Invoke external commands **strictly as an argument list with `shell=False` and an explicit `timeout`**:
    `subprocess.run(["kubectl", "get", "pods", "-n", namespace, "-o", "json"], check=True, shell=False, capture_output=True, text=True, timeout=30)`.
  - Always configure cloud/cluster API calls with separate connect and read timeouts (`connect=5.0, read=15.0`) and **Exponential Backoff + Jitter** retries restricted to transient HTTP status codes (`429`, `502`, `503`, `504`).
  - Any executable binary or script on `PATH` named `kubectl-<plugin_name>` (`chmod +x`) is automatically discovered as a `kubectl <plugin_name>` subcommand.
- **Lightweight Kubernetes Operator Example in Python (`kopf`):**
  ```python
  import kopf
  import kubernetes

  @kopf.on.create("platform.internal", "v1alpha1", "databasebackups")
  @kopf.on.update("platform.internal", "v1alpha1", "databasebackups")
  def reconcile_backup(spec, name, namespace, logger, **kwargs):
      schedule = spec.get("schedule", "0 2 * * *")
      # Idempotently create/update child CronJob with ownerReference bound
      cronjob_manifest = {
          "apiVersion": "batch/v1",
          "kind": "CronJob",
          "metadata": {"name": f"backup-{name}", "namespace": namespace},
          "spec": {"schedule": schedule, "concurrencyPolicy": "Forbid", "jobTemplate": {...}},
      }
      kopf.adopt(cronjob_manifest)  # Automatic Garbage Collection when the CRD is deleted
      api = kubernetes.client.BatchV1Api()
      # Patch or create the resource...
      logger.info(f"Reconciled CronJob backup-{name}")
      return {"synced": True}
  ```

---

## 2. Continuous Integration and Delivery (CI/CD)

### 2.1. Reference Pipeline Architecture (Shift-Left DAG)

Every production pipeline should be structured as a Directed Acyclic Graph (DAG) with fast feedback loops and mandatory security gates:

```
[Stage 1: Verify & Secret Scan (< 2m)]
  ├── Gitleaks (scan commit history for secrets)
  ├── Linting & Formatting (golangci-lint / ruff / eslint / hadolint / tflint)
  └── Unit Tests (with coverage check)
          │
          ▼
[Stage 2: Security & Build (< 5m)]
  ├── SAST & SCA (Semgrep / CodeQL / Trivy fs)
  ├── Multi-stage Container Build (BuildKit + Secret Mounts, tag = Git SHA)
  └── Container Image Scan (Trivy image: block on CRITICAL/HIGH with an available fix) + SBOM (Syft) + Sign (Cosign)
          │
          ▼
[Stage 3: Staging & Integration (< 10m)]
  ├── Zero-Downtime DB Migration (Expand phase)
  ├── Deploy to Staging (GitOps commit / Helm upgrade --atomic)
  └── E2E / Smoke / Contract Tests
          │
          ▼
[Stage 4: Production Rollout (Safe Rollout Gate)]
  ├── Error Budget check and manual/automated approval gate
  ├── Progressive Delivery (Canary / Blue-Green / Rolling)
  └── Post-deploy SLI verification (auto-rollback on rising 5xx or p99 latency)
```

### 2.2. Core CI/CD Security and Speed Rules (GitHub Actions / GitLab CI / Jenkins)

1. **Zero Long-Lived Cloud Keys in CI Variables:**
   - Use federated **OIDC** authentication (`id-token: write` in GitHub Actions, `id_tokens` in GitLab CI) to exchange short-lived tokens with AWS STS, GCP Workload Identity, Azure AD, or HashiCorp Vault.
2. **Pin Action Versions and Base Images (Supply-Chain Security):**
   - In public and critical pipelines, pin third-party GitHub Actions to a full commit SHA (or a verified internal mirror tag); never reference mutable branches like `@master` / `@main`.
3. **Cache and Runner Isolation:**
   - Never share read-write build caches between untrusted PR branches and the protected `main` branch (`Cache Poisoning`).
   - Build container images on Kubernetes runners without privileged Docker-in-Docker (`--privileged`) — use **BuildKit rootless** or **Kaniko**.
4. **Reference GitLab CI Pattern (`.gitlab-ci.yml`: DAG via `needs`, `workflow:rules`, OIDC `id_tokens`):**
   ```yaml
   workflow:
     rules:
       - if: $CI_PIPELINE_SOURCE == "merge_request_event"
       - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH

   stages: [verify, build, deploy]

   gitleaks-and-lint:
     stage: verify
     image: zricethezav/gitleaks:v8.18.4
     script:
       - gitleaks detect --source . --verbose

   build-rootless:
     stage: build
     needs: ["gitleaks-and-lint"]
     image:
       name: moby/buildkit:rootless
       entrypoint: [""]
     variables:
       BUILDKITD_FLAGS: --oci-worker-no-process-sandbox
     script:
       - buildctl-daemonless.sh build --frontend dockerfile.v0 --local context=. --local dockerfile=.
         --output type=image,name=$CI_REGISTRY_IMAGE:sha-$CI_COMMIT_SHORT_SHA,push=true

   deploy-prod-oidc:
     stage: deploy
     needs: ["build-rootless"]
     rules:
       - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH
     environment:
       name: production
     id_tokens:
       VAULT_ID_TOKEN:
         aud: https://vault.internal
     script:
       - export VAULT_TOKEN=$(vault write -field=token auth/jwt/login role=ci-prod jwt=$VAULT_ID_TOKEN)
       - helm upgrade --install app ./chart -n prod --set image.tag="sha-$CI_COMMIT_SHORT_SHA" --atomic --wait
   ```

---

## 3. GitOps and Deployment Strategies (Progressive Delivery)

### 3.1. GitOps Architecture (ArgoCD / Flux)

- **Repository Separation (Code Repo vs. Config/GitOps Repo):**
  - The CI pipeline in the application repository builds, scans, and signs the immutable image `app:<git-sha>`, then updates the image tag in the GitOps repository (via commit or Pull Request) rather than running `kubectl apply` directly from the CI runner (the Pull model is more secure than the Push model because cluster admin credentials never leave the K8s perimeter).
- **GitOps Repository Structure:**
  ```
  gitops-infra/
  ├── apps/
  │   ├── base/                  # Shared Kustomize/Helm application manifests
  │   └── overlays/
  │       ├── dev/               # Replica, resource, and ingress patches for dev
  │       ├── staging/           # Staging configuration
  │       └── production/        # Production configuration (PDB, HPA, strict limits)
  └── clusters/
      └── prod-cluster/
          ├── argocd-apps/       # Application / ApplicationSet (App-of-Apps)
          └── infra-controllers/ # ingress-nginx, cert-manager, external-secrets, monitoring
  ```
- **Drift and Cascading Deletion Protection in ArgoCD:**
  - Enable `selfHeal: true` to automatically revert manual out-of-band cluster edits (`kubectl edit`).
  - On stateful, data-bearing resources (`PersistentVolumeClaim`, `Namespace`, database operator CRDs), disable automatic pruning (`Prune=false` in `syncOptions`) so an accidental file deletion in Git cannot wipe a production database.

### 3.2. Deployment Strategy Selection Matrix

| Strategy | How It Works | Rollback Speed | Resource Cost | When to Use |
|---|---|---|---|---|
| **Rolling Update** | Gradually replaces old pods with new ones (`maxSurge: 25%, maxUnavailable: 0`) | Medium (1–3 min via `rollout undo`) | Low (+25% surge during rollout) | Standard stateless services with backward-compatible APIs and DB schemas. |
| **Blue-Green** | Provisions a full duplicate environment (`Green`), verifies it, then switches load balancer traffic atomically from `Blue` to `Green` | Instant (< 5 sec by flipping the selector) | High (2x compute resources during release) | Monoliths or critical services where mixing traffic across versions is unacceptable, provided the DB schema is compatible. |
| **Canary (Argo Rollouts / Flagger)** | Routes `5% -> 20% -> 50% -> 100%` of traffic to the new version while automatically evaluating Prometheus SLI metrics (5xx, p99) at every step | Instant (automatically resets canary weight to 0%) | Low (+1..2 canary pods) | High-traffic payment and customer-facing services requiring automated degradation gates on live traffic. |
| **Shadow / Dark Launch** | Mirrors (asynchronously duplicates) live production traffic to the new version without returning its responses to clients | Not needed (clients never see shadow responses) | High (up to 2x compute capacity) | Benchmarking new algorithms or engine migrations under real production request profiles. |
