# STORY STUDIO: what is new (2026-12-25). Where this part and the older text below disagree, THIS PART WINS

**Order of work, never skipped**
1. Script approved by the owner. Voice recorded, then `python engine/timeline.py ID` (word times + mouth shapes).
2. Rough draft: `python engine/new.py ID living you=man wife=woman ...` writes one plain shot per line, `node engine/drive.mjs draft ID` gives `renders/drafts/ID.mp4` in about half a minute. The owner approves the STORY on this draft before any detail work.
3. Real staging, sheets, then `bash engine/audit.sh ID 4` while working and `bash engine/audit.sh ID 1` (every frame) before the final. Not clean = not shown. Then look at full-size stills: the check cannot see a hand that stops short of where it should be, or an ugly sleeve.
4. `node engine/drive.mjs render ID 1 && python engine/mix.py ID`.

**Cast**: four approved people only: `base: "man" | "woman" | "oldman" | "oldwoman"`. `face: n` (man 0-15, woman 0-7); two people with the same face stop with an error. No new characters unless the owner asks.
**Mouths** follow the spoken words (engine/lips.py). `say: 1` on the person who speaks; M B P close the lips, F V touch the teeth.
**Comedy moves**: `act: "facepalm"` or `act: [["doubleTake", start, seconds, {hand:"L"|"R", yaw}]]`. facepalm think gasp belly hips shrug whisper doubleTake slowTurn peek shake show nodYes. Works on top of any clip, standing or sitting. Hands really touch, measured on that person; a touch that misses stops with an error. Each move brings its own face unless `mood` is given.
**Sitting**: `sit: { on: "sofa", x: -.33 }` with `do: "Sit"` or `"SitTalk"`. The seat is measured (height, front edge, direction), feet stay on the floor, hands on the legs. Never type a seat position by hand. On the sofa two people fit at x -.33 and .33 (further out the arms hit the corner pillows). `sofa` = a name in the set's userData. Tested so far only on the living room sofa: check a new seat first.
**Holding**: `use: { Cup: "mug" }` puts any object in place of the clip's cup, phone, paper or drill and closes the fingers on it. `hold: { R: { obj: "test" } }` with `act: [["show",0,0,{hand:"R"}]]` = a small thing between thumb and fingers, shown to somebody.
**The check** covers: own body, other people, held things, furniture, walls, floor, sitting in the air, folded hair. An old recording is deleted before a new one is made; if no "N frames" line appears, the check did not run.
**Known weak spots**: the man's Tee has a ragged sleeve edge in close-ups with a raised arm (use the Shirt); a small dark gap can show behind the collar of the two old people.
**Lighter people** are used in drafts only: measured, no speed gain in finals (223 against 220 ms a frame) and specks on faces.

# How to stage one story (read all of it, then stories/01.js, which is a finished example)

You turn ONE approved script into a finished vertical video, 1080x1920, 30 fps. The script text (stories/scripts.txt) is LOCKED: never edit it.
Work only in `D:/Work/Story Studio/`. Your files: `stories/NN.js`, `check/NN*`, `renders/NN*`. Do NOT edit film.js, sets.js, drive.mjs, mix.py, vo.py or other stories; put your own props and set changes inside your story file. A real engine bug: work around it in your file and name it in your report. Never delete files. Never kill node/python/chrome processes. Never touch ports 3900, 5190, 8097. Do not use the web. Heavy files stay on D:.

## What makes it good (the owner's words: funny, naughty, weird but it makes sense, NOT sloppy, no objects or hands going through bodies)
- One idea per shot. 45 to 65 shots, average 1.5 to 2 s, never over 3.5 s. Cut on the word that carries the joke, using word keys.
- The picture must ADD a joke, not only repeat the words: a deadpan stare into the lens, someone in the background, a sign, a prop used wrongly, a too-serious reaction.
- Every shot has movement: a mood change, a turn, a walk, a push-in, a snap zoom, something moving behind. Nobody stands like a mannequin.
- Vary sizes hard: extreme close-up, then wide, then insert on the object, then top-down. Never two similar framings in a row. Low wide-angle shots (fov 50-60, close) for comedy faces.
- Hook: the first 2 seconds show the craziest picture of the story, faces big.
- Before a reveal: hold still, sound drops (end the music there), then the reveal in ONE clean shot, held long enough to read.
- Final line: the strongest picture. Hold it.
- Furnish: real rooms, no empty backgrounds, no naked primitives as props. Look for a model first (assets/ph, assets/lib) before building one.
- Keep it non-sexual to look at: innuendo lives in words and faces only. Nobody undressed: shower = head and shoulders behind the curtain or steam; dancers are fully dressed and just dance badly.
- No real brands, logos or real people. No blood or gore.
- Characters: the man and woman models only, varied by hair, shirt, skin, size, glasses, stache, cap. Main characters keep ONE outfit all story (the audience recognises them by shirt colour) unless the story changes it. Older people: hair "#c9c9c9" + glasses/stache. Children: `s: .62` and enlarge the head once in init (`f.actors.kid.B.head.scale.setScalar(1.3)`), look at the result. Mix skin tones and never make one group the villain.

