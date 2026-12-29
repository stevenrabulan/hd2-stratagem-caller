# 01: Read grey rows when another row shows cream arrows

Status: ready-for-human

**Problem:** the grey look ran only when no white or cream arrow was recognised anywhere. One cream arrow switched it off for the whole menu, so visible grey rows beeped "Slot cannot be called".

**Evidence (2026-12-21 and 2026-12-22, `logs/failed_calls/`):**
- `20261222-223330-442`, `223610-735`, `223612-559`: a glow behind one row lifts three of its arrows to cream. No Code was read in the whole menu.
- `20261221-215610-848`, `215611-839`, `221917-173`, `221917-633`: brighter ground behind the upper rows makes them cream, the lower ones grey. The grey ones were refused.
- `20261221-210931-478`: only the first two arrows of Commando (DLUDR) were cream. It read as `DL`, a shortened Code a Call would have typed.

**Fix (`reader.py`):** the grey look runs when no arrow is pure white and no row looks partly typed by hand (first arrows dimmed, bright ones to the row's end). Every saved menu with a partly typed Code has pure white arrows. A cream Code that grey arrows carry on is read whole, or is unreadable, never shortened.

**Sweep of 884 saved frames, before and after:** 13 changed (3 are the new fixtures, copies of saved frames), all gains, no Code lost. Two of them are closed menus that now show a Code, which is never called. Seven beeps since 2026-12-13 would now Call. Reading time 119 to 128 ms.

- [x] Fixtures `grey_arrows_beside_a_glow`, `grey_and_cream_rows`, `grey_and_cream_arrows_in_one_row`, tests red before and green after
- [x] Rows dimmed after a hand-typed direction stay refused, also when the bright ones are only cream
- [ ] (player) On a planet with grey arrows, Slots with visible arrows Call
