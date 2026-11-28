ALTER TABLE characters ADD COLUMN IF NOT EXISTS hp_rank integer NOT NULL DEFAULT 0 CHECK (hp_rank BETWEEN 0 AND 20);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS ki_rank integer NOT NULL DEFAULT 0 CHECK (ki_rank BETWEEN 0 AND 20);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS defense_rank integer NOT NULL DEFAULT 0 CHECK (defense_rank BETWEEN 0 AND 10);
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_hp_check, DROP CONSTRAINT IF EXISTS characters_ki_check;
DO $$ BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_gear_hp_check') THEN
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_trained_hp_check, DROP CONSTRAINT IF EXISTS characters_trained_ki_check;
ALTER TABLE characters ADD CONSTRAINT characters_trained_hp_check CHECK (hp BETWEEN 0 AND 100 + hp_rank * CASE race WHEN 0 THEN 5 WHEN 1 THEN 7 ELSE 4 END), ADD CONSTRAINT characters_trained_ki_check CHECK (ki BETWEEN 0 AND 100 + ki_rank * CASE race WHEN 1 THEN 4 ELSE 5 END);
END IF;
END $$;
