-- Existing characters start with no support cooldown; active shields are never persisted.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_heal_ready_at bigint NOT NULL DEFAULT 0 CHECK (support_heal_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_shield_ready_at bigint NOT NULL DEFAULT 0 CHECK (support_shield_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_regen_ready_at bigint NOT NULL DEFAULT 0 CHECK (support_regen_ready_at >= 0);
