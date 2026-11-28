# Ma trận đối chiếu và backlog

> Các đoạn trước checkpoint mới mô tả lịch sử Foundation/P0 cũ; trạng thái hiện hành nằm ở checkpoint Combat Fields cuối tài liệu và SESSION-STATE.md.

Nguồn tham chiếu chính thức (kiểm tra trong đợt khởi tạo):
- https://www.ngocrongonline.com/trang-chu — hướng dẫn tân thủ, tập luyện, đậu thần.
- https://www.ngocrongonline.com/gioi-thieu — ba hành tinh, hồi phục, chỉ số, nhiệm vụ, hoạt động.
- https://forum.ngocrongonline.com/ — nghiên cứu thay đổi theo mốc và máy chủ.

Định hướng: bảo toàn cảm giác game 2D chibi màn hình ngang, tăng sức mạnh/tiềm năng bằng luyện tập, bản đồ có cổng, khu độc lập, hệ nhân vật khác nhau. Tài nguyên độc lập; thông số chưa xác minh đánh dấu TBD. Không sao chép mã nguồn, hình ảnh, âm thanh hay tên thương hiệu độc quyền.

| ID | Cơ chế | Hiện trạng | Nghiệm thu tiếp theo |
|---|---|---|---|
| CORE-01 | Client 2D, camera, sprite | Mã nguồn + PNG/atlas gốc, chưa chạy Godot | Import không lỗi; kiểm tra tỷ lệ, camera, 3 hệ, chuyển động |
| NET-01 | Multiplayer, phân khu | Server local, tick 20 Hz, snapshot 10 Hz, resume tạm | Hai client Godot thật; kiểm thử mất mạng, reconnect |
| MAP-01 | Làng, bản đồ quái, cổng | 6 map nguyên mẫu, 2 khu/map | Tilemap, va chạm địa hình, bản đồ có dữ liệu riêng, NPC theo map |
| MOVE-01 | Đi bộ, bay, KI | Logic server sơ bộ | Nhảy, hạ cánh, vật cản, gia tốc, hiệu chỉnh cảm giác |
| RPG-01 | 3 hệ nhân vật | Ngoại hình, vùng khởi đầu, sát thương chưởng khác nhau | Bộ kỹ năng đặc trưng, công thức theo dữ liệu đã xác minh |
| COM-01 | Đánh thường, chưởng, quái | HP/KI, tầm đánh, hồi chiêu, phần thưởng, hồi sinh quái | Animation tấn công, projectile, hit feedback, AI đi lại |
| QUEST-01 | Nhiệm vụ tân thủ | 1 nhiệm vụ nhận/đánh/nhận thưởng | Kiểm thử toàn tuyến và chuỗi nhiệm vụ dữ liệu hóa |
| ITEM-01 | Hồi phục, hành trang | Đậu hồi phục, vàng, túi chỉ số | Item ID, stack, drop trên đất, nhặt đồ, trang bị, cây đậu |
| AUTH-01 | Tài khoản, nhân vật | Tên phiên local, resume tạm | Tài khoản thật, hash mật khẩu, phiên, lưu nhân vật PostgreSQL |
| SKILL-01 | Tiềm năng, học/nâng kỹ năng | Chỉ cộng tiềm năng | Tăng chỉ số, học và nâng chiêu, tiêu hao có giao dịch |
| ADV-01 | Đệ tử, pet, biến thân, hợp thể | Chưa có | Nghiên cứu yêu cầu và dữ liệu trước khi triển khai |
| WORLD-01 | Boss, PvE, phó bản, triệu hồi | Chưa có | Lịch xuất hiện, chiến đấu nhóm, phần thưởng |
| SOCIAL-01 | Chat, bạn bè, bang hội, PvP | Chưa có | Phân quyền, chống spam, tổ đội, luật PvP |
| ECON-01 | Giao dịch, ký gửi, nâng đồ | Chưa có | Sổ cái, nguyên tử, idempotency, chống nhân bản |
| OPS-01 | GM, sự kiện, quản trị | Chưa có | Spring Boot/React admin, audit log; Redis khi cần |
| RELEASE-01 | PC/mobile/online | Chưa có | Build, bảo mật, tải, quyền sử dụng tài nguyên, pháp lý |

## Thứ tự ưu tiên kế tiếp
1. Chạy Godot thật; sửa lỗi import, input, rendering, networking và kiểm thử hai client.
2. Tách server thành module domain, cấu hình map/quái/kỹ năng; thêm cơ sở dữ liệu và auth an toàn, không giữ tên phiên làm tài khoản.
3. Tilemap, sprite animation, UI game cổ điển, tương tác NPC và chuỗi nhiệm vụ hoàn chỉnh.
4. Combat, trang bị, tiềm năng, kỹ năng, cây hồi phục. Đối chiếu gameplay qua từng kịch bản có bằng chứng.

Không ghi tỷ lệ tương đồng phần trăm khi chưa có bộ tiêu chí và đối chiếu gameplay thực tế.

## Checkpoint P0 session/combat
- P0 NET-01: server reconnect, logout, token rotation, phân khu FX đã qua socket test. Godot 2-client, TTL thực tế, tải, network lag và crash recovery còn mở.
- P0 MOVE-01: jump, landing, kiểm tra Y tương tác đã triển khai; terrain collision, running/acceleration chưa có.
- P0 COM-01: room-scoped FX, hit/bolt atlas, pose mới; Godot runtime và chất lượng hình ảnh còn mở.
- P0 CORE-01: thêm sprite 6 tư thế, terrain atlas, nút jump/reconnect; chưa import Godot.
- P0 AUTH-01: vẫn chưa có auth/persistence; thiết kế DATABASE.md, tiếp theo triển khai PostgreSQL thật và test restart.
- P1 MAP-01, ITEM-01, RPG-01, SKILL-01, QUEST-01: mở rộng tilemap, vật phẩm, tăng chỉ số và chuỗi nhiệm vụ sau gate P0.
- P2 WORLD-01, SOCIAL-01, ADV-01, ECON-01: boss, chat, tổ đội, bang hội, PvP, phó bản, đệ tử, biến hình, giao dịch/shop.
- P3 OPS-01, RELEASE-01: GM, sự kiện, kiểm thử tải, build mobile, audit pháp lý, phát hành. Không triển khai công khai trước security/auth.

## Checkpoint P0 account/progression (mới nhất)
| ID | Thay đổi | Gate hiện tại | Ưu tiên tiếp |
|---|---|---|---|
| CORE-01 | 2 lớp parallax, NPC, gate, HUD | PNG test PASS; Godot NOT RUN | P0 import + gameplay 2 client |
| AUTH-01 | AccountStore, migration 001, auth, password, versioned save | Java build + password unit PASS; PostgreSQL NOT RUN | P0 DB integration thật, rollback/lock/latency, lỗi mất DB, không public |
| NET-01 | Mode guest/DB, login refresh, resume cũ | Socket guest regression; DB session NOT RUN | P0 2-client, mất mạng, timeout/TTL |
| SKILL-01 | TRAIN ATTACK, cost/cap, damage tăng | Socket PASS | P1 thêm học/nâng chiêu, HP/KI, cân bằng theo hệ |
| MAP-01 | Mentor/gate asset riêng, parallax | PNG test; chưa TileMap | P1 địa hình, bản đồ có đặc trưng |
| ITEM-01 / QUEST-01 | Lưu bean/vàng/quest và reward theo row trong code | Guest regression; DB NOT RUN | P1 item ID, nhặt đồ, trang bị, cây hồi phục, chuỗi nhiệm vụ |
| RPG-01 / COM-01 / MOVE-01 | Bảo toàn baseline; attack level tăng damage | Socket regression | P1 bộ skill 3 hệ, AI, run, collision |
| ADV-01 / WORLD-01 / SOCIAL-01 / ECON-01 | Chưa mở rộng | NOT RUN | P2 sau gameplay nền |
| OPS-01 / RELEASE-01 | Chưa mở rộng | NOT RUN | P3 GM, test tải, TLS, pháp lý, export |

