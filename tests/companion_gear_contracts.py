from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
client=(ROOT/'client/main.gd').read_text(); migration=(ROOT/'database/migrations/037_companion_gear.sql').read_text()
for slot in ['bracer','guard']:
    for field in ['Max','Level','Stones']:
        assert f'training.get("{slot}{field}"' in client
    assert f'DROP CONSTRAINT IF EXISTS characters_pet_{slot}_check' in migration
assert 'PET_STONE_LOW' in client and 'aptitude.get("signatureBonus",0)' in client
print('PASS client dynamic gear caps, prerequisites, stone costs and aptitude tooltip')
assert 'pet_xp>=47 THEN 6 WHEN pet_xp>=30 THEN 5 WHEN pet_xp>=17 THEN 4 ELSE 3' in migration
assert '037_companion_gear.sql' in (ROOT/'server/src/AccountStore.java').read_text()
assert 'CompanionTraining.validate(this)' in (ROOT/'server/src/Main.java').read_text()
print('PASS static SQL and restore contracts (not PostgreSQL execution)')
