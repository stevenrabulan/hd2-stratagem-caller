# 03: Media project tracer

**What to build:** The media pipeline end to end with one GIF, before any real footage exists. A Remotion project in a sibling folder beside the main repo (never inside it), with its own local git repository and no remote. A clips folder that is gitignored but kept, and an output folder. One composition, the Trigger Key Call GIF, rendered from a placeholder clip (any short 4K gameplay or screen recording) with a "B → 2" caption, encoded by gifski at 960 px wide, looping. One build command renders it, checks it, and copies it into the main repo's media folder for docs, without committing. Install ffmpeg and gifski via winget and Node if missing. See the spec's "Video project", "Compositions", "GIF encoding" and "Build command" decisions, and the Testing Decisions.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] The media project exists beside the main repo with its own git history and no remote; clips are not tracked
- [ ] The build command renders the Trigger Key Call GIF from the placeholder clip with a caption component other compositions can reuse
- [ ] The build fails if a GIF is 5 MB or more, or not 960 px wide
- [ ] The build fails if a clip named in the shot list is missing (the check can list only the placeholder for now)
- [ ] The GIF lands in the main repo's media folder for docs and nothing is committed there
