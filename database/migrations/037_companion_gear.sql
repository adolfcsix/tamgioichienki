-- Existing rank 0–3 remains valid at any XP. Prior ADD COLUMN IF NOT EXISTS migrations do not re-add checks.
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_pet_bracer_check,
 DROP CONSTRAINT IF EXISTS characters_pet_guard_check,
 DROP CONSTRAINT IF EXISTS characters_pet_gear_progression_check;
ALTER TABLE characters ADD CONSTRAINT characters_pet_gear_progression_check CHECK (
 pet_bracer BETWEEN 0 AND 6 AND pet_guard BETWEEN 0 AND 6
 AND greatest(pet_bracer,pet_guard) <= CASE WHEN pet_xp>=47 THEN 6 WHEN pet_xp>=30 THEN 5 WHEN pet_xp>=17 THEN 4 ELSE 3 END);
