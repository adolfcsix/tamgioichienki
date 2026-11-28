-- Existing characters keep all ranks; new materials start at zero.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS forge_stones integer NOT NULL DEFAULT 0 CHECK (forge_stones BETWEEN 0 AND 99);
