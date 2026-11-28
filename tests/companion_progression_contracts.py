"""Static integration contracts, not Godot or PostgreSQL runtime tests."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
client=(ROOT/'client/main.gd').read_text()
assert 'HP %d/%d · KI %d/%d' in client and 'XP %d/%d' in client
assert 'pet_stats.get("maxHp",60)' in client and 'pet_stats.get("maxKi",40)' in client and 'pet_stats.get("nextXp",12)' in client
assert 'int(pet_stats.get("hp",60)) == int(pet_stats.get("maxHp",60))' in client
assert 'int(pet_stats.get("ki",40)) == int(pet_stats.get("maxKi",40))' in client
print('PASS dynamic resource display, XP threshold and recovery button contracts')
old=(ROOT/'database/migrations/017_companion_combat.sql').read_text();new=(ROOT/'database/migrations/036_companion_progression.sql').read_text()
assert 'characters_pet_progression_xp_check' in old and 'IF NOT EXISTS (SELECT 1 FROM pg_constraint' in old
assert 'pet_xp BETWEEN 0 AND 47' in new and 'pet_hp BETWEEN 0 AND 60 + 5' in new and 'pet_ki BETWEEN 0 AND 40 + 4' in new
for suffix in ['hp','ki','xp']:
    assert 'DROP CONSTRAINT IF EXISTS characters_pet_'+suffix+'_check' in new
    assert 'DROP CONSTRAINT IF EXISTS characters_pet_progression_'+suffix+'_check' in new
assert '036_companion_progression.sql' in (ROOT/'server/src/AccountStore.java').read_text()
print('PASS legacy cap guard, idempotent constraint definitions and migration registration')
