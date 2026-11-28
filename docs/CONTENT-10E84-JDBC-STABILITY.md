# CONTENT-10E8.4 — JDBC lock stability

Scope: replace AccountStore's six synchronized entry points (insertAccount, findLogin, refresh, save, saveBatch, close) with one reentrant lock and finally-based release. The connection remains exclusively owned, serial; SQL, optimistic versions, transaction boundaries, timeout/fence rules, password derivation and migration files are unchanged. No asynchronous writes, retries or pooling.

## Local evidence (Java 21)
- All 94 Java test classes passed; 262 PASS lines. Includes existing failure, rollback, ambiguous COMMIT and shutdown tests.
- JdbcLockTest: with two carrier threads and mock JDBC, park the first write; all 64 contenders reach the lock and unrelated virtual work completes. Release owner; all 65 writes finish, maximum concurrent writes = 1. Same test using original 10E8.3 AccountStore fails with `JDBC lock contenders starved carriers` (exit 1). The stub accepts repeated version values; this test measures lock serialization, not real optimistic concurrency. Actual version-conflict semantics covered by existing mock tests, not a real database here.
- TCP 128 Guest clients, six rooms, 15.13s: 384 hits, 96 kills, 124 fighters with hits, 6,656/6,656 PONG, 19,328 snapshots; exact reward ledger. P95 RTT 19.933ms, P99 24.307ms. An initial invalid duration argument (10 seconds) was rejected before startup and is not counted. Actual run used 15 seconds.
- CI now runs the two-carrier JDBC lock test. Remote workflow not executed.

## Remaining blockers
This removes one monitor contention failure, not real JDBC-driver pinning or global simulation blocking during persistence. SQL is still synchronous under the simulation lock for many paths. No claim of improved overall latency or production capacity. PostgreSQL/JDBC driver and Godot absent locally; actual transaction/load/restore and client acceptance unverified. 30-minute sustained load remains open. Default remains 64, experimental 128. Before production, profile JDBC on real PostgreSQL under account load, verify lock waits and shutdown, and execute existing manual soak/restore gates. Do not introduce asynchronous persistence without explicit ordering, fencing and acknowledgement invariants.

## Reproduce
From repository root:
```sh
mkdir -p /tmp/mmorpg-test
javac -encoding UTF-8 -d /tmp/mmorpg-test server/src/*.java tests/*.java
java -Djdk.virtualThreadScheduler.parallelism=2 -Djdk.virtualThreadScheduler.maxPoolSize=2 -cp /tmp/mmorpg-test JdbcLockTest
python3 tests/sustained_combat.py --players 128 --seconds 15 --build /tmp/mmorpg-test --server-log combat-server.log
```
Evidence: `docs/evidence/content10e84/`.
