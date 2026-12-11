# 02: A Reinforce row alone is not an open menu

Status: needs-triage

**Problem:** 7 of 7 "Call UDRLU not taken" on 2026-12-10 (22:09 to 22:14) typed Reinforce into a menu that was not open. The game never took the Code.

**Evidence:** every not-taken frame shows the Reinforce row beside the collapsed header with no list bracket. Some also show one flashed row further down: Hellbomb in `20261210-221050-383-not-taken.png`, Orbital Laser coming off cooldown in `20261210-221329-561-not-taken.png`, a 380mm Barrage "Inbound" in `20261210-221418-135-not-taken.png`. With a teammate down, the game keeps the Reinforce row visible while the menu is closed.

**Why the tool thought it was open:** `_menu_open` in `stratagem_caller/reader.py` counts `1 in codes` as open, for a dead player's menu (`open_menu_only_reinforce`). So the Arming Window confirms the menu open at the first Reading after the Call Key press, before the menu is open. A Trigger Key pressed right away types the Code too early. Log example: 22:10:54.488 "trigger key 1 Slot 1: taken; latest Reading: menu open, Slots 1", then not taken.

**Also seen:** with rows now read on the fitted spacing, a flashed row can read as a Code in a closed menu (Slot 4 DULDURDU in `221050`, Slot 6 "R" in `221329`, where the second arrow is grey).

**To decide:** what tells a dead player's open menu from a closed one with the Reinforce row showing? For example: the list bracket at the left, or requiring a second Icon in place unless the Reinforce count badge is absent. Needs frames of a real dead player's menu at the new spacing.
