// Law-school campus: Prof. H. Whitmore's office (main set), the corridor outside it and the exam hall at the end of the corridor.
// Units metres, y up, floor y = 0. Every room is a closed box (0.2 m walls + ceiling) so no camera ever sees the void.
// Only stage.key casts shadows: focus(room) re-aims it (sun through the office window, a straight-down "ceiling" key in the corridor,
// sun through the tall exam-hall windows) and swaps the practical point lights so no more than 5 are active at once.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const TAU = Math.PI * 2;
const rng = (seed) => { let s = (seed * 7919 + 13) % 2147483647 || 1; return () => (s = (s * 16807) % 2147483647) / 2147483647; };

function canvasTexture(w, h, draw, repeat = false) {
  const canvas = document.createElement("canvas");
  canvas.width = w; canvas.height = h;
  draw(canvas.getContext("2d"), w, h);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  if (repeat) texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
  return texture;
}
const tiled = (texture, mx, my = mx) => { const t = texture.clone(); t.needsUpdate = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / mx, 1 / my); return t; };

// planar UVs in metres from world position (so wall/floor textures tile seamlessly across separate boxes)
function worldUV(geo, ox, oy, oz) {
  const p = geo.attributes.position, n = geo.attributes.normal, uv = geo.attributes.uv;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) + ox, y = p.getY(i) + oy, z = p.getZ(i) + oz;
    const nx = n.getX(i), ny = n.getY(i), nz = n.getZ(i);
    if (Math.abs(nx) >= Math.abs(ny) && Math.abs(nx) >= Math.abs(nz)) uv.setXY(i, nx > 0 ? -z : z, y);
    else if (Math.abs(ny) >= Math.abs(nz)) uv.setXY(i, x, -z);
    else uv.setXY(i, nz > 0 ? x : -x, y);
  }
  uv.needsUpdate = true;
}

/* ------------------------------------------------------------------ textures ------------------------------------------------------------------ */

function woodTexture(base, dark, seed, size = 512) {
  return canvasTexture(size, size, (g, w, h) => {
    const r = rng(seed);
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 22; i++) { const y = r() * h, hh = 6 + r() * 46; g.fillStyle = `rgba(${dark},${0.04 + r() * 0.1})`; g.fillRect(0, y, w, hh); g.fillRect(0, y - h, w, hh); }
    for (let i = 0; i < 260; i++) {
      const y0 = r() * h, amp = 1 + r() * 5, k = 1 + Math.floor(r() * 2), ph = r() * TAU, k2 = 3 + Math.floor(r() * 4), amp2 = r() * 1.6;
      g.strokeStyle = `rgba(${dark},${0.05 + r() * 0.22})`; g.lineWidth = 0.5 + r() * 1.6;
      for (const off of [0, -h, h]) {
        g.beginPath();
        for (let x = 0; x <= w; x += 4) { const y = y0 + off + Math.sin((x / w) * TAU * k + ph) * amp + Math.sin((x / w) * TAU * k2 + ph * 2) * amp2; x ? g.lineTo(x, y) : g.moveTo(x, y); }
        g.stroke();
      }
    }
    for (let i = 0; i < 2600; i++) { g.fillStyle = `rgba(${dark},${0.06 + r() * 0.16})`; g.fillRect(r() * w, r() * h, 1 + r() * 4, 1); }
  }, true);
}

function floorPlanks(seed, tone0, grain) {
  // 1024 px = 2 m; boards run along -z (canvas v)
  return canvasTexture(1024, 1024, (g, w, h) => {
    const r = rng(seed), cols = 12, cw = w / cols;
    for (let c = 0; c < cols; c++) {
      let y = -r() * 700;
      while (y < h) {
        const len = 330 + r() * 520, t = 0.8 + r() * 0.34;
        g.save(); g.beginPath(); g.rect(c * cw, y, cw, len); g.clip();
        g.fillStyle = `rgb(${tone0[0] * t | 0},${tone0[1] * t | 0},${tone0[2] * t | 0})`; g.fillRect(c * cw, y, cw, len);
        for (let i = 0; i < 18; i++) {
          g.strokeStyle = `rgba(${grain},${0.07 + r() * 0.2})`; g.lineWidth = 0.6 + r() * 1.8;
          const x0 = c * cw + r() * cw, a = 1 + r() * 4, f = 0.004 + r() * 0.01, ph = r() * 6;
          g.beginPath(); for (let yy = y; yy <= y + len; yy += 8) { const x = x0 + Math.sin(yy * f + ph) * a; yy === y ? g.moveTo(x, yy) : g.lineTo(x, yy); } g.stroke();
        }
        if (r() < 0.25) { const kx = c * cw + 10 + r() * (cw - 20), ky = y + r() * len; g.fillStyle = `rgba(${grain},0.5)`; g.beginPath(); g.ellipse(kx, ky, 3 + r() * 4, 6 + r() * 7, 0, 0, TAU); g.fill(); }
        const sheen = g.createLinearGradient(c * cw, 0, c * cw + cw, 0); sheen.addColorStop(0, "rgba(0,0,0,0.10)"); sheen.addColorStop(0.5, "rgba(255,255,255,0.04)"); sheen.addColorStop(1, "rgba(0,0,0,0.12)");
        g.fillStyle = sheen; g.fillRect(c * cw, y, cw, len);
        g.restore();
        g.fillStyle = "rgba(25,12,5,0.75)"; g.fillRect(c * cw, y, cw, 2);
        y += len;
      }
      g.fillStyle = "rgba(22,10,4,0.85)"; g.fillRect(c * cw, 0, 2, h);
    }
  }, true);
}

function noiseTexture(base, speck, seed, size = 512, n = 6000, a = 0.05) {
  return canvasTexture(size, size, (g, w, h) => {
    const r = rng(seed); g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${speck},${r() * a})`; const s = 1 + r() * 3; g.fillRect(r() * w, r() * h, s, s); }
  }, true);
}

function wallpaperTexture() {
  // warm ochre damask stripe, 512 px = 0.55 m
  return canvasTexture(512, 512, (g, w, h) => {
    const r = rng(77);
    g.fillStyle = "#a9814f"; g.fillRect(0, 0, w, h);
    for (let x = 0; x < w; x += 128) { g.fillStyle = "#9b7243"; g.fillRect(x, 0, 64, h); g.fillStyle = "rgba(255,230,170,0.10)"; g.fillRect(x + 62, 0, 3, h); g.fillRect(x + 126, 0, 2, h); }
    const motif = (cx, cy, s) => {
      g.save(); g.translate(cx, cy); g.scale(s, s); g.fillStyle = "rgba(240,205,140,0.22)";
      g.beginPath(); g.moveTo(0, -40); g.bezierCurveTo(18, -26, 20, -6, 0, 6); g.bezierCurveTo(-20, -6, -18, -26, 0, -40); g.fill();
      g.beginPath(); g.moveTo(0, 2); g.bezierCurveTo(22, 10, 28, 30, 6, 40); g.lineTo(0, 30); g.lineTo(-6, 40); g.bezierCurveTo(-28, 30, -22, 10, 0, 2); g.fill();
      for (const sx of [-1, 1]) { g.beginPath(); g.ellipse(sx * 22, -12, 9, 4, sx * 0.6, 0, TAU); g.fill(); }
      g.restore();
    };
    for (let x = 32; x < w; x += 128) for (let y = 0; y <= h; y += 128) { motif(x, y + 64, 0.75); motif(x + 64, y, 0.45); }
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "60,35,15" : "255,235,190"},${r() * 0.05})`; g.fillRect(r() * w, r() * h, 2, 2); }
  }, true);
}

function rugTexture() {
  return canvasTexture(1024, 1024, (g, w, h) => {
    const r = rng(5);
    g.fillStyle = "#7c1d1c"; g.fillRect(0, 0, w, h);
    const band = (inset, width, color) => { g.strokeStyle = color; g.lineWidth = width; g.strokeRect(inset + width / 2, inset + width / 2, w - 2 * inset - width, h - 2 * inset - width); };
    band(0, 26, "#1d2a44"); band(26, 8, "#d9b56a"); band(34, 70, "#1f2d48"); band(104, 8, "#d9b56a"); band(112, 16, "#5a1514");
    // border motifs
    g.fillStyle = "#c98e3f";
    for (let i = 60; i < w - 40; i += 46) for (const [x, y] of [[i, 69], [i, h - 69], [69, i], [w - 69, i]]) { g.save(); g.translate(x, y); g.rotate(Math.PI / 4); g.fillRect(-11, -11, 22, 22); g.fillStyle = "#7c1d1c"; g.fillRect(-5, -5, 10, 10); g.fillStyle = "#c98e3f"; g.restore(); }
    // field pattern
    for (let y = 170; y < h - 150; y += 56) for (let x = 170; x < w - 150; x += 56) {
      const k = ((x + y) / 56) % 2;
      g.fillStyle = k ? "rgba(30,40,70,0.55)" : "rgba(210,160,80,0.35)";
      g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x + 12, y); g.lineTo(x, y + 12); g.lineTo(x - 12, y); g.closePath(); g.fill();
    }
    // central medallion
    const cx = w / 2, cy = h / 2;
    const layers = [[300, "#1f2d48"], [270, "#d9b56a"], [250, "#8a2420"], [190, "#e7cf98"], [170, "#1f2d48"], [110, "#b8442e"], [70, "#e7cf98"], [36, "#1f2d48"]];
    for (const [s, c] of layers) { g.fillStyle = c; g.beginPath(); for (let i = 0; i < 16; i++) { const a = (i / 16) * TAU, rr = s * (i % 2 ? 0.78 : 1); g.lineTo(cx + Math.cos(a) * rr * 0.8, cy + Math.sin(a) * rr); } g.closePath(); g.fill(); }
    // corner spandrels
    for (const [x, y] of [[128, 128], [w - 128, 128], [128, h - 128], [w - 128, h - 128]]) { g.fillStyle = "#1f2d48"; g.beginPath(); g.arc(x, y, 120, 0, TAU); g.fill(); g.fillStyle = "#c98e3f"; g.beginPath(); g.arc(x, y, 70, 0, TAU); g.fill(); g.fillStyle = "#7c1d1c"; g.beginPath(); g.arc(x, y, 40, 0, TAU); g.fill(); }
    // wool texture + wear
    for (let i = 0; i < 60000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,220,180"},${r() * 0.07})`; g.fillRect(r() * w, r() * h, 2, 1 + r() * 2); }
    const wear = g.createRadialGradient(cx, cy * 1.25, 50, cx, cy * 1.25, 380); wear.addColorStop(0, "rgba(255,230,200,0.10)"); wear.addColorStop(1, "rgba(255,230,200,0)"); g.fillStyle = wear; g.fillRect(0, 0, w, h);
  });
}

function bookAtlas() {
  // 32 x 4 spine designs (64 x 480 px each) + a page-edge strip at the bottom of the atlas
  const CW = 64, CH = 480, COLS = 32, ROWS = 4, S = 2048;
  const titles = ["CONTRACTS", "TORTS", "EQUITY", "EVIDENCE", "CIVIL PROCEDURE", "CRIMINAL LAW", "JURISPRUDENCE", "PROPERTY", "CONSTITUTION", "LAW REPORTS", "COMMON LAW", "TRUSTS", "REMEDIES", "CASEBOOK", "RESTATEMENT", "ADMIRALTY", "LEGAL HISTORY", "ROMAN LAW", "STATUTES", "COMMERCE", "BLACKSTONE", "PRECEDENT", "LAW LEXICON", "ARBITRATION", "AGENCY", "SALES", "TAXATION", "WILLS"];
  const pals = [["#6b1f1a", "#d8ad55"], ["#1f3349", "#d9b45a"], ["#24402c", "#d4b060"], ["#3a2418", "#caa04e"], ["#7a5a32", "#2a1a10"], ["#151619", "#c9a24a"], ["#5a1f3a", "#d9b45a"], ["#2d2d48", "#e0c070"], ["#94381f", "#f1e2c0"], ["#40566b", "#f0e6d0"], ["#4b3a26", "#e2c27a"], ["#7d1b16", "#efd9a2"], ["#2f5a50", "#ead7a0"], ["#b8a07a", "#3a1d12"]];
  const texture = canvasTexture(S, S, (g) => {
    const r = rng(42);
    g.fillStyle = "#1a120c"; g.fillRect(0, 0, S, S);
    for (let i = 0; i < COLS * ROWS; i++) {
      const x = (i % COLS) * CW, y = Math.floor(i / COLS) * CH;
      const style = r(); const set = i % 23 < 6; // runs of "law report" volumes
      const [base, ink] = set ? (i % 2 ? ["#c4ab7c", "#7a1a14"] : ["#b99f6f", "#191919"]) : pals[Math.floor(r() * pals.length)];
      g.fillStyle = base; g.fillRect(x, y, CW, CH);
      // rounded spine shading
      const sh = g.createLinearGradient(x, 0, x + CW, 0); sh.addColorStop(0, "rgba(0,0,0,0.45)"); sh.addColorStop(0.3, "rgba(255,255,255,0.10)"); sh.addColorStop(0.55, "rgba(255,255,255,0.04)"); sh.addColorStop(1, "rgba(0,0,0,0.5)");
      g.fillStyle = sh; g.fillRect(x, y, CW, CH);
      g.textAlign = "center"; g.textBaseline = "middle";
      if (set) {
        // law reports: red + black labels, volume number
        g.fillStyle = "#7a1a14"; g.fillRect(x + 6, y + 60, CW - 12, 70);
        g.fillStyle = "#141414"; g.fillRect(x + 6, y + 150, CW - 12, 54);
        g.fillStyle = "#e6c873"; g.font = "700 15px Georgia, serif"; g.fillText("LAW", x + CW / 2, y + 84); g.fillText("REP.", x + CW / 2, y + 106);
        g.font = "700 24px Georgia, serif"; g.fillText(String(12 + (i % 23)), x + CW / 2, y + 178);
        for (const yy of [40, 46, CH - 70, CH - 64]) { g.fillStyle = "rgba(230,200,115,0.8)"; g.fillRect(x + 4, y + yy, CW - 8, 2); }
      } else if (style < 0.55) {
        // leather with raised bands and a title label
        for (let k = 0; k < 5; k++) { const hy = y + 50 + k * 86; g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(x, hy + 6, CW, 4); g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(x, hy, CW, 5); g.fillStyle = ink; g.globalAlpha = 0.85; g.fillRect(x + 3, hy - 4, CW - 6, 1.5); g.fillRect(x + 3, hy + 13, CW - 6, 1.5); g.globalAlpha = 1; }
        g.fillStyle = r() < 0.5 ? "#2a0d0a" : "#0f1a12"; g.fillRect(x + 6, y + 146, CW - 12, 70);
        g.fillStyle = ink; g.font = "700 12px Georgia, serif";
        const t = titles[Math.floor(r() * titles.length)].split(" ");
        t.slice(0, 2).forEach((wd, j) => g.fillText(wd.slice(0, 7), x + CW / 2, y + 170 + j * 18 - (t.length > 1 ? 0 : -8)));
        g.font = "700 16px Georgia, serif"; g.fillText(["I", "II", "III", "IV", "V", "VI", "VII", "IX", "XII"][Math.floor(r() * 9)], x + CW / 2, y + 262);
      } else {
        // cloth binding with a vertical title
        const t = titles[Math.floor(r() * titles.length)];
        g.fillStyle = ink; g.fillRect(x + 4, y + 30, CW - 8, 3); g.fillRect(x + 4, y + CH - 52, CW - 8, 3);
        g.save(); g.translate(x + CW / 2, y + CH / 2 - 10); g.rotate(Math.PI / 2);
        let fs = 30; g.font = `700 ${fs}px Georgia, serif`; while (g.measureText(t).width > CH * 0.62 && fs > 14) { fs -= 2; g.font = `700 ${fs}px Georgia, serif`; }
        g.fillStyle = ink; g.fillText(t, 0, 0); g.restore();
        g.fillStyle = ink; g.globalAlpha = 0.8; g.fillRect(x + 14, y + CH - 92, CW - 28, 22); g.globalAlpha = 1;
      }
      // wear and scuffs, plain strip at the bottom (used for the covers)
      for (let k = 0; k < 160; k++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,240,210"},${r() * 0.12})`; g.fillRect(x + r() * CW, y + r() * (CH - 18), 1 + r() * 3, 1 + r() * 2); }
      g.fillStyle = base; g.fillRect(x, y + CH - 16, CW, 16);
    }
    // page edges
    g.fillStyle = "#e9dfc6"; g.fillRect(0, CH * ROWS, S, S - CH * ROWS);
    for (let yy = CH * ROWS; yy < S; yy += 2) { g.fillStyle = `rgba(120,100,70,${0.08 + r() * 0.12})`; g.fillRect(0, yy, S, 1); }
  });
  const v = (py) => 1 - py / S;
  const cell = (i) => { const x = (i % COLS) * CW, y = Math.floor(i / COLS) * CH; return { spine: [x / S, v(y + CH), (x + CW) / S, v(y)], side: [(x + 6) / S, v(y + CH - 2), (x + CW - 6) / S, v(y + CH - 14)] }; };
  const pages = [0.1, v(S - 8), 0.9, v(CH * ROWS + 8)];
  return { texture, cell, pages, count: COLS * ROWS };
}

function paintedLandscape(seed, w = 1024, h = 720, dusk = false) {
  return canvasTexture(w, h, (g) => {
    const r = rng(seed);
    const sky = g.createLinearGradient(0, 0, 0, h * 0.6);
    sky.addColorStop(0, dusk ? "#4a5a7a" : "#7d9cb8"); sky.addColorStop(1, dusk ? "#e7b07a" : "#e8dcc0");
    g.fillStyle = sky; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 14; i++) { g.fillStyle = `rgba(255,250,235,${0.15 + r() * 0.25})`; g.beginPath(); g.ellipse(r() * w, 40 + r() * h * 0.3, 60 + r() * 120, 18 + r() * 30, 0, 0, TAU); g.fill(); }
    const hill = (y0, amp, color, f) => { g.fillStyle = color; g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 8) g.lineTo(x, y0 + Math.sin(x * f + seed) * amp + Math.sin(x * f * 2.7 + seed * 2) * amp * 0.4); g.lineTo(w, h); g.fill(); };
    hill(h * 0.5, 30, "#8496a0", 0.006); hill(h * 0.58, 26, "#6d7f5a", 0.008); hill(h * 0.68, 22, "#56683c", 0.011);
    g.fillStyle = "#9fb4bd"; g.beginPath(); g.ellipse(w * 0.55, h * 0.84, w * 0.32, 26, 0, 0, TAU); g.fill();
    for (let i = 0; i < 22; i++) { const x = r() * w, y = h * (0.6 + r() * 0.3), s = 20 + r() * 50; g.fillStyle = `rgba(${40 + r() * 30},${60 + r() * 30},${28},0.9)`; g.beginPath(); g.arc(x, y - s, s * 0.6, 0, TAU); g.arc(x - s * 0.4, y - s * 0.7, s * 0.45, 0, TAU); g.arc(x + s * 0.4, y - s * 0.7, s * 0.45, 0, TAU); g.fill(); g.fillStyle = "#3b2a1a"; g.fillRect(x - 3, y - s * 0.4, 6, s * 0.4); }
    g.fillStyle = "#4a3a24"; g.fillRect(0, h * 0.9, w, h * 0.1);
    for (let i = 0; i < 5000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "30,20,10" : "255,240,210"},${r() * 0.12})`; g.save(); g.translate(r() * w, r() * h); g.rotate(r() * 3); g.fillRect(0, 0, 4 + r() * 10, 2); g.restore(); }
    const vg = g.createRadialGradient(w / 2, h / 2, h * 0.3, w / 2, h / 2, w * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(40,20,0,0.45)"); g.fillStyle = vg; g.fillRect(0, 0, w, h);
  });
}

function judgePortrait() {
  return canvasTexture(768, 1024, (g, w, h) => {
    const r = rng(9);
    const bg = g.createRadialGradient(w * 0.5, h * 0.35, 40, w * 0.5, h * 0.4, w); bg.addColorStop(0, "#5a4028"); bg.addColorStop(1, "#1a110a"); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    // robe
    g.fillStyle = "#121014"; g.beginPath(); g.moveTo(90, h); g.bezierCurveTo(110, 700, 200, 600, 384, 590); g.bezierCurveTo(568, 600, 658, 700, 678, h); g.fill();
    g.fillStyle = "#7a1418"; g.fillRect(250, 640, 40, h); g.fillRect(478, 640, 40, h);
    // bands
    g.fillStyle = "#f2efe6"; g.beginPath(); g.moveTo(350, 600); g.lineTo(418, 600); g.lineTo(412, 760); g.lineTo(384, 750); g.lineTo(356, 760); g.fill();
    // face
    g.fillStyle = "#e0a985"; g.beginPath(); g.ellipse(384, 430, 105, 135, 0, 0, TAU); g.fill();
    g.fillStyle = "rgba(150,70,50,0.35)"; g.beginPath(); g.ellipse(330, 480, 26, 18, 0, 0, TAU); g.ellipse(438, 480, 26, 18, 0, 0, TAU); g.fill();
    g.fillStyle = "#2a1a12"; g.beginPath(); g.ellipse(345, 420, 12, 7, 0, 0, TAU); g.ellipse(423, 420, 12, 7, 0, 0, TAU); g.fill();
    g.strokeStyle = "#5a3a2a"; g.lineWidth = 5; g.beginPath(); g.moveTo(320, 395); g.lineTo(365, 390); g.moveTo(403, 390); g.lineTo(448, 395); g.stroke();
    g.beginPath(); g.moveTo(384, 430); g.lineTo(374, 490); g.lineTo(392, 495); g.stroke();
    g.beginPath(); g.moveTo(350, 530); g.quadraticCurveTo(384, 522, 418, 530); g.stroke();
    // wig
    g.fillStyle = "#d9d4c8";
    for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(270 + i * 29, 315 - Math.sin((i / 8) * Math.PI) * 30, 34, 0, TAU); g.fill(); }
    for (const sx of [-1, 1]) for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(384 + sx * (125 + j * 6), 380 + j * 62, 34, 0, TAU); g.fill(); g.strokeStyle = "rgba(120,110,95,0.6)"; g.lineWidth = 3; g.beginPath(); g.arc(384 + sx * (125 + j * 6), 380 + j * 62, 20, 0.5, 5); g.stroke(); }
    for (let i = 0; i < 7000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,230,190"},${r() * 0.08})`; g.save(); g.translate(r() * w, r() * h); g.rotate(r() * 3); g.fillRect(0, 0, 4 + r() * 9, 2); g.restore(); }
    g.fillStyle = "rgba(230,200,140,0.10)"; g.fillRect(0, 0, w, h);
  });
}

