# Kiểm toán tham chiếu — đợt P0 session/combat

Đã nạp Design Game Studio: get-started → game-from-idea → improve-existing-game → build-godot, build-multiplayer-game, asset-pipeline. Thực thi trong một phiên, không có nhóm agent chạy độc lập.

| Repository và tệp đã đọc | Quan sát | Quyết định |
|---|---|---|
| https://github.com/patch-gg/pixelfx/blob/main/src/fx/impacts/hit-flash.js (blob 60531d91ee66d5bafa9d0850a62c7244fde7628f), src/core/index.js (14b3144cb33068271221f1766994b627660d5d93), package.json | Metadata kích thước, thời lượng, origin, fps, pose và hit beat; renderer JS tách core/effect; MIT, xem LICENSE. | Tạo atlas gốc riêng, kích hoạt theo FX được server xác nhận, không nhập JS hay code upstream. |
| https://github.com/blendi-remade/sprite-sheet-creator/blob/master/app/page.tsx (39086993692dba4cb8a88299f389923a1ba9700c), app/components/PixiSandbox.tsx (6581c2f4a701116cd1b830dc16c8b6b27c1c4b58), package.json | Next 14, Pixi 8, React 18, fal.ai; bounding box alpha, walk/jump/attack/idle, layer parallax; LICENSE trả 404. | Chỉ học phương pháp; không chép, không tích hợp fal.ai, không phát sinh chi phí. |
| https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/CLAUDE.md (7f182c9bf9748f88a8e3e720d8fd67aae454e644), project.yaml (4070ab9a287e6d56d594ce866b00433414752437), .claude/docs/coordination-rules.md (b0ec85c33fdfc0c059673e5bd184c80481fedd33) | Cấu hình trung tâm, checkpoint, phân vai và trách nhiệm, test/evidence; repo công bố MIT. | Dùng checkpoint, backlog và bằng chứng; không cài Claude runtime/hook, không tuyên bố có nhóm agent. |

Đọc file qua GitHub; git clone trong container thất bại DNS. Đây là kiểm tra các tệp đại diện thực tế, chưa audit toàn bộ commit tree, chưa chạy tool upstream. Không có mã/tài nguyên bên thứ ba được nhập vào bản này. Khi tái sử dụng MIT sau này phải lưu notice và kiểm tra giấy phép từng asset.

## Đợt tiếp theo
Đọc lại audit của ba repo ở checkpoint; không clone được do DNS tại môi trường hiện tại. Áp dụng phương pháp PixelFX tách frame/event (giữ hit/bolt cũ, gate animation riêng); Sprite Sheet Creator tách foreground parallax, frame dimension/alpha và animation state (không chép source); Claude Code Game Studios duy trì ADR, checkpoint, test evidence, acceptance gates. Không nhập code hoặc asset bên thứ ba, không thay engine, không gọi API trả phí. Nạp get-started, improve-existing-game, build-godot, build-multiplayer-game, asset-pipeline, debug-game. Không có subagent riêng.

## Signature Skills
Tái sử dụng kết quả audit có blob SHA phía trên; không tải hay chép upstream mới. PixelFX: tách palette/atlas, sự kiện authoritative và thời lượng effect. Sprite Sheet Creator: frame grid riêng, foot anchor, kiểm alpha và cell; không có mã upstream. Claude Code Game Studios: checkpoint, ADR-07, gate PASS/NOT RUN và log có exit code. Design Game Studio đã nạp get-started, improve-existing-game, build-godot, build-multiplayer-game, asset-pipeline, game-design. Không có nhóm agent chạy riêng.

## World & Interface — direct source review
- https://github.com/patch-gg/pixelfx/blob/main/src/core/act.js blob `731e56c89512650bb56dcc9318e495a2b14dd85e`: quantized pose cadence, interpolated translation, attack recovery track. Applied concept only: 12-frame hero atlas with idle/walk/air/strike/recovery/defeat, FX authoritative. No code copied.
- https://github.com/blendi-remade/sprite-sheet-creator/blob/master/app/components/PixiSandbox.tsx blob `6581c2f4a701116cd1b830dc16c8b6b27c1c4b58`: separate frame bounds and parallax layers; used existing independent asset pipeline and anchors. License unresolved, no copied code/assets.
- https://github.com/Donchitos/Claude-Code-Game-Studios/blob/main/.claude/docs/coding-standards.md blob `0507fbf46933f86f13c7403c17cac2776f4c7c7d`: ADRs, evidence per story and actual screenshot required for visual completion. Applied gate policy; art composition is not runtime acceptance. No Claude agent runtime.
- Design Game Studio loaded: improve-existing-game, build-godot, game-art-direction, asset-pipeline. Prior audit license decisions unchanged; no full upstream tree audit or upstream code execution.

