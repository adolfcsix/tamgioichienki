-- Independent field contract ledger; existing optional quests are unchanged.
ALTER TABLE characters ADD COLUMN IF NOT EXISTS field_contract text NOT NULL DEFAULT '0,0,0,0' CHECK (field_contract ~ '^[0-9]{1,19},[0-4],[0-3],[01]$');
