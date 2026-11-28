-- Additive migration; old characters get an empty personal warehouse.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS warehouse_beans INTEGER NOT NULL DEFAULT 0 CHECK (warehouse_beans BETWEEN 0 AND 999);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS warehouse_gloves INTEGER NOT NULL DEFAULT 0 CHECK (warehouse_gloves BETWEEN 0 AND 99);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS warehouse_gear TEXT NOT NULL DEFAULT '' CHECK (length(warehouse_gear) <= 600);
