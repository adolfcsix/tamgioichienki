# Giao thức local

> Các đoạn trước checkpoint mới mô tả lịch sử Foundation/P0 cũ; trạng thái hiện hành nằm ở checkpoint Combat Fields cuối tài liệu và SESSION-STATE.md.
TCP UTF-8, mỗi thông điệp kết thúc LF. Cổng 19190. Không phải giao thức của Ngọc Rồng Online. Tất cả vị trí, HP/KI, phần thưởng do server quyết định.

Client gửi: `HELLO|name|race` (0–2), `INPUT|dx|dy` (-1..1, dy -1 là bay), `ATTACK|mobId|skill` (0 thường, 1 chưởng), `QUEST`, `BEAN`, `PORTAL`, `ZONE|zone` (1–2), `PING`. Tối đa 40 lệnh/giây, 256 byte/dòng; số nhân vật đang chơi mặc định giới hạn 64 (cấu hình local `mmorpg.maxPlayers` 1–128; 128 thử nghiệm). Socket chưa đăng nhập có hạn tuyệt đối 15 giây, giới hạn chờ bằng giới hạn nhân vật, tổng socket không vượt giới hạn nhân vật + 16. Không gửi số vàng, sát thương hoặc tọa độ tuyệt đối từ client.

Server gửi: `WELCOME|id`, `S|{json}`, `E|eventCode`, `HIT|mobId|damage`. Snapshot chứa id/map/zone/hp/ki/beans/power/potential/gold/quest/kills, `players` (mỗi phần tử [id,name,race,x,y,dx,hp]), `mobs` ([id,x,hp]). Quest: 0 chưa nhận, 1 đang làm, 2 đủ 3 quái, 3 đã nhận thưởng.

Tốc độ và tầm đánh chỉ là giá trị thiết kế thử nghiệm. Không auth/TLS/persistence, không dùng cho production. TCP blocking writer tách khỏi simulation bằng queue giới hạn; vượt giới hạn sẽ ngắt kết nối. Mỗi khu có trạng thái quái riêng.

## Mở rộng P0 (tương thích HELLO cũ)
- `HELLO2|name|race`: tạo phiên có khả năng resume, trả WELCOME và SESSION.
- `SESSION|token`: 32 byte ngẫu nhiên mã hóa base64url, không lưu ra disk.
- `RESUME|token`: chỉ token của phiên đang treo, chưa hết TTL 60s; trả WELCOME cùng id và SESSION token mới; token cũ bị hủy. Lỗi `E|RESUME_INVALID` cho token không hợp lệ/hết hạn. `E|RESUME_PENDING` khi token đúng nhưng phiên cũ vẫn hoạt động; không chiếm phiên, không hủy token, client có thể thử lại sau khi EOF được xử lý. Không thể chiếm tên trong phiên treo bằng HELLO mới. Tối đa 2 lần giới hạn nhân vật (128 mặc định) phiên treo; vượt cap thì không giữ phiên mới rớt. Token chỉ dùng local, chưa auth thật.
- `LOGOUT`: hủy token, đóng phiên; `PING` trả `PONG`.
- `JUMP`: chỉ khi đang trên mặt đất và không bay, vận tốc -13 px/tick, gia tốc +2; không tiêu KI. Không nhận tọa độ từ client. NPC/cổng kiểm tra cả trục Y.
- `FX|actorId|mobId|skill|damage|actorX|actorY|mobX`: gửi cho tất cả phiên cùng map/zone sau đòn hợp lệ; server đã trừ HP/KI. Client trình bày tư thế, bolt, hit, chữ sát thương. `HIT` cũ vẫn gửi attacker để tương thích. Không gửi FX từ client.

## Đợt P0 account/progression
- `REGISTER|username|password|race` (0..2), `LOGIN|username|password`: chỉ khi `MMORPG_DB_URL` cấu hình và chưa đăng nhập. Tên 3–16 ASCII; password 12–64 ASCII in được trừ khoảng trắng và |. Thành công WELCOME + SESSION + snapshot. `AUTH_REQUIRED` nếu HELLO trong DB mode; `DB_DISABLED` nếu REGISTER/LOGIN trong guest; `AUTH_FORMAT`, `AUTH_FAILED`, `AUTH_BUSY`, `ALREADY_LOGGED_IN`, `DB_ERROR`, `NAME_TAKEN`, `SERVER_FULL`. Một account đang chơi không login trùng; login đúng thay thế phiên treo. Token vẫn RAM. Không gửi password qua Internet.
- `TRAIN|ATTACK`: cost = 10+5×level, cap 20, server trừ tiềm năng và cộng level, `TRAIN_OK`/`TRAIN_LOW`/`TRAIN_MAX`. Snapshot có thêm `attackLevel` (giữ trường cũ). Damage base + 2×level. DB mode ghi trước khi gửi acknowledgement.
- Persistence: lưu progress theo các thao tác và disconnect; position/HP/KI giữa các save có thể mất khi crash. Không có TLS, chỉ loopback.

## Signature Skills
- `ATTACK|mobId|2`: dùng chiêu riêng theo race server. `BAD_SKILL` nếu id không thuộc 0..2, `OUT_OF_RANGE` nếu xa, `SKILL_COOLDOWN`/`SKILL_LOW_KI` khi bị chặn; không tiêu KI khi từ chối. Target phải sống và cùng room. Chưởng và chiêu riêng chia sẻ cooldown, đánh thường giữ global 600ms. Snapshot thêm `skillName` (UTF-8), `skillCost` (int), `skillReadyMs` (ms còn lại của cooldown chung); các trường cũ không đổi.
- Skill 2 phát `FX|actorId|mobId|2|damage|actorX|actorY|mobX|race|healedHP`, chỉ cùng room, sau persistence thành công nếu DB mode. `healedHP` là lượng HP hồi thật, 0 nếu không hồi. Skill 0/1 giữ 8 trường. Client cũ bỏ qua FX mới nhưng vẫn đọc snapshot; không phải client production đồng thời nhiều phiên bản. Reconnect token giữ cooldown trong RAM; login mới/restart chưa giữ cooldown.

## World & Interface — additive snapshot
`platforms`: array of [left,right,top] integers in pixels; bounds inclusive for server landing. Present on every snapshot, per map; absent on older server means flat world on new client. Server validates grounding for JUMP, including raised platforms, and downward movement; unchanged INPUT|dx|dy (positive dy drops through). Existing clients ignore new JSON property but cannot render platforms, so use matched bundle. No command or FX format change. Position y remains server authoritative, reset to ground on suspend/DB load as before.

## Combat Fields / AI (additive)
`mobs` snapshot phần tử `[id,x,hp,state,face]`: ba trường đầu không đổi, state 0=PATROL, 1=CHASE, 2=WINDUP, 3=RETURN, 4=DEAD; face -1 trái, +1 phải. Client có thể dùng ba trường đầu như trước. `WINDUP` là trạng thái báo trước, không phải lệnh gây sát thương. Server kiểm tra target còn cùng map/zone, còn sống và trong tầm tại lúc kết thúc windup. Không có command AI từ client. Mọi trạng thái trong từng khu độc lập; chết/hồi sinh reset theo server. Khi resume phiên RAM trên nền cao ổn định, y giữ nguyên; đang giữa không trung vẫn reset về ground. DB chỉ lưu x như trước. Client nội suy vị trí hiển thị, không dùng nội suy để quyết định damage. FX giữ nguyên format cũ.

