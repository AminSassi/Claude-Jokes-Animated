# Long Video Stories

The third story style, next to the funny one and the sad one: **horizontal, 8-15 minutes, one story, "you" are the hero**, drawn by hand in code.
These files hold everything learned so far, sorted by topic, for every future video.

## Read in this order
| # | File | Use it for |
|---|---|---|
| 1 | [`STORY_GUIDE.md`](STORY_GUIDE.md) | Goal, script, characters, dialogue, feelings, rhythm. **The most important one.** |
| 2 | [`STYLE_GUIDE.md`](STYLE_GUIDE.md) | Picture, camera, animation, faces, bodies and hands, props, transitions |
| 3 | [`SOUND_GUIDE.md`](SOUND_GUIDE.md) | Voices, music, effects, silence, captions |
| 4 | [`WORKFLOW.md`](WORKFLOW.md) | The steps from idea to finished file, the audits, the tools |
| 5 | [`REFERENCE.md`](REFERENCE.md) | The study behind the rules, with the numbers |

## The ten rules that matter most
1. **One goal, said out loud, and every scene moves it** closer or further. No scene that only waits, visits or plays.
2. **Cause and effect:** scenes join with "so" or "but", never "and then".
3. **Never easy:** hope, then a fall, several twists, and the hero makes something worse.
4. **Play on feelings:** tension, a happy moment, tension again. Side characters grow.
5. **Something new all the time:** a new place, event or idea about every 2 seconds in the fast parts.
6. **Everything in the scene is alive,** and faces never stand still.
7. **Whole bodies, real grips, nothing floats, nothing goes through anything.**
8. **Draw what the line means,** with one creative idea per shot. If a shot is boring, redo it without asking.
9. **Only real recorded sounds and music.** Captions on everything.
10. **Two audits before showing:** first animation, then story and creativity, with the reference beside ours.

## Where a new lesson goes
Put it in the topic file it belongs to, as one rule, and merge it with the rule that is already there. **Never add a "lessons from minute X" list at the end.**

## Try the kit
```
cd kit
node drive.mjs out 0-260 film
```
Draws `example.js` (a sea, a room, a living face) into `out/`. Needs Node 22+ and Chrome (its path is in `drive.mjs`). For a new film, write your own shots file like `example.js` and import it in `film.js`.

The style was learned by privately rebuilding one minute of a film we admire. **None of that copy is here.** No recordings, music or bought models are here either: their licences forbid sharing.
