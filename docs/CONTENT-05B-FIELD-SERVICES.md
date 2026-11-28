# CONTENT-05B — Trạm tiếp tế, dịch chuyển và hồ sơ vật phẩm
Base CONTENT-05A. Gameplay-first. Three existing maps, no new map or visual assets. Names and fee are project trial choices, not NRO values.

| Map | Outpost | Mineral guardian |
|---|---|---|
| 16 Hẻm Bão | Phong Nham | Nham Trấn |
| 17 Đầm Linh Mộc | Cổ Mộc | Rễ Vệ |
| 18 Mỏ Tinh Uyên | Tinh Thạch | Hắc Tinh Vệ |

Outpost x120, radius 55, requires living character and own deep prerequisites. Combat remains possible; no invulnerability. Hub envoy x720/radius70 offers OUT for 10 gold; BACK from outpost is free. Keeps previous zone for outward travel, hub only zone 1. Explicit direction prevents duplicate OUT from returning the player. Cannot provide a destination map. Existing movement, cast, companion and form cancellation, existing save path; no SQL migration. Cold login from hub remains home village, not the outpost. Old physical gates unchanged. Outpost buys are restricted to beans (3 gold, stack 99) and stones (8 gold, stack 99), no selling. Existing shop checks and persistence apply; no free material production. Confirmed kills of role-2 guardians produce an extra owned stone, existing elites still drop stones. Existing 30s/32 drops per room, range 48, ownership and expiry rules apply. No autonomous mining or new stack type.

## Item dossier
`docs/reference/live_inventory/item_dossier.tsv`: 27 distinct IDs (25 gear + bean + stone), 77 item/quality rows. Quality 0/1/2 = common/rare/exceptional. The dossier lists theoretical stat combinations, including rows whose source is `none`; zero buy/sell price indicates unavailable rather than free. `bag_cap` for common gear is shared inventory capacity, not per-item cap. Source lists are potential combat/drop/shop/tree sources derived from code; not guaranteed drops, not a full playthrough. Attack/defense at maximum permitted refinement includes quality, excludes set and training bonuses. `forge_costs.tsv` lists all nine supported ranks. Regenerate using `java -cp build ItemDossier docs/reference/live_inventory` after compiling server and test Java. All previous Excel and art retained.

## Testing and next steps
Java unit and local guest TCP, including seeded prerequisites. PostgreSQL and Godot still require acceptance; no full playthrough or load/soak. Next CONTENT-06: species-level AI, distinct attack mechanics, ecology and targeted loot. Future additions: specialist training, extraction profession, cross-race travel and additional map types; not implemented here.
