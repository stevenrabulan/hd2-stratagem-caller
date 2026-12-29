# 02: Key Cap beside a Slot whose Icon has a dotted border

**What to build:** A Slot whose Icon is drawn with a dotted border (Incinerator FRV) gets a Key Cap like every other listed Slot.

Key Caps follow the Slots whose Icon is in place, and an Icon counts as in place only when all four edges are sharp along most of their length. The FRV's dotted border fails that, so its row shows no Key Cap even when callable. Its Code is read regardless (Codes do not depend on Icons), so the Trigger Key itself is not affected.

The care needed: the same check decides whether the menu is open (a run of Icons in place) and keeps a menu still sliding in, or a closed menu with a row flashing up, from counting as open.

**Found:** 2026-11-04, Incinerator FRV at Slot 3, for example `logs/failed_calls/20261104-213035-867.png` and `20261104-220055-193.png`: Key Caps 1, 2, 4 to 8, none beside Slot 3.

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [x] A grab with Incinerator FRV is a menu fixture, and its Slot reads as having its Icon in place
- [x] `menu_sliding_in`, `closed_menu_one_row_showing` and `menu_closed_bright_sky` still read as not open, and every other menu fixture lists the same Icons as now
- [ ] (player) In-game: the Incinerator FRV row shows a Key Cap

## Comments

### 2026-11-04 hand-back

- Reuses `grey_arrows_incinerator_frv` (Slot 3 FRV, from 213035-867); no new fixture. Added cases to the Icons-in-place test for it and for `grey_arrows_gas_mortar_sentry` (Slots 1 to 7).
- `_icon_in_place` in `reader.py`: an Icon is in place if all four edges are sharp (as before) OR all four edges are dotted: 45 to 55% of the edge sharp, in at least 5 separate dashes. FRV edges measure 49 to 51% with 7 dashes. All-or-nothing, so a half-sharp edge or one dotted edge alone never counts.
- Looser variant (any edge at 40%+ with 5 dashes) added false Icons past the end of menus in 7 old grabs; the tight all-four rule did not.
- Sweep of 180 saved menus (27 fixtures + 153 failed_calls), before/after: 19 differ, every one only gains Slot 3 (all the FRV grabs). `menu_open` and Codes identical in all 180; `menu_sliding_in`, `closed_menu_one_row_showing`, `menu_closed_bright_sky` still not open.
- Tests: 701 passed (baseline 699).
- Left: the (player) box: check the FRV row shows a Key Cap in game. Dash count and share window are tuned to this one border at 4K; other resolutions scale the dashes and are untested.