## Combat Fields checkpoint
Tiếp tục sử dụng hồ sơ trực tiếp đã đọc ở World & Interface: PixelFX `act.js` (nhịp pose/anticipation), Sprite Sheet Creator `PixiSandbox.tsx` (cell/anchor/parallax), Claude Code Game Studios `coding-standards.md` (gates/ADR). Áp dụng độc lập: windup server + visual intent, interpolation client, asset atlas riêng map, unit/TCP tests, evidence. Không fetch lại HEAD upstream trong đợt này, không sao chép mã hoặc assets, không thêm dependency; quyền Sprite Sheet Creator vẫn chưa xác minh. Design Game Studio đã nạp improve-existing-game, build-godot, build-multiplayer-game, game-art-direction, asset-pipeline. Không dùng subagent độc lập.

## Solid Terrain & Monster Motion
Retained prior direct-source audit (PixelFX `act.js` for anticipation/strike/recovery cadence; Sprite Sheet Creator `PixiSandbox.tsx` for cell/anchor; CCGS `coding-standards.md` for evidence). Applied concepts independently; no new upstream fetch in this increment, no copied code/assets or new dependencies. Skills loaded: improve-existing-game, build-godot, build-multiplayer-game, asset-pipeline, game-art-direction. No separate agent runtime.

## Skill progression checkpoint
Applied prior audited source findings: PixelFX authoritative FX/presentation separated from rank logic; Sprite Sheet Creator existing atlas/anchor conventions unchanged; Claude Code Game Studios evidence, GDD/ADR and tests before claiming done. No fresh upstream fetch, dependency, code or asset import. Loaded Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot and debug-game. No separate agents. Small changes preserve current architecture.

## Inventory checkpoint
Retained earlier audited upstream paths: PixelFX act.js (separate confirmed combat from rendering); Sprite Sheet Creator PixiSandbox.tsx (consistent atlas cell dimensions, anchor, alpha); Claude Code Game Studios coding-standards.md (ADR, actual test logs, visual gate). No fresh upstream fetch or code/assets/dependencies imported. Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot, asset-pipeline loaded. No independent subagents.

## Recovery Garden checkpoint
Retained earlier direct source inspection of PixelFX act.js (visual state follows authoritative event), Sprite Sheet Creator PixiSandbox.tsx (atlas cell/anchor), Claude Code Game Studios coding-standards.md (test/visual evidence). No fresh upstream fetch, imported code/assets or dependency. Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot, asset-pipeline loaded. No independent subagents.

## Expanded gear checkpoint
Design Game Studio skills read: improve-existing-game, game-design, build-multiplayer-game, build-godot, asset-pipeline. Existing audited PixelFX act.js (confirmed state vs display), Sprite Sheet Creator PixiSandbox.tsx (stable atlas cells), Claude Code Game Studios coding-standards.md (verification gates) inform implementation. No fresh upstream fetch, copied code, dependencies or separate subagents.

## Quest & Inventory checkpoint
Kế thừa các blob đã đọc ở đợt trước: PixelFX (act timing), Sprite Sheet Creator (atlas/frame bounds), Claude Code Game Studios (separation, acceptance evidence). No upstream code/asset copied, no fresh commit audit this iteration. Design Game Studio loaded improve-existing-game, game-design, build-multiplayer-game and build-godot.

## Private Home & Journal
Loaded improve-existing-game, game-design, build-multiplayer-game, build-godot, debug-game. Reused recorded upstream research (PixelFX, Sprite Sheet Creator, Claude Code Game Studios); no fresh upstream audit, dependency, code or asset imports. Existing original atlas retained. No independent agent execution.

## Warehouse checkpoint
Inherited prior verified PixelFX, Sprite Sheet Creator and Claude Code Game Studios research. No upstream code/assets imported and no fresh commit audit in this round. Applied modular responsibility and evidence-first gating; keep visual stories open without actual runtime screenshots.

## NPC/shop checkpoint
Reuses prior research of PixelFX, Sprite Sheet Creator and Claude Code Game Studios (atlas/state separation and evidence-driven gates). No new upstream source retrieval, code import or dependency this iteration. Merchant sprite generated by project script.

## ITEM-06 reference continuity
Existing audited PixelFX, Sprite Sheet Creator, Claude Code Game Studios findings are retained (no fresh upstream fetch this phase). Apply verification-driven development and minimal changes; no dependency or upstream asset/code import. No new visual asset pipeline change.

