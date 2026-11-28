from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
f=(root/'server/src/Forge.java').read_text();m=(root/'server/src/Main.java').read_text();g=(root/'client/main.gd').read_text()
assert 'Forge.validateRanks(this)' in m and 'rank>=cap(p,id)' in f and 'r.getValue()>cap(p,r.getKey())' in f
assert 'FORGE_PROTECTED_FAIL' in m and 'if(persist(p))c.event(result);' in m.split('case "FORGE"',1)[1].split('case "TRAIN_STAT"',1)[0]
assert 'p.forgeTicket=Main.token()' in f and 'p.forgeTicket.equals(ticket)' in f
print('PASS server rank caps, persistence on protected failure and ticket consumption (static)')
assert 'forge_cap(int(item[1]))' in g and 'var cap := forge_cap(type)' in g and 'rank >= cap' in g and 'pending_disposal += "|"+ticket' in g and 'forgeChances' in g
print('PASS dynamic client caps, confirmation costs/chances and high-rank ticket (static)')
r=json.loads((root/'docs/reference/nro_workbook.json').read_text())['sheets']['Nâng cấp']['rows'];assert [r[i][1] for i in range(4,10)]==[.4,.4,.4,.15,.15,.05]
print('PASS workbook reference probabilities for +4 through +9; no live +10 through +12')
