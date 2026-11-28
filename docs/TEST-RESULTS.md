# Kết quả nghiệm thu đợt P0 session/combat

> Các đoạn trước checkpoint mới mô tả lịch sử Foundation/P0 cũ; trạng thái hiện hành nằm ở mục Signature Skills cuối tài liệu và SESSION-STATE.md.
Môi trường Java 21.0.12.1, Python 3, Pillow. Không có Godot, PostgreSQL. Thử TCP thực trên loopback, cổng tự cấp. Không chạy client giả như bằng chứng Godot.

| Bộ test | Kết quả | Bằng chứng |
|---|---|---|
| Foundation trước sửa: python tests/integration.py | 5 nhóm PASS | evidence/baseline.txt |
| Sau sửa: python tests/integration.py | 5 nhóm PASS | evidence/regression.txt |
| python tests/session_combat.py | 4 nhóm PASS | evidence/session-combat.txt |
| python tests/assets.py | 2 nhóm PASS | evidence/assets.txt |
| Godot import/parse, 2 client, input touch, visual play | NOT RUN | Thiếu editor |
| PostgreSQL / TLS / internet / load / latency | NOT RUN | Chưa tích hợp hoặc chưa có môi trường |

Các bài thử mới: nhảy/hạ cánh/KI, room-scoped FX, reconnect giữ id và một số trường tiến trình, token rotation/replay, explicit logout; kích thước atlas, frame khác nhau, tái sinh deterministic. Chưa kiểm thử hết TTL thực, crash sau token rotation, giới hạn 128 phiên hoặc tất cả trường. Không tuyên bố production ready.

## Đợt P0 account/progression — kết quả cuối cùng
Đã chạy lại baseline trước sửa: 11 nhóm PASS (evidence/p0-baseline-rerun.txt). Sau sửa, Java 21 compile thực tế và các test sau chạy trên mã nguồn cuối:

| Test | Kết quả | Log |
|---|---|---|
| `python tests/integration.py` | 5 nhóm PASS, exit 0 | evidence/p1-regression.txt |
| `python tests/session_combat.py` | 4 nhóm PASS, exit 0 | evidence/p1-session.txt |
| `python tests/progression.py` | 3 nhóm PASS, exit 0 | evidence/p1-progression.txt |
| `python tests/assets.py` | 3 nhóm PASS, exit 0 | evidence/p1-assets.txt |
| `javac -d <tmp> server/src/*.java tests/PasswordTest.java` + `java -cp <tmp> PasswordTest` | 1 nhóm PASS | evidence/p1-password.txt |
| DB configured, no JDBC driver | 1 nhóm PASS: startup từ chối, exit 1 theo kỳ vọng | evidence/p1-db-failclosed.txt |
| `python tests/postgres_integration.py` | NOT RUN: thiếu DB/JDBC/env | evidence/p1-postgres.txt |
| Godot import/parse/gameplay | NOT RUN: thiếu engine | evidence/p1-godot.txt |

17 nhóm kiểm tra đạt, không phải 17 hệ thống hoàn thiện. Test Python qua TCP thực trên cổng local, không đại diện Godot. Chưa test PostgreSQL, DB outage/rollback, tải, TLS, mobile. Asset preview đã xem trực quan; không phải screenshot runtime. Java compile và Python parse đều thành công. Đã chạy lại các test guest trên mã cuối sau chỉnh hash ngoài lock và refresh khi login.

## Signature Skills — kết quả
Baseline ZIP SHA256 `fc718682cee93ef83ef5261337fb01f6f7b3885bc771c3b91fc065b9291152fa`. Trước sửa 15 nhóm PASS (integration 5, session 4, progression 3, assets 3), exit 0. Sau sửa:
| Bộ kiểm thử | Nhóm PASS | Log trong evidence/skills |
|---|---:|---|
| integration.py | 5 | final-integration.txt / .exit |
| session_combat.py | 4 | final-session_combat.txt / .exit |
| progression.py | 3 | final-progression.txt / .exit |
| assets.py | 4 | final-assets.txt / .exit |
| signature_skills.py | 4 | final-signature_skills.txt / .exit |
| PasswordTest.java | 1 | final-password.txt / .exit |
| DB startup thiếu driver | 1 | final-db-failclosed.txt / .exit (exit 1 kỳ vọng, SQLException No suitable driver) |
| Godot gate | NOT RUN | godot-gate.txt / .exit |
| PostgreSQL thật | NOT RUN | postgres-gate.txt / .exit |
22 nhóm PASS (16 hồi quy Java/socket/assets + 2 security/startup + 4 signature; asset nhóm mới nằm trong 16). Lệnh gộp ban đầu timeout sau khi ba race đã in PASS; chạy riêng signature và session lại, cả hai exit 0, log cuối là lần chạy riêng. Java 21 compile, Python mới py_compile. Không kiểm thử Godot/SQL/runtime/mobile/load. Preview atlas không phải gameplay screenshot. Chưa có test đa client Godot thực; runner cung cấp nhưng chưa xác minh script GDScript. Không công bố production.

