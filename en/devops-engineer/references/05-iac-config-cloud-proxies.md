# 05. Infrastructure as Code (IaC), Configuration Management, Load Balancers, and Cloud Platforms

> **OPEN CLOUD AND TOOLING SELECTION PRINCIPLE:** The cloud providers (AWS, GCP, Azure, Yandex Cloud, Cloud.ru, Selectel, VK Cloud, OpenStack, Proxmox, VMware vSphere) and IaC/CM tools (Terraform, OpenTofu, Terragrunt, Pulumi, Crossplane, Ansible, SaltStack, Puppet) listed below serve as **reference examples, NOT a closed list**. Architectural patterns (idempotency, remote state with locking, modularity, network segmentation, L4/L7 load balancing) are universal across any platform.

---

## 1. Infrastructure as Code (IaC: Terraform / OpenTofu / Pulumi / Crossplane)

### 1.1. IaC Tool Selection Matrix

| Tool | When to Choose | Key Advantage |
|---|---|---|
| **Terraform / OpenTofu** (+ **Terragrunt**) | General-purpose provisioning of cloud and on-premise infrastructure (VPC, VM, K8s, S3, DNS, IAM, Proxmox/OpenStack/vSphere) | Massive provider ecosystem, declarative HCL, predictable state graph (`tfstate`). |
| **Pulumi** | Teams requiring complex algorithmic logic to generate infrastructure in TypeScript / Python / Go | General-purpose programming languages, native `unit`/`property testing`, and strong typing. |
| **Crossplane** | Kubernetes-native Platform Engineering where developers self-service infrastructure (databases, S3) via K8s YAML manifests | Continuous Reconcile Loop (automatic drift remediation, unlike one-off `terraform apply` runs). |

### 1.2. Ironclad Terraform / OpenTofu Architecture Rules

1. **State Isolation (Remote State + Locking):**
   - Never store `terraform.tfstate` in Git or on local disk — use an encrypted remote backend with state locking (S3 + DynamoDB / YDB / native S3 state locking in OpenTofu / PostgreSQL backend / Consul).
   - **Split state by layer and environment (Blast Radius Reduction):** maintain separate states for `01-network`, `02-data-stores`, `03-k8s-cluster`, `04-apps` and enforce strict isolation across `prod` / `stage` / `dev` (using separate directories or Terragrunt rather than `terraform workspace` sharing a single bucket without access separation).
2. **Version Pinning and Deterministic Pipeline:**
   - Always pin the core version (`required_version`) and all provider versions (`~> X.Y`) in `versions.tf`, and commit `.terraform.lock.hcl` to Git.
   - Mandatory CI/CD execution pipeline:
     ```bash
     terraform fmt -check -recursive
     terraform init -input=false
     terraform validate
     tflint --recursive
     trivy config . --severity CRITICAL,HIGH --exit-code 1
     terraform plan -input=false -out=tfplan.binary
     # Human plan review gate (in MR/PR) before applying:
     terraform apply -input=false tfplan.binary
     ```
3. **Protecting Critical Stateful Resources from Accidental Replacement:**
   - Always configure a lifecycle protection block on databases, persistent volumes, S3 buckets, and KMS keys:
     ```hcl
     lifecycle {
       prevent_destroy = true
     }
     ```
   - Always mark sensitive input variables and outputs with `sensitive = true`.

---

## 2. Configuration Management (Ansible and Equivalents)

### 2.1. Designing Idempotent Ansible Roles and Playbooks

1. **True Idempotency (Zero Changed on Re-run):**
   - Re-running a playbook against an already configured host **must** report `changed=0, failed=0`.
   - Avoid `ansible.builtin.shell` and `ansible.builtin.command` wherever native modules exist (`ansible.posix.sysctl`, `ansible.builtin.systemd_service`, `ansible.builtin.template`, `ansible.builtin.user`, `community.general.ufw`).
   - Whenever `command`/`shell` is unavoidable, always specify `creates:`, `removes:`, or explicit `changed_when:` and `failed_when:` conditions.
2. **Safe Config Validation Before Daemon Reload:**
   When rendering critical configuration files (`sshd_config`, `nginx.conf`, `haproxy.cfg`, `sudoers`), use the `validate` parameter in the `template` module so a broken configuration never overwrites a working one, and notify services via `handlers` (`reload` rather than `restart`, preserving active connections):
   ```yaml
   - name: Deploy production sysctl tuning persistently
     ansible.posix.sysctl:
       name: "{{ item.key }}"
       value: "{{ item.value }}"
       sysctl_file: /etc/sysctl.d/99-devops-production.conf
       reload: true
       state: present
     loop:
       - { key: "net.core.somaxconn", value: "65535" }
       - { key: "net.ipv4.tcp_max_syn_backlog", value: "65535" }
       - { key: "net.ipv4.ip_local_port_range", value: "10240 65535" }
       - { key: "vm.swappiness", value: "10" }

   - name: Render and validate Nginx configuration before reload
     ansible.builtin.template:
       src: nginx.conf.j2
       dest: /etc/nginx/nginx.conf
       owner: root
       group: root
       mode: "0644"
       validate: "/usr/sbin/nginx -t -c %s"
     notify: Reload Nginx gracefully
   ```
3. **Testing and Linting Configuration Code:**
   - Run `ansible-lint`, test roles inside isolated containers/VMs with **Molecule** + `testinfra`, and perform `--check --diff` dry runs prior to production rollout.

---

