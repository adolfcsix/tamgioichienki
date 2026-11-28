-- Existing characters start with both frontier chapters unaccepted.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_stage integer NOT NULL DEFAULT 0;
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_first integer NOT NULL DEFAULT 0;
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_second integer NOT NULL DEFAULT 0;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='frontier_quest_state_valid') THEN
  ALTER TABLE characters ADD CONSTRAINT frontier_quest_state_valid CHECK (
   frontier_stage BETWEEN 0 AND 4 AND frontier_first BETWEEN 0 AND 2 AND frontier_second BETWEEN 0 AND 1
   AND (frontier_stage % 2 = 1 OR (frontier_first=0 AND frontier_second=0))
  );
 END IF;
END $$;