## World & Interface — 27 executed groups PASS
Source SHA256 in `evidence/world/source.sha256`. Baseline five suites: 20 groups PASS. Final: integration 5, session_combat 4, progression 3, signature_skills 4, terrain 4, assets 5, password 1, JDBC failclosed 1 = 27. See each `final-*.txt` and `.exit` in `evidence/world/`. JDBC missing driver test expected nonzero, confirmed SQLException `No suitable driver found`; PostgreSQL real test skipped, not counted. Godot runner returns 2 NOT RUN, not counted. All Java changes compiled as part of socket tests. Python asset checks and preview run; GDScript parse, rendered UI, PC/touch, export, load and actual DB not run. Preview is asset composite only. No claim of UI visual acceptance. Original zip remains unchanged.

## Combat Fields & Monster AI — 35 nhóm kiểm tra đạt
Baseline ZIP SHA256 `7e3336715d7e3c35d2c4370c3a9f5bd73656c9e9eea3eda55c257176943cefa6`; baseline 6 suites (25 nhóm, exit 0). Final logs `docs/evidence/ai/`:
| Suite | Nhóm PASS | Exit |
|---|---:|---:|
| integration.py | 5 | 0 |
| session_combat.py | 4 | 0 |
| progression.py | 3 | 0 |
| signature_skills.py | 4 | 0 |
| terrain.py | 4 | 0 |
| assets.py | 6 | 0 |
| MobBrainTest.java | 3 | 0 |
| mob_ai.py | 4 | 0 |
| PasswordTest.java | 1 | 0 |
| JDBC missing driver | 1 | 1 (expected refusal, SQLException) |
35 nhóm = 34 dòng PASS + 1 negative startup expectation, không phải số hệ thống đã hoàn thiện. Chạy javac Java 21, socket TCP thật, Python/Pillow. Không thay test cũ ngoài thêm assertion asset mới. Godot runner exit 2 NOT RUN; PostgreSQL script exit 1 NOT RUN; cả hai không tính. Chưa chạy client, UI parse, mobile, tải, DB. Bảng ảnh `art-preview.png` chỉ ghép tài nguyên và đã xem, không phải gameplay. Tests kiểm tra trạng thái AI, không đánh giá cân bằng gameplay.

## Solid Terrain & Monster Motion
Evidence `docs/evidence/terrain2/`. Baseline: integration 5 PASS on prior working copy. Final 39 PASS lines across real TCP regression (integration 5, session_combat 4, progression 3, signature_skills 4, terrain 4, mob_ai 4, solid_terrain 3), asset checks 6, MobBrainTest 3, SolidTerrainTest 2, PasswordTest 1. Expected missing JDBC fail-closed exit 1 is an additional check (40 groups). First solid_terrain run failed because the test flew upward and cleared the top before sampling side contact; corrected test to approach side without upward input, final exit 0. Logs retained for both. Godot runner reports NOT RUN due missing executable. Actual PostgreSQL NOT RUN. No human UI or performance acceptance. Source ZIP SHA recorded.

## Skill Progression — final local run
Evidence `docs/evidence/skill-progression/`. Baseline integration and signature suite: 9 PASS lines before edits. Final: integration 5, session 4, attack progression 3, signature combat 4, terrain 4, mob AI TCP 4, solid terrain TCP 3, assets 6, skill progression TCP 3, Java MobBrainTest 3, SolidTerrainTest 2, PasswordTest 1, SkillProgressionTest 3 = 45 PASS lines; each script exit 0. Missing JDBC startup exits 1 as expected, giving 46 local checks including this negative gate. First two runs of new socket script were interrupted by command timeout (initial log and retry all-three-pass log retained); final full run exits 0. Test prerequisites for old signature and solid-geometry combat were updated to learn rank 1, original combat assertions remain. PostgreSQL and Godot checks explicitly report NOT RUN, not counted. PostgreSQL integration script amended for rank restart but unexecuted. No visual runtime screenshots.

## Inventory & Equipment — local final evidence
`docs/evidence/inventory/`: baseline integration 5 PASS before editing (not counted). Final integration 5, session 4, progression 3, signature 4, terrain 4, mob_ai 4, solid_terrain 3, skill_progression 3, inventory TCP 2, assets 7, ItemsTest 2, MobBrainTest 3, PasswordTest 1, SkillProgressionTest 3, SolidTerrainTest 2 = 50 PASS lines, all 15 suites exit 0. One additional missing JDBC startup expected refusal exit 1. First parallel run timed out before five suites completed; interrupted logs retained, all five rerun with exit 0. Godot runner exit 2 (missing executable); PostgreSQL test exit 1 (missing environment/JDBC), both NOT RUN and excluded. Asset preview visually inspected only; no gameplay screenshot or actual DB transaction evidence. Test coverage is bounded, not release acceptance.

## Recovery Garden — current evidence
Actual Java 21 and Python socket tests: 10 TCP suites (integration, session_combat, progression, signature_skills, terrain, mob_ai, solid_terrain, skill_progression, inventory, recovery_tree), six Java unit mains, and assets.py. 56 PASS lines in final suite logs plus expected missing-JDBC refusal (exit 1), 57 successful checks total; baseline log and earlier focused duplicate runs excluded. All final TCP and unit logs exit 0. The first parallel runner attempted module.run on signature_skills, which only exposes scenario; preserved runner-error log, then executed original script successfully (4 PASS). Baseline integration 5 PASS. Asset test regeneration and nine new cells PASS, preview inspected. The asset log was produced by a successful standalone run. Godot runtime runner exit 2 (missing executable), DB test exit 1 (missing isolated DB/JDBC config), NOT RUN, not counted. No live client or DB migration claim. Successful upgrade exercised through deterministic Main.command test; TCP tests cover harvest, isolation, insufficient gold and resume. Evidence `docs/evidence/home/`.