## Solid Terrain & Monster Motion (additive)
`solids`: array `[left,right,top,bottom]` integer pixels, source WorldTerrain. `platforms` giữ format cũ. `mobs`: `[id,x,hp,state,face,pose]`, pose 0 walk/patrol/chase, 1 windup, 2 strike, 3 hurt, 4 defeat, 5 hidden. Server xác nhận đòn trước pose strike, hurt/defeat chỉ khi damage hợp lệ; pose không điều khiển damage. Khi chết, pose 4 tối đa 500ms, sau đó 5; hồi sinh về 0. Không thêm command hay sửa format FX. Không dùng client cũ cho nghiệm thu visual.

## Skill Progression (additive)
`TRAIN_SKILL` (no arguments): server requires own village, <=70 px from mentor on both axes and quest >=1; learns signature rank 1 free, later raises by one if power >=20×rank and potential >=15×rank, cap 5. Events: `SKILL_LEARNED`, `SKILL_UPGRADED`, `SKILL_QUEST_REQUIRED`, `SKILL_POWER_LOW`, `SKILL_MAX`, `TRAIN_LOW`, `NEAR_NPC`. `ATTACK|mobId|2` before learning returns `SKILL_LOCKED` and spends nothing. Snapshot adds `signatureRank`, `signatureMaxRank`, `signatureDamage` (includes attack training), `signatureHeal`, `signatureTrainCost`, `signaturePowerRequired`; existing skillCost now reflects rank; shared skillReadyMs still valid. Same bundle required. At rank 0, damage/KI fields show preview of rank 1. No new FX fields.

## Inventory and equipment (additive)
- `inventory`: [[1,beanCount],[2,unequippedGloveCount]]. `beans` remains compatibility field and canonical server count. `gloveEquipped` boolean; `equipmentBonus` integer (0 or 4), included in `signatureDamage`. `drops`: [[dropId,itemId,ownerPlayerId,x,y], ...] scoped to current map/zone, max 32. Expiry is server-only; snapshots remove expired or consumed drops. Drop IDs unique within process; not persistent item instance IDs.
- `PICKUP|dropId`: same room, owner, alive, distance <=48, unexpired and capacity checks, remove only after persistence success. `E|ITEM_PICKED`, `DROP_MISSING`, `DROP_OWNER`, `DROP_FAR`, `BAG_FULL`.
- `EQUIP|2` / `UNEQUIP|2`: transfer one glove between inventory and equipped slot; `E|EQUIP_OK`, `UNEQUIP_OK`, `EQUIP_UNAVAILABLE`, `BAG_FULL`. Invalid item ignored, malformed number follows BAD_NUMBER. Client cannot submit counts, bonuses or damage. Old BEAN/ATTACK commands unchanged. Use matched client/server bundle.

## HOME-01 protocol addition (backward-compatible snapshot)
Client → server `TREE_HARVEST` (no arguments), `TREE_UPGRADE` (no arguments). Only while alive and within 65px of (120,280) on race*2 map. No client-supplied amount/price/timestamp/owner. Server `S` includes `tree:{level,stock,capacity,nextMs,cost,near}`; nextMs=0 when full; cost=0 at max. Snapshot contains only requesting player's tree. `E|TREE_HARVESTED`, `E|TREE_UPGRADED`, `E|TREE_EMPTY`, `E|TREE_GOLD_LOW`, `E|TREE_MAX`, `E|TREE_FAR`, existing `E|BAG_FULL`. Harvest transfers min(stock,99-beans), upgrade charges server cost. Repeated request cannot duplicate stock. Existing commands unchanged.

## EQUIP-02 additive
`gear`: array `[uuid-string,type-int,worn-bool]`, private to requester, max 12. New catalogue types 3 shirt, 4 trousers, 5 shoes, 6 radar. `WEAR|uuid` and `REMOVE_GEAR|uuid` operate only on owned entries, one worn per type, alive only; `EQUIP_OK`, `UNEQUIP_OK`, `EQUIP_UNAVAILABLE`. `defense` int 0..4, `equipmentBonus` now 0..6, includes radar and legacy glove. `inventory` and `gloveEquipped` retained for old stacks. `PICKUP` accepts new catalogue types with cap; drop protocol unchanged. Use paired client/server, old atlas cannot render new drop IDs.

## Gear disposal / quest continuation (additive)
`SELL_GEAR|<uuid>`: own unworn gear, own village mentor <=70 px, price from catalogue, removes exactly one UUID, adds gold. `DISCARD_GEAR|<uuid>`: own unworn gear, no gold, any location while alive. `GEAR_SOLD`, `GEAR_DISCARDED`, `GEAR_DISPOSE_UNAVAILABLE`, `NEAR_NPC`, `REWARD_LIMIT`. Both commands reject repeated/foreign/worn UUIDs; client confirmation is a UI guard, not a server nonce. Snapshot appends `gearSalePrices` (index by item type), `merchantNear`, `questGearReady`. `QUEST` preserves 0–3; 3→4 requires learned signature and tree>=2, returns QUEST_TRAINING_REWARDED (15 gold,10 TN) or QUEST_TRAINING_REQUIRED; 4→5 requires worn item, QUEST_GEAR_REWARDED (20 gold,15 TN) or QUEST_GEAR_REQUIRED; stage 5 QUEST_DONE. Existing client/server should run same bundle.

## HOME-02 additive protocol
- `HOME` (no args): alive character within 65 world px of (120,280) in own village or own private home toggles; server chooses map 6+race, retains public zone and original x, resets movement. `E|HOME_ENTERED`, `E|HOME_EXITED`, `E|HOME_FAR`.
- Private `ZONE` → `E|HOME_PRIVATE`; `PORTAL` → `E|HOME_USE_DOOR`; `QUEST`/mentor remain range rejected; `PICKUP` → `E|DROP_MISSING`. Tree commands work near tree in own home or village. Snapshot `privateHome` and `homeDoorNear` booleans. Private snapshot `players` contains self only, `mobs`, `drops`, `platforms`, `solids` empty. Map IDs 6–8 are transient; use matching client and server in bundle.
- `RESUME` within existing window retains private state; full login restores original public map/x/zone. Journal reads quest/kills/signatureRank/tree/questGearReady and sends existing `QUEST`; server remains authoritative.

## ITEM-05 warehouse
`STORE|<uuid>` / `WITHDRAW|<uuid>` moves one existing unworn gear item; `STORE|<type>|<quantity>` / `WITHDRAW|<type>|<quantity>` moves a positive integer stack (type 1 bean, 2 unequipped glove). `E|WAREHOUSE_FAR` outside living owner's private door range; `E|WAREHOUSE_UNAVAILABLE` invalid quantity/ID, worn, cap or missing item; `E|WAREHOUSE_STORED` / `E|WAREHOUSE_WITHDRAWN` after successful persist. Private snapshot fields `warehouseNear` boolean and `warehouse` object `{beans,gloves,gear}`; same UUID array representation as gear. No direct use of stored items, no foreign ID or trading. Commands with repeated valid stack amounts are separate operations, bounded by source and destination; UUID replay rejected when no longer in source. Transport remains TCP.

