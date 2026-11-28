# CONTENT-10E9 — Final Stability Acceptance candidate (NOT production accepted)

Base: CONTENT-10E8.4. Scope freeze: gameplay, protocol, client, DB migrations, capacity unchanged (64 default, 128 experimental localhost Guest). No new dependency.

## Changes
- Isolate IOException from closing rejected accepted sockets so a full server does not exit its accept loop on this path. Setup-reset close uses same helper. Regression injects both rejection-close and reset-close errors; this is fault injection, not a real TCP failure reproduction.
- `tests/operation_gate.py` separately evaluates functional evidence and strict timing targets. Missing or ambiguous final PONG, wrong client count, insufficient duration/metric windows, missing samples/ledger, abnormal shutdown and exception evidence block the gate. The two manual 30-minute CI workloads now run the evaluator and retain JSON evidence. No remote CI executed.
- Proposed strict thresholds: P99 PING <=100ms, maximum snapshot gap <=1000ms, no sampled tick >50ms or broadcast >100ms. These are conservative candidate targets, not production SLAs. Existing metrics report complete 5-second windows; partial trailing windows and external hardware/network effects are not fully covered.

## Executed locally
- JDK 21 compile PASS; 94/94 Java test classes, 263 PASS lines (see logs).
- Python strict-gate regression PASS, including short-run rejection and latency budget failure.
- 128 Guest seeded combat fixture, 6 rooms, 15.14s: 6656/6656 PONG, 384 HIT, 96 kills, 123 fighters with hits, 19328 snapshots, exact reward ledger. Functional evidence PASS; strict gate FAIL (tick max 55.883ms, broadcast max 172.246ms). P99 36.828ms, max snapshot gap 157.899ms. Short evidence explicitly rejected for 1800s gate.

## Open release blockers
- Repeat on target hardware, resolve tick/broadcast spikes and measure complete timing coverage; execute both 30-minute jobs on same candidate SHA.
- Real PostgreSQL integration, DB-backed concurrent load, failure, SIGKILL recovery, backup/restore. JDBC remains synchronous under simulation lock. Godot runtime and target-device UI tests. All NOT RUN here (missing runtimes/driver).
- No public deployment: TCP loopback only, TLS absent. No production capacity or durability guarantee.

## Reproduce
`python3 tests/operation_gate_test.py`
`python3 tests/sustained_combat.py --players 128 --seconds 1800 --server-log combat-server.log >combat.log 2>&1`
`python3 tests/operation_gate.py combat-server.log combat.log --players 128 --seconds 1800 --workload sustained_combat`
Repeat with mixed_load and separate logs. A nonzero gate exit blocks strict acceptance; do not replace actual workload exit status with the evaluator exit status. See evidence/content10e9.
