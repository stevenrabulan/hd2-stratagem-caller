# 06: Read the Code with any reticle over an arrow

**What to build:** The weapon's reticle sits at the centre of the screen, and at most Terminals that is on top of an arrow. Today the reader treats the pink reticle's disc as something to look past, so the arrow under it breaks into pieces too small to count. The Code then reads as unevenly spaced (a beep), even though nothing hides it from the player. Reticles differ by weapon (rings, dots, crosshairs, chevrons, in several colours), so the fix must not depend on the reticle's shape or colour: for example, treat a small zone at the screen's centre as unknown, join the pieces of an arrow across it, and look past it when fitting the arrow's shape. The rule stays: read every arrow or say unreadable, never a shortened or wrong Code.

**Found:** 2026-10-18, one Upload Data mission. Eight Terminal Key presses beeped at a log-in and an Eject Hard Drive Terminal (`logs/failed_codes/`); the ninth read the Code. A scratch prototype that bridges the pink reticle's disc and widens the area spread to 0.4 to 2.5 read four of the eight and changed no existing fixture.

**Blocked by:** none

**Status:** ready-for-agent

- [ ] `eject_reticle_on_fourth_arrow` and `eject_finger_near_first_arrow` read correctly (remove each from `NOT_READ_YET` as it passes; the tests are strict xfails). `eject_steep_angle_reticle_on_fourth_arrow` also needs the steep-angle fix (live-misses-2026-10-23 ticket 02)
- [ ] `test_any_reticle_over_the_middle_arrow_still_reads` passes for the green dot too (remove its xfail mark)
- [ ] A reticle below the row, or on an empty screen, changes nothing (tests already pass; keep them passing)
- [ ] The arm hiding the first arrow still gives unreadable, and no fixture gives a wrong or shortened Code
- [ ] Every existing fixture and test still passes, and a Reading still costs about what it does now (note the number)
- [ ] (player) In-game: `1` enters the Code at a log-in Terminal with the reticle on an arrow, with two different weapons

## Notes

- The finger frame refuses today because of a bright stub before the first arrow (the fingertip). Reading it is wanted but not at the cost of the hand rule: if it cannot be told apart from a hidden arrow, leave it unreadable and say why here.
- Not explained by this ticket: extraction terminals failed live on 2026-10-17 with "no row of arrows", yet Steam screenshots of the same moments read fine. Those reads came before failed frames were saved. The next live failure at an extraction terminal saves its frame; compare it with `extraction_*.png`.

## Comments

2026-10-23: Trimmed. The steep-angle problem (the end arrows too big for the area checks) moved to live-misses-2026-10-23 ticket 02, so this ticket is the reticle only. Already done on the way: counting arrows up to pure white (commit ec85bbd) made the log-in grab, the orange chevron and the wide white ring read, and their xfails are gone. Left: the two Eject grabs with the reticle on an arrow, the finger grab, and the green dot.
