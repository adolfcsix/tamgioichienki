-- Existing gloves/beans and recovery tree are untouched.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS gear TEXT NOT NULL DEFAULT '' CHECK (length(gear) <= 600);
