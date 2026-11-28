# ART-08A — Frontier scenery candidate

Base: MMORPG_Foundation_Connection_Stability.zip. ART-08A starts with asset/source screening and a small, reversible visual-only integration for maps 12–14. Other 13 maps retain their previous scenery. No gameplay, geometry, database, network, item or NPC logic changes.

## Reuse and provenance
- Rechecked local MIT licenses and notices for PixelFX and Agent Sprite Forge. PixelFX butterfly is an existing derivative (see `third_party/pixelfx/NOTICE.md`); now reused in map 13 behind actors, up to 3 world positions, culled off screen. No new upstream file or font imported.
- External candidate: Kenney Pixel Platformer, 18×18, CC0: https://kenney.nl/assets/pixel-platformer ; author-uploaded mirror https://opengameart.org/content/pixel-platformer-0 . Attempted source archive retrieval; DNS unavailable, no bytes imported. Candidate only; verify archive provenance, compare pixel density and style before using.
- Six new PNGs are deterministic derivatives of existing project-original advanced backgrounds and scenery atlases. No new hand-drawn source graphics. Far layer preserves sun and sky with edge blending; mid layer recomposes cliff props, forest trees/ruin or crystal silhouettes. Three depths 0.22, 0.38, 0.55. 15 fixed cosmetic ground prop placements, no collision. Existing terrain, actors and FX stay unchanged. Source `scripts/frontier_world_art.py`.

## Verify
- `python tests/frontier_art.py`: 3 PASS groups (PNG dimensions, alpha, matching edges, deterministic output, static mapping/culling).
- `python tests/assets.py`: 44 PASS groups, full atlas regeneration including new assets.
- Four Java baseline suites (13 PASS groups), unchanged server.
- `python scripts/verify_runtime.py`: NOT RUN (missing Godot 4); new `frontier_art_smoke.gd` included in runner, not proven. PostgreSQL NOT RUN; no schema changes. TCP/load tests not rerun in this visual-only slice.
- `python scripts/preview_frontier_art.py output.png`: offline static composition, not runtime screenshot, no HUD or entities, camera x=0. Visual review confirms composition change; style is still prototype and crystal cavern still uses old open-sky art.

Next ART-08B: terrain/vegetation/environment and coherent new assets. Prioritize retrieving compatible CC0/other licensed source packs and preserving provenance. No production release until actual Godot, PostgreSQL and visual gates pass. Longer multiplayer soak remains pending.
