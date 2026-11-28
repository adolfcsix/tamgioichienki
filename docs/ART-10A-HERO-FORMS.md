# ART-10A — Racial form refinement (local development candidate)
Base: Final Stability RC2. Preserve authoritative gameplay, protocol, server, SQL, and all client code. Regional rendering is already enabled by default. Normal / transformed / fused rows retain their existing indices; advanced tiers still share the same visual row (no distinct tier-II atlas yet).

- Human: swept crest and single/split martial scarf; Verdant: branched crest and two/three overlapping leaves; Stellar: faceted diadem and two/three crystal fins. Accessories are attached to the existing shoulder pose and partly occluded by limbs. Equipment materials differ by race, retain authored shading and remain clipped to existing semantic tags. Geometry changes are original adaptations of the existing rig; retained MIT Agent Sprite Forge and PixelFX source and notices remain unchanged. No new upstream import.
- 12 PNG atlases: 669 body cells and 3345 gear cells; these are regenerated existing cells, not new skills or 669 individually authored animations. All six groups passed deterministic regeneration, 64x64 bounds, y=60 anchor, alpha, pose diversity and mask subset checks. 669 pairwise silhouette checks passed, minimum alpha difference 30 pixels; 5 slots checked across races. Legacy atlas generation is unchanged (162 body and 810 gear cells byte-identical). Preview uses actual atlas pixels; not a Godot screenshot.
- Server, SQL, third-party and runtime client code unchanged; Java/TCP not rerun for this art-only change. Godot runtime, PostgreSQL, 30-minute soak and TLS production acceptance remain open. No production sign-off.

Run from project root:
```
python scripts/regional_hero_art.py
python scripts/regional_animation_assets.py
python tests/regional_hero_art.py
python tests/regional_animation_art.py
python tests/hero_form_silhouettes.py
python tests/visual_consistency.py
```
Requirements: Pillow, numpy, CairoSVG, Node. See `docs/evidence/art10a/` for actual logs and the contact sheet. Next ART-10B: companion art, tier-specific body/gear silhouettes, then creature/boss art; run actual Godot visual gate as soon as environment is available. Do not increase server cap.

Regression repair: `tests/visual_consistency.py` failed on unmodified RC2 due to a stale hard-coded nine-call expectation; explicitly verifies the title caption introduced in CONTENT-10D and ten call sites. The runtime code is unchanged. All four selected offline suites now exit 0.
