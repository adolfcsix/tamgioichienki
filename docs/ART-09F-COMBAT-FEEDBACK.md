# ART-09F — Combat feedback (development candidate)

Based on ART-09E. No server, protocol, collision, damage, skill timing, SQL, PNG or third-party edits. Existing PixelFX contact animations remain unchanged.

- Existing FX/PETFX messages now retain actor ID in the local effect entry. Only positive damage attributed to the local player (including their companion) starts camera feedback, once on presentation contact. Remote players do not shake the camera.
- Horizontal camera offset is bounded to 3 logical pixels, decays over 180 ms and is clamped at map edges. Final combo hit uses 3 px; other local hits use 1.6 px. The camera is recomputed from the player's normal position each frame; HUD stays fixed, and input hit-testing uses the same camera offset as drawing. Modal/focus guards disable displacement while navigating menus.
- Same-character, same-map, same-zone snapshots with decreasing HP show a 700 ms HUD outline and net HP loss (not an inferred individual hit). A heal, map/zone change, new character or disconnect clears the loss state. No invented critical hit indication.
- Outlined damage labels distinguish local attacks from remote attacks; local combo finisher uses larger text. Existing skill/projectile animations, warning radius and damage timing retained.
- World map header has an independent Rung toggle (on by default). Both ambient and shake preferences share a preserved local ConfigFile. No new dependency.

Offline: 13 successful suites, 94 PASS lines (90 regression, 4 new). The new Python suite checks the numeric model and static wiring, not execution of GDScript. `python scripts/verify_runtime.py` was invoked and returned 2 (Godot 4 missing). A new actual Godot smoke checks state transitions, bounds, local/remote impact and cleanup when the engine becomes available. Java/TCP/PostgreSQL not rerun in this art-only increment. See `docs/evidence/art09f/`.

Manual acceptance: local melee, projectile, combo, companion and remote hit; same-zone HP decline and healing; camera at both map edges; map/zone and logout reset; independent toggle persisted; confirm HUD/target picking/menus remain aligned. No hit-stop, death animation, audio, new damage mechanic or critical-hit system in this slice. Next ART-09G visual consistency and actual runtime acceptance; if needed finish remaining feedback features before closing ART-09.
