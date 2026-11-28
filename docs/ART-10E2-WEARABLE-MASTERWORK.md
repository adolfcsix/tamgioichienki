# ART-10E2 — Wearable equipment finish

Based on ART-10E. Adds two inset surface treatments to the existing five gear slots: tier 2 forged steel, tier 3 race-specific etched/bevel panels. Tier 1 uses existing training layers. Same visible alpha mask, geometry, animation anchors and draw order in every pose, including native fallback and regional animation. No new gear, cosmetics, gameplay, combat or migration. Quality rare/exceptional or rank >=3 receives a bounded single-pixel inlay, rank >=6 brightens it and rank >=9 changes to pale gold. This is a first wearable finish pass, not unique armour silhouettes or independent costume/hair/cape system.

Twelve compact, deduplicated atlases contain 14,100 logical variant cells derived from 7,050 original pose-slot cells. The 12 atlases total 7.828125 MiB raw RGBA8 before texture import; this is not a GPU memory benchmark. The JSON layout carries crop rectangles and original offsets. Full asset regeneration calls the wearable generator after the other generators. For exported Godot packages include `assets/wearable_layout.json` in non-resource export filters (not tested here).

Server appends a single 40-bit integer to each public player row (index 11), five bytes with tier, quality, refinement. Prior indices stay unchanged, no UUID or item IDs; old row falls back to prior art. Calculation once per shared room view, not per viewer. No persistence change. Raw snapshot number is within exact JSON double precision. Network bandwidth and frame cost have not been benchmarked after this change.

## Verification
- `python tests/wearable_masterwork_art.py` validates every cell, three distinct pixel treatments, exact alpha and deterministic reproduction.
- `python tests/wearable_appearance.py` TCP with seeded inventory, actual WEAR and REMOVE_GEAR commands, three races and observer privacy.
- `WearableAppearanceTest` validates 909 tier/quality/rank combinations, legacy glove, removal and public data privacy.
- 97 Java test classes passed (267 PASS lines), 9 offline suites including full asset regeneration; see `docs/evidence/art10e2`.
- Godot runtime gate updated, not executed; PostgreSQL, endurance and production gates remain open. CI not executed remotely.
- Preview generated via `python scripts/preview_wearable_masterwork.py preview.png`; actual composited cells, not runtime screenshot.
