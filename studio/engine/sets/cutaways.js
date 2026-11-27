// Cutaway sets for the comedy short, far from the campus at the origin:
//   WEDDING — sunny garden ceremony centred at world (60, 0, 0): flower arch, white chairs, aisle runner, fairy lights, cake, tent.
//   HOUSE   — cosy suburban house at night centred at world (100, 0, 0): porch, red front door (opens inward), lit entry hall.
// Each set lives in its own group with its own sky dome. A camera gate (scene.onBeforeRender) shows a set only while the camera is
// near it, so the domes and point lights never leak into other locations. Lighting/fog is applied only by wedding.focus()/house.focus().
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const WEDDING_AT = new THREE.Vector3(60, 0, 0);
const HOUSE_AT = new THREE.Vector3(100, 0, 0);

function canvasTexture(w, h, draw, repeat) {
  const canvas = document.createElement("canvas");
  canvas.width = w; canvas.height = h;
  draw(canvas.getContext("2d"), w, h);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  if (repeat) { texture.wrapS = texture.wrapT = THREE.RepeatWrapping; texture.repeat.set(repeat[0], repeat[1]); }
  return texture;
}
const withRepeat = (tex, rx, ry) => { const t = tex.clone(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.needsUpdate = true; return t; };

function rng(seed) {
  let s = seed >>> 0;
  return () => { s = (s + 0x6d2b79f5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const dummy = new THREE.Object3D();
const xform = (geometry, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) => {
  dummy.position.set(x, y, z); dummy.rotation.set(rx, ry, rz); dummy.scale.set(sx, sy, sz); dummy.updateMatrix();
  return geometry.clone().applyMatrix4(dummy.matrix);
};

// many copies of one small mesh with per-instance colour (flowers, leaves, chairs, pickets, bulbs ...)
class Scatter {
  constructor(geometry, material) { this.geometry = geometry; this.material = material; this.items = []; }
  add(x, y, z, { s = 1, sx, sy, sz, rx = 0, ry = 0, rz = 0, color = "#ffffff" } = {}) { this.items.push([x, y, z, rx, ry, rz, sx ?? s, sy ?? s, sz ?? s, color]); return this; }
  build(parent, castShadow = true) {
    if (!this.items.length) return null;
    const mesh = new THREE.InstancedMesh(this.geometry, this.material, this.items.length);
    const c = new THREE.Color();
    this.items.forEach(([x, y, z, rx, ry, rz, sx, sy, sz, color], i) => {
      dummy.position.set(x, y, z); dummy.rotation.set(rx, ry, rz); dummy.scale.set(sx, sy, sz); dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix); mesh.setColorAt(i, c.set(color));
    });
    mesh.castShadow = castShadow; mesh.receiveShadow = true;
    mesh.computeBoundingSphere();
    parent.add(mesh); this.mesh = mesh; return mesh;
  }
}

// faceted, slightly lumpy blob (tree canopies, hedges, shrubs)
function blobGeometry(seed, detail = 1, jitter = 0.16) {
  const g = new THREE.IcosahedronGeometry(1, detail), p = g.attributes.position, r = rng(seed), seen = new Map();
  for (let i = 0; i < p.count; i++) {
    const k = `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;
    if (!seen.has(k)) seen.set(k, 1 + (r() - 0.5) * 2 * jitter);
    const f = seen.get(k); p.setXYZ(i, p.getX(i) * f, p.getY(i) * f * 0.92, p.getZ(i) * f);
  }
  g.computeVertexNormals(); return g;
}
// a leaf: a folded diamond (4 triangles), tip along +y
function leafGeometry() {
  const g = new THREE.BufferGeometry();
  const v = [0, 0, 0, -0.42, 0.45, 0.06, 0, 0.5, 0.12, 0, 0, 0, 0, 0.5, 0.12, 0.42, 0.45, 0.06, -0.42, 0.45, 0.06, 0, 1, 0, 0, 0.5, 0.12, 0, 0.5, 0.12, 0, 1, 0, 0.42, 0.45, 0.06];
  g.setAttribute("position", new THREE.Float32BufferAttribute(v, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(new Array(24).fill(0.5), 2));
  g.computeVertexNormals(); return g;
}

function skyDome(parent, radius, texture) {
  const dome = new THREE.Mesh(new THREE.SphereGeometry(radius, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2 + 0.08),
    new THREE.MeshBasicMaterial({ map: texture, side: THREE.BackSide, fog: false, depthWrite: true }));
  parent.add(dome); return dome;
}

export function buildCutaways(stage) {
  const scene = stage.scene;
  const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...extra });
  const box = (parent, w, h, d, material, x, y, z, shadow = true) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = shadow; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const cyl = (parent, rt, rb, h, material, x, y, z, seg = 16, shadow = true) => {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = shadow; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const plane = (parent, w, h, material, x, y, z, ry = 0, rx = 0) => {
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), material);
    mesh.position.set(x, y, z); mesh.rotation.set(rx, ry, 0, "YXZ"); mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const blobs = Array.from({ length: 6 }, (_, i) => blobGeometry(11 + i * 7, 1, 0.17));
  const blobsCoarse = Array.from({ length: 4 }, (_, i) => blobGeometry(91 + i * 5, 0, 0.12));
  const LEAF = leafGeometry(); const cypressGeo = new THREE.SphereGeometry(1, 12, 12);
  const sway = []; // groups that breathe in the wind

  function grassTexture(base, strokes, seed, stripes = 0.05, daisies = 0) {
    return canvasTexture(512, 512, (g, w, h) => {
      g.fillStyle = base; g.fillRect(0, 0, w, h);
      const r = rng(seed);
      for (let i = 0; i < 2600; i++) { // soft mottling
        g.fillStyle = strokes[i % strokes.length]; g.globalAlpha = 0.18; g.beginPath(); g.arc(r() * w, r() * h, 6 + r() * 18, 0, 7); g.fill();
      }
      g.globalAlpha = 1; g.lineCap = "round";
      for (let i = 0; i < 9000; i++) {
        const x = r() * w, y = r() * h, l = 3 + r() * 7, a = -Math.PI / 2 + (r() - 0.5) * 0.9;
        g.strokeStyle = strokes[(r() * strokes.length) | 0]; g.lineWidth = 1 + r() * 1.2;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
      }
      for (let i = 0; i < daisies; i++) { g.fillStyle = r() < 0.75 ? "#f6f4ea" : "#f4d65a"; g.beginPath(); g.arc(r() * w, r() * h, 1.6, 0, 7); g.fill(); }
      if (stripes) { g.fillStyle = `rgba(255,255,230,${stripes})`; g.fillRect(0, 0, w / 2, h); g.fillStyle = `rgba(0,30,0,${stripes})`; g.fillRect(w / 2, 0, w / 2, h); }
    });
  }

  function makeTree(parent, x, z, { h = 6, r = 1.8, trunk, leaves, seed = 1, kind = "round" }) {
    const rr = rng(seed), g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = rr() * 6.28; parent.add(g);
    const trunkMat = trunk;
    if (kind === "pine") {
      cyl(g, 0.12 * h / 6, 0.2 * h / 6, h * 0.35, trunkMat, 0, h * 0.17, 0, 7);
      const tiers = 4;
      for (let i = 0; i < tiers; i++) {
        const cr = r * (1 - i / (tiers + 0.6)), ch = h * 0.38;
        const cone = new THREE.Mesh(new THREE.ConeGeometry(cr, ch, 7), leaves[(i + seed) % leaves.length]);
        cone.position.y = h * 0.25 + i * h * 0.19 + ch / 2; cone.rotation.y = rr() * 3; cone.castShadow = true; cone.receiveShadow = true; g.add(cone);
      }
    } else if (kind === "cypress") {
      cyl(g, 0.07, 0.11, h * 0.25, trunkMat, 0, h * 0.12, 0, 6);
      for (let i = 0; i < 1; i++) { const c = new THREE.Mesh(cypressGeo, leaves[seed % leaves.length]), f = 1;
      c.scale.set(r * f, h * 0.46, r * f); c.position.y = h * 0.54; c.rotation.y = seed; c.castShadow = true; c.receiveShadow = true; g.add(c); }
    } else {
      cyl(g, 0.1 * h / 6, 0.2 * h / 6, h * 0.55, trunkMat, 0, h * 0.27, 0, 7);
      const n = 4 + ((rr() * 3) | 0);
      for (let i = 0; i < n; i++) {
        const a = rr() * 6.28, d = i === 0 ? 0 : r * (0.45 + rr() * 0.3), s = i === 0 ? r : r * (0.55 + rr() * 0.3);
        const c = new THREE.Mesh(blobs[(seed + i) % blobs.length], leaves[(seed + i) % leaves.length]);
        c.scale.set(s, s * 0.85, s); c.position.set(Math.cos(a) * d, h * 0.66 + (i === 0 ? 0.25 * r : (rr() - 0.3) * r * 0.7), Math.sin(a) * d);
        c.castShadow = true; c.receiveShadow = true; g.add(c);
        if (i > 0 && i < 3) { // a visible branch into the side clumps
          const b = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.06, d * 1.1, 5), trunkMat);
          b.position.set(Math.cos(a) * d * 0.45, h * 0.5 + 0.1, Math.sin(a) * d * 0.45); b.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9); g.add(b);
        }
      }
    }
    sway.push({ g, ph: rr() * 6.28, amp: kind === "cypress" ? 0.006 : 0.011 });
    return g;
  }

  /* =====================================================================================================
     A. WEDDING  (local coords, group at world (60,0,0); +z faces the guests / camera)
     ===================================================================================================== */
  const W = new THREE.Group(); W.name = "cutaway-wedding"; W.position.copy(WEDDING_AT); scene.add(W);
  const wr = rng(2024);
  const white = mat("#f6f3ec", { roughness: 0.55 });
  const whiteWood = mat("#f1ece2", { roughness: 0.7 });
  const roseMat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6, flatShading: true });
  const leafMat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.65, flatShading: true, side: THREE.DoubleSide });
  const roses = new Scatter(new THREE.DodecahedronGeometry(1, 0), roseMat);
  const filler = new Scatter(new THREE.IcosahedronGeometry(1, 0), roseMat);
  const leaves = new Scatter(LEAF, leafMat);
  const ROSE = ["#fbf8f3", "#fbf8f3", "#f6e2dc", "#f2c5c2", "#eaa9a8", "#de7f8a", "#f6d8bd", "#fff1e3", "#c4566a"];
  const GREEN = ["#4f7a3a", "#5d8a44", "#3f6b33", "#7a9a5a", "#93ab88", "#a3b9a2"];
  const pick = (arr, r = wr) => arr[(r() * arr.length) | 0];
  const rose = (x, y, z, s, color = pick(ROSE)) => roses.add(x, y, z, { s, sy: s * 0.78, rx: wr() * 6, ry: wr() * 6, rz: wr() * 6, color });
  const leaf = (x, y, z, s, color = pick(GREEN)) => leaves.add(x, y, z, { s, rx: (wr() - 0.5) * 3, ry: wr() * 6.28, rz: (wr() - 0.5) * 3.4, color });
  const bunch = (x, y, z, radius, n, { leafN = n, palette = ROSE, flat = 1 } = {}) => {
    for (let i = 0; i < n; i++) { const a = wr() * 6.28, d = Math.sqrt(wr()) * radius; rose(x + Math.cos(a) * d, y + (wr() - 0.5) * radius * 0.6 * flat, z + Math.sin(a) * d * 0.8, 0.022 + wr() * 0.018, pick(palette)); }
    for (let i = 0; i < leafN; i++) { const a = wr() * 6.28, d = radius * (0.6 + wr() * 0.6); leaf(x + Math.cos(a) * d, y + (wr() - 0.6) * radius, z + Math.sin(a) * d * 0.8, 0.05 + wr() * 0.04); }
    for (let i = 0; i < n * 0.6; i++) { const a = wr() * 6.28, d = wr() * radius * 1.1; filler.add(x + Math.cos(a) * d, y + (wr() - 0.3) * radius * 0.7, z + Math.sin(a) * d * 0.8, { s: 0.008 + wr() * 0.006, color: "#ffffff" }); }
  };

  // --- sky dome: bright gradient, soft clouds, hazy distant tree line ---
  const daySky = canvasTexture(2048, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, "#3f84d8"); gr.addColorStop(0.45, "#76b0e8"); gr.addColorStop(0.78, "#b9daf2"); gr.addColorStop(0.9, "#e4f0f2"); gr.addColorStop(1, "#eef3ea");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(7);
    for (let c = 0; c < 26; c++) {
      const cx = r() * w, cy = h * (0.18 + r() * 0.6), sz = 30 + r() * 50 * (cy / h + 0.4), n = 8 + ((r() * 8) | 0);
      for (let k = 0; k < n; k++) {
        const px = cx + (r() - 0.5) * sz * 4, py = cy + (r() - 0.7) * sz * 0.8, rad = sz * (0.5 + r() * 0.7);
        for (const ox of [-w, 0, w]) {
          const rg = g.createRadialGradient(px + ox, py, 0, px + ox, py, rad);
          rg.addColorStop(0, "rgba(255,255,255,0.85)"); rg.addColorStop(0.55, "rgba(250,252,255,0.45)"); rg.addColorStop(1, "rgba(255,255,255,0)");
          g.fillStyle = rg; g.fillRect(px + ox - rad, py - rad, rad * 2, rad * 2);
        }
      }
    }
    const band = (base, amp, color, seed) => {
      const q = rng(seed); g.fillStyle = color; g.beginPath(); g.moveTo(0, h);
      const ph = [q() * 6, q() * 6, q() * 6];
      for (let x = 0; x <= w; x += 4) {
        const y = base - amp * (0.5 + 0.25 * Math.sin(x / w * 6.283 * 3 + ph[0]) + 0.18 * Math.sin(x / w * 6.283 * 11 + ph[1]) + 0.12 * Math.abs(Math.sin(x / w * 6.283 * 37 + ph[2])));
        g.lineTo(x, y);
      }
      g.lineTo(w, h); g.closePath(); g.fill();
    };
    band(h * 0.9, h * 0.07, "#a9c3b4", 3); band(h * 0.935, h * 0.06, "#86a98a", 5); band(h * 0.955, h * 0.04, "#6f9772", 9);
  });
  skyDome(W, 30, daySky);

  // --- lawn ---
  const lawnTex = grassTexture("#6e9e44", ["#5c8f38", "#7cb04f", "#8bbd5a", "#4f7f31", "#6a9a3f"], 13, 0.045, 50);
  lawnTex.wrapS = lawnTex.wrapT = THREE.RepeatWrapping; lawnTex.repeat.set(26, 26);
  const lawn = new THREE.Mesh(new THREE.CircleGeometry(30, 72), new THREE.MeshStandardMaterial({ map: lawnTex, roughness: 0.95 }));
  lawn.rotation.x = -Math.PI / 2; lawn.receiveShadow = true; W.add(lawn);

  // --- aisle runner with petals ---
  const runnerTex = canvasTexture(256, 1024, (g, w, h) => {
    g.fillStyle = "#fbfaf6"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(200,190,170,0.35)"; g.lineWidth = 3; g.strokeRect(14, -4, w - 28, h + 8);
    g.strokeStyle = "rgba(210,200,180,0.25)"; g.lineWidth = 1;
    const r = rng(4); for (let i = 0; i < 160; i++) { const y = r() * h; g.beginPath(); g.moveTo(20, y); g.bezierCurveTo(w * 0.3, y + 8, w * 0.7, y - 8, w - 20, y + (r() - 0.5) * 6); g.stroke(); }
  });
  box(W, 1.0, 0.008, 6.8, new THREE.MeshStandardMaterial({ map: runnerTex, roughness: 0.9 }), 0, 0.004, 2.3, false);
  const petals = new Scatter(new THREE.CircleGeometry(1, 7), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.7, side: THREE.DoubleSide }));
  const PETAL = ["#f7c9cf", "#f2a6b2", "#ffffff", "#e66f84", "#fbe3e6", "#c94b63"];
  for (let i = 0; i < 520; i++) {
    const edge = wr() < 0.55, x = edge ? (wr() < 0.5 ? -1 : 1) * (0.32 + wr() * 0.32) : (wr() - 0.5) * 0.9, z = -1.0 + wr() * 6.6;
    petals.add(x, 0.0105 + (i % 9) * 0.0004, z, { sx: 0.022 + wr() * 0.012, sy: 0.016 + wr() * 0.008, rx: -Math.PI / 2 + (wr() - 0.5) * 0.3, rz: wr() * 6.28, color: pick(PETAL) });
  }
  petals.build(W, false);

  // --- the arch: double white posts, round top, crossbars, flowers + greenery + sheer drapes ---
  const ARCH_Z = -1.6, ARCH_R = 1.0, ARCH_Y = 2.3;
  const archParts = [];
  for (const zz of [-1.44, -1.76]) {
    for (const sx of [-1, 1]) archParts.push(xform(new THREE.BoxGeometry(0.09, ARCH_Y, 0.09), sx * ARCH_R, ARCH_Y / 2, zz));
    archParts.push(xform(new THREE.TorusGeometry(ARCH_R, 0.045, 6, 40, Math.PI), 0, ARCH_Y, zz));
  }
  for (let i = 0; i <= 12; i++) { const a = (i / 12) * Math.PI; archParts.push(xform(new THREE.BoxGeometry(0.05, 0.05, 0.38), Math.cos(a) * ARCH_R, ARCH_Y + Math.sin(a) * ARCH_R, ARCH_Z)); }
  for (const sx of [-1, 1]) {
    for (let y = 0.35; y < 2.2; y += 0.3) archParts.push(xform(new THREE.BoxGeometry(0.035, 0.035, 0.34), sx * ARCH_R, y, ARCH_Z));
    archParts.push(xform(new THREE.BoxGeometry(0.2, 0.08, 0.52), sx * ARCH_R, 0.04, ARCH_Z));
  }
  const arch = new THREE.Mesh(mergeGeometries(archParts), whiteWood); arch.castShadow = true; arch.receiveShadow = true; W.add(arch);
  // flowers: lush cascade over the top-left corner and down the left post, a lighter cluster on the right
  const arcPt = (a, dr = 0) => [Math.cos(a) * (ARCH_R + dr), ARCH_Y + Math.sin(a) * (ARCH_R + dr)];
  for (let i = 0; i < 520; i++) {
    const u = wr(), a = Math.PI * (u < 0.72 ? 0.42 + Math.pow(wr(), 0.6) * 0.58 : wr() * 0.38);
    const [x, y] = arcPt(a, (wr() - 0.3) * 0.2), z = ARCH_Z + (wr() - 0.35) * 0.5;
    rose(x, y, z, 0.022 + wr() * 0.022);
    if (i % 2 === 0) leaf(x + (wr() - 0.5) * 0.25, y + (wr() - 0.5) * 0.2, z + (wr() - 0.5) * 0.3, 0.055 + wr() * 0.045);
    if (i % 2 === 0) filler.add(x + (wr() - 0.5) * 0.3, y + (wr() - 0.5) * 0.25, z + (wr() - 0.5) * 0.3, { s: 0.009 + wr() * 0.006 });
  }
  for (let i = 0; i < 240; i++) { // cascade down the left post
    const y = ARCH_Y - Math.pow(wr(), 1.4) * 1.45, spread = 0.12 + (y - 0.8) * 0.06;
    const x = -ARCH_R + (wr() - 0.5) * spread * 2, z = ARCH_Z + (wr() - 0.3) * 0.45;
    rose(x, y, z, 0.02 + wr() * 0.02); leaf(x + (wr() - 0.5) * 0.2, y + (wr() - 0.5) * 0.15, z + (wr() - 0.5) * 0.2, 0.05 + wr() * 0.04);
  }
  for (let i = 0; i < 90; i++) { const y = ARCH_Y - wr() * 0.6, x = ARCH_R + (wr() - 0.5) * 0.25, z = ARCH_Z + (wr() - 0.3) * 0.4; rose(x, y, z, 0.02 + wr() * 0.018); leaf(x, y + (wr() - 0.5) * 0.2, z + (wr() - 0.5) * 0.2, 0.05 + wr() * 0.04); }
  for (let s = 0; s < 16; s++) { // hanging greenery strands from the top
    const a = Math.PI * (0.45 + wr() * 0.5), [x0, y0] = arcPt(a, 0.05), z0 = ARCH_Z + (wr() - 0.3) * 0.3, len = 4 + ((wr() * 6) | 0);
    for (let k = 0; k < len; k++) leaves.add(x0 + Math.sin(k * 1.3 + s) * 0.03, y0 - k * 0.07, z0 + 0.02, { s: 0.055 - k * 0.003, rx: Math.PI + (wr() - 0.5) * 0.6, ry: wr() * 6.28, rz: (wr() - 0.5) * 0.8, color: pick(GREEN) });
  }
  // urns at the foot of the posts
  for (const sx of [-1, 1]) {
    const ux = sx * (ARCH_R + 0.32), uz = ARCH_Z + 0.25;
    cyl(W, 0.17, 0.11, 0.32, white, ux, 0.16, uz, 16); cyl(W, 0.2, 0.17, 0.05, white, ux, 0.33, uz, 16);
    bunch(ux, 0.5, uz, 0.2, 26, { leafN: 30 });
  }
  // sheer drapes tied at the posts
  const drapeMat = new THREE.MeshStandardMaterial({ color: "#fffdf8", roughness: 0.9, transparent: true, opacity: 0.72, side: THREE.DoubleSide, depthWrite: false });
  function drape(x0, z0, top, outward) {
    const cols = 14, rows = 40, pos = [], idx = [], uv = [];
    for (let j = 0; j <= rows; j++) {
      const v = j / rows, y = top - v * top;
      const tie = 0.42, gather = v < tie ? 1 - (v / tie) * 0.72 : 0.28 + ((v - tie) / (1 - tie)) * 0.85;
      const width = 0.5 * gather;
      for (let i = 0; i <= cols; i++) {
        const u = i / cols;
        const x = x0 + outward * (u - 0.5) * width + outward * (v > tie ? (v - tie) * 0.25 : 0);
        const z = z0 + Math.sin(u * Math.PI * 6) * 0.03 * (0.5 + gather) + (v > 0.92 ? (v - 0.92) * 1.6 : 0);
        pos.push(x, Math.max(0.006, y), z); uv.push(u, 1 - v);
      }
    }
    for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) { const a = j * (cols + 1) + i, b = a + cols + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, drapeMat); m.castShadow = false; W.add(m);
    const tieRing = new THREE.Mesh(new THREE.TorusGeometry(0.075, 0.018, 6, 16), mat("#d9a1a8", { roughness: 0.6 }));
    tieRing.position.set(x0 + outward * 0.02, top * (1 - 0.42), z0); tieRing.rotation.x = Math.PI / 2; W.add(tieRing);
    return m;
  }
  const drapes = [drape(-ARCH_R - 0.03, ARCH_Z + 0.22, ARCH_Y + 0.35, 1), drape(ARCH_R + 0.03, ARCH_Z + 0.22, ARCH_Y + 0.35, -1)];

  // flower pedestals and lanterns flanking the arch
  for (const sx of [-1, 1]) {
    const px = sx * 1.75, pz = -1.15;
    cyl(W, 0.12, 0.14, 0.95, white, px, 0.475, pz, 12); cyl(W, 0.2, 0.2, 0.06, white, px, 0.03, pz, 12); cyl(W, 0.19, 0.12, 0.08, white, px, 0.98, pz, 12);
    bunch(px, 1.13, pz, 0.26, 40, { leafN: 44 });
    for (let k = 0; k < 7; k++) leaves.add(px + sx * 0.12 + (wr() - 0.5) * 0.1, 1.0 - k * 0.07, pz + 0.15, { s: 0.06, rx: Math.PI, rz: (wr() - 0.5), color: pick(GREEN) }); // trailing
  }
  const lanternGlass = new THREE.MeshStandardMaterial({ color: "#fff6e0", roughness: 0.15, transparent: true, opacity: 0.35, depthWrite: false });
  const flameMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.5, 0.7) });
  const flames = [];
  for (const [lx, lz] of [[-1.35, -1.05], [1.35, -1.05], [-1.0, 0.0], [1.0, 0.0]]) {
    box(W, 0.2, 0.02, 0.2, white, lx, 0.01, lz); box(W, 0.2, 0.02, 0.2, white, lx, 0.36, lz);
    for (const [ox, oz] of [[-0.09, -0.09], [0.09, -0.09], [-0.09, 0.09], [0.09, 0.09]]) box(W, 0.018, 0.34, 0.018, white, lx + ox, 0.19, lz + oz, false);
    box(W, 0.17, 0.33, 0.17, lanternGlass, lx, 0.19, lz, false);
    cyl(W, 0.035, 0.035, 0.1, "#f8f1e0", lx, 0.07, lz, 10, false);
    const f = new THREE.Mesh(new THREE.SphereGeometry(0.012, 8, 6), flameMat); f.scale.y = 1.8; f.position.set(lx, 0.14, lz); W.add(f); flames.push(f);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.006, 4, 12), mat("#d9b56a", { metalness: 0.8, roughness: 0.3 })); ring.position.set(lx, 0.4, lz); W.add(ring);
  }

  // --- white chairs with ribbon bows on the aisle seats ---
  const chairParts = [xform(new THREE.BoxGeometry(0.42, 0.04, 0.4), 0, 0.45, 0)];
  for (const [lx, lz] of [[-0.18, -0.17], [0.18, -0.17], [-0.18, 0.17], [0.18, 0.17]]) chairParts.push(xform(new THREE.CylinderGeometry(0.016, 0.013, 0.45, 6), lx, 0.225, lz));
  for (const lx of [-0.18, 0.18]) chairParts.push(xform(new THREE.CylinderGeometry(0.016, 0.016, 0.52, 6), lx, 0.72, 0.18, -0.08));
  for (const y of [0.97, 0.72, 0.6]) chairParts.push(xform(new THREE.BoxGeometry(0.38, y > 0.9 ? 0.05 : 0.025, 0.025), 0, y, 0.18 + (y - 0.6) * 0.08));
  for (const lx of [-0.06, 0.06]) chairParts.push(xform(new THREE.BoxGeometry(0.018, 0.36, 0.018), lx, 0.79, 0.198));
  chairParts.push(xform(new THREE.BoxGeometry(0.36, 0.018, 0.018), 0, 0.17, -0.17), xform(new THREE.BoxGeometry(0.36, 0.018, 0.018), 0, 0.17, 0.17));
  const chairs = new Scatter(mergeGeometries(chairParts), mat("#ffffff", { roughness: 0.45 }));
  const cushions = new Scatter(new THREE.BoxGeometry(0.37, 0.035, 0.35), mat("#ffffff", { roughness: 0.95 }));
  const bowParts = [xform(new THREE.ConeGeometry(0.05, 0.11, 6), -0.055, 0, 0, 0, 0, Math.PI / 2, 1, 1, 0.4), xform(new THREE.ConeGeometry(0.05, 0.11, 6), 0.055, 0, 0, 0, 0, -Math.PI / 2, 1, 1, 0.4),
    xform(new THREE.SphereGeometry(0.022, 8, 6), 0, 0, 0), xform(new THREE.BoxGeometry(0.035, 0.22, 0.006), -0.03, -0.12, 0, 0, 0, 0.18), xform(new THREE.BoxGeometry(0.035, 0.2, 0.006), 0.03, -0.11, 0, 0, 0, -0.22)];
  const bows = new Scatter(mergeGeometries(bowParts), mat("#ffffff", { roughness: 0.55, side: THREE.DoubleSide }));
  const weddingSolids = [];
  const ROWS = [0.45, 1.3, 2.15, 3.0, 3.85, 4.7], COLS = [0.98, 1.53, 2.08];
  for (const [ri, rz] of ROWS.entries()) for (const side of [-1, 1]) for (const [ci, cx] of COLS.entries()) {
    const x = side * cx + (wr() - 0.5) * 0.02, z = rz + (wr() - 0.5) * 0.03, ry = (wr() - 0.5) * 0.04;
    chairs.add(x, 0, z, { ry, color: "#fbfaf7" });
    cushions.add(x, 0.488, z - 0.01, { ry, color: "#f3ead8" });
    weddingSolids.push({ min: [WEDDING_AT.x + x - 0.22, 0, z - 0.22], max: [WEDDING_AT.x + x + 0.22, 1.0, z + 0.22] });
    if (ci === 0) { // aisle seat: bow + a little posy on the aisle-side back post, facing the aisle
      const bx = side * (cx - 0.2), bz = z + 0.2;
      bows.add(bx, 0.86, bz, { ry: -side * Math.PI / 2, color: ri % 2 ? "#e2b3b6" : "#c9d6bf" });
      bunch(bx - side * 0.02, 0.93, bz, 0.07, 6, { leafN: 7 });
    }
  }
  chairs.build(W); cushions.build(W); bows.build(W);

  // --- hedge wall + cypress row + big trees behind the arch ---
  const hedgeTex = canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = "#3e6a2e"; g.fillRect(0, 0, w, h); const r = rng(21);
    for (let i = 0; i < 1400; i++) { g.fillStyle = ["#4f7f37", "#36602a", "#5e8f42", "#2f5424", "#6a9a4a"][(r() * 5) | 0]; g.beginPath(); g.ellipse(r() * w, r() * h, 3 + r() * 4, 2 + r() * 2, r() * 3, 0, 7); g.fill(); }
  }, [8, 1.2]);
  const hedgeMat = new THREE.MeshStandardMaterial({ map: hedgeTex, roughness: 0.9 });
  box(W, 15, 1.55, 1.0, hedgeMat, 0, 0.775, -4.5);
  const leafBlobMat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.85, flatShading: true });
  const hedgeBlobs = new Scatter(blobs[0], leafBlobMat);
  const HEDGE = ["#4c7d35", "#3f6e2d", "#568a3c", "#456f30", "#5f9343"];
  for (let x = -7.4; x <= 7.4; x += 0.32) {
    hedgeBlobs.add(x, 1.5 + wr() * 0.1, -4.5 + (wr() - 0.5) * 0.5, { s: 0.36 + wr() * 0.14, ry: wr() * 6, color: pick(HEDGE) });

  }
  // side hedges framing the ceremony
  for (const sx of [-1, 1]) {
    box(W, 1.0, 1.2, 6.5, hedgeMat, sx * 7.2, 0.6, -0.8);
    for (let z = -3.8; z <= 2.4; z += 0.34) hedgeBlobs.add(sx * 7.2 + (wr() - 0.5) * 0.4, 1.15 + wr() * 0.08, z, { s: 0.32 + wr() * 0.12, color: pick(HEDGE) });
  }
  // topiary balls in white planters at the aisle start
  for (const sx of [-1, 1]) {
    box(W, 0.4, 0.42, 0.4, white, sx * 0.95, 0.21, 5.55);
    hedgeBlobs.add(sx * 0.95, 0.75, 5.55, { s: 0.3, color: "#4f8238" });
    weddingSolids.push({ min: [WEDDING_AT.x + sx * 0.95 - 0.2, 0, 5.35], max: [WEDDING_AT.x + sx * 0.95 + 0.2, 1.05, 5.75] });
  }
  hedgeBlobs.build(W);
  const treeLeaves = ["#5c8d3d", "#6a9a45", "#4d7e35", "#78a651", "#557f3a"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85, flatShading: true }));
  const barkDay = mat("#6b5038", { roughness: 0.95 });
  for (let i = 0; i < 9; i++) makeTree(W, -6.4 + i * 1.6, -5.6 + (i % 2) * 0.25, { h: 4.2 + (i % 3) * 0.7, r: 0.55, trunk: barkDay, leaves: [treeLeaves[2], treeLeaves[4]], seed: i + 3, kind: "cypress" });
  const bigTrees = [[-9, -9, 8.5, 2.8], [-3.5, -10.5, 9.5, 3.2], [2.5, -11, 9, 3.0], [8, -9.5, 8, 2.7], [12, -5, 7.5, 2.6], [-12, -4, 8, 2.7], [-13, 3, 7, 2.4], [13, 3.5, 7.2, 2.5], [-6, -15, 10, 3.4], [6.5, -16, 10, 3.5], [0, -18, 11, 3.8], [-15, -10, 9, 3], [15, -11, 9, 3], [-11, 9, 7, 2.5], [11, 10, 7, 2.5]];
  bigTrees.forEach(([x, z, h, r], i) => makeTree(W, x, z, { h, r, trunk: barkDay, leaves: treeLeaves, seed: 40 + i }));

  // --- fairy lights strung on poles over the chairs ---
  const POLE_X = 2.75, POLE_Z = [-0.5, 2.15, 4.8], POLE_H = 3.6;
  const bulbs = new Scatter(new THREE.SphereGeometry(0.026, 8, 6), new THREE.MeshBasicMaterial({ color: "#ffffff" }));
  const wireMat = mat("#3a3530", { roughness: 0.6 });
  for (const z of POLE_Z) for (const sx of [-1, 1]) {
    cyl(W, 0.045, 0.055, POLE_H, whiteWood, sx * POLE_X, POLE_H / 2, z, 8);
    cyl(W, 0.07, 0.07, 0.05, whiteWood, sx * POLE_X, POLE_H + 0.02, z, 8);
    bunch(sx * POLE_X, 1.55, z + 0.05, 0.12, 12, { leafN: 14 });
    weddingSolids.push({ min: [WEDDING_AT.x + sx * POLE_X - 0.06, 0, z - 0.06], max: [WEDDING_AT.x + sx * POLE_X + 0.06, POLE_H, z + 0.06] });
  }
  const strands = [];
  for (const z of POLE_Z) strands.push([new THREE.Vector3(-POLE_X, POLE_H - 0.12, z), new THREE.Vector3(POLE_X, POLE_H - 0.12, z), 0.55]);
  for (let i = 0; i < POLE_Z.length - 1; i++) {
    strands.push([new THREE.Vector3(-POLE_X, POLE_H - 0.12, POLE_Z[i]), new THREE.Vector3(POLE_X, POLE_H - 0.12, POLE_Z[i + 1]), 0.7]);
    strands.push([new THREE.Vector3(POLE_X, POLE_H - 0.12, POLE_Z[i]), new THREE.Vector3(-POLE_X, POLE_H - 0.12, POLE_Z[i + 1]), 0.7]);
  }
  strands.push([new THREE.Vector3(-POLE_X, POLE_H - 0.12, POLE_Z[0]), new THREE.Vector3(-0.2, ARCH_Y + ARCH_R + 0.05, ARCH_Z), 0.35]);
  strands.push([new THREE.Vector3(POLE_X, POLE_H - 0.12, POLE_Z[0]), new THREE.Vector3(0.2, ARCH_Y + ARCH_R + 0.05, ARCH_Z), 0.35]);
  for (const [a, b, sag] of strands) {
    const pts = []; const len = a.distanceTo(b), n = Math.max(8, Math.round(len / 0.24));
    for (let i = 0; i <= n; i++) { const u = i / n, p = a.clone().lerp(b, u); p.y -= sag * 4 * u * (1 - u); pts.push(p); }
    const tube = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n * 2, 0.005, 4), wireMat); W.add(tube);
    for (let i = 1; i < n; i++) bulbs.add(pts[i].x, pts[i].y - 0.035, pts[i].z, { color: "#ffd9a0" });
  }
  const bulbMesh = bulbs.build(W, false);
  const bulbBase = new THREE.Color(1.9, 1.45, 0.85), bulbTmp = new THREE.Color();

  // --- white tent on the left with a drinks table ---
  const tent = new THREE.Group(); tent.position.set(-5.2, 0, -2.4); W.add(tent);
  const canvasMat = mat("#fbf9f4", { roughness: 0.85, side: THREE.DoubleSide });
  for (const [px, pz] of [[-1.4, -1.4], [1.4, -1.4], [-1.4, 1.4], [1.4, 1.4]]) { cyl(tent, 0.05, 0.05, 2.4, whiteWood, px, 1.2, pz, 8); weddingSolids.push({ min: [WEDDING_AT.x - 5.2 + px - 0.06, 0, -2.4 + pz - 0.06], max: [WEDDING_AT.x - 5.2 + px + 0.06, 2.4, -2.4 + pz + 0.06] }); }
  const roof = new THREE.Mesh(new THREE.ConeGeometry(2.25, 1.25, 4, 1, true), canvasMat); roof.rotation.y = Math.PI / 4; roof.position.y = 2.4 + 0.62; roof.castShadow = true; roof.receiveShadow = true; tent.add(roof);
  cyl(tent, 0.03, 0.03, 0.35, whiteWood, 0, 3.75, 0, 6);
  const valanceTex = canvasTexture(512, 64, (g, w, h) => { g.fillStyle = "#fbf9f4"; g.beginPath(); g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, h * 0.45); for (let i = 8; i >= 0; i--) g.arc(i * w / 8 + w / 16, h * 0.45, w / 16, 0, Math.PI, false); g.closePath(); g.fill(); g.fillStyle = "#e9d3a6"; g.fillRect(0, h * 0.3, w, 3); });
  const valanceMat = new THREE.MeshStandardMaterial({ map: valanceTex, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.85 });
  for (let i = 0; i < 4; i++) { const a = (i * Math.PI) / 2, v = plane(tent, 3.2, 0.36, valanceMat, Math.sin(a) * 1.6, 2.24, Math.cos(a) * 1.6, a); v.castShadow = true; }
  box(tent, 2.0, 0.04, 0.7, white, 0, 0.76, -0.4); box(tent, 2.04, 0.72, 0.74, mat("#fdfcf8", { roughness: 0.95 }), 0, 0.38, -0.4);
  const glassMat = new THREE.MeshStandardMaterial({ color: "#f4f0e0", roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.55 });
  for (let i = 0; i < 9; i++) { const gx = -0.8 + i * 0.2, gz = -0.4 + ((i % 2) - 0.5) * 0.2; cyl(tent, 0.003, 0.003, 0.08, glassMat, gx, 0.82, gz, 5, false); cyl(tent, 0.025, 0.004, 0.09, glassMat, gx, 0.9, gz, 8, false); }
  for (const dx of [-0.55, 0.55]) { cyl(tent, 0.09, 0.09, 0.3, mat("#f6d77a", { roughness: 0.1, transparent: true, opacity: 0.75 }), dx, 0.93, -0.55, 14, false); }

  // --- cake table on the right ---
  const cake = new THREE.Group(); cake.position.set(3.35, 0, -1.05); W.add(cake);
  cyl(cake, 0.5, 0.56, 0.76, mat("#fbfaf6", { roughness: 0.95 }), 0, 0.38, 0, 28);
  cyl(cake, 0.52, 0.52, 0.03, mat("#ffffff", { roughness: 0.6 }), 0, 0.775, 0, 28);
  const cakeTex = canvasTexture(512, 128, (g, w, h) => { g.fillStyle = "#fffaf0"; g.fillRect(0, 0, w, h); g.fillStyle = "#f3e6cf"; for (let x = 0; x < w; x += 16) { g.beginPath(); g.arc(x + 8, h - 6, 6, 0, 7); g.fill(); g.beginPath(); g.arc(x + 8, 6, 5, 0, 7); g.fill(); } g.strokeStyle = "#e7cf9e"; g.lineWidth = 2; for (let x = 0; x < w; x += 32) { g.beginPath(); g.moveTo(x, 30); g.quadraticCurveTo(x + 16, 60, x + 32, 30); g.stroke(); } });
  const icing = new THREE.MeshStandardMaterial({ map: cakeTex, roughness: 0.55 });
  cyl(cake, 0.18, 0.18, 0.025, mat("#d9c08a", { metalness: 0.7, roughness: 0.3 }), 0, 0.8, 0, 24);
  [[0.24, 0.2], [0.18, 0.17], [0.12, 0.15]].reduce((y, [r, hh]) => { cyl(cake, r, r, hh, icing, 0, y + hh / 2, 0, 28); return y + hh; }, 0.81);
  bunch(3.35 + 0.12, 1.02, -1.05 + 0.2, 0.07, 8, { leafN: 8 }); bunch(3.35 - 0.06, 1.18, -1.05 + 0.15, 0.06, 6, { leafN: 6 }); bunch(3.35 + 0.02, 1.33, -1.05 + 0.06, 0.05, 5, { leafN: 5 });
  for (const sx of [-0.035, 0.035]) { const fig = new THREE.Group(); fig.position.set(sx, 1.33, 0); cake.add(fig); cyl(fig, 0.016, 0.026, 0.07, sx < 0 ? "#2a2a2e" : "#fbfaf6", 0, 0.035, 0, 8); const hd = new THREE.Mesh(new THREE.SphereGeometry(0.014, 8, 6), mat("#e8c3a0")); hd.position.y = 0.085; fig.add(hd); }
  box(cake, 0.22, 0.012, 0.06, mat("#d9c08a", { metalness: 0.8, roughness: 0.25 }), 0.32, 0.8, 0.22).rotation.y = 0.5; // cake knife
  for (let i = 0; i < 6; i++) { const a = i * 1.05 + 0.4; cyl(cake, 0.07, 0.07, 0.012, white, Math.cos(a) * 0.38, 0.795, Math.sin(a) * 0.38, 14, false); }
  weddingSolids.push({ min: [WEDDING_AT.x + 3.35 - 0.56, 0, -1.61], max: [WEDDING_AT.x + 3.35 + 0.56, 1.4, -0.49] });
  // welcome sign on an easel near the cake
  const signTex = canvasTexture(512, 700, (g, w, h) => {
    g.fillStyle = "#fbf6ec"; g.fillRect(0, 0, w, h); g.strokeStyle = "#c9a96a"; g.lineWidth = 10; g.strokeRect(18, 18, w - 36, h - 36);
    g.fillStyle = "#6d5a3f"; g.textAlign = "center"; g.font = "italic 48px Georgia, serif"; g.fillText("Welcome to", w / 2, 190);
    g.font = "italic 900 72px Georgia, serif"; g.fillText("Our Forever", w / 2, 290); g.font = "28px Georgia, serif"; g.fillText("— est. today —", w / 2, 370);
    g.fillStyle = "#d98b98"; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(150 + i * 27, 470 + Math.sin(i) * 10, 10, 0, 7); g.fill(); }
  });
  const easel = new THREE.Group(); easel.position.set(4.3, 0, 0.2); easel.rotation.y = -0.5; W.add(easel);
  for (const sx of [-0.25, 0.25]) box(easel, 0.04, 1.7, 0.04, "#8a6a48", sx, 0.85, 0).rotation.x = -0.12;
  box(easel, 0.04, 1.6, 0.04, "#8a6a48", 0, 0.8, -0.22).rotation.x = 0.22;
  box(easel, 0.66, 0.04, 0.08, "#8a6a48", 0, 0.62, 0.08);
  plane(easel, 0.6, 0.82, new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.85 }), 0, 1.07, 0.06, 0, -0.12);
  bunch(4.3 - 0.22 * Math.cos(0.5), 1.45, 0.2 + 0.22 * Math.sin(0.5) + 0.08, 0.08, 9, { leafN: 10 });

  // daisies scattered over the lawn (kept off the aisle)
  for (let i = 0; i < 360; i++) {
    const a = wr() * 6.28, d = 2.5 + Math.sqrt(wr()) * 12, x = Math.cos(a) * d, z = Math.sin(a) * d;
    if (Math.abs(x) < 3 && z > -1.5 && z < 6) continue;
    filler.add(x, 0.03, z, { s: 0.014, sy: 0.006, color: wr() < 0.8 ? "#fbfaf2" : "#f6dd6a" });
  }
  roses.build(W); filler.build(W, false); leaves.build(W);

  // --- confetti / petal burst ---
  const CONF_N = 720, CONF_T = 4.5, G = 9.8;
  const confMesh = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.05, 0.032), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.55, side: THREE.DoubleSide }), CONF_N);
  confMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); confMesh.frustumCulled = false; confMesh.castShadow = false; confMesh.visible = false; W.add(confMesh);
  const CONF_COL = ["#ffffff", "#ffffff", "#ffd6e0", "#f7a8b8", "#ffe7a3", "#e2d3ff", "#c9f0dc", "#f4c2a1", "#e8657c"];
  const cr = rng(77), conf = [];
  for (let i = 0; i < CONF_N; i++) {
    const a = cr() * Math.PI * 2, ring = 0.5 + cr() * 1.1;
    const ox = Math.cos(a) * ring, oz = -1.2 + Math.sin(a) * ring * 0.8 + 0.25, oy = 1.1 + cr() * 0.7;
    const hs = 2 + cr() * 7, c = 10 + cr() * 5;
    conf.push({ ox, oy, oz, vx: Math.cos(a) * hs * 0.6 - ox * 0.8, vz: Math.sin(a) * hs * 0.5 - (oz + 1.2) * 0.6, vy: 12 + cr() * 14, c, delay: cr() * 0.35,
      ph: cr() * 6.28, fr: 2.5 + cr() * 3, amp: 0.08 + cr() * 0.22, sx: 4 + cr() * 8, sy: 3 + cr() * 7, sz: 2 + cr() * 6, s: 0.7 + cr() * 0.6 });
    confMesh.setColorAt(i, new THREE.Color(CONF_COL[(cr() * CONF_COL.length) | 0]));
  }
  function confetti(k) {
    confMesh.visible = k > 0.0001;
    if (!confMesh.visible) return;
    const t = Math.min(1, k) * CONF_T;
    for (let i = 0; i < CONF_N; i++) {
      const p = conf[i], ti = t - p.delay;
      if (ti <= 0) { dummy.scale.setScalar(0); dummy.position.set(0, -10, 0); dummy.updateMatrix(); confMesh.setMatrixAt(i, dummy.matrix); continue; }
      const e = Math.exp(-p.c * ti), vt = G / p.c;
      let x = p.ox + p.vx * (1 - e) / p.c, z = p.oz + p.vz * (1 - e) / p.c;
      let y = p.oy - vt * ti + (p.vy + vt) * (1 - e) / p.c;
      const fl = Math.min(1, ti * 0.9) * Math.min(1, Math.max(0, y) / 0.7);
      x += Math.sin(ti * p.fr + p.ph) * p.amp * fl; z += Math.cos(ti * p.fr * 0.8 + p.ph * 1.3) * p.amp * fl;
      const floor = 0.006 + (i % 11) * 0.0005;
      if (y <= floor) { y = floor; dummy.rotation.set(-Math.PI / 2, 0, p.ph); }
      else dummy.rotation.set(p.ph + ti * p.sx, p.ph * 2 + ti * p.sy, ti * p.sz);
      dummy.position.set(x, y, z); dummy.scale.setScalar(p.s * Math.min(1, ti * 8)); dummy.updateMatrix(); confMesh.setMatrixAt(i, dummy.matrix);
    }
    confMesh.instanceMatrix.needsUpdate = true;
  }

  // arch posts as solids
  for (const sx of [-1, 1]) weddingSolids.push({ min: [WEDDING_AT.x + sx * ARCH_R - 0.12, 0, ARCH_Z - 0.3], max: [WEDDING_AT.x + sx * ARCH_R + 0.12, ARCH_Y + 1, ARCH_Z + 0.3] });
  for (const sx of [-1, 1]) weddingSolids.push({ min: [WEDDING_AT.x + sx * 1.75 - 0.22, 0, -1.37], max: [WEDDING_AT.x + sx * 1.75 + 0.22, 1.4, -0.93] });

  function weddingFocus() {
    const tx = WEDDING_AT.x, tz = 0.5;
    stage.key.color.set("#fff0d6"); stage.key.intensity = 3.4;
    stage.key.position.set(tx + 7, 15, tz + 11); stage.key.target.position.set(tx, 0, tz); stage.key.target.updateMatrixWorld();
    const sc = stage.key.shadow.camera; sc.left = -12; sc.right = 12; sc.top = 12; sc.bottom = -12; sc.near = 1; sc.far = 50; sc.updateProjectionMatrix();
    stage.key.shadow.intensity = 0.62; stage.key.shadow.normalBias = 0.03;
    stage.fill.color.set("#d6e8ff"); stage.fill.groundColor.set("#8fa86a"); stage.fill.intensity = 1.05;
    stage.rim.color.set("#ffe2b8"); stage.rim.intensity = 1.4; stage.rim.position.set(tx - 6, 6, -8); stage.rim.target.position.set(tx, 1, 0); stage.rim.target.updateMatrixWorld();
    scene.fog = new THREE.Fog("#e2ecef", 22, 75);
    scene.environmentIntensity = 0.5;
    stage.renderer.toneMappingExposure = 1.05;
    const u = stage.grade.uniforms; u.tint.value.set(1.04, 1.0, 0.94); u.saturation.value = 1.12; u.contrast.value = 1.06; u.vignette.value = 0.35;
  }

  /* =====================================================================================================
     B. HOUSE  (local coords, group at world (100,0,0); facade faces +z, front wall surface at z = -2.0)
     ===================================================================================================== */
  const H = new THREE.Group(); H.name = "cutaway-house"; H.position.copy(HOUSE_AT); scene.add(H);
  const hr = rng(1968);
  const PORCH_Y = 0.45;
  const trim = mat("#f4f1ea", { roughness: 0.6 });
  const houseSolids = [];
  const solidH = (x0, y0, z0, x1, y1, z1) => houseSolids.push({ min: [HOUSE_AT.x + x0, y0, z0], max: [HOUSE_AT.x + x1, y1, z1] });

  // night sky: deep gradient, faint stars, a few moonlit clouds, dark tree line
  const nightSky = canvasTexture(2048, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, "#040817"); gr.addColorStop(0.45, "#0b1636"); gr.addColorStop(0.8, "#1a2a52"); gr.addColorStop(0.93, "#26385f"); gr.addColorStop(1, "#1a2440");
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(5);
    for (let i = 0; i < 2600; i++) { const y = Math.pow(r(), 1.3) * h * 0.85; g.fillStyle = `rgba(220,230,255,${0.15 + r() * 0.45})`; g.fillRect(r() * w, y, 1.2, 1.2); }
    for (let c = 0; c < 9; c++) {
      const cx = r() * w, cy = h * (0.35 + r() * 0.4), sz = 40 + r() * 60;
      for (let k = 0; k < 9; k++) for (const ox of [-w, 0, w]) {
        const px = cx + (r() - 0.5) * sz * 5 + ox, py = cy + (r() - 0.5) * sz * 0.5, rad = sz * (0.6 + r() * 0.6);
        const rg = g.createRadialGradient(px, py, 0, px, py, rad); rg.addColorStop(0, "rgba(70,90,140,0.32)"); rg.addColorStop(1, "rgba(70,90,140,0)"); g.fillStyle = rg; g.fillRect(px - rad, py - rad, rad * 2, rad * 2);
      }
    }
    const band = (base, amp, color, seed) => { const q = rng(seed), ph = [q() * 6, q() * 6, q() * 6]; g.fillStyle = color; g.beginPath(); g.moveTo(0, h);
      for (let x = 0; x <= w; x += 4) g.lineTo(x, base - amp * (0.5 + 0.3 * Math.sin(x / w * 6.283 * 4 + ph[0]) + 0.2 * Math.sin(x / w * 6.283 * 13 + ph[1]) + 0.15 * Math.abs(Math.sin(x / w * 6.283 * 41 + ph[2])))); g.lineTo(w, h); g.closePath(); g.fill(); };
    band(h * 0.9, h * 0.08, "#111a33", 4); band(h * 0.94, h * 0.07, "#0a1022", 8);
  });
  skyDome(H, 30, nightSky);
  // stars (crisp points) and the moon
  for (const [count, size, seed] of [[700, 1.4, 3], [120, 2.6, 9]]) {
    const pr = rng(seed), pos = [];
    for (let i = 0; i < count; i++) { const az = pr() * Math.PI * 2, el = 0.12 + Math.pow(pr(), 0.8) * 1.4, R = 29; pos.push(Math.cos(el) * Math.cos(az) * R, Math.sin(el) * R, Math.cos(el) * Math.sin(az) * R); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    H.add(new THREE.Points(geo, new THREE.PointsMaterial({ color: new THREE.Color(1.3, 1.35, 1.5), size, sizeAttenuation: false, fog: false, transparent: true, opacity: 0.9, depthWrite: false })));
  }
  const moonTex = canvasTexture(256, 256, (g, w, h) => {
    const rg = g.createRadialGradient(w * 0.45, h * 0.42, 0, w / 2, h / 2, w / 2); rg.addColorStop(0, "#fffef6"); rg.addColorStop(0.85, "#e9ecf2"); rg.addColorStop(1, "#cdd6e6");
    g.fillStyle = rg; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 2, 0, 7); g.fill();
    const r = rng(12); for (let i = 0; i < 16; i++) { g.fillStyle = `rgba(150,160,185,${0.15 + r() * 0.25})`; g.beginPath(); g.arc(w * (0.2 + r() * 0.6), h * (0.2 + r() * 0.6), 6 + r() * 26, 0, 7); g.fill(); }
  });
  const moonDir = new THREE.Vector3(-0.42, 0.56, -0.72).normalize();
  const moon = new THREE.Mesh(new THREE.CircleGeometry(1.25, 40), new THREE.MeshBasicMaterial({ map: moonTex, color: new THREE.Color(1.9, 1.9, 2.0), fog: false, transparent: true }));
  moon.position.copy(moonDir).multiplyScalar(27.5); moon.lookAt(0, 0, 0); H.add(moon);
  const haloTex = canvasTexture(256, 256, (g, w, h) => { const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); rg.addColorStop(0, "rgba(190,210,255,0.55)"); rg.addColorStop(0.3, "rgba(150,175,235,0.18)"); rg.addColorStop(1, "rgba(120,150,220,0)"); g.fillStyle = rg; g.fillRect(0, 0, w, h); });
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, fog: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.position.copy(moonDir).multiplyScalar(27); halo.scale.setScalar(10); H.add(halo);

  // ground: lawn, path, sidewalk, street
  const nightLawn = grassTexture("#4f7a3a", ["#436c31", "#5b8a43", "#3a5f2b", "#68944b"], 17, 0.03, 0);
  nightLawn.wrapS = nightLawn.wrapT = THREE.RepeatWrapping; nightLawn.repeat.set(26, 26);
  const hLawn = new THREE.Mesh(new THREE.CircleGeometry(30, 72), new THREE.MeshStandardMaterial({ map: nightLawn, roughness: 0.95 }));
  hLawn.rotation.x = -Math.PI / 2; hLawn.receiveShadow = true; H.add(hLawn);
  const paverTex = canvasTexture(256, 1024, (g, w, h) => {
    g.fillStyle = "#3f3a33"; g.fillRect(0, 0, w, h); const r = rng(31);
    for (let y = 6; y < h - 10;) { const ph = 60 + r() * 50; let x = 8; while (x < w - 20) { const pw = Math.min(w - 8 - x, 60 + r() * 90); const t = 150 + r() * 40 | 0; g.fillStyle = `rgb(${t},${t - 6},${t - 16})`; g.beginPath(); g.roundRect(x, y, pw - 6, ph - 6, 10); g.fill(); g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(x, y + ph - 14, pw - 6, 8); x += pw; } y += ph; }
  });
  box(H, 1.2, 0.02, 5.3, new THREE.MeshStandardMaterial({ map: paverTex, roughness: 0.9 }), 0, 0.01, 3.25, false);
  const concreteTex = canvasTexture(512, 128, (g, w, h) => { g.fillStyle = "#9a9790"; g.fillRect(0, 0, w, h); const r = rng(2); for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},0.06)`; g.fillRect(r() * w, r() * h, 2, 2); } g.strokeStyle = "rgba(40,40,40,0.5)"; g.lineWidth = 2; for (let x = 0; x <= w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); } }, [6, 1]);
  box(H, 48, 0.06, 1.5, new THREE.MeshStandardMaterial({ map: concreteTex, roughness: 0.9 }), 0, 0.03, 6.6, false);
  box(H, 48, 0.14, 0.18, mat("#8d8a84", { roughness: 0.9 }), 0, 0.07, 7.42, false);
  const asphaltTex = canvasTexture(512, 512, (g, w, h) => { g.fillStyle = "#2a2b2e"; g.fillRect(0, 0, w, h); const r = rng(8); for (let i = 0; i < 9000; i++) { const t = 30 + r() * 40 | 0; g.fillStyle = `rgb(${t},${t},${t + 3})`; g.fillRect(r() * w, r() * h, 2, 2); } g.fillStyle = "#c9a640"; for (let x = 0; x < w; x += 128) g.fillRect(x, h / 2 - 5, 70, 10); }, [8, 1]);
  box(H, 48, 0.02, 7, new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: 0.85 }), 0, 0.005, 11.0, false);

  // ---- house body ----
  const sidingTex = canvasTexture(512, 512, (g, w, h) => {
    const r = rng(14), bh = h / 5;
    for (let i = 0; i < 5; i++) {
      const y = i * bh, gr = g.createLinearGradient(0, y, 0, y + bh);
      gr.addColorStop(0, "#efe6d0"); gr.addColorStop(0.85, "#e2d7bd"); gr.addColorStop(0.93, "#b9ac90"); gr.addColorStop(1, "#8f8470");
      g.fillStyle = gr; g.fillRect(0, y, w, bh);
      g.strokeStyle = "rgba(150,135,110,0.12)"; g.lineWidth = 1; for (let k = 0; k < 6; k++) { const yy = y + 6 + r() * (bh - 16); g.beginPath(); g.moveTo(0, yy); g.lineTo(w, yy + (r() - 0.5) * 3); g.stroke(); }
      const jx = (i * 197 + 80) % w; g.fillStyle = "rgba(110,100,80,0.35)"; g.fillRect(jx, y, 2, bh);
    }
  });
  const siding = (rx, ry) => new THREE.MeshStandardMaterial({ map: withRepeat(sidingTex, rx, ry), roughness: 0.75 });
  const sidingWorld = siding(1, 1);
  const stoneTex = canvasTexture(512, 256, (g, w, h) => { g.fillStyle = "#5d5650"; g.fillRect(0, 0, w, h); const r = rng(22); for (let y = 0; y < h; y += 42) { let x = -r() * 40; while (x < w) { const sw = 50 + r() * 60, t = 110 + r() * 50 | 0; g.fillStyle = `rgb(${t},${t - 8},${t - 16})`; g.beginPath(); g.roundRect(x + 3, y + 3, sw - 6, 36, 6); g.fill(); x += sw; } } });
  const stoneMat = (rx, ry) => new THREE.MeshStandardMaterial({ map: withRepeat(stoneTex, rx, ry), roughness: 0.95 });
  // foundation band 0..0.45
  box(H, 8.1, 0.45, 0.25, stoneMat(8, 0.9), 0, 0.225, -2.1);
  box(H, 0.25, 0.45, 8.1, stoneMat(8, 0.9), -4.0, 0.225, -6.0); box(H, 0.25, 0.45, 8.1, stoneMat(8, 0.9), 4.0, 0.225, -6.0);
  // front wall with openings (extruded shape so the siding UVs are in metres)
  const WIN = [
    { x: -2.6, y: 1.95, w: 1.5, h: 1.45, kind: "living", box: true },
    { x: 2.6, y: 1.95, w: 1.5, h: 1.45, kind: "dining", box: true },
    { x: -2.45, y: 4.55, w: 1.05, h: 1.3, kind: "bed" },
    { x: 0.0, y: 4.55, w: 0.9, h: 1.2, kind: "dark" },
    { x: 2.45, y: 4.55, w: 1.05, h: 1.3, kind: "blinds" }
  ];
  const DOOR_H = 2.08, DOOR_W = 0.98, OPEN_TOP = 2.98;
  const wallShape = new THREE.Shape();
  wallShape.moveTo(-4, 0.45); wallShape.lineTo(-0.56, 0.45); wallShape.lineTo(-0.56, OPEN_TOP); wallShape.lineTo(0.56, OPEN_TOP); wallShape.lineTo(0.56, 0.45);
  wallShape.lineTo(4, 0.45); wallShape.lineTo(4, 5.9); wallShape.lineTo(-4, 5.9); wallShape.closePath();
  for (const o of WIN) { const p = new THREE.Path(); p.moveTo(o.x - o.w / 2, o.y - o.h / 2); p.lineTo(o.x - o.w / 2, o.y + o.h / 2); p.lineTo(o.x + o.w / 2, o.y + o.h / 2); p.lineTo(o.x + o.w / 2, o.y - o.h / 2); p.closePath(); wallShape.holes.push(p); }
  const front = new THREE.Mesh(new THREE.ExtrudeGeometry(wallShape, { depth: 0.2, bevelEnabled: false }), sidingWorld);
  front.position.z = -2.2; front.castShadow = true; front.receiveShadow = true; H.add(front);
  // side + back walls
  box(H, 0.2, 5.45, 8, siding(8, 5.45), -3.9, 0.45 + 5.45 / 2, -6.2); box(H, 0.2, 5.45, 8, siding(8, 5.45), 3.9, 0.45 + 5.45 / 2, -6.2);
  box(H, 8, 5.45, 0.2, siding(8, 5.45), 0, 0.45 + 5.45 / 2, -10.1);
  // corner boards and frieze
  for (const sx of [-1, 1]) box(H, 0.16, 5.5, 0.16, trim, sx * 4.0, 3.18, -2.02);
  box(H, 8.2, 0.22, 0.06, trim, 0, 5.82, -1.98);
  // gable side walls (triangles) — shape x = world z
  const gableSide = new THREE.Shape(); gableSide.moveTo(-2.0, 5.9); gableSide.lineTo(-10.2, 5.9); gableSide.lineTo(-6.1, 8.35); gableSide.closePath();
  for (const sx of [-1, 1]) { const m = new THREE.Mesh(new THREE.ExtrudeGeometry(gableSide, { depth: 0.2, bevelEnabled: false }), sidingWorld); m.rotation.y = -Math.PI / 2; m.position.x = sx > 0 ? 4.0 : -3.8; m.castShadow = true; m.receiveShadow = true; H.add(m); }
  // front gable over the left bay, with fish-scale shingles and an attic window
  const scaleTex = canvasTexture(256, 256, (g, w, h) => { g.fillStyle = "#cfc3a6"; g.fillRect(0, 0, w, h); for (let row = 0; row < 6; row++) for (let i = -1; i < 6; i++) { const cx = i * 51 + (row % 2) * 25 + 25, cy = row * 43; g.fillStyle = row % 2 ? "#e9dfc7" : "#e3d8bd"; g.strokeStyle = "rgba(120,105,80,0.55)"; g.lineWidth = 2; g.beginPath(); g.moveTo(cx - 25, cy); g.lineTo(cx - 25, cy + 22); g.arc(cx, cy + 22, 25, Math.PI, 0, true); g.lineTo(cx + 25, cy); g.closePath(); g.fill(); g.stroke(); } }, [2.5, 2.5]);
  const GX = -2.45, GL = -4.25, GR = -0.65, GPEAK = 7.95;
  const gableFront = new THREE.Shape(); gableFront.moveTo(GL + 0.25, 5.9); gableFront.lineTo(GR - 0.25, 5.9); gableFront.lineTo(GX, GPEAK - 0.12); gableFront.closePath();
  const gf = new THREE.Mesh(new THREE.ExtrudeGeometry(gableFront, { depth: 0.2, bevelEnabled: false }), new THREE.MeshStandardMaterial({ map: scaleTex, roughness: 0.8 }));
  gf.position.z = -2.2; gf.castShadow = true; H.add(gf);
  box(H, 3.6, 0.12, 0.08, trim, GX, 5.95, -1.97);
  // roofs
  const shingleTex = canvasTexture(512, 512, (g, w, h) => {
    g.fillStyle = "#2a2d33"; g.fillRect(0, 0, w, h); const r = rng(41), rows = 5, rh = h / rows;
    for (let row = 0; row < rows; row++) { let x = -(row % 2) * 40 - r() * 30; while (x < w) { const tw = 70 + r() * 40, t = 58 + r() * 34 | 0; g.fillStyle = `rgb(${t},${t + 2},${t + 8})`; g.fillRect(x + 2, row * rh, tw - 3, rh - 4); g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(x + 2, row * rh + rh - 8, tw - 3, 5); x += tw; } }
    for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.06})`; g.fillRect(r() * w, r() * h, 2, 2); }
  });
  const shingles = (u, v) => new THREE.MeshStandardMaterial({ map: withRepeat(shingleTex, u, v), roughness: 0.85 });
  const EAVE_Y = 5.85, EAVE_Z = -1.55, RIDGE_Y = 8.38, RIDGE_Z = -6.1;
  const run = RIDGE_Z - EAVE_Z, rise = RIDGE_Y - EAVE_Y, slopeAng = Math.atan2(rise, -run), slopeLen = Math.hypot(rise, run) + 0.05;
  const slopeY = (z) => EAVE_Y + (EAVE_Z - z) * (rise / -run);
  function roofSlab(x0, x1, z0, z1, back = false) { // along the main slope between z0 (low) and z1 (high)
    const len = Math.abs(z1 - z0) / Math.cos(slopeAng), w = x1 - x0, zc = (z0 + z1) / 2;
    const yc = back ? slopeY(RIDGE_Z * 2 - zc) : slopeY(zc);
    const m = box(H, w, 0.12, len, shingles(w, len), (x0 + x1) / 2, yc + 0.06, zc);
    m.rotation.x = back ? -slopeAng : slopeAng; return m;
  }
  roofSlab(-0.7, 4.45, EAVE_Z, RIDGE_Z);                 // front slope, right bay
  roofSlab(-4.45, -0.7, -5.1, RIDGE_Z);                 // front slope behind the gable
  roofSlab(-4.45, 4.45, RIDGE_Z * 2 - EAVE_Z, RIDGE_Z, true);
  box(H, 9.0, 0.1, 0.22, mat("#24272c", { roughness: 0.8 }), 0, RIDGE_Y + 0.12, RIDGE_Z);
  box(H, 5.15, 0.18, 0.08, trim, 1.875, EAVE_Y - 0.02, EAVE_Z - 0.02); // fascia
  cyl(H, 0.06, 0.06, 5.15, mat("#e9e5dc", { roughness: 0.5 }), 1.875, EAVE_Y - 0.05, EAVE_Z + 0.05, 8).rotation.z = Math.PI / 2; // gutter
  cyl(H, 0.04, 0.04, 5.4, mat("#e9e5dc", { roughness: 0.5 }), 4.25, 3.1, -1.6, 8); // downspout
  // gable roof slopes
  const gSlope = Math.atan2(GPEAK - EAVE_Y, GX - GL), gLen = Math.hypot(GPEAK - EAVE_Y, GX - GL) + 0.08, gDepth = -1.5 - (-5.3);
  for (const s of [-1, 1]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(gDepth, 0.12, gLen), shingles(gDepth, gLen));
    m.rotation.order = "ZYX"; m.rotation.set(0, Math.PI / 2, -s * gSlope);
    m.position.set(GX + s * (GX - GL) / 2, (GPEAK + EAVE_Y) / 2 + 0.06, -1.5 - gDepth / 2); m.castShadow = true; m.receiveShadow = true; H.add(m);
    const rake = new THREE.Mesh(new THREE.BoxGeometry(gLen, 0.2, 0.07), trim);
    rake.rotation.z = -s * gSlope; rake.position.set(GX + s * (GX - GL) / 2, (GPEAK + EAVE_Y) / 2 - 0.05, -1.5); H.add(rake);
  }
  box(H, 0.16, 0.1, gDepth, mat("#24272c"), GX, GPEAK + 0.1, -1.5 - gDepth / 2);
  // attic oval window in the gable
  const atticTex = canvasTexture(128, 128, (g, w, h) => { const rg = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); rg.addColorStop(0, "#ffd99a"); rg.addColorStop(1, "#b0703a"); g.fillStyle = rg; g.fillRect(0, 0, w, h); g.strokeStyle = "#f4f1ea"; g.lineWidth = 7; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); });
  const attic = new THREE.Mesh(new THREE.CircleGeometry(0.32, 28), new THREE.MeshBasicMaterial({ map: atticTex, color: new THREE.Color(0.75, 0.68, 0.6) })); attic.position.set(GX, 6.85, -1.985); H.add(attic);
  const atticRing = new THREE.Mesh(new THREE.TorusGeometry(0.34, 0.045, 6, 28), trim); atticRing.position.set(GX, 6.85, -1.97); H.add(atticRing);
  // chimney
  const brickTex = canvasTexture(256, 256, (g, w, h) => { g.fillStyle = "#6e6158"; g.fillRect(0, 0, w, h); const r = rng(6); for (let row = 0; row < 16; row++) for (let i = -1; i < 5; i++) { const t = r(); g.fillStyle = `rgb(${130 + t * 40 | 0},${58 + t * 20 | 0},${44 + t * 14 | 0})`; g.fillRect(i * 64 + (row % 2) * 32 + 2, row * 16 + 2, 60, 12); } });
  const brick = (u, v) => new THREE.MeshStandardMaterial({ map: withRepeat(brickTex, u, v), roughness: 0.9 });
  box(H, 0.85, 4.0, 0.75, brick(0.9, 4), 2.9, 7.6, -4.6);
  box(H, 1.0, 0.14, 0.9, mat("#5a524c"), 2.9, 9.65, -4.6);
  for (const dx of [-0.18, 0.18]) cyl(H, 0.09, 0.09, 0.3, mat("#7a3b2a"), 2.9 + dx, 9.85, -4.6, 10);

  // ---- windows: lit rooms behind glass, white trim, shutters, flower boxes ----
  const roomTex = (kind) => canvasTexture(512, 512, (g, w, h) => {
    const P = { living: ["#f6c98c", "#d38f50", "#9c2f2f"], dining: ["#f4d59c", "#cc9558", "#e9dfc8"], bed: ["#f2bd90", "#c6804f", "#5b6f9a"], blinds: ["#ffdba2", "#df9e5c", "#ffffff"], dark: ["#3a4466", "#1e2440", "#2c3550"] }[kind];
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, P[1]); gr.addColorStop(0.4, P[0]); gr.addColorStop(1, P[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const glow = (x, y, r, a) => { const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, `rgba(255,246,220,${a})`); rg.addColorStop(1, "rgba(255,220,160,0)"); g.fillStyle = rg; g.fillRect(x - r, y - r, r * 2, r * 2); };
    if (kind === "living") {
      g.fillStyle = "#5a3a26"; g.fillRect(150, 110, 150, 110); g.fillStyle = "#7f9cb0"; g.fillRect(162, 122, 126, 86); g.fillStyle = "#5e7a55"; g.beginPath(); g.moveTo(162, 208); g.lineTo(210, 160); g.lineTo(250, 190); g.lineTo(288, 150); g.lineTo(288, 208); g.fill();
      glow(370, 250, 160, 0.9); g.fillStyle = "#3a2a20"; g.fillRect(366, 260, 7, 200); g.fillStyle = "#fff3d6"; g.beginPath(); g.moveTo(335, 260); g.lineTo(405, 260); g.lineTo(390, 205); g.lineTo(350, 205); g.fill();
      g.fillStyle = "#6b3428"; g.beginPath(); g.roundRect(60, 380, 290, 140, 30); g.fill(); g.fillStyle = "#7d4030"; g.beginPath(); g.roundRect(80, 350, 120, 70, 18); g.roundRect(210, 350, 120, 70, 18); g.fill(); g.fillStyle = "#d9b45a"; g.beginPath(); g.roundRect(110, 360, 50, 45, 10); g.fill();
      g.fillStyle = "#3f5a35"; for (let i = 0; i < 7; i++) { g.beginPath(); g.ellipse(455 + Math.sin(i) * 20, 330 - i * 18, 26, 9, i, 0, 7); g.fill(); } g.fillStyle = "#8a4a2a"; g.fillRect(435, 380, 40, 50);
    } else if (kind === "dining") {
      glow(256, 170, 190, 0.95); g.strokeStyle = "#3a2a20"; g.lineWidth = 3; g.beginPath(); g.moveTo(256, 0); g.lineTo(256, 130); g.stroke(); g.fillStyle = "#fff2cf"; g.beginPath(); g.moveTo(206, 175); g.quadraticCurveTo(256, 100, 306, 175); g.fill();
      g.fillStyle = "#6a4a30"; g.fillRect(70, 160, 110, 230); g.fillStyle = "#e9e1cf"; for (let y = 180; y < 380; y += 48) { g.fillRect(80, y, 90, 4); for (let x = 86; x < 170; x += 24) { g.beginPath(); g.arc(x + 8, y - 14, 10, 0, 7); g.fill(); } }
      g.fillStyle = "#4e3322"; g.fillRect(120, 400, 280, 22); g.fillRect(150, 422, 12, 90); g.fillRect(358, 422, 12, 90); for (const cx of [140, 380]) { g.fillRect(cx - 30, 330, 60, 12); g.fillRect(cx - 30, 330, 10, 180); g.fillRect(cx + 20, 330, 10, 180); }
      g.fillStyle = "#f2efe6"; g.fillRect(205, 380, 110, 22); g.fillStyle = "#c23a4a"; for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(240 + i * 10, 370 - (i % 2) * 6, 7, 0, 7); g.fill(); }
    } else if (kind === "bed") {
      glow(130, 300, 140, 0.85); g.fillStyle = "#fff0d0"; g.beginPath(); g.moveTo(100, 300); g.lineTo(160, 300); g.lineTo(148, 255); g.lineTo(112, 255); g.fill(); g.fillStyle = "#5a3a26"; g.fillRect(90, 330, 80, 120);
      g.fillStyle = "#4a3a5a"; g.beginPath(); g.roundRect(190, 300, 260, 120, 20); g.fill(); g.fillStyle = "#e8e2d8"; g.fillRect(200, 380, 240, 132); g.fillStyle = "#6f86b8"; g.fillRect(200, 420, 240, 92);
      g.fillStyle = "#3a2a20"; g.fillRect(260, 120, 120, 90); g.fillStyle = "#d8b07a"; g.fillRect(270, 130, 100, 70);
    } else if (kind === "blinds") {
      glow(256, 280, 230, 0.75); g.fillStyle = "rgba(255,248,230,0.85)"; for (let y = 10; y < h; y += 26) g.fillRect(0, y, w, 18); g.fillStyle = "rgba(120,80,40,0.25)"; for (let y = 28; y < h; y += 26) g.fillRect(0, y, w, 3);
    } else {
      g.fillStyle = "rgba(255,210,150,0.12)"; g.fillRect(300, 0, 80, h); g.fillStyle = "#1a1f36"; g.fillRect(60, 300, 200, 150);
    }
    if (kind !== "blinds") { // curtains + valance
      const cc = P[2];
      for (const side of [0, 1]) { const x0 = side ? w - 92 : 0; const gr2 = g.createLinearGradient(x0, 0, x0 + 92, 0); for (let i = 0; i <= 6; i++) gr2.addColorStop(i / 6, i % 2 ? cc : shade(cc, -0.35)); g.fillStyle = gr2; g.beginPath(); g.moveTo(x0, 0); g.lineTo(x0 + 92, 0); g.quadraticCurveTo(side ? x0 + 20 : x0 + 70, h * 0.55, side ? x0 + 50 : x0 + 42, h); g.lineTo(side ? x0 + 92 : x0, h); g.lineTo(side ? x0 + 92 : x0, 0); g.fill(); }
      g.fillStyle = shade(cc, -0.15); g.beginPath(); g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, 40); for (let i = 6; i >= 0; i--) g.quadraticCurveTo(i * w / 6 + w / 12, 70, i * w / 6, 40); g.fill();
    }
  });
  function shade(hex, k) { const c = new THREE.Color(hex); c.offsetHSL(0, 0, k * 0.5); return "#" + c.getHexString(); }
  const glassMatH = new THREE.MeshStandardMaterial({ color: "#9fb4c8", roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.16, depthWrite: false });
  const shutterTex = canvasTexture(128, 256, (g, w, h) => { g.fillStyle = "#2f4a3a"; g.fillRect(0, 0, w, h); g.fillStyle = "#24392c"; g.fillRect(0, 0, w, 14); g.fillRect(0, h - 14, w, 14); g.fillRect(0, h / 2 - 7, w, 14); g.fillRect(0, 0, 12, h); g.fillRect(w - 12, 0, 12, h); for (let y = 18; y < h - 14; y += 11) { if (Math.abs(y - h / 2) < 12) continue; g.fillStyle = "#3d5c49"; g.fillRect(14, y, w - 28, 6); g.fillStyle = "#1c2e23"; g.fillRect(14, y + 6, w - 28, 3); } });
  const shutterMat = new THREE.MeshStandardMaterial({ map: shutterTex, roughness: 0.7 });
  const hFlowers = new Scatter(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6, flatShading: true }));
  const hLeaves = new Scatter(LEAF, new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.7, flatShading: true, side: THREE.DoubleSide }));
  const hGreens = ["#3d6a33", "#4c7a3c", "#335a2b", "#5c8a47"];
  const windowSpills = [];
  for (const o of WIN) {
    const depth = 0.55, rx = o.x, ry = o.y;
    const room = new THREE.Mesh(new THREE.BoxGeometry(o.w + 0.02, o.h + 0.02, depth), [
      new THREE.MeshBasicMaterial({ color: o.kind === "dark" ? "#141a2c" : "#7a5236" }), new THREE.MeshBasicMaterial({ color: o.kind === "dark" ? "#141a2c" : "#7a5236" }),
      new THREE.MeshBasicMaterial({ color: o.kind === "dark" ? "#10162a" : "#a6764a" }), new THREE.MeshBasicMaterial({ color: o.kind === "dark" ? "#0c1020" : "#5a3a24" }),
      new THREE.MeshBasicMaterial({ color: "#000000" }),
      new THREE.MeshBasicMaterial({ map: roomTex(o.kind), color: o.kind === "dark" ? new THREE.Color(0.6, 0.6, 0.7) : new THREE.Color(1.25, 1.12, 1.0) })]);
    room.material.forEach((m) => { m.side = THREE.BackSide; m.fog = false; });
    room.position.set(rx, ry, -2.2 - depth / 2 + 0.001); H.add(room);
    plane(H, o.w, o.h, glassMatH, rx, ry, -2.1);
    // sash + muntins
    const sash = [xform(new THREE.BoxGeometry(o.w, 0.06, 0.06), 0, o.h / 2 - 0.03, 0), xform(new THREE.BoxGeometry(o.w, 0.06, 0.06), 0, -o.h / 2 + 0.03, 0), xform(new THREE.BoxGeometry(0.06, o.h, 0.06), -o.w / 2 + 0.03, 0, 0), xform(new THREE.BoxGeometry(0.06, o.h, 0.06), o.w / 2 - 0.03, 0, 0),
      xform(new THREE.BoxGeometry(o.w, 0.07, 0.08), 0, 0, 0.01)];
    const cols = o.w > 1.2 ? 3 : 2;
    for (let i = 1; i < cols; i++) sash.push(xform(new THREE.BoxGeometry(0.025, o.h, 0.03), -o.w / 2 + (i * o.w) / cols, 0, 0));
    for (const fy of [0.25, -0.25]) sash.push(xform(new THREE.BoxGeometry(o.w, 0.025, 0.03), 0, fy * o.h, 0));
    // outer casing
    sash.push(xform(new THREE.BoxGeometry(o.w + 0.34, 0.16, 0.07), 0, o.h / 2 + 0.08, 0.1), xform(new THREE.BoxGeometry(o.w + 0.44, 0.05, 0.11), 0, o.h / 2 + 0.18, 0.12),
      xform(new THREE.BoxGeometry(0.12, o.h + 0.02, 0.06), -o.w / 2 - 0.06, 0, 0.1), xform(new THREE.BoxGeometry(0.12, o.h + 0.02, 0.06), o.w / 2 + 0.06, 0, 0.1),
      xform(new THREE.BoxGeometry(o.w + 0.36, 0.06, 0.16), 0, -o.h / 2 - 0.03, 0.14));
    const frame = new THREE.Mesh(mergeGeometries(sash), trim); frame.position.set(rx, ry, -2.1); frame.castShadow = true; frame.receiveShadow = true; H.add(frame);
    if (o.kind !== "dark") for (const s of [-1, 1]) { const sw = o.w * 0.42; const sh = box(H, sw, o.h + 0.06, 0.04, shutterMat, rx + s * (o.w / 2 + 0.14 + sw / 2), ry, -1.97); sh.material = shutterMat; }
    if (o.box) {
      const by = ry - o.h / 2 - 0.2;
      box(H, o.w + 0.2, 0.22, 0.24, mat("#f1ece2", { roughness: 0.6 }), rx, by, -1.86);
      for (const dx of [-0.35, 0.35]) box(H, 0.05, 0.12, 0.2, trim, rx + dx * o.w, by - 0.16, -1.92);
      for (let i = 0; i < 26; i++) hFlowers.add(rx + (hr() - 0.5) * (o.w + 0.1), by + 0.14 + hr() * 0.12, -1.86 + (hr() - 0.5) * 0.18, { s: 0.04 + hr() * 0.025, sy: 0.03, rx: hr() * 6, ry: hr() * 6, color: ["#d8283a", "#e8455a", "#ffffff", "#f39ab0", "#c41e3a"][(hr() * 5) | 0] });
      for (let i = 0; i < 34; i++) hLeaves.add(rx + (hr() - 0.5) * (o.w + 0.15), by + 0.1 + hr() * 0.1, -1.83 + (hr() - 0.5) * 0.2, { s: 0.07 + hr() * 0.04, rx: (hr() - 0.5) * 3, ry: hr() * 6, rz: (hr() - 0.5) * 3, color: hGreens[(hr() * 4) | 0] });
      for (let s = 0; s < 5; s++) { const x0 = rx + (s / 4 - 0.5) * o.w; for (let k = 0; k < 5; k++) hLeaves.add(x0 + Math.sin(k + s) * 0.03, by + 0.02 - k * 0.07, -1.72, { s: 0.05, rx: Math.PI, rz: (hr() - 0.5), color: hGreens[k % 4] }); }
      const spill = new THREE.PointLight("#ffbf75", 1.6, 3.2, 2); spill.position.set(rx, ry - 0.2, -1.35); H.add(spill); windowSpills.push(spill);
    }
  }

  // ---- front door: hinge at x = -0.5, swings inward (−z) ----
  const doorRed = mat("#8e1f24", { roughness: 0.45 });
  const brass = mat("#d4a84a", { metalness: 0.85, roughness: 0.3 });
  const doorHinge = new THREE.Group(); doorHinge.position.set(-0.5, PORCH_Y, -2.1); H.add(doorHinge);
  const leafParts = [xform(new THREE.BoxGeometry(DOOR_W, DOOR_H, 0.05), DOOR_W / 2, DOOR_H / 2, 0)];
  for (const fz of [0.03, -0.03]) {
    for (const [px, pw] of [[0.27, 0.32], [0.71, 0.32]]) for (const [py, ph] of [[0.42, 0.6], [1.12, 0.58]]) {
      leafParts.push(xform(new THREE.BoxGeometry(pw, ph, 0.012), px, py, fz));
      leafParts.push(xform(new THREE.BoxGeometry(pw - 0.08, ph - 0.08, 0.02), px, py, fz * 1.3));
    }
    leafParts.push(xform(new THREE.BoxGeometry(DOOR_W - 0.1, 0.05, 0.016), DOOR_W / 2, 1.5, fz), xform(new THREE.BoxGeometry(DOOR_W - 0.1, 0.05, 0.016), DOOR_W / 2, 1.98, fz));
  }
  const leafMesh = new THREE.Mesh(mergeGeometries(leafParts), doorRed); leafMesh.castShadow = true; leafMesh.receiveShadow = true; doorHinge.add(leafMesh);
  const liteMat = new THREE.MeshBasicMaterial({ color: new THREE.Color(0.85, 0.55, 0.28) });
  for (let i = 0; i < 3; i++) { const lite = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.36, 0.056), liteMat); lite.position.set(0.19 + i * 0.3, 1.74, 0); doorHinge.add(lite); }
  for (const fz of [1, -1]) {
    const knob = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 10), brass); knob.position.set(0.88, 0.98, fz * 0.07); doorHinge.add(knob);
    const rose = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.02, 12), brass); rose.rotation.x = Math.PI / 2; rose.position.set(0.88, 0.98, fz * 0.04); doorHinge.add(rose);
  }
  const plateK = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.2, 0.012), brass); plateK.position.set(0.88, 1.05, 0.036); doorHinge.add(plateK);
  const knocker = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 18), brass); knocker.position.set(DOOR_W / 2, 1.33, 0.05); doorHinge.add(knocker);
  const mailSlot = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.06, 0.012), brass); mailSlot.position.set(DOOR_W / 2, 0.82, 0.036); doorHinge.add(mailSlot);
  const kick = new THREE.Mesh(new THREE.BoxGeometry(DOOR_W - 0.06, 0.14, 0.008), brass); kick.position.set(DOOR_W / 2, 0.09, 0.03); doorHinge.add(kick);
  // wreath on the door
  const wreath = new THREE.Group(); wreath.position.set(DOOR_W / 2, 1.38, 0.06); doorHinge.add(wreath);
  for (let i = 0; i < 46; i++) { const a = (i / 46) * Math.PI * 2; const l = new THREE.Mesh(LEAF, mat(hGreens[i % 4], { roughness: 0.7, flatShading: true, side: THREE.DoubleSide })); l.scale.setScalar(0.07); l.position.set(Math.cos(a) * 0.17, Math.sin(a) * 0.17, 0.01 + (i % 3) * 0.006); l.rotation.set(0.3, 0, a + 0.6 + (i % 2) * 0.5); wreath.add(l); }
  for (let i = 0; i < 9; i++) { const a = i * 0.7 + 0.2; const b = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), mat("#c01a2a", { roughness: 0.4 })); b.position.set(Math.cos(a) * 0.17, Math.sin(a) * 0.17, 0.04); wreath.add(b); }
  const bow = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.012, 5, 10), mat("#c8b06a", { roughness: 0.5 })); bow.position.set(0, -0.17, 0.04); bow.scale.set(1.6, 1, 1); wreath.add(bow);
  function setDoor(k) { doorHinge.rotation.y = THREE.MathUtils.clamp(k, 0, 1) * THREE.MathUtils.degToRad(95); }
  setDoor(0);
  // jambs, casing, pediment, transom with sunburst
  box(H, 0.05, OPEN_TOP - 0.45, 0.22, trim, -0.535, (OPEN_TOP + 0.45) / 2, -2.1); box(H, 0.05, OPEN_TOP - 0.45, 0.22, trim, 0.535, (OPEN_TOP + 0.45) / 2, -2.1);
  box(H, 1.12, 0.05, 0.22, trim, 0, OPEN_TOP - 0.025, -2.1); box(H, 1.1, 0.06, 0.2, trim, 0, PORCH_Y + DOOR_H + 0.03, -2.1);
  box(H, 0.04, 0.012, 0.2, brass, 0, PORCH_Y + 0.006, -2.1).scale.x = 26;
  for (const sx of [-1, 1]) box(H, 0.16, OPEN_TOP - 0.45 + 0.08, 0.07, trim, sx * 0.64, (OPEN_TOP + 0.45) / 2 + 0.04, -1.97);
  box(H, 1.6, 0.18, 0.1, trim, 0, OPEN_TOP + 0.14, -1.95); box(H, 1.75, 0.06, 0.16, trim, 0, OPEN_TOP + 0.26, -1.93);
  const transomTex = canvasTexture(256, 96, (g, w, h) => { const rg = g.createRadialGradient(w / 2, h, 0, w / 2, h, w * 0.6); rg.addColorStop(0, "#fff0c8"); rg.addColorStop(1, "#d99a55"); g.fillStyle = rg; g.fillRect(0, 0, w, h); g.strokeStyle = "#f4f1ea"; g.lineWidth = 5; for (let i = 0; i <= 8; i++) { const a = Math.PI + (i / 8) * Math.PI; g.beginPath(); g.moveTo(w / 2, h); g.lineTo(w / 2 + Math.cos(a) * w, h + Math.sin(a) * w); g.stroke(); } g.beginPath(); g.arc(w / 2, h, 26, Math.PI, 0); g.stroke(); });
  plane(H, 1.0, OPEN_TOP - (PORCH_Y + DOOR_H + 0.06), new THREE.MeshBasicMaterial({ map: transomTex, color: new THREE.Color(1.1, 0.95, 0.8) }), 0, (OPEN_TOP + PORCH_Y + DOOR_H + 0.06) / 2, -2.12);
  // house number + family sign
  const numberTex = canvasTexture(128, 192, (g, w, h) => { g.fillStyle = "#1c2420"; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 14); g.fill(); g.strokeStyle = "#d4a84a"; g.lineWidth = 5; g.stroke(); g.fillStyle = "#e9c46a"; g.font = "900 92px Georgia, serif"; g.textAlign = "center"; g.fillText("27", w / 2, 128); });
  plane(H, 0.2, 0.3, new THREE.MeshStandardMaterial({ map: numberTex, roughness: 0.5, metalness: 0.2 }), 0.95, 1.62, -1.985);
  const famTex = canvasTexture(512, 192, (g, w, h) => { g.fillStyle = "#7a5634"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(60,35,15,0.4)"; g.lineWidth = 2; for (let y = 8; y < h; y += 13) { g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w / 3, y + 4, w * 2 / 3, y - 4, w, y + 2); g.stroke(); } g.strokeStyle = "#3e2a16"; g.lineWidth = 8; g.strokeRect(6, 6, w - 12, h - 12); g.fillStyle = "#f3e7cc"; g.textAlign = "center"; g.font = "900 64px Georgia, serif"; g.fillText("THE WHITMORES", w / 2, 98); g.font = "italic 34px Georgia, serif"; g.fillText("est. 1968", w / 2, 150); });
  const famSign = plane(H, 0.78, 0.29, new THREE.MeshStandardMaterial({ map: famTex, roughness: 0.8 }), -1.45, 1.42, -1.975);
  famSign.rotation.z = 0.025;

  // ---- entry hall behind the door (inside-facing box) ----
  const HALL = { x0: -1.8, x1: 1.8, z0: -6.0, z1: -2.2, y0: PORCH_Y, y1: 3.25 };
  const wallpaper = (wm, hm) => canvasTexture(1024, 768, (g, w, h) => {
    const wain = h * (1 - 0.95 / (HALL.y1 - HALL.y0));
    g.fillStyle = "#6f8a72"; g.fillRect(0, 0, w, wain);
    const cols = Math.round(wm * 3);
    for (let i = 0; i < cols; i++) { const x = (i + 0.5) * w / cols; g.fillStyle = "rgba(240,228,196,0.22)"; g.fillRect(x - 5, 0, 10, wain); for (let y = 30; y < wain; y += 70) { g.fillStyle = "rgba(240,228,196,0.3)"; g.beginPath(); g.ellipse(x + w / cols / 2, y + ((i % 2) * 35), 9, 14, 0, 0, 7); g.fill(); } }
    g.fillStyle = "#efe8d8"; g.fillRect(0, wain, w, h - wain); g.fillStyle = "#e0d6c0"; g.fillRect(0, wain, w, 14);
    const panels = Math.round(wm * 1.6); for (let i = 0; i < panels; i++) { g.strokeStyle = "rgba(150,135,105,0.55)"; g.lineWidth = 4; g.strokeRect(i * w / panels + 16, wain + 34, w / panels - 32, h - wain - 80); }
    g.fillStyle = "#cfc4ab"; g.fillRect(0, h - 26, w, 26);
  });
  const woodTex = canvasTexture(512, 512, (g, w, h) => { const r = rng(19); for (let i = 0; i < 8; i++) { const t = r(); g.fillStyle = `rgb(${120 + t * 30 | 0},${78 + t * 20 | 0},${46 + t * 12 | 0})`; g.fillRect(i * 64, 0, 64, h); g.fillStyle = "rgba(40,20,10,0.5)"; g.fillRect(i * 64, 0, 2, h); const jy = r() * h; g.fillRect(i * 64, jy, 64, 2); g.strokeStyle = "rgba(60,30,10,0.15)"; for (let k = 0; k < 6; k++) { g.beginPath(); g.moveTo(i * 64 + 6 + k * 9, 0); g.lineTo(i * 64 + 4 + k * 9 + r() * 6, h); g.stroke(); } } });
  const hallW = HALL.x1 - HALL.x0, hallD = HALL.z1 - HALL.z0, hallH = HALL.y1 - HALL.y0;
  const sideWall = new THREE.MeshStandardMaterial({ map: wallpaper(hallD, hallH), roughness: 0.85 });
  const backWall = new THREE.MeshStandardMaterial({ map: wallpaper(hallW, hallH), roughness: 0.85 });
  const hallBox = new THREE.Mesh(new THREE.BoxGeometry(hallW, hallH, hallD), [sideWall, sideWall, mat("#f3eee2", { roughness: 0.9 }),
    new THREE.MeshStandardMaterial({ map: withRepeat(woodTex, 3.6, 3.8), roughness: 0.55 }), backWall, backWall]);
  hallBox.material.forEach((m) => { m.side = THREE.BackSide; });
  hallBox.position.set(0, HALL.y0 + hallH / 2, (HALL.z0 + HALL.z1) / 2); hallBox.receiveShadow = true; H.add(hallBox);
  const hall = new THREE.Group(); H.add(hall);
  // runner rug
  const rugTex = canvasTexture(256, 640, (g, w, h) => { g.fillStyle = "#7d2430"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e3c27a"; g.lineWidth = 8; g.strokeRect(14, 14, w - 28, h - 28); g.strokeStyle = "#20304f"; g.lineWidth = 14; g.strokeRect(32, 32, w - 64, h - 64); for (let y = 100; y < h - 80; y += 110) { g.fillStyle = "#e3c27a"; g.beginPath(); g.moveTo(w / 2, y - 40); g.lineTo(w / 2 + 50, y); g.lineTo(w / 2, y + 40); g.lineTo(w / 2 - 50, y); g.fill(); g.fillStyle = "#20304f"; g.beginPath(); g.arc(w / 2, y, 16, 0, 7); g.fill(); } });
  box(hall, 0.95, 0.008, 2.7, new THREE.MeshStandardMaterial({ map: rugTex, roughness: 0.95 }), -0.25, PORCH_Y + 0.004, -3.95, false);
  // stairs up the right side
  const treadMat = mat("#7a4c2c", { roughness: 0.5 }), runnerMat = mat("#20304f", { roughness: 0.95 });
  // stairs start at z = -3.75, x 0.95..1.78, so the walk-in spot (local 0.6, -3.1) stays clear
  const ST_X = 1.365, ST_W = 0.82, ST_Z0 = -3.75, ST_N = 8, BAN_X = 0.98;
  for (let i = 0; i < ST_N; i++) {
    const top = PORCH_Y + 0.19 * (i + 1), zf = ST_Z0 - 0.28 * i;
    box(hall, ST_W, top - PORCH_Y, 0.28, trim, ST_X, PORCH_Y + (top - PORCH_Y) / 2, zf - 0.14, false);
    box(hall, ST_W + 0.04, 0.03, 0.31, treadMat, ST_X, top + 0.015, zf - 0.15, false);
    box(hall, 0.46, 0.012, 0.3, runnerMat, ST_X + 0.04, top + 0.036, zf - 0.15, false);
    for (const bx of [0.03, 0.14]) cyl(hall, 0.014, 0.014, 0.85, trim, BAN_X, top + 0.43, zf - bx - 0.06, 6, false);
  }
  const rail = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, Math.hypot(0.28 * ST_N, 0.19 * ST_N) + 0.2), treadMat);
  rail.position.set(BAN_X, PORCH_Y + 0.19 * (ST_N / 2 + 0.5) + 0.88, ST_Z0 - 0.14 * ST_N); rail.rotation.x = Math.atan2(0.19, 0.28); hall.add(rail);
  box(hall, 0.12, 1.15, 0.12, treadMat, BAN_X, PORCH_Y + 0.575, ST_Z0 + 0.02, false); cyl(hall, 0.06, 0.06, 0.08, treadMat, BAN_X, PORCH_Y + 1.19, ST_Z0 + 0.02, 10, false);
  // hall table, lamp, mirror, vase, bowl of keys
  const walnut = mat("#5a3620", { roughness: 0.45 });
  box(hall, 0.38, 0.04, 1.0, walnut, -1.58, PORCH_Y + 0.8, -3.9, false);
  for (const [dx, dz] of [[-0.15, -0.45], [0.15, -0.45], [-0.15, 0.45], [0.15, 0.45]]) box(hall, 0.04, 0.78, 0.04, walnut, -1.58 + dx, PORCH_Y + 0.39, -3.9 + dz, false);
  box(hall, 0.34, 0.03, 0.92, walnut, -1.58, PORCH_Y + 0.2, -3.9, false);
  cyl(hall, 0.07, 0.09, 0.3, mat("#2f4a5a", { roughness: 0.3 }), -1.6, PORCH_Y + 0.97, -4.2, 14, false);
  const lampShade = cyl(hall, 0.12, 0.18, 0.22, new THREE.MeshBasicMaterial({ color: new THREE.Color(1.8, 1.45, 1.0) }), -1.6, PORCH_Y + 1.22, -4.2, 18, false);
  cyl(hall, 0.12, 0.12, 0.06, "#f2f0e8", -1.62, PORCH_Y + 0.85, -3.55, 14, false);
  for (let i = 0; i < 9; i++) hFlowers.add(-1.6 + (hr() - 0.5) * 0.14, PORCH_Y + 1.15 + hr() * 0.12, -3.55 + (hr() - 0.5) * 0.14, { s: 0.035, sy: 0.028, rx: hr() * 6, ry: hr() * 6, color: ["#f2d34a", "#ffffff", "#e87a3a"][i % 3] });
  cyl(hall, 0.04, 0.05, 0.22, mat("#e8e2d0", { roughness: 0.2 }), -1.62, PORCH_Y + 0.93, -3.55, 10, false);
  cyl(hall, 0.12, 0.06, 0.05, mat("#b0703a", { roughness: 0.4 }), -1.55, PORCH_Y + 0.845, -3.85, 14, false);
  const mirror = new THREE.Mesh(new THREE.CircleGeometry(0.34, 32), new THREE.MeshStandardMaterial({ color: "#a8b4bc", metalness: 1, roughness: 0.08 }));
  mirror.position.set(-1.785, PORCH_Y + 1.62, -3.9); mirror.rotation.y = Math.PI / 2; hall.add(mirror);
  const mirrorRing = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.035, 8, 32), brass); mirrorRing.position.set(-1.775, PORCH_Y + 1.62, -3.9); mirrorRing.rotation.y = Math.PI / 2; hall.add(mirrorRing);
  // coats on wall hooks near the door
  box(hall, 0.04, 0.1, 0.8, walnut, -1.78, PORCH_Y + 1.7, -2.75, false);
  [["#7a5a3a", -2.5], ["#2f3f5a", -2.75], ["#8a2a2a", -3.0]].forEach(([c, z], i) => {
    const coat = new THREE.Mesh(new THREE.CapsuleGeometry(0.12, 0.55, 4, 10), mat(c, { roughness: 0.95 })); coat.scale.set(0.6, 1, 1); coat.position.set(-1.7, PORCH_Y + 1.28, z); coat.castShadow = false; hall.add(coat);
    if (i === 1) { const hat = cyl(hall, 0.09, 0.1, 0.1, "#3a2a20", -1.66, PORCH_Y + 1.86, z, 14, false); cyl(hall, 0.16, 0.16, 0.012, "#3a2a20", -1.66, PORCH_Y + 1.81, z, 16, false); }
  });
  cyl(hall, 0.12, 0.1, 0.5, mat("#3a4a3a", { roughness: 0.5 }), -1.55, PORCH_Y + 0.25, -2.45, 12, false); // umbrella stand
  for (const [c, a] of [["#1a1a1a", 0.1], ["#8a2a2a", -0.15]]) { const u = cyl(hall, 0.02, 0.02, 0.85, c, -1.55 + a * 0.3, PORCH_Y + 0.65, -2.45, 6, false); u.rotation.z = a; }
  // pictures on the back wall, kitchen doorway glow
  const picTex = (seed, palette) => canvasTexture(256, 200, (g, w, h) => { g.fillStyle = palette[0]; g.fillRect(0, 0, w, h); const r = rng(seed); g.fillStyle = palette[1]; g.beginPath(); g.moveTo(0, h * 0.7); for (let x = 0; x <= w; x += 16) g.lineTo(x, h * (0.55 + r() * 0.15)); g.lineTo(w, h); g.lineTo(0, h); g.fill(); g.fillStyle = palette[2]; g.beginPath(); g.arc(w * 0.72, h * 0.3, 22, 0, 7); g.fill(); g.strokeStyle = "#e9d8a6"; g.lineWidth = 14; g.strokeRect(0, 0, w, h); });
  const picFrame = (x, y, z, w, h, tex, ry = 0) => { const f = box(hall, w + 0.08, h + 0.08, 0.04, walnut, x, y, z, false); f.rotation.y = ry; const p = plane(hall, w, h, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.7 }), x + Math.sin(ry) * 0.022, y, z + Math.cos(ry) * 0.022, ry); return p; };
  picFrame(-0.95, PORCH_Y + 1.75, HALL.z0 + 0.02, 0.62, 0.48, picTex(4, ["#9cc0d8", "#5d7f55", "#f4e3a0"]));
  picFrame(1.18, PORCH_Y + 2.35, HALL.z0 + 0.02, 0.4, 0.5, picTex(9, ["#e8c49a", "#a05a3a", "#fff2c8"]));
  const kitchenTex = canvasTexture(256, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#f7d9a0"); gr.addColorStop(1, "#b8824e"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#e9e1cf"; g.fillRect(0, 140, w, 90); g.fillRect(0, 300, w, 212); g.strokeStyle = "rgba(120,90,60,0.6)"; g.lineWidth = 3; for (let x = 0; x < w; x += 64) { g.strokeRect(x + 6, 146, 52, 78); g.strokeRect(x + 6, 320, 52, 180); } g.fillStyle = "#6b5a48"; g.fillRect(0, 288, w, 14); g.fillStyle = "#c0392b"; g.beginPath(); g.arc(80, 270, 16, 0, 7); g.fill(); });
  plane(hall, 0.85, 2.05, new THREE.MeshBasicMaterial({ map: kitchenTex, color: new THREE.Color(0.95, 0.85, 0.75) }), -0.45, PORCH_Y + 1.025, HALL.z0 + 0.012);
  for (const dx of [-0.47, 0.47]) box(hall, 0.08, 2.1, 0.04, trim, -0.45 + dx, PORCH_Y + 1.05, HALL.z0 + 0.03, false);
  box(hall, 1.02, 0.1, 0.04, trim, -0.45, PORCH_Y + 2.1, HALL.z0 + 0.03, false);
  // ceiling pendant + warm hall light
  cyl(hall, 0.008, 0.008, 0.3, "#3a2a20", 0, HALL.y1 - 0.15, -3.6, 6, false);
  const pend = new THREE.Mesh(new THREE.SphereGeometry(0.14, 18, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.9, 1.6, 1.15) })); pend.position.set(0, HALL.y1 - 0.38, -3.6); hall.add(pend);
  const hallLight = new THREE.PointLight("#ffc98a", 5.5, 5.0, 1.6); hallLight.position.set(0, HALL.y1 - 0.6, -3.7); hall.add(hallLight);
  const lampLight = new THREE.PointLight("#ffb870", 1.5, 2.5, 2); lampLight.position.set(-1.45, PORCH_Y + 1.25, -4.2); hall.add(lampLight);

  // ---- porch: deck, steps, columns, railings, roof with haint-blue ceiling ----
  const deckTex = canvasTexture(512, 512, (g, w, h) => { const r = rng(27); for (let i = 0; i < 8; i++) { const t = r(); g.fillStyle = `rgb(${118 + t * 18 | 0},${124 + t * 18 | 0},${128 + t * 16 | 0})`; g.fillRect(i * 64, 0, 64, h); g.fillStyle = "rgba(20,20,25,0.55)"; g.fillRect(i * 64, 0, 3, h); const jy = r() * h; g.fillRect(i * 64, jy, 64, 2); g.strokeStyle = "rgba(60,60,70,0.15)"; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(i * 64 + 10 + k * 12, 0); g.lineTo(i * 64 + 8 + k * 12, h); g.stroke(); } } });
  const latticeTex = canvasTexture(256, 256, (g, w, h) => { g.fillStyle = "#14161a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#e9e5dc"; g.lineWidth = 9; for (let i = -8; i < 16; i++) { g.beginPath(); g.moveTo(i * 36, 0); g.lineTo(i * 36 + h, h); g.stroke(); g.beginPath(); g.moveTo(i * 36 + h, 0); g.lineTo(i * 36, h); g.stroke(); } });
  const lattice = (u) => new THREE.MeshStandardMaterial({ map: withRepeat(latticeTex, u, 0.45), roughness: 0.9 });
  const deck = new THREE.Mesh(new THREE.BoxGeometry(4.0, PORCH_Y, 1.6), [lattice(1.6), lattice(1.6), new THREE.MeshStandardMaterial({ map: withRepeat(deckTex, 4.0, 1.6), roughness: 0.7 }), mat("#222"), lattice(4.0), lattice(4.0)]);
  deck.position.set(0, PORCH_Y / 2, -1.2); deck.receiveShadow = true; deck.castShadow = true; H.add(deck);
  box(H, 4.06, 0.1, 0.05, trim, 0, PORCH_Y - 0.05, -0.38); box(H, 0.05, 0.1, 1.62, trim, -2.02, PORCH_Y - 0.05, -1.2); box(H, 0.05, 0.1, 1.62, trim, 2.02, PORCH_Y - 0.05, -1.2);
  const STEP_TOPS = [0.1125, 0.225, 0.3375], STEP_Z = [[0.267, 0.6], [-0.067, 0.267], [-0.4, -0.067]];
  STEP_TOPS.forEach((top, i) => {
    const [z0, z1] = STEP_Z[i];
    box(H, 2.0, top - 0.03, z1 - z0, trim, 0, (top - 0.03) / 2, (z0 + z1) / 2);
    box(H, 2.0, 0.03, z1 - z0 + 0.03, new THREE.MeshStandardMaterial({ map: withRepeat(deckTex, 2.0, 0.35), roughness: 0.7 }), 0, top - 0.015, (z0 + z1) / 2 + 0.015);
  });
  for (const sx of [-1, 1]) { const cheek = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.5, 1.15), trim); cheek.position.set(sx * 1.04, 0.2, 0.1); cheek.scale.y = 1; cheek.castShadow = true; cheek.receiveShadow = true; H.add(cheek);
    const cut = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.6, 1.4), mat("#000")); cut.visible = false; }
  // columns + pilasters
  const colParts = [xform(new THREE.BoxGeometry(0.26, 0.2, 0.26), 0, 0.1, 0), xform(new THREE.CylinderGeometry(0.085, 0.11, 2.2, 12), 0, 1.3, 0), xform(new THREE.BoxGeometry(0.26, 0.12, 0.26), 0, 2.46, 0), xform(new THREE.BoxGeometry(0.3, 0.05, 0.3), 0, 2.55, 0)];
  const colGeo = mergeGeometries(colParts);
  for (const [cx, cz] of [[-1.85, -0.52], [1.85, -0.52]]) { const c = new THREE.Mesh(colGeo, trim); c.position.set(cx, PORCH_Y, cz); c.castShadow = true; c.receiveShadow = true; H.add(c); solidH(cx - 0.15, PORCH_Y, cz - 0.15, cx + 0.15, 3.0, cz + 0.15); }
  for (const cx of [-1.85, 1.85]) box(H, 0.22, 2.58, 0.06, trim, cx, PORCH_Y + 1.29, -1.97);
  // railings
  const balusters = new Scatter(new THREE.BoxGeometry(0.04, 0.62, 0.04), trim);
  const railTop = PORCH_Y + 0.88;
  const railRun = (x0, z0, x1, z1) => {
    const len = Math.hypot(x1 - x0, z1 - z0), ang = Math.atan2(x1 - x0, z1 - z0), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2;
    for (const [y, hh, ww] of [[railTop, 0.06, 0.1], [PORCH_Y + 0.1, 0.05, 0.07]]) { const r = box(H, ww, hh, len, trim, mx, y, mz); r.rotation.y = ang; }
    const n = Math.floor(len / 0.13);
    for (let i = 1; i < n; i++) { const u = i / n; balusters.add(x0 + (x1 - x0) * u, PORCH_Y + 0.44, z0 + (z1 - z0) * u, { ry: ang }); }
    solidH(Math.min(x0, x1) - 0.06, PORCH_Y, Math.min(z0, z1) - 0.06, Math.max(x0, x1) + 0.06, railTop + 0.03, Math.max(z0, z1) + 0.06);
  };
  railRun(-1.72, -0.52, -1.08, -0.52); railRun(1.08, -0.52, 1.72, -0.52);
  railRun(-1.93, -0.65, -1.93, -1.9); railRun(1.93, -0.65, 1.93, -1.9);
  for (const sx of [-1, 1]) { // newel posts at the steps and sloped stair rails
    box(H, 0.11, 1.0, 0.11, trim, sx * 1.04, PORCH_Y + 0.5, -0.52); box(H, 0.15, 0.05, 0.15, trim, sx * 1.04, PORCH_Y + 1.02, -0.52);
    box(H, 0.11, 0.95, 0.11, trim, sx * 1.04, 0.475, 0.62); box(H, 0.15, 0.05, 0.15, trim, sx * 1.04, 0.97, 0.62);
    const sr = box(H, 0.07, 0.06, Math.hypot(1.14, 0.38), trim, sx * 1.04, (railTop + 0.88) / 2 - 0.05, 0.05); sr.rotation.x = Math.atan2(PORCH_Y, 1.14);
  }
  balusters.build(H);
  // porch roof
  const PR = { x0: -2.2, x1: 2.2, zw: -2.0, zf: -0.3, yw: 3.42, yf: 3.1 };
  const prAng = Math.atan2(PR.yw - PR.yf, PR.zw - PR.zf), prLen = Math.hypot(PR.yw - PR.yf, PR.zf - PR.zw) + 0.1;
  const proof = box(H, PR.x1 - PR.x0, 0.12, prLen, shingles(4.4, prLen), 0, (PR.yw + PR.yf) / 2 + 0.06, (PR.zw + PR.zf) / 2); proof.rotation.x = -prAng;
  const ceilTex = canvasTexture(512, 128, (g, w, h) => { g.fillStyle = "#a9d2d3"; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(40,80,90,0.25)"; for (let x = 0; x < w; x += 16) g.fillRect(x, 0, 2, h); });
  const ceil = plane(H, 4.3, 1.7, new THREE.MeshStandardMaterial({ map: withRepeat(ceilTex, 1, 4), roughness: 0.8, side: THREE.DoubleSide }), 0, (PR.yw + PR.yf) / 2 - 0.13, (PR.zw + PR.zf) / 2 - 0.02, 0, Math.PI / 2 - prAng);
  box(H, 4.4, 0.26, 0.2, trim, 0, PR.yf - 0.1, -0.42); // header beam
  box(H, 4.4, 0.08, 0.06, trim, 0, PR.yf + 0.08, PR.zf + 0.02); // fascia
  for (const sx of [-1, 1]) box(H, 0.08, 0.24, 1.75, trim, sx * 2.18, (PR.yw + PR.yf) / 2 - 0.05, -1.15).rotation.x = -prAng;
  // lights: ceiling lantern + sconces
  const lanternGlow = new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 1.7, 0.95) });
  const blackIron = mat("#1b1c1e", { roughness: 0.45, metalness: 0.6 });
  function lantern(parent, x, y, z, s = 1) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.24, 0.15), lanternGlow); g.add(body);
    for (const [ox, oz] of [[-0.08, -0.08], [0.08, -0.08], [-0.08, 0.08], [0.08, 0.08]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.26, 0.018), blackIron); p.position.set(ox, 0, oz); g.add(p); }
    const cap = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.1, 4), blackIron); cap.rotation.y = Math.PI / 4; cap.position.y = 0.17; g.add(cap);
    const bot = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.03, 0.17), blackIron); bot.position.y = -0.135; g.add(bot);
    return g;
  }
  const porchLanternY = (PR.yw + PR.yf) / 2 - 0.62;
  lantern(H, 0, porchLanternY, -1.05, 1.05);
  cyl(H, 0.006, 0.006, 0.42, blackIron, 0, porchLanternY + 0.38, -1.05, 4, false);
  for (const sx of [-1, 1]) { const l = lantern(H, sx * 0.92, PORCH_Y + 1.62, -1.86, 0.85); box(H, 0.1, 0.22, 0.03, blackIron, sx * 0.92, PORCH_Y + 1.62, -1.985); box(H, 0.02, 0.02, 0.1, blackIron, sx * 0.92, PORCH_Y + 1.7, -1.93); }
  const porchLight = new THREE.PointLight("#ffc07a", 6.5, 7, 1.8); porchLight.position.set(0, porchLanternY - 0.05, -0.85); H.add(porchLight);
  const sconceL = new THREE.PointLight("#ffb46a", 1.3, 3.0, 2); sconceL.position.set(-0.92, PORCH_Y + 1.6, -1.7); H.add(sconceL);
  const sconceR = new THREE.PointLight("#ffb46a", 1.3, 3.0, 2); sconceR.position.set(0.92, PORCH_Y + 1.6, -1.7); H.add(sconceR);
  // doormat
  const matTex = canvasTexture(512, 256, (g, w, h) => { g.fillStyle = "#6b4a2a"; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 4000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "40,25,10" : "160,120,70"},0.25)`; g.fillRect(r() * w, r() * h, 2, 4); } g.strokeStyle = "#2a1a0e"; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28); g.fillStyle = "#24160a"; g.font = "900 82px Georgia, serif"; g.textAlign = "center"; g.fillText("WELCOME", w / 2, 160); });
  const doormat = plane(H, 0.9, 0.48, new THREE.MeshStandardMaterial({ map: matTex, roughness: 1 }), 0, PORCH_Y + 0.006, -1.62, 0, -Math.PI / 2);
  // porch bench with cushions + sleeping cat
  const bench = new THREE.Group(); bench.position.set(-1.42, PORCH_Y, -1.72); H.add(bench);
  const benchWood = mat("#f1ece2", { roughness: 0.6 });
  box(bench, 0.9, 0.05, 0.4, benchWood, 0, 0.44, 0); for (const sx of [-0.4, 0.4]) { box(bench, 0.05, 0.44, 0.05, benchWood, sx, 0.22, 0.16); box(bench, 0.05, 0.85, 0.05, benchWood, sx, 0.43, -0.17); box(bench, 0.05, 0.05, 0.38, benchWood, sx, 0.66, 0); box(bench, 0.04, 0.22, 0.04, benchWood, sx, 0.55, 0.16); }
  for (let i = 0; i < 5; i++) box(bench, 0.035, 0.36, 0.02, benchWood, -0.3 + i * 0.15, 0.68, -0.17);
  box(bench, 0.86, 0.05, 0.03, benchWood, 0, 0.86, -0.17);
  box(bench, 0.84, 0.06, 0.36, mat("#2f5a6a", { roughness: 0.95 }), 0, 0.495, 0.01);
  const pillow = box(bench, 0.3, 0.28, 0.1, mat("#d9a441", { roughness: 0.95 }), -0.24, 0.66, -0.1); pillow.rotation.set(-0.25, 0.2, 0.1);
  const pillow2 = box(bench, 0.28, 0.26, 0.1, mat("#efe6d0", { roughness: 0.95 }), 0.06, 0.65, -0.1); pillow2.rotation.set(-0.25, -0.1, -0.05);
  const cat = new THREE.Group(); cat.position.set(0.27, 0.53, 0.02); bench.add(cat);
  const fur = mat("#d98a3a", { roughness: 0.95 });
  const catBody = new THREE.Mesh(new THREE.SphereGeometry(0.13, 14, 10), fur); catBody.scale.set(1.2, 0.55, 0.9); catBody.position.y = 0.06; catBody.castShadow = true; cat.add(catBody);
  const catHead = new THREE.Mesh(new THREE.SphereGeometry(0.065, 12, 10), fur); catHead.position.set(-0.11, 0.08, 0.07); cat.add(catHead);
  for (const ez of [0.03, -0.03]) { const ear = new THREE.Mesh(new THREE.ConeGeometry(0.022, 0.05, 4), fur); ear.position.set(-0.12, 0.14, 0.07 + ez); cat.add(ear); }
  const tail = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.022, 6, 14, Math.PI * 1.2), fur); tail.rotation.x = Math.PI / 2; tail.position.set(0.02, 0.03, 0.02); cat.add(tail);
  solidH(-1.9, PORCH_Y, -1.95, -0.95, PORCH_Y + 0.9, -1.5);
  // potted plants
  const terracotta = mat("#a8552f", { roughness: 0.85 });
  const plantBlobMat = new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.8, flatShading: true });
  const hBlobs = new Scatter(blobsCoarse[1], plantBlobMat);
  function pot(x, y, z, r, hgt, fern = true) {
    cyl(H, r, r * 0.75, hgt, terracotta, x, y + hgt / 2, z, 14); cyl(H, r * 1.08, r * 1.08, 0.04, terracotta, x, y + hgt - 0.01, z, 14);
    if (fern) for (let i = 0; i < 22; i++) { const a = (i / 22) * 6.28 + hr() * 0.3; const l = new THREE.Mesh(LEAF, mat(hGreens[i % 4], { roughness: 0.7, flatShading: true, side: THREE.DoubleSide })); l.scale.set(0.12, 0.42 + hr() * 0.15, 0.12); l.position.set(x, y + hgt, z); l.rotation.set(Math.sin(a) * 0.9, 0, -Math.cos(a) * 0.9, "YXZ"); l.rotation.y = a; l.rotation.order = "YXZ"; l.rotation.x = 0.9 + hr() * 0.4; H.add(l); }
    solidH(x - r, y, z - r, x + r, y + hgt + 0.4, z + r);
  }
  pot(1.55, PORCH_Y, -1.68, 0.2, 0.42); pot(-1.35, PORCH_Y, -0.78, 0.14, 0.3); pot(1.35, PORCH_Y, -0.78, 0.14, 0.3);
  pot(-1.3, 0, 0.85, 0.16, 0.34); // at the foot of the steps
  for (let i = 0; i < 10; i++) hFlowers.add(-1.3 + (hr() - 0.5) * 0.22, 0.38 + hr() * 0.15, 0.85 + (hr() - 0.5) * 0.22, { s: 0.04, sy: 0.03, rx: hr() * 6, color: ["#f5d23a", "#ffffff", "#e8455a"][i % 3] });
  // hanging baskets
  for (const sx of [-1, 1]) {
    const bx = sx * 1.55, by = 2.35, bz = -0.65;
    cyl(H, 0.004, 0.004, 0.6, blackIron, bx, by + 0.42, bz, 4, false);
    const basket = new THREE.Mesh(new THREE.SphereGeometry(0.16, 12, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat("#5a3a22", { side: THREE.DoubleSide })); basket.position.set(bx, by + 0.1, bz); H.add(basket);
    for (let i = 0; i < 18; i++) { const a = hr() * 6.28; hLeaves.add(bx + Math.cos(a) * 0.15, by + 0.05 - hr() * 0.35, bz + Math.sin(a) * 0.15, { s: 0.07, rx: Math.PI + (hr() - 0.5), ry: a, color: hGreens[i % 4] }); }
    for (let i = 0; i < 8; i++) hFlowers.add(bx + (hr() - 0.5) * 0.25, by + 0.12, bz + (hr() - 0.5) * 0.25, { s: 0.035, sy: 0.025, rx: hr() * 6, color: i % 2 ? "#e85a9a" : "#ffffff" });
  }

  // ---- yard: beds, shrubs, hydrangeas, fence, mailbox, street lamp, car, trees, neighbours ----
  const mulch = mat("#2e1f16", { roughness: 1 });
  box(H, 1.9, 0.04, 1.2, mulch, -3.0, 0.02, -1.35, false); box(H, 1.9, 0.04, 1.2, mulch, 3.0, 0.02, -1.35, false);
  const SHRUB = ["#2f5a2e", "#36632f", "#2a4f29", "#3e6d35"];
  for (const sx of [-1, 1]) for (let i = 0; i < 5; i++) {
    const x = sx * (2.25 + i * 0.4), z = -1.45 + (hr() - 0.5) * 0.2, s = 0.32 + hr() * 0.12;
    hBlobs.add(x, s * 0.75, z, { s, ry: hr() * 6, color: SHRUB[(hr() * 4) | 0] });
    if (i % 2 === 0) for (let k = 0; k < 7; k++) hFlowers.add(x + (hr() - 0.5) * s, s * 1.2 + hr() * 0.1, z + 0.12 + hr() * s * 0.6, { s: 0.07, sy: 0.06, rx: hr() * 6, color: ["#8fa8e8", "#b09ad8", "#a5c0f0"][k % 3] });
  }
  for (const [x, z] of [[-4.6, -1.0], [4.6, -1.0], [-4.5, -4], [4.5, -4.5]]) hBlobs.add(x, 0.5, z, { s: 0.65, ry: hr() * 6, color: SHRUB[(hr() * 4) | 0] });
  for (let i = 0; i < 12; i++) { const z = 1.0 + i * 0.4; for (const sx of [-1, 1]) hFlowers.add(sx * (0.72 + hr() * 0.08), 0.08, z + hr() * 0.2, { s: 0.035, sy: 0.03, rx: hr() * 6, color: ["#f2f2f2", "#f4c430", "#e86a8a"][(i + (sx > 0 ? 1 : 0)) % 3] }); }
  for (let i = 0; i < 24; i++) { const z = 1.0 + i * 0.2; for (const sx of [-1, 1]) hLeaves.add(sx * (0.7 + hr() * 0.12), 0.02, z, { s: 0.08, rx: -1.2, ry: hr() * 6, color: hGreens[i % 4] }); }
  // picket fence with a gap at the path
  const picketGeo = mergeGeometries([xform(new THREE.BoxGeometry(0.08, 0.86, 0.025), 0, 0.43, 0), xform(new THREE.ConeGeometry(0.057, 0.08, 4), 0, 0.9, 0, 0, Math.PI / 4, 0, 1, 1, 0.31)]);
  const pickets = new Scatter(picketGeo, trim);
  const FENCE_Z = 5.6;
  for (const [a, b] of [[-14, -0.72], [0.72, 14]]) {
    for (let x = a + 0.07; x < b - 0.04; x += 0.15) pickets.add(x, 0, FENCE_Z);
    for (const y of [0.25, 0.68]) box(H, b - a, 0.07, 0.035, trim, (a + b) / 2, y, FENCE_Z - 0.03);
  }
  for (const sx of [-1, 1]) { box(H, 0.12, 1.15, 0.12, trim, sx * 0.72, 0.575, FENCE_Z); const capB = new THREE.Mesh(new THREE.SphereGeometry(0.07, 10, 8), trim); capB.position.set(sx * 0.72, 1.2, FENCE_Z); H.add(capB); }
  pickets.build(H);
  // mailbox
  const mailbox = new THREE.Group(); mailbox.position.set(-1.25, 0, 6.15); H.add(mailbox);
  box(mailbox, 0.09, 1.05, 0.09, "#5a4632", 0, 0.525, 0);
  const mbBody = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 0.46, 18, 1, false, 0, Math.PI), mat("#2c3e50", { roughness: 0.4, metalness: 0.5 }));
  mbBody.rotation.set(Math.PI / 2, 0, -Math.PI / 2); mbBody.rotation.order = "XYZ"; mbBody.position.set(0, 1.1, 0); mailbox.add(mbBody);
  mbBody.rotation.set(Math.PI / 2, Math.PI / 2, 0); // half-cylinder dome on top, axis along z
  box(mailbox, 0.24, 0.16, 0.46, mat("#2c3e50", { roughness: 0.4, metalness: 0.5 }), 0, 1.03, 0);
  const flag = box(mailbox, 0.015, 0.16, 0.04, "#c0392b", 0.13, 1.17, -0.1);
  const nameTex = canvasTexture(512, 128, (g, w, h) => { g.fillStyle = "#f1ece2"; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 16); g.fill(); g.fillStyle = "#1d2a36"; g.font = "900 80px Georgia, serif"; g.textAlign = "center"; g.fillText("WHITMORE", w / 2, 92); });
  const nameMat = new THREE.MeshStandardMaterial({ map: nameTex, roughness: 0.6 });
  plane(mailbox, 0.4, 0.1, nameMat, 0.121, 1.03, 0, Math.PI / 2); plane(mailbox, 0.4, 0.1, nameMat, -0.121, 1.03, 0, -Math.PI / 2);
  const numPlate = plane(mailbox, 0.16, 0.1, new THREE.MeshStandardMaterial({ map: numberTex, roughness: 0.5 }), 0, 1.06, 0.231);
  numPlate.scale.set(0.8, 1.2, 1);
  // street lamp
  const lampX = -3.4, lampZ = 6.85, lampH = 4.1;
  const greenIron = mat("#1e2a24", { roughness: 0.5, metalness: 0.6 });
  cyl(H, 0.06, 0.09, lampH, greenIron, lampX, lampH / 2, lampZ, 10); cyl(H, 0.14, 0.18, 0.35, greenIron, lampX, 0.17, lampZ, 10);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.2, 0.38, 6), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.6, 1.9, 1.1) })); head.position.set(lampX, lampH + 0.2, lampZ); H.add(head);
  const headCap = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.22, 6), greenIron); headCap.position.set(lampX, lampH + 0.5, lampZ); H.add(headCap);
  const streetLight = new THREE.PointLight("#ffb46a", 18, 13, 1.6); streetLight.position.set(lampX, lampH + 0.05, lampZ); H.add(streetLight);
  // parked car
  const car = new THREE.Group(); car.position.set(4.4, 0, 9.0); H.add(car);
  const carShape = new THREE.Shape(); carShape.moveTo(-2.2, 0.32); carShape.lineTo(2.2, 0.32); carShape.lineTo(2.25, 0.75); carShape.lineTo(1.95, 0.88); carShape.lineTo(0.95, 0.92); carShape.lineTo(0.45, 1.38); carShape.lineTo(-1.0, 1.38); carShape.lineTo(-1.6, 0.95); carShape.lineTo(-2.2, 0.88); carShape.closePath();
  const carBody = new THREE.Mesh(new THREE.ExtrudeGeometry(carShape, { depth: 1.7, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.05, bevelSegments: 2 }), mat("#3a4a6a", { roughness: 0.3, metalness: 0.55 }));
  carBody.position.z = -0.85; carBody.castShadow = true; carBody.receiveShadow = true; car.add(carBody);
  const winShape = new THREE.Shape(); winShape.moveTo(0.85, 0.95); winShape.lineTo(0.4, 1.32); winShape.lineTo(-0.95, 1.32); winShape.lineTo(-1.45, 0.97); winShape.closePath();
  const carGlass = new THREE.Mesh(new THREE.ExtrudeGeometry(winShape, { depth: 1.82, bevelEnabled: false }), mat("#0e1420", { roughness: 0.05, metalness: 0.8 })); carGlass.position.z = -0.91; car.add(carGlass);
  for (const [wx, wz] of [[-1.35, 0.86], [1.35, 0.86], [-1.35, -0.86], [1.35, -0.86]]) { const wh = cyl(car, 0.33, 0.33, 0.24, "#141414", wx, 0.33, wz, 16); wh.rotation.x = Math.PI / 2; const hub = cyl(car, 0.17, 0.17, 0.25, "#9aa0a8", wx, 0.33, wz, 10); hub.rotation.x = Math.PI / 2; }
  for (const tz of [-0.6, 0.6]) { const tl = box(car, 0.04, 0.12, 0.3, new THREE.MeshBasicMaterial({ color: new THREE.Color(0.5, 0.04, 0.04) }), -2.27, 0.72, tz, false); }
  for (const tz of [-0.6, 0.6]) box(car, 0.04, 0.1, 0.28, mat("#d8dde4", { roughness: 0.2, metalness: 0.4 }), 2.27, 0.7, tz, false);
  // trees, conifers, neighbour houses
  const nightLeaves = ["#2e4d33", "#284430", "#36583a", "#22402c"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, flatShading: true }));
  const barkNight = mat("#3e3128", { roughness: 0.95 });
  [[-6.8, -3.5, 8.5, 2.6, "round"], [-7.5, 2.5, 7.5, 2.3, "round"], [6.9, -3.0, 9, 2.7, "round"], [7.6, 2.2, 6.5, 2.0, "pine"], [-3.0, -13, 10, 3.2, "round"], [3.5, -12.5, 10.5, 3.3, "round"], [0.2, -15, 11, 3.5, "pine"],
    [-11, -8, 9, 2.6, "pine"], [11, -8, 9, 2.6, "pine"], [-12, 4, 8, 2.5, "round"], [12.5, 4.5, 8, 2.4, "round"], [-5, 15, 8, 2.6, "round"], [5, 16, 8, 2.6, "round"], [-14, 12, 9, 2.8, "pine"], [14, 12, 9, 2.8, "pine"], [0, 18, 9, 3, "round"]]
    .forEach(([x, z, h, r, kind], i) => makeTree(H, x, z, { h, r, trunk: barkNight, leaves: nightLeaves, seed: 70 + i, kind }));
  const neighbour = (x, z, ry, tint) => {
    const n = new THREE.Group(); n.position.set(x, 0, z); n.rotation.y = ry; H.add(n);
    box(n, 6, 4.2, 6, siding(6, 4.2), 0, 2.1, 0).material.color.set(tint);
    const nr = new THREE.Shape(); nr.moveTo(-3.4, 4.2); nr.lineTo(3.4, 4.2); nr.lineTo(0, 6.4); nr.closePath();
    const rf = new THREE.Mesh(new THREE.ExtrudeGeometry(nr, { depth: 6.6, bevelEnabled: false }), mat("#2a2d33")); rf.position.z = -3.3; rf.castShadow = true; n.add(rf);
    for (const [wx, wy, lit] of [[-1.6, 1.6, true], [1.6, 1.6, false], [-1.4, 3.2, false], [1.4, 3.2, true]]) {
      plane(n, 1.0, 1.0, new THREE.MeshBasicMaterial({ color: lit ? new THREE.Color(1.1, 0.75, 0.4) : new THREE.Color(0.05, 0.07, 0.12) }), wx, wy, 3.01);
      box(n, 1.12, 1.12, 0.03, trim, wx, wy, 3.0, false);
    }
  };
  neighbour(-13.5, -3, 0.12, "#b8c4cc"); neighbour(13.5, -3.5, -0.12, "#d8c8b0");
  hBlobs.build(H); hFlowers.build(H); hLeaves.build(H);
  // a moth that circles the porch lantern
  const mothMat = new THREE.MeshStandardMaterial({ color: "#d8cdb6", roughness: 0.9, side: THREE.DoubleSide });
  const moth = new THREE.Group(); H.add(moth);
  const wings = [-1, 1].map((s) => { const wg = new THREE.Mesh(new THREE.CircleGeometry(0.018, 5), mothMat); wg.position.x = s * 0.014; wg.scale.set(1.3, 0.8, 1); moth.add(wg); return { wg, s }; });

  function houseFocus() {
    const tx = HOUSE_AT.x, tz = 0.5;
    stage.key.color.set("#9fb6ff"); stage.key.intensity = 1.25;
    stage.key.position.set(tx - 11, 16, tz + 12); stage.key.target.position.set(tx, 0, tz); stage.key.target.updateMatrixWorld();
    const sc = stage.key.shadow.camera; sc.left = -12; sc.right = 12; sc.top = 12; sc.bottom = -12; sc.near = 1; sc.far = 50; sc.updateProjectionMatrix();
    stage.key.shadow.intensity = 0.85; stage.key.shadow.normalBias = 0.03;
    stage.fill.color.set("#5a6f9e"); stage.fill.groundColor.set("#1c2216"); stage.fill.intensity = 0.55;
    // soft frontal "street" fill so faces on the porch read in close-ups (no shadows)
    stage.rim.color.set("#ffd2a0"); stage.rim.intensity = 0.55; stage.rim.position.set(tx + 1.5, 3.5, 12); stage.rim.target.position.set(tx, 1.4, -1.0); stage.rim.target.updateMatrixWorld();
    scene.fog = new THREE.Fog("#1a2440", 16, 48);
    scene.environmentIntensity = 0.1;
    stage.renderer.toneMappingExposure = 1.2;
    const u = stage.grade.uniforms; u.tint.value.set(0.96, 0.98, 1.06); u.saturation.value = 1.08; u.contrast.value = 1.05; u.vignette.value = 0.5;
  }

  /* ---------- camera gate: only the set the camera is near is drawn (keeps domes and lights from leaking) ---------- */
  const WC = new THREE.Vector3(WEDDING_AT.x, 1, 1), HC = new THREE.Vector3(HOUSE_AT.x, 2, 2), camPos = new THREE.Vector3();
  const prevBefore = scene.onBeforeRender;
  scene.onBeforeRender = function (renderer, sc, camera, ...rest) {
    camPos.setFromMatrixPosition(camera.matrixWorld);
    const dW = camPos.distanceTo(WC), dH = camPos.distanceTo(HC);
    W.visible = dW < 27 && dW <= dH; H.visible = dH < 27 && dH < dW;
    return prevBefore.call(this, renderer, sc, camera, ...rest);
  };

  /* ---------- life ---------- */
  function tick(t) {
    for (const { g, ph, amp } of sway) { g.rotation.z = Math.sin(t * 0.7 + ph) * amp; g.rotation.x = Math.sin(t * 0.53 + ph * 1.7) * amp * 0.6; }
    {
      const n = bulbMesh.count;
      for (let i = 0; i < n; i++) { const k = 0.82 + 0.18 * (0.5 + 0.5 * Math.sin(t * (0.9 + (i % 7) * 0.13) + i * 2.3)); bulbMesh.setColorAt(i, bulbTmp.copy(bulbBase).multiplyScalar(k)); }
      bulbMesh.instanceColor.needsUpdate = true;
      flames.forEach((f, i) => { f.scale.y = 1.8 + Math.sin(t * 9 + i * 1.7) * 0.15 + Math.sin(t * 5.3 + i) * 0.1; });
      drapes.forEach((d, i) => { d.rotation.y = Math.sin(t * 0.8 + i * 2) * 0.012; });
    }
    // moth: lazy loops around the porch lantern
    const a = t * 2.1;
    moth.position.set(Math.cos(a) * 0.24 + Math.sin(t * 3.7) * 0.05, porchLanternY + Math.sin(t * 1.6) * 0.09 - 0.02, -1.05 + Math.sin(a) * 0.2);
    moth.rotation.y = -a; wings.forEach(({ wg, s }) => { wg.rotation.y = s * (0.3 + Math.abs(Math.sin(t * 38)) * 1.1); });
    cat.scale.y = 1 + Math.sin(t * 1.7) * 0.025; // breathing
  }
  tick(0);

  const wedding = {
    group: W, center: [WEDDING_AT.x, WEDDING_AT.z], focus: weddingFocus, confetti,
    groom: [WEDDING_AT.x - 0.45, -1.35], bride: [WEDDING_AT.x + 0.45, -1.35],
    aisle: { x: [WEDDING_AT.x - 0.7, WEDDING_AT.x + 0.7], z: [-0.5, 5.0] },
    solids: weddingSolids
  };
  const house = {
    group: H, center: [HOUSE_AT.x, HOUSE_AT.z], focus: houseFocus, setDoor, porchY: PORCH_Y,
    doorIn: [HOUSE_AT.x, -2.6], doorStep: [HOUSE_AT.x, -1.15], porchLeft: [HOUSE_AT.x - 0.65, -1.0], porchRight: [HOUSE_AT.x + 0.65, -1.0], pathStart: [HOUSE_AT.x, 5.0],
    solids: houseSolids
  };
  return { wedding, house, tick };
}
