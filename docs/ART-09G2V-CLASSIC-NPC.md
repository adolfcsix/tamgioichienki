# ART-09G.2V — Classic NPC & Dialogue

- Non-shop dialogue uses a 400×186 panel at (120,158), rather than 496×270; declared area drops 44.4%. Portraits reuse existing mentor, merchant, forge, specialist and native-character atlas regions. Merchant retains its larger transaction panel. No new external assets.
- Mentor: main quest accept/claim, signature skill training, journal. Trainer: existing skill training and skill book. Frontier guide: existing frontier/expedition journal. Forge: equipment bag. Keeper: warehouse. Hub envoy: existing HUB_INFO. Shop: existing item, quantity, confirmation and equipment sale.
- Seven role proximity checks, existing priority order, modal movement stop, close on loss of proximity or HP, pending shop command cleanup. Price data absent disables buy/sell; confirmation checks proximity and health again. Server remains authoritative, no protocol changes.
- Role options now precede forge, keeper, frontier and hub actions. Shop still opens directly. Guide/trainer/envoy reuse the existing native portrait, not unique newly drawn NPC art.
- `python tests/classic_npc.py` checks declared geometry, actual atlas crops and source routing; `classic_npc_smoke.gd` is registered in the runtime gate. Actual font sizes, mouse/touch behavior and engine parse/run require Godot 4. See `docs/evidence/art09g-classic-npc/summary.json` for executed results.
