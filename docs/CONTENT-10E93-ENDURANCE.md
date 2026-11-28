# CONTENT-10E9.3 — Endurance acceptance (development candidate)

Base: CONTENT-10E9.2. Scope frozen; default 64, experimental 128. No gameplay, wire protocol, database migration, client or art change.

## Changes
- `LoopMetrics.finish()` emits the remaining partial timing window and a completion marker only after the scheduler has terminated. Shutdown waits up to 5 seconds for scheduler termination after checkpoint/cleanup (metrics-enabled only). A timeout or interruption marks timing evidence incomplete. This does not bound the duration of the preceding synchronous DB checkpoint.
- Strict operation gate now requires full requested timing coverage, a unique final completion marker, and exactly one METRICS and LATENCY record. Older logs without the marker cannot satisfy the new gate. Performance budgets unchanged. Timing coverage measures scheduler elapsed windows, including the setup/teardown edges, not workload-only CPU time.
- Manual 30-minute CI matrix includes both 64 and 128 guests for mixed and sustained-combat workloads, with separate artifacts. Remote execution not performed here.

## Reproduction
From repository root on Java 21 / Python 3:

```sh
mkdir -p /tmp/mm93
javac -encoding UTF-8 -d /tmp/mm93 server/src/*.java tests/*.java
for t in tests/*Test.java; do java -cp /tmp/mm93 "$(basename "$t" .java)" || exit 1; done
python3 tests/operation_gate_test.py
python3 tests/mixed_load.py --players 128 --seconds 60 --build /tmp/mm93 --server-log mixed-server.log > mixed.log
python3 tests/operation_gate.py mixed-server.log mixed.log --players 128 --seconds 60 --workload mixed_load
```

For release evidence, repeat with both workloads (`mixed_load`, `sustained_combat`), both capacities (64, 128), `--seconds 1800`, and distinct log files. Run actual PostgreSQL and Godot gates independently; Guest tests cannot replace them.

## Local results
Sequential localhost runs with Java 21. Baseline 10E9.2 mixed workload: 60.51 s, 14,336 PONG, 1,472 buys and 1,472 sells, exact balances; timing summary is historical and lacks the new completion marker. Final 10E9.3 mixed: 60.43 s, 128 Guests, 14,336 PONG, 77,312 snapshots, 1,472 buys and 1,472 sells, 12 HIT messages, exact balances; tick max 15.212 ms, broadcast max 34.734 ms, P99 6.429 ms, final partial window 1.471 s, strict gate PASS. Final sustained combat: 15.26 s, 128 Guests, 6,656 PONG, 371 hits, 92 kills, 118 fighters with hits, exact reward ledger; tick max 34.049 ms, broadcast max 36.560 ms, P99 38.635 ms, strict gate PASS. No production performance improvement is inferred from these individual runs. Actual evidence under `docs/evidence/content10e93/`.

## Release blockers
30-minute mixed/combat (both capacities), actual PostgreSQL with JDBC and durable recovery/load, Godot, target-host production measurement and TLS remain open. Mixed combat intensity is limited (12 HIT messages); neither workload uses real account persistence. No claim of long-duration leak freedom. JDBC remains synchronous under the simulation lock. Keep default admission 64, experimental 128. No additional content until these gates close.

Java regression: 95/95 test classes, 265 PASS lines, exit 0. Gate regression and YAML matrix parsing passed. Production comparison: 65/67 old Java files unchanged; all 197 client files and 42 database files unchanged.
