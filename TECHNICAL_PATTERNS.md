# TECHNICAL_PATTERNS: three.js Boilerplate, Engine API and Solved Bugs

All the code referenced here is in [`studio/`](studio/). Paths below are relative to it.

---

## 1. Story page skeleton

```html
<script type="importmap">{ "imports": {
  "three": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.js",
  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.0/examples/jsm/" } }</script>
<canvas id="c"></canvas><div id="overlay"></div>
<script type="module">
import * as THREE from "three";
import { createStage } from "../../engine/stage.js";
import { loadActor, HAIR, GESTURES } from "../../engine/actor.js";
import { Film, createOverlay } from "../../engine/film.js";
import { createHands } from "../../engine/hands.js";
import * as PROPS from "../../engine/props.js";
import { buildCampus } from "../../engine/sets/campus.js";

const params = new URLSearchParams(location.search);
const W = +(params.get("w") || 540), H = +(params.get("h") || 960);
const stage = createStage(document.getElementById("c"), { exposure: 1.1 });
stage.resize(W, H);
const campus = buildCampus(stage);
const [WORDS, ENV] = await Promise.all([fetch("../../audio/professor/words.json").then(r => r.json()),
                                        fetch("../../audio/professor/env.json").then(r => r.json())]);
await PROPS.loadBillPhotos();
const specs = { prof: { model: "man-business", name: "Prof", height: 1.7, colors: { Suit: "#6b4c35", Hair: HAIR.white } } /* … */ };
const actors = {};
await Promise.all(Object.entries(specs).map(async ([k, s]) => { actors[k] = await loadActor(s); }));
for (const k in actors) stage.scene.add(actors[k].root);
const hands = createHands(Object.values(actors));
// … holds, cues, shots, LINES → subtitles …
const film = new Film({ stage, actors, duration: 103.6, fps: 30, setup, shots, cues, subtitles, fades, overlay: createOverlay(...), onStep });
window.__seek = (t) => { film.seek(t); film.render(); return film.time; };   // used by still/scan/render
window.__ready = true;
</script>
```
URL params: `?t=12.5` (seek), `?ui=0` (hide controls), `?subs=0` (no captions), `?w=1080&h=1920`.

## 2. Stage (`engine/stage.js`)

- `WebGLRenderer({ antialias:false, preserveDrawingBuffer:true })`. **preserveDrawingBuffer is required** for CDP frame capture. Tone mapping is ACESFilmic, exposure 1.15, with PCF shadows.
- Lighting: `RoomEnvironment` through PMREM (`environmentIntensity 0.45`), plus:
  - **key** DirectionalLight `#fff0dc` at 3.0, position (4,7,5), 4096 shadow map, frustum ±13, `normalBias 0.03`, `radius 5`, shadow `intensity 0.7`
  - **fill** HemisphereLight `#dfe9ff` / `#8a7f72` at 0.9
  - **rim** DirectionalLight `#9fc4ff` at 1.6, position (−5,4,−6)
- Composer (HalfFloat, MSAA 4):
  1. RenderPass
  2. **GTAO** (radius 0.45, distanceExponent 1.4, thickness 1.2, scale 1.15, 16 samples, blend 0.9)
  3. **Bokeh** (focus 4, aperture 0.004, maxblur 0.008)
  4. **UnrealBloom** (strength 0.07, radius 0.5, threshold 1.15)
  5. **Grade** ShaderPass (contrast/tint)
  6. **OutputPass**, always last
