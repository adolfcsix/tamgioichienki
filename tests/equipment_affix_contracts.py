from pathlib import Path
root=Path(__file__).resolve().parents[1]
main=(root/'server/src/Main.java').read_text();sql=(root/'database/migrations/032_equipment_affixes.sql').read_text();old=(root/'database/migrations/030_stat_training.sql').read_text();store=(root/'server/src/AccountStore.java').read_text();client=(root/'client/main.gd').read_text()
assert '032_equipment_affixes.sql' in store and store.index('030_stat_training.sql')<store.index('032_equipment_affixes.sql')
assert "conname='characters_gear_hp_check'" in old and 'IF NOT EXISTS (SELECT' in old
assert 'END IF;' in old and 'END $$;' in old
assert '+ 48)' in sql and '+ 26)' in sql and 'DROP CONSTRAINT IF EXISTS characters_trained_hp_check' in sql
print('PASS static migration replay guard and bounded SQL envelope (not database execution)')
restore=main.split('void restore(AccountStore.CharacterData d)',1)[1].split('Player(int id',1)[0]
assert restore.index('qualities=ItemQuality.decode')<restore.index('hp>StatTraining.maxHp(this)')
assert 'p.gear=changed;EquipmentAffixes.clampResources(p);if(persist(p))' in main
assert 'EquipmentAffixes.json(p)' in main
assert 'func item_affix_info' in client and 'item_info(type,quality)' in client
print('PASS restore ordering, removal clamp, snapshot and client quality detail contracts')
