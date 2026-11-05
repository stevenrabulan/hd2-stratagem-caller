# 06: Read the Code with any reticle over an arrow

**What to build:** The weapon's reticle sits at the centre of the screen, and at most Terminals that is on top of an arrow. Today the reader treats the pink reticle's disc as something to look past, so the arrow under it breaks into pieces too small to count. The Code then reads as unevenly spaced (a beep), even though nothing hides it from the player. Reticles differ by weapon (rings, dots, crosshairs, chevrons, in several colours), so the fix must not depend on the reticle's shape or colour: for example, treat a small zone at the screen's centre as unknown, join the pieces of an arrow across it, and look past it when fitting the arrow's shape. The rule stays: read every arrow or say unreadable, never a shortened or wrong Code.

**Found:** 2026-10-18, one Upload Data mission. Eight Terminal Key presses beeped at a log-in and an Eject Hard Drive Terminal (`logs/failed_codes/`); the ninth read the Code. A scratch prototype that bridges the pink reticle's disc and widens the area spread to 0.4 to 2.5 read four of the eight and changed no existing fixture.

**Blocked by:** none

**Status:** ready-for-human

- [x] `eject_reticle_on_fourth_arrow` and `eject_finger_near_first_arrow` read correctly (remove each from `NOT_READ_YET` as it passes; the tests are strict xfails). `eject_steep_angle_reticle_on_fourth_arrow` also needs the steep-angle fix (live-misses-2026-10-23 ticket 02)
- [x] `test_any_reticle_over_the_middle_arrow_still_reads` passes for the green dot too (remove its xfail mark)
- [x] A reticle below the row, or on an empty screen, changes nothing (tests already pass; keep them passing)
- [x] The arm hiding the first arrow still gives unreadable, and no fixture gives a wrong or shortened Code
- [x] Every existing fixture and test still passes, and a Reading still costs about what it does now (note the number)
- [ ] (player) In-game: `1` enters the Code at a log-in Terminal with the reticle on an arrow, with two different weapons

## Notes

- The finger frame refuses today because of a bright stub before the first arrow (the fingertip). Reading it is wanted but not at the cost of the hand rule: if it cannot be told apart from a hidden arrow, leave it unreadable and say why here.
- Not explained by this ticket: extraction terminals failed live on 2026-10-17 with "no row of arrows", yet Steam screenshots of the same moments read fine. Those reads came before failed frames were saved. The next live failure at an extraction terminal saves its frame; compare it with `extraction_*.png`.

## Comments

2026-10-23: Trimmed. The steep-angle problem (the end arrows too big for the area checks) moved to live-misses-2026-10-23 ticket 02, so this ticket is the reticle only. Already done on the way: counting arrows up to pure white (commit ec85bbd) made the log-in grab, the orange chevron and the wide white ring read, and their xfails are gone. Left: the two Eject grabs with the reticle on an arrow, the finger grab, and the green dot.

2026-11-04 (agent hand-back): Reticle done; one box left for the player.

- **Fix** (`stratagem_caller/terminal_code.py`): a small zone (`ZONE_RADIUS` 28 px at 4K) at the centre of the area is unknown. Gaps in an arrow are joined across it by a closing (`ZONE_BRIDGES` 25, then 45 only if the narrow try did not read), and the arrow fit ignores the zone's non-arrow pixels. Nothing depends on reticle shape or colour. The wide try is a second pass because a 45 px join can merge a neighbouring arrow when the reticle sits near an arrow's edge (broke drill fixtures); the second pass is skipped when it changes nothing.
- **Finger:** a bright stub at the row's end now counts as a hidden arrow only if it lies within `STUB_ACROSS` (0.75 arrow widths) of the row's line. The fingertip lies about 1.05 widths off the line, so it reads. A sliver of an arrow on the line still gives unreadable (new test `test_a_sliver_of_the_first_arrow_still_means_a_hidden_arrow`); the arm fixture is still unreadable.
- **Xfails removed:** `eject_reticle_on_fourth_arrow`, `eject_finger_near_first_arrow`, green dot. `eject_steep_angle_reticle_on_fourth_arrow` stays xfail (reason now points at live-misses-2026-10-23 ticket 02). `AREA_SPREAD` not touched.
- **Fragile:** `eject_reticle_on_fourth_arrow` reads only just inside `AREA_SPREAD` (first arrow 327 px^2 at working size vs a 326 cutoff, median 543). Ticket 02 widening the spread will make it safe; a tweak of the bridge size or zone can flip it before then.
- **Cost:** a Reading with a readable Code is about 27 ms (was 28), an empty region about 9.4 ms (was 8.5), measured at 4K on this machine.
- **Tests:** full suite 665 passed, 1 xfailed (was 661 passed, 4 xfailed).
- **Left for Steven:** the in-game check, `1` entering the Code at a log-in Terminal with the reticle on an arrow, with two different weapons. If either beeps, save the frame from `logs/failed_codes/`.

2026-11-04 (agent): the steep-angle box is done: `eject_steep_angle_reticle_on_fourth_arrow` reads now (live-misses-2026-10-23 ticket 02), its xfail and `NOT_READ_YET` are gone, and `eject_reticle_on_fourth_arrow` no longer sits on an area cutoff.
