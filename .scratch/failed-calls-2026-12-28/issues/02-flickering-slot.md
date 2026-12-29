# 02: A flickering Slot is called, not beeped

Status: ready-for-human

Builds the proposal in `trigger-key-misses-in-mission/issues/02-flickering-slot-beeps.md`.

**Evidence:** at `20261216-212340-369`, `20261221-204919-658` and `20261221-210901-999` the very Reading that beeped showed the Code.

**Fix (`arming.py`):**
- Once the menu has settled, a Code counts when the last two Readings that could read the Slot agree, even with unreadable ones between. A Reading showing the Slot not callable, or the menu not open, forgets the earlier Code. Before the menu settles, two Readings in a row are still needed.
- A Slot showing its Code when the 0.75 s limit runs out gets up to 0.5 s more for a second Reading.

- [x] Tests for both, and for Readings that disagree
- [ ] (player) A Slot behind passing glare or fire Calls instead of beeping
