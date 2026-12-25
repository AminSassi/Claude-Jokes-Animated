import * as X from "/engine/sets.js";
const K = ["man", "woman", "oldwoman", "oldman"];
export default { raw: true, cast: Object.fromEntries(K.map(k => [k, { base: k }])), sets: { hall: () => X.hallway({ w: 9 }) }, shots: ["Sit", "SitTalk"].map((c, i) => [i * 2, { set: "hall", cam: { p: [0, 1.4, 4.4], t: [0, 1, 0], fov: 62 }, ...Object.fromEntries(K.map((k, j) => [k, { at: [-3 + j * 2, 0], do: c, still: true }])) }]) };
