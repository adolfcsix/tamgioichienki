# ART-09F.2 — Combat reactions (development candidate)

Based on ART-09F Combat Feedback. Client-only presentation changes.

- Existing monster and boss death poses 10 and 11 now play in order (180 ms, then up to 320 ms) after a same-map/zone snapshot changes HP from positive to zero with authoritative death pose 4. Fade during final 200 ms; pose 5 takes precedence and can cut the presentation short. Initial dead snapshots do not replay deaths. No target marker, HP bar, or telegraph after death. Respawn, removal, zone/map change and disconnect clear entries. No new atlas; reuses existing 46 regional death cells and legacy equivalents.
- Living player HP decrease triggers horizontal sprite-only recoil opposite facing, at most 2 logical pixels over 180 ms. Equipment and aura move with sprite; name, hitbox, interpolation, camera and server timing remain unchanged. Snapshot HP changes are net changes, not individual attacks. Healing, death, removal or scope change clear reaction. No actual knockback, hit-stop, sound or critical-hit changes.
- `tests/combat_reactions.py`: offline numeric models, atlas cell checks and static source wiring. `client/tests/combat_reactions_smoke.gd` registered in `scripts/verify_runtime.py` to test actual GDScript lifecycle. Manual acceptance still needed for fade, recoil, gear alignment and boss death at map edge. Offline 14 suites / 98 PASS; Godot gate NOT RUN (executable missing). Java, TCP, PostgreSQL not rerun. No claim of visual/runtime acceptance.

Next: finish hit-stop and audio only with valid assets and safe client presentation, then ART-09G visual consistency.
