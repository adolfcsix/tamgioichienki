"""Static/client contracts and reproducible server-derived species dossier."""
from pathlib import Path
import csv,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['javac','-encoding','UTF-8','-d',d,*map(str,(root/'server/src').glob('*.java')),str(root/'tests/DeepSpeciesDossier.java')],check=True)
    out=Path(d)/'species.tsv'
    subprocess.run(['java','-cp',d,'DeepSpeciesDossier',str(out)],check=True)
    assert out.read_bytes()==(root/'docs/reference/live_inventory/deep_species.tsv').read_bytes()
    rows=list(csv.DictReader(out.open(),delimiter='\t'))
    assert len(rows)==12 and len({r['species'] for r in rows})==12
    assert sum(r['passive']=='true' for r in rows)==1 and sum(int(r['rage_damage'])>0 for r in rows)==3
print('PASS reproducible 12-species dossier and distinct profile roles')
g=(root/'client/main.gd').read_text();s=(root/'server/src/DeepRegions.java').read_text()
assert 'if deep and not boss and mode == 2:' in g and 'profile.get("range",38)' in g
assert 'append(t.range())' in s and 'append(t.passive())' in s
print('PASS additive deep metadata and single-target warning source contract (not Godot runtime)')
