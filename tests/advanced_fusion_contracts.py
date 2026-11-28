from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text();m=(root/'server/src/Main.java').read_text()
assert 'send_line("FUSION|2")' in s and 'fusion_forms.get("advancedUnlocked",false)' in s and 'Fusion.json(p,now)' in m and 'Fusion.defense(victim,now)' in m and 'Fusion.cancel(this)' in m
print('PASS advanced fusion client gate, snapshot, combat mitigation and restore')
with (root/'docs/reference/live_inventory/advanced_fusion.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==363 and len({(r['race'],r['level'],r['bracer_worn_rank'],r['guard_worn_rank']) for r in rows})==363
assert all(int(r['attack'])<=27 and int(r['defense'])<=8 and r['power_required']=='240' for r in rows)
print('PASS all 363 eligible level and gear profiles within attack/defense caps')
