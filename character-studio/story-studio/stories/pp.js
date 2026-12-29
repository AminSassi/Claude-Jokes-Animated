import * as X from "/engine/sets.js";
export default { cast: { ann: { base: "woman", face: 3, top: "Blouse", shirt: "#e9e2d2", bottom: "Wide", pants: "#e9e2d2" }, mum: { base: "oldwoman", top: "Blouse", shirt: "#4a4650" } }, sets: { l: () => X.living() }, shots: [
 [0, { set: "l", cam: { on: "ann", f: .5, az: 14 }, ann: { at: [0, .6], do: "Stand", still: 1, mood: "calm" } }],
 [1, { cam: { on: "mum", f: .5, az: 10 }, mum: { at: [0, .6], do: "Stand", still: 1, mood: "calm" } }],
 [2, { cam: { on: "ann", f: 2, az: 14 }, ann: { at: [0, .6], do: "Stand", still: 1, mood: "calm" } }]] };
