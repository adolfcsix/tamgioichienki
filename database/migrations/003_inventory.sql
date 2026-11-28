-- Preserve existing bean balance; only new inventory fields are added.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS gloves INTEGER NOT NULL DEFAULT 0 CHECK (gloves BETWEEN 0 AND 10);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS glove_equipped BOOLEAN NOT NULL DEFAULT FALSE;
