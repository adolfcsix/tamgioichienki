# CONTENT-10E — Progression acceptance candidate

Scope: no new gameplay, art, migration or balance changes. CONTENT-10D production server and client are retained byte-for-byte. This increment adds test fixtures, reproducible acceptance gates and evidence. Test fixtures are under `tests/` only; never deploy them as the game entry point.

## Locally executed gates (Java 21, guest TCP, localhost)

- All 82 Java test classes passed, 240 PASS lines (not assertion count), `java.log`.
- `field_combat.py`: 6/6 groups across 3 races and 2 contract types. Actual ATTACK / PET_ATTACK / FIELD_CONTRACT / ZONE / RESUME paths; excludes wrong objective, persists progress in guest session, counts achievements, pays exactly 6 gold / 3 potential, rejects repeat payout. Fixtures use weakened 1 HP targets and seed unlocks, not progress or rewards. Initial fixture compilation failed because the mob brain field is final; fixture now constructs new test-only mobs; rerun passed.
- `fusion.py`: 4/4 groups, including natural expiration, companion reappearance, shared cooldown and both KI costs across resume.
- `dungeon_difficulty.py`: 3/3 groups; all three Hard waves, no intermediate payout, fixed pools, rare gear, idle player exclusion, repeat payout and resume.
- `combat_load.py`: 64 guest sockets in two zones; 32-player sweep, 10 eligible payouts, 1,920 PONG replies, 9,601 snapshots over 15.07 seconds (150–151 per client). No duplicate rewards. Max observed broadcast duration 164.818 ms and two broadcasts exceeded budget in one 5 s sample; this is not a production performance SLA or long soak. No live database in this run.

- Repeated prior guest TCP gates: `story_hunt.py` 3/3, `field_daily_contracts.py` 6/6, `achievements.py` 3/3; see matching logs.
- Verified 64 production source files (all Java server sources and main Godot client script) byte-identical to 10D.

## Remaining release gates

- PostgreSQL executable/JDBC/isolated DB unavailable. Added `tests/progression_postgres.py --isolated-db` and `ProgressionPostgresGate.java` (compiled only). It uses two JVMs and real AccountStore writes/reads, verifies default ledgers, optimistic version conflict, exact payout, title and replay after process restart; seeded account milestones and direct domain craft/contract hook, not an end-to-end TCP/database journey. Existing story trials PostgreSQL gate now wired into CI. Neither was executed against a real DB here.
- Godot executable unavailable. Added locked contract and locked title journal checks to real two-client headless smoke and a required marker in `verify_runtime.py`; this code has not been parsed or executed by Godot here. Visual/touch/export acceptance remains separate.
- New `.github/workflows/progression-acceptance.yml` repeats Java and selected TCP gates; existing runtime workflow includes the two additional PostgreSQL gates. Workflows prepared locally, not pushed or executed in GitHub Actions. A complete fresh-account playthrough, economy playtesting, long soak and production concurrency with PostgreSQL remain open.

Run Java and TCP gates in CI; use only a disposable PostgreSQL instance for DB gates. Do not mark the overall release accepted until the real PostgreSQL, Godot and outstanding end-to-end gates pass. No source or schema changes to production gameplay in this checkpoint.
