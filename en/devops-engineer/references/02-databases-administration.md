# 02. Database Administration, Replication, and Scaling

> **OPEN DBMS SELECTION PRINCIPLE:** The DBMSs listed below (PostgreSQL, MySQL/MariaDB, YugabyteDB/CockroachDB, Redis/Valkey/KeyDB, MongoDB, ClickHouse, Tarantool, Cassandra/ScyllaDB, Elasticsearch/OpenSearch, Kafka/RabbitMQ, etc.) serve as **baseline reference examples, NOT an exhaustive list**.
> - If a project already runs a specific DBMS in production — diagnose, tune, and scale that engine rather than proposing a database migration without an explicit architectural request.
> - When designing a new system, choose a DBMS based on engineering criteria (data model, read/write profile, ACID vs. BASE guarantees, distribution requirements, RPO/RTO).

---

## 1. Architectural DBMS Selection and Classification Matrix

| DBMS Class | Technology Examples (non-exhaustive) | Workload Profile and Guarantees | Typical High Availability (HA) and Scaling Topology |
|---|---|---|---|
| **Relational (RDBMS)** | PostgreSQL, MySQL, MariaDB, MS SQL Server, Oracle | Strict ACID, complex JOINs, transactional integrity (OLTP) | Primary-Standby replication (Streaming/Binlog/AlwaysOn) + auto-failover orchestrator (Patroni, Orchestrator) + connection pooler (PgBouncer, Odyssey, ProxySQL). |
| **Distributed SQL (NewSQL)** | YugabyteDB, CockroachDB, TiDB | Horizontal write scaling + distributed ACID over Raft/Paxos | Quorum shard/tablet replication across zones (RF=3/5), clock synchronization (NTP/Chrony, HLC), geo-partitioning, and Follower Reads. |
| **In-Memory / Key-Value** | Redis, Valkey, KeyDB, Tarantool, Dragonfly | Sub-millisecond latency, caching, sessions, queues, rate limiting | Master-Replica + Sentinel or sharded Cluster; in KeyDB — multithreading and Active-Active replication. |
| **Document and Wide-Column NoSQL** | MongoDB, Couchbase, Apache Cassandra, ScyllaDB | Flexible schema (JSON/BSON) or ultra-high write throughput without JOINs | MongoDB: Replica Set (Oplog) + Sharded Cluster. Cassandra/Scylla: leaderless ring with tunable quorum (`LOCAL_QUORUM`). |
| **Columnar Analytical (OLAP)** | ClickHouse, Greenplum, Apache Doris, StarRocks | Real-time aggregation across billions of rows, telemetry, logs, BI | Table sharding + replication (`ReplicatedMergeTree` via ClickHouse Keeper / ZooKeeper), Compute and Storage separation (S3). |

---

## 2. Tuning, Connection Pooling, and Performance

### 2.1. Universal OS Tuning Rules for Any DBMS

1. **Memory and Swap:**
   - `vm.swappiness = 1..10` (minimize swapping out DB buffer pool pages while avoiding `0` on older kernels to prevent sudden OOM kills).
   - Disable **Transparent Huge Pages (THP)** persistently via `systemd`/`tuned` (THP causes latency spikes and memory fragmentation during `fork()`/CoW in Redis/KeyDB, MongoDB, and PostgreSQL).
   - For large PostgreSQL/Oracle instances, allocate static **HugePages** (`vm.nr_hugepages`) to shrink Page Tables and reduce TLB misses.
2. **Disk Subsystem and Filesystem:**
   - Mount data volumes with `noatime,nodiratime` (XFS or ext4).
   - Separate the primary dataset and the write-ahead log (**WAL / Binlog / Redo Log / Raft WAL**) onto dedicated physical disks/volumes, since WAL is highly sensitive to `fsync` latency (`w_await < 2..5 ms`).
   - Set the I/O scheduler for NVMe/SSD/virtual disks to `none` or `mq-deadline`.

### 2.2. Baseline Configuration Guidelines (PostgreSQL Example)

- `shared_buffers` = `25%` of node RAM (the remainder leverages the OS page cache).
- `effective_cache_size` = `75%` of RAM (cost hint for the query planner).
- `work_mem` = size conservatively (`16MB–64MB`), as it can be allocated per sort/hash operation across every concurrent connection.
- `maintenance_work_mem` = `1GB–2GB` (accelerates `VACUUM` and `CREATE INDEX`).
- `checkpoint_completion_target = 0.9`, `max_wal_size = 16GB..64GB` (spreads dirty buffer writes over time, eliminating checkpoint I/O spikes).
- **Connection pooling is mandatory:** opening > 200–300 direct active sessions to PostgreSQL degrades performance due to context switching and per-backend memory overhead. Place **PgBouncer** or **Odyssey** in `transaction` pooling mode in front of the database.

