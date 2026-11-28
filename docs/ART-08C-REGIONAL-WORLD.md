# ART-08C — Regional world identity

Base: MMORPG_Foundation_Frontier_Terrain.zip. Visual-only candidate. Maps 0–11 gain separate composition profiles (12 midground textures and 54 foreground decorative placements), while frontier maps 12–14 retain ART-08A/B and neutral hub map 15 retains its previous rendering until ART-08D.

## Implementation and provenance
- New 320x180 RGBA middle layers use the project's existing decor, field and advanced prop atlases, scaled by nearest neighbor and shaded for depth; baseline y=139, zero-alpha repeat edges. Parallax multiplier 0.38. Existing far/near textures remain in use.
- Làng Gió/Rêu/Đá: settlements with distinct building/tree/stone groupings. Đồng Cỏ/Rừng Rêu/Thung Lũng: wild-field compositions. Nhà Gió/Rêu/Đá: separate garden compositions and original facade derivatives with tile/leaf/stone roof details. Hẻm Gió/Rừng Linh Mộc/Vực Tinh Thạch: ruins, large trees and crystal silhouettes.
- New 192x56 facade atlas has three distinct silhouettes and preserves the original house ground anchor. The obsolete runtime reference to homes.png is removed, but the source PNG is preserved for deterministic generation and compatibility with historical tooling.
- Foreground props are map-specific, culled outside the viewport, rendered before actors; no change to portals, NPC interaction, geometry, server or database. Original PNGs and third-party notices preserved. No new downloaded assets or dependencies. These are prototype-quality derivatives rather than a new professionally authored tileset.

## Validation
- `python tests/regional_world_art.py`: four groups (layer dimensions, alpha, wrap edges, distinct facades and anchor, map wiring, regeneration).
- `python tests/assets.py`: 44 groups; `python tests/frontier_art.py`: 3; `python tests/frontier_terrain_art.py`: 4.
- Five Java suites: WorldExpansionBaselineTest, FrontierRegionsTest, FrontierEcologyTest, WorldNavigationTest, SolidTerrainTest: 15 groups.
- `python scripts/preview_regional_world.py preview.png`: offline composition at camera x=0, without actors, HUD, animated objects or full portal rendering; not runtime capture.
- Existing frontier Godot smoke extended to maps 0–11, but `python scripts/verify_runtime.py` returns 2 because Godot 4 is absent. PostgreSQL and load tests not run in this visual-only slice. No production release or final visual acceptance.
- Next ART-08D: neutral hub architecture; ART-08E lighting and environmental effects; ART-08F rendering performance; outstanding real Godot/PostgreSQL and longer soak acceptance.
