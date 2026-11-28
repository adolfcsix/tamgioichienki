-- Preserve every legacy checkpoint; add only the owned, unlocked deep route.
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_public_map_v2_check' AND obj_description(oid,'pg_constraint')='CONTENT-05A deep v1') THEN
  ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_public_map_v2_check;
  ALTER TABLE characters ADD CONSTRAINT characters_public_map_v2_check CHECK (
   map BETWEEN 0 AND 5 OR (map=9+race AND quest>=5)
   OR (map=12+race AND quest>=5 AND regional_stage=2)
   OR (map=9 AND race<>0 AND zone=2 AND quest>=5 AND regional_stage=2 AND frontier_stage=4 AND frontier_boss_stage>=1)
   OR (map=16+race AND quest>=5 AND regional_stage=2 AND frontier_stage=4 AND power>=160));
  COMMENT ON CONSTRAINT characters_public_map_v2_check ON characters IS 'CONTENT-05A deep v1';
 END IF;
END $$;