function weddingPhoto() {
  return canvasTexture(768, 1008, (g, w, h) => {
    const r = rng(31);
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, "#d6e4c8"); bg.addColorStop(0.55, "#a7c48e"); bg.addColorStop(1, "#6f8c58"); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(${90 + r() * 80},${140 + r() * 70},${70 + r() * 50},${0.25 + r() * 0.35})`; g.beginPath(); g.arc(r() * w, r() * h * 0.75, 20 + r() * 60, 0, TAU); g.fill(); }
    // rose arch
    for (let i = 0; i < 80; i++) { const a = Math.PI + (i / 79) * Math.PI, rr = 330 + (r() - 0.5) * 30; g.fillStyle = r() < 0.5 ? "#f6f0ea" : (r() < 0.5 ? "#f2b8c2" : "#5f8a48"); g.beginPath(); g.arc(w / 2 + Math.cos(a) * rr, 380 + Math.sin(a) * rr * 0.9, 12 + r() * 12, 0, TAU); g.fill(); }
    g.fillStyle = "#cdbb98"; g.beginPath(); g.moveTo(w * 0.3, h); g.lineTo(w * 0.45, h * 0.72); g.lineTo(w * 0.58, h * 0.72); g.lineTo(w * 0.78, h); g.fill();
    // --- old man (left)
    g.fillStyle = "#23262e"; g.beginPath(); g.moveTo(80, h); g.bezierCurveTo(90, 700, 130, 590, 250, 575); g.bezierCurveTo(360, 585, 395, 690, 400, h); g.fill();
    g.fillStyle = "#f4f2ec"; g.beginPath(); g.moveTo(215, 578); g.lineTo(285, 578); g.lineTo(250, 690); g.fill();
    g.fillStyle = "#7a1d26"; g.beginPath(); g.moveTo(228, 600); g.lineTo(250, 612); g.lineTo(272, 600); g.lineTo(272, 626); g.lineTo(250, 614); g.lineTo(228, 626); g.fill();
    g.fillStyle = "#f8f4ee"; g.beginPath(); g.arc(330, 640, 14, 0, TAU); g.fill(); g.fillStyle = "#6f9a52"; g.beginPath(); g.arc(320, 654, 7, 0, TAU); g.fill();
    g.fillStyle = "#e4b392"; g.fillRect(222, 520, 56, 70);
    g.beginPath(); g.ellipse(250, 440, 74, 90, 0, 0, TAU); g.fill();
    g.beginPath(); g.ellipse(176, 450, 13, 22, 0, 0, TAU); g.ellipse(324, 450, 13, 22, 0, 0, TAU); g.fill();
    g.fillStyle = "#eeeeea"; g.beginPath(); g.ellipse(250, 365, 70, 26, 0, Math.PI, TAU); g.fill();
    g.beginPath(); g.ellipse(184, 412, 18, 38, 0.2, 0, TAU); g.ellipse(316, 412, 18, 38, -0.2, 0, TAU); g.fill();
    g.strokeStyle = "#3a3a3a"; g.lineWidth = 4; g.beginPath(); g.arc(222, 440, 20, 0, TAU); g.moveTo(298, 440); g.arc(278, 440, 20, 0, TAU); g.moveTo(242, 440); g.lineTo(258, 440); g.stroke();
    g.fillStyle = "#3a2a20"; g.beginPath(); g.arc(222, 442, 5, 0, TAU); g.arc(278, 442, 5, 0, TAU); g.fill();
    g.strokeStyle = "#8a5a44"; g.lineWidth = 4; g.beginPath(); g.moveTo(250, 450); g.lineTo(243, 480); g.lineTo(256, 483); g.stroke();
    g.fillStyle = "#dcdcd6"; g.beginPath(); g.ellipse(237, 497, 22, 9, 0.2, 0, TAU); g.ellipse(263, 497, 22, 9, -0.2, 0, TAU); g.fill();
    g.strokeStyle = "#8a3a30"; g.lineWidth = 4; g.beginPath(); g.arc(250, 500, 18, 0.3, Math.PI - 0.3); g.stroke();
    // --- bride (right)
    g.fillStyle = "#fbfaf6"; g.beginPath(); g.moveTo(410, h); g.bezierCurveTo(420, 820, 460, 640, 470, 600); g.lineTo(610, 600); g.bezierCurveTo(630, 650, 690, 820, 720, h); g.fill();
    g.fillStyle = "rgba(200,200,215,0.6)"; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(450 + i * 40, h); g.quadraticCurveTo(470 + i * 30, 800, 500 + i * 18, 650); g.lineWidth = 3; g.strokeStyle = "rgba(190,190,205,0.5)"; g.stroke(); }
    g.fillStyle = "#efc4a4"; g.fillRect(515, 515, 46, 70);
    g.beginPath(); g.moveTo(470, 600); g.quadraticCurveTo(540, 570, 610, 600); g.lineTo(600, 615); g.lineTo(480, 615); g.fill();
    g.fillStyle = "#5a3220"; g.beginPath(); g.ellipse(538, 400, 76, 92, 0, 0, TAU); g.fill(); g.beginPath(); g.arc(538, 300, 40, 0, TAU); g.fill();
    g.fillStyle = "#efc4a4"; g.beginPath(); g.ellipse(538, 430, 60, 76, 0, 0, TAU); g.fill();
    g.fillStyle = "#5a3220"; g.beginPath(); g.ellipse(538, 368, 62, 26, 0, Math.PI, TAU); g.fill();
    g.fillStyle = "#2a1a12"; g.beginPath(); g.ellipse(516, 428, 7, 9, 0, 0, TAU); g.ellipse(560, 428, 7, 9, 0, 0, TAU); g.fill();
    g.fillStyle = "rgba(230,120,120,0.45)"; g.beginPath(); g.arc(504, 462, 12, 0, TAU); g.arc(572, 462, 12, 0, TAU); g.fill();
    g.strokeStyle = "#b8434a"; g.lineWidth = 5; g.beginPath(); g.arc(538, 470, 16, 0.25, Math.PI - 0.25); g.stroke();
    g.fillStyle = "rgba(255,255,255,0.55)"; g.beginPath(); g.moveTo(500, 320); g.quadraticCurveTo(700, 380, 730, h * 0.85); g.lineTo(640, h * 0.85); g.quadraticCurveTo(620, 500, 560, 330); g.fill();
    g.fillStyle = "#f0e6c8"; for (let i = 0; i < 7; i++) { g.beginPath(); g.arc(500 + i * 13, 330 - Math.sin(i / 2) * 10, 7, 0, TAU); g.fill(); }
    // arms linked + bouquet
    g.fillStyle = "#efc4a4"; g.beginPath(); g.ellipse(480, 720, 20, 50, 0.6, 0, TAU); g.fill();
    for (let i = 0; i < 26; i++) { g.fillStyle = r() < 0.4 ? "#f4f0ec" : r() < 0.6 ? "#f0a0b4" : "#d9637c"; g.beginPath(); g.arc(470 + (r() - 0.5) * 90, 760 + (r() - 0.5) * 60, 12 + r() * 8, 0, TAU); g.fill(); }
    g.fillStyle = "#4f7a3a"; for (let i = 0; i < 8; i++) { g.beginPath(); g.ellipse(430 + r() * 90, 800 + r() * 30, 14, 6, r() * 3, 0, TAU); g.fill(); }
    // painterly finish, warm print tone and white mat
    for (let i = 0; i < 6000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "60,40,20" : "255,245,225"},${r() * 0.07})`; g.save(); g.translate(r() * w, r() * h); g.rotate(r() * 3); g.fillRect(0, 0, 5 + r() * 9, 2); g.restore(); }
    g.fillStyle = "rgba(255,210,150,0.12)"; g.fillRect(0, 0, w, h);
    const vg = g.createRadialGradient(w / 2, h / 2, h * 0.32, w / 2, h / 2, h * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(60,35,10,0.4)"); g.fillStyle = vg; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#f3eee2"; g.lineWidth = 48; g.strokeRect(0, 0, w, h);
  });
}

