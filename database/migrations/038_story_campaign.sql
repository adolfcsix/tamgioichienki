-- Existing characters begin the campaign without losing their original quest progress.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS story_chapter integer NOT NULL DEFAULT 0,
 ADD COLUMN IF NOT EXISTS story_guards integer NOT NULL DEFAULT 0,
 ADD COLUMN IF NOT EXISTS story_elites integer NOT NULL DEFAULT 0;
ALTER TABLE characters DROP CONSTRAINT IF EXISTS characters_story_campaign_check;
ALTER TABLE characters ADD CONSTRAINT characters_story_campaign_check CHECK (
 story_chapter BETWEEN 0 AND 7 AND story_guards BETWEEN 0 AND 2 AND story_elites BETWEEN 0 AND 1
 AND (story_chapter=5 OR (story_guards=0 AND story_elites=0)));
