import * as X from "/engine/sets.js";
export default {
  cast: { you: { base: "man" }, wife: { base: "woman" }, mother: { base: "oldwoman" }, grandpa: { base: "oldman" } },
  sets: { a: () => X.living() },
  shots: [
    ["0", { set: "a", tod: "day", cam: { on: "wife", f: "ms", az: 12 }, wife: { at: [0, .6], do: "Stand", say: 1 } }],   // She says, oh my God. Who is this?
    ["1", { cam: { on: "mother", f: "ms", az: -12 }, mother: { at: [0, .6], do: "Stand" } }],   // Your mother goes very quiet.
    ["2", { cam: { see: ["you:waist", "wife:waist"], az: 0 }, you: { at: [-.42, .6], face: 25, do: "Stand", say: 1 }, wife: { at: [.42, .6], face: -25, do: "Stand" } }],   // You say, must be the weather.
    ["3", { cam: { on: "wife", f: "ms", az: -12 }, wife: { at: [0, .6], do: "Stand", say: 1 } }],   // And she says, eleven years, we were married.
    ["4", { cam: { on: "grandpa", f: "ms", az: 12 }, grandpa: { at: [0, .6], do: "Stand" } }],   // One problem. Everybody hated grandpa.
    ["5", { cam: { see: ["you:waist", "wife:waist"], az: 0 }, you: { at: [-.42, .6], face: 25, do: "Stand", say: 1 }, wife: { at: [.42, .6], face: -25, do: "Stand" } }],   // And he says, nobody move.
  ] };