Gate P0 Godot và PostgreSQL vẫn là ưu tiên cao nhất, không đánh dấu hoàn thành. Sau gate mới ưu tiên map/animation/quest/skill tiếp, không triển khai trùng lặp. Dùng `ACCEPTANCE.md` để nghiệm thu.

## Checkpoint Signature Skills (mới nhất)
| ID | Hiện trạng | Việc tiếp theo |
|---|---|---|
| CORE-01 / NET-01 | Gate runner Godot headless 2 scene đã viết; NOT RUN. TCP hồi quy PASS. | P0 chạy engine thật + kiểm tra trực quan, PC/touch, lost connection |
| AUTH-01 | Không đổi schema; password và missing driver fail closed PASS; PostgreSQL NOT RUN | P0 DB integration thật, restart, rollback, DB outage, TLS trước public |
| RPG-01 / COM-01 / SKILL-01 | 3 chiêu riêng + shared cooldown + heal + FX mới; TCP PASS, client NOT RUN | P1 học/nâng kỹ năng, cooldown qua login/restart, combat AI và animation |
| MAP-01 / MOVE-01 | 6 map phẳng, giữ jump/flight cũ; sprite quái 3 vùng | P1 tilemap và va chạm đa tầng (chưa triển khai) |
| ITEM-01 / QUEST-01 | Không đổi | P1 item ID, drop/pickup, cây hồi phục, trang bị, chuỗi nhiệm vụ |
| ADV-01 / WORLD-01 / SOCIAL-01 / ECON-01 | Chưa triển khai | P2 sau lõi |
| OPS-01 / RELEASE-01 | Chưa triển khai | P3 bảo mật, load, quản trị, export |
Gate P0 vẫn mở. Không coi chiêu thứ 3 là hệ thống skill hoàn chỉnh; Liên kích chưa là combo nhiều hit. Ưu tiên giải quyết runtime trước, sau đó địa hình/va chạm, animation nhân vật, học chiêu và item. Không phát triển lại combat cũ.

## Checkpoint World & Interface (current)
| ID | Current result | Next gate / backlog |
|---|---|---|
| CORE-01 / UI-01 | Shared theme, login/race preview, HUD/quest/map strip, modal and controls source implemented | P0 Godot import/2 clients, visual PC/mobile, screen captures; not accepted |
| MAP-01 / MOVE-01 | 6 maps ×2 one-way platforms; actual TCP terrain PASS | P1 full TileMapLayer, solid walls, varied map topology, NPC/AI on raised ground |
| ART-01 | 36 hero poses, 9 props, new regional ridge backgrounds; asset tests PASS | P1 live animation, human visual acceptance, unique regional art/tiles |
| NET-01 | Old socket tests pass; geometry added snapshot; existing reconnect resets Y | P0 real Godot runtime, load and latency |
| AUTH-01 | Existing DB code unchanged; password + missing driver gate pass | P0 actual PostgreSQL integration/restart/outage |
| RPG-01 / COM-01 / SKILL-01 | Old skills/progression regression PASS | P1 learn/unlock/level skills, persisted cooldown, actual combo and AI |
| ITEM-01 / QUEST-01 | Preserved | P1 item ID, pickup, equipment, recovery tree, quests |
| ADV-01 / WORLD-01 / SOCIAL-01 / ECON-01 | Not implemented | P2 after core acceptance |
| OPS-01 / RELEASE-01 | Not implemented | P3 load, security, GM, exports and release |

## Checkpoint Combat Fields & Monster AI (current)
| ID | Hiện trạng | Tiếp theo |
|---|---|---|
| COM-01 / AI-01 | AI quái mặt đất: patrol, chase, windup, return, dead/respawn; server unit + TCP PASS; không đổi reward/skill | P1 quái trên nền, animation tấn công riêng, cân bằng và human playtest |
| MAP-01 / ART-01 | 9 props luyện quái, tách village/field, 3 atlas deterministic PASS; client interpolation/telegraph đã viết | P1 sáu map layout riêng, TileMapLayer và va chạm vách; ảnh runtime |
| MOVE-01 / NET-01 | Resume giữ y nền cao ổn định, TCP PASS | P0 Godot 2 client/PC/mobile; P1 persist y nếu thiết kế DB được chốt |
| AUTH-01 / CORE-01 / UI-01 | Password và failclosed PASS; Godot/DB thật NOT RUN | P0 nghiệm thu thực tế trước release |
| SKILL-01 | Ba chiêu giữ nguyên, hồi quy PASS | P1 NPC võ sư, học/nâng chiêu, cooldown qua login/restart |
| ITEM-01 / QUEST-01 | Hệ cũ giữ nguyên | P1 item ID, drop/pickup, equipment, cây hồi phục, quest chain |
| ADV-01 / SOCIAL-01 / WORLD-01 / ECON-01 / OPS-01 / RELEASE-01 | Chưa triển khai | P2/P3 sau lõi |

## Checkpoint Solid Terrain & Monster Motion (current)
| ID | Hiện trạng | Tiếp theo |
|---|---|---|
| MAP-01 / MOVE-01 | 6 layout khác nhau, 16 one-way + 8 solids, swept AABB, TCP PASS | TileMapLayer/biên dạng vách, hang động, layout editor; raycast combat |
| ART-01 / COM-01 / AI-01 | 36 mob cells, pose lifecycle server TCP PASS, client code NOT RUN | Human visual, animation hand-authored, quái trên nền |
| CORE-01 / NET-01 / AUTH-01 | Old regression PASS; Godot/DB NOT RUN | P0 import, 2 Godot scenes, UI, PostgreSQL restart/outage, TLS |
| SKILL-01 | Không đổi ba chiêu mở sẵn | P1 học/nâng chiêu, NPC võ sư, cooldown persisted |
| ITEM-01 / QUEST-01 | Giữ hệ cũ | P1 drop/pickup, equipment, recovery tree, quest chain |
| ADV-01 / WORLD-01 / SOCIAL-01 / ECON-01 / OPS-01 / RELEASE-01 | Chưa triển khai | P2/P3 sau lõi |

## Checkpoint Skill Progression
- SKILL-02 P1: mentor learning, rank 0–5, resources and power gates, damage/KI/heal modifiers, TCP and Java unit evidence. UI/DB gates still open. Next: separate trainer/NPC dialogue, more skills, combo and balance.
- AUTH-01/NET-01 P0: migration 002 and cooldown persistence source implemented; real PostgreSQL migration/legacy data/restart/outage and Godot 2-client gates NOT RUN, highest priority when tooling available.
- ITEM-01 P1 next: item definitions/IDs, server-owned drop lifecycle and pickup, then equipment and persistent inventory transactions. Do not claim full inventory (currently beans/gold). Home recovery and quest chain follow; MAP/ART continue full TileMapLayer, elevated AI and combat line-of-sight. ADV/SOCIAL/ECON/OPS/RELEASE unchanged.

## Checkpoint Inventory & Equipment
- ITEM-01–03 P1: two catalog IDs, room-owned timed drops, manual pickup, bounded counts, two icons and item panel implemented; local TCP and Java evidence. Still not full slot-based inventory or per-instance equipment IDs. Next: generic item records/slots, item definitions, equipment types, quality and upgrade after DB gate; no trading before durable economy.
- EQUIP-01 P1: one glove slot, exact bag transfer and +4 authoritative damage. Migration 003 source only, DB not run.
- P0 runtime Godot / PostgreSQL still blocked by missing dependencies. Do not claim full acceptance. Next when available: Godot UI/touch/2 scenes; real PostgreSQL migration, restart/equip, DB outage. After gates, HOME-01 recovery tree, QUEST-02 linked quest chain, more item/gear and NPC art; MAP-01/ART-01 full TileMapLayer, elevated AI and combat line of sight remain.

