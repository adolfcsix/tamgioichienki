ALTER TABLE characters ADD COLUMN IF NOT EXISTS deep_materials text NOT NULL DEFAULT '0,0,0,0,0,0,0,0,0,0,0,0' CHECK (deep_materials ~ '^[0-9]{1,2}(,[0-9]{1,2}){11}$');
