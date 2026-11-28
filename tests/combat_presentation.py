"""Offline sound format/reproducibility and source contracts, not runtime tests."""
from pathlib import Path
import hashlib, wave, struct, subprocess, sys
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text(); p=(root/'client/combat_presentation.gd').read_text()
files=[root/'client/assets/audio'/f'{cue}.wav' for cue in ('melee','energy','finisher','hurt','transform','fusion','heal')]
hashes={f:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
for f in files:
    with wave.open(str(f)) as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,22050)
        n=w.getnframes(); assert .10<=n/22050<=.60
        samples=struct.unpack(f'<{n}h',w.readframes(n)); assert samples[0]==0 and abs(samples[-1])<=1 and 1000<max(map(abs,samples))<24000
subprocess.run([sys.executable,str(root/'scripts/combat_audio_assets.py')],check=True)
assert all(hashlib.sha256(f.read_bytes()).hexdigest()==h for f,h in hashes.items())
print('PASS seven original PCM WAV cues, envelope, headroom and deterministic regeneration')
assert 'HOLD_MS := 45' in p and 'now < hold_until' in p and 'actual > 0.0' in p
for age in range(100):
    actual=max(0.,.04-age/1000); rendered=.04 if actual>0 and age<45 else actual
    assert rendered>=actual and (age<45 or rendered==actual) and (actual>0 or rendered==0)
assert 'attack_poses[id]["remaining"] -= delta' in s and 'combat_presentation.pose_remaining(ms,remaining)' in s
assert 'Engine.time_scale' not in p and 'get_tree().paused' not in p and 'send_line' not in p
print('PASS bounded render-only hit-stop model, actual pose clock unaffected')
assert 'CombatFeedback.local_impact(effects[i],int(state.get("id",0))' in s
assert 'if has_focus:' in s and 'combat_hitstop and finisher' in s
assert 'voice.max_polyphony = 1' in p and 'if sound_level == 0' in p and 'voice.stop()' in p
assert 'form != local_form(previous)' in p and 'old_hp > 0 and hp < old_hp' in p
print('PASS static confirmed local impact and snapshot cue selection, bounded voices')
assert 'combat_presentation.reset()' in s.split('func disconnect_game()',1)[1].split('func send_line',1)[0]
assert 'combat_presentation.sync(state,data,logged and has_focus)' in s
assert 'previous.get("zone") == next.get("zone")' in p and 'previous.get("map") == next.get("map")' in p
assert 'if actor == int(state.get("id",0)): combat_presentation.clear_hold()' in s
assert 'preferences.set_value("audio", "combat_sound", combat_sound)' in s and 'preferences.set_value("visual", "combat_hitstop", combat_hitstop)' in s
assert 'combat_presentation_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS static session reset, persisted independent controls and Godot gate registration')
import re
panel=s.split('func build_world_panel()',1)[1].split('func world_gate_text',1)[0]
rects=[tuple(map(int,m)) for m in re.findall(r'Vector2\((\d+),8\),Vector2\((\d+),28\)',panel)]
assert len(rects)==5 and all(x+w<=592 for x,w in rects)
assert all(x+w<=nx for (x,w),(nx,nw) in zip(rects,rects[1:]))
print('PASS nominal world-panel control rectangles do not overlap')
