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

**Status:** ready-for-agent

- [ ] 2 or 3 of tonight's grabs are menu fixtures (at least one with the Gas Mortar Sentry and one with Incinerator FRV), and each reads every grey Code listed above for it
- [ ] `one_direction_entered` still reads only Slot 4 (the dimmed rows stay refused), and every other menu fixture reads as it does now
- [ ] Every saved menu in `logs/failed_calls/` from before 2026-11-04 reads as it does now
- [ ] (player) In-game on a grey-arrow planet: Trigger Keys Call, and the log shows `Call <Code>` lines

## Comments