## Expanded Gear — actual verification
Baseline original Recovery Garden: integration 5 PASS, EXIT:0 (not included below). Final server: all 11 TCP suites EXIT:0 (`integration`, `inventory`, `recovery_tree`, `progression`, `session_combat`, `terrain`, `mob_ai`, `solid_terrain`, `skill_progression`, `signature_skills`, `equipment_expansion`); 7 Java unit suites EXIT:0 (`GearBagTest`, `ItemsTest`, `MobBrainTest`, `PasswordTest`, `RecoveryTreeTest`, `SkillProgressionTest`, `SolidTerrainTest`); assets suite EXIT:0. 60 PASS lines in 19 suites, plus expected missing-JDBC startup EXIT:1 (no guest fallback). Counts exclude baseline and historical evidence. New gear actual TCP: real mob kill/pickup, foreign UUID denied, equip/remove and resume. Java confirms attack 12+4+2, damage taken 7→5, same-type exclusivity, cap, codec, all three region drop mappings. Asset PNG visually inspected, no gameplay screenshot. Godot executable missing; PostgreSQL/JDBC/env missing; both NOT RUN. PostgreSQL test source parsed with Python; no DB claim. See docs/evidence/equipment/ for logs and input ZIP hash.

## Quest & Inventory — final local evidence
Baseline original Expanded Gear integration 5 PASS, excluded. Final 12 TCP suites, 8 Java suites and one asset suite all exit 0 (65 PASS lines). Extra expected missing JDBC refusal exit 1 gives 66 checks total. New TCP script: owned/foreign/worn/remote/discard replay; merchant sale and actual tree upgrade/main quest exact rewards; resume and player isolation (3 PASS). QuestInventoryTest 2 PASS: stages/record roundtrip, full bag/overflow/ownership. First run timed out after one PASS; retained `quest_inventory_timeout.log`; complete retry exit 0. Existing 60 PASS groups retained and rerun. Real Godot missing, DB environment/JDBC missing; both NOT RUN excluded. No claim of full UI/DB/production acceptance. Evidence `docs/evidence/quest/`.

## Private Home & Quest Journal
Source checksum in `evidence/private-home/source.sha256`. Before changes integration baseline 5 PASS (exit 0, not counted). After changes: 13 TCP suites with 40 PASS lines, 9 Java suites with 20 PASS lines, asset suite 8 PASS lines; all exit 0. Missing JDBC startup check exit 1 with `No suitable driver`, expected refusal. Total 68 PASS + 1 expected failure check = 69. Logs and suite exit summary in `evidence/private-home/`. Real Godot missing (exit 2); PostgreSQL environment/JDBC not configured (exit 1 NOT RUN). Journal rendering, keyboard/touch, runtime home transition and PostgreSQL public checkpoint after restart are NOT RUN, not included. No new assets or screenshot claims.

## Personal Warehouse — final evidence
Before changes: integration 5 PASS (exit 0, excluded from final count). Final 14 TCP suites (42 PASS lines), 10 Java suites (23 PASS lines), assets suite (8 PASS lines), all exit 0. Total 73 PASS + one expected missing-JDBC startup refusal (exit 1) = 74 local checks. New TCP checks: independent private stack transfer, range and bounds, actual kill/drop/pickup and gear storage, rejection of worn/foreign/replayed UUID, resume and re-equip. New Java checks: quantity/capacity, worn glove, full bag and storage, conservation and record roundtrip. Godot executable missing (exit 2), real DB/JDBC config missing (exit 1), NOT RUN; source scenarios expanded, Python syntax verified. No visual/DB/release acceptance. Evidence `docs/evidence/warehouse/`.

## NPC / Merchant local acceptance
Source archive SHA256 recorded in evidence/shop/source.sha256. Baseline integration 5 PASS (excluded from final count). Final: 15 TCP suites, 44 PASS; 11 independent Java suites, 26 PASS; 1 asset suite, 9 PASS. 79 PASS lines across 27 successful suites, plus expected missing JDBC fail-closed exit 1 = 80 local checks. Initial QuestInventoryTest range fixture x400 became valid near merchant; changed to x320 outside both NPCs and reran PASS. New shop first attempt and warehouse regression first attempt failed because idle spectator exceeded 30s socket timeout; retained logs, used a fresh observer in shop test and explicit PING in warehouse test, both reran PASS. Server timeout unchanged. Python syntax compilation succeeded. Godot gate NOT RUN (missing executable), PostgreSQL integration NOT RUN (missing connection/JDBC); actual visual, touch, DB restart and failure acceptance remain open. No production release.

## ITEM-06 stable equipment identity — final local evidence
Source SHA256 recorded in evidence/glove-uuid/source.sha256. Original NPC & Merchant baseline 5 TCP PASS (excluded). Final 15 TCP suites, 46 PASS; 12 Java independent suites, 29 PASS; assets.py, 9 PASS. All 28 suites exit 0. Additional expected missing JDBC refusal exit 1 = 85 checks total. Existing Java fixtures were updated to construct explicit glove state instead of mutating removed counters; original assertions retained. Added exact glove UUID real TCP cases to inventory/shop, preserving legacy equip and stack sale tests. Java migration/roundtrip and max capacity checks passed. Python syntax compilation succeeded. Godot runner exit 2 (missing engine) and DB runner exit 1 (missing isolated DB/JDBC), both NOT RUN, excluded. No engine screenshot, no real migration/restart or production sign-off. Evidence: docs/evidence/glove-uuid/.

