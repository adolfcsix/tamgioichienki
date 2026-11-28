# CONTENT-10E4 — Snapshot work reduction and crowded-room soak (candidate)
Base: CONTENT-10E3. Default cap remains 64; 128 is an experimental loopback guest cap. No game rules, database migrations, client code, protocol fields or art changes.

## Implementation
- Cache a single achievement projection on each player, including selected title, full JSON and fame. Key includes race, quest, chapter, trials, power, signature rank, attack level, pet level and immutable achievement state. A changed key rebuilds the projection; no global unbounded cache. No persistence changes.
- Immutable map terrain JSON is initialized once for the existing map IDs. All 19 geometry serializations are checked against the original builders.
- One room view per broadcast: shared players, companions, drops, mob pose/telegraph fields and elevations. Boss contribution is rendered separately per recipient under the world lock. Private homes have their own view; dungeon room keys and zone isolation remain unchanged. Room views are not retained across ticks. Capture the same timestamp for recovery tree and companion snapshot fields. Pre-size the snapshot builder to reduce growth/copies; retained capacity is not pooled.
- Existing network writer remains isolated from simulation, bounded queue and reliable ordering unchanged. Full snapshots still assembled under the world lock: this is work reduction, not a complete lock-free snapshot pipeline. JDBC saves and refresh still hold the lock; do not change transaction semantics without live DB fault tests.
- `tests/connection_soak.py --players 128 --seconds 90 --server-log <path>` extends the existing guest test to 128 crowded-room sockets with a blocked reader, churn, replay rejection, expiry, GC logging and 512 MiB heap cap. 64 remains the test default. CI gate added, not run on GitHub.

## Executed evidence
- `java.log`: 85 Java test classes, 247 PASS lines, exit 0. New SnapshotProjectionTest checks invalidation, terrain parity, shared room fields and recipient-specific boss damage.
- `parity.log`: nine parsed snapshots equal to the base version (three racial deep regions, two personal Boss contribution values and one private home each). Fixture in `tests/SnapshotParityHarness.java`; compare its JSON output compiled against each version.

- `soak128.log` and `soak128-server.log`: 128 guest sessions, 90.28 s, 10,789/10,789 PONG, eight reconnects with rotated tokens; slow reader disconnected and resumed identity at 5.28 s; expired token rejected. Logged windows: 1,807 ticks, 903 broadcast attempts, zero ticks over 50 ms, two broadcasts over 100 ms, one skipped broadcast. Max tick 49.281 ms; max broadcast 134.674 ms; two tick periods late. After first two windows, broadcast averages 6.558–12.167 ms. Peak sampled heap usage 66,911,856 bytes (not process RSS); 387 young GC pauses, max 15.488 ms, post-GC heap 3–11 MiB. Frequent allocations remain a priority. Java regression/parity compiled and ran during parts of this soak; no controlled benchmark comparison.
- `combat64.log`: 64 sockets, 20 Boss hits, ten eligible payouts, exact reward pools, zero duplicate rewards; 1,920 PONG, 9,600 snapshots over 15.07 s. One broadcast peak 159.303 ms at startup; no tick execution exceeded budget in logged windows.

## Outstanding gates
- A 90-second local guest soak is not a production load certification or leak proof. Long 30-minute-plus load, concurrent real DB writes with fault injection, WAN conditions, full Godot runtime and recovery after process restart remain pending. No measured head-to-head throughput improvement is claimed from separate workloads.
- Next CONTENT-10E5: bounded JDBC timeout/fault tests, transactional save correctness, isolation of slow database operations with safe acknowledgment and optimistic version ordering; keep 64 default. Never acknowledge an uncommitted durable write.
