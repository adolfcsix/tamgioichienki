# ART-10G3 — Cinematic combat polish

Base ART-10G2. Client only. Three new atlases use project-authored accents and the previously licensed PixelFX uppercut / regional form-release assets. No new third-party assets.

- `cinematic_finisher.png` (1980×128): 15 source frames 3–17 with sparks around the existing anchor (62,57). The combo-3 confirmed contact branch keeps its original 0.5 s window, 30 fps sample clock, display rectangle and direction; no new combo for other races. Source alpha coverage and opaque pixels are preserved.
- `cinematic_form_release.png` (768×576): 6 rows × 8 frames, same release lifetime and display rectangle. Source overlay remains on top; final frame unchanged in alpha. Reset form release state when account or dungeon scope changes, in addition to map/zone.
- `cinematic_boss_phase.png` (768×960): 5 named boss variants × 2 phase increases × 8 frames. Snapshot tracker only starts for a continuously alive named boss when phase increases to 2 or 3; no flash on entry, respawn, phase decrease or death. It resets on identity/map/zone/dungeon change and removes absent bosses. 600 ms lifetime. Draw behind the boss only on camera, outside committed attack/impact or mode 2. This is an accent, not a new animation or an AoE telegraph. Legacy expedition boss unchanged.

`game/cinematic_combat_vfx=false` restores old textures and disables the phase tracker. Regional skill/form toggles continue to gate player assets. Off-screen FX whose entire horizontal path plus 96-pixel margin lies outside the viewport skip drawing only; no change to effects queue, audio, hit-stop or server state. 48-effect cap and 0.85 s expiry unchanged. Raw RGBA8 addition 5,732,352 bytes (approximately 5.47 MiB). No measured GPU performance.

Regenerate with `python scripts/cinematic_combat_vfx.py`. Added to asset pipeline and offline CI. Eleven selected offline tests passed (evidence/art10g3). Godot import/lifecycle smoke added but not executed: executable missing. No Java/TCP rerun; server/database unchanged. Production and actual visual/touch acceptance remain open. Next priority ART-10H interface and controls, then audio and integrated acceptance.