## QUEST-04 — optional quest evidence
Source archive SHA256 in `docs/evidence/daily/source.sha256`; original baseline integration 5 PASS (excluded). Final 16 TCP suites (49 PASS lines), 13 Java suites (32 PASS lines), assets (9 PASS lines), all exit 0. 90 PASS + expected missing JDBC startup refusal exit 1 = 91 checks. Optional TCP suite rerun separately with additional remote side-claim assertion; initial passing log retained but excluded. Java deterministic clock test includes VN midnight, stale day, rollback to before committed day, skipped days; real TCP uses current server date, actual harvest and three actual kills, main/side separation and resume. Python syntax exit 0 (not counted). Godot runner exit 2 and DB runner exit 1 due to unavailable engine and isolated DB/JDBC config: NOT RUN, not counted. Expanded both runtime smoke and DB scenarios in source, not executed. No new assets or visual sign-off. No production release. See evidence/daily.

## MAP-02 advanced regions
`docs/evidence/advanced/`: original baseline 5 PASS (not counted), 16 existing TCP suites 49 PASS, new TCP suite 4 PASS, 14 Java suites 34 PASS, assets 10 PASS. 97 PASS across 32 successful suites + 1 expected refusal missing JDBC (exit 1) = 98 checks meeting expected result. Godot runner exit 2 executable missing; PostgreSQL runner exit 1 prerequisites missing (NOT RUN). No actual DB migration or Godot engine tests. Preview source assets only.

## EQUIP-03A — Forge
Source Advanced Regions ZIP SHA in evidence/forge/source.sha256. Baseline integration 5 PASS excluded. Regression: 18 TCP suites / 55 PASS and all exit 0, 15 Java suites / 36 PASS and all exit 0, asset suite 11 PASS (102 PASS total); missing JDBC refusal exit 1 expected (103 checks met). After regression build, centralized identical forge cost snapshot table via Forge.prices; final build javac succeeded and targeted ForgeTest + TCP forge repeated (not double counted). Logs `docs/evidence/forge/`. Godot verify_runtime exit 2 (missing engine), real PostgreSQL test exit 1 (missing env/JDBC); NOT RUN, not counted. New Godot smoke assertions and DB restart scenario are unexecuted; asset preview visually inspected, no gameplay screenshot. No upstream audit or dependency added.

## QUEST-05 / MOB-03 — scoped evidence
`docs/evidence/regional/`: baseline pre-change 5 PASS excluded. Post-change: 16 Java suites 38 PASS, assets 11 PASS, TCP integration 5, regional_focused 3, terrain 4, progression 3; 64 PASS across 21 completed suites. The focused TCP harness deliberately seeds main quest prerequisites and uses real commands; does not prove an end-to-end unseeded playthrough. Advanced full route interrupted after gate PASS; session_combat, mob_ai and solid_terrain interrupted before exit recorded; excluded from totals. Other historical TCP suites not rerun this round. Godot and PostgreSQL unavailable; gate remains open. Python syntax compile PASS. No new assets or upstream imports.

## EQUIP-03B evidence
Final build: 40 Java PASS groups (17 suites), 11 asset PASS groups (1 suite), 29 TCP PASS groups (8 suites) = 80 groups in 26 completed suites. Baseline rerun: 17 groups in 4 suites (not counted). All 4 previously interrupted suites now complete on baseline and final build. First materials TCP attempt had successful assertions but cleanup double-close exit 1; corrected cleanup only and rerun exit 0. Other TCP suites not rerun this turn. Godot NOT RUN (executable missing); PostgreSQL NOT RUN (no isolated DB/JDBC). No full acceptance. No new external dependency.
See docs/evidence/materials/.


## NPC-02 / ART-03 checkpoint
Baseline integration 5 PASS excluded. Final Java 42 PASS (18 suites), assets 12 PASS (1 suite), TCP specialist 3, integration 5, session_combat 4, private_home 2 (4 suites). Total 68 PASS in 23 complete suites. Warehouse old suite interrupted (1 PASS line not counted); remaining suites not rerun. Godot missing executable, PostgreSQL missing DB/JDBC settings. Logs docs/evidence/npcs/.


## ART-04
68 PASS groups across 23 completed suites: 18 Java / 42 PASS, assets / 13 PASS, four TCP / 13 PASS (warehouse 2, integration 5, regional_focused 3, specialist_npcs 3). Warehouse executed on source before client-only edits; Java server unchanged. Regional focused harness seeds prerequisites. Initial asset test rejected a too-similar fallen silhouette; reshaped it, reran all assets exit 0. Godot exit 2 missing executable and PostgreSQL exit 1 missing config, both NOT RUN. Other TCP not rerun. Evidence docs/evidence/elite-art/.


