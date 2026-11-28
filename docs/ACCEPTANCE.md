# Ma trận nghiệm thu đợt P0 account/progression

| Gate | Kịch bản | Bằng chứng yêu cầu |
|---|---|---|
| JAVA | Compile Java 21 | javac exit 0 |
| NET | Login guest, map/zone, jump, skill, FX, reconnect token rotation/logout | tests/integration.py, tests/session_combat.py |
| RPG | Thiếu TN không nâng, 2 kill đủ 10 TN, level 1 damage 14, giữ level khi resume | tests/progression.py |
| AUTH unit | Salt khác, xác thực đúng/sai, format và hash hỏng | PasswordTest.java |
| DB startup | Cấu hình DB thiếu driver phải fail closed | Log startup exit !=0 |
| DB integration | Tạo account, tên unique case-insensitive, sai pass, duplicate active login, quest + bean + zone survive restart | tests/postgres_integration.py trên PostgreSQL thật |
| DB bổ sung | DB outage, rollback register, version conflict, advisory lock server 2, reward/upgrade commit, no duplicate claims, rate limit | Chưa có test đầy đủ |
| ART | PNG dimension, alpha, frame distinct, regenerate byte exact | tests/assets.py + visual preview |
| GODOT | Import/parse thật không lỗi; F5, nút login/guest, 2 clients cùng khu, input PC/touch, target, attack, effect, jump/flight, train, logout/resume, camera, HUD | Log engine + screenshot + kịch bản thao tác thực tế. NOT RUN tại đây |
| PERF | Tick 20Hz, snapshot 10Hz dưới load, latency/drop và JDBC latency | Chưa chạy |

Không có DB runtime hay Godot runtime tại môi trường này. Test Python socket không phải Godot client. Phát hành bị chặn đến khi đủ gate và bảo mật TLS/production.

## Signature Skills
| Gate | Kịch bản | Kết quả |
|---|---|---|
| SKILL-02 | Ba race, server đúng damage/cost/range/HP, invalid ID, cooldown chung và resume, zone isolation | PASS 3 nhóm live socket |
| SKILL-03 | KI thấp, mục tiêu không mất HP, KI không bị trừ | PASS live socket |
| ART-02 | 3 atlas quái, 3 atlas FX, cell khác nhau, anchor, regenerate | PASS Python/Pillow; preview đã xem |
| GODOT-02 | `python scripts/verify_runtime.py` import + 2 scene headless, login, zone, resume | NOT RUN thiếu Godot; script mới chỉ kiểm tra cú pháp Python |
| DB-02 | PostgreSQL integration thật | NOT RUN thiếu môi trường |
Gate client visual, PC/touch, mất mạng, performance, DB và release vẫn mở. Kiểm tra thêm cooldown ở login mới/restart trước phát hành.

## World & Interface gates
| Gate | Evidence | Status |
|---|---|---|
| MAP-02 | `tests/terrain.py`: ground/platform jump, landing, drop through, flight, edge, two-client Y and map isolation | PASS 4 groups, real TCP |
| ART-03 | `tests/assets.py`: 36 pose cells, anchor, 9 props, old atlas, regeneration | PASS 5 groups, art composition inspected |
| REG-03 | `integration`, `session_combat`, `progression`, `signature_skills` | PASS 16 groups |
| AUTH-03 | PBKDF2 and startup no JDBC | PASS 2 groups (startup intentionally fails exit 1) |
| UI-01/GODOT-03 | real Godot import, 2-client scene, terrain/HUD, details toggle; manual screenshots and input | NOT RUN (missing Godot). No visual completion |
| DB-03 | real PostgreSQL | NOT RUN missing config/driver/server |

