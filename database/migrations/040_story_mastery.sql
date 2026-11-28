-- Preserve stages 0–4 and expand the expedition chain to stage 7.
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_story_trials_check;
DO $$ BEGIN
IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conrelid='characters'::regclass AND conname='characters_story_mastery_check') THEN
ALTER TABLE characters ADD CONSTRAINT characters_story_mastery_check CHECK (story_trials BETWEEN 0 AND 7 AND (story_trials=0 OR story_chapter=7));
END IF;
END $$;
