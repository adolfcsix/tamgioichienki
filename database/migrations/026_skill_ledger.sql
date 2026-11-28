-- Legacy skill_ready_at remains a shared lower bound until it expires naturally.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS bolt_ready_at bigint NOT NULL DEFAULT 0 CHECK (bolt_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS signature_ready_at bigint NOT NULL DEFAULT 0 CHECK (signature_ready_at >= 0);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_heal_rank integer NOT NULL DEFAULT 1 CHECK (support_heal_rank BETWEEN 1 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_shield_rank integer NOT NULL DEFAULT 1 CHECK (support_shield_rank BETWEEN 1 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS support_regen_rank integer NOT NULL DEFAULT 1 CHECK (support_regen_rank BETWEEN 1 AND 3);