## Combat Fields gates
| Gate | Evidence | Kết quả |
|---|---|---|
| AI-01 | MobBrainTest: patrol/nearest, windup/single strike, cooldown, dodge/leash/air, room exit/death/reset | PASS 3 nhóm deterministic |
| AI-02/NET-02 | mob_ai.py: stable platform resume, patrol/snapshot, telegraph/damage, room change/return | PASS 4 nhóm TCP thật |
| ART-04 | assets.py: 9 combat props/anchors/distinct and deterministic | PASS 6 nhóm asset tổng cộng; composition inspected |
| REG-04 | integration/session_combat/progression/signature_skills/terrain | PASS 20 nhóm |
| AUTH-04 | password and missing JDBC startup | PASS 2 nhóm; startup exit 1 kỳ vọng |
| GODOT-04 | import, visual UI and 2 real clients, verify mob state transitions and no stale sprite on zone change | NOT RUN: thiếu Godot |
| DB-04 | real PostgreSQL | NOT RUN: thiếu môi trường |

## Solid Terrain & Monster Motion gates
| Gate | Evidence | Result |
|---|---|---|
| MAP-03 | SolidTerrainTest deterministic + solid_terrain.py real TCP: 6 distinct layouts, sweep sides/ceiling/top, no drop-through, remote Y and walk-off | PASS |
| ART-05/COM-03 | Mob pose lifecycle deterministic and TCP (windup/strike/hurt/defeat/hide/respawn), assets.py 12 frame/anchor, preview | PASS server/asset; visual NOT RUN |
| REG-05 | integration/session_combat/progression/signature_skills/terrain/mob_ai/assets/MobBrainTest | PASS |
| AUTH-05 | PasswordTest + expected no JDBC driver startup exit 1 | PASS limited |
| GODOT-05 | verify_runtime.py / actual visual, input, two clients | NOT RUN executable missing |
| DB-05 | postgres_integration.py real DB | NOT RUN server/driver/config missing |

## SKILL-02
| Gate | Evidence / status |
|---|---|
| Learn only at mentor after quest; reject locked cast | TCP tests/skill_progression.py |
| Rank cost and power; rank-2 real damage/KI and resume | TCP tests/skill_progression.py |
| Rank-1 regression all races, rank-5 modifiers, data record roundtrip | Java tests/SkillProgressionTest.java |
| Old combat/terrain regression | Re-run scripts, see evidence/skill-progression |
| DB migration, legacy rows, restart rank/cooldown, DB failure | NOT RUN (no PostgreSQL/JDBC); tests/postgres_integration.py extended for rank |
| Godot details/HUD visual/input, two real clients | NOT RUN (no Godot); verify in client with I and skill button |

## Inventory gate
- ITEM-01: actual kill spawns a unique room-owned drop, another player cannot steal, other zone cannot see/claim, too-far claim rejected, replay does not duplicate. TCP evidence.
- ITEM-02: capped bean and glove bag, expired pickup rejected, bounded drops, equipped slot returns one glove only with free capacity. Java evidence; true two-client TCP for ownership and claim.
- EQUIP-01: equip +4 damage on real attack, no double-equip, resume and unequip preserve exact inventory; Java record roundtrip. Actual PostgreSQL restart/equip gate NOT RUN (script amended).
- UI/ART: two atlas cells distinct, reproducible, transparent, asset preview inspected. Godot import, bag layout, touch, G and equip UI live NOT RUN. No visual sign-off.

## HOME-01 gate
- Java deterministic tests: regeneration boundary, catch-up cap, upgrade without free stock, partial harvest and full bag, repeat, exact cost and max, horizontal/map/vertical rejection, character record roundtrip.
- TCP: independent personal stock in shared map, duplicate harvest rejection, insufficient gold, zone continuity, range, resume timer and bag. Actual successful upgrade tested through Main.command unit path, not TCP. DB migration/restart and client UI remain NOT RUN.
- Asset: two atlases original, 9 cells, alpha/ground anchor and regeneration; inspected asset preview only. No Godot screenshot or gameplay sign-off.

## Expanded gear gate
- Java: UUID uniqueness/foreign ID rejection, same-slot exclusivity, capacity, legacy and new record roundtrip, actual simulation armor damage and radar attack, regional loot mapping. TCP: acquire real armor drop, reject another player's UUID, wear/remove and resume identity. See evidence/equipment.
- Asset: six icons and deterministic regeneration; montage inspected, not runtime screenshot.
- Godot grid selection, alignment at viewport/mobile, controls and two scenes NOT RUN. PostgreSQL migration and UUID restart/outage NOT RUN. No production claim.

