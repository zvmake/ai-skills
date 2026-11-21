# 04. Containerization (Docker, Compose) and Orchestration (Kubernetes, Helm)

> **Universal Principle:** These rules apply to all OCI runtimes (`containerd`, `CRI-O`, `Docker`, `Podman`) and all Kubernetes distributions (Vanilla K8s, OpenShift, Rancher/RKE2, k3s, Talos, Deckhouse, and managed cloud clusters).

---

## 1. Docker and Docker Compose

### 1.1. Production `Dockerfile` Checklist

1. **Multi-Stage Builds:** Keep compilers, SDKs, and headers (`gcc`, `cargo`, `go`, `maven`, `node_modules` devDependencies) in the `builder` stage; copy only the compiled artifact/runtime into the final image.
2. **Minimal Base Image with Pinned Version:**
   - Use `gcr.io/distroless/static-debian12:nonroot`, `alpine:3.20`, or `debian:bookworm-slim` pinned to a specific version and/or `@sha256:...`. The `:latest` tag is strictly forbidden.
3. **Layer Cache Optimization:**
   - Copy only dependency manifest files first (`COPY go.mod go.sum ./`, `COPY package.json package-lock.json ./`), download dependencies with `--mount=type=cache`, and only then copy the source code (`COPY . .`).
4. **Zero Secrets in Layers (`ARG` / `ENV`):**
   - Use **BuildKit Secret Mounts** to access private repositories during builds:
     ```dockerfile
     # syntax=docker/dockerfile:1.7
     RUN --mount=type=secret,id=netrc,target=/root/.netrc \
         --mount=type=cache,target=/go/pkg/mod \
         go mod download
     ```
5. **PID 1 Signal Handling (Graceful Shutdown):**
   - Use only the `exec` form `ENTRYPOINT ["/app"]` (never the shell form `ENTRYPOINT /app`, which invokes `/bin/sh -c` and fails to forward `SIGTERM` to the application).
   - For runtimes that do not reap zombie processes (Node.js, Python, JVM, scripts), wrap startup with `tini` or `dumb-init`: `ENTRYPOINT ["/usr/bin/dumb-init", "--"]`.
6. **Unprivileged User:**
   - Always switch to a user with `UID >= 10001` (`USER 10001:10001` or `USER nonroot:nonroot`).

### 1.2. Multi-Environment Docker Compose Architecture

Split configuration into a base `compose.yml` and profile overlays (`compose.override.yml` for local development and `compose.prod.yml` for single-node production):
- Mandatory settings in `compose.prod.yml`:
  - `restart: unless-stopped`
  - `read_only: true` + `tmpfs: ["/tmp"]`
  - `security_opt: ["no-new-privileges:true"]` and `cap_drop: ["ALL"]`
  - Resource limits under `deploy.resources.limits` (`cpus`, `memory`) and log rotation (`logging.driver: json-file`, `max-size: "10m"`, `max-file: "3"`) so container logs never fill up the host disk.
  - Explicit `healthcheck` definitions with startup conditions for dependent services: `depends_on: { db: { condition: service_healthy } }`.

---

## 2. Kubernetes (K8s): Workloads, Networking, Storage, and Security

### 2.1. Workload Controller Selection Matrix (Workload Kind)

| Workload Type | K8s Controller | Key Characteristics |
|---|---|---|
| Stateless APIs, web services, queue workers | `Deployment` | Interchangeable pods, `RollingUpdate` (`maxUnavailable: 0`), horizontal autoscaling (`HPA` / `KEDA`). |
| Clustered databases, brokers, coordinators (Kafka, Zookeeper, etcd, ClickHouse) | `StatefulSet` | Stable network identities (`pod-0.<svc>`), dedicated `PersistentVolumeClaim` bound to each pod (`volumeClaimTemplates`), ordered startup/shutdown. |
| Per-node network agents, log/metric collectors (FluentBit, Node Exporter, CNI) | `DaemonSet` | Guarantees one pod per node (accounting for control-plane `tolerations`). |
| Database migrations, one-off tasks, and scheduled background jobs | `Job` / `CronJob` | Always set `backoffLimit`, `activeDeadlineSeconds`, `concurrencyPolicy: Forbid`, and `ttlSecondsAfterFinished`. |

### 2.2. Health Probes (Startup, Readiness, Liveness) and Graceful Shutdown

Misconfigured probes kill healthy pods under load. Enforce strict separation of responsibilities:

