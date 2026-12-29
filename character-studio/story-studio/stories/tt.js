import * as X from "/engine/sets.js";
export default { cast: { mm: { base: "man", face: 0 }, nn: { base: "man", face: 4 } }, sets: { l: () => X.living() }, shots: [
 [0, { set: "l", cam: { on: "mm", f: .5, az: 16 }, mm: { at: [0, .6], do: "Stand" } }],
 [1, { cam: { on: "mm", f: .5, az: 16 }, mm: { at: [0, .6], do: "Stand", still: 1 } }],
 [2, { cam: { on: "mm", f: .5, az: 16 }, mm: { at: [0, .6], do: "Stand", eye: [2, 1.2, 1.5] } }],
 [3, { cam: { on: "mm", f: .5, az: 16 }, mm: { at: [0, .6], do: "Stand", bend: { head: [0, 40, 0] } } }],
 [4, { cam: { on: "nn", f: .5, az: 16 }, nn: { at: [0, .6], do: "Stand", eye: [2, 1.2, 1.5] } }],
 [5, { cam: { on: "nn", f: .5, az: 16 }, nn: { at: [0, .6], do: "Stand", act: [["slowTurn", 0, 0, { yaw: 50 }]] } }]] };