### 2.3. Baseline Guidelines for In-Memory and NewSQL (Redis / Valkey / KeyDB, YugabyteDB / CockroachDB)

- **Redis / Valkey / KeyDB:**
  - Always enforce a hard ceiling with `maxmemory <65-75% RAM>` and an explicit eviction policy (`allkeys-lru` / `volatile-lru` for caches, `noeviction` for persistent queues), leaving memory headroom for Copy-on-Write during background `BGSAVE` / `BGREWRITEAOF`.
  - For cross-site replication, increase the circular replication backlog (`repl-backlog-size`, e.g., `256mb–1gb`) and `client-output-buffer-limit replica 1024mb 256mb 120` so brief network blips do not trigger an endless `Full Resync` loop.
- **Raft Clusters (YugabyteDB / CockroachDB / Patroni etcd):**
  - Strictly monitor time synchronization via `chrony` (`clock skew < 10–20 ms`); otherwise Hybrid Logical Clocks (HLC) consistency breaks and nodes eject themselves from the cluster.
  - Explicitly cap process memory (`--memory_limit_hard_bytes` in YugabyteDB, `--cache` and `--max-sql-memory` in CockroachDB) to prevent OS-level OOM kills.
  - Pin partition/tablet leaders to the primary availability zone (`preferred_zones`) and use **Follower Reads** for read replicas in remote data centers.

---

## 3. Replication Diagnostics and Troubleshooting

### Triage Algorithm for Growing Replication Lag

1. **Check for network-layer bottlenecks (L3/L4):**
   - Look for packet loss, TCP retransmissions (`TcpExtTCPRetransSegs`), or a PMTUD blackhole between primary and replica.
   - Verify whether link bandwidth is saturated during a bulk `UPDATE`/`BACKFILL`.
2. **Check disk and CPU on the replica (Apply Bottleneck):**
   - Run `iostat -xz 1` on the replica: if `w_await` is high or disk utilization is at 100%, the replica physically cannot keep up with replaying WAL/Binlog/Oplog.
   - For single-threaded replication (e.g., classic MySQL without parallel workers), enable multithreaded apply (`replica_parallel_workers = 8..16`, `replica_preserve_commit_order = ON`).
3. **Check read conflicts on the replica and WAL retention on the primary:**
   - In PostgreSQL, long-running analytical queries on a replica stall WAL replay (`max_standby_streaming_delay`), while abandoned replication slots (`pg_replication_slots` with `active = false`) fill up the primary's disk with retained `pg_wal` segments.
   - **PostgreSQL diagnostic queries:**
     ```sql
     -- Check replica lag and status on the primary
     SELECT client_addr, state, sync_state,
            pg_wal_lsn_diff(pg_current_wal_lsn(), sent_lsn) AS send_lag_bytes,
            pg_wal_lsn_diff(sent_lsn, write_lsn) AS write_lag_bytes,
            pg_wal_lsn_diff(write_lsn, replay_lsn) AS replay_lag_bytes
     FROM pg_stat_replication;

     -- Find inactive replication slots retaining WAL
     SELECT slot_name, plugin, active,
            pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained_wal
     FROM pg_replication_slots
     WHERE NOT active;
     ```

### 3.1. Database Maintenance (Autovacuum, Bloat, Locks) and Scaling (Partitioning, Sharding, Switchover)

1. **Controlling Bloat, Autovacuum, and Preventing XID Wraparound (PostgreSQL Example):**
   - In MVCC engines, `UPDATE` and `DELETE` do not overwrite rows in place; they create new row versions (`dead tuples`). If `autovacuum` falls behind cleaning them up, tables bloat, and as transaction age (`age(datfrozenxid)`) approaches 2 billion, the database shuts down writes in an emergency state to prevent data corruption (**Transaction ID Wraparound**).
   - Tune hot tables individually: `ALTER TABLE payments SET (autovacuum_vacuum_scale_factor = 0.01, autovacuum_vacuum_cost_limit = 2000);`. Reclaim bloated table space online without exclusive locks using `pg_repack`.
2. **Lock and Slow Query Diagnostics:**
   - Enable `pg_stat_statements` / `slow_query_log` and inspect execution plans via `EXPLAIN (ANALYZE, BUFFERS)` (pay attention to `shared read` vs. `shared hit` and `Seq Scan` on large tables).
   - Quickly locate blocking sessions in PostgreSQL:
     ```sql
     SELECT pid, pg_blocking_pids(pid) AS blocked_by, state, wait_event_type,
            now() - query_start AS duration, left(query, 120) AS query
     FROM pg_stat_activity
     WHERE cardinality(pg_blocking_pids(pid)) > 0;
     ```
