-- Additive quest progress; old characters start unaccepted.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS regional_stage integer NOT NULL DEFAULT 0 CHECK (regional_stage BETWEEN 0 AND 2);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS regional_normal integer NOT NULL DEFAULT 0 CHECK (regional_normal BETWEEN 0 AND 2);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS regional_elite integer NOT NULL DEFAULT 0 CHECK (regional_elite BETWEEN 0 AND 1);