## SHOP-01 (additive)
- `BUY|itemId|qty`: IDs 1–6; stack quantity 1–99 (subject to actual bag caps); UUID gear qty exactly 1. `SELL_STACK|itemId|qty`: IDs 1–2, quantity 1–99, never sells worn glove. `SELL_GEAR|uuid` unchanged except now accepted near either mentor or merchant. `QUEST` and `TRAIN_SKILL` still require mentor.
- Events: SHOP_BOUGHT, SHOP_SOLD, SHOP_FAR, SHOP_INVALID, SHOP_GOLD_LOW, SHOP_STOCK_LOW, BAG_FULL, REWARD_LIMIT, BAD_NUMBER. Success follows save. Client never sends price.
- `S` adds `mentorNear`, `shopNear`, `shopBuyPrices`, `shopSellPrices` (index=item ID; 0 reserved). `merchantNear` is true near either seller. The NPC panel uses these booleans and does not mutate state until server command succeeds.

## ITEM-06 extension (supersedes earlier glove-stack descriptions)
Private snapshot `gloveItems` contains `[uuid-string,2,worn-bool]` for every carried and equipped glove; `warehouse.gloveItems` same format with worn=false. Existing `gear` arrays remain types 3–6, and old `inventory[1][1]`, `gloveEquipped`, `warehouse.gloves` are derived compatibility projections. `WEAR|uuid`, `REMOVE_GEAR|uuid`, `STORE|uuid`, `WITHDRAW|uuid`, `SELL_GEAR|uuid`, `DISCARD_GEAR|uuid` accept glove UUIDs as well as other gear and retain existing guards/events. Exact glove sale price 5, `gearSalePrices[2]=5`. `EQUIP|2` selects first unworn glove, `UNEQUIP|2` removes currently worn glove if bag has space. `BUY|2|qty` creates qty UUIDs; `SELL_STACK|2|qty`, `STORE|2|qty`, `WITHDRAW|2|qty` select first entries in the source list order. Commands with quantities are independent operations, not idempotent retry requests. Owner-only snapshots, no foreign UUID manipulation. Use matched new client/server; transport unchanged.

## QUEST-04 additive commands
- `SIDE_QUEST|ACCEPT` or `SIDE_QUEST|CLAIM`; `DAILY_QUEST|ACCEPT|day` or `DAILY_QUEST|CLAIM|day`. `day` is server snapshot local epoch-day token, not a client-selected date. Command must be exact; alive, mentor range, and main quest >= 1. Claim requires active stage + target; stage already claimed rejects repeat. Daily accept and claim for stale day rejected; a clock rollback before persisted day blocks daily mutations. No automatic rewards.
- Events: EXTRA_LOCKED, EXTRA_ACCEPTED, EXTRA_ACTIVE, EXTRA_INCOMPLETE, EXTRA_DONE, EXTRA_REWARDED, DAILY_STALE; reuse NEAR_NPC, REWARD_LIMIT, BAD_COMMAND, BAD_NUMBER. Success after persist.
- Owner snapshot adds `extraQuests` object (`sideStage`, `harvested`, `day`, `dailyStage`, `kills`, `dailyAvailable` boolean); stage 0/1/2, targets 3; no public player-row change. Existing quest and kills fields stay main-quest-only.

## MAP-02 wire additions
`PORTAL` không tham số, server xác định cổng bằng vị trí và bản đồ. `E|ADVANCED_LOCKED` khi ở cổng phải khu luyện mà quest < 5. `E|ADVANCED_REWARD` thông báo phần thưởng mới. `S` map ID 9..11, mob tuple `[id,x,hp,state,face,pose,maxHp]`; 6 trường cũ giữ nguyên. Server không nhận map ID do client chỉ định. HP tối đa 75 ở khu mới, 45 ở khu cũ. Chuyển phân khu và resume giữ map.


## EQUIP-03A — FORGE
`FORGE|<uuid>|<expectedRank>`: rank hiện tại 0–3. Event `FORGE_OK` sau persist; `FORGE_FAR`, `FORGE_UNAVAILABLE`, `FORGE_STALE`, `FORGE_MAX`, `FORGE_GOLD_LOW`, `BAD_NUMBER` nếu không hợp lệ. Chỉ ID túi/đang mặc; x850 làng hệ, cự ly 65, HP>0. Replay với rank cũ không tính phí. Snapshot owner-only thêm `refinements` object UUID:rank (omitted ID = +0), `forgeNear` bool, `forgeCosts` [5,10,15,0]; equipmentBonus/defense/signatureDamage tính rank đang mặc. Tuple cũ không đổi, tương thích read client cũ nhưng client cũ không biết cường hóa. Snapshot max 134 UUID theo capacity hiện tại. Không có giao dịch giữa người chơi.

## Regional quest
`REGIONAL_QUEST|ACCEPT` / `REGIONAL_QUEST|CLAIM`; server checks mentor proximity and main stage 5. Events `REGIONAL_LOCKED`, `REGIONAL_ACCEPTED`, `REGIONAL_ACTIVE`, `REGIONAL_INCOMPLETE`, `REGIONAL_DONE`, `REGIONAL_REWARDED`, `NEAR_NPC`, `REWARD_LIMIT`. `regionalQuest` snapshot object `{stage,normal,elite}`. Mob array appends boolean elite at index 7 (previous indices unchanged). `ELITE_REWARD` on kill. Advanced rooms now 5 mobs. No client-submitted progress, gold or damage.

## EQUIP-03B extension
Existing FORGE request unchanged; FORGE_STONE_LOW means insufficient material and no debit. Owner snapshot adds stones integer 0..99 and forgeStoneCosts [0,1,2,0] indexed by current rank. Drop tuple item ID 7 is stone; PICKUP unchanged. New client required to render item 7 (old clients may not handle it); do not mix old client with new server. BUY/SELL_STACK/STORE/WITHDRAW do not accept stone.


## NPC-02 / ART-03 checkpoint
Snapshot: players[i]=[id,name,race,x,y,dx,hp,appearanceMask]; bit 0..4 tương ứng item 2..6. trainerNear, keeperNear, skillNpcNear do server tính; TRAIN_SKILL chấp nhận võ sư hoặc trưởng làng. STORE/WITHDRAW chấp nhận thủ kho hoặc cửa nhà. Không lệnh mới; client mới fallback mask=0 khi thiếu trường.


## ART-04
No wire change. Existing mobs tuple index 7 (elite boolean), map 9..11 and pose index 5 drive distinct client textures.


## EQUIP-04 — Equipment Quality
Snapshot riêng của chủ thêm qualities object {UUID:1}; thiếu key=Thường. drops tuple thêm index 5 là quality (0 Thường, 1 Hiếm), giữ index 0–4. Không thêm command hay input phẩm chất. Server chỉ cấp khi PICKUP thành công; WEAR/REMOVE_GEAR/STORE/WITHDRAW/SELL_GEAR/DISCARD_GEAR giữ nguyên giao thức.


## ITEM-07 — Stone warehouse
STORE|7|qty / WITHDRAW|7|qty reuse existing WAREHOUSE_* events; qty positive integer; repeated valid stack commands are independent. Owner snapshot adds stoneCapacity=99 and warehouse.stones (0..999), warehouse.stoneCapacity=999. No other players' stock visible. Existing pickup/forge unchanged; BUY/SELL_STACK reject ID7. This supersedes earlier no-warehouse rule for stone.


