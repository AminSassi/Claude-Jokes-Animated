// Different people from one base head: each face is a set of measures, applied as one smooth push so skin, eyes, lashes, brows, teeth and hair stay together.
// Lengths in millimetres, widths as a share (0.06 = 6 % wider). Works on the rest pose, in the model's own axes (y up, z to the front).
const ss = (x, a, b) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); }, g = (x, y, z, sx, sy, sz) => Math.exp(-((x / sx) ** 2 + (y / sy) ** 2 + (z / sz) ** 2));
export const ZERO = { head: 0, long: 0, jaw: 0, chin: 0, chinD: 0, cheek: 0, bone: 0, temple: 0, noseW: 0, noseL: 0, noseP: 0, hump: 0, eyeX: 0, eyeY: 0, eyeS: 0, tilt: 0, browY: 0, browT: 0, browK: 0, mouthW: 0, lips: 0, ear: 0, ridge: 0 };
export function mover(f, L) {   // L: ex, ey, ez = left eye centre, my = height of the mouth line
  const F = { ...ZERO, ...f }, m = .001, ti = F.tilt * Math.PI / 180, ny = L.ey - .043, off = [0, 0, 0];
  const at = (x, y, z, o, hair) => {
    const s = x < 0 ? -1 : 1, a = Math.abs(x); let X = 0, Y = 0, Z = 0; const up = ss(y + Math.max(0, z - .07) * .8, 1.475, 1.525);
    if (!up) { o[0] = o[1] = o[2] = 0; return o; }
    const e = Math.hypot(a - L.ex, y - L.ey, z - L.ez), w = 1 - ss(e, .0195, .038), q = 1 - w;   // the eye region moves as one piece
    // whole head and lower face
    X += a * F.head * up; const low = 1 - ss(y, L.my + .016, L.ey - .020); Y -= F.long * m * low * ss(z, -.03, .05);
    X += a * F.jaw * (1 - ss(y, L.my - .012, L.ey - .025)) * ss(a, .012, .05) * ss(z, -.05, .02); { const c = g(a, y - (L.my - .042), z - .125, .024, .018, .04); Z += F.chin * m * c; Y -= F.chinD * m * c; }
    X += F.cheek * m * g(a - .052, y - (L.ey - .062), z - .092, .02, .022, .034); { const c = g(a - .056, y - (L.ey - .030), z - .098, .017, .014, .03); X += F.bone * m * c * .8; Z += F.bone * m * c * .6; } X += F.temple * m * g(a - .066, y - (L.ey + .03), z - .078, .018, .024, .03);
    // nose
    { const c = g(0, y - ny, z - .158, 1, .019, .03) * (1 - ss(a, .019, .030)); X += a * F.noseW * c * 1.15; Y -= F.noseL * m * g(a, y - ny, z - .165, .017, .017, .026); Z += F.noseP * m * g(a, y - (ny + .004), z - .168, .014, .018, .024); Z += F.hump * m * g(a, y - (L.ey - .014), z - .15, .009, .012, .03); }
    // brow ridge, lips, ears
    Z += F.ridge * m * g(a - .024, y - (L.ey + .018), z - .135, .026, .008, .03) * q; { const c = g(a, y - L.my, z - .142, .030, .014, .03); X += a * F.mouthW * g(0, y - L.my, z - .135, 1, .016, .035) * (1 - ss(a, .030, .050)); Y += (y - L.my) * F.lips * c * 1.2; Z += F.lips * 4 * m * c * (1 - ss(a, .018, .032)); }
    { const c = hair ? 0 : ss(a, .073, .083) * (1 - ss(Math.hypot((y - 1.625) / .046, (z - .004) / .046), .8, 1.2)); X += (a - .068) * F.ear * 2 * c; Y += (y - 1.628) * F.ear * c; Z += (z - .012) * F.ear * c; }
    const dx = a - L.ex, dy = y - L.ey, dz = z - L.ez, bx = L.ex * F.head; X = X * q + w * (bx + F.eyeX * m + dx * F.eyeS - dy * Math.sin(ti)); Y = Y * q + w * (F.eyeY * m + dy * F.eyeS + dx * Math.sin(ti)); Z = Z * q + w * dz * F.eyeS;
    o[0] = X * s * up; o[1] = Y * up; o[2] = Z * up; return o; };
  const brow = (x, y, z, o) => { at(x, y, z, o); const a = Math.abs(x), t = (a - .012) / .044, mid = L.ey + .0175 + .003 * Math.sin(Math.min(1, t / .68) * Math.PI / 2) - .006 * Math.max(0, (t - .68) / .32); o[1] += (F.browY + F.browT * (t - .4)) * m + (y - mid) * F.browK; return o; };
  const mouth = at(0, L.my, .146, [0, 0, 0]).slice(); return { at, brow, mouth };
}
// hair: full | buzz | bald | back (a high hairline) for men; full | bob for women. beard: 0..1
export const FACES = {
  man: [{},
    { long: 5, jaw: -.09, noseL: 5, noseP: 4, hump: 2.5, cheek: -4, bone: 2, eyeX: -1.4, browY: 1, mouthW: -.08, lips: -.25, ear: .10, hair: "buzz" },
    { head: .05, long: -4, jaw: .13, chinD: -2, cheek: 7, noseW: .28, noseL: -2, eyeX: 1.4, eyeS: -.03, browK: .3, browT: -2, mouthW: .08, lips: .15, beard: .9 },
    { long: 3, jaw: .07, chin: 5, chinD: 4, bone: 3, ridge: 4, noseP: 1, noseW: -.10, browY: -1.6, browK: .35, tilt: -3, lips: -.15, hair: "bald" },
    { head: -.035, jaw: -.05, chin: -4, cheek: -2, noseL: -3, noseW: -.12, eyeS: .045, eyeX: .8, browY: 2.4, browK: -.35, lips: .22, mouthW: -.10, ear: .20 },
    { head: .02, long: 6, jaw: .03, chinD: 3, noseL: 7, noseW: .20, noseP: 2, cheek: 2, tilt: -5, browT: -3, browK: .5, ear: .2, lips: -.2, hair: "back" },
    { long: -3, jaw: .08, chin: 2, cheek: 3, noseW: .34, noseP: -2, noseL: -1, lips: .45, mouthW: .12, eyeX: 2, tilt: 2, browT: 1, hair: "buzz", beard: .7 },
    { head: -.02, long: 7, jaw: -.04, chin: 3, chinD: 3, bone: 4, temple: -4, cheek: -6, hump: 4, noseP: 5, noseW: -.05, ridge: 2, eyeX: -2, browT: 2, lips: -.1, hair: "back", beard: .55 },
    { head: .06, long: 1, jaw: .16, chinD: 1, cheek: 9, bone: -2, noseW: .16, noseL: 1, eyeS: -.045, browY: .8, browK: -.2, lips: -.1, ear: -.1, hair: "bald", beard: 1 },
    { long: -5, jaw: -.06, chin: -1, chinD: -2, cheek: 3, noseL: -5, noseP: -1, noseW: .05, eyeS: .05, tilt: 4, browY: 2, mouthW: .04, lips: .3, ear: .12 },
    { jaw: .10, chin: 4, bone: 5, temple: -3, ridge: 5, noseW: .10, hump: 3, noseP: 3, eyeX: -.6, tilt: 2, browY: -2, browK: .6, mouthW: .05, beard: .5 },
    { head: -.03, long: 4, jaw: -.11, chinD: 5, noseW: -.16, noseL: 2, noseP: 1, cheek: -1, eyeX: 1.8, tilt: 5, browT: 3, browK: -.4, lips: .05, mouthW: -.12, hair: "back" },
    { head: .03, long: -2, jaw: .05, chin: -3, cheek: 6, noseW: .22, noseL: 4, noseP: 3, eyeX: -1, tilt: -4, browT: -1, lips: .1, ear: .22, hair: "bald" },
    { long: 2, jaw: .12, chin: 1, chinD: 5, cheek: -3, bone: 3, noseP: -1, noseW: -.05, hump: -2, eyeS: -.02, browY: -1, browT: 3, lips: -.3, mouthW: .14, hair: "buzz" },
    { head: .01, long: -6, jaw: .02, chin: 3, noseL: -4, noseW: .12, hump: -2, bone: 5, eyeX: 2.2, tilt: 6, browY: 1, browK: -.25, lips: .2, beard: .3 },
    { head: -.04, long: 8, jaw: .02, chinD: 1, cheek: -5, temple: -3, noseL: 3, noseW: .02, ridge: 3, eyeS: .02, tilt: -6, browT: -4, lips: -.2, ear: .15, hair: "back", beard: 1 }],
  woman: [{},
    { long: 7, jaw: -.10, noseL: 6, noseP: 5, hump: 3, cheek: -6, bone: 4, eyeX: -1.8, browY: 1.5, browT: 3, lips: -.45, mouthW: -.04, hair: "bob" },
    { head: .06, long: -4, jaw: .12, cheek: 8, chinD: -1, noseW: .20, noseL: -2, eyeX: 2, eyeS: -.03, browK: .4, lips: -.1, mouthW: .10, hair: "bun" },
    { head: -.05, jaw: -.13, chin: 3, chinD: 4, noseW: -.10, noseL: -3, eyeS: .06, tilt: 7, browY: 3, lips: -.2, mouthW: -.09, hair: "pixie" },
    { long: 8, jaw: .12, chin: 6, chinD: 3, bone: 5, noseP: 4, noseW: .14, hump: 4, tilt: -5, browY: -1.5, browK: .6, lips: -.4, mouthW: .14, hair: "bun" },
    { long: -6, jaw: .04, cheek: 6, noseL: -4, noseW: .24, noseP: -2, eyeX: 2.4, eyeS: .04, browT: -3, lips: .25, mouthW: .08, hair: "big" },
    { head: .04, long: 4, jaw: -.02, chin: -4, cheek: 3, noseL: 8, noseW: .22, noseP: 2, eyeS: -.05, tilt: -7, browT: -4, browY: 1, lips: -.35, ear: .15, hair: "pixie" },
    { head: -.03, long: 2, jaw: .20, chinD: 3, bone: 7, temple: -4, noseW: -.10, noseP: -2, eyeX: 1.2, tilt: 5, browK: -.3, browY: 2, lips: 0, mouthW: .05, hair: "bob" }]
};
// a woman's hair in another style, from the same strands (x, y, z of a hair point in, new place out)
export const STYLE = {
  // R(angle, height) = how far the head itself reaches there; hair is laid onto it
  bun(x, y, z, R) { const h = Math.hypot(x, z), a = Math.atan2(x, z), t = 1 - ss(y, 1.63, 1.72), n = Math.min(h, R(a, y) + .0045 + .010 * ss(y, 1.60, 1.70)), k = h ? (h + (n - h) * t) / h : 1; return [x * k, y, z * k]; },
  pixie(x, y, z, R) { const h = Math.hypot(x, z), a = Math.atan2(x, z), t = 1 - ss(y, 1.60, 1.69), n = Math.min(h, R(a, y) + .007 + .010 * ss(y, 1.56, 1.66)), k = h ? (h + (n - h) * t) / h : 1; return [x * k, y, z * k]; },
  big(x, y, z) { const d = [x, y - 1.665, z + .012], r = Math.hypot(...d) || 1, u = d.map(v => v / r), f = 1 - ss(z, .045, .10) * (1 - ss(y, 1.70, 1.74)), n = Math.sin(x * 210 + 2 * Math.sin(y * 160)) * Math.sin(y * 190 + 1.3) * Math.sin(z * 200 + 2 * Math.sin(x * 130)), Y = y < 1.60 ? 1.60 - (1.60 - y) * .42 : y, lo = 1 - ss(y, 1.50, 1.64), k = (.024 + .009 * n) * f, q = 1 - .20 * lo; return [x * q + u[0] * k * 1.25 * (1 - .4 * lo), Y + Math.max(-.2, u[1]) * k, z * q + u[2] * k * (1 - .4 * lo)]; }
};