## EQUIP-04 — quality evidence
82 PASS groups in 29 completed suites: 44 Java/19, 13 assets/1, 25 TCP/9. All final selected suites exit 0. `integration` initial flight input timing failed under concurrent run; changed test to refresh held input until KI observed. `forge_materials` initial portal returned NEAR_PORTAL (goal 65 with tolerance 20); changed test goal 40. Both retries exit 0; no server timing or range changes. `item_quality.py` real elite defeat, pickup, attack bonus, forge, storage, foreign UUID rejection, resume and disposal; tutorial prerequisites are seeded by existing MaterialHarness, not a full tutorial playthrough. Other TCP suites not rerun. Java compilation and QualityPostgresGate compilation passed. Godot exit 2, full PostgreSQL exit 1, QualityPostgresGate exit 2 (missing environment, NOT RUN). See docs/evidence/quality/final-summary.txt and raw logs.


## ITEM-07 — stone warehouse evidence
80 PASS groups in 28 completed selected suites: 20 Java / 47 PASS, 7 TCP / 20 PASS, 1 assets / 13 PASS. All selected suites exit 0. Baseline integration log has 5 PASS, excluded. New stone_warehouse TCP uses existing MaterialHarness to seed tutorial prerequisites, then real elite combat, pickup, deposit, isolation, rejection, resume, withdrawal and forge. Godot gate exit 2 executable missing; PostgreSQL gate exit 2 isolated config missing; both NOT RUN, not counted. Other TCP suites not rerun. No new art or dependencies. Combat LOS inspected only, no change. Evidence docs/evidence/stone-vault/summary.log and per-suite logs.


## COMBAT-04A — Combat line of sight
95 PASS groups across 31 completed selected suites: 21 Java / 50 PASS, 9 TCP / 32 PASS, 1 assets / 13 PASS. All selected suites exit 0. Baseline integration 5 PASS excluded. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated config/JDBC, NOT RUN and excluded. Other TCP suites not rerun.
Evidence: docs/evidence/los/. Fixture initial position only, actual TCP attack and movement.


## COMBAT-04B — True combat combo
98 PASS groups across 32 completed selected suites: 22 Java/53, 9 TCP/32, 1 assets/13. All exit 0; Java assertions enabled. Baseline integration 5 PASS excluded. Fixture initial map/skill unlock for combat_combo.py, actual TCP hits and cancellation. Updated old signature FX assertion for split and solid terrain test waits for final HP. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated config/JDBC, NOT RUN. Other TCP suites not rerun. Evidence docs/evidence/combo.


## ART-05 — Combat Animation & Effects
ART-05: 90 PASS groups across 29 selected suites, 53 Java (22), 22 TCP (6), 15 asset (1); all exit 0. Baseline integration 5 PASS excluded. Initial asset bounds failure recorded separately. Other TCP suites not rerun. Godot exit 2, PostgreSQL exit 1, both NOT RUN. Evidence docs/evidence/combat-art/.

## BOSS-01 — First World Boss
Baseline integration 5 PASS (excluded). Final selected checks: 23 Java suites / 56 PASS groups; seven TCP suites / 28 PASS groups (boss_encounter, integration, mob_ai, combat_combo, combat_los, regional_focused, advanced_regions); assets / 16 PASS groups. Total 100 PASS groups, 31 suites, all selected exit 0. Earlier boss test run excluded from totals; final includes real radar pickup, equip bonus and ownership. Advanced regions full tutorial and return completed. Respawn deadline verified with simulated time through actual Main.tick; live 60 s boss respawn not measured. Asset initial duplicate frame failure corrected; 59 old PNGs byte-identical. Godot exit 2 NOT RUN missing executable; PostgreSQL exit 1 NOT RUN missing isolated DB/JDBC. Other TCP suites not rerun. See docs/evidence/boss/.

## MOB-04A — Elevated pursuit
Selected final runs: 24 Java suites / 59 PASS, eight TCP suites / 28 PASS (elevated_mob, integration, mob_ai, combat_los, combat_combo, boss_encounter, regional_focused, solid_terrain), one asset suite / 16 PASS. Total 103 PASS in 33 selected suites, all exit 0. Baseline 5 PASS excluded. Fixture initializes map/unlock/platform only; pursuit, strikes, player attack, room switch and return occur via real TCP. Godot exit 2 missing executable and PostgreSQL exit 1 missing isolated configuration/JDBC, NOT RUN. Other TCP not rerun. Evidence docs/evidence/elevated-ai/.

## EQUIP-05A — Exceptional Equipment
Baseline integration: 5 PASS (excluded). Final selected 25 Java suites (61 PASS), 7 TCP suites (22 PASS), 1 asset suite (16 PASS): 99 PASS, 33 suites exit 0. Boss TCP uses test-only seeded unlock/attack; real combat, pickup, equip, resume. Java character data roundtrip is not DB persistence. Godot and QualityPostgresGate NOT RUN (exit 2, missing prerequisites). Other TCP not rerun; no production claim. Evidence docs/evidence/equip5/. 68 PNG and 15 SQL files unchanged by byte comparison.


## PET-01
97 PASS in 32 selected suites: 64 Java (26), 17 TCP (5), 16 assets (1). All exit 0. Baseline 5 excluded. Godot and PostgreSQL NOT RUN (exit 2). TCP fixture unlocks quest stage 5 only, real commands thereafter. Other TCP suites not rerun. 68 old PNG and 15 old SQL byte-identical; new migration 016. No independent pet movement, combat, stats or growth; tethered visual following only.
Evidence: docs/evidence/pet/.


