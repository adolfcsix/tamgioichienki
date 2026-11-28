# Art Direction Guide

> Các đoạn trước checkpoint mới mô tả lịch sử Foundation/P0 cũ; trạng thái hiện hành nằm ở checkpoint Combat Fields cuối tài liệu và SESSION-STATE.md.
Pixel art chibi 2D, đọc rõ silhouette, palette riêng ba hệ, viền tối, lọc nearest, viewport logic 640x360. Sprite nhân vật 32 px, hiển thị 48 px theo nền tảng cũ; cần nghiệm thu độ sắc nét và tỉ lệ thực tế. Ba palette làng khác nhau, nền cuộn parallax đơn, terrain atlas 32 px. Không lấy tài nguyên NRO.

Atlas hero0..2: cell 0 idle, 1–2 walk, 3 airborne, 4 strike, 5 trạng thái HP=0. Đó là 6 khung tư thế, chưa phải 6 hoạt ảnh hoàn chỉnh. hit: 8 khung (khung cuối trống chủ ý); bolt: 6 khung. FX bật khi server gửi FX; client giới hạn 48 hiệu ứng đồng thời. Terrain: 2 cell top/soil; mặt đất phẳng, chưa TileMap/collision đa tầng.

Cần tiếp: character turnaround, walk 6–8 frame, run, takeoff, flight, landing, attack wind-up/recovery, death; animation quái/NPC; nền 3 tầng có seam, map tiles thực, audio; kiểm tra bằng Godot và chơi thực tế. Asset generator hiện là pixel art thủ công bằng code, chưa đạt art production.

## Đợt account/progression
`near0..2.png`: transparent 320×180 foreground, camera factor 0.55 so với nền xa 0.22; cây tán pixel phân lớp và bụi cỏ theo palette mỗi hệ. `mentor.png`: 2 cell 32×32, trưởng làng có tóc/bộ áo/gậy riêng; `gate.png`: 4 cell 32×36, cổng đá và năng lượng động. HUD HP/KI bar và bảng tu luyện. Preview chỉ là compositing ảnh PNG, không phải screenshot Godot. Đã xem trực quan và kiểm deterministic; chất lượng còn prototype, chưa có tilemap thật, animation chiến đấu đầy đủ, nền đa bản đồ hay âm thanh. Cần tránh tái sử dụng cùng bố cục giữa mọi map ở đợt sau.

## Signature Skills
Thay asset mob.png tĩnh bằng mob0..2.png (4 × 48×32, chân neo y=30); sinh vật theo palette vùng, biến thể sừng/lá/tinh thể. Signature0..2.png (6 × 48×48), vệt Liên kích, vòng Sinh lực, xung Tinh phá. Sinh lực hiển thị lượng HP thực tế đã hồi từ server. Mỗi cell được vẽ riêng, atlas ghép sau để tránh bleed. Asset pipeline deterministic, không đưa code Pixi/PixelFX hoặc tài nguyên ngoài vào. Đã xem ảnh atlas, còn prototype, chưa quan sát trong Godot, chưa có sprite walk/attack của quái hoặc sprite nhân vật nâng cấp ở đợt này.

