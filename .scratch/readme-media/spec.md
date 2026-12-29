# README media: GIFs and a sizzle reel from gameplay footage

Status: ready-for-agent

## Problem Statement

The README describes Trigger Keys, Direct Keys, the Terminal Key and the Overlay in text only. A player deciding whether to install the tool cannot see what it does in a mission: the Key Caps beside each Slot, a Stratagem called with two key presses, a Terminal Code filled in, or a Mission Stratagem that the tool picks up with no update. Text is also a weak showcase for anyone looking at the project as a portfolio piece.

None of the Overlay, the Terminal Key or keys reaching the game in a mission have been confirmed in-game yet, so there is no footage to show and no proof those features work on camera.

## Solution

Record gameplay with the tool running, then build three looping GIFs for the README and a sizzle reel of about 45 seconds, hosted as a GitHub attachment and embedded in the README.

The recording session doubles as the first in-game check: anything that fails on camera stays out of the media and is filed as an issue.

Key presses are shown as captions added in editing. All motion graphics (captions, zooms, the end card, the name blur) live in a code-based video project outside the repo, so they stay editable and the media can be rebuilt with one command when the Overlay's look changes.

The Mission Stratagem is the headline feature: a Hellbomb appears in the Stratagem Menu near an objective and is called with its Trigger Key, with no update to the tool.

## User Stories

1. As a player browsing the repo, I want a GIF at the top of the README showing a Mission Stratagem appear in the Stratagem Menu and get called, so that I see the tool handles Stratagems it has never been told about.
2. As a player, I want the Mission Stratagem GIF to show the menu before and after the Hellbomb appears, so that I see the Key Caps follow the menu.
3. As a player, I want the GIF to show whether the existing Slots move down when the Hellbomb is added, so that I understand Slots are positions read off the screen.
4. As a player, I want a GIF of a Trigger Key Call (Call Key, Key Caps appear, the Ready Heading pulses, press a digit, the Stratagem is thrown), so that I see the core feature in a few seconds.
5. As a player, I want a GIF of the Terminal Key (walk up to a Terminal, the ENTER CODE Key Cap shows, press the Terminal Key, the Code fills in), so that I see the Terminal feature.
6. As a player, I want each GIF to loop and last 5 to 8 seconds, so that I can watch it without clicking anything.
7. As a player, I want captions such as "B → 2" in the GIFs and reel, so that I know which keys were pressed.
8. As a player on a slow connection, I want each GIF under 5 MB, so that the README loads.
9. As a player, I want a sizzle reel embedded in the README as an inline video player, so that I can see every feature in under a minute.
10. As a player, I want the reel to open with a fast Trigger Key Call, so that the point is clear in the first seconds.
11. As a player, I want the reel to show the Overlay close-up, including a Slot on cooldown, so that I see what the Key Caps look like.
12. As a player, I want the reel to show the Mission Stratagem right after the Overlay close-up, with a zoom on the new Slot and the caption "New Stratagem? Read off the screen. No update needed.", so that the headline feature stands out.
13. As a player, I want the reel to show a Direct Key calling Resupply in one press, so that I see Direct Keys too.
14. As a player, I want the reel to show the Terminal Key filling in a Code, so that I see the Terminal feature.
15. As a player, I want the reel to end with the repo URL and the risk note about GameGuard and Arrowhead's stance on macro tools, so that I know where to get it and what I'm risking.
16. As a player, I want to hear the tool's beeps in the reel, so that I know what the audio feedback sounds like.
17. As a viewer, I want the game audio lowered and no music, so that the beeps are audible and the reel is not muted or claimed for copyright.
18. As the author, I want my in-game name blurred and the footage recorded solo, so that the footage is not tied to my account.
19. As the author, I want to record with Instant Replay, so that I can play normally and save only the moments that worked.
20. As the author, I want HDR off while recording, so that the GIFs and reel are not washed out.
21. As the author, I want a fixed list of clips to capture, so that one session gets everything the build needs.
22. As the author, I want the source clips kept on disk, so that I can re-edit without recording again.
23. As the author, I want the source clips kept out of every git repo, so that no repo carries gigabytes of video.
24. As the author, I want the video project kept outside the main repo, so that it never gets pushed with the tool.
25. As the author, I want the video project under its own local git history, so that I can undo edits to captions and timing.
26. As the author, I want one build command that renders the reel and the three GIFs and copies the GIFs into the main repo, so that refreshing the media is one step.
27. As the author, I want the build to fail when an output breaks its limits, so that an oversized GIF or a wrong-length reel never reaches the README.
28. As the author, I want to commit the copied GIFs myself, so that nothing lands in the main repo without my review.
29. As the author, I want any feature that fails on camera filed as an issue and left out of the media, so that the README never shows something that does not work.
30. As the author, I want F9 marks taken during recording when something goes wrong, so that failures come with the screen regions the tool read.
31. As the author, I want a Direct Key bound to Resupply before recording, so that the Direct Key shot can be filmed solo (Reinforce needs a dead teammate).
32. As the author, I want a fallback Direct Key GIF if the Mission Stratagem or Terminal Key fails on camera, so that the README still has three GIFs.
33. As the author, I want the README status line updated for each feature confirmed in-game during recording, so that the README stays accurate.

