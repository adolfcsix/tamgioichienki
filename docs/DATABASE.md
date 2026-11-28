# Thiết kế PostgreSQL — migration 001 đã viết, chưa chạy DB thật

`database/migrations/001_accounts.sql` tạo `accounts` (UUID, username lowercase unique, password hash) và `characters` (1 nhân vật/account, name/race/map/zone/x/HP/KI/beans/power/potential/gold/quest/kills/attack_level/version), có CHECK và FK. PBKDF2-HMAC-SHA256 600.000 vòng, salt 128-bit ngẫu nhiên, hash 256-bit; password không lưu plaintext trong DB. Phép so sánh constant-time trên hash. Tên định danh 3–16 ASCII, mật khẩu 12–64 ký tự ASCII in được, trừ khoảng trắng và |. Đây là giới hạn protocol local, sẽ nâng trước phát hành.

Đăng ký tài khoản + nhân vật trong transaction, tên không phân biệt hoa thường. Save một row character bằng optimistic version; thay đổi quest, reward, bean, upgrade, attack, portal/zone được ghi trước acknowledgement/snapshot; nếu lỗi thì đóng phiên và hủy token, không cấp thưởng mob ở RAM. Đóng phiên cũng lưu trạng thái. Một PostgreSQL advisory lock giữ một game server/database; không hỗ trợ nhiều shard cùng DB. JDBC sử dụng prepared statements. Login refresh dữ liệu dưới world lock sau xác thực để tránh snapshot cũ khi phiên trước vừa ngắt. PBKDF thực hiện ngoài world lock và ngoài JDBC synchronized section. Tối đa 2 auth đang xử lý và cooldown theo socket; chưa có rate limit toàn IP/account.

Vị trí/HP/KI biến động giữa các thao tác lưu không được checkpoint định kỳ; crash có thể mất những thay đổi tạm đó. Token vẫn RAM, sau restart login mật khẩu; không có TLS, không dùng public. JDBC connection và write dưới world lock là giải pháp local một server, không phải kiến trúc tải lớn; cần timeout, pool, transactional service và đo latency. Chưa có DB runtime/driver để xác minh migration, SQL constraints, race, restart, rollback.

## Lược đồ mục tiêu tiếp theo (chưa triển khai)
- Tách `characters` thành nhiều nhân vật mỗi account, account_id FK, tên unique; schema version migration.
- `sessions`: token hash, account FK, expires/revoked; chính sách reconnect và refresh.
- `item_definitions`, `inventory_slots`, `quest_progress`, `wallets`, `economy_ledger` với ID ổn định, CHECK, unique, idempotency key, giao dịch nguyên tử.
- Test concurrent claim, write conflict, rollback, crash, lỗi kết nối DB, tải và bảo mật.

## Signature Skills
Không đổi schema. HP hồi từ Sinh lực và KI tiêu hao dùng đường persist cũ trước khi gửi FX, chưa chạy PostgreSQL thật. Cooldown shared hiện thuộc RAM phiên, không có cột lưu; khi xác thực mới/restart cooldown reset. Cần thiết kế lưu/tái lập cooldown và kiểm thử transaction/outage trước production; không đánh dấu DB gate hoàn thành.

## Combat Fields checkpoint
Không đổi schema, SQL hay JDBC. Vị trí y nền cao giữ khi resume RAM; DB hiện chỉ lưu x, login mới/restart vẫn về ground. AI/quái theo khu lưu RAM như trước. Damage do quái được cập nhật trong RAM, lưu khi thao tác consequential hoặc disconnect theo quy tắc cũ. Chưa có bằng chứng DB integration, outage hay crash recovery; cần nghiệm thu trên DB thật.

## Migration 002 — skill progression
Adds `signature_rank INTEGER CHECK 0..5` and `skill_ready_at BIGINT CHECK >=0` to existing character row. Existing rows retain unlocked rank 1; default becomes 0 for new rows. Idempotent migration runs after 001. Versioned UPDATE saves rank, potential and cooldown timestamp in the same SQL statement. Login refresh restores them; rank and cooldown record roundtrip tested in Java only. PostgreSQL integration script extended to check learned rank after restart; actual PostgreSQL migration, legacy data, login/restart cooldown timing, rollback and outage remain NOT RUN. Back up database before migration; use isolated test DB for validation.