## World & Interface
Original low-resolution pixel RPG direction: emerald/slate surfaces, warm gold edge, cream lettering, red HP and blue KI, HUD compact at top and edge action buttons. No corporate dashboard. Theme centralized in `client/game_theme.gd`; all current panels/buttons/fields/menus use it. Preview race atlas, map strip and quest progress come from state (login preview is decorative and not the stored account's identity). Hero 32×32 ×12 frames; standing feet y=31, air frames tucked. Decorative regional props 48×48 ×3 (shrine, standing stones, flowering tree), non-interactive. Revised background ridge shapes; parallax and texture filtering preserved. `scripts/preview_world_art.py` creates an asset composition only, not Godot screenshot. Human playtest and pixel-perfect review on PC/mobile not yet possible. Next: dedicated TileMapLayer data, distinct six map compositions, NPC/monster animation states, actual game screenshot review, larger visual asset variety.

## Combat Fields
`field0..2.png`: atlas 192x48 RGBA, 3 cell 64x48 neo y=47; đồng cỏ: bia đá, vòm đá đổ, hoa; rừng rêu: gỗ mục/nấm, vòm phủ rêu, cây thấp; thung lũng: cụm khoáng vật, vòm đá, cỏ khô. Không nhầm vòm trang trí với cổng tương tác có năng lượng động. Map chẵn dùng decor cũ, map lẻ dùng field mới. Quái đổi hướng và nhịp frame theo state; tint ấm và dấu ! báo windup; nội suy x nhằm giảm giật snapshot. Preview ghép PNG đã xem, không phải runtime screenshot; chuyển động vẫn dùng 4 frame quái cũ, chưa có animation attack chuyên biệt, full TileMapLayer hay art final.

## Solid Terrain & Monster Motion
`mob0..2.png` expanded 4 → 12 cells, 48×32 each, bottom alpha bounds y=31 exclusive. Indices 0–3 locomotion, 4–5 anticipation, 6–7 strike, 8–9 recoil, 10–11 defeat. Independent nearest-neighbor silhouette deformation and tint from existing original artwork, no third-party asset. `preview_mob_poses.py` generates contact sheet; inspected, not in-engine capture. Solid islands use existing terrain textures with clear bottom edge; minimap includes blocks. Art still prototype, needs hand-authored action poses, separate species silhouettes, cave/terrain art and runtime review.

## Skill progression UI
Retain existing world palette and art, enlarge centered details panel within 640×360 logical viewport. Display skill rank, KI cost, damage/heal and mentor/training requirement beneath current character stats. Locked signature state uses text, not color alone; disabled controls reflect snapshot checks. No new sprites; no runtime screenshot, visual acceptance NOT RUN.

## Inventory slice
Original 48x24 RGBA atlas, 2 cells of 24x24 (bean, leather training glove). Pixel-nearest, common center, no external art. Item on ground uses same icon as bag; other owners dimmed and owned drop has G marker. Existing palette/theme retained, bag enlarged with separate gear column. Asset preview inspected (not a Godot screenshot); runtime layout/contrast/touch not accepted.

## HOME-01 art
Original regional house facade atlas 3×64×56 and tree atlas 6×48×56 (level 1–3 × empty/fruiting). Same foot anchor y=55, nearest filtering, distinct silhouettes/states, original procedural assets; house is decorative. Reserve old first village decoration slot at x125 for home/garden. Tree panel appears only in interaction radius, hidden with bag modal, existing theme. Preview inspected (not a Godot screenshot); visual gate pending. Art remains prototype quality.

## EQUIP-02 asset and interface
Expand `items.png` from 2 to 6 original RGBA 24x24 cells, fixed order bean/glove/shirt/trousers/shoes/radar, old indices unchanged. Distinct silhouettes, muted green/blue/leather and golden highlights. 15 cell selection view, icon count or E marker, item details and actual contextual command; same theme as training. Preview is asset montage only; visual UI/PC/touch acceptance pending Godot. No wardrobe character overlays yet.

## Quest & Inventory UI
Preserve the existing pixel-art atlas and theme. Gear details have three contextual actions (use/wear, sell, discard); display confirmation with item name and server price, forbid disposal of worn equipment. HUD extends quest text; existing panel status displays server outcome. No new art, no runtime visual acceptance.

## Private garden and journal
Reuse original three regional house/tree atlases, parallax and terrain palettes. Private scene removes public NPC and portal and labels the home exit; map badge distinguishes private instance. Journal follows game_theme panel, compact stage list and condition-based action; use controls/modal rules. No new sprites and no Godot screenshot or visual sign-off.

## Warehouse UI
Reuse existing game theme and item atlas, 15-cell grid, distinct Bag/Kho riêng tab and numeric quantity selector for stacks. No new sprites or visual sign-off; actual layout, focus and touch need Godot runtime review.

## Merchant sprite
Original ochre-vest, green-turban merchant with trading satchel; 2 × 32×32 RGBA idle frames, shared foot anchor at row 32, nearest filtering. Distinct silhouette from mentor. Existing theme reused for NPC modal, catalogue and confirmation. Asset preview inspected only, no Godot visual sign-off.

## ITEM-06 UI continuity
Reuse current six item atlas icons and existing theme. Inventory shows actual instances in 15-cell pages, short UUID suffix in tooltip for differentiation, worn E marker, page controls under grid. No new art, no visual sign-off; full inventory/warehouse pagination, clipping and touch need actual Godot observation.

## QUEST-04 journal
Reuse existing game theme, existing 496×270 journal panel with toggle between main and optional quests; separate side/daily action buttons and progress/reward/time text. No new sprites. Check clipping, modal focus, PC and touch, tab switch, disabled claim, and midnight refresh in actual Godot before visual acceptance.

## MAP-02 — Art set
Ba bộ riêng gồm sky/ridge 320×180, near layer 320×180, terrain 64×32, props 3×64×48, mob 12×48×32, 15 PNG tổng. Hẻm Gió: đá xám lam/vàng đất; Rừng Linh Mộc: xanh lục; Vực Tinh Thạch: tím lam. Quái mới có silhouette sừng, mộc vệ và giáp tinh thể; cùng anchor y=30 và thứ tự pose 0–11 hiện có. `scripts/advanced_assets.py` tạo gốc bằng Pillow, `scripts/create_assets.py` gọi generator; `scripts/preview_advanced_art.py` ghép tài nguyên, không phải ảnh engine. Preview đã quan sát, chất lượng prototype, chưa visual sign-off.


## Forge checkpoint
NPC thợ rèn và đe độc lập, 48×32 px mỗi frame, 2 frame x96 atlas, outline tối, tạp dề xanh xám, búa giơ/đập và tia lửa pixel. Tạo nguyên bản bằng script, hiển thị 72×48 ở x850. UI dùng theme hiện hữu, rank trong ô và mô tả, nút cường hóa tại NPC, dialog xác nhận. Preview là asset composition, không screenshot Godot. Chưa có sprite ngoại hình theo món, phẩm chất hoặc glow cường hóa.

## Elite readability
Reuse original regional atlas, gold ring, warm tint and explicit Tinh anh label. No new sprite or asset; dedicated silhouettes and actual Godot visual acceptance remain open.

## EQUIP-03B
Amber faceted stone icon, original 24x24 RGBA, seventh cell in items.png. Six old cells retained unchanged. Generated by create_assets.py, deterministic and visually inspected standalone; no runtime screenshot.


## NPC-02 / ART-03 checkpoint
specialists.png 4 frame 32x32, 2 frame/NPC. equipment0..2.png mỗi atlas 384x160, 12 cột tư thế, 5 hàng găng/áo/quần/giày/rada. Lớp pixel tạo từ sprite gốc, không tràn alpha. 165 lớp sống nonempty; tư thế chết chỉ một số lớp đổi màu. Preview offline không phải screenshot engine.


## ART-04 — elite silhouettes
Cliff beast: wing, tusks, gold plate; guardian: crown, root gauntlets, bright core; crystal shell: faceted armor and core. 12 poses, native 48x32 pixel cells, common foot anchor at y=30. Ground stripe, name and star signal elite without relying on color alone. Source atlas preview inspected; actual Godot scene NOT RUN.


## EQUIP-04 — Equipment Quality
Đồ Hiếm có tint xanh lam ô hành trang, tên [Hiếm], dòng bonus +2 và viền xanh quanh loot; nhãn Hiếm · G giữ phím nhặt hiện có. Không tạo sprite mới, không đổi atlas, cần nghiệm thu trực quan Godot.


## ITEM-07 — Stone warehouse
No new sprite or asset; retain existing stone icon, stack count and warehouse UI. Cap-aware quantity control and zero stock disable; actual Godot visual check remains open.


## COMBAT-04A — Combat line of sight
No new art or FX; client shows localized blocked-hit feedback. Line-of-sight follows existing solid geometry, not decorative pixels. Future ART-05 should ensure visible projectile paths match server rays; current attacks remain instantaneous.


## COMBAT-04B — True combat combo
Reuse hit atlas for each confirmed impact, shorter 0.20s effect, individual damage label and strike index; signature button shows progress. No new sprites. Godot visual gate still open.


## ART-05 — Combat Animation & Effects
ART-05: original procedural contact/recovery silhouettes, matching gear mask, warm two diagonal strikes and final shock ring; blue standard, green healing, purple heavy directional projectile. All 55 pre-existing PNGs unchanged. Nearest-neighbor preview generated and inspected; not runtime screenshot. Atlas frame sizes: combo hero 32x32, impact 48x48, projectile 40x32.

## BOSS-01
Original procedural stone sentinel, armor facets and warm core, 12 poses, 64x48 cell, consistent ground anchor. Phase 2 warm tint; distinct HP/name and ground windup line. Existing 59 PNG files byte-identical to previous release; preview inspected; actual Godot import, presentation and readability remain NOT RUN.

## MOB-04A
Reuse all existing mob atlases. Feet anchor, health, telegraph, selection marker and FX destination follow interpolated position. No new airborne pose. Actual engine visual verification remains open.


## EQUIP-05A — Exceptional equipment
Tinh phẩm purple border and textual grade; existing armor icon/overlay retained. No PNG changes. Godot render acceptance open.


## PET-01 — Companion foundation
PET-01 reuses existing hero idle/walk atlas at 34px with green tint and label Đệ tử; no new PNG. Passive companion uses owner coordinates with bounded horizontal offset. Distinct original companion art, airborne animation and actual Godot visual review remain open.


## PET-02A
Reuse existing small companion hero atlas, attack pose frame 8, direction based on PETFX, and existing hit particles. Own status panel shows HP/KI, level, attack and XP. No new PNG, no independent pet death animation or runtime visual acceptance.

## PET-02B
Existing companion atlas and PETFX reused. Tuple direction follows independent ground movement. Client adds opt-in button within the existing details panel, no palette change; actual Godot rendering not verified. Separate original companion sprite remains PET-03.


## PET-03A — Companion art and licensed assets
Original dedicated 32x32 companion art for three races, 12 cells each (idle, movement, air, strike, recovery, rest, defeat), same standing foot anchor. MIT-derived PixelFX butterfly: 24 frames in 8x3 atlas of 128x88 cells; visual-only world model. MIT-derived PixelFX heal: 8 frames, 64x64, shorter local green hoop/heart overlay on confirmed healing. Both are adaptations, not unmodified upstream exports. See third_party/pixelfx/NOTICE.md and LICENSE.

### Open-source assets: controlled derivatives
Maintain separate upstream provenance, project-specific palette and accessory modifications, nearest filtering, fixed anchors and clip timing. The traveller and slime currently have three regional variants and four timed slots each (three unique poses; repeated rest intentionally preserved). Orb 24 distinct 96x80 cells, 8 columns x 3 rows, 2.4 s loop. Keep original combat art and existing assets intact. Model/FX visual quality requires in-engine review; static preview only this round.

## PET-03B
Reuse `pixelfx_arcane_orb.png` for manual Linh cầu cast from pet to target over 160ms presentation, then existing hit atlas. Original portal display unchanged; FX not an actual delayed damage projectile. 24-cell 96x80 atlas already validated, no new image or source import. Bound bracer is represented in panel by rank and effective damage, not a new sprite layer. Real Godot visual check open.

### Ascension visual language
Gold/copper Human, mint/forest Green, lilac/violet Stellar. Recolor original hero and combo palettes without changing alpha or anchors; 12 aura frames per race in 80x80 cells, behind actor/gear. PixelFX charge-up port is a reduced repeating inward ring/streak effect, not full upstream cast; no upstream dummy/font.


## FUSION-01A
Four fusion palettes on existing hero/combination atlases, no new skeleton. Reuse PixelFX orb and charge aura while fused, keep exact original alpha anchors and equipment layer alignment. Details bottom controls rearranged to remove pre-existing transformation/assist overlap. Actual Godot display not verified.


## PET-03C — Companion equipment expansion
Original companion_gear.png 384x64, two rows by 12 32x32 poses; gold wrist cuffs and teal chest guard share the established companion silhouette for three races; standing, running, attack, resting and prone poses inspected in composite preview. Some torso cells deliberately repeat. No upstream art imported this milestone. Previous PixelFX/Agent Sprite Forge derivatives and attribution preserved.

## ART-06B
Forest frog: PixelFX body/eye math and squat/rotate shading, forest leaf crest, ochre throat and compact tongue strike. Crystal slime: retained Forge layered PixelSpec, original crystal carapace, purple palette, different squash/stretch and crystal strike. Preserve horizontal origin and foot line, nearest filtering and existing warning/HP overlays. Static contact sheet visually inspected; live Godot playtest not run.

## ART-07A — articulated character rig
Three races x three forms x eighteen 64x64 frames in `rig_heroes.png`; 45 gear rows x eighteen cells in `rig_equipment.png`. Original chibi side-facing anatomy using upstream pivot and hip-cycle data, analytic two-link leg positioning, independently articulated limbs and pose-dependent visibility tags. Atlas anchor [32,60], drawn at 0.8 world pixels/pixel with 48 world units from top to anchor, same facing and existing authoritative Y. Each form has its own gear mask (defeat rotation and hair geometry can differ). Radar can be occluded by front arm. Normal frames 0–11; combo 12–17, currently only race0 combo used. Login and HUD use same atlas. Legacy art retained for reproducibility, no longer loaded by main client. Static preview inspected; not a live engine capture. Next refine pose timing, gait, silhouette, wind-up and recovery with actual engine visual review.


## ART-07B.1 — native-first integration
ART-07B.1 native-first: preserve existing licensed models and motion; vary palette, scale, anchor and gameplay mapping as needed. 128x32 laser bolt, 15 frames per row, origin 108,16; three race palettes. Flight time remains 0.16 s (source cycle compressed from 0.5 s).

ART-07B.2: Original MIT native rig, source idle and walk clip timing, regional palette only. 64px cells at y=59 pivot, rendered 56px in world for trainer/traveller. No player art replacement until native combat and equipment clipping pass.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

ART-07C.1 candidate uses original SVG geometry from Agent Sprite Forge, nine regional/state palettes and a common ground anchor (32,59); no redrawing. The source silhouette is shared between races/forms, with palette and existing aura differences only. All five equipped layers are composited from the same transformed source slots. Preserve existing model by default until gameplay visual comparison; do not claim final distinct race anatomy.

## ART-07C.2C — Native movement and charge candidate
The pinned PixelFX `src/fx/lightning/charge-up.js` (blob ef7c5201698fa75c0bc0ebd9abd4aad5cf238513) and `src/fx/impacts/heavy-landing.js` (blob 673802dfca343b212b8720838b4776998b8e4bcc) supply original pose constants and act excerpts under `third_party/pixelfx/native/src/acts/`. These are source excerpts, not entire effect modules. The existing `poseAt` sampler and Agent Sprite Forge SVG/IK adapter bake 24 columns x 9 body rows and 45 gear rows into native_motion.png and native_motion_gear.png (216/1080 cells). Release columns 0..11 (4 preparation, 8 playable); landing columns 12..23 (2 preparation, 10 playable). No new source pose keys or geometry. Fixed ground anchor; root movement and hit-stop not applied. Preparation and fall samples are review-only. The client tracks confirmed transitions between same-room authoritative snapshots; on normal-to-active form transition while stationary on a surface, play release columns 4..11 for 600ms. On downward airborne-to-surface transition while stationary and alive, play landing columns 14..23 for 300ms. First sight, room entry, unchanged form and resurrection do not replay; movement, attack FX, death, form change, disconnect and room changes cancel. Attack takes precedence. No movement lock, no charge mechanic, no floor damage or new effect visuals. Compatible flight/jump human clips were not found in the inspected pinned sources; existing poses remain. The old candidate flag remains off by default. Actual Godot gate not run (missing executable), PostgreSQL not run (isolated config/JDBC missing); original upstream CLI not run. The added native_motion_smoke.gd covers imports, transition/cancellation and frame bounds when a Godot 4 executable is available. Do not promote candidate until visual runtime acceptance. Next: close ART-07C engine acceptance when environment exists; proceed to BOSS-02 as next gameplay milestone, then WORLD-02 and ART-08. No invented flight animation just to fill a roadmap entry.

BOSS-02A keeps the existing sentinel silhouette. The radial warning is gameplay geometry, drawn at the exact server radius in feet coordinates, with a countdown arc and a distinct brief impact ring. Impact spark uses the already licensed and imported `native_hit.png` mirrored at the center; no newly authored sprite or upstream source. Engine visual review remains required.

### BOSS-02C.1 — boss phase art and source-derived Ground Slam
Existing stone sentinel geometry retained, with independent phase palette rows in `boss_phases.png`; `boss_ground_slam.png` bakes selected PixelFX Ground Slam wave functions (`frontCrescent`, `band`, source ring/front timing) using the existing offline renderer. See `third_party/pixelfx/NOTICE.md`. The 12 sampled frames are displayed over the existing 250 ms impact stage, not a new damage event. Exact warning radius, encounter phases, HP, loot, rewards and SQL unchanged. No new stone model or additional boss skill claimed. Evidence `docs/evidence/boss02c/`: 89 Java, 14 TCP, 41 asset PASS groups (39 exit-0 suites). Godot import gate and PostgreSQL gate remain NOT RUN. Next: review any compatible upstream guardian model and skill improvements, then WORLD-02; do not introduce a new model just to meet a milestone. Native Player remains default off.

## ART-08A frontier composition
Maps 12–14 have a 0.38 parallax layer between far and near, tinted existing scenery and distinct prop placements. PixelFX butterfly remains cosmetic. No new hand-drawn source asset. See ART-08A-FRONTIER-SCENERY.md for limitations and acceptance.