## Quest & Inventory gate
Java command tests cover complete stage progression and repeat claims, full bag disposal, remote/worn/foreign/replay/overflow rejection and data roundtrip. Real TCP scenario uses actual mob kills and loot, merchant sale, recovery-tree upgrade, skill, worn equipment and resume. See evidence/quest; gate only if script exits 0. Godot confirmation/cancel/modal focus and HUD at PC/touch require live runtime observation; PostgreSQL 006/old rows/claims/sale restart and outage remain open.

## HOME-02 / QUEST-03 gate
- `PrivateHomeTest`: all 3 map IDs, range including vertical, owner visibility, public checkpoint and no terrain arrays. `private_home.py`: two same-race owners and another race on real TCP, scope, rejected public commands, tree continuity, out-of-range exit, resume, original zone. See evidence/private-home.
- Journal uses stage/reward values already implemented; UI modal/input, PC and touch, map display and 2 actual Godot clients remain NOT RUN. Added journal/home case to existing runtime runner. PostgreSQL restart inside private instance test NOT RUN; no production release.

## ITEM-05 gate
- Java: positive quantity, capacity both directions, conservation, disjoint UUID, worn gear/glove, proximity, record roundtrip. TCP: two owners, remote rejection, stack transfers, real gear acquisition, worn/foreign/replay rejection and resume. See `docs/evidence/warehouse/` for actual outcomes.
- Godot: verify bag/storage tab, numeric quantity, stale selection, modal focus, mobile and two-client view; runtime script extended, NOT RUN. DB migration 007, restart/rollback/outage NOT RUN. No release claim.

## NPC-01 / SHOP-01 gate
Java tests cover positive qty, gold and inventory conservation, price spread, full bag, insufficient gold, integer bounds, private map and vertical proximity, legacy worn glove rejection, distinct UUIDs. TCP scenario covers real stack sale/purchase, quest-funded gear, wear/unwear, foreign and replay UUID rejection, resume. Re-run original suite after adapting out-of-range fixture x400 to x320 because x400 is now valid near new merchant. UI confirm/cancel, focus, PC/touch and two real Godot clients NOT RUN; runtime smoke extended. PostgreSQL transaction/restart/outage NOT RUN. See evidence/shop. No visual or production sign-off.

## ITEM-06 gate
Java: deterministic legacy UUID conversion with 10 carried + 1 worn + 99 stored, count/disjoint-ID checks, old CharacterData restore, exact identity move/sale/discard, full bag/warehouse, unchanged legacy projections. TCP: real drop UUID across legacy and exact wear/remove, owner-only storage, resume, withdrawal and discard; merchant buys distinct UUIDs, bulk sale excludes worn, exact sale rejects replay. Existing regression suites required. Godot: observe 15-cell pagination including full warehouse, selection across pages, UUID action, modal focus and touch; NOT RUN until engine installed. PostgreSQL real legacy row migration/forced restart/rollback/outage NOT RUN. No visual/production sign-off.

## QUEST-04 acceptance
- Java: actual TREE_HARVEST command, mentor/tutorial/explicit accept guard, duplicate/early/overflow claim, stage/data roundtrip, VN midnight deterministic test, stale day and committed-day rollback guard; verify daily cap and side unaffected.
- TCP: two players, actual harvest, actual three kills, independent main/optional progress, remote/early/duplicate reward rejection, resume, no extra gold. Existing TCP regression suites required. No claim that a clock change was tested on live server; deterministic clock test only.
- Godot headless smoke expanded for optional journal tab and acceptance via UI; also observe clipping and touch visually. PostgreSQL real migration 009, reward+stage atomic persistence, restart and outage. P0 remains open until observed. No production release.