## QUEST-04 reference continuity
Inherit previously audited PixelFX, Sprite Sheet Creator and Claude Code Game Studios sources and evidence-first workflow. No fresh upstream commit audit, dependency or code/asset import this round; no new art production. Apply data-driven rule constants, isolated optional quest state and focused acceptance tests.

## MAP-02 reference continuity
Kế thừa kết quả đọc `patch-gg/pixelfx` act/pose timing, `blendi-remade/sprite-sheet-creator` PixiSandbox frame anchor/parallax, `donchitos/claude-code-game-studios` coding standards and retained evidence from earlier checkpoints. Không fetch lại upstream HEAD trong đợt này, không copy mã/tài nguyên, không nhập runtime/framework/dependency.


## EQUIP-03A reference continuity
Kế thừa nghiên cứu đã xác minh PixelFX, Sprite Sheet Creator và Claude Code Game Studios (pose timing, fixed frame anchor, verification-driven changes). Không fetch lại upstream HEAD trong đợt này, không nhập mã/tài nguyên/dependency ngoài. Skills used: improve-existing-game, game-design, build-multiplayer-game, build-godot, debug-game.

## QUEST-05 checkpoint
Prior PixelFX, Sprite Sheet Creator, Claude Code Game Studios source review retained; no new upstream fetch or imported code/assets this round. Applied existing state/evidence workflow and visual state cues.

## EQUIP-03B
Retains previously inspected PixelFX, Sprite Sheet Creator and Claude Code Game Studios findings. No new upstream fetch, no imported code/assets. New icon generated in existing pipeline.


## NPC-02 / ART-03 checkpoint
Kế thừa kết quả đọc PixelFX (pose/frame), Sprite Sheet Creator (anchor/atlas), Claude Code Game Studios (evidence). Không fetch upstream mới hoặc nhập code/assets. Skills: improve-existing-game, build-multiplayer-game, build-godot, asset-pipeline.


## ART-04
Reused prior recorded PixelFX pose timing, sprite-sheet-creator frame anchor findings and Claude Code Game Studios evidence practices. No new upstream audit, source imports or external assets.


## EQUIP-04 — Equipment Quality
Tiếp tục kế thừa kết quả source review PixelFX, Sprite Sheet Creator, Claude Code Game Studios từ các checkpoint trước; không fetch upstream mới, không nhập code/assets ngoài. Áp dụng 4 skill Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot.


## ITEM-07 — Stone warehouse
Reused recorded PixelFX, Sprite Sheet Creator, Claude Code Game Studios findings; no new upstream fetch, source imports or dependencies. Skills improve-existing-game, build-multiplayer-game, build-godot.


## COMBAT-04A — Combat line of sight
Reuse previously reviewed PixelFX, Sprite Sheet Creator and Claude Code Game Studios findings; no new upstream audit or imported assets/code. Targeted geometry and regression evidence follow existing guidelines.


## COMBAT-04B — True combat combo
Previously reviewed PixelFX, Sprite Sheet Creator and Claude Code Game Studios findings reused (timed poses, per-impact evidence). No upstream fetch or asset/code import. Skills improve-existing-game, game-design, build-multiplayer-game, build-godot.


## ART-05 — Combat Animation & Effects
ART-05: reuse prior documented PixelFX timing/pose research, Sprite Sheet Creator frame-anchor principles, Claude Code Game Studios evidence process. No upstream code or assets imported; upstream commits not re-audited.

BOSS-01 reuses established PixelFX pose/anchor and Sprite Sheet Creator atlas workflow, Claude Code Game Studios acceptance discipline. No new upstream review, code or assets imported.

## MOB-04A
Reuse previous PixelFX timing/anchors, Sprite Sheet Creator alignment and Claude Code Game Studios verification findings. No new upstream commit review or imported code/assets in this milestone.


## EQUIP-05A — Exceptional equipment
EQUIP-05A reuses established PixelFX, Sprite Sheet Creator and Claude Code Game Studios findings; no upstream re-audit or imported code/assets.


## PET-01 — Companion foundation
PET-01 reuses established research of PixelFX, Sprite Sheet Creator and Claude Code Game Studios (no new upstream inspection or imported code). Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot read this round.


## PET-02A
Retained previously reviewed PixelFX timing, Sprite Sheet Creator anchor and Claude Code Game Studios evidence principles. No upstream re-audit, no imported source or assets.

