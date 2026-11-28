ALTER TABLE characters ADD COLUMN IF NOT EXISTS critical_rank integer NOT NULL DEFAULT 0 CHECK (critical_rank BETWEEN 0 AND 10);
