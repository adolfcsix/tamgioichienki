-- Historical bootstrap only; never reinstate legacy caps after progression migration.
DO $$ BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_pet_progression_xp_check') THEN
ALTER TABLE characters ADD COLUMN IF NOT EXISTS pet_hp integer NOT NULL DEFAULT 60 CHECK (pet_hp BETWEEN 0 AND 60),
 ADD COLUMN IF NOT EXISTS pet_ki integer NOT NULL DEFAULT 40 CHECK (pet_ki BETWEEN 0 AND 40),
 ADD COLUMN IF NOT EXISTS pet_xp integer NOT NULL DEFAULT 0 CHECK (pet_xp BETWEEN 0 AND 12),
 ADD COLUMN IF NOT EXISTS pet_ready_at bigint NOT NULL DEFAULT 0 CHECK (pet_ready_at >= 0);
END IF;
END $$;
