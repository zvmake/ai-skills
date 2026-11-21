# 01. Core Foundations: Operating Systems (Linux / Windows), Computer Networking, and Git

> **Universality Principle:** Commands, distributions (RHEL/Alma/Rocky, Debian/Ubuntu, SLES, Astra/ALT/RED OS, Windows Server), and network stacks in this guide serve as baseline references. Every OS and network parameter change must be persisted (in configuration files and IaC/Ansible/GPO/DSC code), not applied solely in volatile memory.

---

## 1. Linux OS Administration

### 1.1. Resource Diagnostics Methodology (Brendan Gregg's USE Method)

For every hardware and kernel resource, check three metrics in strict order — **U**tilization, **S**aturation (queue / contention), and **E**rrors:

| Resource | Utilization | Saturation (Queue / Contention) | Errors |
|---|---|---|---|
| **CPU** | `mpstat -P ALL 1`, `pidstat -u 1`, `top`/`htop` (`%usr`, `%sys`, `%iowait`, `%steal`) | `vmstat 1` (`r` > CPU core count), `/proc/schedstat`, `psi/cpu` (Pressure Stall Information) | `dmesg -T \| grep -iE 'mce\|hardware error'`, `perf stat` |
| **Memory** | `free -m`, `cat /proc/meminfo` (`MemAvailable`, `Slab`, `PageTables`) | `vmstat 1` (`si`/`so` > 0), `sar -B 1` (page faults), `/proc/pressure/memory` | `dmesg -T \| grep -iE 'out of memory\|oom-kill\|killed process'` |
| **Disk I/O** | `iostat -xz 1` (`%util`), `iotop -oP` | `iostat -xz 1` (`aqu-sz` > 1, `r_await` / `w_await` > storage media baseline), `/proc/pressure/io` | `smartctl -a /dev/sdX`, `dmesg -T \| grep -iE 'I/O error\|ext4\|xfs'` |
| **Network** | `sar -n DEV 1`, `ip -s link` | `ss -s`, `ss -lnt` (`Recv-Q` close to `Send-Q`), `nstat -az \| grep -iE 'Drop\|Overflow'` | `ip -s link` (`errors`, `dropped`, `overrun`), `ethtool -S eth0` |

### 1.2. Process Management, Memory, cgroups v2, and systemd

- **Process States:**
  - `D` (Uninterruptible sleep) — blocked on a kernel I/O syscall (NFS, degraded disk, kernel lock). Inspect the kernel stack: `cat /proc/<PID>/stack` and `cat /proc/<PID>/wchan`.
  - `Z` (Zombie) — the process has terminated, but its parent (`PPID`) has not called `wait()`. Sending `kill -9` to the zombie itself is useless — send `SIGCHLD` to the parent or restart the parent service.
- **File Descriptors and Sockets:**
  - Check a process's currently open descriptors: `ls -1 /proc/<PID>/fd | wc -l` and its limits: `cat /proc/<PID>/limits`.
  - Find deleted files still holding disk space (`df -h` disagrees with `du -sh`): `lsof +L1`.
- **OOM-Killer Protection and Isolation via systemd (cgroups v2):**
  Never leave critical daemons (databases, load balancers, monitoring agents) without cgroups limits and OOM priority configured in a unit drop-in (`/etc/systemd/system/<service>.service.d/override.conf`):
  ```ini
  [Service]
  # Soft and hard memory thresholds in cgroups v2
  MemoryHigh=75%
  MemoryMax=85%
  # Protect against OOM-Killer termination (-1000 = full immunity, -500 = high survival priority)
  OOMScoreAdjust=-500
  # Open file and task limits
  LimitNOFILE=1048576
  TasksMax=65535
  # Graceful stop settings
  TimeoutStopSec=60s
  KillMode=mixed
  ```
