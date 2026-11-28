-- WORLD-02A development candidate. Existing public IDs remain valid; home IDs stay session-only.
-- Keep the legacy constraint name because migration 010 runs on every startup.
-- A comment marks this upgrade so subsequent startups do not replace the constraint again.
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass
    AND conname='characters_public_map_v2_check'
    AND obj_description(oid,'pg_constraint') IN ('WORLD-02A frontier v1','WORLD-02C3 expedition v1','CONTENT-05A deep v1')) THEN
  ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_public_map_v2_check;
  ALTER TABLE characters ADD CONSTRAINT characters_public_map_v2_check CHECK (
   map BETWEEN 0 AND 5 OR (map=9+race AND quest>=5)
   OR (map=12+race AND quest>=5 AND regional_stage=2));
  COMMENT ON CONSTRAINT characters_public_map_v2_check ON characters IS 'WORLD-02A frontier v1';
 END IF;
END $$;