function diplomaTexture(name, degree, seed) {
  return canvasTexture(1280, 1000, (g, w, h) => {
    const r = rng(seed);
    const p = g.createRadialGradient(w / 2, h / 2, 100, w / 2, h / 2, w * 0.7); p.addColorStop(0, "#f4ead0"); p.addColorStop(1, "#d9c497"); g.fillStyle = p; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#7a5a2a"; g.lineWidth = 10; g.strokeRect(40, 40, w - 80, h - 80); g.lineWidth = 3; g.strokeRect(62, 62, w - 124, h - 124);
    for (let i = 0; i < 40; i++) { g.strokeStyle = "rgba(122,90,42,0.5)"; g.beginPath(); g.arc(62 + (i / 39) * (w - 124), 62, 10, 0, Math.PI); g.stroke(); g.beginPath(); g.arc(62 + (i / 39) * (w - 124), h - 62, 10, Math.PI, TAU); g.stroke(); }
    g.fillStyle = "#2a1a10"; g.textAlign = "center"; g.textBaseline = "middle";
    g.font = "italic 700 62px 'Old English Text MT', 'Times New Roman', serif"; g.fillText("Universitas Collegii Iuris", w / 2, 190);
    g.font = "italic 34px Georgia, serif"; g.fillText("hereby confers upon", w / 2, 300);
    g.font = "700 74px 'Times New Roman', serif"; g.fillText(name, w / 2, 400);
    g.font = "italic 34px Georgia, serif"; g.fillText("the degree of", w / 2, 500);
    g.font = "700 86px 'Times New Roman', serif"; g.fillText(degree, w / 2, 600);
    g.font = "italic 28px Georgia, serif"; g.fillText("with all the rights, honours and privileges thereto pertaining", w / 2, 690);
    g.strokeStyle = "#2a1a10"; g.lineWidth = 2; for (const x of [300, 980]) { g.beginPath(); g.moveTo(x - 160, 860); g.lineTo(x + 160, 860); g.stroke(); g.beginPath(); g.moveTo(x - 120, 845); for (let k = 0; k < 14; k++) g.lineTo(x - 120 + k * 18, 845 - r() * 30); g.stroke(); }
    g.fillStyle = "#a3201a"; g.beginPath(); for (let i = 0; i < 24; i++) { const a = (i / 24) * TAU, rr = i % 2 ? 66 : 76; g.lineTo(w / 2 + Math.cos(a) * rr, 840 + Math.sin(a) * rr); } g.fill();
    g.fillStyle = "#c33a2c"; g.beginPath(); g.arc(w / 2, 840, 52, 0, TAU); g.fill(); g.fillStyle = "#e7c46a"; g.font = "700 30px Georgia"; g.fillText("✦", w / 2, 842);
    for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(120,90,40,${r() * 0.06})`; g.fillRect(r() * w, r() * h, 3, 3); }
  });
}

function textCanvas(w, h, draw) { return canvasTexture(w, h, draw); }

function examPaperTexture(seed) {
  return canvasTexture(512, 724, (g, w, h) => {
    const r = rng(seed);
    g.fillStyle = "#f7f5ee"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#1c1c22"; g.font = "700 22px Georgia, serif"; g.fillText("LAW 101 — FINAL EXAMINATION", 34, 50);
    g.font = "16px Georgia, serif"; g.fillText("Name: ________________   Student no: ________", 34, 84);
    g.strokeStyle = "#c9d6e6"; g.lineWidth = 1; for (let y = 120; y < h - 30; y += 24) { g.beginPath(); g.moveTo(30, y); g.lineTo(w - 30, y); g.stroke(); }
    g.strokeStyle = "#2a3a8a"; g.lineWidth = 1.6;
    const sig = (x, y) => { g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 40; k++) g.lineTo(x + k * 3, y + Math.sin(k * 1.3 + r() * 2) * 5); g.stroke(); };
    sig(250, 80);
    for (let y = 118; y < h - 40; y += 24) {
      if (r() < 0.12) continue;
      if (r() < 0.15) { g.fillStyle = "#1c1c22"; g.font = "700 15px Georgia"; g.fillText((1 + ((y / 24) | 0) % 9) + ".", 34, y - 4); }
      g.beginPath(); let x = 56; const end = w - 40 - r() * 120; g.moveTo(x, y - 6);
      while (x < end) { x += 3; g.lineTo(x, y - 6 + Math.sin(x * 0.35 + r() * 3) * 4 * r()); if (r() < 0.05) { x += 8; g.moveTo(x, y - 6); } }
      g.stroke();
    }
  });
}

/* ------------------------------------------------------------------ the set ------------------------------------------------------------------ */

export function buildCampus(stage) {
  const scene = stage.scene;
  const root = new THREE.Group(); root.name = "campus"; scene.add(root);
  const grp = (name) => { const g = new THREE.Group(); g.name = name; root.add(g); return g; };
  const G = { outside: grp("outside"), shell: grp("shell"), office: grp("office"), corridor: grp("corridor"), exam: grp("exam") };
  const solids = [];
  const solid = (x0, z0, x1, z1, y1 = 1, y0 = 0) => solids.push({ min: [Math.min(x0, x1), y0, Math.min(z0, z1)], max: [Math.max(x0, x1), y1, Math.max(z0, z1)] });

  const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...extra });
  const box = (parent, w, h, d, material, x, y, z, o = {}) => {
    const geo = new THREE.BoxGeometry(w, h, d);
    if (o.uv) worldUV(geo, (o.ox ?? 0) + x, (o.oy ?? 0) + y, (o.oz ?? 0) + z);
    const mesh = new THREE.Mesh(geo, typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z);
    if (o.ry) mesh.rotation.y = o.ry;
    mesh.castShadow = o.shadow !== false; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const slab = (parent, x0, x1, y0, y1, z0, z1, material, o = { uv: true }) => {
    const ax = Math.min(x0, x1), bx = Math.max(x0, x1), ay = Math.min(y0, y1), by = Math.max(y0, y1), az = Math.min(z0, z1), bz = Math.max(z0, z1);
    return box(parent, bx - ax, by - ay, bz - az, material, (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2, o);
  };
  const cyl = (parent, rt, rb, h, material, x, y, z, seg = 18, o = {}) => {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg, 1, o.open ?? false), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = o.shadow !== false; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const sphere = (parent, r, material, x, y, z, seg = 16) => { const m = new THREE.Mesh(new THREE.SphereGeometry(r, seg, Math.max(6, seg * 0.6 | 0)), material); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; };
  // a flat picture: plane facing the given yaw (0 = +z, PI/2 = +x, -PI/2 = -x, PI = -z)
  const picture = (parent, w, h, material, x, y, z, ry) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; parent.add(m); return m; };
  const offset = (ry, d) => [Math.sin(ry) * d, Math.cos(ry) * d];

  /* ---------- shared materials ---------- */
  const walnutTex = woodTexture("#5c3621", "34,16,7", 3);
  const walnutDarkTex = woodTexture("#3c2215", "18,8,3", 5);
  const oakTex = woodTexture("#a77c4c", "82,50,22", 7);
  const walnut = new THREE.MeshStandardMaterial({ map: tiled(walnutTex, 1.1), roughness: 0.48 });
  const walnutDark = new THREE.MeshStandardMaterial({ map: tiled(walnutDarkTex, 1.1), roughness: 0.5 });
  const oak = new THREE.MeshStandardMaterial({ map: tiled(oakTex, 1.2), roughness: 0.5 });
  const brass = mat("#c9a04a", { metalness: 0.9, roughness: 0.28 });
  const iron = mat("#26262a", { metalness: 0.6, roughness: 0.45 });
  const chrome = mat("#d9dde2", { metalness: 1, roughness: 0.18 });
  const steel = mat("#9aa0a6", { metalness: 0.75, roughness: 0.35 });
  const paper = mat("#f1ece0", { roughness: 0.92 });
  const leatherRed = mat("#5e1f16", { roughness: 0.42 });
  const leatherBrown = mat("#4a2a18", { roughness: 0.45 });
  const plaster = new THREE.MeshStandardMaterial({ map: tiled(noiseTexture("#ebe4d6", "90,70,50", 12, 512, 9000, 0.05), 1.4), roughness: 0.95 });
  const gilt = mat("#b8892f", { metalness: 0.85, roughness: 0.35 });
  const blackPaint = mat("#1b1b1d", { roughness: 0.6 });
  const leafGreen = mat("#2f5a2a", { roughness: 0.7, flatShading: true });
  const leafGreen2 = mat("#3f6e32", { roughness: 0.7, flatShading: true });
  const terracotta = mat("#a65a36", { roughness: 0.85 });
  const glassMat = new THREE.MeshStandardMaterial({ color: "#d6e8ee", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.06, depthWrite: false, envMapIntensity: 0.25 });
  const emissive = (color, intensity) => new THREE.MeshStandardMaterial({ color, emissive: color, emissiveIntensity: intensity, roughness: 0.4 });

  const framed = (parent, w, h, texture, x, y, z, ry, { frame = gilt, depth = 0.04, border = 0.05, matte = 0 } = {}) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g);
    const fw = w + 2 * border, fh = h + 2 * border;
    box(g, fw, border, depth, frame, 0, (fh - border) / 2, depth / 2); box(g, fw, border, depth, frame, 0, -(fh - border) / 2, depth / 2);
    box(g, border, h, depth, frame, -(fw - border) / 2, 0, depth / 2); box(g, border, h, depth, frame, (fw - border) / 2, 0, depth / 2);
    box(g, w, h, 0.01, mat("#2a1a10"), 0, 0, 0.005, { shadow: false });
    if (matte) { const m = picture(g, w, h, mat("#efe8d8", { roughness: 0.9 }), 0, 0, 0.011, 0); m.renderOrder = 0; }
    picture(g, w - 2 * matte, h - 2 * matte, new THREE.MeshStandardMaterial({ map: texture, roughness: 0.7 }), 0, 0, 0.013, 0);
    return g;
  };

  // generic wall with rectangular holes. wall = { axis: "x" (runs along x, between z0..z1) | "z" (runs along z, between x0..x1) }
  const holedWall = (parent, axis, t0, t1, a0, a1, y0, y1, holes, material) => {
    const cuts = [a0, a1]; for (const h of holes) cuts.push(h.a0, h.a1);
    const xs = [...new Set(cuts)].sort((p, q) => p - q);
    const put = (b0, b1, c0, c1) => (axis === "x" ? slab(parent, b0, b1, c0, c1, t0, t1, material) : slab(parent, t0, t1, c0, c1, b0, b1, material));
    for (let i = 0; i < xs.length - 1; i++) {
      const b0 = xs[i], b1 = xs[i + 1]; if (b1 - b0 < 1e-4) continue;
      const hole = holes.find((h) => h.a0 <= b0 + 1e-6 && h.a1 >= b1 - 1e-6);
      if (!hole) put(b0, b1, y0, y1);
      else { if (hole.y0 > y0) put(b0, b1, y0, hole.y0); if (hole.y1 < y1) put(b0, b1, hole.y1, y1); }
    }
  };
  // run of geometry along a wall: wall = { axis: "x"|"z", at (plane coordinate), n (±1, into the room) }
  const along = (parent, wall, b0, b1, y0, y1, d0, d1, material, o) =>
    wall.axis === "x" ? slab(parent, b0, b1, y0, y1, wall.at + wall.n * d0, wall.at + wall.n * d1, material, o) : slab(parent, wall.at + wall.n * d0, wall.at + wall.n * d1, y0, y1, b0, b1, material, o);
  const wainscot = (parent, wall, b0, b1, { top = 0.88, field = walnut, trim = walnutDark, pitch = 0.62 } = {}) => {
    along(parent, wall, b0, b1, 0, top, 0, 0.012, field);
    along(parent, wall, b0, b1, 0, 0.15, 0.012, 0.03, trim);
    along(parent, wall, b0, b1, top - 0.055, top, 0.012, 0.045, trim);
    along(parent, wall, b0, b1, top - 0.085, top - 0.055, 0.012, 0.028, field);
    const n = Math.max(1, Math.round((b1 - b0) / pitch)), pw = (b1 - b0) / n;
    for (let i = 0; i < n; i++) {
      const c0 = b0 + i * pw + 0.07, c1 = b0 + (i + 1) * pw - 0.07; if (c1 - c0 < 0.08) continue;
      along(parent, wall, c0, c1, 0.24, top - 0.15, 0.012, 0.022, trim);
      along(parent, wall, c0 + 0.035, c1 - 0.035, 0.275, top - 0.185, 0.022, 0.03, field);
    }
  };

  /* ================================================================== OUTSIDE (sky dome, quad, trees, buildings) ================================================================== */
  const skyU = {
    k: { value: 0 }, sun: { value: new THREE.Vector3(0.4, 0.6, -0.7).normalize() },
    dayTop: { value: new THREE.Color("#4f86c6") }, dayHor: { value: new THREE.Color("#cfe2f0") },
    duskTop: { value: new THREE.Color("#141c44") }, duskMid: { value: new THREE.Color("#7a4a78") }, duskHor: { value: new THREE.Color("#ff8a3d") }
  };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(95, 48, 24), new THREE.ShaderMaterial({
    uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `
      uniform float k; uniform vec3 sun, dayTop, dayHor, duskTop, duskMid, duskHor; varying vec3 vDir;
      float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
      float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
      float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a * vn(p); p *= 2.03; a *= 0.5; } return s; }
      void main(){
        vec3 d = normalize(vDir); float e = clamp(d.y, -0.2, 1.0);
        vec3 day = mix(dayHor, dayTop, pow(clamp(e, 0.0, 1.0), 0.55));
        vec3 dusk = e < 0.18 ? mix(duskHor, duskMid, clamp(e / 0.18, 0.0, 1.0)) : mix(duskMid, duskTop, clamp((e - 0.18) / 0.5, 0.0, 1.0));
        vec3 col = mix(day, dusk, k);
        float sd = max(dot(d, normalize(sun)), 0.0);
        col += mix(vec3(1.0, 0.9, 0.7) * 0.25, vec3(1.0, 0.45, 0.15) * 0.9, k) * pow(sd, 8.0);
        col += mix(vec3(1.0, 0.95, 0.85), vec3(1.0, 0.6, 0.3), k) * pow(sd, 400.0) * 3.0;
        vec2 uv = d.xz / max(d.y + 0.25, 0.05) * 1.6;
        float c = smoothstep(0.52, 0.8, fbm(uv + vec2(3.0, 1.0))) * smoothstep(0.0, 0.25, e);
        vec3 cloud = mix(vec3(1.0), mix(vec3(1.0, 0.62, 0.45), vec3(0.45, 0.32, 0.45), clamp(e * 2.0, 0.0, 1.0)), k);
        col = mix(col, cloud, c * 0.75);
        gl_FragColor = vec4(col, 1.0);
      }`
  }));
  sky.position.set(4, 0, 6); sky.renderOrder = -10; G.outside.add(sky);
  const GROUND_Y = -3.5;
  const ground = new THREE.Mesh(new THREE.CircleGeometry(92, 48), new THREE.MeshStandardMaterial({ map: tiled(noiseTexture("#5d7a3c", "20,40,10", 15, 512, 12000, 0.2), 3), roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.position.set(4, GROUND_Y, 6); ground.receiveShadow = true; G.outside.add(ground);
  // the building we are in (stone, below the floors) so a downward glance out of a window sees a facade, not a floating box
  slab(G.outside, -3.6, 11.4, GROUND_Y, -0.1, -6.4, 22.4, mat("#a8977c", { roughness: 0.9 }), { uv: false, shadow: false });
  // paths
  const pathMat = mat("#b8ab90", { roughness: 0.95 });
  slab(G.outside, -40, 50, GROUND_Y, GROUND_Y + 0.02, -12.5, -10.5, pathMat, { uv: false, shadow: false });
  slab(G.outside, 18, 20, GROUND_Y, GROUND_Y + 0.02, -40, 50, pathMat, { uv: false, shadow: false });
  // campus buildings with lit windows for dusk
  const windowsMask = (seed, lit) => canvasTexture(1024, 512, (g, w, h) => {
    const r = rng(seed);
    g.fillStyle = lit ? "#000" : "#9a5a3e"; g.fillRect(0, 0, w, h);
    if (!lit) for (let y = 0; y < h; y += 6) for (let x = (y / 6) % 2 ? 0 : 10; x < w; x += 20) { g.fillStyle = `rgba(${r() < 0.5 ? "60,25,15" : "200,120,90"},${0.1 + r() * 0.15})`; g.fillRect(x, y, 19, 5); }
    for (let row = 0; row < 4; row++) for (let col = 0; col < 16; col++) {
      const x = 22 + col * 63, y = 40 + row * 118;
      if (lit) { if (r() < 0.55) { g.fillStyle = r() < 0.5 ? "#ffd08a" : "#ffe7b8"; g.fillRect(x, y, 34, 70); } }
      else { g.fillStyle = "#e8dcc4"; g.fillRect(x - 4, y - 4, 42, 78); g.fillStyle = "#3a4656"; g.fillRect(x, y, 34, 70); g.fillStyle = "rgba(190,215,235,0.35)"; g.fillRect(x, y, 34, 30); g.fillStyle = "#e8dcc4"; g.fillRect(x + 15, y, 4, 70); g.fillRect(x, y + 34, 34, 4); }
    }
    if (!lit) { g.fillStyle = "#d9cdb4"; g.fillRect(0, h - 22, w, 22); g.fillRect(0, 0, w, 14); }
  });
  const buildingMats = [];
  const building = (x, z, w, h, d, ry, seed) => {
    const m = new THREE.MeshStandardMaterial({ map: windowsMask(seed, false), emissiveMap: windowsMask(seed + 1, true), emissive: "#ffffff", emissiveIntensity: 0, roughness: 0.9 });
    m.map.wrapS = THREE.RepeatWrapping; m.map.repeat.set(w / 24, 1); m.emissiveMap.wrapS = THREE.RepeatWrapping; m.emissiveMap.repeat.set(w / 24, 1);
    buildingMats.push(m);
    const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [m, m, mat("#5a4a40"), mat("#5a4a40"), m, m]);
    b.position.set(x, GROUND_Y + h / 2, z); b.rotation.y = ry; G.outside.add(b);
    const roof = new THREE.Mesh(new THREE.CylinderGeometry(0.01, d * 0.6, 4, 4, 1), mat("#4a4f5a", { roughness: 0.8 }));
    roof.rotation.y = Math.PI / 4; roof.scale.set(w / d * 1.0, 1, 1); roof.position.set(x, GROUND_Y + h + 2, z); roof.rotation.y = ry + Math.PI / 4; G.outside.add(roof);
    return b;
  };
  building(-6, -32, 34, 9.5, 10, 0, 101);
  // exterior face of the corridor wing that sits behind the office (seen through the office window)
  {
    const m = new THREE.MeshStandardMaterial({ map: windowsMask(111, false), emissiveMap: windowsMask(112, true), emissive: "#ffffff", emissiveIntensity: 0, roughness: 0.9 });
    m.map.wrapS = m.emissiveMap.wrapS = THREE.RepeatWrapping; buildingMats.push(m);
    const wing = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 7.6), m); wing.position.set(3.18, 0.3, -4.8); wing.rotation.y = -Math.PI / 2; G.outside.add(wing);
    slab(G.outside, 3.0, 6.4, 3.3, 3.75, -6.5, -3.2, mat("#8a7a66", { roughness: 0.9 }), { uv: false, shadow: false });   // parapet over the wing
    slab(G.outside, -3.6, 3.4, 3.3, 3.6, -3.45, -3.2, mat("#8a7a66", { roughness: 0.9 }), { uv: false, shadow: false });   // cornice over the office window
  }
  building(26, -34, 22, 16, 10, 0.25, 103);
  building(46, 14, 30, 8, 10, Math.PI / 2, 105);       // low skyline outside the exam-hall windows so the sky reads above it
  building(44, 36, 20, 7, 10, Math.PI / 2 + 0.3, 107);
  // clock tower peeking over the roofs
  slab(G.outside, 9, 13, GROUND_Y, 18, -40, -36, mat("#9a6a4e", { roughness: 0.9 }), { uv: false, shadow: false });
  const towerFace = new THREE.Mesh(new THREE.CircleGeometry(1.3, 32), mat("#efe6cc", { emissive: "#ffe6b0", emissiveIntensity: 0.05 })); towerFace.position.set(11, 15, -35.98); G.outside.add(towerFace);
  const towerRoof = new THREE.Mesh(new THREE.ConeGeometry(3.2, 5, 4), mat("#3e4a52")); towerRoof.rotation.y = Math.PI / 4; towerRoof.position.set(11, 20.5, -38); G.outside.add(towerRoof);
  // trees
  const treeMats = [mat("#3b6a2c", { flatShading: true, roughness: 0.85 }), mat("#4d7d33", { flatShading: true, roughness: 0.85 }), mat("#5f8a3a", { flatShading: true, roughness: 0.85 })];
  const tree = (x, z, s, seed) => {
    const r = rng(seed); const g = new THREE.Group(); g.position.set(x, GROUND_Y, z); g.scale.setScalar(s); G.outside.add(g);
    cyl(g, 0.18, 0.3, 4.2, mat("#4a3524"), 0, 2.1, 0, 7, { shadow: false });
    for (let i = 0; i < 6; i++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.3 + r() * 0.9, 0), treeMats[i % 3]); b.position.set((r() - 0.5) * 2.4, 4.6 + r() * 2.2, (r() - 0.5) * 2.4); b.rotation.set(r() * 3, r() * 3, 0); g.add(b); }
    return g;
  };
  [[-7, -12, 1.0], [-3.5, -19, 0.9], [9.5, -19, 0.75], [12, -21, 1.1], [16, -13, 1.0], [-12, -16, 1.2], [3.5, -23, 0.8], [20, -18, 1.2], [-18, -12, 1.2],
   [24, 3, 1.0], [30, 9.5, 1.0], [26, 15.5, 0.85], [32, 21, 1.1], [24, 28, 1.0], [27, -1, 1.2], [36, 17, 1.0], [-8, -24, 1.4]].forEach(([x, z, s], i) => tree(x, z, s, i + 3));
  // old lamp posts along the path (glow at dusk)
  const lampGlass = mat("#fff2c8", { emissive: "#ffcf7a", emissiveIntensity: 0 });
  for (const x of [-10, -3, 4, 11]) { cyl(G.outside, 0.06, 0.08, 3.6, iron, x, GROUND_Y + 1.8, -10.2, 8, { shadow: false }); sphere(G.outside, 0.22, lampGlass, x, GROUND_Y + 3.8, -10.2); }

  /* ================================================================== OFFICE ================================================================== */
  const O = G.office;
  const officeFloor = new THREE.MeshStandardMaterial({ map: tiled(floorPlanks(11, [150, 96, 56], "55,28,10"), 2), roughness: 0.38 });
  slab(O, -3.4, 3.3, -0.1, 0, -3.2, 3.2, officeFloor, { uv: true, shadow: false });
  const wallpaper = new THREE.MeshStandardMaterial({ map: tiled(wallpaperTexture(), 0.55), roughness: 0.88 });
  const ow = (x0, x1, y0, y1, z0, z1) => slab(O, x0, x1, y0, y1, z0, z1, wallpaper);
  ow(-3.4, -3.2, 0, 3.1, -3.2, 3.2);                // left (chalkboard)
  holedWall(O, "x", -3.2, -3.0, -3.2, 3.2, 0, 3.1, [{ a0: 0.8, a1: 2.6, y0: 1.0, y1: 2.5 }], wallpaper);   // back (window)
  ow(-3.2, 3.2, 0, 3.1, 3.0, 3.2);                  // front
  slab(O, -3.4, 3.3, 3.1, 3.3, -3.2, 3.2, plaster);  // ceiling
  // crown moulding + ceiling beams
  const crown = (wall, b0, b1) => { along(O, wall, b0, b1, 2.98, 3.1, 0, 0.07, walnutDark); along(O, wall, b0, b1, 2.94, 2.98, 0, 0.04, walnut); };
  crown({ axis: "z", at: -3.2, n: 1 }, -3.0, 3.0); crown({ axis: "z", at: 3.2, n: -1 }, -3.0, 3.0); crown({ axis: "x", at: 3.0, n: -1 }, -3.2, 3.2); crown({ axis: "x", at: -3.0, n: 1 }, -3.2, 3.2);
  for (const z of [-1.0, 1.05]) { slab(O, -3.2, 3.2, 2.9, 3.1, z - 0.11, z + 0.11, walnutDark); slab(O, -3.2, 3.2, 2.87, 2.9, z - 0.08, z + 0.08, walnut); }
  // wainscot on every visible wall
  wainscot(O, { axis: "z", at: -3.2, n: 1 }, -3.0, 3.0);
  wainscot(O, { axis: "x", at: 3.0, n: -1 }, -3.2, 3.2);
  wainscot(O, { axis: "z", at: 3.2, n: -1 }, -3.0, 0.8);
  wainscot(O, { axis: "z", at: 3.2, n: -1 }, 2.0, 3.0);
  wainscot(O, { axis: "x", at: -3.0, n: 1 }, -2.0, -1.2);
  wainscot(O, { axis: "x", at: -3.0, n: 1 }, 0.42, 3.2, { pitch: 0.7 });

  /* ---------- window, sill, curtains, radiator ---------- */
  const WIN = { x0: 0.84, x1: 2.56, y0: 1.0, y1: 2.46 };
  slab(O, 0.8, 0.84, 1.0, 2.5, -3.2, -3.0, walnut); slab(O, 2.56, 2.6, 1.0, 2.5, -3.2, -3.0, walnut); slab(O, 0.8, 2.6, 2.46, 2.5, -3.2, -3.0, walnut);
  // sash frame and muntins (outside face at z -3.13..-3.08)
  const sash = mat("#3b2416", { roughness: 0.5 });
  slab(O, 0.84, 2.56, 1.0, 1.06, -3.14, -3.07, sash); slab(O, 0.84, 2.56, 2.40, 2.46, -3.14, -3.07, sash);
  slab(O, 0.84, 0.9, 1.0, 2.46, -3.14, -3.07, sash); slab(O, 2.5, 2.56, 1.0, 2.46, -3.14, -3.07, sash);
  slab(O, 0.84, 2.56, 1.70, 1.76, -3.15, -3.06, sash);
  for (const x of [1.4, 2.0]) slab(O, x - 0.014, x + 0.014, 1.0, 2.46, -3.13, -3.09, sash);
  for (const y of [1.38, 2.08]) slab(O, 0.84, 2.56, y - 0.012, y + 0.012, -3.13, -3.09, sash);
  const pane = new THREE.Mesh(new THREE.PlaneGeometry(WIN.x1 - WIN.x0, WIN.y1 - WIN.y0), glassMat); pane.position.set(1.7, 1.73, -3.11); O.add(pane);
  // casing + stool + apron
  slab(O, 0.68, 0.8, 0.9, 2.62, -3.0, -2.97, walnutDark); slab(O, 2.6, 2.72, 0.9, 2.62, -3.0, -2.97, walnutDark); slab(O, 0.68, 2.72, 2.5, 2.64, -3.0, -2.965, walnutDark);
  slab(O, 0.64, 2.76, 0.985, 1.03, -3.2, -2.85, walnut); slab(O, 0.72, 2.68, 0.9, 0.985, -3.0, -2.975, walnutDark);
  // sill clutter: potted succulent + stacked books
  cyl(O, 0.06, 0.05, 0.1, terracotta, 2.3, 1.08, -2.95, 14); for (let i = 0; i < 7; i++) { const l = new THREE.Mesh(new THREE.ConeGeometry(0.025, 0.12, 4), leafGreen2); l.position.set(2.3 + Math.cos(i) * 0.03, 1.17, -2.95 + Math.sin(i) * 0.03); l.rotation.set(Math.sin(i) * 0.5, 0, Math.cos(i) * 0.5); O.add(l); }
  [["#6b1f1a", 0.035], ["#1f3349", 0.03], ["#24402c", 0.04]].forEach(([c, t], i) => box(O, 0.24 - i * 0.02, t, 0.17, mat(c, { roughness: 0.6 }), 1.0 + i * 0.01, 1.03 + t / 2 + [0, 0.035, 0.065][i], -2.93, { ry: (i - 1) * 0.12 }));
  // curtains on a brass rod
  cyl(O, 0.014, 0.014, 2.75, brass, 1.7, 2.78, -2.88, 10).rotation.z = Math.PI / 2;
  for (const x of [0.325, 3.075]) sphere(O, 0.032, brass, x, 2.78, -2.88, 12);
  const velvet = mat("#5a1a1e", { roughness: 0.92, side: THREE.DoubleSide });
  const curtain = (x0, x1, seed) => {
    const geo = new THREE.PlaneGeometry(x1 - x0, 2.66, 40, 8); const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) { const u = (p.getX(i) + (x1 - x0) / 2) / (x1 - x0), y = p.getY(i); p.setZ(i, Math.sin(u * TAU * 4.5 + seed) * 0.035 * (1 + (1.33 - y) * 0.1)); }
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, velvet); m.position.set((x0 + x1) / 2, 0.12 + 1.33, -2.89); m.castShadow = true; m.receiveShadow = true; O.add(m);
    for (let k = 0; k < 6; k++) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.005, 6, 12), brass); ring.position.set(x0 + (k + 0.5) * (x1 - x0) / 6, 2.78, -2.88); O.add(ring); }
  };
  curtain(0.44, 0.82, 0); curtain(2.58, 2.96, 1.7);
  solid(0.44, -3.0, 0.82, -2.82, 2.8); solid(2.58, -3.0, 2.96, -2.82, 2.8);
  // cast-iron radiator under the window
  const radPaint = mat("#b5ab98", { roughness: 0.55, metalness: 0.3 });
  for (let i = 0; i < 18; i++) { const x = 1.05 + i * 0.075; slab(O, x - 0.022, x + 0.022, 0.13, 0.74, -2.97, -2.85, radPaint, { uv: false }); }
  slab(O, 1.0, 2.38, 0.16, 0.2, -2.94, -2.88, radPaint, { uv: false }); slab(O, 1.0, 2.38, 0.66, 0.7, -2.94, -2.88, radPaint, { uv: false });
  for (const x of [1.06, 2.32]) slab(O, x - 0.02, x + 0.02, 0, 0.13, -2.95, -2.87, radPaint, { uv: false });
  cyl(O, 0.018, 0.018, 0.2, steel, 2.45, 0.1, -2.92, 8);
  solid(1.0, -3.0, 2.4, -2.84, 0.75);

  /* ---------- bookcases full of law books ---------- */
  const atlas = bookAtlas();
  const bookMat = new THREE.MeshStandardMaterial({ map: atlas.texture, roughness: 0.62 });
  const bookcase = (x0, x1, seed) => {
    const r = rng(seed), zb = -3.0, zf = -2.66, geos = [];
    const sideT = 0.035;
    const shelfYs = [0.1, 0.46, 0.82, 1.18, 1.54, 1.9, 2.26, 2.62];
    const sections = Math.max(1, Math.round((x1 - x0) / 0.9)); const sw = (x1 - x0) / sections;
    slab(O, x0, x1, 0, 0.1, zb, zf - 0.03, walnutDark);                               // plinth
    slab(O, x0, x1, 0.1, 2.95, zb, zb + 0.015, walnutDark);                          // back
    slab(O, x0 - 0.02, x1 + 0.02, 2.95, 3.1, zb, zf + 0.05, walnutDark);             // cornice
    slab(O, x0 - 0.01, x1 + 0.01, 2.9, 2.95, zb, zf + 0.025, walnut);
    for (let s = 0; s <= sections; s++) { const x = x0 + s * sw; slab(O, Math.max(x0, x - sideT / 2 - (s === 0 ? 0 : 0)), Math.min(x1, x + sideT / 2) + (s === 0 ? sideT / 2 : 0) - (s === sections ? sideT / 2 : 0), 0, 2.95, zb, zf, walnut); }
    for (const y of shelfYs) for (let s = 0; s < sections; s++) slab(O, x0 + s * sw + sideT / 2, x0 + (s + 1) * sw - sideT / 2, y - 0.024, y, zb + 0.015, zf, walnut);
    for (let s = 0; s < sections; s++) slab(O, x0 + s * sw, x0 + (s + 1) * sw, 2.62, 2.9, zf - 0.02, zf, walnutDark);
    const addBook = (t, h, d, x, y, z, rz = 0, ry = 0, idx = Math.floor(r() * atlas.count)) => {
      const g = new THREE.BoxGeometry(t, h, d); const c = atlas.cell(idx); const uv = g.attributes.uv;
      const rects = [c.side, c.side, atlas.pages, atlas.pages, c.spine, c.side];
      for (let f = 0; f < 6; f++) { const [u0, v0, u1, v1] = rects[f]; for (let j = 0; j < 4; j++) { const i = f * 4 + j; uv.setXY(i, u0 + uv.getX(i) * (u1 - u0), v0 + uv.getY(i) * (v1 - v0)); } }
      g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, ry, rz)), new THREE.Vector3(1, 1, 1)));
      geos.push(g);
    };
    const deco = [];
    for (let si = 0; si < shelfYs.length - 1; si++) for (let s = 0; s < sections; s++) {
      const y = shelfYs[si], room = shelfYs[si + 1] - y - 0.03, a = x0 + s * sw + sideT / 2 + 0.008, b = x0 + (s + 1) * sw - sideT / 2 - 0.008;
      let x = a, run = 0, runIdx = 0, runH = 0;
      while (x < b - 0.03) {
        const q = r();
        if (q < 0.05 && b - x > 0.2 && x > a + 0.05) { x += 0.06 + r() * 0.1; continue; }
        if (q < 0.12 && b - x > 0.3) {
          // a few books lying flat
          const n = 2 + Math.floor(r() * 3); let yy = y; const L = 0.2 + r() * 0.06;
          for (let k = 0; k < n; k++) { const t = 0.03 + r() * 0.03; addBook(t, L - k * 0.01, 0.19 + r() * 0.03, x + L / 2 + (r() - 0.5) * 0.02, yy + t / 2, zf - 0.11 - r() * 0.02, Math.PI / 2, (r() - 0.5) * 0.12); yy += t; }
          if (r() < 0.35 && yy - y < room - 0.12) deco.push([x + L / 2, yy, zf - 0.12]);
          x += L + 0.02; continue;
        }
        if (run <= 0) { run = r() < 0.25 ? 4 + Math.floor(r() * 6) : 1; runIdx = Math.floor(r() * atlas.count); runH = Math.min(room, 0.22 + r() * 0.1); }
        const t = run > 1 ? 0.045 : 0.022 + r() * 0.04, h = run > 1 ? runH : Math.min(room, 0.19 + r() * 0.12), d = 0.17 + r() * 0.06;
        const idx = run > 1 ? (runIdx + (5 - run)) % atlas.count : Math.floor(r() * atlas.count);
        run--;
        if (x + t > b) break;
        if (q > 0.93 && b - x > 0.12 && run <= 0) {
          // leaning book resting against the next one
          const ang = 0.12 + r() * 0.22, px = x + t * Math.cos(ang);
          addBook(t, h, d, px - (t / 2) * Math.cos(ang) + (h / 2) * Math.sin(ang), y + (t / 2) * Math.sin(ang) + (h / 2) * Math.cos(ang), zf - d / 2 - 0.01, -ang, 0, idx);
          x = px + h * Math.sin(ang) - 0.004; continue;
        }
        addBook(t, h, d, x + t / 2, y + h / 2, zf - d / 2 - 0.005 - r() * 0.02, 0, (r() - 0.5) * 0.04, idx);
        x += t + 0.0015;
      }
    }
    const books = new THREE.Mesh(mergeGeometries(geos), bookMat); books.castShadow = true; books.receiveShadow = true; O.add(books);
    solid(x0, zb, x1, zf + 0.05, 3.1);
    return deco;
  };
  const deco = [...bookcase(-3.2, -2.0, 7), ...bookcase(-1.2, 0.42, 19)];
  // shelf ornaments on top of some flat stacks: little brass busts, a candle, a tiny globe
  deco.slice(0, 6).forEach(([x, y, z], i) => {
    if (i % 3 === 0) { cyl(O, 0.025, 0.03, 0.03, walnutDark, x, y + 0.015, z, 10); sphere(O, 0.03, brass, x, y + 0.075, z, 12); cyl(O, 0.02, 0.035, 0.04, brass, x, y + 0.045, z, 10); }
    else if (i % 3 === 1) { cyl(O, 0.03, 0.035, 0.015, brass, x, y + 0.008, z, 12); cyl(O, 0.012, 0.012, 0.09, mat("#efe6d0"), x, y + 0.06, z, 10); }
    else { sphere(O, 0.04, mat("#7a6a48", { roughness: 0.6 }), x, y + 0.07, z, 14); cyl(O, 0.006, 0.02, 0.03, brass, x, y + 0.015, z, 8); }
  });
  // scales of justice on the left bookcase
  (() => {
    const g = new THREE.Group(); g.position.set(-2.62, 1.54, -2.78); O.add(g);
    cyl(g, 0.05, 0.06, 0.02, walnutDark, 0, 0.01, 0, 14); cyl(g, 0.007, 0.007, 0.24, brass, 0, 0.13, 0, 8);
    const beam = cyl(g, 0.005, 0.005, 0.22, brass, 0, 0.245, 0, 6); beam.rotation.z = Math.PI / 2;
    for (const sx of [-1, 1]) { cyl(g, 0.0015, 0.0015, 0.1, brass, sx * 0.11, 0.195, 0, 4); const pan = new THREE.Mesh(new THREE.SphereGeometry(0.035, 14, 6, 0, TAU, Math.PI / 2, Math.PI / 2), mat("#c9a04a", { metalness: 0.9, roughness: 0.3, side: THREE.DoubleSide })); pan.position.set(sx * 0.11, 0.17, 0); g.add(pan); }
  })();

  /* ---------- back-wall gap: credenza, diplomas, CLOCK ---------- */
  slab(O, -1.96, -1.24, 0, 0.06, -2.98, -2.62, walnutDark);
  slab(O, -1.96, -1.24, 0.06, 0.74, -3.0, -2.6, walnut);
  slab(O, -1.98, -1.22, 0.74, 0.78, -3.0, -2.58, walnutDark);
  for (const [y0, y1] of [[0.1, 0.4], [0.44, 0.7]]) { slab(O, -1.92, -1.28, y0, y1, -2.6, -2.588, walnutDark); box(O, 0.1, 0.014, 0.014, brass, -1.6, (y0 + y1) / 2, -2.58); }
  solid(-1.98, -3.0, -1.22, -2.58, 0.78);
  // decanter + glasses on the credenza
  const crystal = new THREE.MeshStandardMaterial({ color: "#e8d9b8", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.45 });
  const whisky = mat("#9a5a1c", { roughness: 0.15, transparent: true, opacity: 0.85 });
  box(O, 0.34, 0.012, 0.22, brass, -1.6, 0.786, -2.8);
  cyl(O, 0.05, 0.055, 0.16, crystal, -1.7, 0.872, -2.8, 16); cyl(O, 0.047, 0.052, 0.09, whisky, -1.7, 0.84, -2.8, 16); cyl(O, 0.018, 0.03, 0.05, crystal, -1.7, 0.975, -2.8, 12); sphere(O, 0.028, crystal, -1.7, 1.02, -2.8, 12);
  for (const x of [-1.52, -1.44]) { cyl(O, 0.03, 0.026, 0.07, crystal, x, 0.827, -2.76, 14); }
  framed(O, 0.42, 0.33, diplomaTexture("Harold J. Whitmore", "Juris Doctor", 3), -1.6, 1.32, -2.995, 0, { frame: walnutDark, border: 0.035, depth: 0.025 });
  framed(O, 0.42, 0.33, diplomaTexture("Harold J. Whitmore", "Magister Legum", 4), -1.6, 1.86, -2.995, 0, { frame: gilt, border: 0.035, depth: 0.025 });
  // the wall clock
  const CLOCK = new THREE.Vector3(-1.6, 2.55, -2.93);
  const clockFace = canvasTexture(1024, 1024, (g, w, h) => {
    const c = w / 2;
    const bg = g.createRadialGradient(c, c, 50, c, c, c); bg.addColorStop(0, "#f7f0dc"); bg.addColorStop(1, "#e2d4b0"); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#2a2018"; g.lineWidth = 6; g.beginPath(); g.arc(c, c, 470, 0, TAU); g.stroke(); g.lineWidth = 2; g.beginPath(); g.arc(c, c, 395, 0, TAU); g.stroke();
    for (let i = 0; i < 60; i++) { const a = (i / 60) * TAU; g.lineWidth = i % 5 ? 3 : 9; g.beginPath(); g.moveTo(c + Math.sin(a) * 455, c - Math.cos(a) * 455); g.lineTo(c + Math.sin(a) * (i % 5 ? 430 : 405), c - Math.cos(a) * (i % 5 ? 430 : 405)); g.stroke(); }
    g.fillStyle = "#1e1812"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "700 96px 'Times New Roman', serif";
    ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"].forEach((t, i) => { const a = (i / 12) * TAU; g.save(); g.translate(c + Math.sin(a) * 325, c - Math.cos(a) * 325); g.rotate(a); g.fillText(t, 0, 0); g.restore(); });
    g.font = "italic 44px Georgia, serif"; g.fillText("Tempus Fugit", c, c + 170); g.font = "28px Georgia, serif"; g.fillText("WHITMORE & SONS · LONDON", c, c - 170);
  });
  cyl(O, 0.215, 0.215, 0.06, walnutDark, CLOCK.x, CLOCK.y, -2.97, 40).rotation.x = Math.PI / 2;
  const bezel = new THREE.Mesh(new THREE.TorusGeometry(0.196, 0.014, 10, 48), brass); bezel.position.set(CLOCK.x, CLOCK.y, -2.935); O.add(bezel);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.19, 48), new THREE.MeshStandardMaterial({ map: clockFace, roughness: 0.6 })); face.position.copy(CLOCK); O.add(face);
  const handShape = (len, wid, tail) => { const s = new THREE.Shape(); s.moveTo(-wid * 0.5, -tail); s.lineTo(wid * 0.5, -tail); s.lineTo(wid * 0.6, len * 0.7); s.lineTo(0, len); s.lineTo(-wid * 0.6, len * 0.7); s.closePath(); return new THREE.ExtrudeGeometry(s, { depth: 0.003, bevelEnabled: false }); };
  const handMat = mat("#151210", { metalness: 0.5, roughness: 0.4 });
  const hourHand = new THREE.Mesh(handShape(0.105, 0.016, 0.025), handMat); hourHand.position.set(CLOCK.x, CLOCK.y, CLOCK.z + 0.004); O.add(hourHand);
  const minuteHand = new THREE.Mesh(handShape(0.155, 0.01, 0.03), handMat); minuteHand.position.set(CLOCK.x, CLOCK.y, CLOCK.z + 0.009); O.add(minuteHand);
  sphere(O, 0.01, brass, CLOCK.x, CLOCK.y, CLOCK.z + 0.014, 10);
  function setClock(hours) {
    const hm = ((hours % 12) + 12) % 12, m = ((hours % 1) + 1) % 1;
    hourHand.rotation.z = -(hm / 12) * TAU; minuteHand.rotation.z = -m * TAU;
  }
  setClock(14.0);

  /* ---------- right-back corner + right wall ---------- */
  // filing cabinet by the right wall
  slab(O, 2.72, 3.2, 0, 1.28, -0.95, -0.4, walnut);
  slab(O, 2.7, 3.2, 1.28, 1.31, -0.97, -0.38, walnutDark);
  for (let i = 0; i < 4; i++) { const y0 = 0.06 + i * 0.305; slab(O, 2.705, 2.72, y0, y0 + 0.28, -0.92, -0.43, walnutDark); box(O, 0.012, 0.03, 0.1, brass, 2.698, y0 + 0.2, -0.675); box(O, 0.008, 0.035, 0.07, paper, 2.699, y0 + 0.24, -0.675); }
  solid(2.7, -0.97, 3.2, -0.38, 1.31);
  // box files and a trophy on top
  ["#2a3a5a", "#6b1f1a", "#2f4a32"].forEach((c, i) => box(O, 0.08, 0.3, 0.26, mat(c, { roughness: 0.7 }), 2.95, 1.46, -0.85 + i * 0.09));
  cyl(O, 0.04, 0.05, 0.05, walnutDark, 2.95, 1.335, -0.5, 12); cyl(O, 0.012, 0.012, 0.08, gilt, 2.95, 1.4, -0.5, 8); const cup = cyl(O, 0.05, 0.02, 0.08, gilt, 2.95, 1.48, -0.5, 16); cup.material = gilt;
  // visitor chair against the right wall, facing the room
  const woodChair = (parent, x, z, ry, seat = leatherRed) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; parent.add(g);
    for (const [lx, lz] of [[-0.21, 0.2], [0.21, 0.2], [-0.21, -0.2], [0.21, -0.2]]) box(g, 0.04, 0.45, 0.04, walnut, lx, 0.225, lz);
    box(g, 0.48, 0.05, 0.46, walnutDark, 0, 0.46, 0); box(g, 0.44, 0.06, 0.42, seat, 0, 0.51, 0.005);
    for (const lx of [-0.21, 0.21]) box(g, 0.045, 0.55, 0.045, walnut, lx, 0.76, -0.205);
    box(g, 0.46, 0.14, 0.035, walnutDark, 0, 0.98, -0.21); box(g, 0.36, 0.28, 0.03, seat, 0, 0.78, -0.2);
    for (const lx of [-0.24, 0.24]) { box(g, 0.05, 0.035, 0.38, walnut, lx, 0.69, -0.02); box(g, 0.03, 0.2, 0.03, walnut, lx, 0.58, 0.14); }
    return g;
  };
  woodChair(O, 2.62, -1.8, -Math.PI / 2);
  solid(2.36, -2.06, 2.9, -1.54, 1.05);
  framed(O, 0.85, 0.6, paintedLandscape(4), 3.195, 1.78, -1.75, -Math.PI / 2, { border: 0.06, depth: 0.045 });
  // small side table + reading lamp prop by the visitor chair
  cyl(O, 0.2, 0.2, 0.025, walnut, 2.9, 0.6, -2.42, 24); cyl(O, 0.025, 0.04, 0.58, walnutDark, 2.9, 0.3, -2.42, 10); cyl(O, 0.14, 0.16, 0.03, walnutDark, 2.9, 0.015, -2.42, 18);
  box(O, 0.16, 0.04, 0.22, mat("#24402c", { roughness: 0.6 }), 2.88, 0.633, -2.44, { ry: 0.3 });
  solid(2.68, -2.64, 3.12, -2.2, 0.62);

  /* ---------- left wall: CHALKBOARD ---------- */
  const BOARD = { x: -3.13, z0: -1.6, z1: 1.6, y0: 0.95, y1: 2.2 };
  const BW = 3072, BH = 1200;                                    // 960 px per metre
  const boardCanvas = document.createElement("canvas"); boardCanvas.width = BW; boardCanvas.height = BH;
  const bctx = boardCanvas.getContext("2d");
  const baseCanvas = document.createElement("canvas"); baseCanvas.width = BW; baseCanvas.height = BH;
  const CHALK_FONT = "'Ink Free', 'Segoe Print', 'Comic Sans MS', cursive";
  (() => {
    const g = baseCanvas.getContext("2d"), r = rng(8);
    g.fillStyle = "#1f2c26"; g.fillRect(0, 0, BW, BH);
    for (let i = 0; i < 40000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "200,220,210"},${r() * 0.05})`; g.fillRect(r() * BW, r() * BH, 2 + r() * 3, 2 + r() * 3); }
    // the old half-erased diagram (offer -> acceptance -> contract)
    // (kept to the right-hand part of the board, away from the three lines written at z +0.95..-0.35)
    g.save(); g.globalAlpha = 0.22; g.strokeStyle = "#e9e6da"; g.fillStyle = "#e9e6da"; g.lineWidth = 8; g.lineCap = "round"; g.font = `64px ${CHALK_FONT}`; g.textAlign = "center"; g.textBaseline = "middle";
    const node = (x, y, wd, label) => { g.strokeRect(x - wd / 2, y - 55, wd, 110); g.fillText(label, x, y); };
    node(2500, 260, 400, "OFFER"); node(2500, 560, 520, "ACCEPTANCE"); node(2500, 860, 480, "CONTRACT");
    const arrow = (x, y0, y1) => { g.beginPath(); g.moveTo(x, y0); g.lineTo(x, y1); g.lineTo(x - 26, y1 - 36); g.moveTo(x, y1); g.lineTo(x + 26, y1 - 36); g.stroke(); };
    arrow(2500, 320, 500); arrow(2500, 620, 800);
    g.font = `52px ${CHALK_FONT}`; g.fillText("+ consideration?", 2860, 710); g.beginPath(); g.ellipse(2500, 860, 300, 120, 0, 0, TAU); g.stroke();
    g.font = `50px ${CHALK_FONT}`; g.fillText("Carlill v Carbolic Smoke Ball (1893)", 1250, 1110);
    g.textAlign = "left"; g.fillText("— intention to create legal relations", 2050, 1090);
    g.restore();
    // eraser swipes over it
    for (let i = 0; i < 26; i++) {
      const x = r() * BW, y = 200 + r() * (BH - 260), wd = 380 + r() * 700, hh = 90 + r() * 90;
      const gr = g.createLinearGradient(x, y, x, y + hh); gr.addColorStop(0, "rgba(31,44,38,0)"); gr.addColorStop(0.5, `rgba(31,44,38,${0.65 + r() * 0.3})`); gr.addColorStop(1, "rgba(31,44,38,0)");
      g.fillStyle = gr; g.save(); g.translate(x, y); g.rotate((r() - 0.5) * 0.25); g.fillRect(-wd / 2, 0, wd, hh); g.restore();
    }
    // chalk dust haze + smudges
    for (let i = 0; i < 30; i++) { const x = r() * BW, y = r() * BH, rr = 120 + r() * 380; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, `rgba(220,230,220,${0.04 + r() * 0.06})`); gr.addColorStop(1, "rgba(220,230,220,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    for (let i = 0; i < 14; i++) { g.strokeStyle = `rgba(230,235,225,${0.05 + r() * 0.06})`; g.lineWidth = 60 + r() * 60; g.lineCap = "round"; g.beginPath(); const x = r() * BW, y = r() * BH; g.moveTo(x, y); g.quadraticCurveTo(x + 200, y + (r() - 0.5) * 120, x + 500 + r() * 400, y + (r() - 0.5) * 80); g.stroke(); }
    g.fillStyle = "rgba(235,235,225,0.10)"; g.fillRect(0, BH - 60, BW, 60);
  })();
  const LINES = ["1. NO SENSE  +  LEGAL", "2. SENSE  +  ILLEGAL", "3. NO SENSE  +  ILLEGAL"];
  // lines are short and low enough that a writer standing at x≈-2.78 can reach them: z +0.95 → about -0.35
  const LINE_Y = [1.78, 1.5, 1.22], START_Z = 0.95, END_Z = -0.35;
  const pxOfZ = (z) => ((BOARD.z1 - z) / (BOARD.z1 - BOARD.z0)) * BW;
  const pyOfY = (y) => ((BOARD.y1 - y) / (BOARD.y1 - BOARD.y0)) * BH;
  const lines = LINES.map((text, i) => {
    const c = document.createElement("canvas"); c.width = BW; c.height = 260; const g = c.getContext("2d"), r = rng(50 + i);
    const maxW = pxOfZ(END_Z) - pxOfZ(START_Z);
    let fs = 170; g.font = `${fs}px ${CHALK_FONT}`; while (g.measureText(LINES[2]).width > maxW && fs > 60) { fs -= 2; g.font = `${fs}px ${CHALK_FONT}`; }   // same size for all three lines
    const x0 = pxOfZ(START_Z), cy = 130;
    g.textBaseline = "middle"; g.lineJoin = "round";
    // chalky stroke: several jittered passes + a solid core
    for (let p = 0; p < 7; p++) { g.fillStyle = `rgba(245,240,226,${p === 6 ? 0.9 : 0.18})`; g.fillText(text, x0 + (r() - 0.5) * 6, cy + (r() - 0.5) * 6 + Math.sin(p) * 2); }
    g.strokeStyle = "rgba(245,240,226,0.5)"; g.lineWidth = 3; g.strokeText(text, x0, cy);
    // grain: knock speckles out of the strokes
    g.globalCompositeOperation = "destination-out";
    for (let k = 0; k < 16000; k++) { g.fillStyle = `rgba(0,0,0,${0.3 + r() * 0.6})`; const s = 1 + r() * 3.5; g.fillRect(r() * BW, r() * c.height, s, s * (0.5 + r())); }
    g.globalCompositeOperation = "source-over";
    // ink extent + per-column centroid (for the chalk tip)
    const data = g.getImageData(0, 0, BW, c.height).data; const col = new Float32Array(BW).fill(-1); let first = BW, last = 0;
    for (let x = 0; x < BW; x += 2) { let s = 0, n = 0; for (let y = 0; y < c.height; y += 3) { const a = data[(y * BW + x) * 4 + 3]; if (a > 60) { s += y; n++; } } if (n > 2) { col[x] = s / n; col[x + 1] = s / n; first = Math.min(first, x); last = Math.max(last, x); } }
    // fill gaps (spaces) by interpolation, smooth
    let prev = cy; for (let x = 0; x < BW; x++) { if (col[x] < 0) col[x] = prev; else prev = col[x]; }
    const sm = new Float32Array(BW); for (let x = 0; x < BW; x++) { let s = 0, n = 0; for (let k = -24; k <= 24; k += 4) { const xx = Math.min(BW - 1, Math.max(0, x + k)); s += col[xx]; n++; } sm[x] = s / n; }
    return { canvas: c, first, last, col: sm, top: pyOfY(LINE_Y[i]) - cy };
  });
  const boardState = [0, 0, 0]; let boardDirty = true;
  const boardTex = new THREE.CanvasTexture(boardCanvas); boardTex.colorSpace = THREE.SRGBColorSpace; boardTex.anisotropy = 8;
  function redrawBoard() {
    bctx.drawImage(baseCanvas, 0, 0);
    lines.forEach((L, i) => {
      const k = boardState[i]; if (k <= 0) return;
      const xe = L.first + (L.last - L.first + 8) * Math.min(1, k);
      bctx.drawImage(L.canvas, 0, 0, Math.max(1, Math.round(xe)), L.canvas.height, 0, L.top, Math.max(1, Math.round(xe)), L.canvas.height);
    });
    boardTex.needsUpdate = true; boardDirty = false;
  }
  redrawBoard();
  const boardMat = new THREE.MeshStandardMaterial({ map: boardTex, roughness: 0.92, emissive: "#ffffff", emissiveMap: boardTex, emissiveIntensity: 0.06 });
  const slate = new THREE.Mesh(new THREE.PlaneGeometry(BOARD.z1 - BOARD.z0, BOARD.y1 - BOARD.y0), boardMat);
  slate.position.set(BOARD.x, (BOARD.y0 + BOARD.y1) / 2, 0); slate.rotation.y = Math.PI / 2; slate.receiveShadow = true; O.add(slate);
  slab(O, -3.2, BOARD.x - 0.002, BOARD.y0, BOARD.y1, BOARD.z0, BOARD.z1, mat("#1a1f1c"), { uv: false, shadow: false });
  // frame
  const fr = 0.06, lip = -3.1;
  slab(O, -3.2, lip, BOARD.y1, BOARD.y1 + fr, BOARD.z0 - fr, BOARD.z1 + fr, walnut); slab(O, -3.2, lip, BOARD.y0 - fr, BOARD.y0, BOARD.z0 - fr, BOARD.z1 + fr, walnut);
  slab(O, -3.2, lip, BOARD.y0, BOARD.y1, BOARD.z0 - fr, BOARD.z0, walnut); slab(O, -3.2, lip, BOARD.y0, BOARD.y1, BOARD.z1, BOARD.z1 + fr, walnut);
  // chalk tray with chalk and an eraser
  slab(O, -3.2, -3.02, BOARD.y0 - fr - 0.02, BOARD.y0 - fr, BOARD.z0 - 0.02, BOARD.z1 + 0.02, walnutDark);
  slab(O, -3.035, -3.02, BOARD.y0 - fr, BOARD.y0 - fr + 0.02, BOARD.z0 - 0.02, BOARD.z1 + 0.02, walnutDark);
  const trayY = BOARD.y0 - fr;
  const chalkWhite = mat("#f4f1e8", { roughness: 0.95 });
  [[0.95, chalkWhite, 0.08], [0.82, chalkWhite, 0.05], [0.3, mat("#f2e27a", { roughness: 0.95 }), 0.07], [-0.4, chalkWhite, 0.035], [-1.1, mat("#f0a6b8", { roughness: 0.95 }), 0.06]].forEach(([z, m, len], i) => { const c = cyl(O, 0.0055, 0.0055, len, m, -3.07, trayY + 0.006, z, 8); c.rotation.x = Math.PI / 2; c.rotation.z = (i - 2) * 0.2; });
  box(O, 0.05, 0.03, 0.13, walnut, -3.08, trayY + 0.015, 1.25, { ry: 0.1 }); box(O, 0.048, 0.012, 0.128, mat("#5a5a5e", { roughness: 1 }), -3.08, trayY + 0.002, 1.25, { ry: 0.1 });
  solid(-3.2, BOARD.z0 - 0.08, -3.035, BOARD.z1 + 0.08, 2.3, 0.85);   // wall-mounted (starts at y 0.85); floor in front is clear
  // CONTRACT LAW plaque above the board
  const plaqueTex = textCanvas(1536, 256, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, "#d9b465"); bg.addColorStop(0.5, "#f0d98f"); bg.addColorStop(1, "#b88f3e"); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#6b4a1a"; g.lineWidth = 8; g.strokeRect(18, 18, w - 36, h - 36);
    g.fillStyle = "#2a1a0c"; g.font = "700 140px 'Times New Roman', Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText("CONTRACT  LAW", w / 2, h / 2 + 8);
  });
  slab(O, -3.2, -3.17, 2.38, 2.7, -0.82, 0.82, walnutDark);
  picture(O, 1.5, 0.25, new THREE.MeshStandardMaterial({ map: plaqueTex, metalness: 0.6, roughness: 0.35 }), -3.168, 2.54, 0, Math.PI / 2);

  /* ---------- left wall extras: diplomas over the globe, plant in the back corner ---------- */
  framed(O, 0.36, 0.28, diplomaTexture("H. J. Whitmore", "Barrister-at-Law", 5), -3.195, 1.72, 2.35, Math.PI / 2, { frame: walnutDark, border: 0.03, depth: 0.025 });
  framed(O, 0.3, 0.38, judgePortrait(), -3.195, 2.28, 2.35, Math.PI / 2, { frame: gilt, border: 0.04, depth: 0.03 });
  // globe on a tripod stand
  (() => {
    const g = new THREE.Group(); g.position.set(-2.62, 0, 2.42); O.add(g);
    for (let i = 0; i < 3; i++) { const a = (i / 3) * TAU + 0.4; const leg = box(g, 0.035, 0.7, 0.035, walnut, Math.cos(a) * 0.17, 0.33, Math.sin(a) * 0.17); leg.rotation.set(Math.sin(a) * 0.32, 0, -Math.cos(a) * 0.32); }
    cyl(g, 0.12, 0.12, 0.03, walnutDark, 0, 0.42, 0, 20); cyl(g, 0.02, 0.03, 0.2, walnut, 0, 0.53, 0, 10);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.28, 0.012, 8, 48, Math.PI * 1.3), brass); ring.position.y = 0.92; ring.rotation.set(0, 0.6, Math.PI * 0.85); g.add(ring);
    const hz = new THREE.Mesh(new THREE.TorusGeometry(0.285, 0.016, 8, 48), walnutDark); hz.rotation.x = Math.PI / 2; hz.position.y = 0.92; g.add(hz);
    const globeTex = canvasTexture(1024, 512, (c, w, h) => {
      const r = rng(64); c.fillStyle = "#c9b98a"; c.fillRect(0, 0, w, h);
      c.strokeStyle = "rgba(90,70,40,0.35)"; c.lineWidth = 1.5; for (let x = 0; x < w; x += w / 24) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h); c.stroke(); } for (let y = 0; y < h; y += h / 12) { c.beginPath(); c.moveTo(0, y); c.lineTo(w, y); c.stroke(); }
      for (const [cx, cy, s] of [[230, 170, 120], [280, 330, 80], [520, 160, 140], [560, 300, 90], [760, 190, 130], [820, 360, 70], [470, 440, 120]]) { c.fillStyle = r() < 0.5 ? "#9a8552" : "#8a7a4a"; c.beginPath(); for (let i = 0; i < 18; i++) { const a = (i / 18) * TAU, rr = s * (0.6 + r() * 0.5); c.lineTo(cx + Math.cos(a) * rr * 1.2, cy + Math.sin(a) * rr * 0.7); } c.fill(); c.strokeStyle = "rgba(60,40,20,0.6)"; c.stroke(); }
      c.fillStyle = "#5a3a1a"; c.font = "italic 26px Georgia"; c.fillText("Oceanus Atlanticus", 360, 260); c.fillText("Mare Pacificum", 40, 400);
    });
    const ball = sphere(g, 0.26, new THREE.MeshStandardMaterial({ map: globeTex, roughness: 0.45 }), 0, 0.92, 0, 40); ball.rotation.set(0, 1.2, 0.41);
  })();
  solid(-2.95, 2.1, -2.3, 2.75, 1.2);
  // ficus in the back-left corner
  (() => {
    const g = new THREE.Group(); g.position.set(-2.84, 0, -2.3); O.add(g);
    cyl(g, 0.2, 0.16, 0.38, mat("#7a4e2e", { roughness: 0.7 }), 0, 0.19, 0, 20); cyl(g, 0.205, 0.205, 0.04, brass, 0, 0.36, 0, 20); cyl(g, 0.18, 0.18, 0.02, mat("#3a2a1a"), 0, 0.37, 0, 16);
    const r = rng(12);
    for (let s = 0; s < 3; s++) { const t = cyl(g, 0.018, 0.026, 1.25, mat("#5a4632"), (s - 1) * 0.04, 1.0, (s % 2) * 0.03, 7); t.rotation.z = (s - 1) * 0.12; }
    for (let i = 0; i < 48; i++) { const l = new THREE.Mesh(new THREE.IcosahedronGeometry(0.09 + r() * 0.07, 0), i % 2 ? leafGreen : leafGreen2); const a = r() * TAU, rr = 0.1 + r() * 0.32, y = 0.9 + r() * 0.85; l.position.set(Math.cos(a) * rr, y, Math.sin(a) * rr); l.scale.set(1, 0.5, 1); l.rotation.set(r() * 3, r() * 3, r() * 3); l.castShadow = true; g.add(l); }
  })();
  solid(-3.2, -2.75, -2.4, -1.85, 1.75);

  /* ---------- front wall: chesterfield, credenza, paintings ---------- */
  (() => {
    const g = new THREE.Group(); g.position.set(-1.42, 0, 2.62); g.rotation.y = Math.PI; O.add(g);
    const L = leatherBrown, W = 1.36;
    box(g, W, 0.3, 0.74, L, 0, 0.21, 0); for (const sx of [-1, 1]) for (const sz of [-1, 1]) cyl(g, 0.025, 0.02, 0.06, walnutDark, sx * (W / 2 - 0.06), 0.03, sz * 0.3, 8);
    for (const sx of [-1, 1]) { box(g, 0.24, 0.13, 0.6, L, sx * 0.3, 0.42, 0.06); }
    box(g, W, 0.48, 0.18, L, 0, 0.6, -0.28);
    const roll = cyl(g, 0.1, 0.1, W, L, 0, 0.84, -0.28, 16); roll.rotation.z = Math.PI / 2;
    for (const sx of [-1, 1]) { box(g, 0.18, 0.36, 0.74, L, sx * (W / 2 - 0.09), 0.42, 0); const arm = cyl(g, 0.11, 0.11, 0.74, L, sx * (W / 2 - 0.09), 0.62, 0, 16); arm.rotation.x = Math.PI / 2; }
    const btn = mat("#2e190e", { roughness: 0.4 });
    for (let i = 0; i < 8; i++) for (let j = 0; j < 2; j++) sphere(g, 0.012, btn, -0.5 + i * 0.143 + (j ? 0.07 : 0), 0.58 + j * 0.13, -0.185, 6);
    const pillow = box(g, 0.36, 0.3, 0.12, mat("#2f4a6b", { roughness: 0.95 }), 0.38, 0.62, -0.13); pillow.rotation.set(-0.25, 0.3, 0.15);
    box(g, 0.3, 0.02, 0.22, paper, -0.25, 0.495, 0.08, { ry: 0.4 });
  })();
  solid(-2.12, 2.22, -0.72, 3.0, 0.95);
  framed(O, 1.1, 0.72, paintedLandscape(8, 1024, 680, true), -1.42, 1.82, 2.995, Math.PI, { border: 0.07, depth: 0.05 });
  // credenza right of the door line
  slab(O, 1.02, 2.3, 0, 0.06, 2.62, 2.98, walnutDark); slab(O, 1.0, 2.32, 0.06, 0.82, 2.6, 3.0, walnut); slab(O, 0.98, 2.34, 0.82, 0.86, 2.58, 3.0, walnutDark);
  for (let i = 0; i < 3; i++) { const x0 = 1.05 + i * 0.42; slab(O, x0, x0 + 0.38, 0.12, 0.76, 2.588, 2.6, walnutDark); cyl(O, 0.012, 0.012, 0.02, brass, x0 + (i === 2 ? 0.05 : 0.33), 0.5, 2.58, 10).rotation.x = Math.PI / 2; }
  solid(0.98, 2.58, 2.34, 3.0, 0.86);
  // on it: a bust of Lady Justice, journals, a reading lamp (unlit prop)
  (() => {
    const g = new THREE.Group(); g.position.set(1.95, 0.86, 2.8); O.add(g);
    const marble = mat("#e8e2d4", { roughness: 0.35 });
    box(g, 0.14, 0.06, 0.14, mat("#2a2420", { roughness: 0.3 }), 0, 0.03, 0); cyl(g, 0.05, 0.06, 0.2, marble, 0, 0.16, 0, 14); sphere(g, 0.045, marble, 0, 0.3, 0, 14);
    box(g, 0.1, 0.03, 0.03, marble, 0, 0.25, 0.03); cyl(g, 0.003, 0.003, 0.22, brass, 0.07, 0.2, 0.02, 6);
    for (let i = 0; i < 3; i++) box(O, 0.28 - i * 0.02, 0.025, 0.21, mat(["#3a3a52", "#6b4a2a", "#1f3349"][i], { roughness: 0.6 }), 1.35, 0.873 + i * 0.026, 2.8, { ry: 0.08 * (i - 1) });
  })();
  framed(O, 0.56, 0.74, judgePortrait(), 1.66, 1.86, 2.995, Math.PI, { border: 0.065, depth: 0.05 });
  // coat rack with the professor's hat and coat
  (() => {
    const g = new THREE.Group(); g.position.set(2.75, 0, 2.62); O.add(g);
    cyl(g, 0.025, 0.03, 1.85, walnutDark, 0, 0.925, 0, 12); sphere(g, 0.04, walnutDark, 0, 1.87, 0, 12);
    for (let i = 0; i < 4; i++) { const a = (i / 4) * TAU + 0.4; const f = box(g, 0.32, 0.03, 0.04, walnutDark, Math.cos(a) * 0.14, 0.04, Math.sin(a) * 0.14); f.rotation.y = -a; const h = box(g, 0.16, 0.025, 0.025, walnutDark, Math.cos(a) * 0.08, 1.74, Math.sin(a) * 0.08); h.rotation.set(0, -a, 0.6); sphere(g, 0.018, brass, Math.cos(a) * 0.15, 1.8, Math.sin(a) * 0.15, 8); }
    // fedora on the top hook
    const felt = mat("#4a4038", { roughness: 0.95 });
    const hat = new THREE.Group(); hat.position.set(-0.13, 1.82, -0.06); hat.rotation.set(0.25, 0, 0.35); g.add(hat);
    cyl(hat, 0.17, 0.17, 0.012, felt, 0, 0, 0, 24); cyl(hat, 0.09, 0.1, 0.12, felt, 0, 0.065, 0, 20); cyl(hat, 0.101, 0.101, 0.03, mat("#1a1612"), 0, 0.022, 0, 20);
    // trench coat hanging
    const coat = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.27, 1.05, 16, 1, true), mat("#8a7454", { roughness: 0.9, side: THREE.DoubleSide })); coat.position.set(0.1, 1.17, 0.08); coat.rotation.z = -0.06; coat.castShadow = true; g.add(coat);
    const shoulders = sphere(g, 0.12, mat("#8a7454", { roughness: 0.9 }), 0.1, 1.68, 0.08, 14); shoulders.scale.set(1.4, 0.6, 0.9);
    const scarf = box(g, 0.08, 0.6, 0.02, mat("#7a1d26", { roughness: 0.9 }), 0.0, 1.4, 0.2); scarf.rotation.z = 0.1;
    // umbrella stand
    cyl(g, 0.09, 0.08, 0.5, brass, 0.3, 0.25, 0.18, 16, { open: true }); const um = cyl(g, 0.012, 0.012, 0.85, iron, 0.31, 0.45, 0.17, 6); um.rotation.z = 0.1;
  })();
  solid(2.45, 2.32, 3.15, 3.0, 1.9);

  /* ---------- the DESK ---------- */
  const DESK = { x0: -0.9, x1: 0.9, z0: -1.625, z1: -0.775, top: 0.76 };
  const PROF_CHAIR = { x: -1.64, z: -2.08, ry: 0.5 };   // clear of the credenza (z < -2.58) and of the pacing strip x > -0.85
  const deskTopTex = canvasTexture(2048, 968, (g, w, h) => {
    const r = rng(44);
    g.drawImage(walnutTex.image, 0, 0, w, h);
    g.fillStyle = "rgba(40,18,8,0.25)"; g.fillRect(0, 0, w, h);
    const ix = 150, iy = 120;
    g.fillStyle = "#24442e"; g.fillRect(ix, iy, w - 2 * ix, h - 2 * iy);
    for (let i = 0; i < 30000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "120,170,120"},${r() * 0.07})`; g.fillRect(ix + r() * (w - 2 * ix), iy + r() * (h - 2 * iy), 2, 2); }
    g.strokeStyle = "#c9a04a"; g.lineWidth = 5; g.strokeRect(ix + 22, iy + 22, w - 2 * ix - 44, h - 2 * iy - 44); g.lineWidth = 2; g.strokeRect(ix + 34, iy + 34, w - 2 * ix - 68, h - 2 * iy - 68);
    const wear = g.createRadialGradient(w / 2, h * 0.75, 40, w / 2, h * 0.75, 600); wear.addColorStop(0, "rgba(160,200,150,0.10)"); wear.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = wear; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(0,0,0,0.2)"; g.lineWidth = 3; g.beginPath(); g.arc(w * 0.62, h * 0.32, 46, 0, TAU); g.stroke();   // old mug ring
  });
  const deskTopMat = new THREE.MeshStandardMaterial({ map: deskTopTex, roughness: 0.45 });
  {
    const geo = new THREE.BoxGeometry(DESK.x1 - DESK.x0 + 0.04, 0.05, DESK.z1 - DESK.z0 + 0.04);
    const top = new THREE.Mesh(geo, [walnutDark, walnutDark, deskTopMat, walnutDark, walnutDark, walnutDark]);
    top.position.set(0, DESK.top - 0.025, (DESK.z0 + DESK.z1) / 2); top.castShadow = true; top.receiveShadow = true; O.add(top);
    // flip the top-face UV so the inlay text/mug ring orientation is natural from the professor side (doesn't matter much)
  }
  slab(O, DESK.x0 + 0.01, DESK.x1 - 0.01, DESK.top - 0.075, DESK.top - 0.05, DESK.z0 + 0.01, DESK.z1 - 0.01, walnut);
  for (const sx of [-1, 1]) {
    const xa = sx * 0.42, xb = sx * 0.88;
    slab(O, xa, xb, 0.06, DESK.top - 0.075, DESK.z0 + 0.03, DESK.z1 - 0.03, walnut);
    slab(O, xa - sx * 0.01, xb + sx * 0.01, 0, 0.06, DESK.z0 + 0.02, DESK.z1 - 0.02, walnutDark);
    // student side: raised panel
    slab(O, xa + sx * 0.06, xb - sx * 0.06, 0.14, DESK.top - 0.15, DESK.z1 - 0.03, DESK.z1 - 0.018, walnutDark);
    slab(O, xa + sx * 0.1, xb - sx * 0.1, 0.18, DESK.top - 0.19, DESK.z1 - 0.018, DESK.z1 - 0.01, walnut);
    // professor side: three drawers with brass pulls
    for (const [y0, y1] of [[0.09, 0.3], [0.32, 0.5], [0.52, 0.66]]) { slab(O, xa + sx * 0.02, xb - sx * 0.02, y0, y1, DESK.z0 + 0.016, DESK.z0 + 0.03, walnutDark); const pull = cyl(O, 0.008, 0.008, 0.09, brass, sx * 0.65, (y0 + y1) / 2, DESK.z0 + 0.0, 8); pull.rotation.z = Math.PI / 2; }
  }
  // modesty panel facing the student (+z) with two raised panels
  slab(O, -0.42, 0.42, 0.18, DESK.top - 0.075, DESK.z1 - 0.06, DESK.z1 - 0.03, walnut);
  for (const sx of [-1, 1]) { slab(O, sx * 0.04, sx * 0.38, 0.24, DESK.top - 0.14, DESK.z1 - 0.03, DESK.z1 - 0.018, walnutDark); slab(O, sx * 0.08, sx * 0.34, 0.28, DESK.top - 0.18, DESK.z1 - 0.018, DESK.z1 - 0.01, walnut); }
  slab(O, -0.4, 0.4, DESK.top - 0.075, DESK.top - 0.05, DESK.z0 + 0.0, DESK.z0 + 0.03, walnutDark);
  solid(DESK.x0 - 0.02, DESK.z0 - 0.02, DESK.x1 + 0.02, DESK.z1 + 0.02, DESK.top);
  const T = DESK.top;
  // green banker's lamp
  const lampLightPos = new THREE.Vector3(-0.6, T + 0.32, -1.3);
  const shadeGlow = new THREE.MeshStandardMaterial({ color: "#1f6b3a", emissive: "#2c8a48", emissiveIntensity: 0.35, roughness: 0.15, metalness: 0.1 });
  const bulbMat = new THREE.MeshStandardMaterial({ color: "#fff1cc", emissive: "#ffcf86", emissiveIntensity: 3.0 });
  (() => {
    const g = new THREE.Group(); g.position.set(-0.6, T, -1.36); g.rotation.y = 0.35; O.add(g);
    const base = cyl(g, 0.085, 0.095, 0.025, brass, 0, 0.0125, 0, 24); base.scale.z = 0.7;
    cyl(g, 0.009, 0.009, 0.3, brass, 0, 0.16, 0, 10); cyl(g, 0.006, 0.006, 0.12, brass, 0, 0.3, 0.02, 8).rotation.x = Math.PI / 2;
    const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.075, 0.3, 24, 1, false, -Math.PI / 2, Math.PI), shadeGlow); shade.rotation.z = Math.PI / 2; shade.position.set(0, 0.32, 0.07); shade.castShadow = true; g.add(shade);
    const inner = new THREE.Mesh(new THREE.CylinderGeometry(0.073, 0.073, 0.29, 24, 1, true, Math.PI / 2, Math.PI), new THREE.MeshStandardMaterial({ color: "#fff4dc", emissive: "#ffe0a8", emissiveIntensity: 1.2, side: THREE.BackSide })); inner.rotation.z = Math.PI / 2; inner.position.set(0, 0.32, 0.07); g.add(inner);
    const bulb = cyl(g, 0.014, 0.014, 0.18, bulbMat, 0, 0.305, 0.07, 10); bulb.rotation.z = Math.PI / 2; bulb.castShadow = false;
    for (const sx of [-1, 1]) { const cap = new THREE.Mesh(new THREE.CircleGeometry(0.075, 20, 0, Math.PI), brass); cap.position.set(sx * 0.151, 0.32, 0.07); cap.rotation.y = sx * Math.PI / 2; g.add(cap); }
    const chain = cyl(g, 0.002, 0.002, 0.08, brass, 0.06, 0.25, 0.1, 4);
  })();
  // papers, folders, books
  const paperStack = (x, z, n, ry, seed) => { const r = rng(seed); for (let i = 0; i < n; i++) { box(O, 0.21, 0.004, 0.297, paper, x + (r() - 0.5) * 0.02, T + 0.002 + i * 0.0045, z + (r() - 0.5) * 0.02, { ry: ry + (r() - 0.5) * 0.12, shadow: i === n - 1 }); } };
  paperStack(0.28, -1.12, 9, 0.15, 3); paperStack(0.5, -1.05, 4, -0.3, 4);
  box(O, 0.24, 0.008, 0.32, mat("#c9a35a", { roughness: 0.85 }), -0.15, T + 0.004, -1.1, { ry: -0.2 });   // manila folder
  const sheetTex = examPaperTexture(77);
  picture(O, 0.21, 0.297, new THREE.MeshStandardMaterial({ map: sheetTex, roughness: 0.9 }), -0.15, T + 0.0095, -1.1, 0).rotation.set(-Math.PI / 2, 0, -0.2);
  [["#6b1f1a", 0.05], ["#1f3349", 0.04], ["#3a2418", 0.06]].forEach(([c, t], i) => { let y = T; for (let k = 0; k < i; k++) y += [0.05, 0.04, 0.06][k]; box(O, 0.17, t, 0.25, mat(c, { roughness: 0.55 }), 0.74, y + t / 2, -0.97, { ry: 0.1 - i * 0.07 }); });
  // reading glasses on the papers
  (() => { const g = new THREE.Group(); g.position.set(0.3, T + 0.05, -1.08); g.rotation.set(-Math.PI / 2, 0, 0.5); O.add(g); for (const sx of [-1, 1]) { const rim = new THREE.Mesh(new THREE.TorusGeometry(0.022, 0.0025, 6, 20), mat("#2a1a10", { metalness: 0.3 })); rim.position.x = sx * 0.028; g.add(rim); } })();
  // pen holder + pens, inkwell + quill, mug, gavel, phone
  cyl(O, 0.035, 0.035, 0.1, leatherRed, -0.3, T + 0.05, -1.45, 16);
  [[0.01, 0.0, "#1a1a1a"], [-0.012, 0.01, "#7a1a14"], [0.0, -0.014, "#c9a04a"], [0.014, 0.012, "#1f3349"]].forEach(([dx, dz, c], i) => { const p = cyl(O, 0.004, 0.004, 0.15, mat(c, { roughness: 0.4, metalness: 0.4 }), -0.3 + dx, T + 0.1, -1.45 + dz, 6); p.rotation.set(dz * 8, 0, -dx * 8); });
  cyl(O, 0.03, 0.035, 0.05, crystal, -0.1, T + 0.025, -1.5, 14); cyl(O, 0.026, 0.03, 0.03, mat("#0a0a14", { roughness: 0.1 }), -0.1, T + 0.017, -1.5, 14);
  const quill = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.22, 4), mat("#efe8da", { roughness: 0.8 })); quill.scale.z = 0.25; quill.position.set(-0.08, T + 0.13, -1.51); quill.rotation.set(0.2, 0, -0.35); O.add(quill);
  cyl(O, 0.04, 0.038, 0.095, mat("#efe6d6", { roughness: 0.35 }), 0.32, T + 0.0475, -1.45, 18); const handle = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.007, 6, 14), mat("#efe6d6", { roughness: 0.35 })); handle.position.set(0.365, T + 0.05, -1.45); handle.rotation.y = 0; O.add(handle);
  cyl(O, 0.036, 0.036, 0.004, mat("#3a1e0a", { roughness: 0.1 }), 0.32, T + 0.085, -1.45, 16);
  (() => { const g = new THREE.Group(); g.position.set(0.08, T, -1.48); g.rotation.y = 0.9; O.add(g); cyl(g, 0.04, 0.045, 0.02, walnutDark, 0, 0.01, 0, 16); const hd = cyl(g, 0.026, 0.026, 0.1, walnut, 0.1, 0.045, 0, 14); hd.rotation.x = Math.PI / 2; const hdl = cyl(g, 0.008, 0.01, 0.2, walnut, 0.1, 0.045, 0.1, 8); hdl.rotation.x = Math.PI / 2; for (const dz of [-0.035, 0.035]) { const b = cyl(g, 0.028, 0.028, 0.008, brass, 0.1, 0.045, dz, 14); b.rotation.x = Math.PI / 2; } })();
  (() => { const g = new THREE.Group(); g.position.set(-0.74, T, -0.98); g.rotation.y = 0.5; O.add(g); const bk = mat("#141414", { roughness: 0.3 }); box(g, 0.2, 0.06, 0.2, bk, 0, 0.03, 0); cyl(g, 0.065, 0.075, 0.012, mat("#e9e2cc"), 0, 0.066, 0.02, 20); box(g, 0.24, 0.03, 0.06, bk, 0, 0.1, -0.06); for (const sx of [-1, 1]) box(g, 0.05, 0.03, 0.07, bk, sx * 0.1, 0.085, -0.06); })();
  // brass name plate facing the student
  const nameTex = textCanvas(2048, 340, (g, w, h) => {
    const bg = g.createLinearGradient(0, 0, 0, h); bg.addColorStop(0, "#f1d98f"); bg.addColorStop(0.45, "#c99a42"); bg.addColorStop(1, "#8a6526"); g.fillStyle = bg; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5a3e14"; g.lineWidth = 10; g.strokeRect(22, 22, w - 44, h - 44);
    g.fillStyle = "#1e1408"; g.font = "700 190px 'Times New Roman', Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("PROF. H. WHITMORE", w / 2, h / 2 + 10);
  });
  (() => {
    const g = new THREE.Group(); g.position.set(0, T, DESK.z1 - 0.07); O.add(g);
    const wedge = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.46, 3), walnutDark); wedge.rotation.set(0, 0, Math.PI / 2); wedge.rotation.order = "ZXY"; wedge.position.set(0, 0.015, 0); wedge.castShadow = true; g.add(wedge);
    const plate = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.073), new THREE.MeshStandardMaterial({ map: nameTex, metalness: 0.75, roughness: 0.3 }));
    plate.position.set(0, 0.04, 0.012); plate.rotation.x = -0.52; g.add(plate);
    box(g, 0.46, 0.08, 0.012, brass, 0, 0.038, 0.006).rotation.x = -0.52;
  })();
  // the framed photo (old man + bride), standing on the desk, angled toward the professor's chair
  const photo = new THREE.Group(); photo.position.set(0.62, T, -1.5);
  photo.rotation.set(0, Math.atan2(-0.62, -0.6), 0); O.add(photo);
  (() => {
    const tilt = new THREE.Group(); tilt.rotation.x = -0.2; tilt.position.y = 0.0; photo.add(tilt);
    const silver = mat("#c8c2b6", { metalness: 0.9, roughness: 0.25 });
    const fw = 0.19, fh = 0.24, b = 0.022;
    const pic = new THREE.Group(); pic.position.y = fh / 2 + 0.004; tilt.add(pic);
    box(pic, fw, b, 0.018, silver, 0, (fh - b) / 2, 0); box(pic, fw, b, 0.018, silver, 0, -(fh - b) / 2, 0); box(pic, b, fh - 2 * b, 0.018, silver, -(fw - b) / 2, 0, 0); box(pic, b, fh - 2 * b, 0.018, silver, (fw - b) / 2, 0, 0);
    box(pic, fw - 0.01, fh - 0.01, 0.006, walnutDark, 0, 0, -0.006);
    picture(pic, fw - 2 * b, fh - 2 * b, new THREE.MeshStandardMaterial({ map: weddingPhoto(), roughness: 0.55 }), 0, 0, 0.004, 0);
    const strut = box(tilt, 0.03, 0.2, 0.006, walnutDark, 0, 0.1, -0.05); strut.rotation.x = 0.45;
  })();
  // professor's tufted leather chair
  (() => {
    // shoved back and aside, turned toward the desk, so the professor's standing/pacing strip behind the desk stays clear
    const g = new THREE.Group(); g.position.set(PROF_CHAIR.x, 0, PROF_CHAIR.z); g.rotation.y = PROF_CHAIR.ry; O.add(g);
    for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU; const leg = box(g, 0.05, 0.035, 0.3, iron, Math.sin(a) * 0.15, 0.06, Math.cos(a) * 0.15); leg.rotation.y = a; sphere(g, 0.028, blackPaint, Math.sin(a) * 0.29, 0.028, Math.cos(a) * 0.29, 8); }
    cyl(g, 0.03, 0.04, 0.32, chrome, 0, 0.24, 0, 12);
    box(g, 0.5, 0.06, 0.5, iron, 0, 0.41, 0);
    const seat = box(g, 0.58, 0.11, 0.56, leatherRed, 0, 0.49, 0.02); const seatFront = cyl(g, 0.055, 0.055, 0.58, leatherRed, 0, 0.49, 0.3, 14); seatFront.rotation.z = Math.PI / 2;
    box(g, 0.62, 0.78, 0.14, leatherRed, 0, 0.98, -0.25); const roll = cyl(g, 0.08, 0.08, 0.62, leatherRed, 0, 1.38, -0.25, 16); roll.rotation.z = Math.PI / 2;
    const btn = mat("#3a120c", { roughness: 0.35 });
    for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) sphere(g, 0.011, btn, -0.21 + i * 0.14 + (j % 2) * 0.07 - (i === 3 && j % 2 ? 0.14 : 0), 0.72 + j * 0.15, -0.178, 6);
    for (const sx of [-1, 1]) { box(g, 0.1, 0.07, 0.5, leatherRed, sx * 0.34, 0.72, 0.0); box(g, 0.06, 0.2, 0.06, iron, sx * 0.34, 0.6, 0.05); for (let k = 0; k < 6; k++) sphere(g, 0.007, brass, sx * 0.39, 0.72, -0.22 + k * 0.09, 6); }
  })();
  {
    const c = Math.cos(PROF_CHAIR.ry), s = Math.sin(PROF_CHAIR.ry);
    const pts = [[-0.4, -0.34], [0.4, -0.34], [-0.4, 0.37], [0.4, 0.37]].map(([x, z]) => [PROF_CHAIR.x + x * c + z * s, PROF_CHAIR.z - x * s + z * c]);
    solid(Math.min(...pts.map((p) => p[0])), Math.min(...pts.map((p) => p[1])), Math.max(...pts.map((p) => p[0])), Math.max(...pts.map((p) => p[1])), 1.45);
  }
  // rug
  const rug = slab(O, -1.9, 1.9, 0, 0.009, -2.75, 0.75, [mat("#5a1514"), mat("#5a1514"), new THREE.MeshStandardMaterial({ map: rugTexture(), roughness: 1 }), mat("#5a1514"), mat("#5a1514"), mat("#5a1514")], { uv: false, shadow: false });
  // pendant lights (school-house globes) + ceiling medallions
  const globeMat = new THREE.MeshStandardMaterial({ color: "#fff6e4", emissive: "#ffdca0", emissiveIntensity: 1.6, roughness: 0.3 });
  const pendants = [[0.0, -1.95], [0.25, 0.05]].map(([x, z]) => {
    cyl(O, 0.13, 0.13, 0.025, plaster, x, 3.087, z, 24); cyl(O, 0.05, 0.05, 0.03, brass, x, 3.07, z, 14);
    cyl(O, 0.005, 0.005, 0.5, brass, x, 2.81, z, 6, { shadow: false });
    cyl(O, 0.04, 0.06, 0.07, brass, x, 2.53, z, 14); const glb = sphere(O, 0.12, globeMat, x, 2.4, z, 24); glb.castShadow = false;
    return new THREE.Vector3(x, 2.36, z);
  });
  // light switch by the door, a little sconce over the credenza (emissive only)
  box(O, 0.012, 0.12, 0.08, mat("#e8dfc8"), 3.194, 1.3, 0.62); box(O, 0.012, 0.03, 0.012, brass, 3.186, 1.3, 0.62);

  /* ---------- the office DOOR (shared wall x 3.2..3.4) ---------- */
  const corrWallTex = canvasTexture(256, 1024, (g, w, h) => {
    const r = rng(17); const yOf = (m) => h - (m / 3.2) * h;
    g.fillStyle = "#e8dfc9"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#2f5a52"; g.fillRect(0, yOf(1.1), w, h - yOf(1.1));
    for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},${r() * 0.04})`; g.fillRect(r() * w, r() * h, 2, 2); }
  }, true);
  const corrWall = new THREE.MeshStandardMaterial({ map: tiled(corrWallTex, 1, 3.2), roughness: 0.55 });
  const plainWall = mat("#8a8070");
  const sharedMats = [corrWall, wallpaper, plainWall, plainWall, plainWall, plainWall];
  const DOOR = { x0: 3.2, x1: 3.4, z0: 0.9, z1: 1.9, h: 2.15 };
  slab(G.shell, 3.2, 3.4, 0, 3.1, -6.2, DOOR.z0, sharedMats); slab(G.shell, 3.2, 3.4, 0, 3.1, DOOR.z1, 10.2, sharedMats); slab(G.shell, 3.2, 3.4, DOOR.h, 3.1, DOOR.z0, DOOR.z1, sharedMats);
  // reveal linings, casings both sides, threshold
  slab(G.shell, 3.2, 3.4, 0, DOOR.h, DOOR.z0, DOOR.z0 + 0.03, walnut); slab(G.shell, 3.2, 3.4, 0, DOOR.h, DOOR.z1 - 0.03, DOOR.z1, walnut); slab(G.shell, 3.2, 3.4, DOOR.h - 0.03, DOOR.h, DOOR.z0, DOOR.z1, walnut);
  for (const [xa, xb] of [[3.165, 3.2], [3.4, 3.435]]) { slab(G.shell, xa, xb, 0, DOOR.h + 0.11, DOOR.z0 - 0.11, DOOR.z0, walnutDark); slab(G.shell, xa, xb, 0, DOOR.h + 0.11, DOOR.z1, DOOR.z1 + 0.11, walnutDark); slab(G.shell, xa - (xa < 3.3 ? 0.01 : 0), xb + (xa > 3.3 ? 0.01 : 0), DOOR.h, DOOR.h + 0.13, DOOR.z0 - 0.13, DOOR.z1 + 0.13, walnutDark); }
  slab(G.shell, 3.16, 3.44, 0, 0.014, DOOR.z0, DOOR.z1, mat("#d8d0c0", { roughness: 0.3 }), { uv: false, shadow: false });
  // door stop strip on the corridor side of the opening
  slab(G.shell, 3.3, 3.32, 0, DOOR.h - 0.03, DOOR.z0 + 0.03, DOOR.z0 + 0.05, walnut);
  const doorLetters = (mirror) => textCanvas(1024, 1170, (g, w, h) => {
    if (mirror) { g.translate(w, 0); g.scale(-1, 1); }
    g.textAlign = "center"; g.textBaseline = "middle";
    const gold = (text, y, size, weight = 700) => { g.font = `${weight} ${size}px 'Times New Roman', Georgia, serif`; g.lineWidth = size * 0.09; g.strokeStyle = mirror ? "rgba(40,30,20,0.35)" : "#1d140a"; g.strokeText(text, w / 2, y); g.fillStyle = mirror ? "rgba(60,45,25,0.35)" : "#d9b04e"; g.fillText(text, w / 2, y); };
    gold("PROF. H. WHITMORE", 420, 92);
    g.fillStyle = mirror ? "rgba(60,45,25,0.3)" : "#d9b04e"; g.fillRect(260, 500, 504, 6);
    gold("FACULTY OF LAW", 590, 84, 600);
    gold("OFFICE 214", 720, 60, 400);
  });
  const frostTex = canvasTexture(512, 512, (g, w, h) => {
    const r = rng(71); const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#c2ccd0"); gr.addColorStop(0.5, "#d4dcdf"); gr.addColorStop(1, "#b4bfc4"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 20000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "90,105,115" : "255,255,255"},${r() * 0.12})`; g.fillRect(r() * w, r() * h, 2, 2); }
  });
  const frosted = new THREE.MeshStandardMaterial({ map: frostTex, roughness: 0.35, metalness: 0.0, emissive: "#b8c8d0", emissiveIntensity: 0.06 });
  const doorHinge = new THREE.Group(); doorHinge.position.set(3.25, 0, DOOR.z1 - 0.03); G.shell.add(doorHinge);
  (() => {
    const g = doorHinge, Wd = 0.94, H = DOOR.h - 0.03, T2 = 0.045, mz = (a, b) => [-a, -b];
    const leafMat = walnut, part = (z0, z1, y0, y1, t0 = 0, t1 = T2, m = leafMat) => slab(g, t0, t1, y0, y1, -z0, -z1, m, { uv: true, ox: 3.25, oz: 1.87 });
    part(0, 0.12, 0, H); part(Wd - 0.12, Wd, 0, H);
    part(0.12, Wd - 0.12, 0, 0.24); part(0.12, Wd - 0.12, 0.92, 1.1); part(0.12, Wd - 0.12, H - 0.14, H); part(0.43, 0.51, 0.24, 0.92);
    for (const [z0, z1] of [[0.12, 0.43], [0.51, Wd - 0.12]]) { part(z0, z1, 0.24, 0.92, 0.01, T2 - 0.01, walnutDark); part(z0 + 0.04, z1 - 0.04, 0.28, 0.88, -0.006, T2 + 0.006); }
    // frosted glass with the lettering
    part(0.12, Wd - 0.12, 1.1, H - 0.14, 0.018, 0.027, frosted);
    const gw = Wd - 0.24, gh = H - 0.14 - 1.1, gy = 1.1 + gh / 2, gz = -Wd / 2;
    const out = picture(g, gw, gh, new THREE.MeshStandardMaterial({ map: doorLetters(false), transparent: true, depthWrite: false, roughness: 0.4, metalness: 0.4 }), T2 / 2 + 0.0065, gy, gz, Math.PI / 2); out.renderOrder = 2;
    const inn = picture(g, gw, gh, new THREE.MeshStandardMaterial({ map: doorLetters(true), transparent: true, depthWrite: false, roughness: 0.6 }), T2 / 2 - 0.0065, gy, gz, -Math.PI / 2); inn.renderOrder = 2; inn.visible = false;   // owner rule: no mirrored text, even "seen through glass"
    // glazing beads
    for (const s of [-1, 1]) { const tt = s > 0 ? [T2 - 0.012, T2 + 0.004] : [-0.004, 0.012]; part(0.12, Wd - 0.12, 1.1, 1.125, ...tt); part(0.12, Wd - 0.12, H - 0.165, H - 0.14, ...tt); part(0.12, 0.145, 1.1, H - 0.14, ...tt); part(Wd - 0.145, Wd - 0.12, 1.1, H - 0.14, ...tt); }
    // handles both sides (on the free edge), escutcheons, hinges, brass kick plate on the corridor side
    for (const s of [-1, 1]) {
      const x = s > 0 ? T2 + 0.006 : -0.006;
      box(g, 0.008, 0.2, 0.05, brass, x, 1.0, -(Wd - 0.07));
      const lever = cyl(g, 0.009, 0.009, 0.12, brass, x + s * 0.045, 1.04, -(Wd - 0.11), 10); lever.rotation.x = Math.PI / 2;
      const neck = cyl(g, 0.012, 0.012, 0.05, brass, x + s * 0.022, 1.04, -(Wd - 0.07), 10); neck.rotation.z = Math.PI / 2;
      box(g, 0.006, 0.02, 0.008, mat("#111"), x + s * 0.002, 0.93, -(Wd - 0.07));
    }
    for (const y of [0.25, 1.85]) cyl(g, 0.009, 0.009, 0.1, brass, 0, y, 0, 10);
    box(g, 0.004, 0.22, Wd - 0.06, brass, T2 + 0.002, 0.12, -Wd / 2);
  })();
  function setDoor(open) { doorHinge.rotation.y = THREE.MathUtils.clamp(open, 0, 1.2) * THREE.MathUtils.degToRad(100); }
  setDoor(0);

  /* ================================================================== CORRIDOR ================================================================== */
  const C = G.corridor;
  const tileTex = canvasTexture(1024, 1024, (g, w, h) => {
    const r = rng(23), n = 8, s = w / n;
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const dark = (x + y) % 2 === 1;
      g.fillStyle = dark ? "#8a3b2c" : "#ddd3bf"; g.fillRect(x * s, y * s, s, s);
      for (let i = 0; i < 260; i++) { g.fillStyle = dark ? `rgba(${r() < 0.5 ? "40,10,5" : "230,170,140"},${r() * 0.25})` : `rgba(${r() < 0.5 ? "90,80,60" : "255,255,255"},${r() * 0.25})`; g.fillRect(x * s + r() * s, y * s + r() * s, 1 + r() * 3, 1 + r() * 3); }
    }
    g.strokeStyle = "rgba(60,50,40,0.6)"; g.lineWidth = 2; for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, h); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(w, i * s); g.stroke(); }
    const sheen = g.createLinearGradient(0, 0, w, h); sheen.addColorStop(0, "rgba(255,255,255,0.03)"); sheen.addColorStop(0.5, "rgba(255,255,255,0.0)"); sheen.addColorStop(1, "rgba(0,0,0,0.04)"); g.fillStyle = sheen; g.fillRect(0, 0, w, h);
  }, true);
  slab(C, 3.3, 6.2, -0.1, 0, -6.2, 10.2, new THREE.MeshStandardMaterial({ map: tiled(tileTex, 2.4), color: "#c4bdb2", roughness: 0.6, metalness: 0.0, envMapIntensity: 0.3 }), { uv: true, shadow: false });
  const acousticTex = canvasTexture(512, 512, (g, w, h) => {
    const r = rng(29); g.fillStyle = "#e9e6de"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(90,85,75,${r() * 0.18})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2); }
    g.fillStyle = "#cfcac0"; g.fillRect(0, 0, w, 8); g.fillRect(0, 0, 8, h);
  }, true);
  slab(C, 3.3, 6.2, 3.1, 3.3, -6.2, 10.2, new THREE.MeshStandardMaterial({ map: tiled(acousticTex, 0.6), roughness: 0.95 }));
  slab(C, 6.0, 6.2, 0, 3.1, -6.2, 10.2, corrWall);
  holedWall(C, "x", -6.2, -6.0, 3.4, 6.0, 0, 3.1, [{ a0: 4.2, a1: 5.2, y0: 1.0, y1: 2.6 }], corrWall);
  // the shared corridor/exam wall with the double-door opening
  const examWallTex = noiseTexture("#cfc0a2", "80,60,40", 31, 512, 7000, 0.06);
  const examWall = new THREE.MeshStandardMaterial({ map: tiled(examWallTex, 1.5), roughness: 0.85 });
  const ceMats = [plainWall, plainWall, plainWall, plainWall, examWall, corrWall];
  holedWall(G.shell, "x", 10.2, 10.4, -1.2, 11.2, 0, 4.0, [{ a0: 4.2, a1: 5.2, y0: 0, y1: 2.3 }], ceMats);
  // skirting + dado rail
  for (const [x0, x1] of [[3.4, 3.43], [5.97, 6.0]]) { slab(C, x0, x1, 0, 0.1, -6.0, 10.2, mat("#2a2622", { roughness: 0.5 })); slab(C, x0 - (x0 > 5 ? 0.015 : 0), x1 + (x0 < 5 ? 0.015 : 0), 1.08, 1.13, -6.0, 10.2, walnut); }
  // end window
  slab(C, 4.2, 5.2, 0.96, 1.0, -6.2, -5.92, mat("#e8e2d6")); for (const x of [4.2, 5.2]) slab(C, x - 0.03, x + 0.03, 1.0, 2.6, -6.2, -6.0, mat("#e8e2d6")); slab(C, 4.2, 5.2, 2.6, 2.66, -6.2, -6.0, mat("#e8e2d6"));
  slab(C, 4.67, 4.73, 1.0, 2.6, -6.13, -6.08, mat("#e8e2d6")); slab(C, 4.2, 5.2, 1.77, 1.83, -6.13, -6.08, mat("#e8e2d6"));
  const endPane = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.6), glassMat); endPane.position.set(4.7, 1.8, -6.1); C.add(endPane);
  // potted palm by the end window
  (() => { const g = new THREE.Group(); g.position.set(3.75, 0, -5.55); C.add(g); cyl(g, 0.2, 0.16, 0.42, mat("#3a4a52", { roughness: 0.5 }), 0, 0.21, 0, 18); const r = rng(5); for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU; const st = cyl(g, 0.008, 0.01, 1.0, mat("#5a6a3a"), Math.cos(a) * 0.12, 0.85, Math.sin(a) * 0.12, 5); st.rotation.set(Math.sin(a) * 0.4, 0, -Math.cos(a) * 0.4); const fr2 = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.6, 4), leafGreen2); fr2.scale.z = 0.15; fr2.position.set(Math.cos(a) * 0.38, 1.3, Math.sin(a) * 0.38); fr2.rotation.set(Math.sin(a) * 1.1, -a, -Math.cos(a) * 1.1); g.add(fr2); } })();
  solid(3.5, -5.8, 4.0, -5.3, 1.5);
  // lockers along x = 6
  const lockerTex = canvasTexture(2048, 1024, (g, w, h) => {
    const r = rng(37);
    for (let i = 0; i < 16; i++) {
      const x = (i % 8) * 256, y = Math.floor(i / 8) * 512;
      g.fillStyle = "#4f6b7a"; g.fillRect(x, y, 256, 512);
      const sh = g.createLinearGradient(x, 0, x + 256, 0); sh.addColorStop(0, "rgba(0,0,0,0.25)"); sh.addColorStop(0.1, "rgba(255,255,255,0.06)"); sh.addColorStop(0.9, "rgba(255,255,255,0.02)"); sh.addColorStop(1, "rgba(0,0,0,0.3)"); g.fillStyle = sh; g.fillRect(x, y, 256, 512);
      for (const vy of [30, 420]) for (let k = 0; k < 6; k++) { g.fillStyle = "#1e2a30"; g.fillRect(x + 60, y + vy + k * 11, 136, 5); g.fillStyle = "rgba(255,255,255,0.15)"; g.fillRect(x + 60, y + vy + k * 11 + 5, 136, 2); }
      g.fillStyle = "#c9c9c4"; g.fillRect(x + 92, y + 108, 72, 30); g.fillStyle = "#1a1a1a"; g.font = "700 24px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(String(301 + i * 3 + (i % 3)), x + 128, y + 124);
      g.fillStyle = "#b9bcbf"; g.fillRect(x + 196, y + 220, 22, 80); g.fillStyle = "#2a2a2a"; g.fillRect(x + 202, y + 236, 10, 24);
      if (r() < 0.4) { g.fillStyle = ["#e94f37", "#f5c518", "#3fa7d6", "#ffffff"][Math.floor(r() * 4)]; g.save(); g.translate(x + 60 + r() * 120, y + 300 + r() * 80); g.rotate((r() - 0.5) * 0.5); g.fillRect(-26, -16, 52, 32); g.restore(); }
      for (let k = 0; k < 400; k++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},${r() * 0.08})`; g.fillRect(x + r() * 256, y + r() * 512, 2, 1 + r() * 3); }
      g.strokeStyle = "rgba(0,0,0,0.5)"; g.lineWidth = 4; g.strokeRect(x + 2, y + 2, 252, 508);
    }
  });
  const lockerMat = new THREE.MeshStandardMaterial({ map: lockerTex, roughness: 0.45, metalness: 0.35 });
  const lockerBody = mat("#3f5664", { roughness: 0.5, metalness: 0.3 });
  const lockers = (z0, z1) => {
    const n = Math.floor((z1 - z0) / 0.31), wd = (z1 - z0) / n;
    slab(C, 5.58, 6.0, 0, 0.1, z0, z1, mat("#1c1c1e")); slab(C, 5.58, 6.0, 1.95, 2.0, z0, z1, lockerBody); slab(C, 5.62, 6.0, 0.1, 1.95, z0, z1, lockerBody);
    const top = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.01, z1 - z0), lockerBody); top.position.set(5.79, 2.08, (z0 + z1) / 2); top.rotation.z = -0.35; C.add(top);
    for (let i = 0; i < n; i++) {
      const zc = z0 + (i + 0.5) * wd, cellI = (Math.abs(Math.round(zc * 7)) + i) % 16;
      const geo = new THREE.PlaneGeometry(wd - 0.012, 1.83); const uv = geo.attributes.uv; const u0 = (cellI % 8) / 8, v0 = 1 - (Math.floor(cellI / 8) + 1) / 2;
      for (let k = 0; k < uv.count; k++) uv.setXY(k, u0 + uv.getX(k) / 8, v0 + uv.getY(k) / 2);
      const door = new THREE.Mesh(geo, lockerMat); door.position.set(5.615, 1.025, zc); door.rotation.y = -Math.PI / 2; door.receiveShadow = true; C.add(door);
    }
    solid(5.58, z0, 6.0, z1, 2.0);
  };
  lockers(-5.7, 2.25); lockers(3.6, 9.95);
  // doors on the corridor walls (closed)
  const plateTex = (lines, w = 1024, h = 360) => textCanvas(w, h, (g) => {
    g.fillStyle = "#1e2a30"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c9a04a"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = "#f0e8d4"; g.textAlign = "center"; g.textBaseline = "middle";
    lines.forEach((t, i) => { g.font = `${i ? 600 : 700} ${i ? 66 : 96}px 'Segoe UI', Arial, sans-serif`; g.fillText(t, w / 2, h / (lines.length + 1) * (i + 1) + (i ? 10 : 0)); });
  });
  const wallDoor = (wallX, n, zc, lines, glassText) => {
    const xs = wallX + n * 0.005, face = n > 0 ? Math.PI / 2 : -Math.PI / 2;
    slab(C, wallX, wallX + n * 0.03, 0, 2.2, zc - 0.56, zc - 0.48, walnutDark); slab(C, wallX, wallX + n * 0.03, 0, 2.2, zc + 0.48, zc + 0.56, walnutDark); slab(C, wallX, wallX + n * 0.035, 2.12, 2.24, zc - 0.58, zc + 0.58, walnutDark);
    slab(C, wallX, wallX + n * 0.02, 0, 2.12, zc - 0.48, zc + 0.48, walnut);
    slab(C, wallX + n * 0.02, wallX + n * 0.03, 0.2, 0.9, zc - 0.36, zc + 0.36, walnutDark); slab(C, wallX + n * 0.02, wallX + n * 0.026, 1.12, 1.95, zc - 0.36, zc + 0.36, frosted);
    if (glassText) picture(C, 0.66, 0.78, new THREE.MeshStandardMaterial({ map: textCanvas(1024, 1210, (g, w, h) => { g.textAlign = "center"; g.textBaseline = "middle"; glassText.forEach((t, i) => { g.font = `${i ? 600 : 700} ${i ? 70 : 96}px 'Times New Roman', serif`; g.lineWidth = 8; g.strokeStyle = "#1d140a"; g.strokeText(t, w / 2, 470 + i * 130); g.fillStyle = "#d9b04e"; g.fillText(t, w / 2, 470 + i * 130); }); }), transparent: true, depthWrite: false, roughness: 0.4, metalness: 0.4 }), wallX + n * 0.029, 1.535, zc, face).renderOrder = 2;
    const knob = sphere(C, 0.03, brass, wallX + n * 0.06, 1.0, zc + 0.36 * (n > 0 ? -1 : 1), 12); cyl(C, 0.01, 0.01, 0.04, brass, wallX + n * 0.035, 1.0, knob.position.z, 8).rotation.z = Math.PI / 2;
    picture(C, 0.34, 0.12, new THREE.MeshStandardMaterial({ map: plateTex(lines), roughness: 0.5 }), wallX + n * 0.006, 1.55, zc + (n > 0 ? -0.82 : 0.82), face);
  };
  wallDoor(3.4, 1, -4.9, ["212", "SEMINAR ROOM"], ["SEMINAR ROOM", "212"]);
  wallDoor(3.4, 1, 7.9, ["216", "PROF. A. MORENO"], ["PROF. A. MORENO", "CIVIL PROCEDURE"]);
  wallDoor(6.0, -1, 2.92, ["220", "FACULTY LOUNGE"], ["FACULTY LOUNGE", "STAFF ONLY"]);
  // office door plate on the corridor side
  picture(C, 0.34, 0.12, new THREE.MeshStandardMaterial({ map: plateTex(["214", "PROF. H. WHITMORE"]), roughness: 0.5 }), 3.441, 1.55, 0.6, Math.PI / 2);
  // notice boards
  const corkTex = (seed, titles) => canvasTexture(1600, 900, (g, w, h) => {
    const r = rng(seed); g.fillStyle = "#b98a58"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "90,55,25" : "230,190,140"},${r() * 0.35})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 2); }
    const colors = ["#f7f3e8", "#fff3a8", "#bfe3ff", "#ffd1dc", "#d7f5c8", "#ffffff"];
    titles.forEach((t, i) => {
      const fw = 300 + r() * 90, fh = 330 + r() * 120, x = 50 + (i % 4) * 380 + (r() - 0.5) * 30, y = 40 + Math.floor(i / 4) * 440 + (r() - 0.5) * 30;
      g.save(); g.translate(x + fw / 2, y + fh / 2); g.rotate((r() - 0.5) * 0.12);
      g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(-fw / 2 + 8, -fh / 2 + 10, fw, fh);
      g.fillStyle = colors[Math.floor(r() * colors.length)]; g.fillRect(-fw / 2, -fh / 2, fw, fh);
      g.fillStyle = ["#7a1a14", "#1f3349", "#1a1a1a", "#24402c"][i % 4]; g.textAlign = "center"; g.font = "800 40px 'Segoe UI', Arial"; const words = t.split(" "); let line = "", ly = -fh / 2 + 60;
      for (const wd of words) { if (g.measureText(line + wd).width > fw - 40) { g.fillText(line, 0, ly); line = ""; ly += 46; } line += wd + " "; } g.fillText(line, 0, ly);
      g.fillStyle = "rgba(40,40,40,0.55)"; for (let k = 0; k < 6; k++) g.fillRect(-fw / 2 + 30, ly + 40 + k * 26, fw - 60 - r() * 60, 8);
      if (r() < 0.5) for (let k = 0; k < 6; k++) { g.fillStyle = "rgba(40,40,40,0.6)"; g.fillRect(-fw / 2 + 12 + k * (fw / 6), fh / 2 - 60, 3, 56); }
      g.fillStyle = ["#d62828", "#2a9d8f", "#f4a261"][i % 3]; g.beginPath(); g.arc(0, -fh / 2 + 18, 11, 0, TAU); g.fill();
      g.restore();
    });
  });
  const noticeBoard = (x, n, z0, z1, y0, y1, seed, titles) => {
    const fz = (z0 + z1) / 2, wd = z1 - z0;
    slab(C, x, x + n * 0.03, y0 - 0.04, y1 + 0.04, z0 - 0.04, z1 + 0.04, oak);
    picture(C, wd, y1 - y0, new THREE.MeshStandardMaterial({ map: corkTex(seed, titles), roughness: 0.95 }), x + n * 0.031, (y0 + y1) / 2, fz, n > 0 ? Math.PI / 2 : -Math.PI / 2);
  };
  noticeBoard(3.4, 1, 3.55, 5.35, 1.2, 2.2, 3, ["MOOT COURT TRYOUTS", "LAW SOCIETY MIXER FRIDAY", "LOST: TORTS TEXTBOOK", "FINAL EXAM SCHEDULE", "STUDY GROUP CONTRACTS", "ROOM FOR RENT", "PRO BONO CLINIC", "CHESS CLUB"]);
  noticeBoard(3.4, 1, -3.5, -2.1, 1.2, 2.0, 9, ["EXAM HALL RULES", "NO PHONES", "LIBRARY HOURS", "TUTOR WANTED"]);
  // bench under the notice board
  slab(C, 3.45, 3.85, 0.42, 0.46, 3.7, 5.2, oak); for (const z of [3.8, 5.1]) slab(C, 3.5, 3.8, 0, 0.42, z - 0.03, z + 0.03, iron, { uv: false }); slab(C, 3.43, 3.47, 0.5, 0.85, 3.7, 5.2, oak);
  box(C, 0.3, 0.2, 0.4, mat("#3a5a7a", { roughness: 0.9 }), 3.64, 0.56, 4.0, { ry: 0.2 });   // someone's backpack
  solid(3.4, 3.65, 3.88, 5.25, 0.9);
  // water fountain, bin, extinguisher
  slab(C, 3.4, 3.75, 0.78, 0.92, -1.42, -0.98, steel, { uv: false }); slab(C, 3.4, 3.5, 0.45, 0.78, -1.3, -1.1, steel, { uv: false }); cyl(C, 0.012, 0.012, 0.05, chrome, 3.62, 0.94, -1.2, 8);
  picture(C, 0.3, 0.08, new THREE.MeshStandardMaterial({ map: plateTex(["DRINKING WATER"], 1024, 260), roughness: 0.5 }), 3.405, 1.25, -1.2, Math.PI / 2);
  solid(3.4, -1.45, 3.78, -0.95, 0.95);
  cyl(C, 0.17, 0.15, 0.55, mat("#2a2a2c", { metalness: 0.4, roughness: 0.5 }), 3.62, 0.275, -0.45, 16); solid(3.43, -0.64, 3.81, -0.26, 0.56);
  cyl(C, 0.07, 0.07, 0.42, mat("#c0201a", { roughness: 0.35 }), 3.5, 1.05, 0.25, 14); cyl(C, 0.02, 0.03, 0.08, blackPaint, 3.5, 1.3, 0.25, 8); box(C, 0.02, 0.2, 0.14, mat("#c0201a"), 3.41, 1.05, 0.25);
  // strip lights
  const tube = new THREE.MeshStandardMaterial({ color: "#f4f8ff", emissive: "#eef4ff", emissiveIntensity: 1.25, roughness: 0.3 });
  for (let z = -4.8; z <= 9.3; z += 2.35) { slab(C, 4.5, 4.9, 3.06, 3.1, z - 0.7, z + 0.7, mat("#d8d8d4", { metalness: 0.3 }), { uv: false, shadow: false }); slab(C, 4.56, 4.84, 3.045, 3.06, z - 0.65, z + 0.65, tube, { uv: false, shadow: false }); }
  // EXAM HALL sign + exit sign above the double doors
  picture(C, 0.9, 0.24, new THREE.MeshStandardMaterial({ map: plateTex(["EXAM HALL", "LECTURE THEATRE B"], 1280, 340), roughness: 0.5 }), 4.7, 2.58, 10.195, Math.PI);
  picture(C, 0.4, 0.15, new THREE.MeshStandardMaterial({ map: textCanvas(800, 300, (g, w, h) => { g.fillStyle = "#127a3a"; g.fillRect(0, 0, w, h); g.fillStyle = "#e8fff0"; g.font = "800 150px Arial"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("EXIT", w / 2, h / 2 + 6); }), emissive: "#ffffff", emissiveIntensity: 0.6, emissiveMap: null, roughness: 0.5 }), 4.7, 2.92, 10.19, Math.PI).material.emissiveMap = null;
  picture(C, 0.42, 0.3, new THREE.MeshStandardMaterial({ map: plateTex(["SILENCE", "EXAM IN PROGRESS"], 1024, 720), roughness: 0.5 }), 5.62, 1.55, 10.195, Math.PI);
  // double door: casing (corridor side) + two leaves swung open into the hall
  for (const [z0, z1] of [[10.16, 10.2], [10.4, 10.44]]) { slab(G.shell, 4.1, 4.2, 0, 2.38, z0, z1, oak); slab(G.shell, 5.2, 5.3, 0, 2.38, z0, z1, oak); slab(G.shell, 4.1, 5.3, 2.3, 2.4, z0, z1, oak); }
  slab(G.shell, 4.2, 5.2, 0, 0.012, 10.2, 10.4, mat("#9a9a96", { metalness: 0.6, roughness: 0.4 }), { uv: false, shadow: false });
  const leafM = oak;
  for (const s of [-1, 1]) {
    const hinge = new THREE.Group(); hinge.position.set(s < 0 ? 4.21 : 5.19, 0, 10.4); hinge.rotation.y = s < 0 ? -1.25 : 1.32; G.shell.add(hinge);
    const dir = s < 0 ? 1 : -1;
    slab(hinge, 0, dir * 0.49, 0, 2.28, 0, 0.045, leafM, { uv: true, ox: 4.7, oz: 10.4 });
    const vp = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.5), mat("#a8c4cc", { roughness: 0.1, metalness: 0.3 })); vp.position.set(dir * 0.245, 1.45, 0.047); hinge.add(vp);
    const vp2 = vp.clone(); vp2.position.z = -0.002; vp2.rotation.y = Math.PI; hinge.add(vp2);
    box(hinge, 0.32, 0.03, 0.02, chrome, dir * 0.3, 1.05, 0.06); box(hinge, 0.32, 0.03, 0.02, chrome, dir * 0.3, 1.05, -0.015);
    box(hinge, 0.47, 0.2, 0.003, steel, dir * 0.245, 0.12, 0.047);
  }

  /* ================================================================== EXAM HALL ================================================================== */
  const E = G.exam;
  slab(E, -1.2, 11.2, -0.1, 0, 10.4, 22.2, new THREE.MeshStandardMaterial({ map: tiled(floorPlanks(13, [176, 128, 80], "80,48,20"), 2.2), roughness: 0.4 }), { uv: true, shadow: false });
  slab(E, -1.2, 11.2, 4.0, 4.2, 10.4, 22.2, plaster);
  slab(E, -1.2, -1.0, 0, 4.0, 10.4, 22.2, examWall);
  const EWIN = [12.6, 15.4, 18.2, 21.0].map((z) => ({ a0: z - 0.75, a1: z + 0.75, y0: 0.9, y1: 3.4 }));
  holedWall(E, "z", 11.0, 11.2, 10.4, 22.2, 0, 4.0, EWIN, examWall);
  slab(E, -1.2, 11.2, 0, 4.0, 22.0, 22.2, examWall);
  for (const z of [13.3, 16.8, 20.3]) { slab(E, -1.0, 11.0, 3.78, 4.0, z - 0.14, z + 0.14, oak); }
  wainscot(E, { axis: "z", at: -1.0, n: 1 }, 10.4, 22.0, { top: 1.0, field: oak, trim: walnut, pitch: 0.8 });
  wainscot(E, { axis: "x", at: 10.4, n: 1 }, -1.0, 4.1, { top: 1.0, field: oak, trim: walnut, pitch: 0.8 });
  wainscot(E, { axis: "x", at: 10.4, n: 1 }, 5.3, 11.0, { top: 1.0, field: oak, trim: walnut, pitch: 0.8 });
  wainscot(E, { axis: "x", at: 22.0, n: -1 }, -1.0, 11.0, { top: 0.82, field: oak, trim: walnut, pitch: 0.8 });
  // windows: frames, mullions, sills, radiators
  const winFrame = mat("#f0ebe0", { roughness: 0.5 });
  for (const w of EWIN) {
    const zc = (w.a0 + w.a1) / 2;
    slab(E, 11.0, 11.2, w.y0 - 0.04, w.y0, w.a0, w.a1, winFrame); slab(E, 10.86, 11.05, w.y0 - 0.02, w.y0 + 0.03, w.a0 - 0.06, w.a1 + 0.06, oak);
    for (const z of [w.a0, w.a1]) slab(E, 11.0, 11.2, w.y0, w.y1, z - (z === w.a0 ? 0 : 0.05), z + (z === w.a0 ? 0.05 : 0), winFrame);
    slab(E, 11.0, 11.2, w.y1 - 0.05, w.y1, w.a0, w.a1, winFrame);
    slab(E, 11.07, 11.13, w.y0, w.y1, zc - 0.03, zc + 0.03, winFrame);
    for (const y of [1.75, 2.6]) slab(E, 11.07, 11.13, y - 0.025, y + 0.025, w.a0, w.a1, winFrame);
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w.a1 - w.a0, w.y1 - w.y0), glassMat); p.position.set(11.1, (w.y0 + w.y1) / 2, zc); p.rotation.y = -Math.PI / 2; E.add(p);
    for (let i = 0; i < 14; i++) { const z = w.a0 + 0.12 + i * 0.09; slab(E, 10.86, 10.96, 0.14, 0.72, z - 0.025, z + 0.025, radPaint, { uv: false }); }
    solid(10.84, w.a0, 11.0, w.a1, 0.75);
  }
  // blackboard on the far wall (board face x 1.0..9.0, y 0.95..2.55 at z 21.937, facing the class).
  // Static header on the students' LEFT (+x, world x 4.6..8.9); x 0.95..4.4 is left blank for the writable chalk overlay below.
  const EB = { x0: 1.0, x1: 9.0, y0: 0.95, y1: 2.55, z: 21.937 };
  const examBoardTex = textCanvas(3072, 640, (g, w, h) => {
    const r = rng(61);
    const pxOf = (x) => ((EB.x1 - x) / (EB.x1 - EB.x0)) * w;          // the plane faces -z, so canvas u=0 sits at world x 9.0
    g.fillStyle = "#1c211f"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 30000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "200,210,205"},${r() * 0.05})`; g.fillRect(r() * w, r() * h, 3, 3); }
    for (let i = 0; i < 18; i++) { const x = r() * w, y = r() * h, rr = 150 + r() * 300; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, "rgba(220,230,220,0.07)"); gr.addColorStop(1, "rgba(220,230,220,0)"); g.fillStyle = gr; g.fillRect(x - rr, y - rr, 2 * rr, 2 * rr); }
    // a couple of faint old eraser swipes over the blank half
    for (let i = 0; i < 6; i++) { const x = pxOf(4.3) + r() * (pxOf(1.1) - pxOf(4.3)), y = 80 + r() * (h - 160); g.strokeStyle = `rgba(225,232,225,${0.02 + r() * 0.025})`; g.lineWidth = 50 + r() * 50; g.lineCap = "round"; g.beginPath(); g.moveTo(x - 250, y); g.quadraticCurveTo(x, y + (r() - 0.5) * 60, x + 250 + r() * 200, y + (r() - 0.5) * 40); g.stroke(); }
    const chalk = (t, x, y, size, align = "center") => { g.font = `${size}px ${CHALK_FONT}`; g.textAlign = align; g.textBaseline = "middle"; for (let p = 0; p < 5; p++) { g.fillStyle = `rgba(245,240,226,${p === 4 ? 0.88 : 0.2})`; g.fillText(t, x + (r() - 0.5) * 5, y + (r() - 0.5) * 5); } };
    const hx0 = pxOf(8.9), hx1 = pxOf(4.6), hc = (hx0 + hx1) / 2, hw = hx1 - hx0;
    let fs = 130; g.font = `${fs}px ${CHALK_FONT}`; while (g.measureText("FINAL EXAM — LAW 101").width > hw * 0.9 && fs > 60) { fs -= 2; g.font = `${fs}px ${CHALK_FONT}`; }
    chalk("FINAL EXAM — LAW 101", hc, 165, fs);
    chalk("RESULTS", hc, 350, Math.round(fs * 0.85));
    g.font = `${Math.round(fs * 0.85)}px ${CHALK_FONT}`; const uw = g.measureText("RESULTS").width / 2 + 40;
    g.strokeStyle = "rgba(245,240,226,0.8)"; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(hc - uw, 418); g.quadraticCurveTo(hc, 430, hc + uw, 414); g.stroke();
    chalk("Time allowed: 3 hours", hc, 548, 58);
    g.globalCompositeOperation = "destination-out"; for (let k = 0; k < 20000; k++) { g.fillStyle = `rgba(0,0,0,${r() * 0.5})`; g.fillRect(r() * w, r() * h, 2, 2); } g.globalCompositeOperation = "source-over";
  });
  slab(E, 0.92, 9.08, 0.87, 2.63, 21.94, 22.0, walnut);
  picture(E, EB.x1 - EB.x0, EB.y1 - EB.y0, new THREE.MeshStandardMaterial({ map: examBoardTex, roughness: 0.9, emissive: "#ffffff", emissiveMap: examBoardTex, emissiveIntensity: 0.05 }), (EB.x0 + EB.x1) / 2, (EB.y0 + EB.y1) / 2, EB.z, Math.PI);
  slab(E, 0.92, 9.08, 0.83, 0.87, 21.84, 22.0, walnut);
  // chalk on the tray (one stick at x 3.5, right below the writing area, for the writer to pick up) + an eraser
  const CLASS_CHALK = [3.5, 0.876, 21.9];
  [[2.3, 0.07, 0.05], [CLASS_CHALK[0], 0.075, 0], [6.4, 0.06, -0.12], [7.7, 0.07, 0.2]].forEach(([x, len, a]) => { const c = cyl(E, 0.006, 0.006, len, chalkWhite, x, 0.876, 21.9, 8); c.rotation.set(0, a, Math.PI / 2); });
  box(E, 0.13, 0.03, 0.05, walnut, 8.4, 0.885, 21.9, { ry: 0.05 }); box(E, 0.128, 0.012, 0.048, mat("#5a5a5e", { roughness: 1 }), 8.4, 0.876, 21.9, { ry: 0.05 });

  // writable chalk overlay over the blank part of the board (same chalk look + stroke reveal as the office board)
  const CB = { x0: 0.95, x1: 4.4, y0: 0.95, y1: 2.55, z: 21.93 };
  const CPM = 900, CW = Math.round((CB.x1 - CB.x0) * CPM), CH = Math.round((CB.y1 - CB.y0) * CPM);
  const cbCanvas = document.createElement("canvas"); cbCanvas.width = CW; cbCanvas.height = CH;
  const cbctx = cbCanvas.getContext("2d");
  const CLASS_LINES = ["1. NO SENSE  +  LEGAL", "2. SENSE  +  ILLEGAL", "3. NO SENSE  +  ILLEGAL"];
  const CLINE_Y = [1.78, 1.5, 1.22], CSTART_X = 3.25, CEND_X = 1.95;
  const cpxOfX = (x) => ((CB.x1 - x) / (CB.x1 - CB.x0)) * CW;        // plane faces -z: canvas u=0 at world x 4.4, reads left-to-right for the class
  const cpyOfY = (y) => ((CB.y1 - y) / (CB.y1 - CB.y0)) * CH;
  const classLines = CLASS_LINES.map((text, i) => {
    const LH = 240, c = document.createElement("canvas"); c.width = CW; c.height = LH; const g = c.getContext("2d"), r = rng(150 + i);
    const maxW = cpxOfX(CEND_X) - cpxOfX(CSTART_X);
    let fs = 160; g.font = `${fs}px ${CHALK_FONT}`; while (g.measureText(CLASS_LINES[2]).width > maxW && fs > 56) { fs -= 2; g.font = `${fs}px ${CHALK_FONT}`; }
    const x0 = cpxOfX(CSTART_X), cy = LH / 2;
    g.textBaseline = "middle"; g.lineJoin = "round";
    for (let p = 0; p < 7; p++) { g.fillStyle = `rgba(245,240,226,${p === 6 ? 0.9 : 0.18})`; g.fillText(text, x0 + (r() - 0.5) * 6, cy + (r() - 0.5) * 6 + Math.sin(p) * 2); }
    g.strokeStyle = "rgba(245,240,226,0.5)"; g.lineWidth = 3; g.strokeText(text, x0, cy);
    g.globalCompositeOperation = "destination-out";
    for (let k = 0; k < 14000; k++) { g.fillStyle = `rgba(0,0,0,${0.3 + r() * 0.6})`; const s = 1 + r() * 3.5; g.fillRect(r() * CW, r() * LH, s, s * (0.5 + r())); }
    g.globalCompositeOperation = "source-over";
    const data = g.getImageData(0, 0, CW, LH).data; const colY = new Float32Array(CW).fill(-1); let first = CW, last = 0;
    for (let x = 0; x < CW; x += 2) { let s = 0, n = 0; for (let y = 0; y < LH; y += 3) { const a = data[(y * CW + x) * 4 + 3]; if (a > 60) { s += y; n++; } } if (n > 2) { colY[x] = s / n; if (x + 1 < CW) colY[x + 1] = s / n; first = Math.min(first, x); last = Math.max(last, x); } }
    let prev = cy; for (let x = 0; x < CW; x++) { if (colY[x] < 0) colY[x] = prev; else prev = colY[x]; }
    const sm = new Float32Array(CW); for (let x = 0; x < CW; x++) { let s = 0, n = 0; for (let k = -24; k <= 24; k += 4) { const xx = Math.min(CW - 1, Math.max(0, x + k)); s += colY[xx]; n++; } sm[x] = s / n; }
    return { canvas: c, first, last, col: sm, top: cpyOfY(CLINE_Y[i]) - cy };
  });
  const classState = [0, 0, 0];
  const cbTex = new THREE.CanvasTexture(cbCanvas); cbTex.colorSpace = THREE.SRGBColorSpace; cbTex.anisotropy = 8;
  function redrawClassBoard() {
    cbctx.clearRect(0, 0, CW, CH);
    classLines.forEach((Ln, i) => {
      const kk = classState[i]; if (kk <= 0) return;
      const xe = Math.round(Ln.first + (Ln.last - Ln.first + 8) * Math.min(1, kk));
      cbctx.drawImage(Ln.canvas, 0, 0, Math.max(1, xe), Ln.canvas.height, 0, Ln.top, Math.max(1, xe), Ln.canvas.height);
    });
    cbTex.needsUpdate = true;
  }
  redrawClassBoard();
  {
    const m = new THREE.MeshStandardMaterial({ map: cbTex, transparent: true, depthWrite: false, roughness: 0.9, emissive: "#ffffff", emissiveMap: cbTex, emissiveIntensity: 0.05, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    const ov = picture(E, CB.x1 - CB.x0, CB.y1 - CB.y0, m, (CB.x0 + CB.x1) / 2, (CB.y0 + CB.y1) / 2, CB.z, Math.PI); ov.renderOrder = 2;
  }
  const classBoard = {
    lines: 3,
    write(i, kk) { const v = THREE.MathUtils.clamp(kk, 0, 1); if (classState[i] !== v) { classState[i] = v; redrawClassBoard(); } },
    erase() { if (classState.some((v) => v > 0)) { classState.fill(0); redrawClassBoard(); } },
    tip(i, kk, out = new THREE.Vector3()) {
      const Ln = classLines[i], kc = THREE.MathUtils.clamp(kk, 0, 1);
      const px = Math.min(CW - 1, Math.max(0, Math.round(Ln.first + (Ln.last - Ln.first) * kc)));
      const py = Ln.top + Ln.col[px];
      return out.set(CB.x1 - (px / CW) * (CB.x1 - CB.x0), CB.y1 - (py / CH) * (CB.y1 - CB.y0), CB.z - 0.002);
    }
  };

  // clock above the board, driven by setClock() together with the office clock
  const examHands = {};
  (() => {
    const g = new THREE.Group(); g.position.set(5.0, 3.15, 21.97); g.rotation.y = Math.PI; E.add(g);
    cyl(g, 0.22, 0.22, 0.05, blackPaint, 0, 0, -0.02, 32).rotation.x = Math.PI / 2;
    const f = new THREE.Mesh(new THREE.CircleGeometry(0.2, 32), new THREE.MeshStandardMaterial({ map: textCanvas(512, 512, (c, w, h) => {
      c.fillStyle = "#f6f4ee"; c.fillRect(0, 0, w, h); c.strokeStyle = "#111";
      for (let i = 0; i < 60; i++) { const a = (i / 60) * TAU, r1 = i % 5 ? 232 : 220; c.lineWidth = i % 5 ? 3 : 8; c.beginPath(); c.moveTo(w / 2 + Math.sin(a) * 246, h / 2 - Math.cos(a) * 246); c.lineTo(w / 2 + Math.sin(a) * r1, h / 2 - Math.cos(a) * r1); c.stroke(); }
      c.fillStyle = "#111"; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "700 54px Arial";
      for (let i = 1; i <= 12; i++) { const a = (i / 12) * TAU; c.fillText(String(i), w / 2 + Math.sin(a) * 182, h / 2 - Math.cos(a) * 182); }
    }), roughness: 0.5 }));
    f.position.z = 0.006; g.add(f);
    const hp = new THREE.Group(); hp.position.z = 0.012; g.add(hp); box(hp, 0.012, 0.11, 0.004, blackPaint, 0, 0.045, 0);
    const mp = new THREE.Group(); mp.position.z = 0.016; g.add(mp); box(mp, 0.008, 0.16, 0.004, blackPaint, 0, 0.07, 0);
    sphere(g, 0.008, blackPaint, 0, 0, 0.02, 8);
    examHands.h = hp; examHands.m = mp;
  })();
  function setExamClock(hours) {
    const hm = ((hours % 12) + 12) % 12, m = ((hours % 1) + 1) % 1;
    examHands.h.rotation.z = -(hm / 12) * TAU; examHands.m.rotation.z = -m * TAU;
  }
  setExamClock(14.0);

  // teacher's desk (professor stands behind it at z ~20.75 facing the class; modesty panel on the student side)
  const TD = { x0: 3.8, x1: 6.2, z0: 19.5, z1: 20.3, top: 0.76 };
  slab(E, TD.x0, TD.x1, TD.top - 0.04, TD.top, TD.z0, TD.z1, oak);
  slab(E, TD.x0 + 0.03, TD.x1 - 0.03, TD.top - 0.07, TD.top - 0.04, TD.z0 + 0.03, TD.z1 - 0.03, walnut);
  for (const x of [TD.x0 + 0.06, TD.x1 - 0.06]) {
    slab(E, x - 0.035, x + 0.035, 0.06, TD.top - 0.07, TD.z0 + 0.04, TD.z1 - 0.04, walnut);
    slab(E, x - 0.045, x + 0.045, 0, 0.06, TD.z0 + 0.03, TD.z1 - 0.03, walnutDark);
  }
  // modesty panel facing the class (-z) with three raised fields
  slab(E, TD.x0 + 0.09, TD.x1 - 0.09, 0.14, TD.top - 0.07, TD.z0 + 0.02, TD.z0 + 0.05, walnut);
  for (let i = 0; i < 3; i++) { const a = TD.x0 + 0.16 + i * 0.7, b = a + 0.62; slab(E, a, b, 0.2, TD.top - 0.13, TD.z0 + 0.012, TD.z0 + 0.02, walnutDark); slab(E, a + 0.04, b - 0.04, 0.24, TD.top - 0.17, TD.z0 + 0.006, TD.z0 + 0.012, walnut); }
  // drawer pedestal on the professor's right (+x), drawers facing him
  slab(E, 5.5, TD.x1 - 0.1, 0.06, TD.top - 0.07, TD.z0 + 0.05, TD.z1 - 0.04, walnut);
  for (const [y0, y1] of [[0.08, 0.3], [0.32, 0.5], [0.52, 0.67]]) { slab(E, 5.53, TD.x1 - 0.13, y0, y1, TD.z1 - 0.04, TD.z1 - 0.025, walnutDark); const pull = cyl(E, 0.008, 0.008, 0.09, brass, 5.8, (y0 + y1) / 2, TD.z1 - 0.015, 8); pull.rotation.z = Math.PI / 2; }
  // stacks + box kept to the back and sides of the top; the front-left (x 4.6..5.4, z 19.55..19.8) stays clear for a palm slap
  paperStackE(4.12, 19.93, 12, 0); paperStackE(4.47, 20.07, 9, 1); paperStackE(5.22, 20.1, 6, 2);
  box(E, 0.36, 0.14, 0.27, mat("#a88a5a", { roughness: 0.9 }), 5.82, TD.top + 0.07, 19.86, { ry: 0.1 });
  box(E, 0.2, 0.03, 0.28, mat("#1f3349", { roughness: 0.55 }), 5.82, TD.top + 0.155, 19.88, { ry: -0.08 });
  solid(TD.x0 - 0.02, TD.z0 - 0.02, TD.x1 + 0.02, TD.z1 + 0.02, TD.top);
  // professor's chair behind the desk, facing the class
  const PCH = { x: 4.15, z: 20.85, ry: Math.PI };
  (() => {
    const g = new THREE.Group(); g.position.set(PCH.x, 0, PCH.z); g.rotation.y = PCH.ry; E.add(g);
    for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU + 0.3; const leg = box(g, 0.05, 0.035, 0.3, iron, Math.sin(a) * 0.15, 0.06, Math.cos(a) * 0.15); leg.rotation.y = a; sphere(g, 0.028, blackPaint, Math.sin(a) * 0.29, 0.028, Math.cos(a) * 0.29, 8); }
    cyl(g, 0.03, 0.04, 0.32, chrome, 0, 0.24, 0, 12);
    box(g, 0.48, 0.06, 0.48, iron, 0, 0.41, 0);
    box(g, 0.54, 0.1, 0.52, leatherBrown, 0, 0.485, 0.02); const sf = cyl(g, 0.05, 0.05, 0.54, leatherBrown, 0, 0.485, 0.28, 14); sf.rotation.z = Math.PI / 2;
    box(g, 0.56, 0.7, 0.12, leatherBrown, 0, 0.93, -0.24); const roll = cyl(g, 0.07, 0.07, 0.56, leatherBrown, 0, 1.29, -0.24, 16); roll.rotation.z = Math.PI / 2;
    const btn = mat("#24140a", { roughness: 0.35 });
    for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) sphere(g, 0.01, btn, -0.16 + i * 0.16, 0.72 + j * 0.16, -0.178, 6);
    for (const sx of [-1, 1]) { box(g, 0.09, 0.06, 0.46, leatherBrown, sx * 0.31, 0.7, 0.0); box(g, 0.05, 0.18, 0.05, iron, sx * 0.31, 0.59, 0.05); for (let kk = 0; kk < 5; kk++) sphere(g, 0.007, brass, sx * 0.355, 0.7, -0.18 + kk * 0.09, 6); }
  })();
  solid(PCH.x - 0.32, PCH.z - 0.32, PCH.x + 0.32, PCH.z + 0.36, 1.36);
  // lectern by the left end of the board, angled toward the class
  (() => { const g = new THREE.Group(); g.position.set(0.85, 0, 20.5); g.rotation.y = Math.PI - 0.35; E.add(g); box(g, 0.5, 1.05, 0.4, walnut, 0, 0.525, 0); const top = box(g, 0.62, 0.04, 0.5, walnutDark, 0, 1.12, -0.02); top.rotation.x = -0.25; box(g, 0.66, 0.06, 0.5, walnutDark, 0, 0.03, 0); })();
  solid(0.5, 20.15, 1.2, 20.85, 1.2);
  function paperStackE(x, z, n, seed) { const r = rng(seed + 90); for (let i = 0; i < n; i++) box(E, 0.21, 0.004, 0.297, paper, x + (r() - 0.5) * 0.015, 0.762 + i * 0.0045, z + (r() - 0.5) * 0.015, { ry: (r() - 0.5) * 0.1, shadow: i === n - 1 }); }
  // student desks + chairs
  const deskTop = mat("#b88a58", { roughness: 0.45 });
  const frameM = mat("#3a3d42", { metalness: 0.6, roughness: 0.4 });
  const seatM = mat("#7a5232", { roughness: 0.5 });
  const papers = [0, 1, 2, 3].map((i) => new THREE.MeshStandardMaterial({ map: examPaperTexture(200 + i), roughness: 0.9 }));
  const COLS = [1.6, 3.6, 5.8, 7.8], ROWS = [13.0, 14.6, 16.2, 17.8];
  const HERO = { x: 3.6, z: 14.6 };
  const seats = [];
  const studentDesk = (x, z, hero, k) => {
    const g = new THREE.Group(); g.position.set(x, 0, z); E.add(g);
    box(g, 0.64, 0.03, 0.46, deskTop, 0, 0.725, 0);
    for (const [lx, lz] of [[-0.28, -0.19], [0.28, -0.19], [-0.28, 0.19], [0.28, 0.19]]) box(g, 0.025, 0.71, 0.025, frameM, lx, 0.355, lz);
    box(g, 0.58, 0.012, 0.36, frameM, 0, 0.6, 0.02); box(g, 0.58, 0.1, 0.012, frameM, 0, 0.65, 0.2);
    box(g, 0.6, 0.02, 0.02, frameM, 0, 0.08, 0);
    // chair behind (student faces +z)
    const c = new THREE.Group(); c.position.set(0, 0, -0.55); g.add(c);
    for (const [lx, lz] of [[-0.18, -0.17], [0.18, -0.17], [-0.18, 0.17], [0.18, 0.17]]) box(c, 0.022, 0.44, 0.022, frameM, lx, 0.22, lz);
    box(c, 0.42, 0.03, 0.4, seatM, 0, 0.455, 0); for (const lx of [-0.18, 0.18]) box(c, 0.022, 0.42, 0.022, frameM, lx, 0.68, -0.185); box(c, 0.42, 0.2, 0.025, seatM, 0, 0.78, -0.2); c.rotation.y = (k % 3 - 1) * 0.06;
    if (!hero) {
      const p = picture(g, 0.21, 0.297, papers[k % 4], (k % 2 ? -0.06 : 0.05), 0.7415, 0.0, 0); p.rotation.set(-Math.PI / 2, 0, ((k * 37) % 7 - 3) * 0.05);
      const pen = cyl(g, 0.004, 0.004, 0.14, mat(["#1a1a1a", "#f2c94c", "#1f3349"][k % 3], { roughness: 0.4 }), 0.2, 0.744, 0.05, 6); pen.rotation.set(Math.PI / 2, 0, 0.4 + k);
      seats.push({ x, z: z - 0.55, ry: 0 });
    }
    solid(x - 0.33, z - 0.24, x + 0.33, z + 0.24, 0.74); solid(x - 0.22, z - 0.77, x + 0.22, z - 0.33, 0.9);
  };
  let k = 0; for (const z of ROWS) for (const x of COLS) { studentDesk(x, z, x === HERO.x && z === HERO.z, k++); }
  // backpacks / jackets around (kept away from the hero desk)
  [[1.95, 12.35, "#2a4a6a"], [8.15, 15.95, "#6a2a2a"], [6.15, 17.55, "#2a5a3a"], [1.25, 17.25, "#3a3a3a"], [7.45, 12.4, "#8a6a2a"]].forEach(([x, z, c], i) => { const b = box(E, 0.3, 0.38, 0.18, mat(c, { roughness: 0.9 }), x, 0.19, z, { ry: i * 0.7 }); b.rotation.z = 0.08; });
  // pendant fluorescent fixtures
  const tubeE = new THREE.MeshStandardMaterial({ color: "#fffaf0", emissive: "#fff5e4", emissiveIntensity: 1.8, roughness: 0.3 });
  for (const x of [1.6, 5.0, 8.4]) for (const z of [12.6, 16.0, 19.4]) {
    for (const dz of [-0.5, 0.5]) cyl(E, 0.004, 0.004, 0.55, steel, x, 3.72, z + dz, 4, { shadow: false });
    slab(E, x - 0.16, x + 0.16, 3.38, 3.45, z - 0.65, z + 0.65, mat("#e8e6e0", { metalness: 0.3 }), { uv: false, shadow: false });
    slab(E, x - 0.12, x + 0.12, 3.37, 3.38, z - 0.6, z + 0.6, tubeE, { uv: false, shadow: false });
  }
  // posters on the left wall
  const poster = (t, sub, bg, fg, seed) => textCanvas(768, 1024, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.textAlign = "center"; g.font = "900 96px 'Segoe UI', Arial"; t.split("|").forEach((s, i) => g.fillText(s, w / 2, 260 + i * 110)); g.font = "500 40px 'Segoe UI', Arial"; sub.split("|").forEach((s, i) => g.fillText(s, w / 2, 640 + i * 56)); g.fillRect(w / 2 - 160, 520, 320, 8); });
  framed(E, 0.6, 0.8, poster("SILENCE|PLEASE", "Exams in progress|Phones must be switched off", "#1f3349", "#f2e6c8", 1), -0.995, 1.9, 13.6, Math.PI / 2, { frame: blackPaint, border: 0.02, depth: 0.02 });
  framed(E, 0.6, 0.8, poster("ACADEMIC|INTEGRITY", "Your work. Your name.|Plagiarism is misconduct.", "#7a1a14", "#f6efe0", 2), -0.995, 1.9, 17.2, Math.PI / 2, { frame: blackPaint, border: 0.02, depth: 0.02 });
  framed(E, 0.9, 0.6, paintedLandscape(17), -0.995, 2.1, 20.4, Math.PI / 2, { border: 0.06, depth: 0.04 });
  // coat hooks on the back wall with jackets
  slab(E, 6.2, 9.8, 1.62, 1.72, 10.4, 10.43, walnut); for (let i = 0; i < 8; i++) { const x = 6.4 + i * 0.45; cyl(E, 0.01, 0.01, 0.08, brass, x, 1.66, 10.47, 6).rotation.x = Math.PI / 2; if (i % 3 === 1) { const j = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.2, 0.75, 12, 1, true), mat(["#2a3a5a", "#5a4a3a", "#3a5a4a"][i % 3], { roughness: 0.9, side: THREE.DoubleSide })); j.position.set(x, 1.3, 10.52); j.castShadow = true; E.add(j); } }
  // back wall (entrance side): founders' portraits and a crest above the door
  framed(E, 0.62, 0.82, judgePortrait(), 1.2, 2.45, 10.405, 0, { border: 0.07, depth: 0.05 });
  framed(E, 0.62, 0.82, judgePortrait(), 2.9, 2.45, 10.405, 0, { border: 0.07, depth: 0.05 });
  framed(E, 1.3, 0.85, paintedLandscape(23), 8.0, 2.55, 10.405, 0, { border: 0.08, depth: 0.05 });
  picture(E, 1.1, 0.42, new THREE.MeshStandardMaterial({ map: textCanvas(1536, 586, (g, w, h) => {
    g.fillStyle = "#3a2414"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c9a04a"; g.lineWidth = 14; g.strokeRect(20, 20, w - 40, h - 40);
    g.fillStyle = "#d9b45a"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = "700 120px 'Times New Roman', serif"; g.fillText("FACULTY OF LAW", w / 2, 220);
    g.font = "italic 64px Georgia, serif"; g.fillText("Fiat justitia ruat caelum", w / 2, 400);
  }), roughness: 0.5, metalness: 0.3 }), 4.7, 3.0, 10.405, 0);
  const heroPaperSpot = new THREE.Vector3(HERO.x, 0.7415, HERO.z);

  /* ================================================================== LIGHTS ================================================================== */
  const point = (color, intensity, distance, x, y, z, parent) => { const l = new THREE.PointLight(color, intensity, distance, 2); l.position.set(x, y, z); l.castShadow = false; parent.add(l); l.visible = false; l.userData.base = intensity; return l; };
  const L = {
    lamp: point("#ffbd73", 1.6, 4.0, lampLightPos.x, lampLightPos.y - 0.04, lampLightPos.z, O),
    pendA: point("#ffd49a", 2.2, 6, pendants[0].x, pendants[0].y, pendants[0].z, O),
    pendB: point("#ffd49a", 2.2, 6, pendants[1].x, pendants[1].y, pendants[1].z, O),
    officeSpill: point("#ffcf96", 1.6, 3.2, 2.3, 2.3, 1.4, O),
    officeFill: point("#ffc890", 4.0, 7.5, 1.5, 2.7, 1.3, O),          // warm room bounce near the door; carries the dusk scenes
    corrA: point("#e8f0ff", 2.6, 7.0, 4.7, 2.75, 1.4, C),
    corrB: point("#e8f0ff", 2.6, 7.0, 4.7, 2.75, 7.2, C),
    corrC: point("#e8f0ff", 2.2, 6.5, 4.7, 2.75, -3.5, C),
    corrWarm: point("#ffc88a", 2.0, 4.0, 3.9, 2.4, 2.4, C),
    corrSpill: point("#e8f0ff", 2.5, 3.6, 5.6, 2.6, 1.4, C),
    examSpill: point("#fff2dc", 3.0, 4.5, 4.7, 2.4, 11.6, E),
    examA: point("#fff3e0", 14, 11, 2.5, 3.2, 13.5, E),
    examB: point("#fff3e0", 14, 11, 7.5, 3.2, 13.5, E),
    examC: point("#fff3e0", 14, 11, 5.0, 3.2, 19.0, E)
  };
  const ROOM_LIGHTS = { office: ["lamp", "pendA", "pendB", "officeFill", "corrSpill"], corridor: ["corrA", "corrB", "corrC", "corrWarm", "officeSpill"], exam: ["examA", "examB", "examC", "examSpill"] };
  const ROOM_VIS = { office: ["outside", "shell", "office", "corridor"], corridor: ["outside", "shell", "office", "corridor", "exam"], exam: ["outside", "shell", "corridor", "exam"] };

  // sun shaft through the office window + dust motes
  const shaftGeo = new THREE.BufferGeometry();
  const shaftPos = new Float32Array(8 * 3), shaftCol = new Float32Array(8 * 3);
  shaftGeo.setAttribute("position", new THREE.BufferAttribute(shaftPos, 3)); shaftGeo.setAttribute("color", new THREE.BufferAttribute(shaftCol, 3));
  shaftGeo.setIndex([0, 1, 2, 0, 2, 3, 4, 6, 5, 4, 7, 6, 0, 4, 5, 0, 5, 1, 1, 5, 6, 1, 6, 2, 2, 6, 7, 2, 7, 3, 3, 7, 4, 3, 4, 0]);
  const shaftMat = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.09, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.BackSide, fog: false });
  const shaft = new THREE.Mesh(shaftGeo, shaftMat); shaft.frustumCulled = false; shaft.renderOrder = 5; O.add(shaft);
  const winCorners = [[WIN.x0, WIN.y0], [WIN.x1, WIN.y0], [WIN.x1, WIN.y1], [WIN.x0, WIN.y1]].map(([x, y]) => new THREE.Vector3(x, y, -3.0));
  const travel = new THREE.Vector3();
  const reach = (c, d) => { let t = 30; if (d.y < -1e-4) t = Math.min(t, (c.y - 0.01) / -d.y); if (d.z > 1e-4) t = Math.min(t, (2.98 - c.z) / d.z); if (d.x < -1e-4) t = Math.min(t, (c.x + 3.18) / -d.x); if (d.x > 1e-4) t = Math.min(t, (3.18 - c.x) / d.x); return t; };
  function updateShaft(d) {
    travel.copy(d);
    winCorners.forEach((c, i) => {
      const t = reach(c, d);
      shaftPos.set([c.x, c.y, c.z], i * 3); shaftPos.set([c.x + d.x * t, c.y + d.y * t, c.z + d.z * t], (i + 4) * 3);
      shaftCol.set([1, 0.86, 0.62], i * 3); shaftCol.set([0.25, 0.2, 0.14], (i + 4) * 3);
    });
    shaftGeo.attributes.position.needsUpdate = true; shaftGeo.attributes.color.needsUpdate = true; shaftGeo.computeBoundingSphere();
  }
  const MOTES = 260, moteBase = new Float32Array(MOTES * 3), motePos = new Float32Array(MOTES * 3);
  { const r = rng(90); for (let i = 0; i < MOTES; i++) moteBase.set([r(), r(), r()], i * 3); }
  const moteGeo = new THREE.BufferGeometry(); moteGeo.setAttribute("position", new THREE.BufferAttribute(motePos, 3));
  const moteSprite = canvasTexture(64, 64, (g, w, h) => { const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.4, "rgba(255,255,255,0.5)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
  const moteMat = new THREE.PointsMaterial({ map: moteSprite, color: "#ffe2b0", size: 0.014, sizeAttenuation: true, transparent: true, opacity: 0.8, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const motes = new THREE.Points(moteGeo, moteMat); motes.frustumCulled = false; O.add(motes);
  function placeMotes(t) {
    for (let i = 0; i < MOTES; i++) {
      const u = moteBase[i * 3], v = moteBase[i * 3 + 1], s = moteBase[i * 3 + 2];
      const uu = (u + 0.02 * Math.sin(t * 0.21 + i)) , vv = (v + 0.03 * Math.sin(t * 0.17 + i * 1.7) - 0.004 * t) % 1, ss = (s + 0.01 * t + 0.02 * Math.sin(t * 0.13 + i * 2.3)) % 1;
      const vy = vv < 0 ? vv + 1 : vv;
      const cx = WIN.x0 + (WIN.x1 - WIN.x0) * uu, cy = WIN.y0 + (WIN.y1 - WIN.y0) * vy;
      const c = new THREE.Vector3(cx, cy, -2.95); const tt = reach(c, travel) * ss * 0.85;
      motePos.set([cx + travel.x * tt, cy + travel.y * tt, -2.95 + travel.z * tt], i * 3);
    }
    moteGeo.attributes.position.needsUpdate = true;
  }

  let focused = "office", daylight = 0;
  const v3 = new THREE.Vector3(), lerp = THREE.MathUtils.lerp;
  const col = (a, b, t) => new THREE.Color(a).lerp(new THREE.Color(b), t);
  function aimKey(target, dir, dist, near, far) {
    const key = stage.key; key.target.position.copy(target); key.position.copy(target).addScaledVector(dir.clone().normalize(), dist);
    const c = key.shadow.camera; c.left = -13; c.right = 13; c.top = 13; c.bottom = -13; c.near = near; c.far = far; c.updateProjectionMatrix();
    key.target.updateMatrixWorld();
  }
  function applyOffice() {
    const k = daylight;
    // sun stays nearly straight behind the window so its rays clear the corridor box that sits beside/behind the office
    const dir = new THREE.Vector3(lerp(0.16, 0.08, k), lerp(0.6, 0.2, k), lerp(-0.7, -0.97, k)).normalize();
    aimKey(new THREE.Vector3(0.8, 0, -0.6), dir, 26, 1, 60);
    stage.key.color.copy(col("#ffe3b8", "#ff6a28", k)); stage.key.intensity = lerp(3.4, 0.75, k);
    stage.fill.color.copy(col("#ffeedd", "#8f9cc4", k)); stage.fill.groundColor.copy(col("#6e4a30", "#3a2c28", k)); stage.fill.intensity = lerp(0.62, 0.42, k);
    stage.rim.color.copy(col("#ffd6a0", "#ff8a50", k)); stage.rim.intensity = lerp(1.0, 0.7, k); stage.rim.position.set(3, 4, -7);
    stage.renderer.toneMappingExposure = lerp(1.0, 0.68, k);
    stage.grade.uniforms.tint.value.set(lerp(1.05, 1.04, k), lerp(0.99, 0.93, k), lerp(0.9, 0.98, k));
    scene.environmentIntensity = lerp(0.32, 0.12, k);
    L.officeFill.intensity = L.officeFill.userData.base * lerp(0.25, 0.45, k);
    scene.fog = new THREE.Fog(col("#c9d8e6", "#6a4a5a", k), 30, 140);
    skyU.k.value = Math.min(1, k * 1.3); skyU.sun.value.copy(dir);
    updateShaft(dir.clone().negate()); shaftMat.opacity = lerp(0.085, 0.05, k); moteMat.opacity = lerp(0.8, 0.35, k);
    L.lamp.intensity = L.lamp.userData.base * lerp(1, 2.4, k);
    L.pendA.intensity = L.pendA.userData.base * lerp(0.7, 1.5, k); L.pendB.intensity = L.pendB.userData.base * lerp(0.7, 1.5, k);
    globeMat.emissiveIntensity = lerp(1.4, 2.2, k); bulbMat.emissiveIntensity = lerp(2.6, 3.6, k); shadeGlow.emissiveIntensity = lerp(0.3, 0.6, k);
    for (const m of buildingMats) m.emissiveIntensity = THREE.MathUtils.smoothstep(k, 0.35, 1) * 1.4;
    lampGlass.emissiveIntensity = THREE.MathUtils.smoothstep(k, 0.5, 1) * 2.5;
  }
  function focus(room) {
    if (!ROOM_LIGHTS[room]) throw new Error("campus.focus: unknown room " + room);
    focused = room;
    for (const [name, g] of Object.entries(G)) g.visible = ROOM_VIS[room].includes(name);
    for (const [name, l] of Object.entries(L)) l.visible = ROOM_LIGHTS[room].includes(name);
    shaft.visible = motes.visible = room === "office";
    if (room === "office") { applyOffice(); return; }
    skyU.k.value = 0; for (const m of buildingMats) m.emissiveIntensity = 0; lampGlass.emissiveIntensity = 0;
    if (room === "corridor") {
      aimKey(new THREE.Vector3(4.7, 0, 2.0), new THREE.Vector3(0.07, 1, 0), 2.9, 0.02, 8);
      stage.key.color.set("#eef3ff"); stage.key.intensity = 0.95;
      stage.fill.color.set("#e2ebff"); stage.fill.groundColor.set("#6e6656"); stage.fill.intensity = 0.6;
      stage.rim.color.set("#ffd2a0"); stage.rim.intensity = 0.7; stage.rim.position.set(-3, 4, -6);
      stage.renderer.toneMappingExposure = 0.9;
      stage.grade.uniforms.tint.value.set(0.99, 1.0, 1.02);
      scene.environmentIntensity = 0.45;
      skyU.sun.value.set(0.4, 0.6, -0.7).normalize();
      scene.fog = new THREE.Fog("#cdd6e0", 40, 160);
    } else applyExam();
  }
  // exam hall: k = 0 bright late-morning daylight, k = 1 dusk (low orange sun raking through the tall x = 11 windows, deep orange-to-blue sky,
  // ~33 % lower exposure, cool blue fill, the fluorescent fixtures carrying the interior)
  function applyExam() {
    const k = daylight, ks = THREE.MathUtils.smoothstep(k, 0, 1);
    const dir = new THREE.Vector3(1, lerp(0.62, 0.3, k), lerp(-0.32, -0.3, k)).normalize();
    aimKey(new THREE.Vector3(5.0, 0, 16.2), dir, 26, 1, 60);
    stage.key.color.copy(col("#fff1d8", "#ff7a32", ks)); stage.key.intensity = lerp(3.8, 5.0, k);
    stage.fill.color.copy(col("#eef4ff", "#7086c2", ks)); stage.fill.groundColor.copy(col("#8a7258", "#3a2e34", ks)); stage.fill.intensity = lerp(0.7, 0.2, k);
    stage.rim.color.copy(col("#fff0d8", "#ff9a5c", ks)); stage.rim.intensity = lerp(0.8, 0.55, k); stage.rim.position.set(8, 5, 4);
    stage.renderer.toneMappingExposure = lerp(0.88, 0.58, k);
    stage.grade.uniforms.tint.value.set(lerp(1.02, 0.98, k), lerp(1.0, 0.9, k), lerp(0.97, 0.95, k));
    scene.environmentIntensity = lerp(0.55, 0.1, k);
    scene.fog = new THREE.Fog(col("#dfe8f0", "#6a4a5a", ks), 30, 150);
    skyU.k.value = Math.min(1, k * 1.15); skyU.sun.value.copy(dir);
    for (const m of buildingMats) m.emissiveIntensity = THREE.MathUtils.smoothstep(k, 0.35, 1) * 1.4;
    lampGlass.emissiveIntensity = THREE.MathUtils.smoothstep(k, 0.5, 1) * 2.5;
    const tubeCol = col("#fff3e0", "#f2f4ff", ks);
    for (const n of ["examA", "examB", "examC"]) { L[n].color.copy(tubeCol); L[n].intensity = L[n].userData.base * lerp(1.0, 0.78, k); }
    L.examSpill.intensity = L.examSpill.userData.base * lerp(1.0, 1.4, k);
    tubeE.emissiveIntensity = lerp(1.8, 2.6, k);
  }
  function setDaylight(k) { daylight = THREE.MathUtils.clamp(k, 0, 1); if (focused === "office") applyOffice(); else if (focused === "exam") applyExam(); }
  function setClocks(hours) { setClock(hours); setExamClock(hours); }

  /* ================================================================== board API ================================================================== */
  const board = {
    lines: 3,
    write(i, kk) { const v = THREE.MathUtils.clamp(kk, 0, 1); if (boardState[i] !== v) { boardState[i] = v; boardDirty = true; } if (boardDirty) redrawBoard(); },
    erase() { if (boardState.some((v) => v > 0)) { boardState.fill(0); redrawBoard(); } },
    tip(i, kk, out = new THREE.Vector3()) {
      const Ln = lines[i], kc = THREE.MathUtils.clamp(kk, 0, 1);
      const px = Math.min(BW - 1, Math.max(0, Math.round(Ln.first + (Ln.last - Ln.first) * kc)));
      const py = Ln.top + Ln.col[px];
      return out.set(BOARD.x + 0.004, BOARD.y1 - (py / BH) * (BOARD.y1 - BOARD.y0), BOARD.z1 - (px / BW) * (BOARD.z1 - BOARD.z0));
    }
  };

  function tick(t) { if (motes.visible) placeMotes(t); }

  // transparent effects (sun shaft, glass, lettering, motes) must not write into the GTAO depth/normal pass:
  // when rendered with an override material, draw nothing.
  root.traverse((o) => {
    if (!(o.isMesh || o.isPoints) || !o.material || Array.isArray(o.material) || !o.material.transparent) return;
    let saved = null;
    o.onBeforeRender = (r, s, c, geo, m) => { if (m !== o.material) { saved = geo.drawRange.count; geo.drawRange.count = 0; } };
    o.onAfterRender = (r, s, c, geo) => { if (saved !== null) { geo.drawRange.count = saved; saved = null; } };
  });

  focus("office"); placeMotes(0);

  return {
    focus, tick, setDaylight, setClock: setClocks, setDoor, board, classBoard,
    spots: {
      profDesk: [0, -2.0], studentDesk: [0.15, -0.1], boardStand: [-2.45, 0.2],
      doorIn: [2.6, 1.4], doorOut: [3.9, 1.4], corridorStart: [4.7, 9.2],
      heroDesk: [HERO.x, HERO.z], heroStand: [HERO.x + 0.62, HERO.z - 0.45],
      teacherDesk: [5.0, 19.9], teacherDeskTopY: TD.top, profStand: [5.0, 20.75], deskFront: [5.0, 19.05],
      boardStandClass: [3.6, 21.45], classChalkTray: CLASS_CHALK.slice(), profChair: [PCH.x, PCH.z]
    },
    deskTopY: DESK.top, examDeskTopY: 0.74,
    photo, heroPaperSpot, seats, solids,
    groups: G, lights: L, clock: CLOCK.clone()
  };
}