- **Persistently Disabling Transparent Huge Pages (THP) for DBMSs (Redis/KeyDB, MongoDB, PostgreSQL):**
  Instead of a one-off `echo never > /sys/kernel/mm/transparent_hugepage/enabled` (lost on reboot), create a systemd unit or `tuned` profile:
  ```ini
  # /etc/systemd/system/disable-thp.service
  [Unit]
  Description=Disable Transparent Huge Pages (THP)
  DefaultDependencies=no
  After=sysinit.target local-fs.target
  Before=mongod.service postgresql.service redis.service keydb.service

  [Service]
  Type=oneshot
  ExecStart=/bin/sh -c 'echo never > /sys/kernel/mm/transparent_hugepage/enabled && echo never > /sys/kernel/mm/transparent_hugepage/defrag'

  [Install]
  WantedBy=basic.target
  ```

### 1.3. Users, Permissions, PAM, SSH, and Mandatory Access Control

- **Principle of Least Privilege:**
  - Create service accounts without an interactive shell (`useradd -r -s /usr/sbin/nologin <svc_user>`).
  - Instead of granting `root` just to bind ports `< 1024` or run network diagnostics, assign granular Linux Capabilities: `setcap 'cap_net_bind_service=+ep' /usr/local/bin/app`.
  - Keep `sudoers` drop-in files in `/etc/sudoers.d/` and always validate them via `visudo -cf /etc/sudoers.d/<file>`.
- **SSH Hardening (`/etc/ssh/sshd_config.d/99-hardening.conf`):**
  - `PermitRootLogin no`, `PasswordAuthentication no`, `PubkeyAuthentication yes`, `KbdInteractiveAuthentication no`, `MaxAuthTries 3`, `AllowGroups ssh-admins`.
  - Mandatory syntax check before reload: `sshd -t && systemctl reload sshd`.
- **SELinux / AppArmor / Astra Parsec:**
  - Never disable SELinux (`setenforce 0`) without compelling justification — diagnose denials with `ausearch -m AVC -ts recent` and `audit2why`, restore file contexts with `restorecon -Rv /path`, and toggle booleans persistently with `setsebool -P httpd_can_network_connect 1`.
- **Extended Access Permissions (POSIX ACLs, Special Bits, and FS Attributes):**
  - Special bits: `SUID` (`4000`), `SGID` (`2000` — newly created files inherit the directory's group: `chmod g+s /shared`), `Sticky Bit` (`1000` — prevents users from deleting others' files in shared directories like `/tmp`). Audit risky SUID binaries: `find / -perm /4000 -type f 2>/dev/null`.
  - POSIX ACLs (fine-grained permissions without group sprawl): `getfacl /path`, `setfacl -m u:deploy:rwx /var/www/app`, default inheritance for new files: `setfacl -R -d -m g:devops:rwx /var/www/app`.
  - Immutable ext4/XFS attributes: `lsattr /etc/resolv.conf`, protect a critical file from modification even by `root`: `chattr +i <file>`.

### 1.4. Storage Subsystem (LVM, RAID, ZFS) and OS Boot & Troubleshooting

- **LVM Volume Management and Online Resize:**
  - Inspect the `Physical Volume (PV) -> Volume Group (VG) -> Logical Volume (LV)` chain: `pvs`, `vgs`, `lvs`, `lsblk -f`.
  - Safely extend a logical volume and its filesystem (ext4 / XFS) online in a single command:
    `lvextend -r -L +20G /dev/mapper/vg0-lv_var` (the `-r` flag automatically invokes `resize2fs` or `xfs_growfs`).
  - XFS only supports growing online (XFS cannot be shrunk!).
- **Software RAID (`mdadm`):**
  - Diagnose array degradation: `cat /proc/mdstat`, `mdadm --detail /dev/md0`.
- **Linux Boot Sequence and Emergency Recovery:**
  - Chain: `BIOS/UEFI -> Bootloader (GRUB2 / systemd-boot) -> Kernel (vmlinuz) + initramfs (dracut/initramfs-tools) -> PID 1 (systemd) -> default.target (multi-user.target)`.
  - In `/etc/fstab`, always mount external, network, or non-critical disks by `UUID=...` with the `nofail` option (plus `_netdev` for NFS/iSCSI); otherwise, if a secondary disk detaches, the server will drop into `emergency.target` on reboot.
  - Before rebooting after editing `/etc/fstab`, always test mounts with `mount -a` and reload systemd units with `systemctl daemon-reload`.
  - Analyze slow boots and failed units: `systemd-analyze blame`, `systemd-analyze critical-chain`, `systemctl --failed`, `journalctl -xb -p err`.