## MAP-02 gate
Java: 3 race routes, locked gate, vertical/distance, safe return, no public NPC in advanced maps, record roundtrip, terrain, race loot, advanced HP/damage/respawn and unchanged starter values. TCP: complete main quest through real kills/equipment/tree, reject locked gate, enter map 9, room isolation, correct damage/reward/drop/respawn, resume/zone/return. Art: regenerate and validate 15 textures/36 poses and preview actual assets. All local checks passed. PostgreSQL migration/restart and Godot import/runtime/touch/visual remain NOT RUN; no release or art sign-off.


## EQUIP-03A gate
Local Java and TCP: price/rank/cap/ownership/proximity, stale request, attack/defense, preserve UUID/warehouse/resume, cleanup on sale, invalid saved data; logs under evidence/forge. DB 011 atomic save/restart/stale replay: NOT RUN. Godot import/smoke (forge bag and bean gating)/actual UI/PC+touch/2 clients: NOT RUN. Art atlas and deterministic generation: PASS, preview inspected, visual signoff open. No claim of production-ready, random quality/upgrade materials/equipment appearance not implemented.

## QUEST-05 / MOB-03
Java regional gate, kill filters/caps, ownership of progress, range, duplicate claim, roundtrip and elite respawn PASS. Focused real TCP with explicitly seeded prerequisites PASS (actual elite and normal combat, claim on a separate completed fixture, resume). Full tutorial-to-regional claim script interrupted, not accepted. Godot visual/input and PostgreSQL real migration/restart NOT RUN. No release sign-off.

## EQUIP-03B gates
- Stone additional drop on elite; legacy glove remains, no duplicate pickup; bag cap 99.
- +1 gold only, +2 one stone, +3 two; no debit if insufficient, stale or invalid. Java tests and focused TCP fixture.
- Actual Godot inventory, material icon, forge button/confirmation and mobile layout: NOT RUN.
- PostgreSQL migration 013 and positive stone persistence/restart/outage: NOT RUN.
- Random quality, warehouse handling and player trade outside this scope.


## NPC-02 / ART-03 checkpoint
NPC-02: PASS Java all races, TCP real trainer skill gate, quest-funded equipment public appearance, keeper storage/privacy. ART-03: asset checks PASS; Godot import and visible screenshot NOT RUN, visual gate OPEN. Warehouse old suite interrupted, not counted. PostgreSQL NOT RUN. No full acceptance.


## ART-04
PASS: deterministic original atlases, 36 unique pose cells, common alpha anchor, minimum 40 differing alpha pixels per normal/elite pose, warehouse regression, scoped TCP and Java. NOT RUN: Godot texture import smoke and gameplay visual review; PostgreSQL. No full release acceptance.


## EQUIP-04 — Equipment Quality
EQUIP-04: rare drop server-authoritative; common unchanged; rare +2 chỉ khi mặc; forge cộng dồn; UUID qua kho/resume; reject replay/foreign; prune khi dispose; validate codec/legacy; kiểm thử ItemQualityTest, item_quality.py (fixture điều kiện tân thủ, combat thật). Godot và DB thực tế là gate OPEN.


## ITEM-07 — Stone warehouse
Java: source/destination caps, invalid amount, location, owner isolation, record roundtrip, mixed storage, no forge from storage. TCP: elite pickup, transfer and resume, withdraw and forge; see evidence/stone-vault for actual results. Godot empty stack UI smoke added but NOT RUN. PostgreSQL migration/reconnect gate added but NOT RUN.


## COMBAT-04A — Combat line of sight
PASS Java ray intersections across all nine public maps (horizontal/vertical/diagonal/reverse/tangent), one-way platforms and ground. TCP fixture places player on an actual solid; in-range blocked bolt leaves HP/KI/cooldown/reward/FX unchanged; walk off and land, bolt works. Ground mob windup regression verified by Java. Current elevated solids cannot intersect ground mob strike rays within the existing 38px strike range; no elevated AI or mob-specific blocked strike TCP test claimed. Godot and DB remain OPEN.


