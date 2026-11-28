-- One-time shared expedition. Preserve all prior map and quest constraints.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS frontier_boss_stage integer NOT NULL DEFAULT 0;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='frontier_boss_state_valid') THEN
  ALTER TABLE characters ADD CONSTRAINT frontier_boss_state_valid CHECK (frontier_boss_stage BETWEEN 0 AND 3 AND (frontier_boss_stage=0 OR frontier_stage=4));
 END IF;
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_public_map_v2_check' AND obj_description(oid,'pg_constraint') IN ('WORLD-02C3 expedition v1','CONTENT-05A deep v1')) THEN
  ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_public_map_v2_check;
  ALTER TABLE characters ADD CONSTRAINT characters_public_map_v2_check CHECK (
   map BETWEEN 0 AND 5 OR (map=9+race AND quest>=5)
   OR (map=12+race AND quest>=5 AND regional_stage=2)
   OR (map=9 AND race<>0 AND zone=2 AND quest>=5 AND regional_stage=2 AND frontier_stage=4 AND frontier_boss_stage>=1));
  COMMENT ON CONSTRAINT characters_public_map_v2_check ON characters IS 'WORLD-02C3 expedition v1';
 END IF;
END $$;
