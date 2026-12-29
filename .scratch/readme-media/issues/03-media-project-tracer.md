# 03: Media project tracer

**What to build:** The media pipeline end to end with one GIF, before any real footage exists. A Remotion project in a sibling folder beside the main repo (never inside it), with its own local git repository and no remote. A clips folder that is gitignored but kept, and an output folder. One composition, the Trigger Key Call GIF, rendered from a placeholder clip (any short 4K gameplay or screen recording) with a "B → 2" caption, encoded by gifski at 960 px wide, looping. One build command renders it, checks it, and copies it into the main repo's media folder for docs, without committing. Install ffmpeg and gifski via winget and Node if missing. See the spec's "Video project", "Compositions", "GIF encoding" and "Build command" decisions, and the Testing Decisions.

**Blocked by:** None (can start immediately)

**Status:** ready-for-human

- [ ] The media project exists beside the main repo with its own git history and no remote; clips are not tracked
- [ ] The build command renders the Trigger Key Call GIF from the placeholder clip with a caption component other compositions can reuse
- [ ] The build fails if a GIF is 5 MB or more, or not 960 px wide
- [ ] The build fails if a clip named in the shot list is missing (the check can list only the placeholder for now)
- [ ] The GIF lands in the main repo's media folder for docs and nothing is committed there

## Comments

2026-11-04 (agent run, not started): Hard stop. Every box acts outside this repo: a new folder and git repository in `C:\Users\steve\Developer\`, system installs through winget, and packages pulled from npm. Nothing was created or installed.

Checked (read-only): Node v24.20.0 and npm are installed. ffmpeg and gifski are missing. winget is available.

To unblock, either do these yourself or tell an agent "go ahead with readme-media 03, outside the repo is fine":

1. Install the encoders: `winget install --id Gyan.FFmpeg` and `winget install --id ImageOptim.gifski` (check the ids with `winget search` first), then open a new terminal so they are on PATH.
2. Pick the folder name. Proposed: `C:\Users\steve\Developer\hd2-stratagem-caller-media`.
3. Pick the main repo's media folder for docs. Proposed: `docs/media/` (tracked, so the GIF shows as an uncommitted change after a build).
4. Put one short 4K placeholder clip in the media project's `clips/` folder (any screen recording).

The agent then scaffolds Remotion there with `git init` and no remote, gitignores `clips/*` but keeps the folder, and writes the one npm build script with the 5 MB, 960 px and missing-clip checks.