## Recovery Garden checkpoint (current)
| ID | State | Next |
|---|---|---|
| HOME-01 | Personal recovery tree, levels/stock/harvest/gold/catch-up, house facade and client panel; Java/TCP/asset tests | P0 real Godot/DB; P1 separate private home instance and richer house art |
| ITEM-01–03 / EQUIP-01 | Existing bean and glove mechanics retained; harvest feeds same inventory | P1 equipment slots (shirt/trousers/shoes/accessory), per-item identity, actual bag grid |
| QUEST-02 | Existing tutorial retained | P1 link garden/skill/equipment to quest chain without breaking existing progress |
| MAP/AI/ART | Existing terrain and AI unchanged | P1 TileMapLayer, elevated AI, combat line-of-sight, original art |
| AUTH/CORE/NET | Java/TCP tests only; Godot and actual DB still NOT RUN | P0 verify real engine and DB migration/restart/outage; no production release |

## Expanded Gear checkpoint
| ID | Current | Next |
|---|---|---|
| EQUIP-02 / ITEM-03 | Five wearable types including legacy glove; four new UUID types; 15-cell selectable grid source | P0 runtime/DB, P1 bag discard/sell or storage, legacy glove instance migration, gear appearance, upgrades/quality |
| QUEST-02 | Existing tutorial retained | P1 linked recovery/skill/gear chain, preserve progress |
| HOME-02 | Shared village facade and private tree | P1 actual private home map |
| MAP/AI/ART | Prior world/AI unchanged | P1 TileMapLayer, elevated AI, line-of-sight, refined art |
| AUTH/CORE/NET | Godot and PostgreSQL gates open | P0 live verification, no production release |

## Quest & Inventory checkpoint
| ID | Current | Next |
|---|---|---|
| ITEM-04 | Bán/hủy gear UUID chưa mặc; xác nhận UI; giới hạn 12 món có thể giải phóng | Kho riêng, stack sale, glove UUID migration, transactional item schema |
| QUEST-02 | Hai mốc tiếp nối tân thủ: học chiêu/nâng cây và mặc trang bị; không reset stage cũ | NPC hội thoại, quest journal, mở khóa bản đồ, phụ tuyến/ngày |
| HOME-02 | Chưa có private instance | Nhà riêng độc lập, cây riêng |
| ART/MAP | Giữ nguyên atlas và giao diện theme | TileMapLayer, elevated AI, LOS, gear appearance, art |
| P0 CORE/AUTH | Godot/DB NOT RUN | Nghiệm thu engine, DB, migration/restart/outage trước release |

## Private Home & Journal checkpoint
| ID | Current | Next |
|---|---|---|
| HOME-02 | Owner-only private map IDs 6–8, return to village, shared personal tree, session resume | Private interiors, storage NPC, decorations, visit/invite rules (not built) |
| QUEST-03 | Journal for current chain, condition-aware QUEST action | Separate NPC dialogue, side/daily missions and zone unlocks |
| ITEM-05 | Existing disposal unchanged | Warehouse and stack management, glove instance migration |
| CORE/AUTH | Godot and PostgreSQL actual gates open | P0 engine/PC/touch and DB migration/restart/outage |
| ART/MAP | Reused regional assets, no new sprites | TileMapLayer, elevated AI, LOS, gear appearance and richer art |

## Warehouse checkpoint
| ID | State | Next |
|---|---|---|
| ITEM-05 | Personal warehouse for legacy stacks and UUID gear; local logic/TCP checks | Stack sale, glove UUID migration, capacity UX, normalized item transactions before trade |
| NPC-01 / QUEST-04 | Existing mentor + journal retained | Separate NPC dialogue/shop, side/daily tasks and map unlocks |
| HOME-02 | Private room, tree and warehouse | Interiors, art, visit rules |
| EQUIP-03 | Current gear unchanged | Quality, upgrades and appearance |
| P0 | Godot and real PostgreSQL NOT RUN | Engine import/2 clients/touch and migration/restart/outage before release |

## NPC / Merchant checkpoint
| ID | State | Next |
|---|---|---|
| NPC-01 / SHOP-01 | Mentor dialogue and fixed-price merchant in all three villages; stack sale, purchase and UUID gear sale source | P0 visual and persistence acceptance; separate trainer/storage NPC, shop stock/price tuning |
| ITEM-06 | Stack sale implemented; old glove stack preserved | Stable per-glove UUID migration and normalized item storage, explicit request IDs before player trade |
| QUEST-04 | Existing main chain retained | Side/daily missions and map unlocks |
| EQUIP-03 | Existing gear unchanged | Quality, upgrades, appearance |
| ART-03 / MAP-02 | Merchant atlas only | Interiors, more regions, TileMapLayer, elevated AI and line of sight |
| P0 | Godot and PostgreSQL blocked | Real import/PC/touch/2 clients, migrations/restart/outage; no production release |

## ITEM-06 checkpoint
| ID | Current | Next |
|---|---|---|
| ITEM-06 | Stable glove UUIDs, legacy projections/commands, paginated inventory and exact UUID actions | P0 DB/engine acceptance; normalized item SQL and request IDs before player trading |
| QUEST-04 | Existing main chain unchanged | Side/daily tasks, time boundaries, reward replay prevention |
| MAP-02 | Existing regions unchanged | Additional maps and unlock conditions |
| EQUIP-03 | Stable per-item identity foundation | Quality, upgrade, stat rules and appearance |
| NPC-02 / ART-03 | Reuse existing assets | Trainer, warehouse NPC, interior and richer art |
| P0 | Godot and PostgreSQL not available | Real import, 2 clients, PC/touch, migrations/restart/outage |

## QUEST-04 checkpoint
| ID | Current | Next |
|---|---|---|
| QUEST-04 | One side harvest quest + daily kill quest with explicit accept/claim and VN day boundary; local tests | Real DB migration/restart/outage and actual UI; future quest catalogue, dedicated NPCs and variety |
| MAP-02 | Existing six public/three private maps unchanged | Add new combat areas and server-enforced unlock by main quest, safe spawn/return and art |
| EQUIP-03 | Stable identity for all equipment | Quality, upgrade, appearance, normalized item storage before player trade |
| NPC-02 / ART-03 | Current NPCs/theme retained | Dedicated trainer/warehouse/forge, new region and interior art |
| P0 | Godot / PostgreSQL runtime absent | Import/2 clients/PC/touch and real database acceptance |

## MAP-02 checkpoint
| ID | Current | Next |
|---|---|---|
| MAP-02 | 3 vùng nâng cao, khóa chính tuyến, 2 khu/vùng, server routes và collision; TCP và Java PASS | Real DB checkpoint/visual QA, elevated AI, LOS, TileMapLayer |
| ART-03 | 15 texture mới và 36 pose, preview asset | Nâng chất lượng sprite, bản đồ, giao diện, art QA trong Godot |
| EQUIP-03 | Stable UUID; unchanged stats | Phẩm chất/cường hóa, NPC thợ rèn, kiểm thử tài nguyên/chi phí/UUID |
| NPC-02 | Merchant and mentor retained | Trainer, forge, warehouse NPC |
| QUEST-05 | Optional tasks retained; main quest unlocks advanced maps | Nhiệm vụ khu mới, quái tinh anh, phần thưởng |
| P0 | Godot and PostgreSQL NOT RUN | Import, PC/touch, 2 actual clients, DB migrations/restart/outage |


## EQUIP-03A checkpoint
| ID | Current | Next |
|---|---|---|
| EQUIP-03A | +0…+3, NPC forge, stable UUID and server checks | P0 real DB/engine acceptance; quality/materials/upgrade UI polish and stat balance |
| NPC-02 | Separate smith at village, opens inventory | Dedicated trainer and warehouse NPC |
| QUEST-05 | Existing main/side/daily chain, advanced regions | Regional quests and elite mobs, rewards/materials |
| ART-03 | Original 2-frame smith; current art retained | Equipment appearance and richer environment/FX |
| P0 | Godot and PostgreSQL absent | 2 real clients, import/visual/PC+touch and migrations/restart/outage |
| P1 | Terrain and combat limitations remain | TileMapLayer/elevated AI/LOS/true combo; normalized item SQL before trading |

## QUEST-05 / MOB-03 checkpoint
- Regional one-time quest, fifth elite per advanced room, local logic and focused TCP PASS. Full unseeded advanced route test interrupted; rerun. P0 engine/DB and actual UI still open.
- Next: finish interrupted regressions and P0; EQUIP-03B crafting materials and quality (keep existing rank economy until tested), NPC-02 dedicated trainer/warehouse, appearance overlays, distinct elite sprite. Then BOSS-01.