## COMBAT-04A — Combat line of sight
ATTACK|mobId|skill unchanged. Added E|ATTACK_BLOCKED for in-range blocked ray, no HIT/FX or debit/cooldown/reward. Snapshot unchanged. Existing clients can still send commands; updated client localizes the event.


## COMBAT-04B — True combat combo
ATTACK|mobId|2 unchanged. Race 0 sends three actual per-impact HIT and FX|actorId|mobId|2|damage|actorX|actorY|mobX|0|0|hitIndex|3 (12 fields). Other skills preserve formats. Snapshot comboRemaining=0..2, E|COMBO_BUSY / E|COMBO_INTERRUPTED; existing cooldown remains. Use matched client/server.


## ART-05 — Combat Animation & Effects
ART-05 consumes existing 8/10/12-field FX events, using existing combo index and race; no wire format change. Projectile animation is presentation only and not an authoritative projectile simulation.

## BOSS-01
ATTACK|6|skill addresses boss only where mob ID 6 exists (map 9 zone 2). Ordinary mobs keep eight fields; boss row appends phase (1/2) and telegraph range (world pixels, locked during WINDUP) at indices 8/9. Client recognizes boss by row length 10. E|BOSS_REWARD originally reported last-hit reward (superseded by BOSS-02B below); existing HIT, FX and drops messages are unchanged. Same room shares health/death and attack FX. Use matching client/server versions for boss graphics.

## MOB-04A — Elevated mobs
Optional snapshot object `mobElevations` maps decimal mob IDs to integer feet Y only when non-ground; absent/missing key means 280. All existing mob row indices and boss phase fields unchanged. FX at elevated y appends one integer `mobY` after the existing 8/10/12 fields; lengths 9/11/13 respectively. Ground FX wire unchanged. Matched client/server required for correct targeting and visuals. No new commands.


## EQUIP-05A — Exceptional equipment
qualities[UUID]=2 and drops tuple index 5=2 now mean Tinh phẩm (+3). Existing 0/1 semantics remain. No new client command, and old clients do not display grade 2 correctly. Use matching server/client.


## PET-01 — Companion foundation
`PET|RECRUIT` (quest >=5, own village trainer near, alive, no existing pet), `PET|FOLLOW`, `PET|REST` (owned, alive). Explicit desired mode makes replays idempotent. E events PET_RECRUITED/PET_FOLLOW/PET_REST/PET_OWNED/PET_LOCKED/PET_FAR/PET_UNCHANGED/PET_UNAVAILABLE. S adds own `petMode` (0 none/1 follow/2 rest) and `companions` array `[ownerId,race,x,y,dx]` scoped by PrivateHome.sameRoom. No client position/stat input.


## PET-02A
`PET_ATTACK|mobId`: owner alive, following companion alive, public room, no owner combo, living local target, pet-position range <=90 and clear solid line of sight, pet cooldown and KI. On success normal HIT/reward events and room-scoped `PETFX|ownerId|mobId|damage|petX|petY|mobX|mobY`. Rejections: PET_UNAVAILABLE, PET_TARGET, PET_RANGE, ATTACK_BLOCKED, PET_COOLDOWN, PET_LOW_KI. `PET|RECOVER` only in own private home in REST mode; PET_RECOVERED / PET_RECOVER_HOME / PET_UNCHANGED. Snapshot adds own `petStats` {hp,ki,xp,level,damage,readyMs}; defaults for unowned are inert. Existing companions array unchanged.

## PET-02B
`PET_ASSIST|1` enables only for alive following companion in combat map while owner on ground; `PET_ASSIST|0` disables. Other values rejected. Events `PET_ASSIST_ON`, `PET_ASSIST_OFF`, `PET_ASSIST_UNAVAILABLE`. Snapshot `petAssist` boolean; existing `companions` tuples unchanged, x/y/dx reflect independent ground movement while enabled. Existing `PET_ATTACK` and automatic attacks share validation, KI, cooldown, HIT/PETFX and reward credit. New client must use same server release. Assist off on scene transition/rest/death/disconnect; no durable flag or movement state.


## PET-03A — Companion art and licensed assets
Companions tuple extended from [ownerId,race,x,y,dx] to [ownerId,race,x,y,dx,mode,hp]; first five fields unchanged. Client accepts previous tuple lengths. FX and PETFX unchanged. Healing overlay uses positive heal field; no client authority.

Open model pass: no protocol changes. Decorative assets do not have network IDs and cannot be selected as combat targets or grant rewards; existing gate lock state is read from the authoritative quest snapshot.

## PET-03B
`PET_TRAIN|BRACER|expectedRank` and `PET_TRAIN|ORB|expectedRank` near trainer, owned pet, owner alive; server debits gold/TN and advances by one, rejects stale ranks. Events PET_BRACER_OK, PET_ORB_OK, PET_TRAIN_STALE, PET_TRAIN_MAX, PET_GOLD_LOW, PET_POTENTIAL_LOW, PET_LEVEL_LOW, PET_FAR, PET_UNAVAILABLE, BAD_SKILL. `PET_ATTACK|mobId|0` = legacy `PET_ATTACK|mobId`; `|1` = learned Linh cầu (PET_ORB_LOCKED if not learned), shares cooldown, target/LOS/room validation. Basic PETFX remains 8 fields; orb adds `|1` as ninth field. Owner snapshot `petTraining` {bracer,orb,bracerCost,orbCost,damage,orbDamage}; cost 0 when capped, orbDamage 0 locked; `petStats.damage` remains base. No trust in client damage/price/rank target. Same-version client/server recommended.

### TRANSFORM-01A
Client `TRANSFORM` (no arguments). E|TRANSFORM_OK, LOCKED/ACTIVE/COOLDOWN/LOW_KI with TRANSFORM_ prefix; E|COMBO_BUSY. Owner snapshot adds transformMs, transformReadyMs, transformBonus. Player tuple appends boolean at index 8 (existing indices unchanged); server owns state.


## FUSION-01A
FUSION (no arguments). Events FUSION_OK, FUSION_LOCKED, FORM_ACTIVE, FUSION_COOLDOWN, FUSION_LOW_KI, FUSION_RANGE, COMBO_BUSY; PET_FUSED for PET* commands while active. Snapshot fusionMs, fusionBonus; players tuple index 9 appended bool. transformReadyMs is shared cooldown. Companion list omits fused owner. Existing tuple indices unchanged.


## PET-03C — Companion equipment expansion
PET_TRAIN|GUARD|expectedRank near trainer costs 15/30/45 gold for ranks 1/2/3, event PET_GUARD_OK. PET_WEAR|uuid / PET_REMOVE|uuid near trainer or own private home; explicit desired state; PET_WEAR_OK, PET_REMOVE_OK, PET_UNCHANGED, PET_GEAR_FAR, PET_GEAR_UNAVAILABLE. All pet commands blocked while fused. petTraining additionally exposes bracerId, bracerWorn, guard, guardId, guardWorn, guardCost, defense; UUID null for absent slot. companions entry [ownerId,race,x,y,dx,mode,hp,gearMask], mask bits 1 bracer, 2 guard. Same-version client/server recommended; UUIDs owner-only.

