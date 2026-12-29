# 02: Read a Terminal's Code seen at a steep angle

**What to build:** The Terminal Key enters the Code of a Terminal the player looks at from the side, where perspective makes the nearest arrows much bigger than the farthest.

Today an arrow counts only when its area is inside one fixed band, and inside 0.6 to 1.6 times the median of the row. At a steep angle the nearest arrow is three to five times the area of the farthest, so the end arrows drop out. The reader then sees "something bright after the last arrow" (or before the first) and refuses, as it must, so the press beeps. The size check should follow the row: arrows grow or shrink steadily from one end to the other, so judge each arrow against its neighbours, not against one band for the whole row.

The rule stays: read every arrow or say unreadable, never a shortened or wrong Code.

Taken over from terminal-codes ticket 06, which keeps only the reticle work.

**Found:** 2026-10-23 14:17:55 and 14:17:57, an Oil Pump Control System Terminal (Code ← ← → → ↓ ← ←). Both presses beeped. On the 14:17:57 grab the arrows measure from about 480 to 1300 px² at working size, against an upper limit of 1125. Grabs: `logs/failed_codes/20261023-141755-956.png` and `20261023-141757-295.png`.

Also 2026-10-23 15:00:24 and 15:00:25, a Defense Network Terminal (DEFENSE NETWORK BREACHED 3/3, Code → ↑ ↓ → ← ↓ ↑ → ↓ ↑ ↓, 11 arrows, confirmed by the player). Both presses beeped with "something bright before the first arrow". The Helldiver's glove sits next to arrow 1 but hides nothing: the arrows measure 273 to 1393 px² at working size (5x), the size band kept only arrows 2 to 7, and the "bright thing" was arrow 1. Grabs: `logs/failed_codes/20261023-150024-101.png` and `20261023-150025-053.png`.

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [x] Both Oil Pump grabs are `code_area` fixtures and read LLRRDLL
- [x] Both Defense Network grabs are `code_area` fixtures and read RUDRLDURDUD (the glove next to arrow 1 must not stop it)
- [x] `eject_steep_angle_reticle_on_fourth_arrow` reads (leave it in the strict xfail set if only the reticle, ticket 06, still stops it, and say so here)
- [x] The arm hiding the first arrow still gives unreadable, and no fixture or saved grab in `logs/failed_codes/` gives a wrong or shortened Code
- [x] Every existing test still passes
- [ ] (player) In-game: `1` enters the Code at a Terminal viewed from well off to one side

## Comments

2026-11-04 (agent hand-back): Steep angles read; one box left for the player.

- **Fix** (`stratagem_caller/terminal_code.py`): `AREA_SPREAD` (0.6 to 1.6 of the row's median) and `GAP_SPREAD` (0.7 to 1.4 of the median gap) are gone. The absolute area band is wider (`ARROW_AREA` upper 4500 to 6500 at 4K). Size and spacing are now judged against neighbours:
  - a candidate needs another candidate close by with area within 0.6 to 1.67 times its own (`NEIGHBOUR_AREA`, `NEIGHBOUR_REACH`): scraps have no partner;
  - the row's log areas must lie on a line, every arrow within 1.13 times it (`PROGRESSION_OFF`); an arrow touching the centre zone is not judged (the reticle changes its area);
  - each gap against the one next to it, 0.7 to 1.4 (`GAP_NEIGHBOUR`);
  - the end stub check looks one step on from the end arrow using the row's own end step (steep rows have steps 29 to 73 px apart at working size), and `STUB_NEAR` went 0.8 to 0.6.
- **Fixtures** added under `fixtures/terminal/code_area/` (copied from `logs/failed_codes/`, which is untouched): `oil_pump_steep_angle_a/_b` (LLRRDLL), `defense_network_glove_by_first_arrow_a/_b` (RUDRLDURDUD). The glove needed no special rule: it was only the size band dropping arrows. `eject_steep_angle_reticle_on_fourth_arrow` reads (RULUUDU), so ticket 06's last xfail is gone and `NOT_READ_YET` is deleted. `eject_reticle_on_fourth_arrow` no longer depends on a size cutoff (areas 327, 390, 446, 543, 613, 722, 858 sit on the progression line within 1.03).
- **The arm fixture** (`eject_first_arrow_behind_arm`) was unreadable only by accident before: the old median band dropped its largest arrow and the stub rule fired on the leftover. With the band gone it read as ULUUDU, a shortened Code. It is now caught by the progression rule (its log areas are 1.17 off the line; the first arrows are partly covered by the arm). That is a thin margin (1.13 limit; reads on the saved grabs sit at 1.01 to 1.09, one at 1.14 now refuses). A fully hidden end arrow that leaves no size trace is still invisible to the reader, as the module docstring says.
- **STUB_NEAR 0.6** (was 0.8): with the end-step expectation, a lamp's glow beside the last arrow of `extraction_seven_entered` fell inside 0.8 (it had missed by 3 px before). It sits at 0.675 steps now, so margin is still small.
- **Sweep of all 46 frames in `logs/failed_codes/` before and after:** 17 more read, 0 changed from one Code to another. Every Read agrees with the other reads of the same Terminal (RULUUDU, DURRUDU, LDDRDUD, LRDDRDU, RLLUDL, ...). Frames that were NONE are unchanged. Frames with a hand or arm over the row stay unreadable.
- **Cost:** 4K Reading of a readable Code about 32 ms on this machine (extraction fixture, was 31.7 in the same run before the change; ticket 06 note said 27 ms on a different fixture).
- **Tests:** full suite 679 passed, 0 xfailed (was 669 passed, 1 xfailed). New: four fixtures in `AREA_CODES`, `test_an_arrow_with_a_piece_missing_in_a_steep_row_is_not_read_as_a_whole_one`.
- **For ticket 03 (from far away)**: build on `_with_a_like_neighbour` and `_breaks_the_progression`: arrow size is compared with neighbours and with the row's steady trend, never with one band. At a distance the low end is the limit: `ARROW_AREA` lower 1000 and `ARROW_SIDE` lower 35 (at 4K) are absolute and still reject small arrows, and the zone / stub radii are in px. Scale them off the arrow size seen, not constants. Keep the progression check, since it is what keeps a half-hidden arrow from reading (the arm fixture).
- **Left for Steven:** in-game check, `1` enters the Code at a Terminal viewed from well off to one side. If it beeps, keep the frame from `logs/failed_codes/`.
