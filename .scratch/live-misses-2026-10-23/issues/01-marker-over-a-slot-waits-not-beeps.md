# 01: A marker over a Slot's arrows makes it wait, not beep

**What to build:** When something covers part of a callable Slot's arrows (a map marker, a ping), the Slot is held as unreadable and Called once its arrows are clear again, instead of beeping as if it could not be called.

Today the second, cream look at the menu does see the marker: it finds the Slot's first arrows and marks the Slot unreadable. But the merge of the two looks only ever takes Codes from the cream look, never its unreadable Slots. With no white arrows on the row, the Slot ends up neither callable nor unreadable, so it counts as "cannot be called" and beeps once the menu has settled.

The care needed: the cream look was kept from making Slots unreadable because a menu still sliding in then shows unreadable Slots (`menu_sliding_in` must stay free of them). Only a row whose cream arrows sit at valid positions on the grid, with clutter on the line, should become unreadable.

**Found:** 2026-10-23 14:30:28, Resupply (Slot 2, DDUR). A white eye marker covered its last arrow; the Trigger Key beeped, and the retry 0.8 s later Called it. The menu region is `logs/failed_calls/20261023-143028-803.png`.

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [x] The 14:30:28 grab is a menu fixture, and reading it gives Slot 2 unreadable (not a Code, not "cannot be called")
- [x] `menu_sliding_in` and every other menu fixture read as they do now (no new unreadable Slots, no Code lost)
- [x] All 47 saved beeps in `logs/failed_calls/` read as they do now, apart from Slots that become unreadable where something covers their arrows
- [ ] (player) In-game: a Trigger Key pressed while a marker covers the Slot's arrows Calls once the marker moves, or beeps after the usual unreadable limit

## Comments

### 2026-11-04 hand-back

- Fix in `stratagem_caller/reader.py`: `_read_codes` now also returns the Slots whose arrows are off the grid (sliding in). The merge adds the cream look's unreadable Slots to `unreadable` when the Slot has no Code and is not one of those shifted rows.
- Fixture `fixtures/menu/marker_over_slot_arrows_resupply.png` (copy of the 14:30:28 grab; logs untouched). Test reads Slot 2 as unreadable, Codes elsewhere unchanged.
- All 177 images (47 beeps + all menu fixtures) compared before/after: only 4 differ, all gain an unreadable Slot, no Code lost, `menu_open` and icons unchanged: 14:30:28 Slot 2 (the fixture), 14:47:24 Slot 2 (eye marker over Resupply's last arrow), 2026-10-26 21:16:07 Slot 5 (S1/P4 markers over arrows). Viewed both extras: genuine covered arrows. `menu_sliding_in` and all other fixtures unchanged.
- Suite: 669 passed, 1 xfailed.
- Left for Steven: the (player) in-game check. No deploy step.
