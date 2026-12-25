import * as X from "/engine/sets.js"; import { ACTS } from "/engine/act.js";
const P = { son: { base: "man" }, wife: { base: "woman" }, gran: { base: "oldwoman" }, gramps: { base: "oldman" } }, K = Object.keys(P), at = [-1.8, -.6, .6, 1.8];
export default { raw: true, cast: P, sets: { hall: () => X.hallway({ w: 7 }) }, shots: Object.keys(ACTS).map((n, i) => [i * 2, { set: "hall", cam: { p: [0, 1.4, 4.4], t: [0, 1.2, 0], fov: 62 }, ...Object.fromEntries(K.map((k, j) => [k, { at: [at[j], 0], do: "Stand", act: n }])) }]) };
