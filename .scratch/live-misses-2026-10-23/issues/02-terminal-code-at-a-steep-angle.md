# 02: Read a Terminal's Code seen at a steep angle

**What to build:** The Terminal Key enters the Code of a Terminal the player looks at from the side, where perspective makes the nearest arrows much bigger than the farthest.

Today an arrow counts only when its area is inside one fixed band, and inside 0.6 to 1.6 times the median of the row. At a steep angle the nearest arrow is three to five times the area of the farthest, so the end arrows drop out. The reader then sees "something bright after the last arrow" (or before the first) and refuses, as it must, so the press beeps. The size check should follow the row: arrows grow or shrink steadily from one end to the other, so judge each arrow against its neighbours, not against one band for the whole row.

The rule stays: read every arrow or say unreadable, never a shortened or wrong Code.

Taken over from terminal-codes ticket 06, which keeps only the reticle work.

**Found:** 2026-10-23 14:17:55 and 14:17:57, an Oil Pump Control System Terminal (Code ← ← → → ↓ ← ←). Both presses beeped. On the 14:17:57 grab the arrows measure from about 480 to 1300 px² at working size, against an upper limit of 1125. Grabs: `logs/failed_codes/20261023-141755-956.png` and `20261023-141757-295.png`.

Also 2026-10-23 15:00:24 and 15:00:25, a Defense Network Terminal (DEFENSE NETWORK BREACHED 3/3, Code → ↑ ↓ → ← ↓ ↑ → ↓ ↑ ↓, 11 arrows, confirmed by the player). Both presses beeped with "something bright before the first arrow". The Helldiver's glove sits next to arrow 1 but hides nothing: the arrows measure 273 to 1393 px² at working size (5x), the size band kept only arrows 2 to 7, and the "bright thing" was arrow 1. Grabs: `logs/failed_codes/20261023-150024-101.png` and `20261023-150025-053.png`.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] Both Oil Pump grabs are `code_area` fixtures and read LLRRDLL
- [ ] Both Defense Network grabs are `code_area` fixtures and read RUDRLDURDUD (the glove next to arrow 1 must not stop it)
- [ ] `eject_steep_angle_reticle_on_fourth_arrow` reads (leave it in the strict xfail set if only the reticle, ticket 06, still stops it, and say so here)
- [ ] The arm hiding the first arrow still gives unreadable, and no fixture or saved grab in `logs/failed_codes/` gives a wrong or shortened Code
- [ ] Every existing test still passes
- [ ] (player) In-game: `1` enters the Code at a Terminal viewed from well off to one side

## Comments
