# WORLD-02C.2 — Frontier sample quests (development candidate)

## Content
After claiming chapter I, each race may accept one independent collection quest from its own guide. Defeat three frontier hunters to collect the respective quest-only sample: Lông Liệp Dực, Tinh chất Lâm Thiềm, or Mảnh Tinh Liệp. Samples are objective counters, not transferable inventory items. One-time reward: 12 gold and 6 potential. Chapter II can progress concurrently. Values and names are provisional. The old quests, maps, models, loot, boss balance and assets are unchanged.

## Protocol and persistence
`FRONTIER_SIDE|ACCEPT|expectedStage` and `FRONTIER_SIDE|CLAIM|expectedStage` accept only the current side stage (0 available, 1 active, 2 claimed), matching unlocked race/map, living player, and guide proximity. The shared authoritative final-blow path credits only hunter profiles; counters cap at 3. Existing chapter transitions retain side progress. Snapshot `frontierQuest.side` is additive. Migration 023 defaults existing characters to 0/0, enforces valid state and chapter prerequisite, and extends the same optimistic character save as reward currency. Keep client and server versions matched.

## UI
The fifth journal page displays sample name, count, reward and state; the existing frontier page uses stage-sensitive guide dialogue. HUD automatically shows the active chapter, or the sample quest if no chapter is active, in frontier maps. No new graphical assets. Visual layout not accepted until Godot runtime review.

## Verification
40 Java suites: 113 PASS groups. Asset/static suite: 44 PASS groups. Five TCP suites: 15 PASS groups (2 samples, 3 chapters, 4 frontier, 3 boss sweep, 3 boss contribution). Total: 46 suites, 172 PASS groups. TCP sample fixture seeds chapter I completion and reduces monster HP; verifies one actual hunter kill, isolated zones, far/incomplete/stale command rejection and in-memory resume. Full sample collection and one-time reward tested directly in Java for all races, not a complete TCP playthrough. SQL placeholder count checked statically. PostgreSQL/JDBC and Godot unavailable: do not promote or migrate production. Real DB test compiled, not run: `python tests/frontier_samples_postgres.py --isolated-db` with the documented MMORPG_DB_* and MMORPG_JDBC_JAR environment on a disposable database. Covers old route constraints, chapter reward, side reward and restart. Logs in `docs/evidence/world02c2/`.

Next: WORLD-02C.3, link frontier story to existing Boss using legitimate encounter contribution, no change to rewards without balance review. Keep prior BOSS-02C runtime gate open.