## PET-02A
PET-02A selected final suites: 103 PASS in 34 completed suites, 67 Java (27), 20 TCP (6), 16 assets (1); all exit 0. Baseline integration 5 PASS excluded. Original PNG and SQL byte-identical. Godot exit 2 NOT RUN, isolated PostgreSQL exit 2 NOT RUN. TCP companion fixture sets quest=5 only; real recruitment, attacks, kill, resume, portal, recovery; observer in other zone/map. Splash and level growth independently tested in Java, not verified across a full TCP level-up or defeat. Other TCP suites not rerun. No live visuals. Evidence docs/evidence/pet-combat/.


## PET-02B
105 PASS in 35 selected completed suites: 70 Java (28 suites), 19 TCP (6 suites), 16 assets (1 suite), all exit 0. Baseline 5 PASS and earlier companion_assist run excluded. Expanded TCP uses quest-unlock-only fixture, real recruit, autonomous movement, kill, one-time reward, same-room FX, zone isolation, disable/rest/resume cancellation. Other TCP suites not rerun. Godot NOT RUN (exit 2); PostgreSQL NOT RUN (exit 1 missing isolated DB/JDBC environment). 68 PNG and 17 SQL unchanged. No migration/dependency. Ground assistance only; no pathfinding or jumping, off returns to original tether. No independent aggro or equipment. Evidence docs/evidence/pet-ai/.


## PET-03A — Companion art and licensed assets
PET-03A: baseline integration 5 PASS (excluded); final 107 PASS in 35 selected suites: Java 70 (28), TCP 19 (6), assets 18 (1), each exit 0. Godot NOT RUN exit 2 missing executable; PostgreSQL NOT RUN exit 1 missing isolated DB/JDBC. Other TCP suites not rerun. Evidence docs/evidence/pet-art/.

## Open source model pass
100 PASS across 32 completed selected suites: 70 Java (28 suites), 10 TCP (integration 5, private_home 2, companion_assist 3), 20 assets (1 suite). All selected runs exit 0. `docs/evidence/open-models/` contains logs. Godot NOT RUN exit 2, PostgreSQL NOT RUN exit 1. 73 original PNG, 17 SQL, 26 server Java files byte-identical to base ZIP. Static preview inspected. No runtime visual claim. Other TCP suites not rerun.

## PET-03B — companion training
116 PASS markers across 37 selected suites: 73 Java (29 suites), 23 TCP (7 suites), 20 asset groups (1 suite), all exit 0. See docs/evidence/pet-training. TCP uses fixture for prerequisite tutorial, XP and funds in new test; actual training and attacks over sockets. Godot NOT RUN exit 2, PostgreSQL NOT RUN exit 1; dedicated DB gate compiled only. Other TCP suites not rerun. Original 76 PNG and 17 SQL byte-identical.

### TRANSFORM-01A
Base a5777950ca39a1ba03f780e2f8c6d223a61b5558b15b18244600e305cd00efa7. Baseline 5 PASS / exit 0 (separate). Final selected: 75 Java PASS / 30 suites, 22 TCP PASS / 6 suites, 22 assets PASS / 1 suite; 119 total / 37 suites exit 0. Logs docs/evidence/transform/. 76 existing PNG and 18 existing SQL byte-identical. TCP fixture seeds progress and map position, actual production commands thereafter. Godot gate exit 2, PostgreSQL integration exit 1, specialized DB gate exit 2: missing environment. Other TCP suites not rerun.


## FUSION-01A
77 Java PASS (31 suites); 22 TCP PASS (6 suites); 23 asset PASS (1 suite); 122 total across 38 exit-0 suites. See docs/evidence/fusion/. Godot and PostgreSQL unavailable. Tests outside selected scope not rerun. 73 old client PNG, 19 SQL identical.


## PET-03C — Companion equipment expansion
80 Java PASS (32 suites); 21 TCP PASS (7 suites); 24 asset PASS (1 suite); 125 total across 40 exit-0 suites. Evidence docs/evidence/pet-equipment/. Initial overlay uniqueness assertion failed because chest poses deliberately share geometry (4 unique guard, 9 unique bracer); corrected gate requires appropriate pose diversity and all cells populated, rerun PASS. Godot exit 2 executable missing; postgres integration exit 1 missing isolated DB/JDBC; CompanionPostgresGate exit 2 missing env. Selected TCP only, no full-suite claim.

## ART-06B
32 Java suites / 80 PASS groups, 4 selected TCP suites / 13 PASS groups, 1 asset suite / 25 PASS groups; 118 total across 37 exit-0 suites. Logs `docs/evidence/combat-models/`. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated environment/JDBC. No new DB or server production code.

## ART-07A
32 Java suites / 80 PASS groups; 4 TCP suites / 15 PASS groups; asset suite / 27 PASS groups: 122 total across 37 exit-0 suites. Evidence `docs/evidence/hero-rig/`. Previous 80 client PNG, 20 SQL and 29 production Java files unchanged. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated configuration. Selected TCP regression only. No engine import/visual/performance acceptance.


## ART-07B.1 — native-first integration
ART-07B.1: 80 Java PASS groups (32 suites), 13 TCP PASS groups (integration, combat_combo, signature_skills), 28 asset PASS groups (1 suite). Total 121 groups, 36 exit-0 suites. Logs docs/evidence/native-art. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated connection/JDBC. Original upstream CLI not run due network DNS. No full regression claim.

