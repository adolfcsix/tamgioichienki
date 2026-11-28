-- Existing purchased bracers retain rank and equipped status; deterministic backfill only once.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS pet_bracer_id uuid,
 ADD COLUMN IF NOT EXISTS pet_bracer_worn boolean NOT NULL DEFAULT false,
 ADD COLUMN IF NOT EXISTS pet_guard integer NOT NULL DEFAULT 0 CHECK (pet_guard BETWEEN 0 AND 3),
 ADD COLUMN IF NOT EXISTS pet_guard_id uuid,
 ADD COLUMN IF NOT EXISTS pet_guard_worn boolean NOT NULL DEFAULT false;
UPDATE characters SET pet_bracer_id=md5(account_id::text || ':companion-bracer')::uuid, pet_bracer_worn=true
 WHERE pet_bracer>0 AND pet_bracer_id IS NULL;
DO $$ BEGIN
 IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='companion_equipment_valid') THEN
  ALTER TABLE characters ADD CONSTRAINT companion_equipment_valid CHECK (
   ((pet_bracer=0)=(pet_bracer_id IS NULL)) AND ((pet_guard=0)=(pet_guard_id IS NULL))
   AND (NOT pet_bracer_worn OR pet_bracer_id IS NOT NULL) AND (NOT pet_guard_worn OR pet_guard_id IS NOT NULL)
   AND (pet_bracer_id IS NULL OR pet_guard_id IS NULL OR pet_bracer_id<>pet_guard_id));
 END IF;
END $$;