## Story file
`export default { cast, sets, init, music, amb, shots }`; see 01.js.
- `cast: { you: { base: "woman"?, shirt, pants, hair, skin, shoes, s (size), wide, acc: ["glasses","shades:#c","stache","headband:#c","cap:#c","collar","lamp"], off: 1 (accessories hidden unless shot state has wear: true) } }`
- `sets: { key: async () => { const g = await X.kitchen(opts); g.add(...); g.userData.tick = (t, T, shot, film) => {...}; return g; } }`. If the set already has a tick (beach, others) call it from yours. Any custom key on a shot (e.g. `b2: "crowd"`) reaches tick through `shot`; use it to show or hide props per shot. Tick must set visibility on EVERY call (state must depend only on time and shot, since frames are rendered by several workers in any order).
- READ the set's function in engine/sets.js before placing people: it holds every furniture position. Units metres, +z towards the camera, face 0 = looking to +z (camera), 90 = +x, 180 = away.
- `init: async f => {}`: attachments `f.actors.x.attach(name, bone, object, [offset], abs)` shown by `with: [name]`; loose props `f.tmp("name", obj)` = hidden unless the shot's `on` sets `f.name.visible = true`.
- `music: [[from, to, "m_pizz", ]]` where from/to are line numbers or "12:word"; silence it for reveals. Available m_monkeys m_pizz m_sneaky m_invest m_duck m_marty m_weasel m_hitman. Use 2 or 3 per story, with gaps, never wall to wall. `amb: { setkey: "a_night" }` (a_airport a_cafe a_clinic a_crowd a_nature a_night a_rain a_sea a_stadium a_street a_wind, planehum; default quiet room).

## Shots: `[key, { set, tod, cam, ACTOR: state, pre, on, sfx, ... }]`
- key: line number `"7"`, a word in it `"7:kisses"`, its 2nd occurrence `"7:You#2"`, plus offset `"7+0.4"`. Words are matched by lowercase start. set/tod carry over to the next shots. Line numbers start at 0. tod: day warm night lamp sun dusk cold red disco.
- Actor is in the shot only if named in it. State:
  `at:[x,z]` or `[x,y,z]`, `face:deg`, `do:"Clip"` or `[[t,"Clip",speed,startAt],...]`, `t0` start inside clip, `sp` speed, `to:[x,z]` walk there (faces the way it goes; `v` m/s, `wait` s first, `then:"Clip"` after, `turn:deg` after, `back:1` keep facing), `spin:deg, spinT, spinD` turn on the spot, `y` lift, `lie:true` (on the back, head towards -z of the actor; y = mattress top + .12), `tip:[x,z]`, `jit`,
  `mood:"name"` or `["from","to",atSecond,duration]`, or an object of face values; `say:1` talks while the narrator speaks (uses hands by itself), `loud`, `flush:0..1` red face,
  `eye:"actor"|"cam"|[x,y,z]` (`eyeW` wait, `eyeT` time) where head looks,
  `bend:{bone:[pitch,yaw,roll] or [t=>..,0,0]}` degrees, `reach:{R:{to:"actor.bone"|[x,y,z], or loc:[x,y,z] in the actor's own space, T:time, w:wait}}` puts a hand somewhere (arms are .55 m long: unreachable points look wrong),
  `use:{Box:"objname"}` replaces the clip's prop, `no:["Cup"]` hides it, `with:[attached]`, `wear`, `legs:"Stand"` (upper body from the clip, legs standing, e.g. holding a box), `ghost:.55` see-through, `still:1` switches the automatic body language off.