| Probe | Purpose | K8s Action on Failure | Primary Configuration Rule |
|---|---|---|---|
| **`startupProbe`** | Protects slow-starting applications (migrations, cache/JVM warm-up) from premature termination | Restarts the container if it fails to start within `failureThreshold * periodSeconds` | Always enable for services taking > 10s to start. Until `startupProbe` succeeds, `liveness` and `readiness` are not polled. |
| **`readinessProbe`** | Determines whether the pod is ready to serve client traffic right now | Removes the pod IP from load-balancer `Endpoints` / `EndpointSlice` (without restarting!) | Check local worker readiness. **Do not include hard checks on optional external services in `readinessProbe`**, otherwise a single neighbor outage will cascade and drop all pods out of load balancing. |
| **`livenessProbe`** | Checks whether the process is stuck in a deadlock | Kills and recreates the container (`SIGKILL` after `terminationGracePeriodSeconds`) | **Never check external dependencies (databases, external APIs) in `livenessProbe`!** A database slowdown will trigger mass restarts of all application pods and a connection storm. |

**Zero-Downtime Pod Termination:**
When a pod is deleted, removing its IP from `Endpoints` (kube-proxy / Ingress) and sending `SIGTERM` to the container happen **asynchronously and in parallel**. To prevent new requests from arriving at the pod after it begins closing sockets, add a `preStop` hook:
```yaml
lifecycle:
  preStop:
    exec:
      command: ["/bin/sh", "-c", "sleep 5"]
terminationGracePeriodSeconds: 30
```

### 2.3. Resource Management (Requests, Limits, QoS, PDB)

- **CPU:**
  - `requests.cpu` guarantees scheduling weight (CFS shares).
  - When setting a hard `limits.cpu`, closely monitor **CFS CPU Throttling** (`container_cpu_cfs_throttled_periods_total / container_cpu_cfs_periods_total`): if throttling exceeds `15–25%`, service `p99` latency will spike even when the node has idle CPU. For latency-critical services, either raise `limits.cpu` or omit CPU limits while enforcing strict `requests.cpu` and namespace-level `ResourceQuota`.
- **Memory:**
  - Memory is incompressible: exceeding `limits.memory` triggers an immediate **OOMKilled (Exit Code 137)**.
  - For critical services and databases, set `requests.memory == limits.memory` to achieve the **Guaranteed QoS** class (these pods are the very last to be evicted when a node comes under memory pressure).
- **PodDisruptionBudget (PDB):**
  Every production service with `replicas >= 2` must define a `PodDisruptionBudget` (`minAvailable: 50%` or `maxUnavailable: 1`) so node draining (`kubectl drain`) during cluster upgrades never stops all replicas simultaneously.

### 2.4. Networking (CNI, Ingress / Gateway API, NetworkPolicy) and Storage (CSI)

- **CNI (Cilium, Calico, Flannel, Kube-OVN):**
  - In high-throughput clusters, prefer **Cilium (eBPF)** in `kube-proxy` replacement mode (eliminates the overhead of thousands of `iptables` rules when `Service` count grows large).
  - Account for encapsulation overhead (VXLAN -50 bytes, Geneve -50..60 bytes, WireGuard -60..80 bytes) when configuring pod and node network interface MTU.
- **Network Isolation (`NetworkPolicy`):**
  - By default in Kubernetes, all pods across all namespaces can communicate freely. Apply a baseline **Default Deny All Ingress & Egress** policy in every production namespace, explicitly allowing UDP/TCP port `53` to `kube-dns`/`CoreDNS` in `kube-system` and whitelisting traffic strictly between specific service pairs via label selectors.
- **Storage (CSI, StorageClass, PV/PVC):**
  - Always set `reclaimPolicy: Retain` on production `StorageClass` objects so accidental `PVC` deletion never physically destroys the underlying cloud volume or SAN LUN.
  - Use `volumeBindingMode: WaitForFirstConsumer` so the volume is provisioned in the exact Availability Zone (AZ) where the scheduler places the pod.
  - Enable `allowVolumeExpansion: true` for online volume expansion without recreating pods.
- **Gateway API and Service Mesh (Istio / Linkerd / Cilium Service Mesh):**
  - For modern traffic routing, adopt the **Kubernetes Gateway API** standard (`GatewayClass`, `Gateway`, `HTTPRoute`, `GRPCRoute`), which natively supports weighted Canary traffic splitting (`backendRefs.weight`), traffic mirroring, and role separation between platform engineers and application developers.
  - When deploying a **Service Mesh**, enforce **Strict mTLS** across all pods via SPIFFE IDs, configure `OutlierDetection` (Circuit Breaking — temporarily ejecting unhealthy replicas from the load-balancing pool), and enable distributed tracing at the proxy layer.
