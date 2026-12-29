# 01: Read grey arrows when no row in the menu is white or cream

**What to build:** On a menu where the game draws every callable arrow grey (tonight's planets), Trigger Keys Call the Slot instead of beeping "Slot cannot be called". Rows the game dims after the player types a direction by hand stay refused.

On 2026-11-04 (21:30 to 22:08) every Call failed: 25 beeps, all with "menu open, Slots none". The game drew callable arrows at about R176 G173 B142 (roughly 64% opaque over near-black ground), below both the white and the cream looks. The player could Call them by hand. Pure brightness cannot separate these from truly dimmed arrows: the dimmed rows in `one_direction_entered` measure 48 to 70% opaque, overlapping tonight's. An Icon-colour check also fails (the Gas Mortar Sentry's muted green Icon looks like a dimmed one).

What separates them is the rest of the menu: the game dims rows only beside rows that stay bright (the ones still matching what was typed). So a third, grey look is used only when the white and cream looks recognised no arrow anywhere in the menu.

The prototype's grey mask (decision-rich part only):

```python
rg = min(red, green)
grey = (rg >= 120) & (blue >= 0.7 * rg)   # warm grey; entered (yellow) arrows have blue near 0
# used only when the white and cream looks found no arrow at all
```

Prototype result: all 25 menus from tonight read correctly (Speargun DRDLUR, Patriot Exosuit LDRULDD, Warp Pack DLRDLR, Incinerator FRV LDRLDUU, Gas Mortar Sentry DURDL, Grenade Launcher DLULD, SEAF Artillery: Napalm RUUD, Orbital Laser RDURD, Resupply DDUR, Reinforce UDRLU). No change on any of the 23 menu fixtures or the ~140 older saved menus.

**Found:** 2026-11-04, for example `logs/failed_calls/20261104-213035-867.png` (Slots 3, 5 to 8 callable, all grey) and `20261104-220055-193.png` (Slots 2 to 7, including the Gas Mortar Sentry).

**Open question:** what turned the arrows grey (these planets, a game patch, or a setting; the in-game FPS counter first appears tonight). If the game ever greys the whole menu because calls are blocked (jammer, ion storm), this rule types a Code the game ignores; the "not taken" check then logs it.

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [x] 2 or 3 of tonight's grabs are menu fixtures (at least one with the Gas Mortar Sentry and one with Incinerator FRV), and each reads every grey Code listed above for it
- [x] `one_direction_entered` still reads only Slot 4 (the dimmed rows stay refused), and every other menu fixture reads as it does now
- [x] Every saved menu in `logs/failed_calls/` from before 2026-11-04 reads as it does now
- [ ] (player) In-game on a grey-arrow planet: Trigger Keys Call, and the log shows `Call <Code>` lines

## Comments

### 2026-11-04 hand-back

- Added the grey look to `read_menu` (`GREY_RED_GREEN_THRESHOLD` 120, `GREY_BLUE_SHARE` 0.7), run only when neither the white nor the cream look recognised any arrow (`found` and `cream_found` both empty). Codes only; it adds no unreadable Slots.
- Fixtures from tonight's grabs: `grey_arrows_incinerator_frv` (from 20261104-213035-867), `grey_arrows_gas_mortar_sentry` (220055-193, Slots 2 to 7), `grey_arrows_napalm_orbital_laser` (215406-880, Slots 4 and 8). Each reads every Code in the ticket for it.
- Sweep of all 177 saved menus (24 fixtures + 153 failed_calls) before/after: 27 differ, all from 2026-11-04 (now read; they were `{}`). Zero differences in any fixture or any earlier beep. `one_direction_entered` still reads only Slot 4.
- Tests: 699 passed (baseline 686). The three new fixture cases failed without the reader change.
- Left: the (player) box. Open question (what turned arrows grey; blocked-call greying) is unanswered; the "not taken" check is the safety net.