## EQUIP-03B checkpoint
Material stone ID7 and gold+stone recipes implemented; quality still open. Next: complete remaining regression/P0; dedicated trainer/warehouse NPC, then original elite art and gear overlays; rarity balance and normalized SQL before trade; BOSS-01 after core acceptance.


## NPC-02 / ART-03 checkpoint
NPC-02 dedicated trainer/keeper implemented, server tested; ART-03 first wearable overlays implemented, visual gate open. Next: finish old warehouse regression and remaining TCP/P0; ART-04 distinct elite atlas, EQUIP-04 rarity, COMBAT-04 line-of-sight/true combo, stone warehouse support, then BOSS-01. No trade before normalized transactional DB.


## ART-04 checkpoint
Distinct elite art implemented and asset-tested. Old warehouse TCP regression completed. Remaining: engine/DB P0 and remaining TCP; EQUIP-04 rarity, ITEM-07 stone storage, COMBAT-04 LOS/combos, BOSS-01. No trade before normalized transactional DB.


## EQUIP-04 — Equipment Quality
EQUIP-04 first slice implemented: common/rare, elite glove, per-UUID attributes. Next ITEM-07 stone warehouse (conservation), COMBAT-04 LOS then combo, BOSS-01, ART-05. More tiers, random rolls, drop table, gear-specific appearance and normalized transactional trade remain backlog. P0 Godot/DB open.


## ITEM-07 — Stone warehouse
ITEM-07 stone warehouse implemented. Next COMBAT-04A solid terrain line-of-sight (player and mob attack, reject without debit/cooldown); COMBAT-04B true combo; BOSS-01; ART-05; EQUIP-05. P0 Godot and DB remain open. No trading before normalized transactional storage.


## COMBAT-04A — Combat line of sight
COMBAT-04A implemented, next COMBAT-04B real multi-hit combo with server scheduling, hit validation and interruption; ART-05 combat FX, BOSS-01, EQUIP-05. P0 Godot/PostgreSQL still open. No trade before normalized transactional storage.


## COMBAT-04B — True combat combo
COMBAT-04B first slice implemented and selected regression PASS. Next ART-05 distinctive player skill/combo animation and hit response; then BOSS-01 first boss, MOB-04 vertical movement, EQUIP-05. P0 Godot/PostgreSQL open. Remaining TCP suites not rerun.


## ART-05 — Combat Animation & Effects
ART-05 first slice implemented; next BOSS-01 server-authoritative boss lifecycle, telegraph and phase attacks; MOB-04 elevated AI, EQUIP-05, PET-01. P0 Godot and PostgreSQL remain open; do not claim release acceptance.

## First world boss checkpoint
BOSS-01 first slice implemented: one boss, two phases, telegraph and reward. Next MOB-04 elevated movement/pathfinding (preserve existing ground AI), then EQUIP-05, PET-01 and TRANSFORM-01. Follow-up BOSS-02 contribution/party rewards, more encounters, distinct skill patterns. P0 engine and PostgreSQL gates remain open; rerun all regressions before release.

## MOB-04A checkpoint
Direct safe platform jump and return implemented. MOB-04B general route graph/multi-tier traversal and airborne animation remain open. Next EQUIP-05 expanded equipment catalog/rewards, then PET-01, TRANSFORM-01, BOSS-02. P0 Godot/PostgreSQL and full release regression remain open.


## EQUIP-05A — Exceptional equipment
EQUIP-05A first slice: exceptional armor boss reward and 3 quality tiers. Remaining EQUIP-05B new item types/affixes/unique art and balance. Next PET-01 companion foundation, TRANSFORM-01, BOSS-02, MOB-04B. P0 Godot/PostgreSQL remain open.


## PET-01 — Companion foundation
PET-01 foundation implemented: one companion, recruit/follow/rest, scope, resume, migration 016. PET-02 next: combat authority, HP/KI, growth and independent movement; then TRANSFORM-01, BOSS-02, MOB-04B. P0 and full regression remain open.


## PET-02A — Combat & training
Owner-directed combat, independent HP/KI/XP and home recovery implemented. Next PET-02B autonomous assistance with safe target selection and independent movement; PET-03 separate sprite/equipment/skills; TRANSFORM-01, BOSS-02, FUSION-01 after companion systems, MOB-04B, EQUIP-05B. P0 Godot/PostgreSQL and full release regression remain open.

## PET-02B — Ground assistance
Implemented opt-in autonomous ground targeting/motion/attacks and session cancellation. Next PET-03 separate sprite, skills and equipment (phase separately), TRANSFORM-01, BOSS-02, FUSION-01 after pet progression. Remaining AI pathfinding/jumping, aggro targeting companion independently, full progression and release regression. P0 still open.


## PET-03A — Companion art and licensed assets
PET-03A sprite and first licensed external-source assets implemented. Next PET-03B companion skills/equipment, TRANSFORM-01, FUSION-01, BOSS-02. Continue selective open-source imports with verified file-level license, upstream blob identity, adaptation notes and visual review. P0 engine/DB and full regression remain open.

### ART-06A — licensed model pipeline
Implemented model-data extraction from Agent Sprite Forge and reduced PixelFX orbital code port, actual client integration and static checks. PET-03B remains next (equipment and skills, reuse licensed art appropriately); TRANSFORM-01 with energy charge/wisp/poof candidate evaluation, FUSION-01, BOSS-02. P0 Godot/PostgreSQL remain open; do not count static checks as visual acceptance. Do not import unlicensed repository assets.

### PET-03B first slice
Bound bracer and manual ranged Linh cầu implemented; standalone equipment UUIDs, removable slots, more skills and pet gear sprite overlay remain PET-03C. Next TRANSFORM-01 (energy charge FX licensed candidates), FUSION-01, ART-06B combat monsters, BOSS-02; P0 remains open. No unlicensed asset imports.


### TRANSFORM-01A — timed ascension
After tutorial stage 5 and learning signature rank >=1, in a public combat map, TRANSFORM consumes 30 KI once, grants +6 to owner attack for 12 s, and starts a 45 s cooldown from activation. No recurring KI debit, no heal/defense/pet damage bonus. Active/duplicate/low KI/cooldown/combo guards. Death, map or zone change and disconnect cancel the buff without refund; same-zone command does not cancel. Existing accepted combo total remains committed even if natural expiry occurs before the final hit. Active state is transient; cooldown timestamp is saved atomically with KI via migration 019, retained on resume and restored login. Use same-version client/server. Three recolored hero atlases, recolored human combo and 36-frame PixelFX-derived aura preserve base geometry/gear. No new skeleton or runtime dependency.
Next FUSION-01 (mutually exclusive owner buff, companion contribution and cooldown), PET-03C, ART-06B combat models, BOSS-02, MOB-04B. P0 engine/DB remain open.


## FUSION-01A
FUSION-01A implemented and selected server/asset suites passed. Godot/PostgreSQL acceptance remains open. Next PET-03C (companion item identity and equip/unequip), ART-06B (licensed combat mob models), ART-07 (rig/animation), BOSS-02 (AoE/contribution).


## PET-03C — Companion equipment expansion
PET-03C initial two-slot bound equipment implementation complete for selected server/asset tests; P0 Godot/DB open. Next ART-06B (licensed combat mob model integration preserving world balance), ART-07 (rig and animations), BOSS-02 (AoE/contribution), WORLD-02. More companion slots, general inventory, loot/trade and additional skill progression deferred.

## ART-06B — combat model first slice
Two licensed normal combat models integrated in maps 10/11. Elite/boss preserved. Next ART-07A layered player rig / anchor proof and production-quality walk/attack animation, then BOSS-02 AoE/contribution and WORLD-02. Further creature variants and unique attack mechanics deferred; P0 Godot/PostgreSQL remain open.