## COMBAT-04B — True combat combo
COMBAT-04B: Java checks partition, invalid target and LOS, no burst; TCP confirms partial HP, exact 3 impacts, single KI debit, room FX, early kill/reward/drop and zone/disconnect cancellation. PASS selected suites. Range/LOS cancellation independently tested in Java; fixture initial position/unlock only. Godot FX parser test added, NOT RUN. PostgreSQL NOT RUN.


## ART-05 — Combat Animation & Effects
ART-05 asset tests: six unique anchored hero poses, 30 nonempty alpha-aligned overlays, 15 impact and 18 projectile cells with bounds and uniqueness, deterministic generation. First test found border-touching particle; corrected and reran. 90 PASS across 29 selected completed suites. Godot atlas/pose-selection smoke added but NOT RUN; visual playback and jitter acceptance OPEN. PostgreSQL NOT RUN.

## BOSS-01
- [x] Server compiles; phase threshold and windup parameters locked; unit test dodge/room exit/death/reset.
- [x] Actual TCP strike/dodge, phase 2, last-hit reward, drop metadata, scope and resume (fixture seeds advanced access and attack level).
- [x] Original 12 atlas cells distinct, alpha and anchor; older PNG files unchanged.
- [ ] Godot live import, visual presentation and player playtest.
- [ ] PostgreSQL actual reward save/restart and pickup persistence.
- [ ] Full regression of all TCP suites; live 60-second boss respawn check (unit verifies delay and reset, not live elapsed minute).

## MOB-04A
PASS Java six routes across three advanced maps, collision, leash, ground reset, actual-height combo, unreachable route rejection; TCP fixture initial platform placement then actual chase, attack, room height/FX isolation and return. Selected ground/boss/LOS/combo/region/terrain regression complete. Godot parser gate added NOT RUN, PostgreSQL NOT RUN. General pathfinding, airborne pose, real visual and full regression open.


## EQUIP-05A — Exceptional equipment
EQUIP-05A: verify extra Boss drop, owner-only pickup, unchanged original rewards, defense 5 (+0), 6 (+1), UUID quality and refinement across storage/character restore/resume, cleanup, invalid grades rejected, original grades unchanged. Godot/DB gates OPEN. No full release claim.


## PET-01 — Companion foundation
PET-01: Java and TCP verify locked/remote recruit, one per character, idempotent commands, shared visibility, private instance, rest, zone, portal, resume, default/restore. Godot and PostgreSQL remain OPEN. TCP fixture only seeds quest stage 5. No combat, training, equipment or independent pathfinding claim.


## PET-02A
Selected tests: independent KI, cooldown, range, same-room target, shared single reward, XP cap, splash damage, defeat, private home recovery, resume and durable projection. Full real Godot and PostgreSQL restart remain required. Companion has no autonomous AI or independent movement. Verify UI button and key 3, pet pose and recovery panel in Godot.

## PET-02B
Required: default off, recruit prerequisite, reject village/home/dead, ground-only bounded target selection, independent position, same attack budget and credit, stop on rest/map/zone/death/disconnect; old manual commands unchanged. Run `CompanionAssistTest`, `tests/companion_assist.py` and related regressions. Godot: verify button state, movement/FX and mode changes in two clients; PostgreSQL verify attack stats/rewards persist and assist starts off on new login. These real runtime gates remain open.


## PET-03A — Companion art and licensed assets
PET-03A acceptance: 36 distinct original companion cells and 32 MIT-derived bounded cells, deterministic regeneration, license record; same-room companion mode/HP confirmed in Java and TCP; 68 prior PNG and 17 SQL unchanged. Godot atlas import/parser added to runtime gate, NOT RUN. Real visual review of static atlas only. No live rendered screenshot or DB acceptance.

### ART-06A
- PASS: 24 model clip cells (18 unique across variants), stable foot anchors, alpha, palettes and credits; 24 distinct bounded orb frames; deterministic regeneration.
- PASS: selected 28 Java and 3 TCP suites; no server source or existing asset/SQL change.
- NOT RUN: Godot import and visual verification; PostgreSQL integration. New runtime smoke assertions authored, not executed. Other TCP suites not rerun. Future acceptance: inspect three villages, homes and gate lock/unlock visually; verify no false target or NPC affordance.

