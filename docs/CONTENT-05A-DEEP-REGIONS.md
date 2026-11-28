# CONTENT-05A — Ba vùng chuyên sâu

Base: Content Expansion 04C2. Gameplay-first, not a release candidate accepted by runtime gates. Three original regions extend the three existing racial routes. The Map sheet of `docs/reference/ngoc_rong_game_data.xlsx` describes villages, intermediate cliffs and hunting areas; its power requirements are explicitly sample values. The following original areas and balance are project choices, not official NRO maps/statistics. No imported art.

| ID | Race | Name | Environment | Entry | Return |
|---|---|---|---|---|---|
| 16 | Nhân giới | Hẻm Bão | Vách gió và bậc đá cao | Right gate of 12 | Left gate to 12 |
| 17 | Lục giới | Đầm Linh Mộc | Rễ cổ thụ và bậc thấp | Right gate of 13 | Left gate to 13 |
| 18 | Tinh giới | Mỏ Tinh Uyên | Tầng tinh thể và khe đá | Right gate of 14 | Left gate to 14 |

All entries require tutorial 5, regional stage 2, frontier stage 4 and power >=160. No new quest ledger in this slice: the existing quest chain is a prerequisite, not a newly claimed quest. Server decides destination; client cannot submit target. Entry x90 and return x1350 preserve zone, reset movement, cancel active casts/buffs via existing portal path. Two separate combat rooms each. Death uses the existing village respawn. Guest resume retains checkpoint; Java cold restore rejects invalid power/race/quest prerequisites. SQL migration 033 extends map constraints and updates guards of replayed migrations 021/024 so startup does not revert the wider constraint. Backup before upgrading; do not downgrade with new checkpoints.

## Ecology and terrain
Each region has five spawns (four distinct species names, scout repeated), three platforms and two solids. `DeepRegions.java` owns names, habitat, tips, spawn coordinates, geometry and profile values. `FrontierEcology.Profile` and existing MobBrain/ElevatedMob apply aggro, speed, windup, interval, climbing and respawn. No new AI type, boss or NPC. All 12 named species reuse existing frontier assets for now. Detailed source-derived profiles are in `docs/reference/live_inventory/deep_regions.tsv`; full maps/spawns/item inventory regenerated. Role rewards (power/TN/gold): scout 20/10/6, hunter 24/12/8, guard 29/15/10, elite 38/20/14. Loot uses the existing confirmed kill path; eligible elites have 15% tier III rare plus 10% tier II rare, ordinary 8% tier II common. No old frontier quest credit from new maps. Existing daily kill rules unchanged. No new item tiers.

## Tests
- Java 21 compiled all source and test classes; 61 test classes / 180 PASS groups, including 3 new groups for map geometry, routes, restoration, AI profile wiring and rewards.
- 16 Python offline suites / 60 PASS groups (14 previous selected regression suites + environment art + deep contracts).
- `python tests/deep_regions.py`: 4 PASS groups real local TCP using seeded prerequisites, three races plus power lock; no full tutorial playthrough, no live Boss test.
- `DeepRegionsPostgresGate` compiled, not executed. On disposable DB only, configure `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, JDBC JAR, compile and run `java -cp "build:$MMORPG_JDBC_JAR" DeepRegionsPostgresGate --isolated-db` (Windows classpath separator `;`).
- Godot 4 unavailable, smoke gates extended to 19 maps but not executed. No new map rendering acceptance, load/soak or real PostgreSQL validation.

Next CONTENT-05B: special areas and travel including explicit zone purposes and their NPC/quest mechanics. Then CONTENT-06 deeper ecology, CONTENT-07 unique boss encounters. Keep art/UI polish deferred until core gameplay is stable.