## ART-06B compatibility
No wire change. Existing `mobs` tuple `pose` codes 0 locomotion (0..3), 1 windup (4..5), 2 strike (6..7), 3 hurt (8..9), 4 defeat (10..11), 5 hidden; existing direction and authoritative elevation still control draw. New models selected locally for normal map 10/11 only.

## ART-07A compatibility
No protocol changes; existing player race, position, direction, HP, appearance mask, transform/fusion flags and FX combo index select new pose/form rows. No new message or DB state. Server remains authoritative.


## ART-07B.1 — native-first integration
ART-07B.1 is client-only presentation: FX packet schema, authoritative combat, timing and snapshot contract unchanged.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

### BOSS-02A append-only boss snapshot
Boss rows now append `areaStage` (index 10: 0 none, 1 committed windup, 2 impact/recovery) and `areaRemainingMs` (index 11, nonnegative). The existing first 10 fields remain in the same order; non-boss rows remain eight fields. During stage 1 `range` at index 9 is locked (76), `areaRemainingMs` counts down from 550. Stage 2 lasts 250 ms for rendering only; it never causes a client hit. State is sampled on the authoritative tick; zero remaining at the end of a windup does not itself cause damage. No new commands. Phase 1 retains single-target attacks and a locked strike even if HP transitions mid-windup. Phase 2 is a radial strike centered on the boss's feet with strict distance < range and solid-terrain LOS; only living players in map 9/zone 2 may be hit. The committed strike survives target evasion or leaving the room, consumes cooldown even on a miss, and is canceled on boss death. Existing HIT/FX/reward/persistence contracts unchanged. Matched client/server required for the enhanced warning.

### BOSS-02B append-only contribution fields
Boss tuple indices 12 and 13: viewer effective damage for this encounter (integer) and minimum threshold (24). Indices 0–11 and ordinary mob tuple unchanged. `E|BOSS_REWARD` sent once to each eligible participant after successful payout; numeric resources are authoritative in snapshot. `E|BOSS_NO_REWARD` sent to an ineligible finisher. No claim command, no client-supplied contribution. Existing `HIT`/`FX`/`PETFX` retain nominal damage and format; contribution counts effective HP loss only. Existing owner-scoped drops remain; owner is now top eligible contributor.


### BOSS-02C.3 append-only cast metadata
Boss rows retain indices 0–13. Added indices 14 castId (monotonic within server mob lifetime, not persisted), 15/16 castX/Y (world feet origin), 17 castStage (0 idle/canceled, 1 windup, 2 confirmed impact/recovery), 18 remaining milliseconds, 19 castKind (1 targeted strike, 2 radial sweep), 20/21 impactX/Y (actual victim position for targeted hits; origin for sweep), 22 castFace (-1 or 1; targeted facing follows target until contact). Fields at stage 0 are not active. Normal mobs remain eight fields. Phase-one 700ms windup, phase-two 550ms, both 250ms visual recovery. Clients never infer damage from the timer. Existing contribution fields remain at indices 12/13; consumers must not assume these are the final fields. New client accepts old sweep snapshots as a fallback, but use matching builds.

### Frontier quest (WORLD-02C.1 candidate)
`FRONTIER_QUEST|ACCEPT|expectedStage` or `FRONTIER_QUEST|CLAIM|expectedStage`. Expected stage 0–4; matching frontier guide within 48 px and unlocked prerequisite required. Stage 0/2 available, 1/3 active, 4 complete. Snapshot `frontierQuest`: stage, first (0–2), second (0–1), ready, unlocked, title, lore. Stale or incomplete requests do not award currency. Events: FRONTIER_QUEST_FAR, FRONTIER_LOCKED, FRONTIER_QUEST_STALE, FRONTIER_QUEST_DONE, FRONTIER_QUEST_ACTIVE, FRONTIER_QUEST_INCOMPLETE, FRONTIER_QUEST_ACCEPTED, FRONTIER_QUEST_REWARDED, REWARD_LIMIT.

### WORLD-02D.3 — repeatable mob rewards
`E|MOB_REWARD|powerDelta|potentialDelta|goldDelta` sends actual nonnegative increments after persistence, for all frontier kills and capped legacy kills. A zero increment is valid. Uncapped legacy kill events remain unchanged. Client does not submit reward amounts. Snapshot currency remains authoritative. Boss pool and quest messages unchanged. Use matched client/server.

## WORLD-02E.1 — Backpressure (wire compatible)
`S|` is a replaceable full state, not a guaranteed event stream. Adjacent pending snapshots may coalesce, and a saturated queue may discard a snapshot to preserve reliable event FIFO. The 32-message bound and disconnect on reliable-only overflow remain. A client must tolerate skipped transient state frames. No new commands, no changes to payload fields or nominal 10 Hz broadcast rate.

## CONTENT-02A: self-support
`SUPPORT|id`: 5 heal, 6 shield (race 0), 7 regeneration (race 1). Server derives owner, unlock and area. Result `E|SUPPORT_OK` after persistence; rejection `SUPPORT_INVALID`, `SUPPORT_AREA`, `SUPPORT_LOCKED`, `SUPPORT_COOLDOWN`, `SUPPORT_LOW_KI`, `SUPPORT_UNCHANGED`, `COMBO_BUSY`. Dead actors remain ignored by existing dispatcher. Snapshot adds owner-only `support:{shieldMs,shieldRemaining,skills:[{id,name,ki,heal,restoreKi,unlocked,availableArea,readyMs}]}`; race 2 returns empty skills. Existing ATTACK and pet IDs unchanged. Active shield never restored on reconnect; its cooldown is retained.

### CONTENT-02B.1 (matched client/server)
`TRAIN_SUPPORT|id|expectedRank` (5 heal, 6 shield, 7 regen): upgrades at mentor/trainer, returns `SUPPORT_UPGRADED` or `SUPPORT_STALE`/existing validation events. Support snapshot adds `rank`, `maxRank`, `trainCost`, `trainPower`, `trainNear`. `rank=0` denotes locked; unlocked base is rank 1. `boltReadyMs` and `signatureReadyMs` are independent; legacy `skillReadyMs` remains the maximum. Shared action cadence and combo guard remain.

## CONTENT-02B.2: PvE control skills
`LEARN_CONTROL|id` (8 Chói quang, 9 Bước ảnh): explicit rank-one purchase, race 0, quest >=2, signature learned, trainer proximity, 60 power and 30 potential; duplicate learning is rejected. `CONTROL|8|mobId` applies 1200ms stun and 4000ms immunity from cast; no damage, no boss or player targeting. `CONTROL|9|direction` accepts only -1/+1, moves at most 96px, same map and zone, grounded source and destination, no solid traversal. Both enforce shared 600ms cadence, independent durable cooldown (18s/10s), KI 18/12 and combo/area checks. Snapshot adds `controlSkills:{skills:[{id,name,ki,learned,canLearn,availableArea,readyMs}],stunned:{mobId:remainingMs}}`. Successful mutations persist before success event. No active mob stun persisted on process restart. Existing protocol fields unchanged.

