# WORLD-02A — three frontier maps (development candidate)

Not a release. BOSS-02C real runtime and manual visual acceptance remain mandatory before promotion. Base: MMORPG_Foundation_World_Preflight.zip, unchanged separately. Do not connect this candidate to the previous release's database or a production database; migration 021 expands the save schema. Back up data before future promotion.

| ID | Name (working) | From | Unlock |
|---|---|---|---|
| 12 | Cao Nguyên Gió | 9 Hẻm Gió | quest >= 5 and regional quest reward claimed |
| 13 | Rừng Cổ Mộc | 10 Rừng Linh Mộc | same |
| 14 | Hang Tinh Thạch | 11 Vực Tinh Thạch | same |

Each old advanced map gains a right portal. Each new map has a left return portal, 3 one-way platforms, 2 solid blocks and independent combat groups in zones 1 and 2. Both directions preserve the zone. New arrivals are at x=90, return at x=1350, outside the activation thresholds. Existing map IDs and Boss placement stay unchanged. All new maps reuse corresponding advanced art, enemy atlases and provisional combat/reward balance. No new art, quest, NPC, elite species or Boss is claimed. Server/terrain, Godot rendering mapping and DB migration updated together; use matching builds.

Migration 021 keeps the old public constraint name deliberately so migration 010 cannot reinstall the previous predicate during a restart. The new constraint is marked by a PostgreSQL comment to make the upgrade idempotent. Earlier migration files are not modified. An invalid frontier checkpoint is additionally rejected when restoring a character record. Do not downgrade a database that contains new map checkpoints without a migration plan.

## Evidence
- 37 Java suites, 100 PASS groups (including four new frontier groups).
- 3 TCP suites, 9 PASS groups: frontier entry/resume/isolation, Boss sweep, Boss rewards. Frontier TCP uses a test-only seeded quest state; actual end-to-end quest progression is not newly tested in this increment.
- 44 asset/static PASS groups. Existing art unchanged. Godot rendering not executed.
- FrontierPostgresGate compiled only, not executed. With a disposable PostgreSQL DB and configured MMORPG_DB_URL, MMORPG_DB_USER, MMORPG_DB_PASSWORD, MMORPG_JDBC_JAR, from root compile `javac -encoding UTF-8 -d build server/src/*.java tests/FrontierPostgresGate.java`; run `java -cp "build:$MMORPG_JDBC_JAR" FrontierPostgresGate --isolated-db` on Linux (Windows classpath separator `;`). Test will create disposable accounts, reject invalid saves and reopen the database to check migration replay.

Next: real Boss and frontier runtime gates, visual verification of portals, then distinctive environment/mob sourcing and WORLD-02B. No release or production promotion until both gates and visual review pass.