## PET-03B
Accept server training only near trainer, expected rank, cost and cap, pet level, shared cooldown/LOS/KI, one reward/XP and scoped FX; roundtrip and resume. Java and focused TCP pass. Godot smoke parser assertions added, NOT RUN; PostgreSQL test gate extended, NOT RUN. Full regressions outside selected scope remain open. Need visual testing of compact panel and orb projectile on desktop/mobile.

### TRANSFORM-01A
Java all race prerequisites, exact debit, duration/cooldown boundaries, death/cancel, roundtrip and combo guard PASS. TCP scope, combo total 40, zone cancel, resume and actual natural expiry PASS. PNG dimensions, alpha anchors, unique aura cells and reproducibility PASS. Godot import/play/touch and PostgreSQL persistence gates NOT RUN. No full release acceptance.


## FUSION-01A
77 Java PASS (31 suites); 22 TCP PASS (6 suites); 23 asset PASS (1 suite); 122 total across 38 exit-0 suites. FusionTest all races, cooldown mutual exclusion, range, combo split; fusion.py verifies scope, no duplicate debit, suppress pet commands, 44 damage combo, zone cancel, resume, natural 15s expiry. Fixture seeds unlock and pet XP. Godot smoke and PostgreSQL gate NOT RUN.


## PET-03C — Companion equipment expansion
PET-03C selected Java/TCP/asset gates PASS: independent UUID, replay rejection, ownership/location, stored rank upgrade, defense calculation, room-scoped gear appearance, private-home wear, resume, fusion rejection. Godot parse/import/play and real PostgreSQL migration/restart gate remain NOT RUN. Tests use fixture seed for tutorial/resources. Actual server-mediated splash reduction covered by Java only.

## ART-06B
PASS static asset determinism, 24 distinct frames, anchor, alpha, provenance and normal/elite mapping source checks. PASS TCP map10/11 normal/elite identity, authoritative telegraph, damage, kill, reward ownership and respawn; fixture unlock/placement only. PASS selected Java/TCP regressions. Godot smoke marker added, NOT RUN. PostgreSQL NOT RUN. No live visual acceptance or whole regression claim.

## ART-07A
PASS static regeneration, 162 frames distinct within row, full frame bounds, common foot anchor, all 810 overlay cells constrained to respective silhouette, body/gear form and combo selection, login/HUD mapping. PASS selected TCP integration/combo/fusion/companion equipment and all Java unit suites. Initial cross-form shared gear mask failed on defeat; repaired by per-form gear rows and re-tested. Initial preview face occlusion and top clipping improved; final contact sheet inspected. Godot import/headless smoke marker added but NOT RUN (missing executable), PostgreSQL NOT RUN (missing isolated connection/JDBC). No claim of in-engine visual or performance acceptance.


## ART-07B.1 — native-first integration
ART-07B.1: exact effect blob identity, deterministic 45-frame atlas, alpha and anchor, static client mapping PASS; 32 Java, 3 TCP and asset suite exit 0. Godot actual import/gameplay and PostgreSQL remain NOT RUN. Original full upstream export route still pending.

ART-07B.2: source blob identity, frame counts and timing, pixel alpha, ground anchor, palette variants, deterministic regeneration and static Godot binding checked. Full original upstream CLI, Godot runtime and PostgreSQL remain unverified. Player replacement is deliberately gated on compatible combat/gear clips.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

## ART-07C.1
PASS 216 cells, exact raster equality for 108 source locomotion cells, 1080 populated and silhouette-safe gear cells, disjoint body slot masks, anchor, static opt-in/fallback/portrait mapping and deterministic regeneration. 32 Java unit suites and four TCP regressions passed. Godot smoke added but NOT RUN; PostgreSQL NOT RUN. Native player is an experimental opt-in, not promoted to default. Actual renderer performance, motion quality and gear visibility in gameplay remain open. No new gameplay scope.

