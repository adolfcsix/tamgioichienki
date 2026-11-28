-- NULL marks a legacy character; server materializes deterministic IDs on first login.
-- Old count columns are retained as derived compatibility projections, not independent stock.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS glove_instances TEXT CHECK (length(glove_instances) <= 4200);
