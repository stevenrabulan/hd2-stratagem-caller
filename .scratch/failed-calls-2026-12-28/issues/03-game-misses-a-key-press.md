# 03: The game now and then misses one direction of a Call

Status: ready-for-human

**Problem:** 18 "not taken" lines in 1328 Trigger Key Calls (2026-12-13 to 2026-12-28).

| Count | What the saved frame shows |
| --- | --- |
| 13 | The Code read was right, but the game did not get all of it |
| 2 | Scrambled Codes (garbled names, `20261214-204638`, `204732`): the Codes changed after the Reading |
| 3 | Probably taken: activating, inbound, or the menu mid-transition (`20261218-013608`, `20261224-225645`, `20261228-215044`) |

**Clearest frames:** `20261218-015624` has URDDD stuck with four of five entered. `20261222-232531` was sent DLRDLR and is left holding a lone R, as after a missed key and a reset.

**Ruled out:** a wrong Code (each one matches what the menu shows), and repeated directions (8 of 13 failures have one, 58% of all Calls do, p = 0.52).

**Not known:** why the press is missed. Leading guess: a frame hitch longer than the shortest hold or gap (31 ms). The log could not show it.

**Built:** every "not taken" line now ends with how each direction was really typed, `keys held/gap ms: D 45/38 ...`, and names any press Windows refused.

- [x] Timings and refused presses logged, tested
- [ ] (player) After about 5 new "not taken" lines, compare the timings: short holds or gaps near 31 ms point to raising the lower `keystroke_ms`

## Comments

### 2026-12-28: other beeps and hand-backs

- Of the 104 beeps since 2026-12-13, most are correct: the Slot showed a cooldown, "Inbound", or was past the menu's end.
- Four beeped with 0 to 2 s of cooldown left (`20261216-105013`, `20261222-221227`, `20261224-230002`, `20261225-170646`).
- 156 Trigger Keys were handed back with the menu not open. Only 6 were followed by a Call of the same Slot within 4 s; the rest look like weapon switches.
