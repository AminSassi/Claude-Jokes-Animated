// Proof scene: the four approved people, words on the lips, real seats, real grips, comedy moves
import * as X from "/engine/sets.js"; import * as F from "/engine/film.js"; const { rbox, cyl, lathe, mat, grp } = F;
export default {
  cast: { you: { base: "man", shirt: "#4c86b8", top: "Shirt", bottom: "Jeans", pants: "#39465c", shoes: "Sneakers" }, wife: { base: "woman", shirt: "#c9573f", top: "Knit", bottom: "Jeans", pants: "#2c3a57", shoes: "Flats" }, mom: { base: "oldwoman" }, dad: { base: "oldman" } },
  sets: { liv: () => X.living({ noArm: true }).then(g => { g.userData.ct.visible = false; return g; }) },
  init: async f => { f.tmp("test", grp(rbox(.018, .135, .009, mat("#f7f8fa", .35), [0, .0675, 0], null, .004), rbox(.0186, .034, .0094, mat("#e58fb0", .4), [0, .017, 0], null, .004), rbox(.008, .02, .001, mat("#c7d6ea", .3), [0, .085, .0047], null, .0004))); f.tmp("mug", grp(lathe([[0, 0], [.034, 0], [.037, .01], [.037, .092], [.033, .092], [.032, .012], [0, .012]], mat("#3f7f78", .35)))); },
  shots: [
    ["0", { set: "liv", tod: "day", cam: { on: "wife", f: 1.45, az: 14, x: -.04, y: .06 }, wife: { at: [-.3, 1.0], face: 10, do: "Stand", say: 1, loud: 1.1, mood: "shock", act: [["show", 0, 0, { hand: "R", x: -.02 }]], hold: { R: { obj: "test" } } } }],
    ["1", { cam: { see: ["mom:knee"], az: 24, el: 4 }, mom: { sit: { on: "sofa", x: -.33 }, do: "Sit", mood: "dead", act: [["slowTurn", .15, 0, { yaw: 34 }]] } }],
    ["2", { cam: { on: "you", f: 2.0, az: -12, y: -.12 }, you: { at: [.3, 1.0], face: -8, do: "Stand", say: 1, act: "shrug" } }],
    ["3", { cam: { see: ["mom:knee", "dad:knee"], az: 4, el: 4 }, mom: { sit: { on: "sofa", x: -.33 }, do: "Sit", say: 1, mood: "smug" }, dad: { sit: { on: "sofa", x: .33 }, do: "Sit", act: [["facepalm", .5]] } }],
    ["4", { cam: { on: "dad", f: 1.5, az: 6, x: -.06 }, dad: { at: [.2, .8], do: "Cup", use: { Cup: "mug" }, mood: ["calm", "suspicious", .8] } }],
    ["5", { cam: { see: ["you:waist", "wife:waist"], az: 0 }, you: { at: [.42, .2], face: -10, do: "Stand", say: 1, act: "hips" }, wife: { at: [-.42, .2], face: 14, do: "Stand", act: "gasp" } }]
  ] };
