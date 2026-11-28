-- The Java restore path validates exact worn gear and quality. SQL enforces the hard envelope.
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_trained_hp_check, DROP CONSTRAINT IF EXISTS characters_trained_ki_check;
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_gear_hp_check, DROP CONSTRAINT IF EXISTS characters_gear_ki_check;
ALTER TABLE characters ADD CONSTRAINT characters_gear_hp_check CHECK (hp BETWEEN 0 AND 100 + hp_rank * CASE race WHEN 0 THEN 5 WHEN 1 THEN 7 ELSE 4 END + 48), ADD CONSTRAINT characters_gear_ki_check CHECK (ki BETWEEN 0 AND 100 + ki_rank * CASE race WHEN 1 THEN 4 ELSE 5 END + 26);