## ART-07A — articulated hero first slice
Implemented baked articulated pose/gear system, same server contract. Next ART-07B (combat choreography, pose timing, distinct hit/recover silhouettes and real visual review), BOSS-02 (AoE/contribution), WORLD-02, ART-08. P0 Godot/PostgreSQL remains open. Full runtime skeletal animation and additional body customization deferred until engine acceptance.


## ART-07B.1 — native-first integration
ART-07B.1 native-first integration implemented for laser-bolt. Next ART-07B.2: obtain complete pinned PixelFX/Agent Sprite Forge checkouts, run original exporters and integrate native character rig/motion and combat act clips (no manual redraw if suitable asset exists). Godot real visual acceptance before replacing model. Then BOSS-02, WORLD-02, ART-08. Keep P0 gates open.

ART-07B.2 partial native adoption: exact source rig and idle/walk clips in production NPC draw path; complete upstream CLI and player combat compatibility remain open. Next ART-07B.3 native combat acts and effects, then character/gear integration, BOSS-02, WORLD-02.

ART-07B.3: native hit-spark and uppercut modules integrated, source contact/recovery keyframes for Human combo final strike; legacy player geometry and server contracts retained. Next ART-07C — native player compatibility audit (all races/forms, all equipment masks, original clips, full exporter and Godot runtime gate before replacement), then BOSS-02, WORLD-02 and ART-08. No new gameplay scope in this art milestone.

ART-07C.1: native SVG player candidate across all nine palettes and five gear masks; full source idle/walk and existing action/uppercut targets retargeted on the same rig. Optional client flag, default off. Next ART-07C.2: obtain full compatible upstream combat/mobility clips where available, run actual Godot import and visual two-client review, compare silhouettes and equipment, promote only on acceptance. BOSS-02 remains the next gameplay milestone, then WORLD-02 and ART-08. P0 Godot/PostgreSQL gates open.

ART-07C.2A: original Uppercut timeline and sampler integrated for Human native-player combo finisher; 17 samples including prep, 12 playable after confirmed final hit, 3 forms and 5 gear slots. Candidate default off. Next ART-07C.2B: prioritize compatible source cast/mobility clips (no sword-only clip masquerading as fists), actual Godot import and visual two-client acceptance, then BOSS-02. PostgreSQL gate remains open. Do not promote until engine checks pass.

ART-07C.2B casting slice: native Heal and Arcane Beam pose timelines for race 1/2 signatures, all three forms and five gear slots; original sampler, optional candidate, no gameplay changes. Mobility and charge-up source adoption and real visual/engine acceptance remain open; then BOSS-02, WORLD-02 and ART-08. Do not promote an unverified candidate.

ART-07C.2C: native charge release and stationary landing pose clips integrated in opt-in candidate, using pinned source act excerpts and existing rig. Source-compatible free-flight/jump clip not found; retain existing movement. Selected offline/server tests passed. Real Godot visual/runtime and PostgreSQL gates remain open. Next gameplay priority BOSS-02, then WORLD-02 and ART-08; do not promote unverified native player.

BOSS-02A: phase-2 committed radial sweep, same-room multi-victim damage, server-clock warning and existing native Hit Spark reuse implemented. Next BOSS-02B — contribution accounting (effective damage including companion, eligibility and one reward per encounter, bounded tracking, persistence failure handling, duplicate prevention), then BOSS-02C — further boss source model/skill/VFX selection and visual acceptance; then WORLD-02, ART-08, ART-09. Godot and PostgreSQL gates remain open. Do not enable experimental Native Player by default until real engine acceptance.

BOSS-02B: fixed proportional encounter pool with 24 effective HP minimum, living connected same-zone proximity, companion attribution, highest contribution loot, per-viewer contribution counter, batch SQL transaction and fail-closed no-retry policy. Selected Java and TCP tests passed; real PostgreSQL atomicity and Godot gates open. Next BOSS-02C — use licensed upstream model and additional compatible skills/FX, then WORLD-02 and ART-08. No persistent offline claim/party reward system in this slice.

### BOSS-02C.1 — boss phase art and source-derived Ground Slam
Existing stone sentinel geometry retained, with independent phase palette rows in `boss_phases.png`; `boss_ground_slam.png` bakes selected PixelFX Ground Slam wave functions (`frontCrescent`, `band`, source ring/front timing) using the existing offline renderer. See `third_party/pixelfx/NOTICE.md`. The 12 sampled frames are displayed over the existing 250 ms impact stage, not a new damage event. Exact warning radius, encounter phases, HP, loot, rewards and SQL unchanged. No new stone model or additional boss skill claimed. Evidence `docs/evidence/boss02c/`: 89 Java, 14 TCP, 41 asset PASS groups (39 exit-0 suites). Godot import gate and PostgreSQL gate remain NOT RUN. Next: review any compatible upstream guardian model and skill improvements, then WORLD-02; do not introduce a new model just to meet a milestone. Native Player remains default off.

### BOSS-02C.2 — fixed-origin sweep and debris presentation
Added `boss_slam_debris.png` (12 slots, 10 populated and 2 transparent fade-out), using the existing MIT PixelFX GRIT/DUST particle simulation with a deterministic project-specific spawn recipe. The previous wave and phase atlases remain byte-identical. The client tracks committed sweep origin and a receipt-relative deadline; repeated snapshots cannot rewind a stage timer, warning remains visible until authoritative stage change, and impact is not restarted by movement. Room change, defeat and disappearance clear state. A late join during impact uses the first available server position (not a historical authoritative impact coordinate). No server, SQL, balance or reward changes. Added isolated Godot smoke test but Godot executable is missing; visual and PostgreSQL acceptance remain open. Evidence: `docs/evidence/boss02c2/`. Next: source-compatible guardian/skill review, real Godot and PostgreSQL gates, then WORLD-02.


### BOSS-02C.3 — authoritative cast presentation
Boss snapshots append a monotonic per-encounter cast sequence, locked origin, stage/remaining time, skill kind (single target or radial sweep), confirmed impact position and facing. Phase-one strike now uses existing MIT PixelFX Hit Spark at the victim's actual contact position, with a directional warning; phase-two late joiners receive the committed server origin. Windup and recovery use stage-relative pose slots; an unseen intervening stage cannot reuse another cast's deadline. Older snapshots fall back to the sweep-only presentation. Existing attack rules, HP, damage, cooldown, rewards, PNGs, SQL and asset dependencies are unchanged. No new guardian model or third attack mechanic was added: the bundled licensed models are hero, walker, slime and frog, not compatible stone guardians. No new upstream source search or import was performed in this increment. Real Godot and PostgreSQL gates remain NOT RUN. Use matching client/server builds. Evidence: `docs/evidence/boss02c3/`. Next: BOSS-02C.4 real acceptance; WORLD-02 remains gated.


### BOSS-02C.4 — committed hit geometry and release gate
The radial sweep now evaluates distance and solid-terrain occlusion from the exact cast origin already sent to clients. A deterministic regression displaces the boss after windup, checks original victims and excludes a victim near the relocated sprite. The existing synthetic occlusion probe now exercises the production geometry helper directly. No changes to phase thresholds, damage, radius, cooldown, rewards, protocol, client, art or schema.
39 successful suites (35 Java, 3 TCP, 1 asset), 148 PASS groups; see `docs/evidence/boss02c4/`. Both real runtime gates were invoked but NOT RUN: missing Godot 4 and isolated PostgreSQL/JDBC. Run `python scripts/verify_boss_release.py --godot /path/to/godot --isolated-db` only after configuring `MMORPG_DB_URL`, `MMORPG_DB_USER`, `MMORPG_DB_PASSWORD`, and `MMORPG_JDBC_JAR` for a disposable database. The wrapper returns nonzero unless both automated gates pass. Manual two-client review of phase transition, directional strike, radial warning, dodge, late join and death cleanup still required. No new model or skill added. WORLD-02 remains gated.

BOSS-02C.5: prepare reproducible CI runtime gates and manual review matrix; both runtime jobs not yet executed. No new gameplay or world content. Next run real gates on the same SHA, resolve failures, review visuals, then WORLD-02A.

