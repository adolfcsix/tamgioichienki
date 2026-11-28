-- Absent metadata means common; all old equipment retains its stats.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS item_qualities text NOT NULL DEFAULT '';
