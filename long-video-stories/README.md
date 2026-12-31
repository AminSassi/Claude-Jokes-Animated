# Long Video Stories

The third story style, next to the funny one and the sad one: **horizontal, 8-15 minutes, one story, "you" are the hero**, drawn by hand in code.

1. Read [`STORY_GUIDE.md`](STORY_GUIDE.md) and fill in its worksheet: story types, lore, characters, dialogue, what smells like AI.
   Then [`STYLE_GUIDE.md`](STYLE_GUIDE.md): picture, movement, faces, sound, and what went wrong before.
2. Try the kit:
   ```
   cd kit
   node drive.mjs out 0-260 film
   ```
   It draws `example.js` (a sea, a room and a living face) into `out/`. Needs Node 22+ and Chrome; the Chrome path is in `drive.mjs`.
3. For a new film, write your own shots file like `example.js` and import it in `film.js`.

| Folder | What is inside |
|---|---|
| `kit/` | The drawing engine, 3D set lines, acting keys, living faces, sea and sky, props, sound maker |
| `tools/` | `pair.py` (reference above ours), `motion.py` (movement of every shot as numbers), `alive.py` (one shot in detail), `face_motion.py` (finds frozen faces), `solve_camera.py` |

The style was learned by privately rebuilding one minute of a film we admire. **None of that copy is here**: no frames, characters, rooms or script. We use the method, with our own stories and characters.
