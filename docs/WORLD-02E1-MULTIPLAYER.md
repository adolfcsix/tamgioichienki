# WORLD-02E.1 — Multiplayer snapshot and queue optimization

Development candidate; no runtime acceptance or production capacity claim.

## Changes
- At 10 Hz, public player and companion lists are serialized once per occupied map/zone per broadcast. Private homes always get an owner-only view, never a public room cache. The cache exists only under Main.LOCK for one broadcast. Personal inventory, currency, quest data and Boss contribution remain individually serialized. No changes to the wire format, tick rate (20 Hz), simulation, game rules, client, SQL or art.
- Bounded outbound queue remains at 32 messages. Adjacent pending `S|` full-state snapshots are replaced by the latest snapshot. Reliable events (including WELCOME, SESSION, E, FX, HIT, PETFX and PONG) retain FIFO order and are not coalesced. When full, a reliable message may evict an older snapshot; if only reliable messages remain, disconnect as before. A new snapshot may be skipped if the queue is full and its tail is not a snapshot. An in-flight socket write cannot be replaced. Under overload transient poses may be skipped; Godot visual acceptance is still required.
- This reduces duplicate serialization and stale queued snapshots, not the size of healthy-client packets. No delta protocol, compression or interest radius changes. Shared room membership still grows with room size; no claim of 64+ production CCU.

## Reproduction (JDK 21 + Python 3)
`javac -encoding UTF-8 -d <build> server/src/*.java tests/*.java`, run all `*Test` classes. `python tests/assets.py`, `python tests/multiplayer_load.py`, `python tests/neutral_hub.py`, `python tests/frontier_boss.py`.

Results in `docs/evidence/world02e1/`: 45 Java suites (130 PASS groups), assets (44), load TCP (4), hub TCP (2), Boss expedition TCP (2) = 49 suites / 182 PASS groups. Queue test coalesces 10,000 pending snapshots, checks event order, capacity, wakeup, private homes, zones, personal fields and room transitions. Loopback load: 64 guests in one starter village, 65th rejected, 25 rounds of movement input over about 5.07 seconds, 320 PONG replies, 3,264 state snapshots (51 per guest in the measurement window), then 32 guests move to zone 2. No DB or graphical clients; no artificial latency, socket congestion, prolonged soak, CPU or heap benchmark, or before/after timing comparison. Queue test simulates backlog deterministically, not OS-level throttling.

## Next gates
WORLD-02E.2: longer load, backpressure/disconnect/reconnect, tick-duration and memory measurement under combat, followed by isolated PostgreSQL and Godot runtime/visual acceptance. Do not promote to release while BOSS-02C runtime and visual acceptance remain open.