## Implementation Decisions

- **Recording:** NVIDIA App with Instant Replay, 4K at 60 fps, HDR off in Windows and in-game for the session only, solo mission. The reference setup otherwise unchanged.
- **Clips to capture**, about two takes each, named by order and shot:
  1. Trigger Key Call: menu open, Key Caps showing, press a digit, throw.
  2. Overlay close-up: menu held open for about 3 seconds with the Ready Heading pulsing and one Slot on cooldown.
  3. Mission Stratagem: menu opened before and after reaching a Hellbomb objective, then the Hellbomb called by its Trigger Key.
  4. Direct Key: Resupply called by a Direct Key.
  5. Terminal Key: extraction Terminal, ENTER CODE Key Cap, press the Terminal Key, the Code fills in.
- **Open game fact:** whether the Hellbomb pushes the existing Slots down or appears at the bottom of the menu. Clip 3 will show it; the GIF and the zoom show whichever happens.
- **Video project:** Remotion (React), driven by Claude Code, in a sibling folder beside the main repo, never inside it. Chosen over Claude Motion because the source stays on disk and editable, it is free, and it works with existing footage; Claude Motion's plan requirements and footage import could not be confirmed.
- **Project layout:** its own local git repository with no remote. Source clips live in a clips folder that is gitignored but kept. Rendered files go to an output folder.
- **Compositions:** one for the reel, one for each GIF (Mission Stratagem, Trigger Key Call, Terminal Key), plus a fallback Direct Key GIF composition. Captions, zooms, name blur and the end card are components shared across compositions.
- **GIF encoding:** Remotion renders video frames; gifski encodes the final GIFs, at 960 px wide, looping.
- **Reel:** about 45 seconds, MP4. Order: Trigger Key hook, Overlay close-up, Mission Stratagem, Direct Key, Terminal Key, end card. Game audio lowered, tool beeps kept, no music.
- **Build command:** one npm script renders the reel and the GIFs, checks the outputs, then copies the GIFs into the main repo's media folder for docs. It does not commit.
- **Hosting:** GIFs are committed to the main repo. The MP4 is uploaded as a GitHub attachment (dragged into an issue or PR) and its URL placed in the README, so the repo does not carry it.
- **README order:** Mission Stratagem GIF first, then Trigger Key Call, then Terminal Key; reel below them; the existing risk note stays next to the reel.
- **Tools to install:** ffmpeg and gifski (via winget), Node for Remotion.
- **Glossary:** Mission Stratagem was added to the glossary during planning. Use Slot, never row.

## Testing Decisions

- **One seam: the build command.** It fails if:
  - any GIF is 5 MB or more, or not 960 px wide
  - fewer than three GIFs are copied into the main repo
  - the reel is shorter than 40 or longer than 50 seconds, or has no audio track
  - any clip named in the shot list is missing from the clips folder
- Tests check outputs only (file presence, size, dimensions, duration, audio stream), never how a composition is built.
- No tests are added to the main repo: no tool code changes.
- Visual quality (caption timing, zoom framing, name blur covering the name, colours) is checked by the author watching the outputs.
- In-game behaviour is checked by the recording session itself; failures become issues in the main repo's tracker, with F9 marks attached.
- No prior art: this is the first media build. The main repo's pytest suite is unaffected.

## Out of Scope

- Changes to the tool's code or the Overlay's look.
- Fixing any feature that fails on camera (filed separately).
- A live on-screen key display during recording.
- Music, voice-over, or a reel longer than about 50 seconds.
- Multiplayer footage and the Reinforce Direct Key shot.
- Pushing the video project to any remote.
- Social media cuts (vertical video, thumbnails).
- Other resolutions, monitors or HDR footage.

## Further Notes

- Arrowhead has not approved macro tools and Helldivers 2 runs GameGuard. Publishing footage of the tool adds visibility; the name blur and solo recording reduce what ties it to the author's account.
- Expected effort: about 1 to 2 hours recording (including fixing anything that fails), about 2 hours building the media project and the first render.
- Suggested tickets: record the clips (human), build the media project and first render (agent, blocked by recording), update the README with the GIFs and reel (agent, blocked by the build).
