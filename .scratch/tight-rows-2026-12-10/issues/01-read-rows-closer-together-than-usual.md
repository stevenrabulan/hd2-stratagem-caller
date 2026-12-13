# 01: Read rows closer together than usual

Status: ready-for-human

**What was built:** Each Reading now fits the spacing of the menu's rows from where its arrows sit, instead of assuming 104.4 px at 4K. Codes, Icons and Key Caps all use the fitted spacing. The usual spacing is kept whenever it puts as many arrows on a Slot's line as any other.

**Found:** 2026-12-10, 22:08 to 22:15. 8 of 8 "Slot cannot be called" beeps were Slot 3 or lower on a fully visible menu. In `logs/failed_calls/20261210-220815-336.png` 8 rows of pure-white arrows read as Slots 1 and 2 only, and only Slot 1 had a Key Cap.

**Cause:** Since 2026-12-08 the game sometimes draws the rows closer together: 100.3, 96.3 and 98.3 px measured, varying between menus. Every night up to 2026-12-07 measures 104 to 105. Slot 1 never moves, so each lower Slot drifts further from its expected line. From Slot 3 on, the drift passes the 0.08-Slot tolerance and the arrows are discarded as clutter.

**Fix:** `_slot_pitch` in `stratagem_caller/reader.py` scores spacings from 90 to 112 px (step 0.25) by how many arrows they put on a Slot's line, then fits the winner by least squares through Slot 1's line. `Reading.slot_pitch` carries the result to `ArmingWindow.key_cap_pitch`, `KeyRouter.slot_pitch` and the Overlay.

**Sweep of 555 saved menus (before vs after):** 18 changed, all from 2026-12-08 or 2026-12-10, all gains: 61 Codes, more Icons, 5 Slots no longer unreadable. No Code lost or changed. Every menu at the usual spacing reads exactly as before. Reading cost 133 to 136 ms per frame on this machine.

**Fixtures added:** `tight_rows_eight_slots` (98.3 px), `tighter_rows_with_cooldowns` (96.5 px). Both are saved frames, so the tool's own Key Caps and heading are in them.

**Known limit:** a menu with no arrow below Slot 1 (every Stratagem on cooldown) keeps the usual spacing. On tight rows such a menu may read as closed.

**Fallback rejected (2026-12-12):** reusing the last fitted spacing when there are no arrows to fit would turn closed views into open menus. `closed_menu_tight_rows_reinforce_and_inbound_rows` (from `logs/failed_calls/20261211-113409-654-not-taken.png`) lines up 4 Icons at 100.3 px but stays closed at 104.4. It is now a fixture that must read closed. A stale tight spacing also reads usual-spacing open menus with everything on cooldown (`20261208-224013-881.png`) as closed. No saved frame shows the limit above being hit. If it is, the fix is the list bracket at the left of an open menu as the open check, not a remembered spacing.

## In-game check

- [ ] On a mission where the menu rows look tight, Trigger Keys for Slots 3 to 8 Call, and every Slot has its Key Cap beside its Icon.