## Migration 003 — inventory
`characters.gloves INTEGER NOT NULL DEFAULT 0 CHECK (gloves BETWEEN 0 AND 10)` counts bag only; `glove_equipped BOOLEAN NOT NULL DEFAULT FALSE`. Both written alongside beans, quest, skill, gold and optimistic version in one UPDATE. Existing beans preserved (server pickup caps at 99; no destructive data migration). Drop ownership/lifecycle remains RAM. Java record roundtrip verified; migration and restart test source written but real PostgreSQL gate NOT RUN. Backup before migration; no rollback by deleting columns with live inventory. Later item instances/slots, durable economy and recovery of ambiguous DB transactions require separate ADR.

## 004_recovery_tree
Add `tree_level` (1..3 default 1), `tree_stock` (0..7 default 3), `tree_next_at` (absolute epoch ms default 0), consistency constraint stock <= capacity and next_at=0 iff full. Existing rows retain all balances/equipment and receive initial level-1 tree; fresh rows use same defaults. `AccountStore` loads and saves these columns in the existing version-checked UPDATE with beans/gold. No periodic write is needed; catch-up from absolute timestamp on read/action. Guest data remains RAM only. Real SQL migration, rollback and restart tests NOT RUN (missing PostgreSQL/JDBC). Backup before migration, use separate test DB. Test updated to harvest before restart and verify saved stock/timer. Do not downgrade binary while using newly persisted tree state without reviewing migration compatibility.

## Migration 005 — bounded gear records
`characters.gear TEXT NOT NULL DEFAULT '' CHECK length <=600`. Existing rows retain all old fields including gloves and tree; empty new list. Encoded comma-separated UUID:type:0/1 records, validated in Java, 12 maximum. Read and version-checked UPDATE together with all other character progress. UUID and worn state roundtrip tested via Java; real SQL and restart gate NOT RUN. `postgres_integration.py` expanded for regional armor, persistence and unequip after restart. Back up DB and use isolated test instance; no destructive rollback. For market/trade later normalize item rows and enforce transactional constraints; no trading on interim format.

## Migration 006 — quest stages
Expands the original `characters_quest_check` constraint from 0–3 to 0–5 in one ALTER TABLE. Existing values remain; run startup migrations from project root, backup first. No new table/column. Sale/discard writes updated UUID list and gold in the same existing optimistic UPDATE; quest claims write stage and rewards together. Legacy stage 3 enters the new training milestone automatically, preserving prior reward. Actual PostgreSQL migration/restart NOT RUN; the DB integration script adds sale/restart/replay checks, not yet executed.

## Private home persistence
No schema change. `Player.data()` maps private IDs 6–8 to public village ID and captured entry x (zone unchanged); gold, tree, inventory, skill, quest etc. use existing versioned save path. New TCP session with password or restart restores public checkpoint; token resume inside existing RAM session preserves private map. Java record check executed; actual DB restart test added to `tests/postgres_integration.py`, NOT RUN here.

## 007_warehouse
Add `warehouse_beans` (0..999), `warehouse_gloves` (0..99) and `warehouse_gear` (bounded text <=600), all NOT NULL defaults empty/zero. Existing gear codec plus validation rejects worn storage items or UUID shared between bag and storage. One optimistic version UPDATE writes both source and destination with other character data; no extra independent SQL writes. Java roundtrip verified. Real PostgreSQL migration/restart/outage NOT RUN; `tests/postgres_integration.py` now includes stack and UUID stored before process restart, then withdrawn before sale. Backup first; do not downgrade server while storing new state. Guest data RAM only.

## Merchant persistence
No migration 008: purchases and stack sales update existing `characters` gold, beans, gloves and gear fields together via the existing version-guarded save. Actual JDBC transaction and restart/outage acceptance remain P0; `tests/postgres_integration.py` adds acknowledged sale, purchase and purchased UUID restart verification. Local guest state is session-only.

