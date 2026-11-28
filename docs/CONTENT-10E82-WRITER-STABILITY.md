# CONTENT-10E8.2 — Virtual writer stability

## Scope

Production change restricted to `server/src/OutboundQueue.java`. Java 21's monitor-based wait can occupy carrier threads, notably with idle virtual writers. Replace the monitor and `Object.wait` with a private `ReentrantLock` and `Condition`; keep queue bounds, reliable-message FIFO, snapshot replacement barriers, snapshot eviction preference, and shutdown behavior. No socket I/O occurs under this queue lock. Normal shutdown wakes all waiters and interruptible polling releases the lock. No client protocol, gameplay, persistence schema, capacity default or supervisor change.

## Reproduce

From repository root using Java 21 and Python 3:

```sh
mkdir -p server/build runtime-evidence
javac -encoding UTF-8 -d server/build server/src/*.java tests/*.java
java -Djdk.virtualThreadScheduler.parallelism=2 -Djdk.virtualThreadScheduler.maxPoolSize=2 -cp server/build VirtualWriterQueueTest
python3 tests/sustained_combat.py --players 128 --seconds 30 --server-log runtime-evidence/combat-server.log
python3 tests/connection_soak.py --players 128 --seconds 65 --server-log runtime-evidence/soak-server.log
```

The limited-carrier test is additionally enforced by progression CI. Same test on the 10E8 queue fails after only 2/64 virtual writers enter polling with two carriers; 10E8.2 passes 64/64 and interruption cleanup. This is a deliberately constrained test, not a deployment sizing recommendation. Full suite: 92 Java classes, 260 PASS lines. Existing MultiplayerQueueTest and ConnectionLifecycleTest verify reliable FIFO, 10,000 replaceable snapshots, bounded overflow, zone/private-state isolation, timeout and shutdown.

The 128-Guest active combat test: 30.10 seconds, 672 hits, 168 kills, 96 distinct fighters with hits, 13,056/13,056 PONG, 38,528 snapshots and exact reward ledgers. Tick max 31.046ms (no over-budget ticks); broadcast max 167.383ms (one over-budget callback), PING P99 52.965ms. Different duration and workload timing than historical 10E8; no controlled end-to-end speedup claim.

## Open gates

This fixes one verified queue starvation mechanism, not every Java 21 carrier-pinning site. The global simulation monitor, synchronous JDBC and socket writer can still introduce delays; timing peaks remain. Guest localhost tests are not authenticated or production network tests. Default 64, experimental 128 unchanged. PostgreSQL/JDBC and Godot unavailable locally. 30-minute mixed/active/Boss endurance, authenticated database load, restore/recovery, actual client runtime, latency SLO and remote CI are not signed off. No production capacity increase. Prior historical evidence remains distinct.

## Additional executed connection soak

128 Guest sessions, 65.60 seconds; blocked reader removed and same identity resumed after 5.30 seconds, six periodic reconnects with rotated tokens, 7,868/7,868 PONG, expired token rejected and old name released. No detected server exception; clean shutdown. See `docs/evidence/content10e82/soak.log` and `soak-server.log`. This is not the 30-minute gate.
