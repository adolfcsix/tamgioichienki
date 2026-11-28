from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
j=(root/'server/src/Main.java').read_text();a=(root/'server/src/AccountStore.java').read_text();s=(root/'client/main.gd').read_text();db=(root/'database/migrations/030_stat_training.sql').read_text();support=(root/'server/src/SupportSkills.java').read_text()
assert '030_stat_training.sql' in a
for col in ['hp_rank','ki_rank','defense_rank']:
    assert col in db and col+'=?' in a and f'r.getInt("{col}")' in a
assert 'DROP CONSTRAINT IF EXISTS characters_hp_check' in db and 'DROP CONSTRAINT IF EXISTS characters_ki_check' in db
assert 'CASE race WHEN 0 THEN 5 WHEN 1 THEN 7 ELSE 4 END' in db and 'CASE race WHEN 1 THEN 4 ELSE 5 END' in db
print('PASS migration defaults, race-specific resource constraints and persistence binding (static)')
for snippet in ['Math.min(StatTraining.maxHp(p),p.hp+45)','Math.min(StatTraining.maxKi(p),p.ki+45)','StatTraining.maxHp(p)-p.hp','p.hp=StatTraining.maxHp(p);p.ki=StatTraining.maxKi(p);','m.brain.strikeDamage(m)-StatTraining.defense(victim)']:
    assert snippet in j,snippet
assert 'Math.min(StatTraining.maxHp(p),p.hp+s.hp())' in support and 'Math.min(StatTraining.maxKi(p),p.ki+s.restoreKi())' in support
print('PASS bean, signature, support, respawn and PvE mitigation use trained caps')
assert 'TRAIN_STAT|%s|%d' in s and 'state.get("statTraining",{})' in s and 'float(max_value)' in s and 'HP %d/%d · KI %d/%d' in s
assert 'classic_stats_smoke.gd' in (root/'scripts/verify_runtime.py').read_text()
print('PASS client snapshot-driven training and resource bars, runtime smoke registered')
