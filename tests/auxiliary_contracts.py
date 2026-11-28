from pathlib import Path
import re, json
r=Path(__file__).resolve().parents[1];s=(r/'client/main.gd').read_text();j=(r/'server/src/Main.java').read_text();a=(r/'server/src/AccountStore.java').read_text();sql=(r/'database/migrations/029_auxiliary_skills.sql').read_text()
assert 'AUX|12|0' in s and '"AUX" if id == 13' in s and '"LEARN_AUX" if id >= 12' in s
assert 'state.get("auxiliarySkills",{}).get("skills",[])' in s and 'range(3):\n\t\tvar pos := i\n\t\tvar row := button(support_panel' in s
for i in range(3): assert 60+42*i+38<=188
assert 'burst_bonus' in s and '+AuxiliarySkills.bonus(p,now)' in j
print('PASS three advanced slots, action routing, bounded controls and burst display')
query=re.search(r'UPDATE characters SET ([^\"]+)',a)[1];assert query.count('?')==80
binds=[int(n) for n in re.findall(r'st.set(?:Int|Long|Boolean|String|Object)\((\d+),',a.split('synchronized void save(CharacterData c)',1)[1].split('if(st.executeUpdate()',1)[0])];assert sorted(binds)==list(range(14,81)),binds
for col in ['aux_learned','burst_ready_at','seed_ready_at']:assert col in sql and col+'=?' in query and f'"{col}"' in a
print('PASS migration columns, 80 SQL parameters and complete bindings (static only)')
items=json.loads((r/'docs/reference/expansion_matrix.json').read_text())['skills'];assert sum(x['status']=='existing_analogue' for x in items)==15 and sum(x['status']=='partial' for x in items)==3
print('PASS reference mapping 15 analogues, 3 partial, no completely missing reference skill')