## CONTENT-02C: Charged offensive PvE skills
`LEARN_OFFENSE|id` explicitly learns 10 (Lục giới) or 11 (Tinh giới). `OFFENSE|id|mobId` requests stationary charge/volley; accepted request reserves KI and independent cooldown immediately. `E|OFFENSE_STARTED`, `OFFENSE_INTERRUPTED`, `OFFENSE_FINISHED` describe lifecycle (disconnect has no event). Snapshot adds `offensiveSkills:{skills:[{id,name,ki,learned,canLearn,availableArea,readyMs}],pending,remaining,nextMs}`. Existing HIT and FX (energy skill 1) are emitted for each confirmed impact; no new client-generated damage. All state changes under Main.LOCK. See CONTENT-02C-OFFENSIVE-SKILLS.md.

### CONTENT-02D auxiliary skills
`LEARN_AUX|12` or `LEARN_AUX|13`; `AUX|12|0` (self), `AUX|13|mobId` (locked target). Learning and cast ack after persistence. Events AUX_LEARNED, AUX_OK, AUX_INVALID, AUX_LOCKED, AUX_ALREADY, AUX_LOW_HP, AUX_ACTIVE, existing range/LOS/cooldown/form errors. Snapshot `auxiliarySkills` includes race-filtered `skills`, `burstMs`, `burstBonus`, `seedMs`, `seedRemaining`. Damage uses existing HIT/FX envelope; no new sprite protocol.

CONTENT-03A: `TRAIN_STAT|HP|expectedRank`, `TRAIN_STAT|KI|expectedRank`, `TRAIN_STAT|DEFENSE|expectedRank`. Server returns STAT_TRAIN_OK, TRAIN_STALE, TRAIN_MAX, TRAIN_LOW, TRAIN_INVALID or TRAIN_UNAVAILABLE; no healing/refill from upgrade. Snapshot adds maxHp, maxKi and statTraining {hpRank,kiRank,defenseRank,hpGain,kiGain,hpCost,kiCost,defenseCost,resourceCap,defenseCap}; defense includes gear plus training. Legacy attack training unchanged.

CONTENT-03B: `TRAIN_STAT|CRITICAL|expectedRank` uses the existing STAT_TRAIN_OK / TRAIN_STALE / TRAIN_MAX / TRAIN_LOW / TRAIN_UNAVAILABLE result contract. `statTraining` adds criticalRank, criticalCap, criticalCost, criticalGain and criticalChance (percentage points). After a successful direct critical impact the attacking client receives `E|CRITICAL_HIT`. The existing HIT and room FX envelopes contain the final damage unchanged in format; other clients do not receive the separate critical notification. No client-controlled critical flag or roll.

## CONTENT-04A (supersedes previous gear ID ranges)
Private snapshot adds `race` and `gearCatalog` keyed by string item ID 8–23 with `slot`, `tier`, `race` (-1 universal), `power`, `bonus`, `name`. `shopBuyPrices`, `shopSellPrices`, `gearSalePrices` extend through ID 23; old indexes retained. `BUY|id|1`, `WEAR|uuid` enforce power and race (`GEAR_REQUIREMENT`). One worn item per slot, not per item ID. `REMOVE_GEAR`, storage, disposal and forge keep existing UUID protocol; appearance mask unchanged. No new migration. Paired client/server required.

### CONTENT-04B.1 (additive snapshot fields)
`gearCatalog` advanced entries include `hp`, `ki`, `critical` (common quality bonuses; critical percentage points). `equipmentAffixes` contains aggregate worn `hp`, `ki`, `critical`. `maxHp`, `maxKi`, `statTraining.criticalChance` are authoritative totals including worn gear. Existing `WEAR|uuid`, `REMOVE_GEAR|uuid` unchanged; successful wear does not refill resources, successful removal clamps excess. No client command to set bonuses.

### CONTENT-04B.2
`gearCatalog` extends to IDs 24–27 with slot 2, price arrays through ID 27. Legacy `gloveItems` and `gloveEquipped` retain ID 2 semantics. Advanced gloves use `gear` UUID records and `WEAR`, `REMOVE_GEAR`, `STORE`, `WITHDRAW`, `FORGE`, `SELL_GEAR` paths; server rejects double glove wear in either direction. Extra PvE drop records use the existing six-field drop shape and `PICKUP` protocol. No new commands or migration.

## CONTENT-04C.1 — Advanced forge (supersedes rank-3 cap)
Owner snapshot adds `forgeChances` (percent indexed by current rank) and `forgeTicket` (opaque one-use value). Cost arrays now have ten entries including a terminal zero. Cap is 3/6/9 for tier I/II/III. `FORGE|uuid|expectedRank` remains valid below rank 3; `FORGE|uuid|expectedRank|forgeTicket` is mandatory at rank 3 or above. Every paid attempt rotates ticket; `FORGE_PROTECTED_FAIL` means gold and stones were deducted, rank unchanged; `FORGE_OK` increments rank. Both events follow successful persistence. `FORGE_STALE` means rank or ticket mismatch; no debit. Other checks unchanged. Updated client/server pair required for advanced refinement.

### CONTENT-04C.2
Snapshot owner: `equipmentSet` includes `name`, `pieces`, `attack`, `defense`, `critical`, `attackAt3`, `defenseAt2`, `criticalAt5`. `equipmentBonus` and `defense` already include active set bonuses; `statTraining.criticalChance` includes them subject to 30% cap. No new commands or durable fields.

## CONTENT-05A
`worldNavigation.access` now has 19 entries (indices 0–18); `PORTAL` still takes no arguments. `DEEP_LOCKED` denotes unmet frontier stage 4 or power 160 prerequisites. Maps 16–18 use authoritative `platforms`, `solids`, `mobs` and `frontierEcology.species` snapshots; ecology adds habitat and hint, with no guide key in deep maps. Existing array layout and mob wire codes unchanged. Update client and server together.

### CONTENT-05B Field services
- `FIELD_TRAVEL|OUT`: near hub envoy, full deep prerequisites, 10 gold; server selects own deep map, restores hubReturnZone, arrives at x120. `FIELD_TRAVEL|BACK`: near own deep outpost, free to hub zone 1, remembers origin zone. Both reset movement and cancel temporary combat effects via existing cancellation routines. Direction explicit to reject duplicate outbound or return after map change; arbitrary map ID invalid. Response `FIELD_TRAVEL_OK`, `FIELD_FAR`, `FIELD_GOLD_LOW`, `DEEP_LOCKED`, or `BAD_COMMAND`. Persistence before success; hub remains transient with village checkpoint semantics.
- Existing `BUY|1|qty`, `BUY|7|qty` at deep outpost (no equipment purchase or selling there). Existing shop balance, cap, and persistence validation. Snapshot `fieldServices` contains `near`, `unlocked`, `fare`, `x`, `name`, `beanPrice`, `stonePrice`.
- Deep role-2 confirmed kills add one owner-scoped stone drop through existing loot path; 30s expiry and normal pickup checks. No new durable field.

### CONTENT-06A additive ecology metadata
Deep-region `frontierEcology.species[spawnId]` adds `tactic` (string), `range` (integer px, direct single-target reach) and `passive` (boolean). Mob arrays, attack commands, boss cast and persistence contracts unchanged. Metadata is informational, never trusted from the client.

