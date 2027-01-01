# AGENT_RULES: Mandatory Workflow for three.js Story Reels

> **Governing rule (owner, verbatim, 2026-11-27).** It overrides anything below that conflicts with it. Existing procedural sets (`engine/sets/*`) predate it. For any NEW scene, run the asset audit and search first.

> # MANDATORY RULE: EXTERNAL ASSET-FIRST WORKFLOW (NO PROCEDURAL FALLBACKS)
>
> You are strictly prohibited from building 3D environments, rooms, furniture, props, characters, or complex objects from scratch using raw Three.js geometry primitives (`BoxGeometry`, `CylinderGeometry`, `SphereGeometry`, etc.) unless you have exhausted all external asset sources first.
>
> Whenever I ask you to create a Three.js scene, story, or video, you MUST follow this exact pipeline before writing a single line of scene-building code:
>
> ## Step 1: Scene Asset Audit
> Break down the requested scene into a complete list of every visual element needed:
> - **Environments & Rooms:** (e.g., office, bedroom, street, kitchen, forest)
> - **Large Furniture & Structures:** (e.g., desks, chairs, beds, buildings, vehicles)
> - **Props & Small Items:** (e.g., fruits, laptops, cups, weapons, trees, lamps)
> - **Characters & Creatures:** (e.g., rigged humans, stylized characters, animals)
>
> ## Step 2: Mandatory Search & Fetch (Existing APIs + Web Search)
> For EVERY single item on your audit list, you must actively search and fetch ready-made 3D assets (`.glb`, `.gltf`, `.fbx`, `.obj`) in this strict order:
> 1. **Configured Repository & APIs First:** Query all 3D asset APIs, libraries, and endpoints already provided in our workspace/environment (e.g., Sketchfab, Poly Pizza, Quaternius, Kenney, Objaverse, or custom repo endpoints).
> 2. **Web Search for Additional Free APIs/CDNs:** If an asset is missing or low quality in the configured APIs, search the internet for free, direct-download 3D model APIs, open-source GitHub asset packs, or CDN-hosted `.glb` files matching the item.
> 3. **Download & Verify:** Fetch the actual model files or verified direct URLs into the project directory and inspect their scale, orientation, and textures.
>
> ## Step 3: Procedural Generation is a Last Resort Only
> - You may ONLY generate a custom Three.js object from scratch if:
>   a) You searched both the configured APIs and the web, and no suitable model exists, AND
>   b) You explicitly list which items failed the search in your response before generating them.
> - **Token Conservation:** Do not waste tokens writing hundreds of lines of manual vertex/mesh code for things like desks, chairs, rooms, or trees when a 5-line `GLTFLoader` call with a fetched `.glb` file looks 10x better.
>
> ## Persistence Instruction
> Save this exact rule set into our repository's permanent agent instructions / skill configuration file right now so that it applies automatically to every future Three.js video and scene we build. Confirm once saved.

---

Every rule here was paid for with a rejected cut. Follow all of them. Quotes are the owner's own words.

---

## 0. Before you touch anything

