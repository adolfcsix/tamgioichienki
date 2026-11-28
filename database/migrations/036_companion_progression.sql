-- Retain all existing pet XP and vitals. Migration 017 adds columns only if absent.
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_pet_hp_check,
 DROP CONSTRAINT IF EXISTS characters_pet_ki_check,
 DROP CONSTRAINT IF EXISTS characters_pet_xp_check,
 DROP CONSTRAINT IF EXISTS characters_pet_progression_hp_check,
 DROP CONSTRAINT IF EXISTS characters_pet_progression_ki_check,
 DROP CONSTRAINT IF EXISTS characters_pet_progression_xp_check;
ALTER TABLE characters ADD CONSTRAINT characters_pet_progression_xp_check CHECK (pet_xp BETWEEN 0 AND 47),
 ADD CONSTRAINT characters_pet_progression_hp_check CHECK (pet_hp BETWEEN 0 AND 60 + 5 * CASE WHEN pet_xp >= 47 THEN 5 WHEN pet_xp >= 38 THEN 4 WHEN pet_xp >= 30 THEN 3 WHEN pet_xp >= 23 THEN 2 WHEN pet_xp >= 17 THEN 1 ELSE 0 END),
 ADD CONSTRAINT characters_pet_progression_ki_check CHECK (pet_ki BETWEEN 0 AND 40 + 4 * CASE WHEN pet_xp >= 47 THEN 5 WHEN pet_xp >= 38 THEN 4 WHEN pet_xp >= 30 THEN 3 WHEN pet_xp >= 23 THEN 2 WHEN pet_xp >= 17 THEN 1 ELSE 0 END);
