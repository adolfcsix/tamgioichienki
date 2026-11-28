-- Additive; previous main quest state and rewards are unchanged.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS side_stage INTEGER NOT NULL DEFAULT 0 CHECK (side_stage BETWEEN 0 AND 2);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS side_harvested INTEGER NOT NULL DEFAULT 0 CHECK (side_harvested BETWEEN 0 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS daily_day BIGINT NOT NULL DEFAULT 0 CHECK (daily_day >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS daily_stage INTEGER NOT NULL DEFAULT 0 CHECK (daily_stage BETWEEN 0 AND 2);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS daily_kills INTEGER NOT NULL DEFAULT 0 CHECK (daily_kills BETWEEN 0 AND 3);