1. **graphify first** (the owner's standing rule for every session and project). If `graphify-out/` exists, read `graphify-out/GRAPH_REPORT.md` and use `graphify query "<question>"` before grepping. CLI: `C:\Users\ma267\.local\bin\graphify.exe` (pipx package `graphifyy`). After big edits, refresh with `/graphify . --update`.
2. Read this repo, plus doc 26 (physical-logic audit) in the motion KB: https://github.com/AminSassi/after-effects-motion-workflows/blob/main/docs/26-threejs-documentary-stage-and-physical-logic-audit.md
3. Ask for the VO only if it's missing. The owner writes or pastes the joke, you convert it to ElevenLabs tagged dialogue (`STORY_FORMULAS.md` §1), they generate the MP3 and drop it in `Downloads`.

## 0b. Joke in, VO script out (owner's rule, 2026-11-27)

Whenever the owner pastes a plain joke, **the first reply is always a ready-to-paste ElevenLabs v3 script**: `<narrator>…</narrator>` plus one tag per speaking character, v3 audio tags in [brackets], a voice suggestion for each speaker, and short notes on any changes. No need to ask first (format: `STORY_FORMULAS.md` §1). Then wait for the owner's MP3.

## 0c. Part-by-part approval loop (owner's rule, 2026-11-27)

Owner: *"split the story to small parts and make only first part audit it fix it then i see it and tell you to move to next part, part by part we make fix then move"*.

- Build only the current part (P01 first). Do not stage, camera or render later parts ahead of time.
- Make visuals look better.
- For that part: render audit stills, fix every problem you find, render the part MP4, check frames + duration, place it on V1 at its start second (video only: never put the part's audio on A1, the VO stays whole on A1), save the project.
- Then STOP and ask the owner to watch it. Move to the next part only after the owner says so. Notes on a part are fixed in that part before moving on.
- Premiere gotcha: `overwriteClip` on a video track also writes the clip's audio onto A1 and trims the VO. Render parts video-only (no `--audio`), or delete the part's audio and re-lay the VO.
- Premiere gotcha: **never overwrite a part file that Premiere already imported.** Its stale frame index causes "Error retrieving frame N … substituting frame N-1" glitches. Also, render-chunks output (long GOP, B-frames, joined chunks) seeks badly. Before placing, always make an edit copy under a new name: `ffmpeg -i P05.mp4 -an -c:v libx264 -preset slow -crf 14 -bf 0 -g 15 -keyint_min 15 -sc_threshold 0 -pix_fmt yuv420p -r 30 -fps_mode cfr -movflags +faststart edit/P05_edit.mp4`. For a re-render, write `P05_edit_v2.mp4` and relink with `projectItem.changeMediaPath(newPath, true)`.

## 0d. No boring silences: every story is cut tight (owner's rule, 2026-12-02)

Owner: *"this is a very important rule we should add no boring silences in stories they all should be cut"*.

- **Tighten the VO first, before staging anything.** Measure every pause between words from the audio level (not only Whisper word times: they end early and clip word tails). Cut each pause longer than ~0.25 s down to a ~0.12-0.2 s beat, keeping 50 ms of silence padding on both sides of every edit. Then build the whole story on the tightened VO, so the pacing is fast and no picture edits are needed later.
- **Longer pauses only where the action needs the time:** a grab, a gulp, a chew, a turn, a deadpan reaction before the punchline. Even these get trimmed to the shortest time that still reads (about 0.3-0.5 s).
- **If a story was built on an untightened VO**, cut the dead air from the finished render with `threejs-film/pipeline/tighten_twix.py` (template). Place each removal so it straddles an existing camera cut, where the edit is invisible. Inside a single shot, use a 3-frame dissolve. Never leave a fragment of a shot shorter than 0.3 s. Then re-split into the 10 parts, put them on V1 and the tightened VO on A1.
- **QA:** check the audio level at both edges of every cut. Each edge must be below about -40 dB. A louder edge means a clipped word.

## 1. Asset-first rule

**Always look for a real asset or API before building it from primitives.**

- Characters: use the 29-model library (`CHARACTERS.md`). The owner **rejected code-built primitive characters** on day 1 ("nah this style better poly"). Need a new one? Search Poly Pizza / Quaternius first (`APIS_AND_ASSETS.md`).
- Real-world objects the joke depends on must look real. The owner asked: *"why you didnt use the apis and pulled a real 20 bucks and used it in the scene?"* The fix was the actual US $20 scans from Wikimedia Commons (public domain) as textures. Use the same approach for money, logos-free signage photos, paintings, and so on.
- SFX: real recordings (Freesound / Openverse / Commons, CC0 preferred). Log each one in `sfx/licences.json` with file, title, author, licence and source URL. Synth tones are only acceptable as placeholders.
- Pick models whose accessories fit the role. *"for the smartest boy you used the adventurer character? why he is with a hiking backpack?"* → use `man-casual` + glasses. Check every model's silhouette (backpacks, holsters, swords) before casting.
- Procedural is fine for set dressing that has no good free asset (rooms, desks, boards, doors). Keep it detailed and lit with contrast. A bare white set got rejected as "basic".

## 2. Output standards

- **Vertical 9:16, 1080×1920, 30 fps, H.264 (libx264 crf 16, yuv420p) + AAC.** *"bro its 9:16 instagram reel style"* (said twice). Never 16:9.
- Captions are burned in by the page overlay: big bold uppercase, 2–4 words, the spoken word highlighted in the speaker's colour, sitting ~70% down, with a small speaker tag pill. Censor swears in captions only, not in audio.
- **Audio:** VO plus real SFX mixed by a `build-mix.mjs` script with timing taken from `words.json`. Target about −14 to −16 LUFS integrated, **true peak ≤ −1 dBTP**. If it's over, remux with:
  `ffmpeg -i in.mp4 -c:v copy -af "volume=-1dB,alimiter=limit=0.79:level=false" -c:a aac -b:a 256k out.mp4`
- Render to a **new filename** every time, so the last playable MP4 is never overwritten mid-render. (The owner once tried to play a file that was still being written: "mp4 wouldnt play why".)
- Fade to black at the end. Credit CC-BY sounds and models in the post description (for example `"approx-800-laughter-and-clapter-1" by lonemonk, CC BY 3.0`, and Quaternius for the CC-BY women models).

## 3. Frame-level QA (the owner audits every frame; so must you)

The owner's words: *"focus on all details in each frame i want it all flawless before you give the end product"*, and *"how the fuck this passed your audit ???"*

Before showing anything:
1. `node scan.mjs <story> 10` must be clean. It checks hands in heads, forearms through torsos, actors overlapping (< 0.45 m), and the camera outside the room or inside a body. Ceiling y = 3.9.
2. Make **contact sheets of the actual encoded MP4**, not just page stills: `ffmpeg -i out.mp4 -vf "select='not(mod(n\,90))',scale=180:320,tile=12x3" -frames:v 1 sheet.png`. For every action beat, render dense stills (every 0.1–0.3 s) at 540×960 and **look at hands up close**.
3. **Physical logic checklist** (each item is a past rejection):
   - Hands really touch what they hold: no floating props, no prop passing through the palm or the desk.
   - Wrists never bend or twist unnaturally. Let the prop continue out of the forearm (see `TECHNICAL_PATTERNS.md` §7, "forearm-aligned holds").
   - Props never pop, duplicate or teleport. Swap props only on a camera cut.
   - Nobody appears or vanishes on screen. Entrances and exits go through frame edges or doors, or happen during a cut.
   - Extras stay seated: never loop a clip that starts with a sit-down (see §8 of TECHNICAL_PATTERNS).
   - Crowds look varied: per-extra skin, hair, shirt and pants colours. *"why you used that same black girl with black hair many times"*
   - Reset pose layers (sit, bend, reach) and turn props off when a character jumps to a new location. *"why he is crouched like that and still holding the 20 bucks there"*
   - Gestures never cross or go through the body. Laughs are one hand on the belly and the other arm out to the side.
   - Spoken numbers come with finger counts. *"when he says three his fingers should show three not full hand"*
   - Text the viewer must read (a board, a sign) gets a held wide where **all of it** is readable.
   - Heads are not pressed into boards or walls. Someone writing stands about 0.5 m back, head up.
   - Doors and glass text is not mirrored from the inside.
   - The camera never sits behind a third actor's back blob. It never starts on an empty room and waits for the actor. It never clips into the ceiling.
4. **Audit subagents:** useful, but they overstate. Verify every claim on the actual frame before changing code. When the owner says *"no need for audit i just audited it myself"*, don't spawn any. Fix their list and check the stills yourself.
5. Only then render the final, run QA on it (contact sheet + loudness), and deliver.

## 4. Fixing after review: patch, don't re-render

The owner's own idea: *"you dont have to render the full video again just fix those frames … put the video on premiere pro … correct only them then place them on timeline"*.
- Fix the code, then render **only the affected range**: `node render-chunks.mjs <story> --cuts a,b,c,d --end e --jobs 4 --out renders/patch_<what>_<a>-<e>.mp4` (with no `--audio`, the patch is video-only).
- Start and end patches **on camera cuts**, so they join invisibly. The render is deterministic, so frames outside the fix are identical.
- In Premiere (MCP bridge): import the full MP4, `create_sequence_from_clip`, then put patches on **V2** at their exact start second with `track.overwriteClip(item, seconds)`, and save. When a patch is redone, remove the old V2 clip first.

## 4b. Ten-part production strategy (owner's rule, 2026-11-27)

The owner's words: *"lets split every joke to 10 parts in premiere pro, just fictional parts that will help us in editing and fixing stuff so you dont have to render the whole thing again and again"*.

- Before the first render, split the timeline into **10 parts (P01–P10) cut on camera cuts / beat boundaries**, roughly equal length. Write the table (part, start, end, beats, shots) into the story page as `const PARTS = [[0, 9.2], …]` and use those as the `render-chunks.mjs --cuts`.
- Render each part to its own file, `renders/<story>/P01.mp4` … `P10.mp4` (video-only), plus the audio mix once.
- In Premiere: one sequence per joke, the audio mix on A1, P01–P10 laid end to end on V1 at their exact start seconds, and a marker per part named after its beats.
- After review, re-render **only the parts that contain a note**. Replace that part's clip on V1 (or overlay it on V2), save the project, and tell the owner which parts changed. The owner exports the full video from Premiere at the end.
- Because the render is deterministic, unchanged parts stay frame-identical, so parts always butt-join cleanly.

## 5. Token-saving and tooling rules

- **Read code by grep and line ranges, not whole files.** The story pages run 800+ lines.
- Story-level fixes go in the story page. Engine changes (`engine/*.js`) affect every episode, so re-check old episodes' key frames when you change hands.js or actor.js.
- On this Windows PC, the **Glob and Grep tools fail** (uv_spawn). Use `grep` through Bash, or PowerShell `Select-String`.
- **Bash heredocs break** on quotes and backslashes. Write multi-line patch scripts (Python) to the scratchpad and run them. Use `str.replace` with an `assert s.count(old) == 1` guard for every edit.
- **Never `taskkill node.exe`.** It's blocked, and it would kill other Node tools.
- Long renders run in the background. Don't poll; wait for the completion notice.
- `still.mjs` needs the full page path (`stories/<name>/index.html`), or it fails with "PAGE NOT READY". It saves at device scale, about 1920 px wide per column.
- `scan.mjs <story> <fps> "<js expr>"` evaluates any expression in the page (after `__ready`). It's the fastest way to read bone positions: `__seek(t)` first, then read `__actors.<key>`.
- Bones read via `__seek` **don't include render-time layers** (lean, bend, reach, holds), so heads can be about 0.5 m off. Aim close-ups from measured stills.
- Split big builds across subagents (set builder, grip engineer, auditors) only when the owner asks for it ("split all the work on multiple subagents").

## 6. Owner taste rules (three.js Reels)

- Alive, not stiff: every beat needs body acting (gestures, turns, looks, laughs), not just head bobs.
- Comedy lands on **reaction close-ups** and on the **reveal**. Expose the joke's mechanics clearly ("they should go one by one … expose the joke from start").
- Whole-room reactions sell the ending: *"make the whole classroom laugh like in a comedy show laugh"* (crowd laugh + audience laugh track).
- Funny "in a human funny way, not AI silly jokes"; dark humour is fine.
- Keep it all inside one coherent location when the joke allows (*"the whole event is in a classroom … in front of everyone"*). "Went to the office" in a joke can mean "went to the professor's desk".
- No primitive or flat characters; detailed low-poly, contrasty lighting.
