# ART-09G — Visual consistency (candidate)

Scope: focused readability and portrait consistency pass on ART-09F.3. Keep the existing 640×360 logical canvas and control layout. No new art assets, combat actions, server changes, schema changes or dependencies.

- HUD player name, power and gold now occupy three bounded rows at x=56, y=1/18/35, width=184, height=17. Power and gold retain the complete integer value instead of abbreviating it. Ellipsis protects the column if text is too wide. Map button clips overflowing text and exposes its full title in a tooltip.
- A single centered outlined world caption function now handles nine call sites (portal, village elder, merchant, blacksmith, Boss, advanced monster, companion, player and specialist). Color conventions remain unchanged. This is a readability pass, not an overlap-avoidance system for crowds.
- HUD portrait chooses the same race/form row as the world sprite using the existing motion_form helper; fused state has priority. No additional atlas or animation clock.
- New `tests/visual_consistency.py` checks nominal rectangles, source contracts, nine form combinations and runtime gate registration. New `client/tests/visual_consistency_smoke.gd` checks actual control rectangles with long text, map clipping and the form helper when Godot is available. Run via `python scripts/verify_runtime.py`.

Acceptance still open: Godot import, actual font metrics, Vietnamese text legibility at different window sizes, dense crowd overlap, touch UI, sound and animation presentation, PostgreSQL and long soak. This candidate does not claim commercial-grade art consistency or complete runtime acceptance. No icon redesign or new third-party assets in this pass.
