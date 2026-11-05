# 02: Key Cap beside a Slot whose Icon has a dotted border

**What to build:** A Slot whose Icon is drawn with a dotted border (Incinerator FRV) gets a Key Cap like every other listed Slot.

Key Caps follow the Slots whose Icon is in place, and an Icon counts as in place only when all four edges are sharp along most of their length. The FRV's dotted border fails that, so its row shows no Key Cap even when callable. Its Code is read regardless (Codes do not depend on Icons), so the Trigger Key itself is not affected.

The care needed: the same check decides whether the menu is open (a run of Icons in place) and keeps a menu still sliding in, or a closed menu with a row flashing up, from counting as open.

**Found:** 2026-11-04, Incinerator FRV at Slot 3, for example `logs/failed_calls/20261104-213035-867.png` and `20261104-220055-193.png`: Key Caps 1, 2, 4 to 8, none beside Slot 3.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] A grab with Incinerator FRV is a menu fixture, and its Slot reads as having its Icon in place
- [ ] `menu_sliding_in`, `closed_menu_one_row_showing` and `menu_closed_bright_sky` still read as not open, and every other menu fixture lists the same Icons as now
- [ ] (player) In-game: the Incinerator FRV row shows a Key Cap

## Comments