## PET-02B
Prior audited references reused (PixelFX pose timing, Sprite Sheet Creator atlas conventions, Claude Code Game Studios verification); no new upstream audit or third-party code/assets imported. Used Design Game Studio improve-existing-game, game-design, build-multiplayer-game, build-godot workflows. Surgical scope: no new dependencies or database migration.


## PET-03A — Companion art and licensed assets
PET-03A: fetched PixelFX LICENSE (blob 74eff5d22b4195a2b1690d1c769fd5f2537e7cf6), NOTICE, README, butterfly.js (ebb916c077997a34d948548b7680676e69a38530), heal.js (b6640aeffdc0d855bb6afe9ac2724f67646e3349), via GitHub on 2026-11-27. MIT code/effects; Patch Pixel font excluded. Adapted exact wing geometry, fold/path and wing-color logic, and heart mask/outline plus hoop/mote design; Pillow offline renderer. No upstream JS runtime. Sprite Sheet Creator and Claude Code Game Studios earlier findings retained; no new upstream audit of those two. No unverified assets imported.

## Licensed model and FX audit — open models
- PixelFX tree `5294518ce7c72e48b6100a744596e0acf57f2826`; MIT LICENSE blob `74eff5d22b4195a2b1690d1c769fd5f2537e7cf6`, NOTICE blob `bd049df57f92b448b6b106e0fc01fc71cbdb8dd2`. Direct reduced Python port of `src/fx/arcane/arcane-orb.js` blob `ed84392d5cda7e6eb8bdabf24c8b63b98a721570`; retains orbit projection, bead/spiral timing and pulse, replaces painter/palette. Also inspected `critters/wisp.js` `64e55041da44c6ca073ee889a067d5eb03f133fb`, `lightning/charge-up.js` `ef7c5201698fa75c0bc0ebd9abd4aad5cf238513`, `spawn/poof.js` `21beaeee7a5b83d79bae533862b967f901312956` — candidates, not shipped. No font or runtime JS.
- Agent Sprite Forge tree `25203d03900b46b444bdd72a75768c33d1895ad6`, MIT LICENSE `5c7720b24e8d24177847e32f8fa498328167f6ba`, third-party notices `9b8c90dcba919beab1a875e184fa6aacf5fd3ef1`. Reused selected actual PixelSpec layers, poses, offsets and timings from slime `9897e7b0be11ded1358f3d8ae1402009694cb8fa` and walker `428124e9a61f1519212bb395dfbab8f31ad46a99`; read renderer `7a07c2e80706a5de1e11faff18d7e0f485507845`, core `eb25304f0c3f47372ef4825ed18ad71e74e379e3`, rig animation `f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51`. Reimplemented minimal composition in existing Pillow pipeline; not the full upstream renderer. Model data reformatted/reduced; variant palettes and accessory stamps original project adaptations. See third_party/agent-sprite-forge/NOTICE.md.
- Sprite Sheet Creator tree `4e0eeb413fc0ee1b3650957f47eb187dd4bdbf2d`: `app/api/generate-character/route.ts` blob `bdcace9b39aafd14ef81ccefc9d7ad30c963b82d` uses FAL and external image-generation service. LICENSE lookup 404 and no license in tree; no code, preview sprites, image or API credentials imported. Review only.
- Claude Code Game Studios prior research retained, not re-audited this round.

## PET-03B
Reuses previously audited MIT orbital atlas derived from PixelFX arcane-orb.js blob ed84392d5cda7e6eb8bdabf24c8b63b98a721570; no fresh upstream audit or external import. Existing PixelFX and Agent Sprite Forge licenses and source references retained. Design Game Studio improve-existing-game, build-multiplayer-game, build-godot and asset-pipeline reviewed.

### TRANSFORM-01A reference reuse
PixelFX `src/fx/lightning/charge-up.js`, pinned commit 5294518ce7c72e48b6100a744596e0acf57f2826, blob ef7c5201698fa75c0bc0ebd9abd4aad5cf238513 (verified in previous research turn). Port inward quadratic ring and streak motion to `scripts/transform_assets.py`; MIT credits and modifications in third_party/pixelfx/NOTICE.md. No new upstream fetch this turn.


## FUSION-01A
Reuse prior verified MIT PixelFX arcane-orb.js and charge-up.js derived atlases, same attribution and original code in third_party/pixelfx/NOTICE.md. No fresh upstream audit or new copied source. Agent Sprite Forge data unchanged.


