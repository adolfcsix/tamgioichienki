# CONTENT-10E9.1 — Performance hardening (candidate, not production accepted)

Base CONTENT-10E9. Gameplay, wire schema, client assets, database migrations and capacity remain unchanged. Default 64, experimental 128 localhost Guest.

## Changes
- Write six nested snapshot projections (support, control, offense, auxiliary, world navigation and party) directly to the existing caller-owned StringBuilder. Keep each legacy json() method as a delegating wrapper; no change to field values or order. Do not move queue publication outside the simulation lock: doing so could reorder old snapshots behind new gameplay events.
- Instrument broadcast lock wait and lock-held duration in existing opt-in loop metrics. Includes room projection, per-player serialization, queue publication and JVM pauses; does not isolate individual sub-phases. Existing complete five-second windows only; trailing partial windows remain a limitation. Summarizer recognizes optional phase fields without fabricating historical measurements.

## Executed local evidence
- Java 21 compile, 94/94 Java classes, 263 PASS lines. Nine JSON snapshots from old/new builds match (three races, Boss contribution and private home). Python gate and optional phase-summary regression pass.
- Allocation benchmark: 200 broadcasts / 128 seeded same-room players, 160 warmup iterations, three alternating fresh JVM runs per version, Xmx512m. Median thread-allocated bytes: 1,941,384,136 -> 1,735,743,392 (10.59% lower). Median elapsed 510.308 -> 466.010 ms; timing is descriptive, not an SLO. No real sockets, simulation ticks or JDBC in this isolated benchmark.
- 128 Guest combat clients, six rooms, 15.14s; 6656/6656 PONG, 384 hits, 96 kills, 124 fighters with hits, 19328 snapshots, exact reward ledger. Functional gate PASS; strict timing gate FAIL: tick max 57.931ms and broadcast max 225.430ms. Lock wait max 0.075ms, locked max 225.422ms; no evidence that contention waiting for the simulation lock caused this broadcast spike in this run. P99 PING 28.258ms, max snapshot gap 137.633ms. Cold-start spike persists; no overall latency improvement claim. Short run rejected for 1800s gate.

## Remaining release blockers
Profile startup/JIT and per-section projection cost on target hardware; complete timing coverage, repeat and run 30-minute workloads. Real PostgreSQL, DB-backed concurrent load/recovery, Godot runtime and remote CI remain NOT RUN (no runtimes/driver here). JDBC still synchronous under simulation lock. No TLS; loopback only. No public release or production capacity guarantee. Do not relax strict timing criteria to mark this candidate accepted.

## Reproduce
`javac -encoding UTF-8 -d server/build server/src/*.java tests/*.java`
`java -Xmx512m -cp server/build SnapshotAllocationHarness`
`python3 tests/sustained_combat.py --players 128 --seconds 15 --server-log combat-server.log >combat.log 2>&1`
`python3 tests/operation_gate.py combat-server.log combat.log --players 128 --seconds 15 --workload sustained_combat`
`python3 tests/operation_gate_test.py`
See docs/evidence/content10e91 for actual logs; compare against 10E9 using the same JDK and hardware.
