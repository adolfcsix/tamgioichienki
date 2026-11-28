# CONTENT-10B2 — Expedition mastery (development candidate)
Base: CONTENT-10B. Existing seven campaign chapters and first four expedition stages are unchanged. Stage 4 (old terminal state) now starts the optional mastery extension; no previous reward is repeated.

| Stage (zero-based) | Objective | Credit |
|---|---|---|
| 4 | Successfully refine a currently worn item to +2 or above | Real Forge success, not ownership or equip action; existing cost, odds and protection remain |
| 5 | Defeat the racial deep world boss in zone 2 | Fresh effective contribution at least 10% of max HP, plus existing payout eligibility |
| 6 | Report to hub guide while alive and nearby | 8 gold and 4 potential exactly once; stage 7 marks completion |

Bosses: Nhân — Phong Bạo Long (42 damage); Lục — Cổ Mộc Thần (50); Tinh — Tinh Uyên Ma Giáp (40). A separate transient per-encounter damage ledger credits only hits made while stage 5 is active; the ledger resets on encounter reset. Existing reward rules cover map, zone, survival, proximity and online status. No credit for an unrelated boss or an earlier fight. The "ấn chứng" is a completed journal milestone, not an inventory item. No new asset or combat-stat changes. Total additional campaign and expedition currency is 60 gold / 30 potential before costs (provisional).

Migration 040 extends the stage constraint to 0–7 without changing stored values. Historical migration 039 now skips its old constraint when the named 040 constraint exists, because AccountStore replays migrations at startup. Back up DB, use matching client and server, and do not downgrade to 10B after advancing past stage 4. Final claim, forge and boss reward use the existing authoritative persistence path; no new client grant command.

## Verification
`docs/evidence/content10b2/`: 80/80 Java test classes, 232 PASS lines before the final narrow dispatch persistence correction; recompiled all Java and reran StoryMasteryTest and StoryTrialsTest afterwards, both passed. TCP: 6 forge/report groups, 3 live racial boss kills, 6 previous trial groups, 3 normal-dungeon checks (real three waves, eligible payout vs idle member, resume/replay). Re-ran mastery TCP after dispatch correction. Fixtures seed starting stages/gear/position; not a continuous playthrough. PostgreSQL gate extended to restart after stages 5 and 7; not run due to missing credentials and JDBC. Godot unavailable. Earlier full hard dungeon and basic fusion TCP regressions remain open.

Commands: `python tests/story_mastery.py`, `python tests/story_boss.py`, `python tests/story_dungeon.py`, `python tests/story_trials.py`. Optional isolated DB only: `python tests/story_trials_postgres.py --isolated-db`.

Next: close release gates (PostgreSQL fresh/upgrade/restart, Godot journal, hard dungeon/basic fusion TCP); then deepen existing side/daily quests with bounded rewards and NPC dialogue. No art overhaul until gameplay gates accepted.