### BOSS-02C.6 / WORLD-02A preflight
Local release wrapper now includes the full PostgreSQL persistence test as a required third exit code; four mocked policy tests pass. Offline existing-world baseline: 12 map IDs, 24 room keys, three race routes and home checkpoint/privacy, Boss identity; four PASS groups. See docs/WORLD-02A-PREFLIGHT.md and docs/evidence/boss02c6/. No new maps, gameplay or migration. Real Godot, PostgreSQL and manual visuals remain NOT RUN. Freeze Boss changes unless actual gate failures require fixes; next action is real runtime acceptance, then implement the proposed first WORLD-02A slice.

### WORLD-02A development candidate
Three routes (12–14), unique geometry, provisional combat rooms, matching client mapping and additive migration 021. Existing assets and balance reused. Offline Java and TCP checks pass; real Boss and frontier runtime gates and manual visual review remain open. Candidate only, not a release; do not upgrade production DB. Next WORLD-02B only after review of actual runtime results. See docs/WORLD-02A-CANDIDATE.md.

### WORLD-02C.1 development candidate
Two sequential frontier chapters per race, authoritative role-specific kills, exact-stage commands, atomic character persistence, journal integration and migration 022. See docs/WORLD-02C-QUESTS.md. Next WORLD-02C.2 optional quests and dialogue depth; real Boss/world runtime and visual release gates remain open.

### WORLD-02D.1 — Authoritative world navigation
Read-only map guide: 12 public regions in three race routes, own private home and conditional shared expedition. Snapshot access/left/right gate projections and actual portal rules share the server route descriptor; no fast travel or DB discovery history. All existing map IDs and balance preserved. 42 Java suites, 1 assets suite, 2 TCP suites = 45 successful suites / 168 PASS groups. Godot smoke assertion added but engine unavailable; PostgreSQL still not accepted. Evidence `docs/evidence/world02d/`. Next WORLD-02D.2 neutral meeting area with safe-zone rules and then WORLD-02E multiplayer optimization; no production promotion yet.

### WORLD-02D.2 — Neutral hub
Map 15 / zone 1 shared safe meeting place, tutorial-gated left village portal, own-village return with original zone, NPC greeting, server combat guards and map guide. Session-only visit with durable village checkpoint; no SQL change. 43 Java + 1 assets + 3 TCP suites, 173 PASS groups; evidence `docs/evidence/world02d2/`. Runtime/visual acceptance remains open. Next WORLD-02D.3 progression balance and then WORLD-02E multiplayer optimization.

### WORLD-02E.1 — Multiplayer snapshot & queue
One-broadcast scoped public room serialization, owner-only private views, bounded coalescing snapshots with reliable FIFO. 49 suites / 182 PASS groups including 64 concurrent guest sockets and zone isolation. Evidence `docs/evidence/world02e1/`. Next WORLD-02E.2 longer combat load/backpressure and performance instrumentation; real Godot/PostgreSQL gates remain open. No production promotion.

### WORLD-02E.2 — Combat load and instrumentation
Bounded elevated route search equivalent to exhaustive search across 198,690 cases; optional fixed-memory loop diagnostics; 64 guest sockets split across two combat zones, phase-two sweep hits 32 and ten eligible contributors share exact reward pools. 50 suites / 183 PASS groups; see `docs/WORLD-02E2-COMBAT-LOAD.md`. Next WORLD-02E.3 long-duration soak, backpressure, resume and deadline measurements. Godot/PostgreSQL and visual acceptance remain open.

### ART-08A — Frontier scenery reuse (candidate)
Source screening and six derived scenery layers for maps 12–14, map-specific prop composition and existing MIT butterfly reuse. 47 offline art PASS groups + 13 Java PASS groups. External CC0 pack verified at source page, archive not downloaded. Actual Godot/PostgreSQL and visual gates open. See `docs/ART-08A-FRONTIER-SCENERY.md`. Next ART-08B terrain, vegetation and distinct map art.

### ART-08D — Neutral hub architecture (candidate)
Map 15 visual identity: 3 original/derived textures, 3 cultural pavilions, central arch, decorative stall and paved ground. No gameplay, DB or collision changes. ART-08A–D cover all 16 maps at prototype level. 77 local offline/Java PASS groups; Godot not available. See `docs/ART-08D-NEUTRAL-HUB.md`. Next ART-08E environmental lighting and animation, then ART-08F rendering optimization; runtime and visual gates still open.

### ART-08E — Environmental lighting and VFX (candidate)
Four profiles across 16 maps, bounded background radial glows and ambient motes, three local quality levels, existing licensed butterflies behind actors. 63 offline art PASS groups across six suites. Godot gate NOT RUN. See `docs/ART-08E-ENVIRONMENT.md`. Next ART-08F rendering optimization; real runtime and visual gates remain open.

### ART-09A — Regional hero silhouettes (candidate)
Three distinct race motifs across nine race/form combinations; four new paired body/gear atlases reuse existing rig and pinned PixelFX uppercut contact/recovery samples. Legacy option retained, native SVG experiment unchanged. 72 offline PASS groups across eight suites. Godot NOT RUN, no gameplay or schema changes. See `docs/ART-09A-REGIONAL-HERO.md`. Next ART-09B locomotion, air and combat animation.

### ART-09B — Regional animation (candidate)
Eight new paired atlases; 501 body cells / 2505 gear cells. Regional locomotion, snapshot-gated landing/release, confirmed cast/finisher use bundled source pose data and preserve original server gameplay. 78 offline PASS groups across nine suites. Godot NOT RUN. See `docs/ART-09B-REGIONAL-ANIMATION.md`. Next ART-09C monster and Boss art.

### ART-09C — Regional monsters and boss (candidate)
276 pose cells across two retouched atlases; twelve frontier role variants, nine existing regional rows, two Boss phases. Existing attack timing, warning geometry and collision unchanged. 83 PASS groups in ten offline suites. Godot NOT RUN. See `docs/ART-09C-REGIONAL-MONSTERS.md`. Next ART-09D skill VFX.

### ART-09D — Regional skill VFX (candidate)
Nine derived atlases / 184 source cells, bounded regional halos, legacy fallback and player/companion-only selection; Boss warnings unchanged. 86 PASS groups across 11 offline suites; Godot NOT RUN. See `docs/ART-09D-SKILL-VFX.md`. Next ART-09E transformation and fusion.

### ART-09F — Combat feedback (candidate)
Bounded local-only contact shake and snapshot-derived HP loss, outlined damage labels, independent persisted toggle. No server or asset edits; no hit-stop, critical inference, new death animation or audio. 94 offline PASS lines across 13 suites. Godot gate NOT RUN. See `docs/ART-09F-COMBAT-FEEDBACK.md`. Next complete remaining feedback and ART-09G visual consistency; runtime acceptance remains open.

### ART-09F.3 — Local hit-stop and combat audio (candidate)
45 ms local finisher pose hold, seven original synthesized SFX, independent saved sound/hold controls, no server or gameplay changes. 103 offline PASS lines across 15 suites. Godot runtime NOT RUN; separate boss cues, charge cue, music and listening/visual acceptance outstanding. See `docs/ART-09F3-COMBAT-PRESENTATION.md`. Next ART-09G visual consistency.

### ART-09G.1 — HUD and world caption consistency (candidate)
Bounded HUD rows, map text clipping, form-aware portrait and shared world captions. No server, asset or schema changes. Next: ART-09G.2 skill/inventory icon consistency and small-screen layout review; Godot visual acceptance remains open. See `docs/ART-09G-VISUAL-CONSISTENCY.md`.

### ART-09G.2 — Action and inventory interface (candidate)
Eight derived icons, unchanged action coordinates, authoritative cooldown labels, separated quality/selection and quantity display, mutually exclusive forge/storage controls. 113 offline PASS lines across 17 suites; runtime acceptance remains open. Next ART-09G.3 final art polish. See `docs/ART-09G2-ACTION-INTERFACE.md`.

CONTENT-02C: charged single-target Xuyên linh and three-hit Tinh liên kích implemented with durable learning/cooldowns, server-owned cast state and existing reward path. Next CONTENT-02D: bounded summon and HP-cost buff, then CONTENT-03 character stat framework. Art/UI upgrades deferred until core gameplay foundation is complete.

