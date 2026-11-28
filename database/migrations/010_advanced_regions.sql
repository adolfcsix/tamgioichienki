-- Preserve map IDs 0..5. Private home IDs 6..8 remain session-only.
-- New advanced maps may only be saved for the correct race after tutorial completion.
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_public_map_v2_check') THEN
  ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_map_check;
  ALTER TABLE characters ADD CONSTRAINT characters_public_map_v2_check
   CHECK (map BETWEEN 0 AND 5 OR (map = 9+race AND quest >= 5));
 END IF;
END $$;
