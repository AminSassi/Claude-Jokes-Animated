# APIS_AND_ASSETS: Asset and API Registry

Everything here was used and verified in production between 2026-11-16 and 2026-11-27. None of these sources needs an API key unless noted.

---

## 1. 3D characters and models

### Poly Pizza (primary source for rigged characters)
- Site: https://poly.pizza. Quaternius's page: https://poly.pizza/u/Quaternius
- Model page: `https://poly.pizza/m/<PublicID>` (for example https://poly.pizza/m/5EGWBMpuXq = Man Adventurer, https://poly.pizza/m/I1gTjmuK2m = King)
- **Direct file:** `https://static.poly.pizza/<S3ID>.glb`. Also `.glb.br` (brotli) and `.jpg` (thumbnail). Example: `https://static.poly.pizza/bbe369ee-a686-42c7-adad-14356f5f2f15.glb`
- **How to get S3 IDs without an API key:** fetch `https://poly.pizza/u/<user>` with a browser User-Agent, replace `\u002F` with `/`, find `"Name":"<Bundle Name>"`, then search backwards to `{"Models":[` and regex `"PublicID":"([^"]+)","S3ID":"([^"]+)"`. Licence is in the model page as `"Licence":"..."`.
- Working script: [`studio/tools/polypizza-fetch.mjs`](studio/tools/polypizza-fetch.mjs). Run `node polypizza-fetch.mjs characters Quaternius "Ultimate Modular Men Pack"`.
- Bundles used: **Ultimate Modular Men Pack**, **Ultimate Modular Women Pack** (full rig), **Animated Men Pack**, **Animated Women Pack** (lite rig).
- Licences: mostly CC0. Some Women-pack models are CC-BY 3.0, so read `"Licence"` per model.

### Quaternius (original author)
- https://quaternius.com/ and packs at `https://quaternius.com/packs/<pack>.html` (for example https://quaternius.com/packs/universalbasecharacters.html)
- itch.io: https://quaternius.itch.io/universal-base-characters, https://quaternius.itch.io/universal-animation-library
- Its Google Drive download links fail anonymously with **"Quota exceeded"**. Use Poly Pizza instead.

### Reference model
- three.js IK example "Kira": https://threejs.org/examples/#webgl_animation_skinning_ik, model `https://threejs.org/examples/models/gltf/kira.glb`. This is the owner's quality reference ("make details like the women i sent"): modelled low-poly, not primitive.

## 2. Real-world images (textures)

### Wikimedia Commons API (no key)
- Search files: `https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch=<terms>&srnamespace=6&srlimit=15&format=json`
- File URLs + licence metadata:
  `https://commons.wikimedia.org/w/api.php?action=query&titles=File:US20-front.jpg|File:US20-back.jpg&prop=imageinfo&iiprop=url|extmetadata&iiurlwidth=2048&format=json`
  (`extmetadata.LicenseShortName`, `Artist`, `Attribution`; `iiurlwidth` gives a resized `thumburl`)
- Send a generic User-Agent. Don't put personal info in requests.

**Verified assets:**

| Asset | URL | Licence | Used as |
|---|---|---|---|
| US $20 front | https://commons.wikimedia.org/wiki/File:US20-front.jpg (2048px: `https://upload.wikimedia.org/wikipedia/commons/thumb/b/bf/US20-front.jpg/2048px-US20-front.jpg`) | Public domain | `engine/tex-us20-front.jpg` (1024 px), bill front |
| US $20 back | https://commons.wikimedia.org/wiki/File:US20-back.jpg (`.../thumb/8/88/US20-back.jpg/2048px-US20-back.jpg`) | Public domain | `engine/tex-us20-back.jpg`, bill back |

Loading in the page: `await PROPS.loadBillPhotos()` before building props. The bill tint is `#f2f2f2` when photos are loaded, so the photo isn't darkened.

## 3. Sound effects

### Freesound (CC0 preferred)
- Pages: `https://freesound.org/people/<user>/sounds/<id>`
- HQ preview MP3 direct link: `https://cdn.freesound.org/previews/<floor(id/1000)>/<id>_<userId>-hq.mp3` (for example `https://cdn.freesound.org/previews/446/446631_9134393-hq.mp3`)
- Find candidates with the **Openverse audio API** (no key) via `scripts/fetch_openverse_audio.py` in the motion KB (https://github.com/AminSassi/after-effects-motion-workflows/blob/main/scripts/fetch_openverse_audio.py; see `docs/22-real-sfx-earshot-openverse-pipeline.md`), filtered to `license=cc0`.

### Wikimedia Commons audio
- Same API as images, using `srsearch=audience%20laughter`.
- **Comedy-show laugh (used):** https://commons.wikimedia.org/wiki/File:72844_lonemonk_approx-800-laughter-and-clapter-1.wav, direct `https://upload.wikimedia.org/wikipedia/commons/e/e5/72844_lonemonk_approx-800-laughter-and-clapter-1.wav`. **CC BY 3.0, credit:** `"approx-800-laughter-and-clapter-1" by lonemonk, CC BY 3.0` (originally on Freesound).
- Alternative laugh without clapping: `https://upload.wikimedia.org/wikipedia/commons/1/15/72842_lonemonk_approx-800-laugh-1.wav` (CC BY 3.0).

### Verified SFX catalogue (professor episode; all CC0 unless noted)

| file | title | author | source |
|---|---|---|---|
| paper_grab.mp3 | Grab Paper | Nicolas4677 | https://freesound.org/people/Nicolas4677/sounds/446631 |
| paper_grab2.mp3 | Paper_Grab_2.wav | Harrisando | https://freesound.org/people/Harrisando/sounds/496468 |
| chair_scrape.mp3 | Wooden Chair Scrape | Duisterwho | https://freesound.org/people/Duisterwho/sounds/642618 |
| steps_tile.mp3 | Footsteps, Tile, Male Tennis Shoes, Medium Pace | SpliceSound | https://freesound.org/people/SpliceSound/sounds/170500 |
| door_slam_open.mp3 | Bathroom door slam open with handle | tlcolbe | https://freesound.org/people/tlcolbe/sounds/406628 |
| palm_table.mp3 | hand on table - bd05 | lobottoming | https://freesound.org/people/lobottoming/sounds/567625 |
| table_hit.mp3 | Hitting Table | HogantheLogan | https://freesound.org/people/HogantheLogan/sounds/466782 |
| chalk_1/2/3.mp3 | Writing on black board 3 / – / 1 | ta8keiteasy | https://freesound.org/people/ta8keiteasy/sounds/231452, …/231453, …/231454 |
| clock_tick.mp3 | Clock ticking | olver | https://freesound.org/people/olver/sounds/130388 |
| whoosh_soft.mp3 | Little Whoosh 3 | ch_ase | https://freesound.org/people/ch_ase/sounds/423798 |
| wallet_open.mp3 | Opening a wallet | freemaster2 | https://freesound.org/people/freemaster2/sounds/487210 |
| paper_money.mp3 | paper money sound | florianreichelt | https://freesound.org/people/florianreichelt/sounds/447458 |
| door_close.mp3 | Door - Close 03 | JarredGibb | https://freesound.org/people/JarredGibb/sounds/219495 |
| door_open_creak.mp3 | Door Opening Creaking | dleverett | https://freesound.org/people/dleverett/sounds/710510 |
| book_down.mp3 | Colocando Libro sobre la mesa-2 | Mortaguado | https://freesound.org/people/Mortaguado/sounds/485502 |
| church_bell.mp3 | Church Bell 2 | NachtmahrTV | https://freesound.org/people/NachtmahrTV/sounds/556703 |
| wedding_bells.mp3 | wedding bells | mattew | https://freesound.org/people/mattew/sounds/40847 (**CC BY 4.0**) |
| cork_pop.mp3 | Champagne Cork | KenRT | https://freesound.org/people/KenRT/sounds/392624 |
| paper_rustle.mp3 | Paper Rustle | BenjaminNelan | https://freesound.org/people/BenjaminNelan/sounds/353125 |
| crickets.mp3 | crickets | FreethinkerAnon | https://freesound.org/people/FreethinkerAnon/sounds/129678 |
| door_open_close.mp3 | klapprige_tuer_auf_zu_1 | eardrop | https://freesound.org/people/eardrop/sounds/191776 |
| record_scratch.mp3 | Record Scratch #4 | musicvision31 | https://freesound.org/people/musicvision31/sounds/431777 |
| sting_dun.mp3 | Dun-dun-duuuuun | notKlaatu | https://freesound.org/people/notKlaatu/sounds/668130 |
| rimshot.mp3 | Snare Joke Effect | Terry93D | https://freesound.org/people/Terry93D/sounds/333992 |
| body_fall.mp3 | Body falling on the ground 1 | ihitokage | https://freesound.org/people/ihitokage/sounds/395331 |
| audience_laugh.wav | approx 800 laughter and clapter 1 | lonemonk | Commons (**CC BY 3.0**) |

The full JSON with licence URLs is in `studio/audio/professor/sfx/licences.json`.

**Procedural SFX (King episode):** ffmpeg `aevalsrc` synthesis, used when no real file was needed (see `studio/audio/kingjoke/build-mix.mjs`):
- pop: `aevalsrc=exprs='0.9*sin(2*PI*(900-650*t/0.14)*t)*exp(-t*28)':d=0.18:s=44100`
- cricket: `aevalsrc=exprs='0.16*sin(2*PI*4400*t)*(0.5+0.5*sin(2*PI*28*t))*lt(mod(t\,0.55)\,0.16)':d=1.7:s=44100`

## 4. Voice-over

- **ElevenLabs v3**, multi-speaker tagged dialogue (the owner generates it). Format: `<narrator>…</narrator><boss>…</boss>`, with v3 audio tags in square brackets: `[laughing]`, `[angry]`, `[smug]`, `[pause]`, `[sighs]`, `[shocked gasp]`, `[wheezing]`, `[nervous]`, `[trying not to laugh]`, `[chuckles]`. See `STORY_FORMULAS.md` §1.
- Example output file name: `ElevenLabs_2026-11-17T20_10_01_Brock - Alpha Ego Influencer_pvc_s50_sim75_v4.mp3` (King narrator voice "Brock - Alpha Ego Influencer").
- **Word timestamps:** `faster_whisper` `small.en`, CPU int8, `word_timestamps=True`, via `studio/audio/transcribe.py`. Run `python transcribe.py vo.mp3 words.json`, which outputs `[{w, s, e}]`.

## 5. Code libraries and CDNs

- **three.js 0.186** import map:
  ```html
  <script type="importmap">{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.186.0/examples/jsm/" } }</script>
  ```
  Addons used: `loaders/GLTFLoader.js`, `utils/SkeletonUtils.js`, `environments/RoomEnvironment.js`, `postprocessing/{EffectComposer,RenderPass,GTAOPass,BokehPass,UnrealBloomPass,ShaderPass,OutputPass}.js`.
- **threejs-skills** (Claude skills, installed at `~/.claude/skills/threejs-*`): https://github.com/cloudai-x/threejs-skills
- Animation references the owner pointed to: https://threejsresources.com/category/animation and https://threejsresources.com/best/animation
- **graphify** (knowledge graph of the codebase; the owner wants it in every session): https://github.com/Graphify-Labs/graphify (pipx package `graphifyy`)
- ffmpeg 9.0.2 (local, not on PATH): `C:\Users\ma267\tools\ffmpeg\bin\ffmpeg.exe` and `ffprobe.exe`

## 6. Procedural sets and props already built (reuse them)

| Module | Contents / API |
|---|---|
| `engine/sets/office.js` `buildOffice(stage)` | Open-plan office; `setMood("day1"|"week4")`; `seats` for seated extras |
| `engine/sets/throne.js` `buildThrone(stage)` | Throne room with fog `#2a1f1a`; returns `{ setDoor(open), setFrontDoor, revealCrate, crate, handBananas, handGrapes, bowl, bowlBananas, bowlGrapes, tick, throneSeat:[0,-6.4] }` |
| `engine/sets/campus.js` `buildCampus(stage)` | Professor's office, corridor (red/cream checker), exam hall, **classroom** (blackboard `classBoard {write(i,k), erase(), tip(i,k,out)}` with 3 lines at y 1.78/1.50/1.22, chalk tray, teacher desk top y 0.76, 15 seats). Also `focus("office"|"corridor"|"exam")`, `setDaylight(k)`, `setClock(h)`, `setDoor(open)`, `solids` (collision boxes), `spots` |
| `engine/sets/cutaways.js` `buildCutaways(stage)` | Wedding arch scene and house porch with red door (porch y = 0.45), at far-away world offsets (x ≈ 100) |
| `engine/props.js` | `makeExamPaper()` (flat on desk), `makeExamPaperHeld()`, `makeExamPaperPinch({at:"top"|"bottom"})`, `loadBillPhotos()`, `makeBill()`, `makeWallet()`, `makeChalk()`, `makeBouquet()`, `makeCane()`, `makeBooks()`, `addGlasses()`, `addMoustache()`, `addBowtie()` |
| `engine/hands.js` | `makeBanana()`, plus all grips (see TECHNICAL_PATTERNS §7) |