---

## 2. Windows Server and Domain Administration (Active Directory / FreeIPA)

### 2.1. Process, Memory, and Port Management in Windows Server

- **Process and Handle Diagnostics (PowerShell):**
  ```powershell
  # Top processes by working set memory and handles
  Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 15 Name, Id, Handles, @{N='RAM_MB';E={[math]::Round($_.WorkingSet64/1MB,1)}}

  # Group TCP connections by state and owning process (detect socket leaks / TIME_WAIT / SYN_SENT)
  Get-NetTCPConnection | Group-Object State, OwningProcess | Sort-Object Count -Descending | Select-Object -First 15 Count, Name
  ```
- **Ephemeral Port Exhaustion (Event ID 4227 / 4231):**
  By default, Windows allocates only 16,384 dynamic ports (`49152–65535`) and holds `TIME_WAIT` sockets for 120 seconds. Persistent tuning for high-load nodes:
  ```powershell
  # Persistently expand the dynamic port range (survives reboots)
  netsh int ipv4 set dynamicport tcp start=10000 num=55535 store=persistent
  netsh int ipv4 set dynamicport udp start=10000 num=55535 store=persistent

  # Reduce TIME_WAIT delay from 120 to 30 seconds in the Registry
  Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Services\Tcpip\Parameters" -Name "TcpTimedWaitDelay" -Value 30 -Type DWord
  ```

### 2.2. Domain Infrastructure (Active Directory, Kerberos vs NTLM, GPO/DSC)

- **Kerberos vs. NTLM Authentication:**
  - NTLM generates synchronous RPC calls to Domain Controllers (DCs) on every authentication attempt and hits the `MaxConcurrentApi` semaphore limit (10 concurrent calls by default), causing `0xC000005E` errors, Event ID **5719 / 5805**, and rising `Netlogon -> Semaphore Timeouts`.
  - **Primary remediation:** migrate services to **Kerberos** (verify SPNs and check for duplicates: `setspn -X`, `setspn -L <account>`, and adopt **gMSA** — Group Managed Service Accounts — for automatic service password rotation).
  - If a legacy environment temporarily requires NTLM, increase `MaxConcurrentApi` via Group Policy (GPO) or Registry:
    ```powershell
    Set-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Services\Netlogon\Parameters" -Name "MaxConcurrentApi" -Value 50 -Type DWord
    Restart-Service Netlogon
    ```
- **Domain Controller and AD Replication Diagnostics:**
  - `dcdiag /v /c /d /e` — comprehensive Domain Controller health check.
  - `repadmin /replsummary` and `repadmin /showrepl * /csv` — check replication lag and errors across AD sites.
  - `w32tm /query /status` and `w32tm /monitor` — check clock skew (if drift exceeds 5 minutes, Kerberos fails completely with `KRB_AP_ERR_SKEW`).
- **Linux in a Domain (AD / FreeIPA / Samba AD / ALD Pro):**
  - Preferred integration stack: `realmd` + `sssd` + `krb5` + `oddjob-mkhomedir` (for FreeIPA / ALD Pro — `ipa-client-install`).
  - Enable credential caching (`cache_credentials = True`) in `/etc/sssd/sssd.conf` so Linux servers continue letting administrators log in during temporary DC outages.
- **Active Directory Architecture (FSMO, GPO, SYSVOL) and Windows Permissions:**
  - **5 FSMO Roles (`netdom query fsmo`):** forest-wide — *Schema Master*, *Domain Naming Master*; domain-wide — *PDC Emulator* (authoritative time source, password changes, and account lockouts), *RID Master*, *Infrastructure Master*.
  - **Group Policy Objects (GPO):** applied strictly in **LSDOU** order (`Local -> Site -> Domain -> Organizational Unit`). Inspect resultant policy on a host via `gpresult /r` or `gpresult /h gpo-report.html`; force refresh via `gpupdate /force`.
  - **SYSVOL Replication (DFSR):** check policy and logon script replication state across Domain Controllers using `dfsrdiag ReplicationState`.
  - **NTFS Permissions (`icacls`) and Remote Management (WinRM):**
    - Inspect and back up directory tree ACLs before making changes: `icacls "D:\Data" /save acl_backup.txt /t`.
    - Configure secure remote management for Ansible/PowerShell Remoting: `winrm quickconfig -transport:https` (or Kerberos with message encryption inside a domain environment).

