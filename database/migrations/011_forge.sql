-- Sparse per-item upgrade ranks. Existing equipment defaults to +0.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS refinements varchar(6000) NOT NULL DEFAULT '';
