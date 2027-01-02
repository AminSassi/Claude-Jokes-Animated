# Workflow: from idea to finished file

## 1. Steps
1. **Idea:** a few lines, the owner says yes or no.
2. **Worksheet and goal table** (`STORY_GUIDE.md` sections 1 and 10).
3. **Script:** one file. Audit it again and again until nothing is boring, then the owner approves it.
4. **Characters:** one moving close-up of each, holding their own object. Owner approves.
5. **Ten finished seconds** beside a reference shot. Owner judges. Only then a full minute.
6. **One minute at a time,** built ten seconds by ten seconds:
   0. **Watch his videos first, every minute, again and again (owner).** One whole video as contact sheets plus a part of Titanic. Note two or three methods (a camera idea, a transition, a way to show time), never his people or jokes, and use them in the shot table.
   1. Shot table: line, what it means, picture idea, camera move, feeling, **how it moves the goal**. No row twice.
   2. Look up real objects, grips and dates.
   3. Voices, then real word times. The drawing follows the voice.
   4. Draw. Look at a sheet of every shot while building.
   5. Sound, captions.
   6. Audit A, fix, audit B, fix.
   6b. **Export gate:** redraw the whole minute; `stale.py N` says `old shots: 0`; export; `check_corrections.py N` on the finished video and look at every picture. Old versions leave the working folder.
   7. Render, encode, check the finished file, put it in the story's own folder directly on D (`D:\<Story name>`), no subfolders.
7. The owner watches. Fix every note, log it, write the lesson into the right guide. Then the next minute.

Each minute is better than the last. An approved part is not touched again.

## 2. Audit A: animation

**First, the holds sheet (owner):** crop every held object and every shoe at full size, one tile each, and name what you see. If you can't name it, or the fingers don't cross it, redraw it. A whole-frame sheet hides this.
- [ ] Every shot on a sheet at start, middle and end, and in-between frames of busy shots (one frame every 0.7 s shows gaps and flashes)
- [ ] **Count the hands of every person, large, in every shot (owner)**. A small sheet hides a second pair
- [ ] Every contact looked at close up: hands, chairs, doors, cloth
- [ ] Whole bodies, whole props, nothing floating, nothing disappearing
- [ ] Faces and scene alive, no freeze longer than half a second by accident
- [ ] No jumps, no black gaps at the edge of a set, no flash
- [ ] Dark shots checked brightened (average 45 or more)
- [ ] Real objects right for the year
- [ ] After every small fix, the frames looked at again
- Look at every shot as a large crop (not only on a sheet) and count hands, feet and heads. Check the first and the last frame of each shot too.

**Continuity pass (added 2027-01-02), one sheet per scene:** seats and sides, shelf props, door, clock hour, window light, number tags on the first frame, captions against printed words, every moved object has its hand, neck from behind, last second of every shot still alive.

## 3. Audit B: story and creativity
- [ ] **Each scene moves the goal. Say how in one sentence**
- [ ] Every shot has an idea, and no idea comes twice
- [ ] So / but between all beats
- [ ] The feeling changes, and a side character grows
- [ ] Rhythm beside the reference sheet: places, movement, pauses
- [ ] Once without sound: is it clear? Once with eyes closed: is it clear?
- [ ] The voice describes this picture, and the counter agrees with the story

Do the audits separately: a clean shot can still be boring. With a reference, compare the picture first, then movement, then sound: good timing hides a bad drawing. **Passing numbers is not proof that it is good.**

## 4. Finished file
- [ ] **Corrections come back minute by minute. Never join the full film until the owner says every minute is 100% right (owner, 2027-01-02)**
- [ ] One file per part in `D:\<Story name>`, same name, overwritten. No subfolders, no phone copy, nothing on the Desktop **(owner)**
- [ ] Plays to the end, right length, 1920x1080, 30 fps, -15 LUFS
- [ ] Captions read once from top to bottom
- [ ] Nothing ever fully silent: measure every half second, the quietest about -37 dB **(owner)**
- [ ] Say what was measured and what nobody has listened to yet

