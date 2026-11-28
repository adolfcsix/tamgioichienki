# CONTENT-10E3 — Bounded server capacity (candidate)
Base: CONTENT-10E2. No game balance, schema, client or asset changes.

- Preserve default active capacity 64. JVM property `mmorpg.maxPlayers` accepts 1–128, rejects invalid settings. 128 experimental local only. Limit peers to active capacity + 16, pending peers to active capacity, suspended tokens to twice capacity. Login deadline 15 seconds from accept, including incomplete lines; checked at tick and before admission. Existing write timeout, command rate and bounded outbound FIFO remain unchanged. This does not guarantee legitimate admission during a deliberate connection flood.
- Fixed-rate scheduler still ticks at 50 ms. Suppress snapshot broadcasts starting within 75 ms of prior broadcast start, to avoid immediate duplicate serialization when scheduler catches up. Reliable events are not skipped. Metrics `broadcast_skipped` counts omitted broadcasts; `broadcast_count` includes scheduled attempts. Cache immutable shop/gear sale and forge price JSON. Use same captured `now` for cooldown/mob pose serialization. No wire change.
- Initial pending cap 32 caused default 64 simultaneous login regression. Fixed pending cap to active capacity and reran tests. Initial failure and preliminary 128 results retained in evidence, final results below.

## Executed on Java 21, local TCP guest
- 84/84 Java test classes, 245 PASS lines, exit 0. New `ServerAdmissionTest` validates deadline, capacity, bounds, catch-up suppression and cached price parity.
- Default 64: existing `multiplayer_load.py`, 64 concurrent logins, 65th rejected, 320 PONG, 3,264 snapshots, zone isolation.
- Experimental 128, 512 MiB max heap: `capacity_load.py`, 128 in one room then split in two, 129th rejected, 8 idle/partial-line sockets timed out, 2,304 PONG, 23,936 snapshots, min 187 per peer across 18.68 seconds. Slot reclaimed after disconnect. Peak logged heap sample 47,488,000 bytes (not peak process memory); tick max 13.116 ms, one broadcast over 100 ms (152.475 ms), two tick periods late in initial window, one suppressed broadcast. No claim of improvement against a controlled baseline.
- 64 real combat sockets: 20 Boss hits, 10 unique payouts, exact reward pool, 1,920 PONG, 9,601 snapshots, 15.07 seconds. One broadcast peak 129.596 ms.
- CI gate added; not executed on GitHub.

## Remaining risks / next priority
Guest-only short local test, not production certification. 90-second 64-client slow-reader/reconnect test passed on 10E2, not rerun here. Repeat on current build, then 128-client 30+ minute soak (slow readers, disconnect/reconnect, crowded combat, memory/GC/latency percentile tracking). Existing JDBC operations and saves under world lock can stall simulation; require real PostgreSQL fault/latency tests before altering persistence semantics. Preserve transactional and optimistic version checks; do not acknowledge writes early. Godot and PostgreSQL unavailable here, no DB migrations changed. TLS/network deployment/multi-server architecture and actual full playthrough still pending. Keep default 64 until these gates pass. No absolute guarantee against crashes.