## Migration 008 — stable glove identities
`glove_instances TEXT` nullable, max length 4200. Format `comma-separated bag UUIDs;worn UUID or empty;comma-separated stored UUIDs` (empty inventory `;;`). NULL indicates legacy row only. The first authenticated login reads counts and derives deterministic per-account, per-location, per-index UUIDs; writes encoded state and matching compatibility projections in existing optimistic-version UPDATE before WELCOME. Existing glove caps and counts preserved; no destructive SQL or schema replacement. New drops/purchases get random UUIDs. Read rejects duplicates, malformed data, or inconsistent count projections; cross-check against other equipment IDs in both bag and warehouse. Backup before migration; do not downgrade server on converted DB, because older binary may mutate counts without updating identities. Java tests verify legacy conversion, roundtrip, maximum capacities and mismatch rejection. PostgreSQL actual migration, restart, outage and transactional behavior remain NOT RUN. `postgres_integration.py` now asserts exact glove UUID across restart and warehouse transfer. Normalized item table/transaction IDs remain future work.

## Migration 009 — optional quests
Add `side_stage`, `side_harvested`, `daily_day`, `daily_stage`, `daily_kills`, all non-null default zero and bounded by SQL checks (stage 0..2, progress 0..3, day >= 0). Java record validates cross-field consistency. Preserve existing main quest fields and all gear. Existing version-guarded UPDATE saves optional quest stage/counters and rewards together; no additional DB dependency. Side quest claim persists across login; daily progress/claim persists until next server-local date. Guest session only. PostgreSQL real migration/restart/outage not run; integration scenario now includes accepted daily and claimed side reward before forced stop and one daily kill before another restart (run away from VN midnight). Backup DB before upgrading and use matched binaries; downgrade would not maintain optional quest data.

## Migration 010 — advanced public regions
`010_advanced_regions.sql` thay constraint map cũ bằng `characters_public_map_v2_check`: 0..5 hoặc map = 9+race và quest >=5; không lưu private home 6..8. Guard theo pg_constraint của bảng characters để chạy lại an toàn. Không thêm cột hay reset dữ liệu. Startup tự áp dụng sau 009; phiên bản cũ không tương thích bản ghi map mới nên phải sao lưu trước nâng cấp, không downgrade trực tiếp DB đã dùng map mới. `tests/postgres_integration.py` bổ sung hoàn thành chính tuyến, vào map 10, restart, login và quay về. Chưa thực thi SQL/JDBC thật.


## Migration 011 — refinement metadata
`refinements varchar(6000) NOT NULL DEFAULT ''`, sparse comma-separated UUID:rank. 134 trang bị tối đa (10+1+99 găng, 12+12 gear) => tối đa 5225 ký tự. Java kiểm tra rank 1..3, unique, ID thuộc inventory/worn/storage; rank 0 không lưu. Giá và rank ghi cùng một UPDATE có version guard. Tài khoản cũ mặc định +0; không đặt lại đồ/vàng. Đã thêm kịch bản PostgreSQL restart thực trong `tests/postgres_integration.py`, NOT RUN vì thiếu runtime. Sao lưu DB trước 011, không downgrade server khi có món đã nâng: bản cũ không hiểu metadata và có thể tạo rank orphan nếu bán đồ. Chưa normalized item SQL/transaction log hay schema constraint theo từng item.

## Migration 012
Add `regional_stage`, `regional_normal`, `regional_elite` with default 0 and range checks. Save within existing versioned character update alongside gold/potential. Java validates cross-field state. Backup DB before upgrading; do not downgrade after accepting regional quest. PostgreSQL restart test extended but NOT RUN.

## Migration 013 — forge stones
Additive forge_stones integer NOT NULL DEFAULT 0 CHECK 0..99. CharacterData and optimistic versioned UPDATE persist stones, gold and ranks atomically in one row. Existing rank/gear/quest/warehouse fields unchanged. Java roundtrip tested; actual SQL migration, positive stone persistence/restart and outage not verified. Back up before upgrading; old server ignores new rules, downgrade not supported.