- `stage.setFocus(distance, aperture)` is driven per shot (`focus: "prof"` means focus on that actor's head).
- Sets add their own practical lights (desk lamps, pendants). Keep **5 or fewer point lights active** per room. Sets switch rooms with `focus(room)`.

## 3. Loading and normalising characters (`engine/actor.js`)

```js
// loadSource: cached GLTFLoader.loadAsync(LIBRARY + "models/" + id + ".glb"), geometry polished (smooth normals under 62°)
const model = SkeletonUtils.clone(source.scene);            // never .clone() a skinned model
// recolour by material name (models have no textures)
model.traverse(c => { if (c.isMesh && colors[c.material.name]) { c.material = c.material.clone(); c.material.color.set(colors[c.material.name]); } });
// normalise height, feet on the floor (armature has scale 100 + rotation; geometry ~0.001)
const box = new THREE.Box3().setFromObject(model);
const scale = (spec.height ?? 1.75) / Math.max(box.max.y - box.min.y, 0.001);
model.scale.multiplyScalar(scale);
model.position.y = -box.min.y * scale;
```
- The spec is `{ model, name, height, colors, clip = "Idle", face = true }`. Clip names have the `CharacterArmature|`, `Man_` and `Female_` prefixes stripped.
- Actor API:
  - `place(x, z, ry)`
  - `set({ talk, nod, shake, lookPitch, lean, smile, gasp, tilt, energy, laugh })`: eased overlays
  - `gesture(name|null, { side:"L"|"R"|"both", rate, wobble })`
  - `lookAt(actor | [x,z] | null, pitch)`
  - `moveTo(x, z, sec, { clip:"Walk", face:[x,z], speed, turn })`
  - `turnToward`
  - `play(clip, { fade, loop, speed, at })`
  - `voice` (0..1 mouth openness)
  - `goal` (overlay targets)
  - `arms[side] = { upper, lower, hand }`
  - `bones[name]`
  - `head`
- **Facing math:** `rotation.y = atan2(dx, dz)`. For an actor facing direction f, **right = (−f.z, 0, f.x)**. Facing +z puts the right hand at world −x. A camera looking −z has +x on frame right. (The story helper `rightOf(a)` actually returns the actor's LEFT, (cos ry, 0, −sin ry); check signs on a still.)

## 4. Bone overlay rule: the most important gotcha

**AnimationMixer skips writing bones whose value did not change**, so anything you multiply into a bone accumulates frame after frame. Every procedural pose must:
1. remember the clip pose (`layer()`), apply on top, and **restore** it afterwards; or
2. run inside `scene.onBeforeRender` and be undone in `scene.onAfterRender` (save `[bone, quaternion.clone()]` pairs and pop them back).

Everything is solved **fresh every frame**, with no state carried between frames, so any frame renders identically on its own. That is what makes chunked and patch renders possible.

## 5. Gestures (arm-direction solver)

Each gesture sets the upper-arm and forearm directions in actor space as `[outward, up, forward]`, mirrored per side (R = −1, L = +1). The solver aims each bone along its direction, then eases (`rate`) and adds a wobble tied to `talk`.
```js
raise:     { upper: [0.45, 0.8, 0.25],  lower: [0.05, 1, 0.05] },
halfRaise: { upper: [0.5, -0.45, 0.45], lower: [0.12, 1, 0.12] },   // finger counts
point:     { upper: [0.1, 0.0, 1],      lower: [0.0, 0.02, 1] },
pointOut:  { upper: [0.45, 0.05, 1],    lower: [0.4, 0.1, 1] },
spread:    { upper: [0.75, -0.6, 0.3],  lower: [0.8, 0.15, 0.6] },     // laughs (free arm), horror
shrug:     { upper: [0.3, -0.95, 0.05], lower: [0.6, 0.7, 0.4] },
facepalm:  { upper: [0.12, -0.45, 0.9], lower: [-0.3, 0.9, 0.3] },
present:   { upper: [0.3, -0.25, 0.95], lower: [0.12, 0.6, 0.8] },     // holding a page up in front
holdSpear: { upper: [0.12, -0.95, 0.12], lower: [0.06, 0.12, 1] },
thrust:    { upper: [0.18, -0.7, 0.7],  lower: [0.05, -0.45, 0.9] },
belly:     { upper: [0.2, -0.9, 0.3],   lower: [-0.75, 0.1, 0.65] },   // laugh hand on belly (ONE side only)
// also: oath, pointSide, warn, hips, clutch (avoid: goes through face), armsUp, chop, timid, grab, brace
```

## 6. Render-time pose layers (story page)

Order inside `onBeforeRender`:
1. ground height (porch y 0.45)
2. **sit** (thighs rotated about the actor's right axis)
3. **spine bend** (rotate Abdomen ×0.55 and Torso ×0.45 about the actor's right axis, in world space)
4. **reachIK**
5. `hands.apply()`
6. correction loops

```js
a.pose = { sit: 0, sitT: 0, bend: 0, bendT: 0, reach: {} };       // eased in onStep: cur += (goal-cur)*min(1, dt*rate)
const reach = (a, side, to, w = 1) => { a.pose.reach[side] = { to: typeof to === "function" ? to : () => to.clone(), w: 0, wT: w }; };
const release = (a, side) => { if (a.pose.reach[side]) a.pose.reach[side].wT = 0; };
// rotate a bone about a WORLD axis while keeping it in parent space
function rotW(bone, axisW, ang) { QD.setFromAxisAngle(axisW, ang); bone.getWorldQuaternion(QW).premultiply(QD);
  bone.parent.getWorldQuaternion(QP).invert(); bone.quaternion.copy(QP.multiply(QW)); bone.updateMatrixWorld(true); }
```
**Analytic two-bone IK** (`reachIK`): the shoulder-to-target distance is clamped to `[|l1−l2|, (l1+l2)·0.999]`, and the law of cosines gives the elbow angle. The pole is down + outward 0.7 + back 0.25. **While blending in or out, the target swings 0.3 m forward and 0.12 m out** (`4w(1−w)`), so the hand travels around the body instead of through it.

**Reset layers whenever a character jumps to a new place** (cutaways): `a.pose.sit = a.pose.sitT = 0; a.pose.bend = a.pose.bendT = 0; a.pose.reach = {};` and turn off held props. Otherwise he shows up crouched, holding last scene's prop.

## 7. Hands and grips (`engine/hands.js`)

`const hands = createHands(actorsList, { relaxed: 0.28 })` gives every character slightly curled fingers.
`hands.hold(actor, side, prop, opts)` returns a hold `{ on, obj, ... }`. Holds are applied per render by `hands.apply()` and undone by `hands.restore()`.

| mode | use | opts / extras |
|---|---|---|
| (default) `stick` / `hang` / `upright` | spears, bananas, a bouquet: fist grip with the long axis through the fist | `aim`, `curl`, `slide`, `offset` |
| `"pencil"` | chalk or a pen between the thumb, index and middle tips, sticking out 4.5 cm | `aim()`, `wrist` roll, `protrude`, `aimLimit` 1.9, `twistLimit` 1.6; `hold.tip(out)` gives the writing tip |
| `"pinch"` | a bill, card or paper pinched at one edge between the thumb and index pads | `aim()`, `face()` (printed side direction), `seat:false` (only shapes a receiving hand); `grabPoint(out)`, `farEnd(out)`, `dir(out)`, `normal(out)` |
| `"palm"` | a wallet lying flat in the palm, fingers over its edge | `makeWallet()` default |

Contact is measured against the **real skinned hand vertices**, so props touch the finger pads instead of floating. The wrist first twists about the forearm (up to `twistLimit`), then bends (up to `aimLimit`).

**Finger counts:** `hands.count(actor, side, n | null)`. Shown fingers stay straight. Folded ones curl 1.4× the fist joints. The thumb folds with Thumb1 −0.6 about the palm's lateral axis, then Thumb2 1.15 and Thumb3 0.8 about the finger direction. Clear it with `null`.

### Forearm-aligned holds: the wrist-twist fix (2026-11-27)
**Bug:** the owner said "his hand twisted" holding the exam. The page was aimed straight down while the forearm pointed forward, which forced a 90° wrist bend.
**Fix:** aim the prop **along the forearm**, so the wrist stays straight, and choose the pinch edge by pose:
```js
const FOREARM = (a, down = 0) => { const arm = a.arms.R; arm.lower.updateWorldMatrix(true, false); arm.hand.updateWorldMatrix(true, false);
  const d = new V3().setFromMatrixPosition(arm.hand.matrixWorld).sub(new V3().setFromMatrixPosition(arm.lower.matrixWorld)).normalize();
  return d.add(new V3(0, -down, 0)).normalize(); };
// seated / storming out: pinched at the BOTTOM edge, page stands up out of the fist (arm in "present")
const paperUp = hands.hold(stud, "R", add(PROPS.makeExamPaperPinch({ at: "bottom" })), { mode: "pinch", aim: (a) => FOREARM(a) });
// walking: pinched at the TOP edge, hanging from the relaxed hand (no gesture on that arm)
const paper   = hands.hold(stud, "R", add(PROPS.makeExamPaperPinch()), { mode: "pinch", aim: (a) => FOREARM(a, 0.35) });
// swap paperUp -> paper ON A CAMERA CUT (5.3 s), never on screen
```
For a bottom-edge pinch, use a deeper pinch (`depth 0.04` vs 0.016) so the thumb sits on the front of the page.

### Handover with exact contact
Create the giver's hold before the receiver's. The receiver's pinch uses `seat:false` on the same object. Then iterate the receiver's IK target until the pinch lands on the far end:
```js
if (take.on && A_.stud.pose.reach.R?.w > 0.3) for (let pass = 0; pass < 12; pass++) {
  const err = billP.farEnd(new V3()).sub(take.grabPoint(new V3()));
  if (err.length() < 0.003) break;
  hands.restore(); while (saved.length > layered) { const [b, q] = saved.pop(); b.quaternion.copy(q); }
  handFix.add(err.multiplyScalar(pass < 4 ? 1 : 0.7));     // damped after pass 4
  a_reaches(); hands.apply();
}
```
**Chalk on the board** uses the same loop (14 passes): the target is `classBoard.tip(line, k)`, measured with `chalk.tip()`. The writer stands about 0.5 m back (`dist [0.48,0.55,0.55]`), with a pencil grip aimed into the board with a per-line tilt (`aimX [-0.3,0.2,0.2]`, `aimY [0.3,-0.3,-0.3]`), and `lookTarget` on the chalk tip.

### Putting a held sheet down flat (slap on the desk)
Blend the held prop's world transform toward a flat desk pose while the hand comes down. Then hide the held prop and show an identical static desk copy at the same transform:
```js
SLAP.k = clamp((t - 9.72) / (10.04 - 9.72), 0, 1);   // in onStep
const SLAP_Q = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(new V3(-1,0,0), new V3(0,0,1), new V3(0,1,0)));
function slapPaperPose() {          // after hands.apply()
  const ud = paper.obj.userData;
  if (ud.orient !== SLAP_UP) ud.orientHold = ud.orient;
  ud.orient = SLAP.k > 0 ? SLAP_UP : ud.orientHold;   // !! stop the auto-roll toward the camera, or the flat sheet stands up on edge
  if (!paper.on || SLAP.k <= 0) return;
  const e = SLAP.k * SLAP.k * (3 - 2 * SLAP.k);
  paper.obj.position.lerp(DESK_P, e); paper.obj.quaternion.slerp(SLAP_Q, e); paper.obj.updateMatrixWorld(true);
}
at(10.06, () => { paper.on = false; slapPaper.visible = true; });   // same transform, so no pop
```
**Gotcha:** sheet props use `selfOrient(group, pivot, normal, toCamera)`. That rolls the print toward the camera about the sheet's long axis every frame, and also right before drawing whenever the camera moves. A flat sheet gets rolled upright. Override `userData.orient` (a function returning a world direction, or null).

### Real banknote reveal
Hold beside the face with a **fixed world target and fixed directions**. Don't re-solve against a moving camera, which makes the wrist flip each frame:
```js
const REVEAL_CAM = new V3(100.32, 1.62, 1.5), BESIDE_FACE_PT = new V3(100.41, 1.64, -0.74);
// aim: new V3(-0.55, 1, 0.08).normalize(); face: REVEAL_CAM - BESIDE_FACE_PT (flattened); bill scale 1.5
```

## 8. Seated extras that never pop up

The lite `Sitting` clip (8.33 s) **starts with a sit-down from standing**. Looping it makes the whole class stand up and sit down every 8 s. Build a seated-only ping-pong subclip:
```js
function seatedLoop(clip, t0, t1) {   // e.g. seatedLoop(actions.Sitting.getClip(), 1.6, clip.duration - 0.9)
  const sub = THREE.AnimationUtils.subclip(clip, "SitHold", Math.round(t0 * 30), Math.round(t1 * 30), 30);
  const D = sub.duration;
  const tracks = sub.tracks.map((tr) => {
    const n = tr.getValueSize(), T = tr.times, V = tr.values, m = T.length;
    const times = new Float32Array(m * 2 - 1), vals = new Float32Array((m * 2 - 1) * n);
    for (let i = 0; i < m; i++) { times[i] = T[i]; vals.set(V.subarray(i * n, i * n + n), i * n); }
    for (let i = 1; i < m; i++) { const j = m - 1 - i; times[m - 1 + i] = 2 * D - T[j]; vals.set(V.subarray(j * n, j * n + n), (m - 1 + i) * n); }
    return new tr.constructor(tr.name, times, vals);
  });
  return new THREE.AnimationClip("SitHold", 2 * D, tracks);
}
// play each extra at speed 0.8–1.04 with a per-extra time offset; verify max hip height stays at the seated value (0.44)
```
**Varied crowd:** give each extra its own `extraColors(i)`: Skin from SKINS[i], one hair colour across Hair/HairBase/Hair2, Shirt/Shirt2/Dress/Jacket/LightJacket from rotated SHIRTS indices, Pants from PANTS[i]. Rotate models from `EXTRA_MODELS` and vary heights (`1.68 + ((i*7)%5)*0.03`).

## 9. Film timeline (`engine/film.js`)

- Deterministic: fixed `dt = 1/fps` steps. Seeking backwards replays from 0 without drawing.
- `cues: [{ t, run(actors, film) }]`. The story uses a helper `at(t, fn)`.
- `shots: [{ t0, t1, from:[x,y,z,lx,ly,lz,vfov], to:[…], ease:"inout"|"out"|"linear", focus:"actorKey", track:"actorKey", trackWeight, aperture, shake }]`, with handheld drift built in.
- `onStep(t, dt)` runs per step for continuous acting (lip-sync, laugh bounce, writing follow).
- Helpers seen in the stories: `OP(dx,dy,dz, target, fov)` (orbit/offset from a point), `WCAM(line, k, fov)` (writing camera that follows the chalk tip from behind-left), `PROF_HEAD`-style measured head points.

## 10. Lip-sync and captions

```bash
python audio/transcribe.py audio/professor/vo.mp3 audio/professor/words.json     # faster_whisper small.en, int8, word_timestamps
ffmpeg -i vo.mp3 -af "aresample=44100,asetnsamples=n=1470:p=0,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=audio/env.txt" -f null -
# 1470 samples = 1/30 s at 44.1 kHz → parse env.txt into env.json { fps:30, db:[…] }
```
- In `onStep`: `actor.voice = speaking ? loud(t) : 0`, where `loud` maps dB to 0..1 (about −45 dB gives 0, −12 dB gives 1). The speaker is decided by the `LINES` table. Laughs set `goal.laugh` and `voice = max(voice, 0.55*fade)`.
- Captions: `LINES = [[speaker|null, from, to, ["emphasis","words"]], …]`. Words come from `WORDS.filter(w => w.s >= from && w.s < to)` and are chunked into 2–4 word groups with per-word `times`. Pass them to `createOverlay(el, { colors: { Student:"#ff6b6b", … }, labels: { Student:"The student" } })`.

## 11. Rendering

| Tool | Command |
|---|---|
| Server | `node serve.mjs 8123` |
| Stills | `node still.mjs stories/<s>/index.html out.png --w 540 --h 960 --times a,b,c --cols N` (GPU, about 1 s per frame; PNG at device scale, about 1920 px wide per column) |
| Scan | `node scan.mjs <s> 10` runs `__scan(fps)`: hand in head, forearm in torso, overlap < 0.45, camera outside room or inside a body. Also `node scan.mjs <s> 10 "<expr>"` |
| Single render | `FFMPEG=… node render.mjs <s> --gpu --w 1080 --h 1920 [--from s --to s] [--audio a.m4a] [--subs 0] --out renders/x.mp4` |
| Parallel render | `node render-chunks.mjs <s> --cuts 0,13.25,26.85,… --end 103.6 --jobs 4 [--audio mix.m4a] --out renders/x.mp4 [--peekEvery 6] [--only 2,3]` |
| Mix | `node audio/<s>/build-mix.mjs` gives `mix.m4a` (VO + SFX cues from `words.json`) |

- render.mjs drives headless Chrome over CDP (`--gpu` uses ANGLE d3d11 on the RTX). It calls `__seek(t)` per frame and pipes PNGs to `ffmpeg -c:v libx264 -crf 16 -pix_fmt yuv420p`.
- render-chunks spawns one server + Chrome per chunk. **Cut chunks at shot boundaries.** Peek frames land in `renders/<s>-chunks/peek_NN/f_<absolute frame>.png` (t = N/30). `--only` re-renders just some chunks and re-joins.
- Encoded-file QA:
  - `ffmpeg -i x.mp4 -vf "select='not(mod(n\,90))',scale=180:320,tile=12x3" -frames:v 1 sheet.png`
  - `ffmpeg -i x.mp4 -af ebur128=peak=true -f null -`

## 12. Solved bugs (don't repeat)

| Symptom | Cause | Fix |
|---|---|---|
| Pose drifts / explodes over time | mixer doesn't rewrite unchanged bones | layer + restore every frame (§4) |
| Whole class stands up and sits down every 8 s | lite `Sitting` clip starts standing | `seatedLoop` ping-pong subclip (§8) |
| Character crouched in a cutaway holding the old prop | sit/bend/reach layers carried over | reset `a.pose` and props at the cut (§6) |
| Hand twisted holding paper | prop aimed down while the forearm points forward | forearm-aligned aim + edge choice (§7) |
| Flat sheet stands up on its edge | selfOrient rolls the print toward the camera | override `userData.orient` (§7) |
| Bill wrist flips each frame at the reveal | aim/face re-solved against the moving camera | fixed world target + directions |
| Paper passes through the desk | hanging page at desk height near a desk | keep it raised (present) until a cut, swap holds on the cut |
| Chalk out of the pinky side of a fist / like a cigarette | fist grip | `"pencil"` mode + tip correction loop |
| Head pressed into the blackboard | writer stood too close | stance 0.48–0.55 m, head up, camera behind-left |
| Laughing hands crossing / through each other | `belly` on both sides, `point` across | belly on one side + `spread` on the other |
| Hands through the face in horror | `clutch` gesture | `spread` both + lean back |
| Bones read via `__seek` don't match the frame | render-time layers not included | measure from stills |
| Camera through the ceiling | ceiling at y 3.9 | scan.mjs camera check |
| Mirrored door-glass text from inside | single double-sided text plane | separate planes per face, or blank the inside |
| Caption shows `a$` instead of `a$$` | `$$` in a replacement string | function replacer `() => "a$$"` |
| `still.mjs` "PAGE NOT READY" | page arg without `index.html` | pass `stories/<s>/index.html` |
| `__bills` TDZ error | referenced before `const` after adding an `await` | define after `ALL_HOLDS` |
| Two-shot crops people at 9:16 | hfov ≈ 0.53·vfov | fov 45–50+, stage in depth |
| MP4 "won't play" | opened mid-render | render to a new filename |
| Over 0 dBTP after the mix | summed SFX peaks | `volume=-1dB,alimiter=limit=0.79:level=false` |
