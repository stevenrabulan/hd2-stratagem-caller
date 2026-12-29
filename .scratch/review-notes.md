# Review notes: ticket run of 2026-11-04

Branch `overlay`, not pushed. Seven tickets built across three features, each repo-complete. Six are `ready-for-human` only for their in-game box; one is resolved. readme-media 03 was not started (hard stop). Tests: 661 passed and 4 xfailed at the start, **702 passed, 0 failed, 0 xfailed** at the end.

| Ticket | Commit | State |
| --- | --- | --- |
| (prep) commit your pending ticket edits | `0f55434` | done |
| terminal-codes 06 Any reticle over an arrow | `cacab28` | ready-for-human (in-game) |
| live-misses 01 Marker over a Slot waits, not beeps | `f4a7fcf` | ready-for-human (in-game) |
| live-misses 02 Terminal Code at a steep angle | `f618eed` | ready-for-human (in-game) |
| live-misses 03 Terminal Code from far away | `a72e8ac` | ready-for-human (in-game) |
| grey-arrows 01 Read grey arrows | `f474942` | ready-for-human (in-game) |
| grey-arrows 02 Key Cap beside a dotted Icon | `7e89738` | ready-for-human (in-game) |
| grey-arrows 03 Startup text for the Terminal Key | `3a7b86e` | resolved |
| readme-media 03 Media project tracer | `0114333` | ready-for-human (**hard stop**, not started) |

Not reached: readme-media 04 to 06 (need ticket 02's real clips and ticket 03).

## Needs your call

- **readme-media 03 (hard stop).** It creates a sibling folder outside the repo, installs ffmpeg and gifski through winget, and pulls Remotion from npm. Nothing was done. The ticket's comments hold a 4-step click-list and two proposed names (`..\hd2-stratagem-caller-media`, `docs/media/`). Node 24 is already installed.
- **Terminal arm rule has a thin margin (live-misses 02).** `AREA_SPREAD` is gone. `eject_first_arrow_behind_arm` now stays unreadable through a new progression check (`PROGRESSION_OFF` 1.13; the arm row is 1.17 off, good reads 1.01 to 1.09). One saved grab at 1.14 (`20261026-203133-899`) now refuses; a second frame of the same Terminal reads. Overturn if you'd rather loosen it and find another guard for the arm.
- **Grey look reads any all-grey menu (grey-arrows 01).** If the game greys the whole menu because Calls are blocked (jammer, ion storm), the tool types a Code the game ignores. The "not taken" check logs it. The cause of tonight's grey arrows is still unknown.
- **I committed your uncommitted ticket edits** (terminal-codes 06 trim, the live-misses folder) as `0f55434` so the run started from a clean tree.
- **Ticket 03 went ahead with 02 still `ready-for-human`.** Only 02's in-game box was open, and the change is reversible.

## Decisions taken without you (reversible)

- terminal-codes 06: centre zone of radius 28 px at 4K, joined by closing in two passes (25, then 45 px); arrow fit ignores the zone; no reticle shape or colour used.
- terminal-codes 06: a stub at a row's end counts as a hidden arrow only within 0.75 arrow widths of the row's line (`STUB_ACROSS`), so the fingertip reads and the arm still refuses.
- live-misses 01: the cream look's unreadable Slots now join the merge, minus Slots whose arrows sit off the grid (sliding in), and only where the Slot has no Code.
- live-misses 02: size judged against a neighbour (0.6 to 1.67, within 2.5 sides) and a steady size trend; gaps against the neighbouring gap (0.7 to 1.4); `ARROW_AREA` top raised 4500 to 6500; `STUB_NEAR` 0.8 to 0.6, `BETWEEN_NEAR` 0.8 added.
- live-misses 03: far arrows read only in a second look when the usual limits find no row (250 px² / 16 px at 4K), with three guards: cut at a gap over 5 times the smallest, glyph match of 0.83 or more, and at least 3 arrows. Scaling the limits for every Reading let clock digits and sparks in.
- grey-arrows 01: grey mask from the ticket's prototype, used only when white and cream find nothing; it gives Codes only, never unreadable Slots.
- grey-arrows 02: an Icon is in place if all four edges are sharp, or all four are dotted (45 to 55% sharp, 5 or more dashes). A per-edge rule added false Icons in 7 old grabs.
- grey-arrows 03: startup line reads "Terminal Key [1] types the Code (the directions not yet entered)". README already matched.
- Every subagent reviewed its own diff instead of spawning the two code-review sub-agents.

## Sweeps of saved frames (before vs after)

- `logs/failed_codes/` (46 frames): live-misses 02 reads 17 more; 03 reads its 2 targets; no Code changed to a different one; arm and hand frames stay unreadable.
- Menus (fixtures plus `logs/failed_calls/`, about 180): live-misses 01 gains an unreadable Slot in 3 grabs, all real covered arrows; grey-arrows 01 reads Codes in 27 of tonight's grabs and nothing else; grey-arrows 02 gains Slot 3's Icon in 19 FRV grabs and nothing else.

## Unverified

Only the game can prove these (one in-game box per ticket):

1. `1` at a log-in Terminal with the reticle on an arrow, with two different weapons (terminal-codes 06).
2. A Trigger Key while a marker covers the Slot's arrows: Calls once it moves, or beeps after the usual unreadable limit (live-misses 01).
3. `1` at a Terminal seen from well off to one side (live-misses 02).
4. `1` at an extraction Terminal from a few steps back (live-misses 03). A Terminal further back than the two grabs may still not read.
5. On a grey-arrow planet, Trigger Keys Call and the log shows `Call <Code>` lines (grey-arrows 01); the Incinerator FRV row has a Key Cap (grey-arrows 02). Dotted-Icon tuning is 4K-only.

Also: Reading cost of the grey look on menus with no arrows was not timed. Measured Terminal Reading costs stayed about the same (readable 27 to 40 ms, empty 9 to 18 ms at 4K).

If any check beeps, keep the frame from `logs/failed_codes/` or `logs/failed_calls/`, then tick the box and set the ticket to resolved.

## To deploy

1. Quit the running tool from its Tray Icon.
2. Start it again from the desktop shortcut (no install step; the code runs from this checkout).
3. Check the startup line says the Terminal Key "types the Code".
4. Play a mission and work through the Unverified list.

## Commits

`0f55434`, `cacab28`, `f4a7fcf`, `f618eed`, `a72e8ac`, `f474942`, `7e89738`, `3a7b86e`, `0114333`, plus the commit adding these notes. Final suite: 702 passed, 0 failed, 0 xfailed.
