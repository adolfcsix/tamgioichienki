-- Historical bootstrap, skip the old cap after migration 040.
DO $$ BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_story_mastery_check') THEN
-- Separate post-campaign progress preserves the seven original chapters.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS story_trials integer NOT NULL DEFAULT 0;
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_story_trials_check;
ALTER TABLE characters ADD CONSTRAINT characters_story_trials_check CHECK (
 story_trials BETWEEN 0 AND 4 AND (story_trials=0 OR story_chapter=7));
END IF;
END $$;