- **RBAC, Cluster Upgrades, and Control Plane Backup (`etcd` & Velero):**
  - **RBAC:** Never grant `cluster-admin` or wildcard permissions (`verbs: ["*"]`, `resources: ["*"]`) to application workloads or CI runners. Create narrowly scoped `Role` bindings within a specific `Namespace` and disable automatic token mounting (`automountServiceAccountToken: false`) when a pod does not call the K8s API.
  - **Safe Cluster Upgrade Policy:** Upgrade Kubernetes strictly one minor version at a time (`1.29 -> 1.30 -> 1.31`, adhering to the `Version Skew Policy`). Sequence: **1) Take an `etcd` snapshot → 2) Upgrade Control Plane nodes one by one → 3) Upgrade CoreDNS/CNI/CSI → 4) Sequentially cordon and drain (`kubectl cordon && kubectl drain --ignore-daemonsets --delete-emptydir-data`) and upgrade worker nodes while respecting `PodDisruptionBudget`**.
  - **Cluster Backup:** Run scheduled encrypted `etcd` state snapshots uploaded to S3 (`ETCDCTL_API=3 etcdctl snapshot save backup.db && etcdctl snapshot status backup.db`), alongside Kubernetes manifest and PVC snapshot backups via **Velero**.

### 2.5. Kubernetes Pod Troubleshooting Workflow

Diagnostic chain: `kubectl get pods -o wide` → `kubectl get events --sort-by='.lastTimestamp'` → `kubectl describe pod <pod>` → `kubectl logs <pod> --all-containers` → `kubectl logs <pod> --previous`.

| Status / Symptom | Common Root Cause | Quick Verification & Remediation |
|---|---|---|
| `Pending` | Insufficient CPU/RAM on nodes, no untainted node available, or `PVC` cannot bind (no volume available in target AZ). | Check `kubectl describe pod` (`Events` section: `FailedScheduling`). Inspect `kubectl top nodes`, `kubectl get pvc`, `nodeSelector` / `affinity`. |
| `ImagePullBackOff` / `ErrImagePull` | Invalid image tag, missing `imagePullSecrets`, network block to registry, or Docker Hub rate limit. | Verify exact `image:tag`, inspect `kubectl get secret <regcred> -o yaml`, and test registry connectivity from the node. |
| `CrashLoopBackOff` | Application crashes immediately on startup (bad config, unreachable DB) or is killed by `livenessProbe`. | **Always inspect logs of the previous crashed container instance:** `kubectl logs <pod> --previous` and `State.Terminated.ExitCode` in `describe pod`. |
| `OOMKilled` (`Exit Code 137`) | Container exceeded `resources.limits.memory`, or host kernel OOM killer intervened on the node. | Check `GOMEMLIMIT` / `-Xmx`, profile memory leaks (`pprof`), and increase `limits.memory`. |
| `CreateContainerConfigError` | Missing `ConfigMap` or `Secret` referenced by `envFrom` / `volumeMounts`. | `kubectl describe pod` reveals the exact name of the missing `Secret` / `ConfigMap`. |
| `Terminating` (stuck indefinitely) | Unresolved `finalizer`, hung CSI/NFS network volume unmount, or dead `kubelet` on the node. | Inspect `metadata.finalizers`, node health (`kubectl get node`), and `kubelet` / `containerd` daemon status on the host node. |

---

## 3. Package Management: Helm and Kustomize

1. **Helm Chart Authoring and Validation:**
   - Never hardcode secrets or single-environment domain names in `values.yaml` — use per-environment value files (`values-prod.yaml`, `values-stage.yaml`) and `external-secrets`.
   - To trigger automatic pod rollouts whenever a `ConfigMap` changes, add a checksum annotation to the pod template (`spec.template.metadata.annotations`):
     ```yaml
     checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . | sha256sum }}
     ```
   - Mandatory pre-deploy chart validation pipeline:
     ```bash
     helm lint ./charts/my-app --strict
     helm template my-app ./charts/my-app -f values-prod.yaml | kubeconform -strict -summary
     ```
   - When deploying via the Helm CLI, use atomic mode and wait for probe readiness:
     `helm upgrade --install my-app ./charts/my-app -n prod -f values-prod.yaml --atomic --wait --timeout 5m`.