## NPC-02 / ART-03 checkpoint
Không migration. Mask dẫn xuất từ gloveItems.worn và gear.worn. Java roundtrip PASS; PostgreSQL thực tế NOT RUN.


## ART-04
No schema or persistence changes. Migration level remains 013. No new database prerequisite.


## EQUIP-04 — Equipment Quality
014_item_quality.sql thêm characters.item_qualities text NOT NULL DEFAULT empty; map UUID:1 phân tách dấu phẩy, rỗng=Thường. Đọc xác thực theo toàn bộ UUID túi/đang mặc/kho; lưu cùng gold, refinements, gear, glove_instances, version. Sao lưu trước migration; không downgrade server khi đã có đồ Hiếm vì server cũ không prune metadata. QualityPostgresGate chỉ cho isolated DB, chưa chạy thực tế.


## ITEM-07 — Stone warehouse
Migration 015_warehouse_stones.sql thêm warehouse_stones integer NOT NULL DEFAULT 0 CHECK 0..999. forge_stones cũ giữ nguyên. Cùng optimistic UPDATE với túi/kho/rank/gold. Backup trước khi nâng cấp; không downgrade sau khi gửi đá. Gate StoneWarehousePostgresGate compile, actual PostgreSQL NOT RUN (isolated env missing).


## COMBAT-04A — Combat line of sight
COMBAT-04A has no schema/save format change. Rejected attack returns before any mutation or persist. All previous migrations remain required; P0 real DB not run.


## COMBAT-04B — True combat combo
No migration. Cast KI/cooldown and first impact persisted by existing optimistic save; each later impact uses same save/reward path. Pending combo intentionally RAM only and canceled on session close; never restored after restart or resume. Real PostgreSQL gate NOT RUN.


## ART-05 — Combat Animation & Effects
ART-05: No schema or persistence change; server and migration files byte-identical to True Combat Combo baseline.

## BOSS-01
No migration. Boss state lives in the room, resets on server restart. Existing character reward/quality/drop pickup paths persist rewards and picked-up inventory using the current schema; PostgreSQL gate not executed in this environment. Ground drops and boss respawn are not durable across process restart.

## MOB-04A
No migration or persistent mob state; vertical pursuit resets with room/server lifecycle. Existing schema unchanged. Loot remains on ground.


## EQUIP-05A — Exceptional equipment
No migration: item_qualities text from 014 stores UUID:2. Existing rows remain valid. Back up before upgrade; older server rejects quality 2, so no downgrade after obtaining exceptional gear without restoring backup. QualityPostgresGate extended for both grades; not run here.


## PET-01 — Companion foundation
Migration 016_companion.sql adds pet_mode integer NOT NULL DEFAULT 0 CHECK 0..2. CharacterData read/write uses same optimistic version as character. Existing rows default none; backup before migration. Restore validation, PostgreSQL gate source provided but DB not run. Guest data resume only.


## 017 — companion combat
Adds pet_hp (0..60, default 60), pet_ki (0..40, default 40), pet_xp (0..12, default 0), pet_ready_at (>=0, default 0). Old companion mode preserved. Persist with character version guard in one UPDATE; reward and pet XP together. No schema changes to other systems. Back up DB, use matching client/server, do not downgrade once progress exists. PostgreSQL gate source expanded; actual DB not run.

## PET-02B
No migration: assist mode, movement position and direction are transient session state. Existing companion mode and stats from migrations 016/017 retained. Automatic attack uses the same optimistic character save as manual attack. PostgreSQL execution gate still required; no real database validation claimed.


## PET-03A — Companion art and licensed assets
No migration or persistence change in PET-03A. Companion mode and HP come from existing persisted state; added public same-room presentation fields only. All 17 prior SQL files byte-identical.

Open model pass: no migration, all 17 existing SQL files byte-identical. Decorative variants are derived from the visible map and do not require persistence.

