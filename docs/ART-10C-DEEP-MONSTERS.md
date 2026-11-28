# ART-10C — Deep region bestiary

Extends ART-10B. Deep maps 16–18 previously shared the frontier visual rows. The dedicated atlas adds twelve species rows (four roles per race, matching the actual `DeepRegions` configuration); normal/frontier/boss atlases and draw size remain unchanged. The authoritative mob pose indices 0–3 patrol/chase, 4–5 windup, 6–7 strike, 8–9 hurt, 10–11 defeat are retained. No new defense action or server mechanics. Role 2 retains the existing display scale. Missing atlas/profile or disabled regional art retains the previous fallback. All ten original rows use 48×32 logical pixel art scaled nearest to 96×64; two rows reuse the existing MIT-derived forest frog and crystal slime pose sheets byte-for-byte after scaling. Existing license notices retained; no new external asset.

## Species art
- Hẻm Bão: Bão Dực (raptor), Phong Liệp (hound), Nham Trấn (boulder guardian), Bão Vương (crowned raptor).
- Đầm Linh Mộc: Đầm Thiềm (existing frog), Mộc Liệp (mantis), Rễ Vệ (root sentinel), Linh Mộc Vương (antlered sovereign).
- Mỏ Tinh Uyên: Uyên Nham (existing crystal slime), Tinh Sát (scorpion), Hắc Tinh Vệ (shield automaton), Tinh Uyên Vương (crystal basilisk).

## Reproduction and evidence
- `python scripts/deep_monster_art.py` or full `python scripts/create_assets.py` (Pillow).
- `python scripts/preview_deep_monsters.py preview.png` (contact sheet, not runtime screenshot; DejaVu Sans required for labels).
- `python tests/deep_monster_art.py`: 144 cells, 120 living pose silhouettes (12 distinct per corresponding pose), 24 reused frames, byte-exact generation and static map/role selection.
- Six offline scripts passed: deep_monster_art, regional_monster_art, combat_reactions, visual_consistency, companion_growth_art, assets. Logs in `docs/evidence/art10c/`.
- Godot runtime gate extends existing frontier art smoke with dimension and row mapping assertions; actual execution NOT RUN (Godot missing). No new Java/TCP/load test: production Java unchanged. PostgreSQL and production sign-off remain open.
- Source comparison against ART-10B: 67/67 Java, 42/42 database, 23/23 third_party and 176/176 existing assets byte-identical. One 1152×768 atlas (~3.38 MiB raw RGBA8, not measured VRAM) and client selection branch added. Keep default 64 / experimental 128.

Limitations: ten original species have 10–12 distinct pixel frames per row, some poses repeat; new defeat frames are compressed representations of the hurt pose. Elite raptor shares anatomical family with scout. No new runtime timing, frame interpolation, procedural collision, or separate guard pose. Starter/advanced/frontier and Boss visuals are untouched. Next ART-10D: Boss silhouettes, phase identity, warning/strike visual fidelity and runtime validation when available.
