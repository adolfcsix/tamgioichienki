# CONTENT-10E8.3 — Simulation lock stability

Scope: replace the global simulation monitor in Main with one non-fair ReentrantLock. The six acquisition sites retain their original protected regions and release on every exit via finally. Reentrancy is required because send/close and persistence-related paths can call one another. All 53 harnesses using Main.LOCK now use the same explicit lock. No change to gameplay, persistence semantics, schema or client assets. Capacity default remains 64, experimental 128.

## Evidence (local OpenJDK 21.0.12.1)
- All 93 Java test classes exit successfully, 261 PASS lines.
- SimulationLockTest with two carriers and 64 contenders: pass; independent virtual work completes while the owner is parked, mutual exclusion remains intact, contenders drain, nested acquisition works. On 10E8.2, the equivalent test with synchronized(Main.LOCK) in place of explicit acquisition failed with `contenders starved carriers`; reentrancy hold-count assertion is specific to the new lock. This is a deliberately constrained synthetic test, not a database outage or production benchmark.
- 128 Guest TCP fighters, six rooms, 15.15s: 380 hits, 95 kills, 119 fighters with hits, 6656/6656 PONGs, 19456 snapshots, exact reward ledger. RTT P95 16.581ms, P99 32.506ms; maximum snapshot gap 140.905ms. Startup maximum tick 64.933ms, broadcast 183.245ms, both exceeding budget. The initial 30s run was interrupted by the execution environment around 25s and is not a pass; retained partial logs separately.
- CI includes the constrained simulation-lock test. Remote workflow has not been run.

## Limits / next gate
The global lock still serializes simulation and JDBC persistence, including close paths. AccountStore retains its own synchronized JDBC methods; real driver blocking and monitor pinning have not been addressed or verified here. This change avoids the tested monitor contention failure but does not remove all carrier starvation risks or prove improved broadcast latency. No async persistence or automatic transaction retry was introduced. PostgreSQL, Godot, 30-minute load, real DB failure under concurrent gameplay and production capacity remain open. Run the existing manual operational gates before production sign-off.

Reproduce (repository root):
```sh
mkdir -p /tmp/mmorpg-test
javac -encoding UTF-8 -d /tmp/mmorpg-test server/src/*.java tests/*.java
java -Djdk.virtualThreadScheduler.parallelism=2 -Djdk.virtualThreadScheduler.maxPoolSize=2 -cp /tmp/mmorpg-test SimulationLockTest
python3 tests/sustained_combat.py --players 128 --seconds 15 --build /tmp/mmorpg-test --server-log combat-server.log
```
See `docs/evidence/content10e83/` for actual logs.