---

## 3. Computer Networking (OSI, TCP/IP, Routing, Subnetting, Protocols)

### 3.1. Mapping OSI (L1–L7) and TCP/IP Models, PDUs, and Hierarchical Diagnostics

| OSI Layer | TCP/IP Layer | Data Unit (PDU) | Core Protocols and Mechanisms | Diagnostic Tools and Common Failures |
|---|---|---|---|---|
| **L7 (Application)** | **Application** | Data / Message | HTTP/1.1, HTTP/2, HTTP/3 (QUIC), gRPC, DNS, DHCP, NTP, SSH, SMTP, LDAP/Kerberos | `curl -vkw`, `dig +trace`, `chronyc tracking`. Failures: missing HTTP `keepalive`, DNS TTL/NXDOMAIN, clock skew > 5m. |
| **L6 (Presentation)** | **Application** | Data | TLS 1.2/1.3, mTLS, X.509, SNI, ALPN, serialization (Protobuf, JSON, Gzip/Brotli) | `openssl s_client -connect h:p -servername sni`. Failures: expired certificate, incomplete Intermediate CA chain, cipher mismatch. |
| **L5 (Session)** | **Application** | Data | Session management, RPC, NetBIOS, SOCKS, TLS Session Resumption | Dropped long-lived sessions due to aggressive idle timeouts on an intermediate NAT gateway or load balancer. |
| **L4 (Transport)** | **Transport** | Segment (TCP) / Datagram (UDP) | TCP (3-way handshake, BBR/CUBIC congestion control, sliding window), UDP, QUIC | `ss -tanop`, `nstat -az`, `conntrack -S`, `tcpdump`. Failures: `SYN_SENT` (firewall / full `somaxconn`), `CLOSE_WAIT` (socket leak in app code), `TIME_WAIT` exhaustion. |
| **L3 (Network)** | **Internet** | Packet | IPv4, IPv6, ICMP, OSPF, BGP, VRRP (Keepalived), IPsec, WireGuard, GRE, NAT | `ip route get`, `ip rule`, `mtr -rn`, `ping -M do -s`. Failures: **PMTUD Blackhole** in tunnels, asymmetric routing (`rp_filter`), routing loops. |
| **L2 (Data Link)** | **Network Access (Link)** | Frame | Ethernet (802.3), VLAN (802.1Q), LACP Bonding (802.3ad), ARP / NDP, STP, VXLAN | `ip -s link`, `ip neigh`, `bridge fdb`. Failures: MTU/VLAN tag mismatch, ARP cache overflow (`gc_thresh`), duplicate IP/MAC. |
| **L1 (Physical)** | **Network Access (Link)** | Bit / Symbol | Fiber optics, twisted pair, SFP+ transceivers, speed and duplex auto-negotiation | `ethtool eth0`, `ethtool -S eth0`. Failures: rising `CRC errors`, `frame errors`, `carrier drops`, degraded patch cord/SFP. |

### 3.1.1. Core Networking Mechanisms (Routing, NAT, Firewalls, VRRP, DNS)

- **TCP Lifecycle:**
  - Connection establishment (`3-way handshake`): `Client [SYN] -> Server [SYN+ACK] -> Client [ACK] (ESTABLISHED)`. The half-open connection queue is governed by `tcp_max_syn_backlog`; the queue of fully established connections awaiting `accept()` is governed by `net.core.somaxconn`.
  - Connection termination (`4-way teardown`): the peer calling `close()` first (Active Close) transitions through `FIN_WAIT_1 -> FIN_WAIT_2 -> TIME_WAIT (2*MSL)`. The peer receiving `FIN` (Passive Close) enters `CLOSE_WAIT`: sockets stuck in `CLOSE_WAIT` for hours are **100% an application code bug** (the application failed to close the socket file descriptor).