3. **DBMS Scaling Patterns and Split-Brain Protection:**
   - **Read/Write Split and Read Replicas:** offload reporting and read queries to replicas via a proxy/load balancer (HAProxy polling Patroni HTTP endpoints `:8008/primary` and `:8008/replica?lag=10MB`, or ProxySQL for MySQL) while accounting for slightly stale reads (`Eventual Consistency`).
   - **Declarative Partitioning:** split large tables (`> 50–100 GB`) by time (`RANGE` by month/day via `pg_partman`) or hash (`HASH`), enabling instant archival cleanup via `DROP TABLE partition_old` instead of expensive `DELETE` operations and keeping active partition indexes in RAM.
   - **Horizontal Sharding:** distribute writes across multiple nodes using a high-cardinality, evenly distributed `shard_key` (`tenant_id`, `user_id`) via native mechanisms (YugabyteDB, CockroachDB, MongoDB Sharded Cluster, Redis Cluster `16384` hash slots, ClickHouse Distributed) or extensions (Citus, Vitess).
   - **Split-Brain Protection During Auto-Failover:** the cluster orchestrator (Patroni, Raft/etcd/Consul) must enforce a strict odd-node quorum (`3` or `5` nodes across distinct AZs) plus hardware/software **Watchdog (`/dev/watchdog`) + Fencing**, guaranteeing an isolated former primary steps down before the promoted primary accepts writes.

---

## 4. Zero-Downtime DB Schema Migrations (Expand → Backfill → Contract Pattern)

> **IRONCLAD RULE:** Whenever 2 or more application replicas run behind Kubernetes or a load balancer, old and new code versions execute concurrently. Every DB schema migration **must** remain backward-compatible with the currently running application version.

### 4.1. Unsafe vs. Safe Operations in Production

| Task | ❌ Unsafe (Takes Down Production) | ✅ Safe (Zero-Downtime) |
|---|---|---|
| **Renaming a column** | `ALTER TABLE t RENAME COLUMN a TO b;` (breaks running replicas) | Phase 1 (Expand): `ADD COLUMN b` + trigger/dual-write. Phase 2 (Backfill): batched copy. Phase 3 (Switch): deploy code reading `b`. Phase 4 (Contract): `DROP COLUMN a` in a subsequent release. |
| **Adding an index** | `CREATE INDEX idx ON t(col);` (blocks writes to the table) | `CREATE INDEX CONCURRENTLY idx ON t(col);` (PostgreSQL) / `ALGORITHM=INPLACE, LOCK=NONE` (MySQL). |
| **Adding `NOT NULL` / `FOREIGN KEY`** | `ALTER TABLE t ALTER COLUMN c SET NOT NULL;` (full table scan under `ACCESS EXCLUSIVE` lock) | `ALTER TABLE t ADD CONSTRAINT c_nn CHECK (c IS NOT NULL) NOT VALID;` followed by `ALTER TABLE t VALIDATE CONSTRAINT c_nn;` |
| **Preventing lock queues** | Running DDL without timeouts (DDL waits behind a long transaction, queuing every subsequent `SELECT`/`UPDATE` behind it) | Always start migrations with: `SET lock_timeout = '2s'; SET statement_timeout = '10s';` |

### 4.2. Batched Backfill Template Without IOPS and Replication Degradation

Never execute `UPDATE table SET new_col = old_col;` in a single transaction across millions of rows (it bloats tablespace/undo logs, saturates WAL, and stalls replication). Process updates in batches of `5,000 – 10,000` rows with a `50–100 ms` sleep between batches while monitoring replication lag:

```sql
-- Idempotent single-batch step
WITH batch AS (
    SELECT id FROM payments
    WHERE phone_number IS NULL AND user_phone IS NOT NULL
    LIMIT 10000
    FOR UPDATE SKIP LOCKED
)
UPDATE payments p
SET phone_number = p.user_phone
FROM batch b
WHERE p.id = b.id;
```

---

## 5. Backup and Disaster Recovery (Backup, PITR, RPO / RTO)

1. **Logical dumps (`pg_dump` / `mysqldump`) DO NOT replace physical backups and PITR** on databases larger than tens of gigabytes: logical dumps take too long to restore and cannot roll back to an arbitrary second prior to data corruption or human error (`Point-in-Time Recovery`).
2. **Production Backup Standard:**
   - Full physical base backups + continuous transaction log archiving to S3-compatible object storage (e.g., **pgBackRest** / **Wal-G** for PostgreSQL, **Percona XtraBackup** for MySQL, S3 snapshots for YugabyteDB/ClickHouse/MongoDB).
   - **3-2-1-1-0 Rule:** 3 copies of data, on 2 different media types, 1 copy offsite/in another region, 1 immutable copy (Immutable S3 Object Lock / WORM against ransomware), and **0 errors during automated test restores**.
3. **Mandatory Scheduled Restore Drills:**
   A backup that is not regularly verified by automated restoration into an isolated test instance (a scheduled CI/CD Restore Drill checking `SELECT count(*)`, checksums, and actual **RTO** duration) must be treated as non-existent.
