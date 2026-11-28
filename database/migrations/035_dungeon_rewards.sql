ALTER TABLE characters ADD COLUMN IF NOT EXISTS dungeon_rewards text NOT NULL DEFAULT '0,0,0' CHECK (dungeon_rewards ~ '^[0-9]{1,19},[0-3],[0-9]{1,2}$');