- **Routing, Policy-Based Routing (PBR), and Gateway High Availability:**
  - When a server has multiple network interfaces in different subnets (multi-homing), configure **Policy Routing** (`ip rule add from <SRC_IP> table 100 && ip route add default via <GW_IP> dev eth1 table 100`) so reply packets exit via the same interface the request arrived on instead of being dropped by Reverse Path Filtering (`net.ipv4.conf.all.rp_filter = 1`, or `2` for loose mode under asymmetric routing).
  - **VRRP (Keepalived):** groups 2+ load balancer nodes (HAProxy/Nginx) behind a floating Virtual IP (VIP) with process liveness checks via `vrrp_script` (`killall -0 haproxy`).
  - **Dynamic Routing (BGP / FRRouting / Bird):** the standard for advertising `/32` service IPs inside data centers (Anycast, MetalLB, Cilium BGP) and resilient cloud interconnects (paired with **BFD** for sub-300ms link failure detection).
- **Netfilter Packet Flow (`nftables` / `iptables`) and NAT:**
  - Inbound traffic destined for the local host: `PREROUTING (raw -> mangle -> nat/DNAT) -> INPUT (mangle -> filter) -> Local Process`.
  - Transit traffic (router / K8s node): `PREROUTING -> FORWARD (mangle -> filter) -> POSTROUTING (mangle -> nat/SNAT/Masquerade)`.
  - Outbound traffic from the local host: `Local Process -> OUTPUT -> POSTROUTING`.
- **DNS Architecture and Diagnostics:**
  - Core record types: `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias — cannot be placed at the zone apex `@`; use `ALIAS`/`ANAME` at the apex), `MX` (mail), `TXT` (SPF/DKIM/verification), `SRV` (`_service._proto.name` — port and weight for service discovery and Active Directory), `NS` (authoritative name servers), `SOA` (serial number and negative caching `NXDOMAIN` TTL), `PTR` (reverse DNS `in-addr.arpa`).
  - Before an IP migration (24–48 hours ahead), lower the record's `TTL` to `60–300` seconds to prevent ISP resolvers from clinging to the stale IP.

### 3.2. Subnet Calculation (CIDR / VLSM) — Quick Reference Cheat Sheet

| CIDR Prefix | Subnet Mask | Total IPs | Usable Host IPs (Classic / On-Prem -2) | Usable in Cloud VPCs (AWS/Yandex/GCP -4..-5) | Typical Use Case |
|---|---|---|---|---|---|
| `/32` | `255.255.255.255` | 1 | 1 | 1 | Loopback, host route / single host in ACL |
| `/30` | `255.255.255.252` | 4 | 2 | — | Point-to-point link (router P2P / BGP peering) |
| `/28` | `255.255.255.240` | 16 | 14 | 11–12 | Small service subnet (load balancers, bastions) |
| `/24` | `255.255.255.0` | 256 | 254 | 251 | Standard Availability Zone (AZ) subnet for VMs / DBs |
| `/20` | `255.255.240.0` | 4,096 | 4,094 | 4,091 | Kubernetes worker node and pod subnet (CNI) |
| `/16` | `255.255.0.0` | 65,536 | 65,534 | 65,531 | Root CIDR block for an entire regional VPC / VNet |

> **IPAM Design Rule:** Always allocate non-overlapping CIDR blocks across all environments (`prod`, `stage`, `dev`) and sites (`on-prem`, `cloud`) to enable seamless routing over VPN / Direct Connect / BGP without double NAT.

### 3.3. Reference Persistent Linux Network and Kernel Tuning Profile (`/etc/sysctl.d/99-devops-production.conf`)

```ini
# 1. Socket and incoming connection queues
net.core.somaxconn = 65535
net.core.netdev_max_backlog = 65536
net.ipv4.tcp_max_syn_backlog = 65535

