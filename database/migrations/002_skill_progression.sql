-- Existing characters already had access to their signature; preserve that access.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS signature_rank INTEGER NOT NULL DEFAULT 1 CHECK (signature_rank BETWEEN 0 AND 5);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS skill_ready_at BIGINT NOT NULL DEFAULT 0 CHECK (skill_ready_at >= 0);
-- New accounts start untrained. Re-running is safe and does not update existing rows.
ALTER TABLE characters ALTER COLUMN signature_rank SET DEFAULT 0;