## PET-03C — Companion equipment expansion
PET-03C reused the existing project sprite anchors and layer approach researched from Agent Sprite Forge; no additional upstream download, commit audit or copied source this milestone. Continue ART-06B with verified MIT sources and document per-asset provenance before integration.

## ART-06B — combat model sources
Fetched PixelFX `src/fx/critters/frog.js` at pinned commit `5294518ce7c72e48b6100a744596e0acf57f2826`, blob `5c116ce43223212e7dc4f6f5ccff3313435106c9`. Adapted exact body union, eye, inverse squash/rotation transform, lit-body and spot coordinates; no upstream decorative fly or leap trajectory imported. Reused previously retained Agent Sprite Forge slime geometry (blob `9897e7b0be11ded1358f3d8ae1402009694cb8fa`, MIT). Both existing LICENSE and new notices retained. No new Sprite Sheet Creator import; license still unverified. No fresh full repository audit. Design Game Studio improve-existing-game, asset-pipeline, game-art-direction and build-godot read.

## ART-07A — articulated heroes
Pinned Agent Sprite Forge MIT commit `25203d03900b46b444bdd72a75768c33d1895ad6`; inspected hero SVG rig and animation JSON (blobs `6799f738593a26220a5881fd674004d8e08b9666`, `f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51`); retained selected coordinates and gait data in `third_party/agent-sprite-forge/hero_rig_reference.json`. `rig_animate.py` blob `db73578fa986c3e8c33ff660a818eaafffc66a9a` fetched but not ported. Existing MIT credits preserved. Existing PixelFX aura/orb used without a new upstream audit; Sprite Sheet Creator license unverified, no imports. Design Game Studio improve-existing-game, asset-pipeline, game-art-direction and build-godot read.


## ART-07B.1 — native-first integration
ART-07B.1: exact PixelFX laser-bolt.js at commit 5294518ce7c72e48b6100a744596e0acf57f2826; blob a503d9efc797355af967151e4edf957b3d00f280; verified local Git blob. See third_party/pixelfx/NOTICE.md. Read original render.mjs/act.mjs and Agent Sprite Forge rig_animate.py CLI at pinned 25203d03900b46b444bdd72a75768c33d1895ad6. Full checkouts blocked; no claim of original tool run. Sprite Sheet Creator license unverified; no code imported.

ART-07B.2: Agent Sprite Forge commit 25203d03900b46b444bdd72a75768c33d1895ad6 — exact hero.rig.svg blob 6799f738593a26220a5881fd674004d8e08b9666 and hero.anim.json blob f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51; selected original functions from rig_animate.py blob db73578fa986c3e8c33ff660a818eaafffc66a9a. See third_party/agent-sprite-forge/native and LICENSE.

## ART-07B.3 — Native combat
Exact pinned PixelFX effect modules and selected source pose targets integrated through offline adapters. Human combo finisher presentation only; no gameplay, schema or protocol change. See NATIVE-ASSET-PIPELINE.md, asset registry, retained MIT notices and evidence/native-combat. Runtime Godot and PostgreSQL gates remain open.

ART-07C.1 reuses the previously verified Agent Sprite Forge native SVG/animation blobs and selected IK functions, plus PixelFX uppercut module already retained under MIT. No new upstream downloads or claims of original exporter execution this turn. See both third-party NOTICE files and NATIVE-ASSET-PIPELINE.md.

### BOSS-02C.1 — boss phase art and source-derived Ground Slam
Existing stone sentinel geometry retained, with independent phase palette rows in `boss_phases.png`; `boss_ground_slam.png` bakes selected PixelFX Ground Slam wave functions (`frontCrescent`, `band`, source ring/front timing) using the existing offline renderer. See `third_party/pixelfx/NOTICE.md`. The 12 sampled frames are displayed over the existing 250 ms impact stage, not a new damage event. Exact warning radius, encounter phases, HP, loot, rewards and SQL unchanged. No new stone model or additional boss skill claimed. Evidence `docs/evidence/boss02c/`: 89 Java, 14 TCP, 41 asset PASS groups (39 exit-0 suites). Godot import gate and PostgreSQL gate remain NOT RUN. Next: review any compatible upstream guardian model and skill improvements, then WORLD-02; do not introduce a new model just to meet a milestone. Native Player remains default off.

## ART-08A — world environment
Kenney Pixel Platformer (CC0), https://kenney.nl/assets/pixel-platformer and https://opengameart.org/content/pixel-platformer-0 reviewed. Source ZIP unavailable due DNS; no new external bytes. Existing PixelFX butterfly derivative and MIT notice reused unchanged. New environment PNGs derive from original project assets only.
