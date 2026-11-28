ALTER TABLE characters ADD COLUMN IF NOT EXISTS offense_learned integer NOT NULL DEFAULT 0 CHECK (offense_learned BETWEEN 0 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS pierce_ready_at bigint NOT NULL DEFAULT 0 CHECK (pierce_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS volley_ready_at bigint NOT NULL DEFAULT 0 CHECK (volley_ready_at >= 0);
