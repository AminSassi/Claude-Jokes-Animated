# Story Studio engine
Code only. Characters, clothes, rooms, sounds and libraries are not included. Start with engine/GUIDE.md (its top part). Set the ffmpeg path in engine/drive.mjs and engine/mix.py.

## The two finished stories
- **Funny: Gladys and the Cucumber** = `stories/c1.js` (intro `ci`), hand grips in `engine/grips_c1.js`. Style: [weird-neighbor-style](../../weird-neighbor-style/README.md).
- **Sad: The Dead Soldier's Letters** = `stories/s1.js` (intro `si`). It is generated: edit `check/mk_s1.py`, then run `python check/mk_s1.py` from the project folder. Style: [ONE_SHOT_STORY_STYLE.md](../../ONE_SHOT_STORY_STYLE.md).

## Making the next one
1. Write the lines in `stories/scripts.txt`, then `python engine/vo.py ID` (voice) and `python engine/timeline.py ID` (word timing).
2. Write `stories/ID.js`. Look at full-size stills: `node engine/drive.mjs still ID t1,t2 DIR 1`.
3. `bash engine/audit.sh ID 1` checks every frame for things going through each other. It does not see gaps, wrong grips or a person's own hair through their own veil: look at those by eye.
4. `node engine/drive.mjs render ID && python engine/mix.py ID`.

Folder paths at the top of the scripts are examples. The three.js library (`engine/lib`), the caption font (Montserrat Black, `engine/fonts`), characters, textures, voices and sounds are not in this repo.