## 018_companion_training
Adds `pet_bracer` integer 0..3 and `pet_orb` integer 0..2, both default 0, NOT NULL, idempotent ADD COLUMN IF NOT EXISTS. Read/write via CharacterData and optimistic versioned UPDATE (45 parameters) with gold/potential and HP/KI/XP; no new table. Existing rows default untrained. CompanionPostgresGate extended for purchase/learn and login across connections. Java roundtrip passed; actual DB gate NOT RUN. Backup before migration and do not downgrade while saved training exists (old binary ignores training).

### Migration 019
`transform_ready_at bigint NOT NULL DEFAULT 0 CHECK (transform_ready_at >= 0)` persisted in same optimistic character UPDATE as KI. `transformUntil` is never saved. Back up DB first. Run TransformationPostgresGate against isolated test DB/JDBC; unverified in current environment.


## FUSION-01A
No migration. Reuses existing transform_ready_at (019), pet_ki (017), owner ki. Save all in existing optimistic version update; active state not stored. FusionPostgresGate verifies after restart, compiled but NOT RUN (missing DB config).


## PET-03C — Companion equipment expansion
Migration 020 adds nullable pet_bracer_id/pet_guard_id UUIDs, two non-null worn booleans and pet_guard rank 0..3. Existing positive-rank bracer with missing UUID gets deterministic md5(account_id + suffix)::uuid and worn=true; rerun only backfills missing IDs, does not re-equip intentionally removed items. Named cross-column CHECK enforces rank/identity/worn consistency and distinct IDs. New purchases use UUID.randomUUID(). AccountStore reads/writes all five fields, 51 bindings including optimistic version. Backup before migration; do not downgrade after new state is saved. Java projection passed, actual migration/DB not run. CompanionPostgresGate now exercises both items, UUID retention, removed state across connections; legacy backfill still needs DB validation.

ART-06B: no migration, no persistence changes. All existing SQL byte-identical.

## ART-07A
No new migration or persistence change; all 20 existing SQL files byte-identical. Database acceptance remains open.


## ART-07B.1 — native-first integration
ART-07B.1 client art only; no migration or stored-state changes.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

## BOSS-02B batch reward persistence
No new tables or migration. Existing character `version` CAS updates run inside `AccountStore.saveBatch`, a synchronized transaction with rollback on second-row or other SQL failure. All affected registered accounts are committed together before reward acknowledgement. On ambiguous commit the encounter is consumed and affected sessions revoked; fresh login reads actual committed balances. No persistent encounter ledger, offline rewards or loot; world restart semantics unchanged. Dedicated real DB gate: `python tests/boss_contribution_postgres.py` (creates two isolated accounts; tests second-row conflict rollback, successful commit and stale replay).

## Migration 025 — support cooldowns
Adds three nonnegative BIGINT timestamps default 0 (`support_heal_ready_at`, `support_shield_ready_at`, `support_regen_ready_at`). Existing rows retain resources and progression. AccountStore runs migration at startup and saves these fields with character resources/version; readCharacter restores them. Active shield is session-only. Compile and run SupportSkillsPostgresGate on a disposable PostgreSQL DB to verify migration and restart; not run in current environment. Backup before upgrade.

Migration 030_stat_training.sql: hp_rank and ki_rank default 0, 0–20; defense_rank default 0, 0–10. Replaces legacy 100 resource checks with calculated race-specific caps. AccountStore loads and saves these ranks in the same version-checked transaction as resources and potential. Existing data retains baseline caps at rank 0. Use matching server/client, back up before migrating; PostgreSQL gate not executed in development environment.

Migration 031_critical_training.sql: `critical_rank` defaults to zero, constrained 0–10. Loaded with the other stat ranks and saved with potential through the existing version-checked UPDATE (78 parameters). No HP/KI constraint changes. Run `CriticalTrainingPostgresGate --isolated-db` against a disposable PostgreSQL database with the JDBC driver and configured credentials; not executed in this environment.

Migration 034 adds `characters.deep_materials`, bounded 12 decimal stack counts encoded as CSV in ID order 28–39, default all zero. Saved in the same optimistic character update as output items and gold. SQL format check and Java count validation; tickets are deliberately not persisted. Run `DeepMaterialsPostgresGate --isolated-db` on disposable PostgreSQL with JDBC for restart and migration replay acceptance.
