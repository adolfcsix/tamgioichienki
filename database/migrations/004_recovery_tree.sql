ALTER TABLE characters ADD COLUMN IF NOT EXISTS tree_level INTEGER NOT NULL DEFAULT 1 CHECK (tree_level BETWEEN 1 AND 3);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS tree_stock INTEGER NOT NULL DEFAULT 3 CHECK (tree_stock BETWEEN 0 AND 7);
ALTER TABLE characters ADD COLUMN IF NOT EXISTS tree_next_at BIGINT NOT NULL DEFAULT 0 CHECK (tree_next_at >= 0);
DO $$ BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_constraint WHERE conname='characters_tree_consistency' AND conrelid='characters'::regclass) THEN
    ALTER TABLE characters ADD CONSTRAINT characters_tree_consistency CHECK (tree_stock <= 3+2*(tree_level-1) AND ((tree_stock=3+2*(tree_level-1))=(tree_next_at=0)));
  END IF;
END $$;
