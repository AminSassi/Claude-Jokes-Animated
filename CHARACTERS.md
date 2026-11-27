# CHARACTERS: Character Bible

All characters are **Quaternius** low-poly rigged GLBs downloaded from **Poly Pizza**. They live in `studio/characters/models/<id>.glb` (and on the owner's PC at `C:\Users\ma267\threejs-film\characters\models\`). `studio/characters/manifest.json` holds id, pack, bytes, licence, source, animations, bones, meshes and materials. `studio/characters/library.html` is a turntable viewer (serve the folder, then open `/characters/library.html`).

**Licence:** CC0, except the five women marked CC-BY 3.0 (Sci-Fi, Witch, Worker, Suit, Soldier). Credit "Quaternius" in the post if you use them.

## 1. Model facts (read before loading)

- No textures (`images: 0`). All look comes from **named flat-colour materials**, so you recolour by material name: `loadActor({ colors: { Suit: "#1c2a47", Hair: HAIR.grey } })`. A colour key that the model lacks is ignored. Check the material list below.
- Armature node scale 100 with an X rotation; geometry is at about 0.001 scale. **Always normalise by bounding box** (loadActor does this: scale to `spec.height`, feet at y = 0).
- Each material is a separate primitive, so one character is several SkinnedMeshes. Clone with `SkeletonUtils.clone`, never `.clone()`.
- GLTFLoader **strips dots from bone names**: `UpperArm.R` becomes `UpperArmR`.
- **Full rig (62 bones):** Root, Body, Hips, Abdomen, Torso, Chest, Neck, Head, ShoulderL/R, UpperArmL/R, LowerArmL/R, WristL/R, fingers (`Index1..4`, `Middle1..4`, `Ring1..4`, `Pinky1..4`, `Thumb1..3` + side), UpperLeg, LowerLeg, Foot.
  - The **"1" finger bones sit at the wrist, inside the palm**; the knuckles are the "2" bones.
  - Clips (stored as `CharacterArmature|<name>`, prefix stripped by the engine): `Death`, `Gun_Shoot`, `HitRecieve`, `HitRecieve_2`, `Idle`, `Idle_Gun`, `Idle_Gun_Pointing`, `Idle_Gun_Shoot`, `Idle_Neutral`, `Idle_Sword`, `Interact`, `Kick_Left`, `Kick_Right`, `Punch_Left`, `Punch_Right`, `Roll`, `Run`, `Run_Back`, `Run_Left`, `Run_Right`, `Run_Shoot`, `Sword_Slash`, `Walk`, `Wave`.
- **Lite rig (31 bones):** clips are prefixed `Man_` / `Female_` (stripped): `Man_Clapping`, `Man_Death`, `Man_Idle`, `Man_Jump`, `Man_Punch`, `Man_Run`, `Man_RunningJump`, `Man_Sitting`, `Man_Standing`, `Man_SwordSlash`, `Man_Walk`.
  - There are no finger bones, so lite models can't hold props. Use them for seated or background extras.
  - **`Sitting` starts with a sit-down from standing.** Never loop it as-is (see `TECHNICAL_PATTERNS.md` §8).
- The full-rig faces have no mouth. The engine adds a mouth plane (`face: true`, default) for lip-sync and laughs. Pass `face: false` for extras and lite models.
- Palettes in `engine/actor.js`:
  - `HAIR = { black:"#1b1716", brown:"#4a2c1b", chestnut:"#7a4425", blond:"#c79a4b", red:"#a8421f", grey:"#9a9a9c", white:"#e6e3dc" }`
  - `SKIN = { fair:"#f2c9a8", light:"#e3b089", tan:"#c98f63", brown:"#96613f", deep:"#5f3b28" }`

## 2. Library (29 models)

| id | name | rig (bones) | licence | material names (recolour keys) | Poly Pizza source |
|---|---|---|---|---|---|
| `man-adventurer` | Man · Adventurer | full (62) | CC0 1.0 | `Black`, `Grey`, `Brown2`, `Brown`, `Green`, `LightGreen`, `Skin`, `Eyebrows`, `Eye`, `Hair`, `Gold` | [5EGWBMpuXq](https://poly.pizza/m/5EGWBMpuXq) |
| `man-king` | Man · King | full (62) | CC0 1.0 | `Metal`, `DarkBrown`, `Metal_Dark`, `Blue`, `Beige`, `Skin`, `Hair_White`, `Eye`, `Gold` | [I1gTjmuK2m](https://poly.pizza/m/I1gTjmuK2m) |
| `man-farmer` | Man · Farmer | full (62) | CC0 1.0 | `Brown2`, `Brown`, `LightBlue`, `Skin`, `Beige`, `Eyebrows`, `Red`, `Eye` | [7pn3R6hPvE](https://poly.pizza/m/7pn3R6hPvE) |
| `man-hoodie` | Man · Hoodie | full (62) | CC0 1.0 | `White`, `Purple`, `Skin`, `LightBlue`, `Eyebrows`, `Eye`, `Hair` | [gKLBoRsyKe](https://poly.pizza/m/gKLBoRsyKe) |
| `man-beach` | Man · Beach | full (62) | CC0 1.0 | `Skin`, `Red_Dark`, `White`, `LightBrown`, `Eyebrows`, `Eye`, `Hair`, `Earrings` | [DojKLcO34E](https://poly.pizza/m/DojKLcO34E) |
| `man-casual` | Man · Casual | full (62) | CC0 1.0 | `White`, `Red_Dark`, `LightBrown`, `Skin`, `Skin_Darker`, `Eyebrows`, `Eye`, `Hair`, `LightBlue` | [kZ3DmIoGip](https://poly.pizza/m/kZ3DmIoGip) |
| `man-worker` | Man · Worker | full (62) | CC0 1.0 | `Black`, `Grey`, `Brown2`, `Brown`, `Worker_Yellow`, `Worker_Vest`, `LightBrown`, `Skin`, `Eyebrows`, `Eye`, `Moustache` | [Yg2bQZO6Hj](https://poly.pizza/m/Yg2bQZO6Hj) |
| `man-punk` | Man · Punk | full (62) | CC0 1.0 | `Black`, `Skin`, `LightBlue`, `White`, `Red_Dark`, `Earrings`, `Red`, `Eyebrows`, `Eye` | [BTALZymknF](https://poly.pizza/m/BTALZymknF) |
| `man-swat` | Man · SWAT | full (62) | CC0 1.0 | `Swat`, `Swat_Black`, `Skin`, `Visor` | [Btfn3G5Xv4](https://poly.pizza/m/Btfn3G5Xv4) |
| `man-business` | Man · Business | full (62) | CC0 1.0 | `Suit`, `Black`, `White`, `Tie`, `Skin`, `Hair`, `Eyebrows`, `Eye` | [JFrLIKqvCH](https://poly.pizza/m/JFrLIKqvCH) |
| `man-astronaut` | Man · Astronaut | full (62) | CC0 1.0 | `SciFi_Light_Accent`, `SciFi_Light`, `SciFi_MainDark`, `SciFi_Main`, `Grey` | [3hC2i0CTuO](https://poly.pizza/m/3hC2i0CTuO) |
| `woman-sci-fi` | Fi | full (62) | CC-BY 3.0 | `DarkBrown`, `Grey`, `Black`, `LightBlue`, `Skin`, `Metal`, `Blue`, `Hair_Black`, `Brown` | [4pUXv5V8kq](https://poly.pizza/m/4pUXv5V8kq) |
| `woman-witch` | Woman · Witch | full (62) | CC-BY 3.0 | `Purple`, `Skin`, `Gold`, `Brown2`, `Hair_Black`, `Brown` | [QBEOV9ZUT8](https://poly.pizza/m/QBEOV9ZUT8) |
| `woman-worker` | Woman · Worker | full (62) | CC-BY 3.0 | `Skin`, `Worker_Vest`, `Worker_Yellow`, `White`, `Black`, `DarkBrown`, `Brown`, `Brown_02`, `Brown2` | [E8079Ahx7k](https://poly.pizza/m/E8079Ahx7k) |
| `woman-suit` | Woman · Suit | full (62) | CC-BY 3.0 | `Black`, `White`, `Skin`, `Hair_Blond`, `Hair_Brown`, `Brown` | [sOUciDsoVV](https://poly.pizza/m/sOUciDsoVV) |
| `woman-soldier` | Woman · Soldier | full (62) | CC-BY 3.0 | `Black`, `Swat`, `Skin`, `Grey`, `Hair_Brown`, `Brown` | [oAArCNHjFB](https://poly.pizza/m/oAArCNHjFB) |
| `woman-casual` | Woman · Casual | full (62) | CC0 1.0 | `Skin`, `Red`, `Brown`, `LimeGreen`, `Gold` | [nIItLV9nxS](https://poly.pizza/m/nIItLV9nxS) |
| `woman-punk` | Woman · Punk | full (62) | CC0 1.0 | `Skin`, `Pink`, `Black`, `Grey`, `Hair_Brown`, `Brown` | [djXoqejw6w](https://poly.pizza/m/djXoqejw6w) |
| `woman-adventurer` | Woman · Adventurer | full (62) | CC0 1.0 | `LightGreen`, `Skin`, `Green`, `White`, `Brown2`, `Gold`, `Brown_02`, `Hair_Brown`, `Brown` | [ZwF0K7WBmu](https://poly.pizza/m/ZwF0K7WBmu) |
| `woman-hooded-adventurer` | Woman · Hooded Adventurer | full (62) | CC0 1.0 | `Metal`, `Brown2`, `Metal_Dark`, `Black`, `LightBrown`, `DarkBrown`, `Skin`, `Gold`, `White`, `Brown` | [y9KWOVG21R](https://poly.pizza/m/y9KWOVG21R) |
| `woman-casual-2` | Woman · Casual 2 | full (62) | CC0 1.0 | `White`, `Skin`, `Grey`, `Hair_Blond`, `Hair_Brown`, `Brown`, `Orange` | [qJ2gsTUBHL](https://poly.pizza/m/qJ2gsTUBHL) |
| `man-suit-lite` | Man · Suit | lite (31) | CC0 1.0 | `Shirt`, `Pants`, `Eyes`, `Skin`, `Hair`, `Details`, `TieTexture` | [mQnGoME1ez](https://poly.pizza/m/mQnGoME1ez) |
| `man-plain-lite` | Man · Plain | lite (31) | CC0 1.0 | `Shirt`, `Skin`, `Pants`, `Eyes`, `Socks`, `Hair` | [HMnuH5geEG](https://poly.pizza/m/HMnuH5geEG) |
| `man-plain-lite-2` | Man · Plain 2 | lite (31) | CC0 1.0 | `Shirt2`, `Shirt`, `Skin`, `Pants`, `Shoes`, `Socks`, `Hair2`, `Hair`, `Eyes` | [fjHyMd5Wxw](https://poly.pizza/m/fjHyMd5Wxw) |
| `man-long-sleeves-lite` | Man · Long Sleeves | lite (31) | CC0 1.0 | `Shirt`, `Pants`, `Eyes`, `Skin`, `Hair` | [DLptRuewTn](https://poly.pizza/m/DLptRuewTn) |
| `woman-casual-lite` | Woman · Casual | lite (31) | CC0 1.0 | `Shirt`, `Skin`, `Pants`, `Shoes`, `Socks`, `HairBase`, `Hair`, `Eyes` | [jpKRgGDxhk](https://poly.pizza/m/jpKRgGDxhk) |
| `woman-plain-lite` | Woman · Plain | lite (31) | CC0 1.0 | `Shirt`, `LightJacket`, `Pants`, `Shoes`, `Jacket`, `Skin`, `HairBase`, `Hair`, `Eyebrows`, `Eyes` | [AQsd9ngvKU](https://poly.pizza/m/AQsd9ngvKU) |
| `woman-tank-top-lite` | Woman · Tank Top | lite (31) | CC0 1.0 | `Shirt`, `Skin`, `Pants`, `Shoes`, `HairBase`, `Hair`, `Eyes` | [XqzeZGB7iU](https://poly.pizza/m/XqzeZGB7iU) |
| `woman-dress-lite` | Woman · Dress | lite (31) | CC0 1.0 | `Dress`, `Skin`, `Shoes`, `Hair`, `Eyes` | [zMyPlQXBzq](https://poly.pizza/m/zMyPlQXBzq) |

### Casting notes (learned)

| Model | Watch out | Good for |
|---|---|---|
| `man-adventurer` | **Hiking backpack + gear.** Rejected as "smartest student". | Explorers, brutes (Brute in New Hires) |
| `man-punk` | Mohawk, earrings, vest: reads as cocky | Smug young guy (Leader, Law Student / boyfriend) |
| `man-business` | Suit + tie, recolourable | Boss, professor (with `addGlasses` + `addMoustache` + white hair) |
| `man-casual` | Clean, neutral | Nerdy / smart student (+ glasses, chestnut hair), the American |
| `man-swat` | Helmet + visor hides the face | Faceless guards (recoloured as royal guards) |
| `man-king` | Crown, cape | King |
| `woman-casual` | Recolour `Red` (hair) / `LimeGreen` (dress) | Bride, wife |
| `woman-dress-lite` | Lite rig, so no fingers | Princess standing idle, seated extras |
| lite models | No fingers, Sitting clip starts standing | Seated classroom/office extras with `seatedLoop` |

## 3. Casts by episode (exact specs)

### Episode 1: "The New Hires" (`studio/stories/new-hires/index.html`)
```js
boss:    { model: "man-business", name: "Boss", height: 1.8, colors: { Suit: "#1c2a47", Tie: "#a8322d", Hair: HAIR.grey, Eyebrows: "#6d6d70" } },
leader:  { model: "man-punk", name: "Leader", height: 1.86 },          // cannibal leader (moustache hides the added mouth on man-adventurer, so punk was used)
brute:   { model: "man-adventurer", name: "Brute", height: 1.92 },
rocker:  { model: "woman-punk", name: "Rocker", height: 1.68 },
farmer:  { model: "man-farmer", name: "Farmer", height: 1.8 },
culprit: { model: "man-beach", name: "Culprit", height: 1.72 },       // the one who ate the janitor (timid hand raise)
janitor: { model: "man-worker", name: "Janitor", height: 1.74 }
```
- Personalities: the Boss is a cheerful, oblivious corporate type. The Leader is a calm, exasperated manager-of-cannibals. The Culprit is sheepish.
- VO voices: narrator plus boss and cannibal_leader (ElevenLabs).

### Episode 2: "The King's Fruit Test" ("tunjoke #1", `studio/stories/king-fruit/index.html`)
```js
king:     { model: "man-king", name: "King", height: 1.78, colors: { Blue: "#5b1a6e", Hair_White: HAIR.white } },
princess: { model: "woman-dress-lite", name: "Princess", height: 1.62, clip: "Idle", face: false, colors: { Dress: "#e58fb5", Hair: HAIR.blond } },
guardL:   { model: "man-swat", name: "GuardL", height: 1.98, colors: { Swat: "#5a616b", Swat_Black: "#7a1820", Visor: "#1e2228" } },
guardR:   { model: "man-swat", name: "GuardR", height: 1.98, colors: { Swat: "#5a616b", Swat_Black: "#7a1820", Visor: "#1e2228" } },
american: { model: "man-casual", name: "American", height: 1.8, colors: { LightBrown: "#c1272d", White: "#f2f2f2", LightBlue: "#2f4f86" } },
irishman: { model: "man-hoodie", name: "Irishman", height: 1.76, colors: { Purple: "#1f8a43", Hair: HAIR.red, Eyebrows: "#8a3a18" } },
canadian: { model: "man-farmer", name: "Canadian", height: 1.84, colors: { Red: "#b3262c", LightBlue: "#3a3f47" } }
```
- Voices: narrator (deadpan storyteller), king (deep, bored), American (loud, panicking), Irishman (Irish accent, `[laughing uncontrollably]`, `[wheezing]`), Canadian (soft, polite, `[nervous]`).
- Props: spears (guards), a bunch of bananas, a bag of grapes, a covered crate revealed as pineapples.

### Episode 3: "The Law Student and the Professor" (`studio/stories/professor/index.html`)
```js
prof:  { model: "man-business", name: "Prof", height: 1.7, colors: { Suit: "#6b4c35", Tie: "#7a1f2b", Hair: HAIR.white, Eyebrows: "#d9d6cf", White: "#f1ede2" } },
       // + PROPS.addGlasses(prof), PROPS.addMoustache(prof): an 80-year-old in a brown tweed suit
stud:  { model: "man-punk", name: "Stud", height: 1.8, colors: { Red: "#c9302c", Red_Dark: "#8c1d1d" } },   // law student AND the wife's boyfriend
smart: { model: "man-casual", name: "Smart", height: 1.74, colors: { Red_Dark: "#2d3f6b", LightBlue: "#e9e3d2", LightBrown: "#4a4f5a", Hair: HAIR.chestnut } },  // + glasses
bride: { model: "woman-casual", name: "Bride", height: 1.66, colors: { Red: HAIR.chestnut, LimeGreen: "#f6f2ea", Brown: "#2a1a12" } },  // wedding cutaway
wife:  { model: "woman-casual", name: "Wife", height: 1.66, colors: { Red: HAIR.blond, LimeGreen: "#e0407e", Brown: "#2a1a12" } }      // house cutaway
// 14 seated extras x0..x13 (lite models incl. woman-dress-lite), each with extraColors(i) and seatedLoop, heights 1.68 + ((i*7)%5)*0.03
```
- Personalities and voices:
  - **Student:** young, cocky, smug, `[angry]` then `[smug]`.
  - **Professor:** old (80), raspy, grumpy, laughs then gasps.
  - **Smart student:** upbeat, nerdy, `[cheerful]`, `[trying not to laugh]`.
  - **Narrator:** warm storyteller.
- Caption colours: Student `#ff6b6b`, Professor `#ffd23f`, Smart `#5cc8ff`, narration `#ffffff`. Labels: "The student", "The professor", "Smartest student".

## 4. Face and costume add-ons (`engine/props.js`)

- `addGlasses(actor, { color, round = true, lensTint = "#cfe3ff" })` attaches to the head bone. Check profile shots: lenses can poke past the face outline.
- `addMoustache(actor, color = "#e4e0d8")`
- `addBowtie(actor, color = "#7a1d2a", { bone })`

## 5. Pending / ideas for recurring characters

- A recurring nemesis character drives repeat views (see the @nuri.sse "Dale" analysis in `STORY_FORMULAS.md`). Avoid copying that account's casting pattern of always making the villain the Black character.
- Caveman cast for "How Blocking Your Ex Was Invented" (script ready, not produced): You, Her, Grug (huge, tree-trunk club, carries a mammoth).