### CONTENT-06B.1 additive status metadata
Owner snapshot `deepEffects.slowMs` is the remaining server-owned horizontal slow time (0 when inactive). Deep `frontierEcology.species[spawnId]` adds `slowMs`, `drainKi`, `stunPercent`; profile values are nominal, not current player state. Existing input/attack commands, mob arrays and durable schema unchanged. KI drain is reflected by the existing `ki` value. Chói quang retains the same command and 4s immunity; current stun duration is reflected in `controlSkills.stunned`.

### CONTENT-06B.2
`CRAFT|STONE|<ticket>` or `CRAFT|BEAN|<ticket>` at own deep outpost. Snapshot `materials` contains `items` (id/name/count/chance), `ticket`, `stoneReady`, `beanReady`. IDs 28–39 are stackable materials via normal PICKUP. `CRAFT_OK` rotates ticket and saves; `CRAFT_STALE`, `CRAFT_FAR`, `CRAFT_MATERIAL_LOW`, `CRAFT_GOLD_LOW`, `CRAFT_INVALID`, `BAG_FULL` are non-mutating failures. No direct purchase or sale. No changes to existing item ID semantics.

### CONTENT-07A — Deep world boss snapshots
Existing boss tuple positions 0–22 remain unchanged; only new deep bosses append `[23]` display name and `[24]` locked windup duration in milliseconds. Boss phase field `[8]` can be 1, 2 or 3 for new encounters. `[9]` carries the committed radius during warning/impact; `[13]` is the per-encounter minimum damage. `[19]` remains 1 single-target or 2 radial, independent of phase. Existing boss stays 23 fields. Client reads optional fields with legacy fallback. No new player command.

## CONTENT-07B.1 party (session-only)

`PARTY|CREATE`, `PARTY|LEAVE`, `PARTY|INVITE|playerId`, `PARTY|ACCEPT|ticket`, `PARTY|DECLINE|ticket`, `PARTY|KICK|playerId`, `PARTY|TRANSFER|playerId`.
Server returns `E|PARTY_*` result (or BAD_COMMAND/BAD_NUMBER). `S` adds `party:{id,leader,capacity,members:[{id,name,race,map,zone,hp,maxHp}],invite:null|{sender,name,ticket,remainingMs}}`. ID 0 means no membership. Ticket is private to recipient, expires after 30 seconds, one-use. No persistent group or instance access. All operations serialized under the existing server lock. See CONTENT-07B1-PARTY.md.

### CONTENT-07B.2 — Private training instance
`DUNGEON|START` (leader, entire eligible party near hub guide) or `DUNGEON|LEAVE` (participant). No client-specified room ID or rejoin command. Snapshot `dungeon` = `{active:false,id:0,canStart:bool}` outside, `{active:true,id,remainingMs,alive,cleared}` inside. ID is display-only. Existing `map` and `zone` remain terrain template coordinates, not room identity. Party commands and public navigation restricted during active run. Events: `DUNGEON_ENTERED`, `DUNGEON_LEFT`, `DUNGEON_TIMEOUT`, `DUNGEON_DEFEATED`, `DUNGEON_MOB_DEFEATED`, `DUNGEON_ACTIVE`, `DUNGEON_NOT_LEADER`, `DUNGEON_TEAM_SMALL`, `DUNGEON_REQUIREMENTS`, `DUNGEON_FULL`, `DUNGEON_NONE`, `DUNGEON_RESTRICTED`. No economy rewards in this milestone.

### CONTENT-07B.3: Waves and completion
`DUNGEON|START` and `DUNGEON|LEAVE` are unchanged. Active `dungeon` snapshots additionally carry `wave` (1–3), `waves` (3), `damage` (effective HP removed by this member across all waves), `minimumDamage` (75). `cleared` now means final completion, not a temporary empty wave. Wave changes are evaluated in the server tick; no client command advances or claims a wave. Events: `DUNGEON_WAVE_2`, `DUNGEON_WAVE_3`, `DUNGEON_CLEARED`, `DUNGEON_NO_REWARD`, `DUNGEON_REWARD|power|potential|gold|stones`. The final event reports actual capped grants, not nominal values. The final boss uses an instance-specific profile and existing boss warning schema, not public expedition quest/reward logic. Public boss definitions and map IDs are unchanged. Timeout takes priority over completion at the tick boundary.

### CONTENT-07B.4A: Difficulty
`DUNGEON|START_HARD` selects HARD; existing `START` selects NORMAL. All members require 240 power for HARD. Outside snapshot adds `canStartHard`; active snapshot adds `difficulty` (`NORMAL` or `HARD`). `minimumDamage` is 75 or 120; remaining time starts at 180000 or 240000 ms. Existing `DUNGEON_REWARD` format unchanged. HARD additionally awards one existing racial tier-III rare gear piece to top eligible contributor if bag has capacity, then `E|DUNGEON_GEAR|itemId` or `E|DUNGEON_GEAR_FULL`. No new claim command or item type; gear and quality use existing snapshot/persistence. See CONTENT-07B4A-DUNGEON-DIFFICULTY.md.

## CONTENT-07B.4B — bound seals and daily payout allowance
Both inactive and active `dungeon` snapshots add `rewards:{remaining,dailyCap,sealId,seals,sealCap,ticket,canExchange}`. `DUNGEON|EXCHANGE|<ticket>` consumes 3 bound seals and grants 3 forge stones near the hub guide, outside an instance; one-use private ticket rotates on success. Events `DUNGEON_EXCHANGED`, `DUNGEON_EXCHANGE_STALE`, `DUNGEON_EXCHANGE_FAR`, `DUNGEON_SEAL_LOW`, `BAG_FULL`. On eligible Hard completion, `DUNGEON_SEAL|1` indicates actual token granted (no event at cap); `DUNGEON_DAILY_CAP` indicates a contributor whose shared daily reward allowance is exhausted. Existing reward event format unchanged. Server time is Asia/Ho_Chi_Minh. Token ID 40 is not accepted as a normal drop/shop/warehouse item.

## CONTENT-08A — companion progression (supersedes old level/XP/HP/KI limits)
No new client commands. `petStats` adds `maxHp`, `maxKi`, `maxXp` (47), `nextXp` (cumulative threshold, 47 at cap) and `maxLevel` (10). XP thresholds: 0,3,6,9,12,17,23,30,38,47. Existing `level`, `damage`, `hp`, `ki`, `xp`, `readyMs` retained. A successful companion last hit gives 1 XP for ordinary enemies, 2 for elites, 3 for bosses, capped at 47; no XP for nonlethal hits. Levels 1–5 retain 60/40 caps; each later level adds 5 max HP and 4 max KI. Level-up does not heal. Home recovery uses current caps. Expired instance attacks are rejected before KI or XP mutation. Existing pet mode, training, fusion and room-scoped FX protocol unchanged.

