"""Check reference snapshot integrity and shop UI/authority contracts (not Godot runtime)."""
from pathlib import Path
import hashlib,json,zipfile,xml.etree.ElementTree as ET
r=Path(__file__).resolve().parents[1]; ref=r/'docs/reference'; data=json.loads((ref/'nro_workbook.json').read_text()); sheets=data['sheets']; workbook=ref/data['source']
assert hashlib.sha256(workbook.read_bytes()).hexdigest()==data['sha256']
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(workbook) as z:
    names=[s.attrib['name'] for s in ET.fromstring(z.read('xl/workbook.xml')).findall('s:sheets/s:sheet',ns)]
    formula_count=sum(len(ET.fromstring(z.read(n)).findall('.//s:f',ns)) for n in z.namelist() if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'))
assert list(sheets)==names and len(names)==17
assert sum(len(row) for s in sheets.values() for row in s['formulas'])==formula_count
print(f'PASS original workbook hash, {len(names)} sheets and {formula_count} formula records')
manifest=json.loads((ref/'expansion_matrix.json').read_text()); skills=manifest['skills']
assert [(x['race'],x['reference']) for x in skills]==[(x[0],x[1]) for x in sheets['Kỹ năng']['rows'][1:]]
assert all(x['status'] in ['existing_analogue','partial','planned'] and x['acceptance'] for x in skills)
assert set(manifest['coverage'])==set(sheets)-{'Đọc trước','Kỹ năng'}
print('PASS 18 skill reference rows mapped; every remaining subject has a coverage entry')
s=(r/'client/main.gd').read_text(); j=(r/'server/src/Shop.java').read_text()
assert 'range(1,8)' in s and 'shop_selected' in s and 'shop_comparison(type,count)' in s
assert 'state.get("refinements",{})' in s.split('func shop_comparison(',1)[1].split('\nfunc ',1)[0]
assert 'state.get("qualities",{})' in s.split('func shop_comparison(',1)[1].split('\nfunc ',1)[0]
assert 'case 7->8' in j and 'type==7?p.stones' in j and 'if(type==7)p.stones+=qty' in j
assert 'update_npc()' in s.split('func confirm_shop(',1)[1].split('\nfunc ',1)[0]
print('PASS seven-item catalog, current equipment comparison and fresh confirmation gate')
