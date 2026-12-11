# 02: A Reinforce row alone is not an open menu

Status: ready-for-human

**Problem:** 7 of 7 "Call UDRLU not taken" on 2026-12-10 (22:09 to 22:14) typed Reinforce into a menu that was not open. The game never took the Code.

**Evidence:** every not-taken frame shows the Reinforce row beside the collapsed header with no list bracket. Some also show one flashed row further down: Hellbomb in `20261210-221050-383-not-taken.png`, Orbital Laser coming off cooldown in `20261210-221329-561-not-taken.png`, a 380mm Barrage "Inbound" in `20261210-221418-135-not-taken.png`. With a teammate down, the game keeps the Reinforce row visible while the menu is closed.

**Why the tool thought it was open:** `_menu_open` in `stratagem_caller/reader.py` counts `1 in codes` as open, for a dead player's menu (`open_menu_only_reinforce`). So the Arming Window confirms the menu open at the first Reading after the Call Key press, before the menu is open. A Trigger Key pressed right away types the Code too early. Log example: 22:10:54.488 "trigger key 1 Slot 1: taken; latest Reading: menu open, Slots 1", then not taken.

**Also seen:** with rows now read on the fitted spacing, a flashed row can read as a Code in a closed menu (Slot 4 DULDURDU in `221050`, Slot 6 "R" in `221329`, where the second arrow is grey).

**To decide:** what tells a dead player's open menu from a closed one with the Reinforce row showing? For example: the list bracket at the left, or requiring a second Icon in place unless the Reinforce count badge is absent. Needs frames of a real dead player's menu at the new spacing.

**Decided (2026-12-11):** a dead player cannot call Reinforce or any other Stratagem, and a menu showing while dead is a game bug. Those frames are ignored, so a Reinforce row alone never means an open menu.

**What was built:**
- `_menu_open` in `stratagem_caller/reader.py` no longer counts `1 in codes` as open. Only four neighbouring Icons in place make an open menu.
- `ArmingWindow._resolve` in `stratagem_caller/arming.py` calls only when the menu is confirmed open (two open Readings in a row). Until then a Trigger Key is held, so a Code read in a closed menu (the Reinforce row, or a flashed row such as Slot 4 DULDURDU in `221050`) is never typed.

**Fixtures:** `open_menu_only_reinforce` renamed to `reinforce_row_alone` (it may have been a dead player's menu, now a case not to read). Added `closed_menu_reinforce_and_flashed_row` (`221050`), `closed_menu_reinforce_and_row_off_cooldown` (`221329`), `closed_menu_reinforce_and_inbound_row` (`221418`). All read as not open.

## In-game check

- [ ] With a teammate down, press the Call Key and a Trigger Key right away: the Code is typed once the menu is open, and the game takes it.
