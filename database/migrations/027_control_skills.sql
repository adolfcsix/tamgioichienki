ALTER TABLE characters ADD COLUMN IF NOT EXISTS control_learned integer NOT NULL DEFAULT 0 CHECK (control_learned BETWEEN 0 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS stun_ready_at bigint NOT NULL DEFAULT 0 CHECK (stun_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS blink_ready_at bigint NOT NULL DEFAULT 0 CHECK (blink_ready_at >= 0);
