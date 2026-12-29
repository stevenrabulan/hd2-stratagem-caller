# 04: All GIFs from real clips

**What to build:** The three README GIFs from the recorded clips, plus a fallback. Mission Stratagem: the Stratagem Menu before and after the Hellbomb appears, the Key Caps following the menu (showing the Slots moving down if the game does that), then the Hellbomb called by its Trigger Key. Trigger Key Call: switch from the placeholder to the real clip. Terminal Key: ENTER CODE Key Cap, Terminal Key pressed, the Code fills in. Fallback Direct Key GIF (Resupply in one press) for use if a feature failed on camera. Each 5 to 8 seconds, looping, captioned with the keys pressed, in-game name blurred. See user stories 1 to 8 and 32.

**Blocked by:** 02, 03

**Status:** ready-for-agent

- [ ] Four GIF compositions build from the real clips; the placeholder is gone
- [ ] A shared name-blur component exists for the reel to reuse
- [ ] Each GIF is 5 to 8 seconds, loops, is 960 px wide and under 5 MB
- [ ] The shot-list check names all five real clips
- [ ] The three README GIFs are copied into the main repo (the fallback only if 02 recorded a failure)
