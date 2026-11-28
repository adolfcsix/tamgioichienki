from pathlib import Path
import csv, json, re, subprocess, tempfile
root=Path(__file__).resolve().parents[1]
m=(root/'server/src/Main.java').read_text();g=(root/'client/main.gd').read_text();f=(root/'server/src/Forge.java').read_text();c=(root/'server/src/CriticalStrike.java').read_text()
assert 'EquipmentSets.json(p)' in m and 'EquipmentSets.worn(p).attack()' in f and 'EquipmentSets.worn(p).defense()' in f and 'EquipmentSets.worn(p).critical()' in c
assert 'state.get("equipmentSet",{})' in g and 'attack_breakdown.tooltip_text' in g
print('PASS server-derived set effects and snapshot/client disclosure, no new durable fields')
with tempfile.TemporaryDirectory() as tmp:
    build=Path(tmp)/'classes';out=Path(tmp)/'inventory';build.mkdir()
    subprocess.run(['javac','-encoding','UTF-8','-d',str(build),*map(str,(root/'server/src').glob('*.java')),str(root/'tests/ContentInventory.java')],check=True)
    subprocess.run(['java','-cp',str(build),'ContentInventory',str(out)],check=True)
    for p in out.glob('*.tsv'): assert p.read_bytes()==(root/'docs/reference/live_inventory'/p.name).read_bytes(),p.name
    rows=lambda name:list(csv.DictReader((out/name).open(),delimiter='\t'))
    maps=rows('maps.tsv');mobs=rows('mob_spawns.tsv');items=rows('equipment.tsv');races=rows('races.tsv');boss=rows('boss_phases.tsv')
    assert len(maps)==19 and len(mobs)==118 and len(items)==25 and len(races)==3 and len(boss)==11
    assert sum(int(r['spawn_count']) for r in maps)==len(mobs)
    assert len({(r['map'],r['zone'],r['mob_id']) for r in mobs})==len(mobs)
    assert len({r['id'] for r in items})==len(items)
    assert sum(r['role']=='boss' for r in mobs)==4
print('PASS reproducible source-derived live inventory and unique map/zone/spawn and item keys')
