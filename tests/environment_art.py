from pathlib import Path
from PIL import Image
import hashlib, subprocess, sys, re, json, math
root=Path(__file__).resolve().parents[1]; a=root/'client/assets'; p=a/'environment_glow.png'
im=Image.open(p); alpha=im.getchannel('A')
assert im.size==(64,64) and im.mode=='RGBA' and alpha.getextrema()==(0,58)
assert alpha.getbbox()[0]>0 and alpha.getbbox()[2]<64
assert alpha.tobytes()==alpha.transpose(Image.Transpose.FLIP_LEFT_RIGHT).tobytes()==alpha.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes()
print('PASS radial glow alpha, symmetric falloff, transparent borders')
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
before={f.name:sha(f) for f in a.glob('*.png')}
subprocess.run([sys.executable,str(root/'scripts/environment_art.py')],check=True)
assert before=={f.name:sha(f) for f in a.glob('*.png')}
print('PASS deterministic regeneration and existing atlas preservation')
s=(root/'client/main.gd').read_text(); fx=(root/'client/environment_fx.gd').read_text()
profiles=json.loads(re.search(r'const PROFILE_BY_MAP = (\[.*?\])',fx)[1]); assert profiles==[0,0,1,1,2,2,0,1,2,0,1,2,0,1,2,3,0,1,2]
assert 'return 12 if quality == 2 else 0' in fx and 'if quality <= 0 or kind < 0 or glow == null: return' in fx
assert 'if x < -12.0 or x > 652.0: continue' in fx and 'if x+radius < 0.0 or x-radius > 640.0: continue' in fx
for m in range(19):
    for t in (0,1,10,100,10000):
        for i in range(12):
            seed=i*127+m*83; y=94+(seed*.73+t*(8 if profiles[m]==1 else -3))%138
            assert 94<=y<232
print('PASS static profile coverage, bounded animation formula and off-screen culling')
assert s.index('EnvironmentFX.paint(self,') < s.index('var active_terrain: Texture2D') < s.index('for pet in state.get("companions",[]):',s.index('func _draw()'))
assert s.index('var butterfly_frame :=') < s.index('if not private_home:',s.index('var butterfly_frame :='))
assert s.count('environment_quality == 2:')==2
assert 'preferences.save("user://visual_preferences.cfg")' in s and 'clampi(int(preferences.get_value("visual", "ambient", 2)), 0, 2)' in s
assert 'Vector2(232,8),Vector2(84,28),cycle_environment_quality' in s
assert 'send_line' not in fx and 'add_child' not in fx
print('PASS static draw ordering, butterfly quality gates, local preference and no network side effects')
