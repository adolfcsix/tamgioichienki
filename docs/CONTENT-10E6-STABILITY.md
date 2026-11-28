# CONTENT-10E6 — Mixed traffic and snapshot allocation

Scope: retain 10E5 storage fencing, default 64 and experimental 128 player caps, protocol and balance. No migration or Godot changes.

## Changes
- Reuse a local StringBuilder across recipients of one broadcast; output remains an immutable String before enqueue, including S| prefix. Reset per recipient; discard scratch larger than 131072 characters before subsequent use. No shared mutable state across broadcast calls. Do not change simulation locking or reliable-event ordering.
- Empty refinement maps serialize directly to the same `{}` string.
- New SnapshotScratchTest validates queued immutable state and private gold across all three races; 9 old/new parity fixtures additionally match byte-decoded JSON.
- New mixed_load.py and MixedLoadHarness use real local TCP, test-only seeded initial state, checks for exact buy/sell balances, combat hits, movement, shop zone transitions, PONG and snapshot liveness. Standalone 300-second manual CI job added; not executed here.

## Evidence
- Java 21: 88/88 classes, 253 PASS lines. No changes outside Main.java and Forge.java in server/src.
- Allocation harness (128 stationary guests in one room, 160 warm-up and 200 measured broadcasts, 3 separate JVM runs per build, -Xms128m -Xmx512m): 10E5 median 4,941,033,920 allocated bytes; 10E6 median 1,938,936,416 bytes (~60.8% less). Thread allocation bytes, not live heap, not TCP/DB performance. Median elapsed 673.337 vs 511.600 ms, exploratory only. No claim of production speedup.
- Preliminary mixed TCP test, 65.52 s: 128 guests, 15,488/15,488 PONG, 1,600 buys + 1,600 sells, 96 hit messages, 83,909 snapshots, exact shop balances. Preliminary script sent stationary input (and an unsupported REVIVE command for dead fighters, ignored by server); final script removes this and uses actual movement input. Log retained as preliminary evidence, not full movement gate.
- Final mixed TCP script 20.49 s: 128 guests, 4,864/4,864 PONG, 512 buys + 512 sells, 12 hit messages, 26,240 snapshots, movement and shop zone transitions checked, exact balances. No DB; not a soak of 5 minutes.
- Preliminary server metric windows (65 s logged): 1,305 ticks, 653 broadcast scheduler calls, 1 skipped broadcast, 1 tick >50ms (max 78.842ms), 2 broadcast >100ms (max 155.358ms). 148 GC pauses; sampled heap peak 48,589,896 bytes, many GC logs end at 9–10 MiB. Short observation only; no proof of absence of leaks. No comparable baseline network benchmark; do not claim reduced GC on TCP relative to 10E5.
- All evidence logs in docs/evidence/content10e6. PostgreSQL/JDBC, Godot and remote CI remain unexecuted. Load cap unchanged.

## Run
`python3 tests/mixed_load.py --players 128 --seconds 300 --server-log mixed-server.log`
For isolated allocation profiling compile server and test harness and run `java -Xms128m -Xmx512m -cp <build> SnapshotAllocationHarness`. Run the same harness against both source revisions separately; do not compare under competing workloads. Run longer durations up to 1800 seconds with representative traffic on target hardware before capacity changes.

## Next
10E6 remains partially accepted: 5–30 minute mixed TCP soak, PostgreSQL authenticated load, Godot and performance budget still open. Then 10E7 fault recovery and 10E8 operational acceptance. No expansion or increase in production cap.
