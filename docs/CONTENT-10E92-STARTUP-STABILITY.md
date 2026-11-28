# CONTENT-10E9.2 — Startup & Runtime Stability

Base: CONTENT-10E9.1. No gameplay, protocol, migration or client changes. Default admission 64, experimental 128.

## Changes
- `SnapshotWarmup`: before listener bind and scheduler start, project 48 rounds of detached synthetic characters (count = configured capacity, max 128), distributed across the three starter combat maps and two zones. Negative IDs, no registered player, peer, auth session, reward or persistence operation. Room projection now reads an empty drop list without creating it. No simulation ticks are executed during warmup.
- Startup log `SNAPSHOT_WARMUP`; disable with JVM option `-Dmmorpg.snapshotWarmup=false` for A/B. Warmup is enabled by default; extra startup time and allocation are intentional. This warms projection/JIT paths, not every game/DB path.
- `LoopMetrics` emits aggregate phase windows for room views, encode (including private room views), and enqueue (including possible peer close); these are elapsed timings, not CPU-exclusive attribution. Existing strict thresholds unchanged. Summarizer supports previous logs without the new fields.

## Reproduction
From repository root (Java 21, Python 3):

```sh
mkdir -p /tmp/mm92
javac -encoding UTF-8 -d /tmp/mm92 server/src/*.java tests/*.java
for t in tests/*Test.java; do java -cp /tmp/mm92 "$(basename "$t" .java)" || exit 1; done
python3 tests/summarize_load_test.py
python3 tests/operation_gate_test.py
JAVA_TOOL_OPTIONS=-Dmmorpg.snapshotWarmup=false python3 tests/sustained_combat.py --players 128 --seconds 15 --build /tmp/mm92 --server-log cold-server.log > cold.log
JAVA_TOOL_OPTIONS=-Dmmorpg.snapshotWarmup=true python3 tests/sustained_combat.py --players 128 --seconds 15 --build /tmp/mm92 --server-log warm-server.log > warm.log
python3 tests/operation_gate.py warm-server.log warm.log --players 128 --seconds 15 --workload sustained_combat
```
Cold gate expected to fail in recorded run, not universally. Repeat warm command with different log names. No threshold changed.

## Actual evidence (same build, sequential localhost runs)
| Metric | Cold | Warm 1 | Warm 2 |
|---|---:|---:|---:|
| Tick max ms | 58.194 | 20.968 | 34.530 |
| Broadcast max ms | 172.324 | 55.285 | 71.155 |
| Encode max ms | 161.899 | 33.649 | 46.018 |
| PING P99 ms | 33.749 | 23.907 | 41.859 |
| PONG | 6656/6656 | 6656/6656 | 6656/6656 |
| Combat hits | 384 | 340 | 384 |
| Kills | 96 | 85 | 96 |
| Strict short gate | FAIL | PASS | PASS |

Warmup 6144 projections in 648.799 and 680.626 ms. Java regression 95/95 classes, 264 PASS lines; nine parsed snapshot parity cases matched 10E9.1. Python summary and gate regression passed. Evidence is under `docs/evidence/content10e92/`.

## Limits / release disposition
Development candidate only. One cold run and two warm runs (15 seconds each, seeded Guest) are not a controlled statistical benchmark; not proof of JIT alone or production performance. Metrics aggregate complete scheduler windows, not every instant of the last partial window. No PostgreSQL service/driver or Godot runtime available here. 30-minute soak, remote CI, real authenticated storage/recovery and production TLS remain open. JDBC synchronous under simulation lock is unchanged. Do not raise the default capacity based on these short results.
