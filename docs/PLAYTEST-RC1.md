# Playtest RC1 — acceptance hardening (scope frozen)

Base ART-10J. No changes to production client, server, SQL or third-party files. This remains a local Guest candidate, not production approval.

The warmup log is emitted before the server binds. 82 Guest scripts with stale first-line startup handling now use the existing shared `guest_server` context (including shutdown, combat and multiplayer). It waits for the exact port-specific readiness marker, imposes a timeout, uses a file rather than an undrained output pipe, and strips DB/JDBC/health variables for Guest isolation. Two PostgreSQL scripts also use bounded file-backed readiness; their actual DB execution remains blocked. The test helper was updated, making 85 changed test files total. Gameplay assertions were retained. Python syntax compilation passed. These are test harness changes, not fixes to gameplay or production-server capacity.

## Evidence

- JDK 21 compilation of production and Java test sources passed. All 97 Java test classes passed in ART-10J (not rerun in this checkpoint).
- 64 Guest active combat, 90.26 seconds, six rooms, 1,600 hits, 384 kills, 64 fighters with hits, 20,672/20,672 PONG, 57,729 snapshots, exact reward ledger. Strict operation gate PASS; P99 14.737 ms, max snapshot gap 183.049 ms, max tick 14.479 ms, max broadcast 31.175 ms, no budget overruns.
- Five selected Guest scenarios executed using their existing `run` functions and the shared launcher, with a common compiled build: shutdown/restart, story campaign, achievements, Boss combat and multiplayer admission/zone isolation. All passed. Shutdown rerun against the final extracted readiness helper also passed.
- Not all 82 migrated Guest scripts were executed individually. The two DB script changes have syntax checks only, not actual PostgreSQL tests.
- See `docs/evidence/playtest1/` for logs and strict gate output. The final preflight is deliberately NOT ACCEPTED; available gates show NOT_RUN, not PASS, because the full command was not executed.

## Next acceptance gates

Follow `ART-10J-ACCEPTANCE.md` for Windows local Guest play and `FINAL-STABILITY-RC2.md` for isolated PostgreSQL and full 30-minute gates. The environment has no Godot or PostgreSQL tools, and the attempted Godot download failed DNS resolution. Verify Godot import, actual two-client play, FPS, touch, sound, PostgreSQL persistence and backup/restore, then run the four Guest and one account 30-minute gates with the same source fingerprint. Keep default capacity 64; 128 remains experimental. TLS/public transport unresolved; no public release approval. Do not expand gameplay or art before feedback.