ART-07B.2
Base SHA256: d9187cfe96c4aa80ec7809f323122d6af203582cfe98689d18e7ce91f13255d9
83 existing client PNG, 20 SQL, 29 server Java files byte-identical.
80 Java + 11 TCP + 29 asset = 120 PASS groups; 36 exit-0 suites
Native source SVG and JSON Git blobs match pinned upstream. Original motion helper excerpts and limited adapter; full upstream CLI blocked by DNS.
Godot NOT RUN exit 2; PostgreSQL NOT RUN exit 1.
TCP runner initially mistyped specialist_npcs as specialists (script missing, not a gameplay failure); actual specialist_npcs.py subsequently exit 0.
Next: ART-07B.3 native combat poses/effects, preserve player gear/form compatibility, then BOSS-02.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

ART-07C.1: 126 PASS groups (80 Java across 32 suites, 13 TCP across four suites, 33 assets in one suite); all 37 selected suites exit 0. Compilation exit 0. `docs/evidence/native-player/` includes raw logs and exit codes. The asset launcher initially used a shell wait in the wrong process; reran the entire asset suite with correct exit capture, exit 0. Pillow getdata deprecation warnings only. Godot gate NOT RUN exit 2 (missing executable); PostgreSQL gate NOT RUN exit 1 (missing isolated DB config/JDBC). No claim of full regression or live rendering.

ART-07C.2A: 128 PASS groups: 80 Java (32 suites), 13 TCP (combat_combo/signature_skills/fusion/equipment_expansion), 35 assets (one suite). 37 selected suites exit 0; javac exit 0. New tests verify source key sample boundaries, all 51 body/255 gear cells, shared masks and deterministic output. Static client checks only. Godot NOT RUN exit 2, PostgreSQL NOT RUN exit 1. Evidence docs/evidence/native-animation. No claim of whole-game regression, official exporter execution or actual engine rendering.

## ART-07C.2B casting slice
32 Java suites / 80 PASS, four selected live TCP suites / 13 PASS (signature_skills, combat_combo, fusion, equipment_expansion), one asset suite / 37 PASS; total 130 PASS groups, 37 suites exit 0. Asset suite verifies deterministic full regeneration, 90 body and 450 gear cells with exact retargeted source samples, alpha subsets and mask nonoverlap; client selection checks are static. Initial generator failed on sparse READY pose without lean; corrected by merging original STAND defaults, rerun passed. Real Godot gate exit 2 (missing executable) and PostgreSQL integration exit 1 (missing isolated DB/JDBC config), not passed. Other TCP suites not rerun. Evidence docs/evidence/native-cast; no new server/SQL changes.

## ART-07C.2C movement and charge
Base SHA256: 645467e85e946fefcbdec0e0879b8df2ad97cb974b6d50ca114553be84bb806e
138 PASS groups, 38 selected suites exit 0: 80 Java (32 suites), 19 TCP (transformation, fusion, solid_terrain, signature_skills, combat_combo), 39 asset groups (one suite). Full regeneration deterministic; 216 body/1080 gear cells match retargeted source pose samples, grounded alpha bounds and aligned gear masks. Static client mapping checks passed; actual GDScript smoke added but NOT RUN. Godot exit 2 missing executable; PostgreSQL exit 1 missing isolated configuration/JDBC. Initial combined command rejected by tool before execution; split and completed tests. No server logic/SQL changes. Evidence docs/evidence/native-motion. No full-game regression claim.

## BOSS-02A
BOSS-02A: 145 PASS groups / 40 exit-0 suites ({'Java': [33, 84], 'TCP': [6, 22], 'Assets': [1, 39]}). Java21 compilation exit 0; 4-client actual TCP sweep, existing Boss reward/loot/resume and normal mob/regional/companion regression; exact-radius and synthetic solid occlusion tests. 96 PNG and 20 SQL byte-identical; 27/29 server Java unchanged. Godot NOT RUN exit 2 (missing executable); PostgreSQL NOT RUN exit 1 (missing isolated DB/JDBC). Full client visual and whole-game regression remain open. No contribution rewards yet; no new asset import. Evidence docs/evidence/boss02a.

## BOSS-02B
BOSS-02B: 146 PASS groups / 41 exit-0 suites ({'Java': {'suites': 34, 'pass': 89}, 'TCP': {'suites': 6, 'pass': 18}, 'Assets': {'suites': 1, 'pass': 39}}). Java21 compiled and ran, actual six-client TCP contribution/low-damage finisher/reconnect/scope plus existing boss sweep, solo loot and companion/combo regressions. 104 PNG (96 client assets + 8 evidence), 20 SQL and 27/29 original server Java byte-identical; added BossContribution.java. No migrations, new assets or dependencies. Godot NOT RUN exit 2; PostgreSQL NOT RUN exit 1, batch gate compiled but not executed. Full DB atomicity, runtime visual and release regression remain open. Evidence docs/evidence/boss02b.

