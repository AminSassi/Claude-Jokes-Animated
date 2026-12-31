# three.js Funny Stories: Master Entry Point

Animated joke Reels (vertical 9:16, 1080×1920) made **entirely in code** with three.js. Characters are rigged low-poly GLBs, a deterministic timeline drives the acting and the camera, headless Chrome renders every frame, and ffmpeg muxes the ElevenLabs voice-over and real sound effects. There is no Blender, and Premiere is optional (used only for frame patches; see `EPISODE_LOG.md`).

Built between 2026-11-16 and 2026-11-27 by Amin Sassi with Claude Code. Three finished episodes so far.

> **New agent? Read in this order:** `AGENT_RULES.md`, then `TECHNICAL_PATTERNS.md`, then the file for your task. The owner reviews frame by frame, and every rule in `AGENT_RULES.md` exists because something got rejected.

## Which style? Decide this first

| The story is | Use | Camera |
|---|---|---|
| **Funny, naughty, weird** | [`STORY_FORMULAS.md`](STORY_FORMULAS.md) and `character-studio/story-studio/engine/GUIDE.md` | Cuts to faces, reaction shots, comic sound effects |
| **Sad, meaningful, clever, from history** | [`ONE_SHOT_STORY_STYLE.md`](ONE_SHOT_STORY_STYLE.md) | One continuous flying camera, no visible cuts, no comic sounds |
| **Long, horizontal, 8-15 minutes, "you" inside a real event** | [`long-video-stories/`](long-video-stories/README.md) | Hand-drawn look, moving 3D camera, fast cuts early, slow later |

**All** start with the hook in [`HOOK_OPEN_LOOPS.md`](HOOK_OPEN_LOOPS.md).

## Index

| File | What it gives you |
|---|---|
| [`AGENT_RULES.md`](AGENT_RULES.md) | Mandatory workflow: asset-first, frame-level QA, render and export standards, token-saving rules, owner taste rules |
| [`CHARACTERS.md`](CHARACTERS.md) | Character bible: all 29 library models (ids, rigs, clips, material names, sources, licences), every cast we used (colours, heights), props attached to faces, voices |
| [`APIS_AND_ASSETS.md`](APIS_AND_ASSETS.md) | Asset and API registry: Poly Pizza / Quaternius, Wikimedia Commons API, Freesound / Openverse SFX, three.js CDN, ElevenLabs, every verified asset with its licence |
| [`STORY_FORMULAS.md`](STORY_FORMULAS.md) | Comedy and narrative patterns: script format, pacing, camera grammar for 9:16, reaction cuts, captions, SFX triggers, @nuri.sse analysis |
| [`HOOK_OPEN_LOOPS.md`](HOOK_OPEN_LOOPS.md) | **2026-12-27.** The hook for every script: each line answers one question and opens the next. Recipe, pause test, examples, template |
| [`ONE_SHOT_STORY_STYLE.md`](ONE_SHOT_STORY_STYLE.md) | **2026-12-27.** Style for sad and meaningful stories: story shape, choosing stories from history, second-by-second camera map, hidden joins, build plan |
| [`blender-intro/`](blender-intro/README.md) | **2026-12-30.** Blender intro test: one camera, each object becomes the next (ring, cup, sea, moon). Next time for a sad story, with far more realism |
| [`TECHNICAL_PATTERNS.md`](TECHNICAL_PATTERNS.md) | Engine API and boilerplate: stage, loadActor normalisation, Film timeline, gestures, hands/grips, IK, sit/bend layers, lip-sync, captions, render pipeline, solved bugs |
| [`EPISODE_LOG.md`](EPISODE_LOG.md) | Chronological log of every episode: scripts, owner feedback (verbatim), fixes, outputs, pending ideas |
| [`character-studio/`](character-studio/) | **Newest (2026-12-25).** 38 ready rooms and 105 objects as `.glb`, the closets, the side-panel page, the contact checks and the code of the 15 Weird Stories |
| [`studio/`](studio/) | **Full code snapshot** of the studio (engine, sets, props, tools, the 3 story pages, the 29 character GLBs, audio scripts). Copy it out and run it. |

