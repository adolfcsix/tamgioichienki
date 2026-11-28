"""Reproducible server effect dossier and additive snapshot/client contract."""
from pathlib import Path
import csv,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['javac','-encoding','UTF-8','-d',d,*map(str,(root/'server/src').glob('*.java')),str(root/'tests/DeepEffectsDossier.java')],check=True)
    out=Path(d)/'effects.tsv';subprocess.run(['java','-cp',d,'DeepEffectsDossier',str(out)],check=True)
    assert out.read_bytes()==(root/'docs/reference/live_inventory/deep_effects.tsv').read_bytes()
    rows=list(csv.DictReader(out.open(),delimiter='\t'))
    assert len(rows)==12 and sum(int(r['slow_ms'])>0 for r in rows)==4 and sum(int(r['drain_ki'])>0 for r in rows)==3
    assert sum(int(r['stun_duration_ms'])<1200 for r in rows)==6
print('PASS 12 unique species effect profiles, reproducible dossier')
s=(root/'server/src/Main.java').read_text();g=(root/'client/main.gd').read_text()
assert 'DeepMobEffects.horizontalStep(p,now)' in s and 'DeepMobEffects.onHit(victim,m,previousHp-victim.hp,now)' in s
assert 'DeepMobEffects.json(p,now)' in s and 'state.get("deepEffects",{}).get("slowMs",0)' in g
assert 'DeepMobEffects.clear(player)' in s and 'DeepMobEffects.clear(victim)' in s
print('PASS movement, impact, cleanup and client snapshot contracts (static)')
