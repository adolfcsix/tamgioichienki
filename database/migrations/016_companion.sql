-- Existing characters start without a companion. One companion per character.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS pet_mode integer NOT NULL DEFAULT 0 CHECK (pet_mode BETWEEN 0 AND 2);
