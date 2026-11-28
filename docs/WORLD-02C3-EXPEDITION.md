# WORLD-02C.3 — Shared frontier expedition (development candidate)

After claiming both frontier chapters, speak to the local guide and open the Viễn chinh journal page. Accept, then travel to Hẻm Gió (map 9, zone 2). The three races share the existing Hộ Vệ Cổ Thạch encounter; no duplicate Boss or new map. Damage after acceptance is tracked separately from the original payout ledger; both minimum effective damage (24 HP) and the original alive/connected/same-room/range eligibility must hold at the encounter's death. Pet damage credits its owner. The quest proof is stored together with the original boss rewards through the same batch save. Encounter counters remain volatile and clear on defeat/respawn. Stand near the left gate to return using the journal, or use the normal portal (foreign visitors return directly to their own frontier guide). Claim 40 gold and 25 potential once at the guide. The sample side quest is independent. The lore and reward are provisional game-design choices.

Protocol: `FRONTIER_BOSS|ACCEPT/CLAIM/TRAVEL/RETURN|expectedStage`; stage 0 unaccepted, 1 active, 2 credited, 3 claimed. Invalid actions, stale requests, distant NPCs, early claims and foreign zone switches are rejected server-side. Visitors can save at map 9 only with prerequisite progression and zone 2. Migration 024 adds a constrained stage and expands the public-map constraint for this narrow case. Migration 021's marker guard is amended to recognize the newer constraint so startup replay cannot reinstate the older restriction. Do not downgrade to the old server/schema while foreign visitor checkpoints exist.

## Evidence

- Java: 41 test classes, 117 PASS lines (including four expedition groups).
- Assets/static: 44 PASS lines.
- TCP: 6 scripts, 17 PASS lines (expedition 2, original boss contribution 3, sweep 3, frontier 4, chapters 3, samples 2).
- Tests use seeded prerequisites/attack level for TCP scenarios; not a full playthrough.
- PostgreSQL: `python tests/frontier_boss_postgres.py --isolated-db`, configured in CI; NOT RUN here (missing credentials/JDBC). Gate validates gated foreign checkpoints, batch rollback/commit, migration replay and one-time reward after restart; uses direct repository calls for the DB scenarios.
- Godot: NOT RUN, engine unavailable. Client journal/portal/HUD changes need real runtime and visual UAT. Do not release or migrate production until both gates and balance/playthrough review pass.

Next: WORLD-02D — improve world navigation and shared-region routing without expanding beyond tested progression gates.
