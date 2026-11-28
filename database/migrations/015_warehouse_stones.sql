-- Existing stock remains in the bag; new warehouse balance starts at zero.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS warehouse_stones integer NOT NULL DEFAULT 0 CHECK (warehouse_stones BETWEEN 0 AND 999);
