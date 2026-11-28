# ART-10D — Boss masterwork
Extends ART-10C. New 1536×1440 RGBA8 atlas: five named variants × three phases × twelve pose cells (128×96). Phong Bạo Long is a storm drake; Cổ Mộc Thần is a rooted tree spirit; Tinh Uyên Ma Giáp is a crystal armored colossus; normal/hard Thạch Tâm Hộ Chủ are stone/furnace guardians. Hard has different shoulder geometry, not just palette. Phase progression adds silhouette details and core/armor accents. Twelve poses follow existing server-authoritative animation indices (0–3 patrol, 4–5 windup, 6–7 strike, 8–9 hurt, 10–11 defeat). Defeat is collapsed art. The existing expedition sentinel and its legacy fallbacks are preserved.

Select by exact boss name and map, clamp phase 1–3. Unknown name/old packet/disabled regional art falls back to existing atlas. Preserve display rectangle, facing, anchor, death tint, warning timing, cast origin/radius and impact VFX. No protocol or gameplay changes. Shared existing MIT-derived slam effects remain unchanged; new boss sprites are original procedural pixel art, not imported third-party artwork. No new spawn or phase transition animation, independent guard pose, armor-break events, or boss-specific impact effects. No changes to server, DB, or default player limit.

## Reproduction and validation
- `python scripts/boss_masterwork_assets.py` (or full asset generator).
- `python scripts/preview_boss_masterwork.py preview.png` (actual sprite contact sheet, not Godot screenshot).
- `python tests/boss_masterwork_art.py`: 180 cells, 150 living cells with distinct alpha silhouettes per phase and variant, deterministic regeneration, static map/name/phase mapping and fallback.
- Seven offline checks passed; logs in `docs/evidence/art10d/`. Godot gate extended with texture dimensions and row mapping, NOT RUN (Godot missing). No Java/TCP rerun: no server changes. No production sign-off.
- Atlas raw RGBA8 size 8.4375 MiB; not measured GPU memory. Shared texture loaded once under regional art option. Runtime rendering/performance and subjective quality require actual Godot playtest.
