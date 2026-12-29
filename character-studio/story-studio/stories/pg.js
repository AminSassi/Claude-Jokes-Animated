import * as X from "/engine/sets.js";
export default { cast: { mm: { base: "man", face: 0 } }, sets: { l: () => X.living() }, shots: [[0, { set: "l", cam: { on: "mm", f: .5, az: 16 }, mm: { at: [0, .6], do: "Stand" } }]] };