CONTENT-02D: temporary HP-cost buff and bounded locked-target summon implemented. 15 workbook mechanisms equivalent, 3 partial. Next CONTENT-03 durable training and resource caps; art/UI deferred.

CONTENT-03A: bounded durable HP/KI/defense training, race growth and resource cap integration implemented. Next CONTENT-03B: secondary stats and growth/economy balancing. Art/UI deferred.

## Checkpoint CONTENT-03B
- Secondary stat: opt-in critical training (cap 10), 1/1/2 percentage points per rank by race, direct basic/bolt only. Rank zero preserves all baseline damage. No random damage spread, evasion, new equipment or EXP system yet. All source numbers are original trial balance except the workbook-inspired 1.5 multiplier; not official NRO data.
- Next CONTENT-04A: expand durable equipment catalog, progression requirements and bonus calculation, keeping existing UUID ownership and economy constraints. Revisit growth curve once larger world and rewards are available. No cosmetic/UI redesign before gameplay core. Godot and PostgreSQL gates still open.

## Checkpoint CONTENT-04A
16 additional equipment types across two new tiers, server-enforced slot/race/power eligibility, existing UUID persistence and minimal merchant paging. Next CONTENT-04B: equipment secondary stats and quality, then 04C upgrade/set effects. No cosmetic expansion. PostgreSQL/Godot acceptance pending.

## Checkpoint CONTENT-04B.1
Secondary resource/critical attributes on existing tier II/III gear, quality modifiers, server cap and durable restore validation. Next 04B.2 glove tiers, gated PvE loot and further affix diversity, then 04C refinement/set effects. Gameplay first, no cosmetic redesign. PostgreSQL/Godot pending.

## Checkpoint CONTENT-04B.2
Advanced glove tiers and additive gated PvE equipment drops implemented. Next 04C refinement and equipment set effects; armor penetration remains backlog. Gameplay first, no visual expansion. PostgreSQL/Godot acceptance pending.

## Checkpoint CONTENT-04C.1
Tier-specific refinement caps +3/+6/+9, trial costs, protected failure and single-use request tickets implemented. Next 04C.2 set bonuses and balance; later CONTENT-05 world expansion. No art changes. PostgreSQL and Godot gates open.

### CONTENT-06A — Species tactics
Implemented 12 deep species profiles: passive retaliation, extended ranged strikes, distinct hunter/guardian leash, elite low-HP enrage with committed attack stats. Next CONTENT-06B: special effects and targeted material loot; then CONTENT-07 boss and dungeon progression. No new art, Godot/PostgreSQL acceptance pending.

### CONTENT-06B.1 — Status effects and control resistance
Implemented bounded nonstacking slow, immediate KI drain and shorter stun durations on deep species; old zones/Boss unchanged. Next 06B.2: species material catalog, real drops and durable ownership, then Boss and dungeon progression. Gameplay first; no art or new material IDs in 06B.1. Godot and PostgreSQL acceptance pending.

### CONTENT-06B.2 — Deep materials
12 material IDs, owned drops, two bounded recipes per race and persistent material stacks implemented. Next CONTENT-07A boss progression and encounter-specific reward foundations. Art/UI remain deferred. Godot/PostgreSQL acceptance pending; crafting economy requires wider playtesting.

### CONTENT-07A — Deep world bosses
Three additional bosses, nine additional phases, per-encounter contribution thresholds and fixed payout pools, existing owned loot integration, legacy expedition isolated. Next CONTENT-07B party/instance lifecycle, followed by additional mechanics and exclusive rewards. Art and UI overhaul deferred; Godot/PostgreSQL acceptance still open.

### CONTENT-07B.1 — Party foundation
Session-only four-member parties, scoped expiring invitations, leader transfer/kick, disconnect cleanup and minimal client panel. Next 07B.2 private instance identity and lifecycle, then waves and contribution rewards. No new art. Godot runtime acceptance pending; no PostgreSQL schema changes.

### CONTENT-07B.2 — Private room lifecycle
Implemented session-only 2–4 member cross-race training instances, independent room identity, 180s lifetime, no-reward three-mob test encounter, voluntary exit, disconnect/death/timeout cleanup. Durable checkpoint remains home village. Next 07B.3 multi-wave encounter and bounded contribution rewards. Godot/PostgreSQL runtime acceptance pending.

### CONTENT-07B.3 — Wave progression and final boss (development candidate)
Three server-driven waves, independent instance-specific boss profile, effective damage contributions, deterministic shared currency pool, bounded stone rewards, one-time payout, and client wave status. Java and guest TCP evidence in `docs/evidence/content07b3/`. PostgreSQL batch commit and Godot runtime remain unverified. Next: CONTENT-07B.4, difficulty options and exclusive dungeon loot; then CONTENT-08 companion depth. No new public map, sprite or database migration in this increment.

### CONTENT-07B.4A — Difficulty and guaranteed gear source (development candidate)
Normal remains compatible. Hard instance requires all members power 240, uses 240s, 1152 total HP, stronger three-phase boss, 120 damage minimum, increased fixed pools and one rare racial tier-III gear award for leading eligible contributor if space. No new item IDs or migration. Next 07B.4B exclusive item identities and repeat-entry/economy gates; then CONTENT-08. Godot/PostgreSQL runtime acceptance pending.

### CONTENT-07B.4B — Daily payout allowance and bound seal (development candidate)
Implemented shared three-reward daily allowance, bound hard-mode token ID 40 and controlled forge-stone exchange. Next CONTENT-08A companion progression and role-specific behavior. Support contribution scoring, account-wide abuse monitoring, additional dungeon maps/unique gear and production economy tuning remain future work; no art overhaul. Java/Normal TCP/exchange checks passed; Hard TCP incomplete, PostgreSQL/Godot acceptance pending.

### CONTENT-08A — Companion progression (development candidate)
Extended companion progression from level 5 to 10 with increasing XP thresholds, weighted last-hit XP, higher resource caps after level 5 and dynamic home recovery. Legacy levels/gear and owner kill rewards remain compatible. Exact persisted caps in migration 036; historical migration 017 guarded. Next 08B: race-specific skills, equipment progression and defensive AI. Godot and PostgreSQL runtime acceptance pending; prior Hard-dungeon TCP gate remains open.

### CONTENT-08B.1 — companion racial signatures and guard stance
Implemented: three innate level-6 skills, owner-threat target filtering, deterministic nearest selection, guard auto-cast/fallback, snapshot and basic client controls. Evidence: `docs/evidence/content08b1/`. Next 08B.2: companion gear tiers and mastery; then 09 transformations/fusion. Pending previous hard-dungeon TCP regression, live PostgreSQL and Godot runtime gates. All new balance numbers are provisional; race remains inherited from owner, not separately recruitable.

### CONTENT-08B.2 — Companion equipment and racial aptitude (development candidate)
Implemented two existing bound slots through rank +6, level prerequisites, stone costs, and deterministic racial aptitude at level 8. Generated `docs/reference/live_inventory/companion_gear.tsv`. Java and guest TCP tests passed; Godot, PostgreSQL and outstanding hard-dungeon TCP acceptance remain pending. Next: CONTENT-09A, audit transformation and fusion then expand progression; keep art deferred.

### CONTENT-09A — racial awakening (development candidate)
Implemented explicit tier-two forms with racial KI, attack, defense, duration and cooldown. Legacy tier-one form and fusion unchanged; cooldown and KI remain durable, active form is transient. Java and guest TCP gates passed. Godot, PostgreSQL and prior hard-dungeon regression still pending. Next: CONTENT-09B, advanced companion fusion; then CONTENT-10 story/quests. Art remains deferred.

### CONTENT-09B — advanced fusion (development candidate)
Implemented tier II racial fusion with bounded inherited worn gear, level and aptitude bonuses, both KI costs, shared cooldown and defense mitigation. Legacy fusion remains compatible. Java/guest TCP gates passed; Godot, PostgreSQL and outstanding hard dungeon TCP acceptance remain pending. CONTENT-09B2 adds one exclusive technique per racial tier-II activation, orb mastery scaling and authoritative target/KI gates. Next CONTENT-10A story/quest progression after outstanding runtime gates.

