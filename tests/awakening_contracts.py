from pathlib import Path
import csv
root=Path(__file__).resolve().parents[1]
s=(root/'client/main.gd').read_text(); main=(root/'server/src/Main.java').read_text()
assert 'send_line("TRANSFORM|2")' in s and 'forms.get("awakenUnlocked",false)' in s and 'forms.get("available",false)' in s
assert 'Transformation.defense(victim,now)' in main and 'Transformation.json(p,now)' in main
assert 'Transformation.cancel(this)' in main
print('PASS awakening UI gates, server damage mitigation, snapshot and restore contracts')
with (root/'docs/reference/live_inventory/awakening.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
assert len(rows)==6 and len({(r['race'],r['tier']) for r in rows})==6
assert all(r['power_required']=='240' and r['signature_rank_required']=='2' for r in rows if r['tier']=='2')
print('PASS six form records, legacy and awakening prerequisites')