## Tech stack

- **three.js 0.186** via an ES-module import map from jsdelivr (no bundler). WebGL, with an EffectComposer chain: RenderPass, GTAO, Bokeh, UnrealBloom, a custom grade, then OutputPass.
- **Characters:** Quaternius "Ultimate Modular Men/Women" (full rig: 62 bones, 24 clips) and "Animated Men/Women" (lite rig: 31 bones, 11 clips), from Poly Pizza. Mostly CC0.
- **Node 24** tools: `serve.mjs` (static server, port 8123), `still.mjs` (GPU stills and contact sheets), `scan.mjs` (continuity checker), `render.mjs` and `render-chunks.mjs` (headless Chrome over CDP, piping PNG frames to ffmpeg).
- **ffmpeg 9.0.2**, not on PATH: `C:\Users\ma267\tools\ffmpeg\bin\ffmpeg.exe`, or set the `FFMPEG` env var.
- **Python 3.11** with `faster_whisper` (word timestamps for captions and cue timing).
- **ElevenLabs v3** for the VO, written as tagged multi-speaker dialogue.
- **Hardware:** RTX 4060 Ti 16 GB. A 104 s Reel renders in about 25 minutes with `render-chunks.mjs --jobs 4`.

## Quick start (fresh machine)

```bash
# 1. get the studio
git clone https://github.com/AminSassi/Claude-Jokes-Animated.git && cp -r Claude-Jokes-Animated/studio ~/threejs-film && cd ~/threejs-film
# 2. serve it (pages must be served over http, not opened as files)
node serve.mjs 8123          # or double-click "Open Studio.bat"
# open http://localhost:8123/stories/professor/index.html?t=12.5
#   URL params: ?t=<sec> seek, ?ui=0 hide controls, ?subs=0 hide captions, ?w=1080&h=1920 render size
# 3. stills / contact sheet (fast GPU): page path must end in index.html
node still.mjs stories/professor/index.html out.png --w 540 --h 960 --times 1.6,4.3,9.9 --cols 3
# 4. continuity scan (hands in heads, bodies overlapping, camera inside walls)
node scan.mjs professor 10
# 5. full render, parallel chunks, with the audio mix
FFMPEG=/path/to/ffmpeg node render-chunks.mjs professor --cuts 0,13.25,26.85,38.25,50.85,62.2,75.3,89.7 \
  --end 103.6 --jobs 4 --audio audio/professor/mix.m4a --out renders/professor.mp4 --peekEvery 6
```

Audio files (VO mp3, sfx) and renders are **not** in the snapshot, because of size and licences. `audio/professor/sfx/licences.json` lists every SFX source URL, so you can download them again.

## Live locations (owner's PC)

- Studio: `C:\Users\ma267\threejs-film\` (graphify graph in `graphify-out/`)
- Renders: `C:\Users\ma267\threejs-film\renders\`
- VO inputs: `C:\Users\ma267\Downloads\` (`canniblesVO`, ElevenLabs king file, `ProfessorVO.mp3`)
- Premiere patch project: `C:\Users\ma267\Desktop\POLYMARKET\04_PREMIERE\professor law joke.prproj`

## Related docs (motion KB repo: https://github.com/AminSassi/after-effects-motion-workflows)

- [docs/26-threejs-documentary-stage-and-physical-logic-audit.md](https://github.com/AminSassi/after-effects-motion-workflows/blob/main/docs/26-threejs-documentary-stage-and-physical-logic-audit.md): physical-logic audit rules (grips, contacts, landings), which apply here too
- [docs/22-real-sfx-earshot-openverse-pipeline.md](https://github.com/AminSassi/after-effects-motion-workflows/blob/main/docs/22-real-sfx-earshot-openverse-pipeline.md) and [scripts/fetch_openverse_audio.py](https://github.com/AminSassi/after-effects-motion-workflows/blob/main/scripts/fetch_openverse_audio.py): real CC0 SFX
- [docs/03-9-16-vertical-reel-rules.md](https://github.com/AminSassi/after-effects-motion-workflows/blob/main/docs/03-9-16-vertical-reel-rules.md): Reel safe zones