## 3. Web Servers and Load Balancing (Nginx, HAProxy, Envoy / Traefik)

### 3.1. Architectural Separation of L4 and L7 Load Balancing

- **L4 (Transport Layer — TCP/UDP: HAProxy in `mode tcp`, IPVS, L4 NLB, MetalLB/Cilium BGP):**
  - Routes packets/streams by IP and port without decrypting payload data. Delivers minimal latency and CPU overhead; ideal for databases (PostgreSQL/Patroni, Redis, YugabyteDB), message brokers (Kafka), TLS Passthrough, and edge perimeter balancing in front of L7 ingress tiers.
- **L7 (Application Layer — HTTP/1.1, HTTP/2, HTTP/3, gRPC: Nginx, HAProxy in `mode http`, Envoy, Traefik, Caddy):**
  - Terminates TLS, routes by Host/URI/Headers/Cookies, enforces Rate Limiting, WAF filtering, compression (Brotli/Gzip), JWT/mTLS verification, and smart retries.

### 3.2. Critical Performance and Resilience Settings for Nginx and HAProxy

1. **Upstream Keepalive Connection Pooling — MANDATORY:**
   - By default, Nginx opens a **brand-new TCP connection for every upstream request**, which under high load rapidly exhausts ephemeral local ports (`99: Cannot assign requested address`) and floods `conntrack` and `TIME_WAIT` tables.
   - Always configure `keepalive 128..512;` inside every Nginx `upstream` block, paired with `proxy_http_version 1.1;` and `proxy_set_header Connection "";` inside `location`.
   - In HAProxy, always enable `http-reuse safe` (or `aggressive` for idempotent services).
2. **Strict Timeouts and Cascade Failure Protection:**
   - Never keep default 60-second connection timeouts: set `proxy_connect_timeout` / `timeout connect` to `2s–5s` so that when a backend node fails, the load balancer immediately fails over the request to a healthy replica (`proxy_next_upstream error timeout http_502 http_503`).
   - Do not enable automatic retries on `timeout` for non-idempotent requests (`POST`, `PATCH` without an idempotency key — `non_idempotent`) to avoid duplicate charges or state mutations.
3. **Dynamic Upstream DNS Resolution:**
   - Open-source Nginx resolves domain names inside `upstream` blocks only once at startup/reload! When upstreams sit behind dynamic IPs (K8s Services, Consul, cloud load balancers), either use `resolver <DNS_IP> valid=10s ipv6=off;` with a variable, use `resolve` in NGINX Plus / Angie builds, or use HAProxy with a `resolvers` section (`hold valid 10s`).
4. **TLS Hardening and Security Headers:**
   - Permit only `TLSv1.2` and `TLSv1.3` with modern ECDHE cipher suites, enable OCSP Stapling, HTTP/2 (`http2 on;`), and security headers (`Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`).
   - Hide server version banners (`server_tokens off;` in Nginx).

*(See `templates/nginx-haproxy-production.conf` for production-ready reference configurations.)*

---

## 4. Cloud Platforms (Global, Local / Regional, and On-Premise / Hybrid)

### 4.1. Cloud-Agnostic Reference Landing Zone Architecture

Regardless of the chosen provider (AWS, GCP, Azure, Yandex Cloud, Cloud.ru, Selectel, VK Cloud, or private cloud on OpenStack / Proxmox / VMware), production infrastructure follows unified architectural principles:

1. **Multi-Account / Multi-Folder / Multi-Project Isolation:**
   - Separate isolated environments for `Production`, `Staging/Dev`, `Security & Audit Logs` (immutable archive for audit logs and backups), and `Shared Network / CI-CD`.
2. **Three-Tier Network Segmentation Across Multiple Availability Zones (Multi-AZ):**
   - **Public Tier (DMZ):** exclusively external L4/L7 load balancers, NAT Gateways, and VPN/DirectConnect gateways. Zero workload VMs or K8s nodes with public IPs!
   - **Private Application Tier:** Kubernetes worker nodes, microservice VMs, and internal load balancers (outbound internet access strictly via highly available NAT Gateways or corporate egress proxies).
   - **Isolated Data Tier:** database clusters, caches, and secret stores (Vault) — no internet route (`0.0.0.0/0`), with Security Group access restricted strictly to required ports from the `Private Application Tier`.
3. **Identity and Access Management (IAM & Zero Static Keys):**
   - Principle of least privilege (RBAC / ABAC), binding service accounts to pods/VMs via instance metadata and OIDC (Workload Identity / IAM Roles for Service Accounts), and a total ban on static root keys.
4. **Hybrid Connectivity (Cloud + On-Premise):**
   - Redundant transport links (primary dedicated L2/L3 Direct Connect / Cloud Interconnect + backup IPsec/WireGuard tunnel over the internet) running dynamic **BGP** routing paired with **BFD** (Bidirectional Forwarding Detection) for sub-second failover.
   - Unified hybrid DNS (Conditional Forwarding between cloud DNS and on-premise Active Directory / BIND / CoreDNS) and end-to-end **TCP MSS Clamping** across all tunnel interfaces.
5. **FinOps and Cloud Cost Optimization:**
   - Mandatory resource tagging (`env`, `service`, `owner`, `cost-center`) enforced by IaC linters.
   - Combine a baseline reserved pool (Reserved Instances / Committed Use Discounts for 24/7 baseline load) with Spot / Preemptible instances for stateless workers and CI runners, backed by graceful eviction handling (`Node Termination Handler`).
