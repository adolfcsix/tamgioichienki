-- Independent one-time frontier collection progress; existing chapters remain unchanged.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_side_stage integer NOT NULL DEFAULT 0;
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_samples integer NOT NULL DEFAULT 0;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='frontier_sample_state_valid') THEN
  ALTER TABLE characters ADD CONSTRAINT frontier_sample_state_valid CHECK (
   frontier_side_stage BETWEEN 0 AND 2 AND frontier_samples BETWEEN 0 AND 3
   AND (frontier_side_stage<>0 OR frontier_samples=0)
   AND (frontier_side_stage<>2 OR frontier_samples=3)
   AND (frontier_stage>=2 OR frontier_side_stage=0)
  );
 END IF;
END $$;
