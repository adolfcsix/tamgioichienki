from pathlib import Path
import csv, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
g=(root/'client/main.gd').read_text(); m=(root/'server/src/Main.java').read_text()
assert 'FieldServices.json(p)' in m and 'm.elite||FieldServices.mineral(m)' in m
for command in ('FIELD_TRAVEL|OUT','FIELD_TRAVEL|BACK','BUY|1|1','BUY|7|1'):
    assert f'send_line("{command}")' in g
assert 'npc_near("field")' in g and 'draw_specialist(120.0-camera_x' in g
print('PASS server projection and client action wiring; runtime not tested')
with tempfile.TemporaryDirectory() as tmp:
    build=Path(tmp)/'build';build.mkdir();out=Path(tmp)/'out'
    subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(root/'server/src').glob('*.java')),str(root/'tests/ItemDossier.java')],check=True)
    subprocess.run(['java','-cp',str(build),'ItemDossier',str(out)],check=True)
    for p in out.iterdir():assert p.read_bytes()==(root/'docs/reference/live_inventory'/p.name).read_bytes()
    rows=list(csv.DictReader((out/'item_dossier.tsv').open(),delimiter='\t')); assert len(rows)==90 and len({r['id'] for r in rows})==40 and len({(r['id'],r['quality']) for r in rows})==90
    stone=next(r for r in rows if r['id']=='7');assert all(f'mineral_map_{i}' in stone['sources'] for i in range(16,19)) and stone['bag_cap']=='99' and stone['sell_gold']=='0'
    assert len(list(csv.DictReader((out/'forge_costs.tsv').open(),delimiter='\t')))==9
print('PASS reproducible 40 item IDs / 90 quality rows, mineral sources and nine forge ranks')
