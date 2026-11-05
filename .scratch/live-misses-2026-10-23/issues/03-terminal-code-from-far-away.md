# 03: Read a Terminal's Code seen from far away

**What to build:** The Terminal Key enters the Code of a Terminal the player stands well back from, where its arrows are smaller than the reader's minimum arrow size.

Today the press beeps with "no row of arrows", and a second press once the player steps closer works. Lowering the minimum must not let other small, bright things on screen (HUD marks, text, sparks, the reticle) form a row of three or more arrows that reads as a Code.

**Found:**

- 2026-10-19 21:33:02, an extraction Terminal (INITIATE EXTRACTION, Code ↑ ↑ ↓ → → ↑ ↑ ↓): `logs/failed_codes/20261019-213302-718.png`
- 2026-10-22 22:03:01, a Hellbomb Terminal (Code → ↑ ↓ ↑ ↑ ↑, read as RUDUUU 0.7 s later from closer): `logs/failed_codes/20261022-220301-631.png`

**Blocked by:** 02 (both change how arrow size is judged)

**Status:** ready-for-agent

- [ ] Both grabs are `code_area` fixtures and read their Codes (check each Code by eye first and record it here)
- [ ] `drill_approaching_no_terminal` and every grab with no Code on screen still read as no Code
- [ ] No fixture or saved grab in `logs/failed_codes/` gives a wrong or shortened Code
- [ ] A Reading still costs about what it does now (note the number)
- [ ] (player) In-game: `1` enters the Code from a few steps back at an extraction Terminal

## Comments
