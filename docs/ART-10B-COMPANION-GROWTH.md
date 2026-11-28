# ART-10B — Companion growth

Based on ART-10A. Original 48×48 pixel geometry follows the existing companion timeline and foot anchor; three races × three visual tiers × twelve poses. Levels 1–5 / 6–7 / 8–10 match existing skill and aptitude milestones. Stages have distinct silhouettes (mantle, leaves, crystal fins and head ornaments), with material-specific wrist and chest overlays. 108 body cells and 216 gear cells; pose rows retain idle, walk, air, strike, recovery, rest and defeat indexes. Gear is clipped to the body; guard avoids the face. The viewport destination remains 34×34 and anchor unchanged. No new combat animation timings. Old atlases retained for fallback and existing icons.

`Companion.java` appends the derived cosmetic tier to the already scoped public tuple. All other server production files, database and existing gear/progression rules unchanged. Older eight-field snapshots default to tier 0. No migration; no new external assets or license changes. Equipment rank itself does not change geometry in this release. Preview is a contact sheet of actual atlas cells, not a Godot screenshot.

## Regeneration and checks
- `python scripts/companion_growth_assets.py` (Pillow); integrated in `scripts/create_assets.py`.
- `python tests/companion_growth_art.py`: PASS, reproducible six atlases, bounds/foot anchors, 216 overlays, 66 stage silhouette comparisons.
- `python tests/assets.py`: PASS after updating stale cast-mode assertion to match the existing mode 2/30 logic (not a production combat change). Pillow deprecation warnings recorded.
- Compiled all Java production/test sources, all 96 `*Test.java` classes passed, 266 PASS lines. `CompanionVisualStageTest` checks 144 XP/race cases.
- `python tests/companion.py`: PASS recruit, visibility, private home, zone, resume. Fixed outdated warmup/startup readiness in the test harness. TCP exercise is basic-tier only; higher tiers verified by Java projection.
- Godot runtime smoke now checks six new atlases but not run (Godot unavailable). PostgreSQL and production sign-off remain open. No new load test.

Evidence: `docs/evidence/art10b/`. Next ART-10C: creature silhouettes, ecology, pose and material quality. Keep 64 default / 128 experimental.
