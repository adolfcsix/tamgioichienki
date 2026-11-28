# ART-08D — Neutral hub architecture
Base: MMORPG_Foundation_Regional_World_Identity.zip. Visual-only development candidate.

- Map 15 uses a 320x180 skyline with periodic parallax at 0.38, a 720x180 non-repeating city panorama drawn at 2x in world coordinates, and a 64x32 paved-ground atlas. Existing far sky reused. Old generic near scenery and foreground props are skipped for map 15 only.
- Three cultural pavilions (timber, living vegetation, stone/crystal detailing), a central open ceremonial arch, banners, planters and a decorative stall. The plaza is aligned with guide x=720, entry x=120 and return portal x=1380 retain their existing interaction. No building collision, entrance, commerce or new NPC is implied by runtime code.
- Original procedural assets with regional_homes roof insets. No external download or new third-party dependency. Generator integrated in create_assets.py; all old assets retained.
- Offline preview shows three camera offsets and static backgrounds, without characters, gate sprites, HUD, or Godot rendering. This is prototype art, not commercial visual acceptance.
- Validation: 44 existing asset groups, 3 frontier scenery, 4 terrain, 4 regional art, 4 hub art and 18 Java groups (six suites) = 77 PASS groups. New Godot smoke covers map 15 texture sizes and redraw at three camera positions. Real Godot gate returned 2 (missing executable); PostgreSQL, TCP/load and visual playtest not rerun in this art-only slice. No promotion to release.
- Next ART-08E: lighting and environmental effects, with readable actors and settings for reduced effects. ART-08F performance and final visual acceptance remain pending.
