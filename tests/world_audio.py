"""Offline PCM and integration contracts. Engine playback is a separate gate."""
from pathlib import Path
import hashlib, math, struct, subprocess, sys, wave, re
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from world_audio_assets import CUES, AMBIENT, RATE
assets=root/'client/assets/audio'; source=(root/'client/combat_presentation.gd').read_text(); main=(root/'client/main.gd').read_text()
new_names=list(CUES)+['ambient_'+k for k in AMBIENT]
files=[assets/f'{n}.wav' for n in new_names]
assert len(list(assets.glob('*.wav')))==20
hashes={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
for name,p in zip(new_names,files):
    with wave.open(str(p)) as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,RATE)
        n=w.getnframes(); samples=struct.unpack(f'<{n}h',w.readframes(n))
    peak=max(map(abs,samples)); rms=math.sqrt(sum(x*x for x in samples)/n)
    assert 1000<peak<20000 and rms>100
    if name.startswith('ambient_'):
        assert n==4*RATE and abs(sum(samples)/n)<10
        # The boundary step must be no larger than the maximum interior step.
        assert abs(samples[0]-samples[-1]) <= max(abs(a-b) for a,b in zip(samples,samples[1:]))
    else:
        assert n==round(CUES[name][0]*RATE) and samples[0]==0 and abs(samples[-1])<=1
assert len(set(hashes.values()))==13
print('PASS 9 new cues and 4 four-second loop beds, PCM format, peak/RMS, loop seam and unique hashes')
subprocess.run([sys.executable,str(root/'scripts/world_audio_assets.py')],check=True)
assert all(hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in hashes.items())
print('PASS deterministic regeneration of all 13 assets')
# Check actual map table covers every map exactly once.
groups=re.findall(r'if map_id in \[([^]]+)\]: return "(\w+)"',source)
ids=[int(x) for group,_ in groups for x in group.split(',')]+[15]
assert sorted(ids)==list(range(19)) and {k for _,k in groups}=={'wind','forest','mine'}
assert 'if map_id == 15: return "hub"' in source
assert 'AudioStreamWAV.LOOP_FORWARD' in source and 'ambient_voice.max_polyphony = 1' in source
assert 'sync_ambient(-1,false)' in source and 'sync_ambient(int(next.get("map",-1)),audible)' in source
assert 'if sound_level == 0: ambient_voice.stop()' in source
print('PASS static 19-map coverage, one loop voice, focus/mute/scope lifecycle')
assert 'MAX_ACTIVE := 4' in source and 'CUE_INTERVAL_MS := 90' in source and 'if voice.playing: return' in source
assert source.index('if active_count() >= MAX_ACTIVE:')<source.index('voice.play()')
assert 'if not freed: return' in source
assert 'absf(float(mob[1])-local_x) > 280.0' in source and 'int(mob[14]) == int(old[14])' in source
assert 'if not same_scope(previous,next): return ""' in source
assert 'previous.get("dungeon",{}).get("id",0)' in source
assert 'logged and has_focus and reward.size() >= 2' in main and 'CombatPresentation.event_cue(reward[1])' in main
assert 'if logged and has_focus and selected_skill != index: combat_presentation.play_cue("ui")' in main
assert 'build_world_audio()' in (root/'scripts/create_assets.py').read_text()
assert 'p.active_count() <= 4' in (root/'client/tests/combat_presentation_smoke.gd').read_text()
print('PASS static voice cap, rate limit, confirmed event routing and Godot smoke registration')
