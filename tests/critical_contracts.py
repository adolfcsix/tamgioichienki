from pathlib import Path
import re
r=Path(__file__).resolve().parents[1];a=(r/'server/src/AccountStore.java').read_text();j=(r/'server/src/Main.java').read_text();s=(r/'client/main.gd').read_text();db=(r/'database/migrations/031_critical_training.sql').read_text()
assert 'DEFAULT 0 CHECK (critical_rank BETWEEN 0 AND 10)' in db and '031_critical_training.sql' in a and 'critical_rank=?' in a and 'r.getInt("critical_rank")' in a and 'st.setInt(76,c.training().critical())' in a
print('PASS durable critical rank migration default and persistence contract (static)')
assert j.count('directStrike(')==2 and 'directStrike(p,m,skill,damage,healed,now,RANDOM.nextInt(100))' in j and 'if(!hit(p,m,skill,strike.damage(),healed,now,0))return false;' in j
assert '"CRITICAL_HIT":"Chí mạng!"' in s and '"CRITICAL":"critical"' in s and 'training.get("criticalChance",0)' in s
print('PASS server-owned direct roll, shared hit, confirmed event, snapshot-driven client')
assert '"criticalCap":10' in (r/'client/tests/classic_stats_smoke.gd').read_text()
print('PASS runtime smoke extended (not executed offline)')
