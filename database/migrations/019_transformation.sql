ALTER TABLE characters ADD COLUMN IF NOT EXISTS transform_ready_at bigint NOT NULL DEFAULT 0 CHECK (transform_ready_at >= 0);
