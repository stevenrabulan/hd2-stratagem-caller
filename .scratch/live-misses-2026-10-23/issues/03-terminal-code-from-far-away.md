# 03: Read a Terminal's Code seen from far away

**What to build:** The Terminal Key enters the Code of a Terminal the player stands well back from, where its arrows are smaller than the reader's minimum arrow size.

Today the press beeps with "no row of arrows", and a second press once the player steps closer works. Lowering the minimum must not let other small, bright things on screen (HUD marks, text, sparks, the reticle) form a row of three or more arrows that reads as a Code.

**Found:**

- 2026-10-19 21:33:02, an extraction Terminal (INITIATE EXTRACTION, Code ↑ ↑ ↓ → → ↑ ↑ ↓): `logs/failed_codes/20261019-213302-718.png`
- 2026-10-22 22:03:01, a Hellbomb Terminal (Code → ↑ ↓ ↑ ↑ ↑, read as RUDUUU 0.7 s later from closer): `logs/failed_codes/20261022-220301-631.png`

**Blocked by:** 02 (both change how arrow size is judged)

**Status:** ready-for-human

- [x] Both grabs are `code_area` fixtures and read their Codes (check each Code by eye first and record it here)
- [x] `drill_approaching_no_terminal` and every grab with no Code on screen still read as no Code
- [x] No fixture or saved grab in `logs/failed_codes/` gives a wrong or shortened Code
- [x] A Reading still costs about what it does now (note the number)
- [ ] (player) In-game: `1` enters the Code from a few steps back at an extraction Terminal

## Comments

2026-11-04 (agent hand-back): Far-away Codes read; one box left for the player.

- **Codes checked by eye** against the grabs: extraction `20261019-213302-718` is ↑ ↑ ↓ → → ↑ ↑ ↓ (UUDRRUUD, 8 arrows); Hellbomb `20261022-220301-631` is → ↑ ↓ ↑ ↑ ↑ (RUDUUU, 6). Both are `code_area` fixtures now (`extraction_from_far_away`, `hellbomb_from_far_away`) and read exactly that.
- **Why they failed:** the arrows are about 25 px across and 400 px^2 at 4K, under `ARROW_AREA` lower 1000 and `ARROW_SIDE` lower 35. Dropping those two limits for every Reading was tried first and was bad: junk joined the row (a spark beside the Hellbomb row, the clock digits "01:52:00" on the extraction Terminal's step 2/2 turned NONE into UNREADABLE, `drill_approaching_no_terminal` went UNREADABLE, a few good reads got worse), and plain squares in a row read as "LLL".
- **Fix** (`stratagem_caller/terminal_code.py`, new `_find_row`): the usual limits are tried first, exactly as before. Only if they find no row, a second look uses small limits (`FAR_ARROW_AREA` 250 up, `FAR_ARROW_SIDE` 16 up, at 4K), with three extra guards that only apply there:
  - `_one_run`: the row is cut where a gap is over 5 times its smallest gap (`RUN_BREAK`), keeping the longest run, so a spark or HUD mark far down the same line is not a member;
  - every arrow must fit the glyph at 0.83 (`FAR_MATCH_MIN`; small real arrows measure 0.87 to 0.91, squares, discs and diamonds 0.79 or less), not 0.7;
  - the usual progression, neighbour, spacing, stub and direction rules apply unchanged (so `eject_first_arrow_behind_arm` is as before, still unreadable).
- **Nothing absolute was scaled from the row**: the far limits are a second fixed tier, not derived from the row. A row smaller than 16 px / 250 px^2 (4K) is still not read. The zone radius (28) and glyph fit are unchanged.
- **Tests:** `extraction_timer_digits_no_code.png` (the clock) added as a no-Code fixture; synthetic tests for rows of 3, 6 and 8 small squares, discs and diamonds (NONE), and for a far Code with a bright mark far down its line (still reads). Full suite 686 passed, 0 xfailed (was 679).
- **Sweep of the 46 frames in `logs/failed_codes/` before and after:** the two target frames go NONE to READ; the other 44 are identical (same status, same Code). No frame gives a wrong or shortened Code.
- **Cost:** a readable Code at 4K about 37 to 40 ms (extraction fixture 36.8 ms now, 42.8 ms before, same machine, noise). A frame with no Code: 10 to 18 ms now, 12 ms before (the clock frame is the slowest, from the second look).
- **Left for Steven:** in-game check, `1` at an extraction Terminal from a few steps back. If it beeps, keep the frame from `logs/failed_codes/`.
