-- Preserve tutorial stages 0–3; append training and equipment milestones.
-- Original PostgreSQL auto-generated name from migration 001.
ALTER TABLE characters
 DROP CONSTRAINT IF EXISTS characters_quest_check,
 ADD CONSTRAINT characters_quest_check CHECK (quest BETWEEN 0 AND 5);