# 2. Protection against SYN floods and PMTUD Blackholes in tunnels/overlays
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_mtu_probing = 1

# 3. Ephemeral port pool and fast socket reuse
net.ipv4.ip_local_port_range = 10240 65535
net.ipv4.tcp_tw_reuse = 1
net.ipv4.tcp_fin_timeout = 15
net.ipv4.tcp_keepalive_time = 300
net.ipv4.tcp_keepalive_intvl = 30
net.ipv4.tcp_keepalive_probes = 5

# 4. Connection tracking table (when nf_conntrack module is active)
net.netfilter.nf_conntrack_max = 1048576

# 5. Virtual memory and filesystem limits
vm.swappiness = 10
vm.min_free_kbytes = 262144
fs.file-max = 2097152
fs.inotify.max_user_watches = 524288
fs.inotify.max_user_instances = 8192
```
Apply with: `sysctl --system` (always managed and deployed via Ansible/Puppet/Salt/Cloud-init).

---

## 4. Version Control Systems (Advanced Git)

### 4.1. Choosing a Branching Strategy

| Strategy | When to Choose | Core Rules |
|---|---|---|
| **Trunk-Based Development (TBD)** | Microservices, mature CI/CD, frequent deployments (multiple times per day), Feature Flags in place | Short-lived branches (`< 1-2 days`) merge into `main` via Squash/Rebase. Releases are cut via tags or release branches off `main`. |
| **GitHub Flow / GitLab Flow** | Web services and infrastructure repositories (IaC / GitOps) promoting across environments (`main -> stage -> prod`) | Every task lives in its own branch with a mandatory MR/PR, green pipeline checks, and peer approval. |
| **GitFlow** | Packaged/on-prem software with versioned releases and long-term support across multiple minor branches (LTS) | Separates `develop`, `release/*`, `hotfix/*`, and `main`. High merge overhead — avoid for fast-moving microservices unless strictly required. |

### 4.2. Git Engineering Practices and Recovery

- **Safe History Updates and Rewriting:**
  - Never run a blind `git push --force` — always use `git push --force-with-lease`, which aborts the push if a teammate has pushed new commits to the remote branch.
  - Interactive rebase with automatic fixup squashing: `git commit --fixup <sha>` followed by `git rebase -i --autosquash origin/main`.
- **Automated Binary Search for Build- or Infra-Breaking Commits (`git bisect`):**
  ```bash
  git bisect start
  git bisect bad HEAD
  git bisect good v1.4.0
  # Automatically run a verification script at each binary search step
  git bisect run ./scripts/verify-infra.sh
  git bisect reset
  ```
- **Emergency Recovery of Lost Commits/Branches:**
  - `git reflog --date=iso` — locate the SHA prior to a bad `reset --hard` or `rebase`, then run `git branch recovery-branch <SHA>`.
- **Cryptographic Signing and Supply-Chain Security in Git:**
  - Enable commit and tag signing using GPG or SSH keys (`git config commit.gpgsign true`, `git config gpg.format ssh`).
  - On protected branches (`main`, `production`), block direct pushes, require signed commits, enforce passing CI status checks, and mandate at least 1–2 approvals (via `CODEOWNERS` for `terraform/`, `k8s/`, `.github/`).
- **Advanced Techniques for Monorepos and Parallel Work:**
  - **`git worktree`:** keep multiple branches checked out simultaneously in separate directories (`git worktree add ../hotfix-prod main`) without `git stash` or re-cloning the repository.
  - **Scaling Large Repositories:** use blobless partial clones (`git clone --filter=blob:none <url>`) and sparse directory checkouts (`git sparse-checkout set infra/k8s`).
  - **Git Hooks and `git rerere`:** enable `git config --global rerere.enabled true` (automatically records and reuses conflict resolutions) alongside client/server hooks (`pre-commit` for `gitleaks` and linters, `commit-msg` for Conventional Commits validation).
  - **Deep Code History Search (Pickaxe):** `git log -S "MAX_CONNECTIONS" -p` (finds commits where a string was introduced or removed) and `git blame -w -C -C -C <file>` (ignores whitespace and tracks lines moved or copied across files).
