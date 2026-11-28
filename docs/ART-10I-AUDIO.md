# ART-10I — Audio & World Atmosphere

Scope: improve client audio only, using original deterministic synthesis, not copyrighted samples or music. Keep all seven existing cues and unchanged hit-stop timing.

- Nine new short cues: four signature/fusion impacts for Lục and Tinh, two Boss warning/impact sounds, pickup, reward, interface.
- Four 4-second loop beds (wind, forest, mine, hub), mapped to existing 19 maps. Homes share their race's bed. Ambient is synthetic, not a realistic field recording; no music or unique ambience for every individual map.
- Existing persisted Tắt/Nhẹ/Bật control now applies to all audio. Ambient is deliberately quieter than combat. One ambient stream, maximum four simultaneous short cues, same-cue 90 ms minimum interval and no restart while playing. Critical hurt/Boss cues may replace lower-priority cues when full; otherwise drop new sound. Visual telegraphs remain authoritative and always present independently of audio.
- Boss warnings and impacts derive from changes in confirmed snapshot cast ID/stage for living continuous mobs within 280 world units horizontally of the local living player. No inferred impact on local timer, no sound on initial scope entry. Legacy snapshot fallback is silent for Boss audio. Map/zone/dungeon changes, disconnect and loss of focus stop audio; next eligible snapshot restores ambient.
- Item pickup/reward sounds use acknowledged event codes, not click prediction. UI cue on changed skill selection and quick menu only. Combat sound remains local-only, no new network fields.

Regenerate `python scripts/world_audio_assets.py` (also integrated into `create_assets.py`). Offline `python tests/combat_presentation.py` and `python tests/world_audio.py`; CI workflow updated. Expanded `client/tests/combat_presentation_smoke.gd` exercises cue selection, stage deduplication, distance and scope, active voice limit, mute/reset and loop configuration. It is registered through existing `scripts/verify_runtime.py` and remains unexecuted: Godot is absent in this environment.

Evidence: `docs/evidence/art-10i/`. No actual audio playback, subjective listening assessment, mix latency, Godot FPS or production load measured. Server and DB unchanged. Next planned phase ART-10J: consolidate acceptance rather than adding features.