## BOSS-02A
- [x] Java deterministic locked phase transition and exact radius boundary, multiple victims, target leaves, death/reset, cooldown/one impact, synthetic LOS probe and production tick damage.
- [x] Four-client TCP sweep: actual attacks unlock phase two, simultaneous damage to two players, safe player/other-zone immunity, target evasion does not cancel sweep.
- [x] Existing boss kill/reward/loot/equip/resume TCP regression.
- [ ] Real Godot import/parser and two-client warning/impact visual review.
- [ ] Isolated PostgreSQL and all TCP regression gates; contribution rewards deferred to BOSS-02B.

## BOSS-02B
- [x] Effective damage capped by remaining HP; owner attribution for pet hits; minimum, distance, alive and room guards.
- [x] Fixed reward pool, deterministic top contributor loot, resource saturation, duplicate lethal rejection, resume and account identity probes.
- [x] Multi-client TCP actual damage and payout test, no last-hit theft or spectator credit; solo/area regression.
- [x] Transaction path implemented; missing-store failure unit probe; real DB gate compiled.
- [ ] Real PostgreSQL second-row rollback/commit/replay gate, restart/recovery.
- [ ] Godot runtime and visual acceptance of contribution label, full release regression.

### BOSS-02C.1 — boss phase art and source-derived Ground Slam
Existing stone sentinel geometry retained, with independent phase palette rows in `boss_phases.png`; `boss_ground_slam.png` bakes selected PixelFX Ground Slam wave functions (`frontCrescent`, `band`, source ring/front timing) using the existing offline renderer. See `third_party/pixelfx/NOTICE.md`. The 12 sampled frames are displayed over the existing 250 ms impact stage, not a new damage event. Exact warning radius, encounter phases, HP, loot, rewards and SQL unchanged. No new stone model or additional boss skill claimed. Evidence `docs/evidence/boss02c/`: 89 Java, 14 TCP, 41 asset PASS groups (39 exit-0 suites). Godot import gate and PostgreSQL gate remain NOT RUN. Next: review any compatible upstream guardian model and skill improvements, then WORLD-02; do not introduce a new model just to meet a milestone. Native Player remains default off.


### BOSS-02C.3 acceptance additions
- Java: `BossCastPresentationTest` (phase lock, actual contact position, facing, cast sequence, late-join origin, cancel/death).
- TCP: `python tests/boss_sweep.py`, `python tests/boss_encounter.py`, `python tests/boss_contribution.py`.
- Godot: `python scripts/verify_runtime.py` includes new/legacy snapshot fixtures, cast-ID rollover, late join, single strike. Still NOT RUN. Manual visual check: two clients plus observer entering during recovery, dodge/cross sides, no stale spark after death.
- PostgreSQL: `python tests/boss_contribution_postgres.py` using isolated DB, still NOT RUN. No claim of persistence through server restart.


### BOSS-02C.4 — committed hit geometry and release gate
The radial sweep now evaluates distance and solid-terrain occlusion from the exact cast origin already sent to clients. A deterministic regression displaces the boss after windup, checks original victims and excludes a victim near the relocated sprite. The existing synthetic occlusion probe now exercises the production geometry helper directly. No changes to phase thresholds, damage, radius, cooldown, rewards, protocol, client, art or schema.
39 successful suites (35 Java, 3 TCP, 1 asset), 148 PASS groups; see `docs/evidence/boss02c4/`. Both real runtime gates were invoked but NOT RUN: missing Godot 4 and isolated PostgreSQL/JDBC. Run `python scripts/verify_boss_release.py --godot /path/to/godot --isolated-db` only after configuring `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, and `MMORPG_JDBC_JAR` for a disposable database. The wrapper returns nonzero unless both automated gates pass. Manual two-client review of phase transition, directional strike, radial warning, dodge, late join and death cleanup still required. No new model or skill added. WORLD-02 remains gated.

## BOSS-02C.5 — CI acceptance handoff
Two independent runtime jobs are configured in `.github/workflows/boss-runtime-acceptance.yml`. GitHub execution and local real runtime remain NOT RUN. Manual V01–V08 checks are listed in `docs/BOSS-RUNTIME-ACCEPTANCE.md`. No release approval or world expansion yet.