### CONTENT-10A — racial campaign (development candidate)
Seven ordered chapters for each race, old milestone catch-up, new deep guardian/elite hunt, companion preparation checkpoint, capped one-time rewards, journal page, snapshot and migration 038. Java 78/78 and three guest TCP milestone/replay/resume cases passed. Next CONTENT-10B: verify real network hunt and durable restart; extend multi-objective story, boss/dungeon connections and reward tuning without replacing existing progression. Godot/PostgreSQL and previous outstanding regression gates remain open. See `docs/CONTENT-10A-STORY.md`.

### CONTENT-10B — post-campaign quest depth (development candidate)
Four ordered stages per race: material delivery, real stone crafting, eligible dungeon payout, hub report. Migration 039, 12 gold / 6 potential once. Java 79/79 and 9 TCP fixture groups (including live ATTACK hunt credit). Next CONTENT-10B2: deeper equipment and fresh boss objectives, network dungeon payout, real PostgreSQL and Godot gates; retain existing release blockers. See `docs/CONTENT-10B-STORY-TRIALS.md`.

### CONTENT-10B2 — expedition mastery (development candidate)
Three additional stages per race: fresh worn equipment refinement +2 or above, eligible fresh contribution to the racial deep boss, final hub report. Migration 040 preserves stages 0–4, 8 gold/4 potential once. Java 80/80; TCP forge, live boss, normal dungeon and prior expedition gates passed. PostgreSQL/Godot and prior hard dungeon/basic fusion TCP acceptance remain open. Next: close runtime release gates and deepen existing side/daily quests; defer art expansion. See `docs/CONTENT-10B2-STORY-MASTERY.md`.

### CONTENT-10C — Field contracts (development candidate)
Four daily contract choices, one reward per Vietnam day, migration 041. Java 81/81, TCP gather/craft 6/6. TCP hunt/companion, Godot/PostgreSQL pending.

### CONTENT-10D — Achievements (development candidate)
18 achievements, seven bounded event counters, five fame ranks, cosmetic titles, migration 042, journal and public title projection. Java 82/82, TCP three racial fixture groups. Next CONTENT-10E: close outstanding runtime gates, including real hunt/companion TCP, DB restart, Godot and load/economy regression. No art expansion or new power bonuses. See `docs/CONTENT-10D-ACHIEVEMENTS.md`.

### CONTENT-10E — progression acceptance (partial)
Local Java regression 82/82; TCP field combat 6/6, basic fusion natural expiry, Hard dungeon and 64-socket load gates closed locally. Production gameplay unchanged. New repeatable CI gates for PostgreSQL progression restart and Godot journal smoke; both blocked locally by missing runtime. Full release remains gated on real DB/Godot, end-to-end playthrough and economy/soak checks. See `docs/CONTENT-10E-ACCEPTANCE.md`. Next priority: close those gates, not additional features or art.

### CONTENT-10E2 — acceptance and economy boundaries (partial)
Acceptance-only: add 30-day deterministic economy ledger, extend unseeded tutorial to campaign/companion, add 90-second guest reconnect soak to CI. No new content or art. See `docs/CONTENT-10E2-ACCEPTANCE.md` and local evidence. Continue real Godot/PostgreSQL gates and remaining fresh playthrough before new content.


### CONTENT-10E3 — Server capacity hardening (candidate)
Bounded admission, absolute login deadline, stale broadcast catch-up suppression and immutable price serialization cache. Default 64; experimental 128 local guest. 84 Java classes / 245 PASS lines; default 64 admission/movement, 64 combat and experimental 128 guest capacity passed. PostgreSQL/Godot, long 128 soak, DB-backed concurrency and broadcast latency spikes remain open. No gameplay, migration or art changes. See `docs/CONTENT-10E3-STABILITY.md`.

### CONTENT-10E4 — Snapshot projection and crowded-room stability (candidate)
Bounded achievement projection cache, immutable geometry serialization, shared room drop and mob projections with recipient-specific Boss credit. Same full snapshot wire format. Java 85/85; nine parsed snapshots matched 10E3. Experimental 128-player reconnect/slow-reader soak passed locally for 90.28s (10,789 PONG); 64-player Boss regression passed. CI gate added but not executed remotely. Default 64 remains unchanged. See `docs/CONTENT-10E4-STABILITY.md` and evidence. Next 10E5: real PostgreSQL bounded failure and transaction testing; no new gameplay or art.

### CONTENT-10E6.2 — Five-minute mixed-load checkpoint (partial)
Per-connection TCP setup exception containment, per-peer snapshot liveness, latency distribution and GC evidence. 89/89 Java classes; 128 local Guest TCP sessions for 300.19s, 71,168 PONG, exact balances. Functional gate passed; one broadcast above 100ms. Limited actual combat, not DB-backed. Keep 64 default. Next 10E7 process/database fault recovery; 10E8 production readiness includes 30-minute mixed and sustained combat, PostgreSQL, Godot and target-hardware SLO. See `docs/CONTENT-10E62-STABILITY.md`.

### CONTENT-10E7.2 — Watchdog and operational recovery (candidate)
Optional POSIX watchdog and simulation heartbeat, bounded restarts and graceful-stop grace, local backup/restore runbook. Real DB outage and restore, Godot, 30-minute load, target-hardware SLO and production deployment remain gated. Default 64 unchanged. See `docs/CONTENT-10E72-RECOVERY.md`.

### CONTENT-10E9 — Final Stability Acceptance (candidate, blocked)
Scope frozen. Socket rejection close fault contained; strict operational evidence gate rejects insufficient duration and out-of-budget timing. Local 128-Guest short combat functional PASS, timing gate FAIL. Next 10E9.1: resolve timing peaks, run both 30-minute gates, PostgreSQL and Godot on target environment. No gameplay expansion or capacity increase.

### CONTENT-10E9.3 — Endurance acceptance (partial)
Strict gate now requires complete scheduler timing evidence including the final partial window. Both short 128-Guest workloads passed on this candidate (60 s mixed, 15 s combat). Manual 30-minute matrix covers 64 and 128 guests separately. Real PostgreSQL, Godot, remote CI, 30-minute tests and target deployment remain open. See `docs/CONTENT-10E93-ENDURANCE.md`. Scope remains frozen.

### ART-10A — Racial form refinement
Local development candidate on Final Stability RC2. 669 regenerated body cells, 3345 gear cells, 669 silhouette comparisons; original geometry on retained source-derived rig. No server or runtime code changes. Next ART-10B companions and tier-specific identity, then monsters/Boss, equipment, world and VFX. Godot and production gates remain open.

### ART-10B — Companion growth
Three races and three growth stages; 108 body and 216 gear cells, optional cosmetic snapshot field. Local Java and companion TCP passed in ART-10B. Godot not verified.

### ART-10C — Deep region bestiary
Twelve dedicated species rows and 144 pose cells; deep maps no longer reuse frontier visual identities. Offline assets and fallback checks pass. No server/gameplay changes. Runtime gate remains open. Next ART-10D Boss art, then equipment/world/VFX/interface/audio and art acceptance.

### ART-10D — Boss masterwork
Five named boss variants upgraded across three phases (180 cells), legacy expedition fallback retained. Offline acceptance passed; runtime and production acceptance open. Next ART-10E: equipment, items, cosmetic identity.

### ART-10E — Item masterwork (icon layer)
39 stable item IDs, 89 populated atlas cells, cached ID/quality lookup for shop, equipment slots, bag/warehouse and field drops. Eight offline suites passed. Server, DB and old assets unchanged. Runtime acceptance open. Next ART-10E2 wearable tier/refinement identity and cosmetics, then ART-10F maps. See `docs/ART-10E-ITEM-MASTERWORK.md`.

### ART-10F — Deep region environment
Three dedicated three-layer parallax profiles; all legacy assets and authoritative terrain unchanged. Eight offline suites pass; Godot runtime unverified. Continue ART-10F2 for other maps, then combat VFX/interface/audio/art acceptance.