## 5. Tools
| Tool | What it does |
|---|---|
| `kit/drive.mjs` | Draws frames: `node drive.mjs OUT 0-300 ENTRY`, or a list `10,45,90` |
| `kit/kit.js` `facet` `cut` `brush` `lines` | Paper shapes, ink lines, crawling pencil |
| `kit/set3d.js`, `kit/world.js` | 3D rooms, camera flights, blocks, giant numbers, sky |
| `kit/stage.js` `keys` `actor` `carry` | Poses over time, people who stay put while the camera moves |
| `kit/face.js` `faceAt` | Living faces |
| `kit/props.js`, `kit/sea2d.js` | Cup, steam, blanket, sea, smoke |
| `tools/render.sh` | Whole film, ten processes at once (2,291 frames in 30 s on our PC) |
| `tools/sheet.py` | Many frames in one picture |
| `tools/shot_check.py` | Brightness, freezes and jumps per shot |
| `tools/motion.py`, `alive.py`, `face_motion.py` | Movement in numbers |
| `tools/pair.py`, `solve_camera.py` | Reference above ours, camera from points |
| `tools/voice_timing_example.py` | Takes to phrases, pauses and word times |
| `tools/voice_levels.py`, `mix_real.py` | Voice balance, the mix from real recordings |
| `tools/captions.py` | Captions |
| `tools/encode.sh` | Final file (one, full quality) |
| `tools/quiet_music.py` | The low music under everything: `under()` and `holes()` |
- `joint_check.py SEGDIR times.js`: is any piece of voice played twice? Must say `repeated 0`.
- `voice_check.py SEGDIR times.js`: what two speech readers hear in every phrase. `caption_words.py PART`: captions in the script's own words.

## 6. Technical traps
- Write poses in screen pixels at the frame where they are held. `actor()` turns them into a place in the room.
- `save()` and `restore()` around `globalCompositeOperation`. A leaked setting made two people vanish after the first frame of every batch. Check frames from the middle of a render, not only the first.
- Blur a background once on its own layer, never with a filter around many strokes.
- Order matters: curtain in front of the sleeper, cup before the hand that holds it. Check both sides of a closing door.
- Big ships and buildings: render the 3D model on black and on white to get a clean cut-out, then put it over the drawn sky.
- A black tile on a sheet means a wrong folder, not a black shot.
- Cuts on exact frames, not rounded seconds.

- Speech reader: it writes numbers as digits ("26", "75") and "gonna". Map them to words before matching lines, and fix them in the captions. "$8,000" comes back as two pieces ("$8" and ",000"): join them first.
- Shot names and recording names must not share one table in the mix script ("bell" and "swing" were both). Two shots in one film never have the same name either: the second one silently takes the sounds of the first.
- A close-up of something that bounces: shrink the bounce as the camera comes in, or the head leaves the picture. Look at the top and bottom of each bounce.
- Check a fast action (a grab, a catch) on 8 to 12 pictures in a row, not on three. Same for any repeated hand action.
- On a shot's first frame the time can be a hair below zero. Clamp it (`Math.max(0,t-start)`) before using it to pick from a list, or a whole tenth of the render stops. Count the frames after every render.
- In the jump report, a jump that repeats at a steady beat is a thing that teleports. Look at those frames one by one.
- A failed render leaves the old contact sheet on disk. New sheet name each time, and read the page error first.
- A crashed render process leaves old frames that look fine. `render.sh` now counts frames older than its start: wait for "every frame is new".
- A file pattern that misses some recordings looks like "no take". Count files per line before recording again.
- Two drawing files that wait for each other at load never start. Load the second one from the entry file.
- Voice check on the graphics card (`voice_check.py`, `device="cuda"`): all phrases of four minutes in two minutes. Four checks at once on the processor run out of memory and make the drawing processes hang.
- After cutting a voice, measure the first 40 ms and last 60 ms of each phrase. Louder than about -10 dB there means a word was clipped. Use another take, or record again with a blank line between the sentences.
- Captions take their words from the script, not from the speech reader (`caption_words.py`): it heard "waltz" for "Walt's" and "you attend" for "you were ten".

- **Strict audit:** look at every shot of the finished frames, three across, also the ones nobody marked. Count heads, arms, hands, legs and feet. Fix, render again, look again.
- A shot can be redrawn in a later file. Find the last version (`rep("name"`) before changing it.
- **Line endings:** some film and sound files use Windows line ends. An edit that spans two lines then finds nothing. Read its error before rendering; don't encode until the change is in the file.
- After the encode, measure the true peak again. AAC can push a spike over the limit; trim only the sound and copy the picture.

## 7. Working with the owner
- Say the plan in a sentence or two, then work without questions until the part is done.
- Show finished things, never drafts with known mistakes.
- Log every correction the same day, in the mistakes ledger and here.
- Stop when told to stop, and close everything you started.
