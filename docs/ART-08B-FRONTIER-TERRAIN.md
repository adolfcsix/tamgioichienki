# ART-08B — Frontier terrain and cavern candidate

Base: MMORPG_Foundation_Frontier_Scenery.zip. Visual-only development slice for maps 12–14; other maps retain existing rendering. Server geometry, collision, all Java, migrations, gameplay and network logic unchanged.

## Assets and provenance
- Three new 128x32 RGBA terrain atlases, each containing two top/body pairs. Select by world tile index, not camera position; partial platform/solid rectangles use original server bounds. Pixel top edge is continuous.
- Three new near-layer 320x180 RGBA textures recomposed from existing original `advanced_props*.png` silhouettes. One new original opaque cave far layer replaces open sky for map 14, with dark ceiling, distant pillars and stalactites in near layer. Existing mid, foreground props and forest butterfly animation remain. New graphics use existing project palettes, original procedural drawing and internal artwork; no newly downloaded upstream assets. Existing upstream notices preserved.
- Original asset builder integrates deterministic `scripts/frontier_terrain_art.py`; all previous PNGs retained byte-for-byte. No new runtime dependency.

## Evidence and acceptance
- `python tests/frontier_terrain_art.py`: 4 PASS groups (atlas cells, edges, regeneration, static wiring).
- `python tests/frontier_art.py`: 3 PASS groups (prior layer contract).
- `python tests/assets.py`: 44 PASS groups (full atlas generation and static checks).
- Java baseline, frontier regions, ecology, navigation and solid terrain: 15 PASS groups, 5 suites.
- `python scripts/preview_frontier_terrain.py preview.png`: offline visual comparison at x=0; excludes actors, HUD and animated fauna. Not Godot capture.
- Godot smoke extended for terrain and cave texture dimensions and draw paths. Actual `verify_runtime.py` cannot execute without Godot 4. PostgreSQL, TCP and long-duration load tests not run in this visual-only slice.
- Remaining: ART-08C world art consistency beyond the three frontier maps, ART-08D hub architecture, ART-08E lighting, ART-08F display optimization. All runtime/visual gates remain pending. Do not release to production.