### CONTENT-08B.1 — Companion innate skills and defensive assist
`PET_ATTACK|mobId|2` invokes the owner's race-specific companion signature after level 6 (XP 17), using the existing shared attack cooldown and authoritative room/path/KI checks. `PET_SIGNATURE_LOCKED` is returned below level 6; skill IDs above 2 remain invalid. `PETFX` uses the existing ranged presentation for skill 2, not a new visual asset. `PET_ASSIST|2` enables guard mode (`PET_GUARD_ON`); mode 1 retains ordinary automatic basic attacks and mode 0 disables assistance. Guard selects only living ground mobs whose AI target is the owner, within the existing leash and path checks; prefers the signature when available, otherwise basic attacks. Snapshot adds `petAssistMode` (0/1/2) and `petSignature` (name, unlocked, level, damage, range, ki, cooldownMs, heal). Legacy `petAssist` boolean and tuple fields remain. Mode is session-local and resets on existing assist cancellation paths. No migration; signature unlock is derived from XP and race. Client guard cycle exposes auto-cast, manual signature is protocol-only in this milestone.

### CONTENT-08B.2 — Companion gear progression and aptitude
`PET_TRAIN|BRACER|expectedRank` and `PET_TRAIN|GUARD|expectedRank` retain rank 1–3 costs; ranks 4/5/6 require companion level 6/8/10 and 1/2/3 stones respectively. Bracer gold costs 60/85/110, guard 75/105/135. `PET_STONE_LOW` rejects insufficient stones, `PET_LEVEL_LOW` rejects unmet level, `PET_TRAIN_MAX` now means rank 6. Successful upgrades retain UUID and worn state; existing save transaction covers gold/stones/rank. `petTraining` adds bracerMax, guardMax, bracerLevel, guardLevel, bracerStones, guardStones and aptitude {name,level,active,attack,defense,signatureBonus}. Aptitude activates at level 8: race 0 +2 all companion attacks, race 1 +2 companion defense, race 2 +3 signature damage only. `petSignature.damage` includes the aptitude. No owner stat bonus or new item ID. Migration 037 replaces old rank caps with XP-aware constraint; Java restore checks the same invariant. No new commands.

### CONTENT-09A — awakening
`TRANSFORM` remains tier 1. `TRANSFORM|2` requests the racial awakening; other argument forms produce `TRANSFORM_INVALID`. Success: `AWAKEN_OK`; prerequisite failure: `AWAKEN_LOCKED`; insufficient KI: `AWAKEN_LOW_KI`. Existing form conflict, combo and cooldown events unchanged. Owner snapshot adds `forms` with `tier` (0 inactive, 1 basic, 2 awakened), active `defense`, `available` (shared state gate), `basicUnlocked`, `awakenUnlocked`, `awakenName`, `awakenKi`, `awakenAttack`, `awakenDefense`, `awakenDurationMs`, `awakenCooldownMs`, `powerRequired`, `rankRequired`. Existing `transformBonus`, `transformMs`, `transformReadyMs`, `defense` and player tuple shape retained. `defense` includes active awakening guard; no HP/KI cap changes or recurring cost. Cooldown starts at activation, persists, and is shared with fusion; cancellation does not refund KI. Active state is intentionally not persisted. Same legacy aura and sound for both tiers.

## CONTENT-09B — advanced fusion
`FUSION` retains tier I. `FUSION|2` selects tier II; other arguments yield `FUSION_INVALID`. Success `FUSION_ADVANCED_OK`; other rejection codes unchanged. Snapshot adds `fusionForms` with tier (0 inactive), defense, basicUnlocked, advancedUnlocked, nearby, name, ki, petKi, attack, guard, durationMs, cooldownMs, levelRequired, powerRequired, rankRequired. Existing fusionMs, fusionBonus and player tuple remain compatible. `defense` includes active fusion guard. No active form is persisted. Both spent KI and shared cooldown are persisted via existing fields.

**CONTENT-09B2:** `ATTACK|<mobId>|30` is the tier-II racial technique. Snapshot `fusionForms.skill` contains `id`, `name`, `ki`, `range`, `damage`, `heal`, `used`, `ready`; `ready` does not imply a valid target. Success `FUSION_SKILL_OK`; rejected by `FUSION_SKILL_LOCKED`, `FUSION_SKILL_USED`, `FUSION_SKILL_TARGET` or existing attack gates. FX uses skill id 30 with race/heal fields in the existing signature format. Skill use is once per activation and transient.

### CONTENT-10A campaign
`STORY|CLAIM|expectedChapter` (0–7); current chapter 7 means finished. Success `E|STORY_REWARDED` only after persistence; errors `STORY_FAR`, `STORY_STALE`, `STORY_INCOMPLETE`, `STORY_DONE`, `REWARD_LIMIT`. Snapshot field `story`: chapter (zero-based), total, guards, elites, title, lore, goal, gold, potential, ready, near. Client cannot submit objective progress. Older quest commands unchanged.

### CONTENT-10B / 10B2 — expedition and mastery
`STORY_TRIAL|CLAIM|expectedStage` (0–7). At stage 0 deliver materials, stage 3 report first expedition, stage 6 report mastery. `TRIAL_DELIVERED`, `TRIAL_REWARDED`, `TRIAL_MASTER_REWARDED` emitted after persistence. Other stages require real craft (1), dungeon payout (2), worn equipment refinement to +2 or higher (4), fresh racial deep boss eligible payout (5). Stage 7 terminal. `TRIAL_STALE`, `TRIAL_ACTION_REQUIRED`, `TRIAL_DONE`, `TRIAL_LOCKED`, `TRIAL_FAR`, `TRIAL_MATERIAL_LOW`, `REWARD_LIMIT` remain server-owned rejection codes. `storyTrials` snapshot: unlocked, stage, total, title, lore, goal, near, ready, gold, potential. Old stage 4 now begins mastery; previous reward remains unchanged.

### CONTENT-10C — FIELD_CONTRACT
`FIELD_CONTRACT|ACCEPT|<epochDayVN>|<kind>` or `FIELD_CONTRACT|CLAIM|<epochDayVN>|<kind>`, kind 1 hunt / 2 gather / 3 craft / 4 companion. Server snapshot `fieldContract` contains day, kind (0 not selected), progress, target, claimed, unlocked, near, available, hasCompanion, gold, potential and four ordered goal strings. Only server-confirmed actions advance the contract. Success events CONTRACT_ACCEPTED / CONTRACT_REWARDED; rejection CONTRACT_LOCKED / CONTRACT_FAR / CONTRACT_STALE / CONTRACT_INVALID / CONTRACT_DONE / CONTRACT_ACTIVE / CONTRACT_PET_REQUIRED / CONTRACT_INCOMPLETE / REWARD_LIMIT. Only one selected contract and one payout per character and Vietnam day. Existing optional quest protocol unchanged.

### CONTENT-10D — Achievements
`TITLE|<id>` selects unlocked 1–18 or 0 to hide. Alive, outside dungeon; `TITLE_SELECTED` after successful persistence, `TITLE_LOCKED`, `TITLE_INVALID`, `TITLE_UNCHANGED` otherwise. Snapshot adds `achievements` with `fame`, `rank`, `titleId`, `title`, and `entries` (id, category, name, progress, target, points, unlocked). Player tuple appends optional index 10, public title string, empty for hidden. Existing indices unchanged. No client progress submission.

### ART-10B — public companion appearance stage
`companions` now appends `visualStage` at index 8: 0 for levels 1–5, 1 for 6–7, 2 for 8–10. The first eight fields remain unchanged. Only already-visible companions expose this derived cosmetic tier (no additional XP or equipment UUIDs). The client defaults to stage 0 for a legacy eight-field tuple. No new client command, migration, or combat rule. Use matching client/server for full visual fidelity.
