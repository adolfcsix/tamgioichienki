# Agent Sprite Forge — MIT
Copyright (c) 2026 0x0funky. See LICENSE.
Source tree inspected: https://github.com/0x0funky/agent-sprite-forge/tree/25203d03900b46b444bdd72a75768c33d1895ad6
`models.json` contains selected upstream pixel poses, layer offsets, palette and clip timing, reformatted and reduced to side-scrolling clips:
- `skills/codeart2d/examples/slime.pixelspec.json`, blob 9897e7b0be11ded1358f3d8ae1402009694cb8fa
- `skills/codeart2d/examples/walker16x24.pixelspec.json`, blob 428124e9a61f1519212bb395dfbab8f31ad46a99
`render_pixelspec.py` (blob 7a07c2e80706a5de1e11faff18d7e0f485507845) and `codeart_core.py` (blob eb25304f0c3f47372ef4825ed18ad71e74e379e3) were inspected; the game's small Pillow renderer follows their layer and exterior-outline semantics, not the full upstream tool or its dependencies. Sprite variants adapted with project palettes, anchor padding, and silhouette details. No upstream video or unverified image assets bundled.

ART-06B combat_crystal_slime.png: uses already retained slime PixelSpec body/eye geometry (blob 9897e7b0be11ded1358f3d8ae1402009694cb8fa, MIT 0x0funky) with original crystal plates, palette, pose-dependent resampling and attack/recovery/defeat frames. No upstream renderer dependency.

ART-07A: `hero_rig_reference.json` retains selected pivot coordinates, anchor and gait/hip-cycle data from MIT Agent Sprite Forge commit `25203d03900b46b444bdd72a75768c33d1895ad6`: `skills/codeart2d/examples/hero.rig.svg` blob `6799f738593a26220a5881fd674004d8e08b9666`; `skills/codeart2d/examples/hero.anim.json` blob `f48a1b4ef677cd3fca6706db1e4b0e3f711e3a51`. `rig_animate.py` blob `db73578fa986c3e8c33ff660a818eaafffc66a9a` fetched, no code reused. Original Pillow geometry, analytic two-link leg solver, authored combat poses and visible equipment masks, not the full upstream rig renderer. Copyright (c) 2026 0x0funky; see LICENSE.

ART-07B.2: `native/hero.rig.svg` and `native/hero.anim.json` are byte-identical upstream files at the pinned tree and blobs above. `native/motion.py` contains selected original function bodies from `rig_animate.py` (blob db73578fa986c3e8c33ff660a818eaafffc66a9a), with local imports/exception declaration; the gameplay adapter uses source gait formulas and rasterizes the original SVG with CairoSVG. Palette overrides and atlas packing are project adaptations. MIT, Copyright (c) 2026 0x0funky; retain LICENSE. No upstream font, commercial character or generated video imported.

ART-07C.1 uses the same exact retained upstream SVG/animation data and motion helpers for an optional main-player atlas. Palette overrides, retargeted existing combat pose inputs, semantic masks and radar tint are project adapter work. No new geometry or full upstream renderer import. Retain MIT license and copyright.