### BOSS-02C.1 — boss phase art and source-derived Ground Slam
Existing stone sentinel geometry retained, with independent phase palette rows in `boss_phases.png`; `boss_ground_slam.png` bakes selected PixelFX Ground Slam wave functions (`frontCrescent`, `band`, source ring/front timing) using the existing offline renderer. See `third_party/pixelfx/NOTICE.md`. The 12 sampled frames are displayed over the existing 250 ms impact stage, not a new damage event. Exact warning radius, encounter phases, HP, loot, rewards and SQL unchanged. No new stone model or additional boss skill claimed. Evidence `docs/evidence/boss02c/`: 89 Java, 14 TCP, 41 asset PASS groups (39 exit-0 suites). Godot import gate and PostgreSQL gate remain NOT RUN. Next: review any compatible upstream guardian model and skill improvements, then WORLD-02; do not introduce a new model just to meet a milestone. Native Player remains default off.

### BOSS-02C.2 — fixed-origin sweep and debris presentation
Added `boss_slam_debris.png` (12 slots, 10 populated and 2 transparent fade-out), using the existing MIT PixelFX GRIT/DUST particle simulation with a deterministic project-specific spawn recipe. The previous wave and phase atlases remain byte-identical. The client tracks committed sweep origin and a receipt-relative deadline; repeated snapshots cannot rewind a stage timer, warning remains visible until authoritative stage change, and impact is not restarted by movement. Room change, defeat and disappearance clear state. A late join during impact uses the first available server position (not a historical authoritative impact coordinate). No server, SQL, balance or reward changes. Added isolated Godot smoke test but Godot executable is missing; visual and PostgreSQL acceptance remain open. Evidence: `docs/evidence/boss02c2/`. Next: source-compatible guardian/skill review, real Godot and PostgreSQL gates, then WORLD-02.


### BOSS-02C.3 — authoritative cast presentation
Boss snapshots append a monotonic per-encounter cast sequence, locked origin, stage/remaining time, skill kind (single target or radial sweep), confirmed impact position and facing. Phase-one strike now uses existing MIT PixelFX Hit Spark at the victim's actual contact position, with a directional warning; phase-two late joiners receive the committed server origin. Windup and recovery use stage-relative pose slots; an unseen intervening stage cannot reuse another cast's deadline. Older snapshots fall back to the sweep-only presentation. Existing attack rules, HP, damage, cooldown, rewards, PNGs, SQL and asset dependencies are unchanged. No new guardian model or third attack mechanic was added: the bundled licensed models are hero, walker, slime and frog, not compatible stone guardians. No new upstream source search or import was performed in this increment. Real Godot and PostgreSQL gates remain NOT RUN. Use matching client/server builds. Evidence: `docs/evidence/boss02c3/`. Next: BOSS-02C.4 real acceptance; WORLD-02 remains gated.


### BOSS-02C.4 — committed hit geometry and release gate
The radial sweep now evaluates distance and solid-terrain occlusion from the exact cast origin already sent to clients. A deterministic regression displaces the boss after windup, checks original victims and excludes a victim near the relocated sprite. The existing synthetic occlusion probe now exercises the production geometry helper directly. No changes to phase thresholds, damage, radius, cooldown, rewards, protocol, client, art or schema.
39 successful suites (35 Java, 3 TCP, 1 asset), 148 PASS groups; see `docs/evidence/boss02c4/`. Both real runtime gates were invoked but NOT RUN: missing Godot 4 and isolated PostgreSQL/JDBC. Run `python scripts/verify_boss_release.py --godot /path/to/godot --isolated-db` only after configuring `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, and `MMORPG_JDBC_JAR` for a disposable database. The wrapper returns nonzero unless both automated gates pass. Manual two-client review of phase transition, directional strike, radial warning, dodge, late join and death cleanup still required. No new model or skill added. WORLD-02 remains gated.

## BOSS-02C.6
- `python scripts/verify_world_baseline.py`: 4 PASS groups, real Java + static client name check.
- `python tests/release_runner_test.py`: 4 unit tests PASS, mocked subprocess exit codes only.
- `python scripts/verify_boss_release.py`: exit 1, missing Godot and isolated DB settings. No runtime acceptance.
- Prior gameplay results are historical; no gameplay files changed or all-suite regression rerun in this increment.

## WORLD-02E.2
47 Java suites / 132 PASS groups; assets 44; TCP combat load 4; TCP sweep 3. 50 successful suites / 183 groups. See docs/evidence/world02e2 and docs/WORLD-02E2-COMBAT-LOAD.md for measured windows and limitations. No Godot or PostgreSQL runtime results.

CONTENT-03A: 54 Java test classes / 158 PASS lines, 3 TCP race scenarios, 44 offline PASS lines. Evidence in evidence/content03a. Godot/PostgreSQL not run.

CONTENT-06B2: 65 Java classes / 192 PASS lines, 3 TCP race scenarios and 6 static/dossier contract PASS lines. Evidence `docs/evidence/content06b2/`. Godot and PostgreSQL not run; isolated DB gate supplied.

## CONTENT-10A
Java compile all sources/tests; 78/78 `*Test` classes exited 0; 226 PASS lines. `tests/story_campaign.py` passed three races using seeded legacy milestone fixture: report ordering, stale replay, incomplete hunt, resume. Evidence in `docs/evidence/content10a/`. Hunt credit verified in Java only; PostgreSQL and Godot not run, no release acceptance claimed.

## CONTENT-10B
79/79 standalone Java tests (229 PASS lines), 6 trial TCP fixture groups, 3 real ATTACK hunt fixture groups. DB gate compiled / NOT RUN, Godot NOT RUN. See evidence/content10b and CONTENT-10B-STORY-TRIALS.md for scope and limitations.