- Clips: loops Stand Walk WalkFast WalkCup CarryBox Jog Run Sneak Talk ArmsFolded No Paper Cup Drink Drill Phone PickUp Sit SitTalk Drive Dance; one-shots Point(2s) Wave(3.5) ThumbsUp(2.5) SitDown(1.3) StandUp(1) Throw(1.3) Kneel(5.2, held kneeling around t0 1.6 sp 0) Fall(2.4) GetUp(1.5) Jump(2.6). Never use Push. Seat height .475 (seat a person at the chair's x,z facing its front, y about .03; check the picture). Sit in a sofa: check depth so the back does not go through.
- Moods: calm happy grin proud sad cry angry rage shock scream dead suspicious worry kiss sleep snore smug strain relief disgust love sniff blow. Two people kissing: copy the `kis` helper in 01.js.
- Animals: `const a = await F.Animal.make("Dog")` (Chicken Deer Dog Horse Kitty Penguin Tiger); `g.add(a.g)`; in tick `a.pose("Clip", t, speed)`, `a.at(x,y,z,deg)`, `a.bend(bone,x,y,z)`; list clips/bones with `eval`.
- Camera, 3 ways: `{on:"you"|["a","b"], f:"ecu|cu|mcu|ms|cow|fs|ws"|metres, az (degrees round from the face), abs (fixed world angle), el, y, x, push, orb, track:1, fov, shake, roll}`; `{see:["you:waist","wife:knee",[x,y,z]...], az, el, m:.9, push}` frames everything listed for certain, USE IT for anything with several things in it; `{p,t,p2,t2,fov,follow}` free. `snap:[second,.3]` quick zoom. Walls behind the camera hide themselves.
- `on:(t,u,f,G)=>{}` runs after posing (particles: `S.hearts([x,y,z],t,n,size)`, S.notes S.smoke S.rain S.snow S.confetti S.burst S.put; `f.actors.you.tears(t)`; move loose props to hands with `f.point("you.handR")`). `pre` runs before posing. `sfx:[["name",volume 0..1,offset s]]`; file list: `ls audio/sfx` (loud ones .5-.8, soft .3). `card:"TEXT"` big label on top (few words, rare). `over:(x,t,u,W,H)=>{}` draws on a 2D canvas above the picture: news banner, phone screen, security camera, stamp, scoreboard.
- Captions are automatic at 72% height. Keep faces and the joke object above that. `capY` moves them for one shot only when they cover something vital.
- Signs, papers, screens: `F.sign(w,h,(x,W,H)=>{...})` + `F.text(x,"STR",cx,cy,px,color)`; big short words. Spelling must be right.

## Commands (from the folder). They queue for the graphics card and may wait: ALWAYS run them with run_in_background
- `python engine/timeline.py NN` once the voice exists (until audio/NN is recorded you can still write the whole story: write from the script text).
- `node engine/drive.mjs sheet NN check/NN 2 && python engine/tile.py check/NN check/sNN 11` makes contact sheets check/sNN_0.jpg...; LOOK at every one.
- `node engine/drive.mjs shots NN check/NNb 4,7,12 && python engine/tile.py check/NNb check/sNNb 9` only those shot numbers, start/middle/end.
- `node engine/drive.mjs scan NN` finds bodies in furniture, in each other, empty shots. Fix every body hit. "no actor"/"no face in frame" is fine when meant.
- `node engine/drive.mjs render NN 2 > renders/tmp/NN.log 2>&1 && python engine/mix.py NN >> renders/tmp/NN.log 2>&1` final film `renders/NN_v1.mp4` (next number each time) + technical check in the log.
- `eval NN "js"` for measuring (`film`, `film.actors`, ...).

## Checklist before you call it done (look at real pictures, not at the code)
1. Every shot: does it show what the words say or a better joke? Is the face/object big, lit, not cut off, not behind the caption?
2. No hand, foot, prop or body going through anything; feet on the floor; held things are in the hand; seated people on the seat; lying people on the mattress.
3. No frozen people; walking feet don't slide (use the clip's own speed or `v` within 25% of it: Walk .99, WalkFast 1.32, Sneak .76, Run 8.4 m/s, Jog 5.4).
4. Two contact-sheet rounds at least, then render, then pull 12 full-size frames out of the FINISHED mp4 plus one strip of 20 frames at 10 per second from the busiest second, look at them, fix, render again if needed.
5. Log says: frames = expected, decode clean, loudness about -14.5, peak below -1.
Report honestly in under 200 words: final file, what you checked, what is still weak, any engine trouble. Facts only.

## Wardrobe (new, 04:35)
Everybody now wears clothes from a closet; the old shirt and trousers are gone. In `cast` you may choose (otherwise it is picked for you, stable per name):
- man: `top` Shirt | Tee | Turtleneck (Jumper only when the neck is not seen close: its collar shows a ragged edge), `bottom` Jeans | Suit | Chinos, `shoes` Boots | Sneakers | Leather
- woman: `top` Knit | Blouse | Tee | Turtleneck | Jumper, `bottom` Jeans | Wide | Crop, `shoes` Boots | Sneakers | Flats
- colours: `shirt`, `pants`, `shoesC` (hex). `shoes:"#hex"` still works as a colour.
Pick by person: boss = Shirt + Suit + Leather, grandpa = Jumper, teenager = Tee + Sneakers. Two people in one shot never wear the same top AND colour. The woman's hair is loose and hangs by itself now.

## Smooth camera (owner, 2026-12-27)
Every one-shot story sets `smooth: true` next to `fly`. Same route, but easy-ease on every move, even speed along the path, soft drifts, longer flights (they start earlier than `at`). Tune with `smooth: { stretch: 1.5, soft: .11 }`. Measure with `check/pen/camstat.py`. The approved intro `si` stays without it.
