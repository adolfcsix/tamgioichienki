ALTER TABLE characters ADD COLUMN IF NOT EXISTS aux_learned integer NOT NULL DEFAULT 0 CHECK (aux_learned BETWEEN 0 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS burst_ready_at bigint NOT NULL DEFAULT 0 CHECK (burst_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS seed_ready_at bigint NOT NULL DEFAULT 0 CHECK (seed_ready_at >= 0);
