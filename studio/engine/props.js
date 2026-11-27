// Hand props and character accessories for the professor story (and anything else).
// Conventions (same as hands.js / makeBanana): a hand prop is an Object3D built along +Y with its grip point at the origin,
// so createHands().hold(actor, side, prop, opts) can seat it in the fist. Everything is deterministic (seeded noise, no Math.random).
//
// How to hold each prop (h = createHands(...); stage.scene.add(prop) first). Paper, bill, wallet and books roll themselves around the
// grip axis every frame (print toward the camera / books hanging down); override with prop.userData.orient = (prop) => dir | null.
//   makeExamPaperHeld()  h.hold(a, "R", p, { slide: 0 })                     stick; left edge through the fist, sheet beside it, print to camera
//                        add aim: () => UP to stand the sheet upright (text reads upright); p.userData.face(yaw) = fixed world yaw
//   makeExamPaper()      flat on a desk: XZ plane, print +Y, top edge toward -Z, origin = sheet centre (not for hands)
//                        paperHoldAxis: hold makeExamPaperHeld() instead — grip axis +Y along its left edge, grip point = origin
//   makeBill()           h.hold(a, "R", b, { slide: 0 })                     stick; short end in the fist, bill sticks out, print to camera
//   makeWallet()         h.hold(a, "L", w)                                   palm (its userData.grip): flat in the palm, fingers over its top edge; { mode: "stick" } = old fist grip
//   makeChalk()          h.hold(a, "R", c, { slide: 0.02, aim })              stick; tip at local (0, 0.08, 0)
//                        or h.hold(a, "R", c, { mode: "pencil", aim })         pinched by the fingertips, 4.5 cm out along aim; hold.tip(out) = writing tip
//   makeBill() (pinch)   h.hold(a, "R", b, { mode: "pinch", aim, face })       thumb + index pinch one short edge; hold.grabPoint(out) / hold.farEnd(out)
//   makeBouquet()        h.hold(a, "L", b, { mode: "upright" })               ribbon-wrapped stems in the fist, flowers above
//   makeCane()           h.hold(a, "R", c, { mode: "hang" })                  crook through the fist, shaft straight down
//   makeBooks()          h.hold(a, "L", b)                                   stick (not hang); top edge through the fist, stack hangs down
//   addGlasses(actor, { color, round }) / addMoustache(actor, color) / addBowtie(actor, color) attach to the head / neck bone.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

/* ---------------------------------------------------------------- helpers */
function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function canvasTexture(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const ctx = c.getContext("2d");
  draw(ctx, w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
const HAND = '"Segoe Print", "Segoe Script", "Bradley Hand", "Comic Sans MS", cursive';
const RED_PEN = '"Segoe Script", "Segoe Print", "Brush Script MT", cursive';
const SERIF = 'Georgia, "Times New Roman", serif';
const shadowed = (o) => { o.traverse((c) => { if (c.isMesh) { c.castShadow = true; c.receiveShadow = true; } }); return o; };
function speckle(ctx, w, h, seed, n, color, size = 2) {
  const r = rng(seed); ctx.fillStyle = color;
  for (let i = 0; i < n; i++) ctx.fillRect(r() * w, r() * h, size * (0.5 + r()), size * (0.5 + r()));
}
// a hand-drawn loop: an ellipse traced 1.15 times with a wobbling radius
function penLoop(ctx, cx, cy, rx, ry, seed, turns = 1.15, start = -2.2) {
  const r = rng(seed);
  const w1 = r() * 6, w2 = r() * 6;
  ctx.beginPath();
  for (let i = 0; i <= 120; i++) {
    const a = start + (i / 120) * Math.PI * 2 * turns;
    const k = 1 + 0.035 * Math.sin(a * 2 + w1) + 0.025 * Math.sin(a * 3 + w2) + (i / 120) * 0.06;
    const x = cx + Math.cos(a) * rx * k, y = cy + Math.sin(a) * ry * k;
    i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
  }
  ctx.stroke();
}

/* ---------------------------------------------------------------- self-orienting stick props
   hands.hold(mode "stick") only fixes the prop's +Y (grip axis) and leaves the roll around it to chance. These props wrap their
   meshes in a pivot that rolls around +Y every time hands.apply() updates them, so a chosen local direction `v` points as close as
   possible to a world target: the camera (paper, bill, wallet: print facing the lens) or straight down (books hang).
   Override per prop with prop.userData.orient = (prop) => worldDirection | null (null = leave the roll alone). */
let lastCamera = null;
const _A = new THREE.Vector3(), _V = new THREE.Vector3(), _T = new THREE.Vector3(), _P = new THREE.Vector3();
const toCamera = (obj) => (lastCamera ? lastCamera.getWorldPosition(new THREE.Vector3()).sub(obj.getWorldPosition(_P)) : new THREE.Vector3(0, 0, 1));
const downward = () => new THREE.Vector3(0, -1, 0);
function selfOrient(group, pivot, v, target) {
  group.userData.orient = target;
  const roll = () => {
    const fn = group.userData.orient; if (!fn) return;
    pivot.rotation.y = 0; pivot.updateMatrixWorld(true);
    _A.set(0, 1, 0).transformDirection(group.matrixWorld);
    _V.copy(v).transformDirection(pivot.matrixWorld); _V.addScaledVector(_A, -_V.dot(_A));
    const t = fn(group); if (!t) return;
    _T.copy(t).normalize(); _T.addScaledVector(_A, -_T.dot(_A));
    if (_T.lengthSq() < 1e-4 || _V.lengthSq() < 1e-6) return;
    let a = _V.angleTo(_T); if (_P.crossVectors(_V, _T).dot(_A) < 0) a = -a;
    pivot.rotation.y = a; pivot.updateMatrixWorld(true);
  };
  group.updateMatrixWorld = function (force) { THREE.Object3D.prototype.updateMatrixWorld.call(this, force); roll(); };
  // the camera is only known at draw time: remember it, and re-roll if it moved since (cuts) before this mesh is drawn
  const seen = new THREE.Vector3(1e9, 0, 0);
  pivot.traverse((m) => { if (m.isMesh) m.onBeforeRender = (r, s, cam) => { lastCamera = cam; if (cam.position.distanceToSquared(seen) > 1e-8) { seen.copy(cam.position); roll(); } }; });
  return group;
}

/* ---------------------------------------------------------------- exam paper */
let examTex = null;
function examTexture() {
  if (examTex) return examTex;
  examTex = canvasTexture(1240, 1754, (g, W, H) => {
    g.fillStyle = "#f7f4ec"; g.fillRect(0, 0, W, H);
    speckle(g, W, H, 11, 900, "rgba(120,110,90,0.05)", 3);
    const ink = "#1d2230";
    g.fillStyle = ink; g.textAlign = "center";
    g.font = `bold 58px ${SERIF}`; g.fillText("FACULTY OF LAW — FINAL EXAM", W / 2, 120);
    g.font = `30px ${SERIF}`; g.fillText("LAW 201 · Contracts, Torts & Criminal Law · Time allowed: 3 hours", W / 2, 172);
    g.fillRect(90, 200, W - 180, 4); g.fillRect(90, 210, W - 180, 1.5);
    g.textAlign = "left"; g.font = `34px ${SERIF}`;
    g.fillText("Name:", 100, 280); g.fillRect(205, 288, 430, 2);
    g.fillText("Student No.:", 690, 280); g.fillRect(890, 288, 250, 2);
    g.fillStyle = "#1f3f9a"; g.font = `40px ${HAND}`; g.fillText("Kevin  Miller", 225, 274); g.fillText("2041187", 905, 274);
    // questions with handwritten answers
    const Q = [
      ["1. Define \"consideration\" and explain its role in forming a binding contract. (20 pts)", ["Consideration is when both people consider", "the contract very carefully before signing it."]],
      ["2. Distinguish between murder and manslaughter. Give an example. (20 pts)", ["Murder is worse. Manslaughter is when", "a man does it. (example: a man)"]],
      ["3. What is the doctrine of precedent (stare decisis)? (20 pts)", ["Stare decisis = staring at the decision", "until it makes sense."]],
      ["4. Explain the elements of negligence in tort law. (20 pts)", ["Negligence is when you neglect your", "homework. I plead the fifth."]],
      ["5. Can a minor enter into a valid contract? Discuss. (20 pts)", ["Only if they are a major minor.", ""]]
    ];
    let y = 380;
    Q.forEach(([q, ans], i) => {
      g.fillStyle = ink; g.font = `29px ${SERIF}`; g.fillText(q, 100, y);
      g.strokeStyle = "rgba(60,80,140,0.28)"; g.lineWidth = 1.5;
      for (let l = 0; l < 3; l++) { g.beginPath(); g.moveTo(120, y + 62 + l * 58); g.lineTo(W - 110, y + 62 + l * 58); g.stroke(); }
      g.fillStyle = "#1f3f9a"; g.font = `36px ${HAND}`;
      ans.forEach((a, l) => { g.save(); g.translate(135, y + 54 + l * 58); g.rotate(-0.012 + 0.008 * ((i + l) % 3)); g.fillText(a, 0, 0); g.restore(); });
      // red cross next to every answer, and "0" in the margin
      g.strokeStyle = "#d0161b"; g.lineWidth = 7; g.lineCap = "round";
      const cx = W - 160, cy = y + 85;
      g.beginPath(); g.moveTo(cx - 28, cy - 28); g.lineTo(cx + 28, cy + 28); g.moveTo(cx + 28, cy - 28); g.lineTo(cx - 28, cy + 28); g.stroke();
      g.fillStyle = "#d0161b"; g.font = `bold 40px ${RED_PEN}`; if (i) g.fillText("0/20", W - 135, y + 20);
      y += 265;
    });
    // teacher's red pen: huge circled 0 /100, F, SEE ME
    g.save();
    g.translate(830, 360); g.rotate(-0.08);
    g.fillStyle = "#d0161b"; g.strokeStyle = "#d0161b";
    g.font = `bold 330px ${RED_PEN}`; g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText("0", -40, 20);
    g.lineWidth = 13; g.lineCap = "round"; penLoop(g, -40, 25, 165, 175, 5);
    g.font = `bold 92px ${RED_PEN}`; g.fillText("/100", 205, 110);
    g.restore();
    g.save();
    g.translate(230, 1650); g.rotate(-0.06);
    g.fillStyle = "#d0161b"; g.strokeStyle = "#d0161b"; g.lineCap = "round";
    g.font = `bold 210px ${RED_PEN}`; g.textBaseline = "middle"; g.textAlign = "center"; g.fillText("F", 0, -20);
    g.lineWidth = 9; penLoop(g, 0, -10, 105, 110, 9, 1.1);
    g.textAlign = "left"; g.font = `bold 120px ${RED_PEN}`; g.fillText("SEE ME!", 190, -10);
    g.lineWidth = 9; g.beginPath(); g.moveTo(195, 55); g.bezierCurveTo(400, 75, 600, 40, 830, 60); g.stroke();
    g.beginPath(); g.moveTo(230, 82); g.bezierCurveTo(420, 98, 600, 70, 800, 86); g.stroke();
    g.restore();
  });
  return examTex;
}
const paperBack = new THREE.MeshStandardMaterial({ color: "#c9c4b8", roughness: 0.92, side: THREE.BackSide });
let paperFront = null;
const paperFrontMat = () => paperFront || (paperFront = new THREE.MeshStandardMaterial({ map: examTexture(), color: "#c4c0b6", roughness: 0.88, side: THREE.FrontSide }));

/** A4 exam sheet lying flat: XZ plane, printed side +Y, top of the page toward -Z, origin at the sheet centre. */
export function makeExamPaper() {
  const W = 0.21, H = 0.297;
  const geo = new THREE.PlaneGeometry(W, H, 6, 8);
  // a tiny lift of the corners so it doesn't look glued to the desk
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) { const x = p.getX(i) / (W / 2), y = p.getY(i) / (H / 2); p.setZ(i, 0.0012 + 0.0025 * Math.pow(Math.max(Math.abs(x), Math.abs(y)), 4)); }
  geo.computeVertexNormals();
  geo.rotateX(-Math.PI / 2);
  const g = new THREE.Group(); g.name = "examPaper";
  g.add(new THREE.Mesh(geo, paperFrontMat()), new THREE.Mesh(geo, paperBack));
  return shadowed(g);
}
// paperHoldAxis: makeExamPaperHeld() — grip axis +Y (along the sheet's left edge), grip point at the origin, print facing +Z.

/**
 * The same sheet built for a hand: the left edge runs along +Y through the fist (grip at 40% of the height), the sheet extends
 * toward +X (toward -X with { flip: true }), print facing +Z, gently curved and drooping. Use mode "stick", aim up.
 */
export function makeExamPaperHeld({ flip = false, grip = 0.4 } = {}) {
  const W = 0.21, H = 0.297, inFist = 0.012;
  const geo = new THREE.PlaneGeometry(W, H, 14, 10);
  const p = geo.attributes.position, s = flip ? -1 : 1;
  for (let i = 0; i < p.count; i++) {
    const u = (p.getX(i) + W / 2) / W, v = (p.getY(i) + H / 2) / H;   // u: 0 at the gripped edge
    const x = (u * W - inFist) * s;
    const y = (v - grip) * H - 0.03 * u * u;                          // the free side droops a little
    const z = -0.03 * Math.sin(u * Math.PI * 0.9) + 0.012 * u * (v - 0.5);   // curved like real paper held at one edge
    p.setXYZ(i, x, y, z);
  }
  if (flip) { const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setX(i, 1 - uv.getX(i)); geo.index.array.reverse(); }
  geo.computeVertexNormals();
  const sheet = new THREE.Group();
  sheet.add(new THREE.Mesh(geo, paperFrontMat()), new THREE.Mesh(geo, paperBack));
  const g = new THREE.Group(); g.name = "examPaperHeld"; g.add(sheet);
  g.userData.sheet = sheet;
  // print rolls toward the camera by default; face a fixed world yaw instead with g.userData.face(yaw)
  g.userData.face = (yaw) => { g.userData.orient = () => new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)); };
  return selfOrient(shadowed(g), sheet, new THREE.Vector3(0, 0, 1), toCamera);
}

/** Exam paper for hands.hold(..., { mode: "pinch" }): pinched at the middle of its TOP edge (origin), the sheet runs along +Y
 *  (top of the page at the hand, bottom at +Y), print on +Z. Aim the hold down and the page hangs naturally and reads upright. */
export function makeExamPaperPinch({ at = "top" } = {}) {   // at: which edge the fingers pinch ("bottom" = page stands up out of the fist)
  const W = 0.21, H = 0.297;
  const geo = new THREE.PlaneGeometry(W, H, 12, 14);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = (p.getX(i) + W / 2) / W, v = (p.getY(i) + H / 2) / H;   // v = 1 at the top of the page
    const d = at === "bottom" ? v : 1 - v;                             // 0 at the pinched edge
    p.setXYZ(i, (u - 0.5) * W, d * H, -0.012 * Math.sin(d * Math.PI * 0.8) - 0.01 * (u - 0.5) * (u - 0.5) * 4 * d);
  }
  geo.computeVertexNormals();
  const sheet = new THREE.Group();
  sheet.add(new THREE.Mesh(geo, paperFrontMat()), new THREE.Mesh(geo, paperBack));
  const g = new THREE.Group(); g.name = "examPaperPinch"; g.add(sheet);
  g.userData.pinch = { edge: 0, far: H, depth: at === "bottom" ? 0.04 : 0.016, width: W, midZ: 0, farZ: 0, thick: 0.001 };
  return selfOrient(shadowed(g), sheet, new THREE.Vector3(0, 0, 1), toCamera);
}

/* ---------------------------------------------------------------- $20 bill */
function billTextures() {
  const W = 2048, H = 866;
  const base = (g) => {
    const gr = g.createLinearGradient(0, 0, W, H); gr.addColorStop(0, "#dfe3d0"); gr.addColorStop(0.5, "#cfd8c2"); gr.addColorStop(1, "#dcdcc8");
    g.fillStyle = gr; g.fillRect(0, 0, W, H);
    // guilloche background
    g.strokeStyle = "rgba(40,90,60,0.13)"; g.lineWidth = 2;
    for (let k = 0; k < 46; k++) { g.beginPath(); for (let x = 0; x <= W; x += 16) { const y = k * 20 + 14 * Math.sin(x * 0.012 + k * 0.7) + 8 * Math.sin(x * 0.031 - k); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke(); }
    speckle(g, W, H, 3, 2500, "rgba(30,60,40,0.05)", 3);
    // ornate border
    g.strokeStyle = "#2c5a3e"; g.lineWidth = 10; g.strokeRect(40, 40, W - 80, H - 80);
    g.lineWidth = 3; g.strokeRect(62, 62, W - 124, H - 124);
    g.strokeStyle = "rgba(44,90,62,0.55)"; g.lineWidth = 2;
    for (let x = 80; x < W - 80; x += 22) { g.beginPath(); g.arc(x, 52, 9, 0, Math.PI); g.stroke(); g.beginPath(); g.arc(x, H - 52, 9, Math.PI, Math.PI * 2); g.stroke(); }
    // corner 20s
    g.fillStyle = "#1f4a32"; g.font = `bold 150px ${SERIF}`; g.textBaseline = "middle"; g.textAlign = "center";
    for (const [x, y] of [[190, 170], [W - 190, 170], [190, H - 160], [W - 190, H - 160]]) { g.fillText("20", x, y); }
  };
  const front = canvasTexture(W, H, (g) => {
    base(g);
    g.fillStyle = "#14281c"; g.textAlign = "center"; g.textBaseline = "alphabetic";
    g.font = `bold 66px ${SERIF}`; g.fillText("THE UNITED STATES OF AMERICA", W / 2, 150);
    g.font = `34px ${SERIF}`; g.fillText("FEDERAL RESERVE NOTE", W / 2, 205);
    g.font = `bold 92px ${SERIF}`; g.fillText("TWENTY DOLLARS", W / 2, H - 95);
    g.font = `italic 30px ${SERIF}`; g.fillText("THIS NOTE IS LEGAL TENDER FOR ALL DEBTS, PUBLIC AND PRIVATE", W / 2, 260);
    // portrait oval with an engraved bust
    const cx = W / 2, cy = 470;
    g.save(); g.beginPath(); g.ellipse(cx, cy, 190, 235, 0, 0, Math.PI * 2); g.clip();
    g.fillStyle = "#c3cdb4"; g.fillRect(cx - 200, cy - 250, 400, 500);
    g.strokeStyle = "rgba(30,60,40,0.35)"; g.lineWidth = 2;
    for (let y = cy - 240; y < cy + 240; y += 7) { g.beginPath(); g.moveTo(cx - 200, y); g.lineTo(cx + 200, y); g.stroke(); }
    g.fillStyle = "#2b4d38"; // coat
    g.beginPath(); g.moveTo(cx - 200, cy + 240); g.quadraticCurveTo(cx - 150, cy + 70, cx, cy + 75); g.quadraticCurveTo(cx + 150, cy + 70, cx + 200, cy + 240); g.fill();
    g.fillStyle = "#e7ead9"; g.beginPath(); g.moveTo(cx - 45, cy + 80); g.lineTo(cx, cy + 190); g.lineTo(cx + 45, cy + 80); g.fill();   // shirt
    g.fillStyle = "#8fa891"; g.beginPath(); g.ellipse(cx, cy - 25, 92, 118, 0, 0, Math.PI * 2); g.fill(); g.strokeStyle = "rgba(30,60,40,0.45)"; g.lineWidth = 2; for (let i = 0; i < 14; i++) { g.beginPath(); g.arc(cx + 30, cy - 10, 40 + i * 6, 1.2, 2.4); g.stroke(); }      // face, engraved shading
    g.fillStyle = "#2d4b39"; g.beginPath(); g.moveTo(cx - 95, cy - 70); g.quadraticCurveTo(cx - 100, cy - 165, cx - 10, cy - 158); g.quadraticCurveTo(cx + 85, cy - 160, cx + 95, cy - 75); g.quadraticCurveTo(cx + 40, cy - 130, cx - 30, cy - 118); g.quadraticCurveTo(cx - 75, cy - 112, cx - 95, cy - 70); g.fill();   // swept hair
    g.beginPath(); g.ellipse(cx - 92, cy - 50, 16, 50, 0.15, 0, Math.PI * 2); g.fill(); g.beginPath(); g.ellipse(cx + 90, cy - 50, 14, 46, -0.15, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#1c3427"; g.lineWidth = 5;
    g.beginPath(); g.moveTo(cx - 48, cy - 40); g.lineTo(cx - 18, cy - 38); g.moveTo(cx + 18, cy - 38); g.lineTo(cx + 48, cy - 40); g.stroke();   // eyes
    g.beginPath(); g.moveTo(cx + 2, cy - 30); g.lineTo(cx - 8, cy + 18); g.lineTo(cx + 10, cy + 20); g.stroke();   // nose
    g.beginPath(); g.moveTo(cx - 30, cy + 48); g.quadraticCurveTo(cx, cy + 58, cx + 30, cy + 48); g.stroke();   // mouth
    g.restore();
    g.strokeStyle = "#1f4a32"; g.lineWidth = 9; g.beginPath(); g.ellipse(cx, cy, 196, 241, 0, 0, Math.PI * 2); g.stroke();
    g.lineWidth = 3; g.beginPath(); g.ellipse(cx, cy, 210, 255, 0, 0, Math.PI * 2); g.stroke();
    // seals and serials
    g.fillStyle = "#2e6b45"; g.beginPath(); g.arc(W - 520, 520, 92, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#cfd8c2"; g.font = `bold 30px ${SERIF}`; g.textBaseline = "middle"; g.fillText("TREASURY", W - 520, 520); g.strokeStyle = "#cfd8c2"; g.lineWidth = 3; g.beginPath(); g.arc(W - 520, 520, 78, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "#1b1b1b"; g.beginPath(); g.arc(520, 520, 82, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#cfd8c2"; g.font = `bold 72px ${SERIF}`; g.fillText("B", 520, 524);
    g.fillStyle = "#2e6b45"; g.font = `bold 52px "Courier New", monospace`; g.textBaseline = "alphabetic";
    g.fillText("MB 20417706 C", 470, 330); g.fillText("MB 20417706 C", W - 470, H - 225);
    g.fillStyle = "#14281c"; g.font = `bold 120px ${SERIF}`; g.fillText("20", W - 330, H - 300);
  });
  const back = canvasTexture(W, H, (g) => {
    base(g);
    g.fillStyle = "#14281c"; g.textAlign = "center"; g.textBaseline = "alphabetic";
    g.font = `bold 66px ${SERIF}`; g.fillText("THE UNITED STATES OF AMERICA", W / 2, 150);
    g.font = `italic bold 44px ${SERIF}`; g.fillText("IN GOD WE TRUST", W / 2, 215);
    g.font = `bold 92px ${SERIF}`; g.fillText("TWENTY DOLLARS", W / 2, H - 95);
    // the house: columns, portico, lawn
    const cx = W / 2, by = 610;
    g.fillStyle = "#2b4d38";
    g.fillRect(cx - 420, by - 210, 840, 210);
    g.fillStyle = "#c9d3bd"; for (let i = 0; i < 9; i++) g.fillRect(cx - 360 + i * 90, by - 200, 30, 190);
    g.fillStyle = "#1f3a2a"; g.beginPath(); g.moveTo(cx - 450, by - 205); g.lineTo(cx, by - 330); g.lineTo(cx + 450, by - 205); g.fill();
    g.fillRect(cx - 470, by - 220, 940, 20);
    g.fillStyle = "rgba(44,90,62,0.55)"; g.fillRect(cx - 600, by, 1200, 70);
    g.strokeStyle = "#1f4a32"; g.lineWidth = 6; g.strokeRect(cx - 640, 260, 1280, 450);
    g.fillStyle = "#14281c"; g.font = `bold 120px ${SERIF}`; g.fillText("20", 330, H - 300); g.fillText("20", W - 330, H - 300);
  });
  return { front, back };
}
let billTex = null;
/** Real $20 bill photos (US20-front.jpg / US20-back.jpg, Wikimedia Commons, public domain). Await once before makeBill(). */
export async function loadBillPhotos() {
  const L = new THREE.TextureLoader();
  const [f, b] = await Promise.all(["tex-us20-front.jpg", "tex-us20-back.jpg"].map((n) => L.loadAsync(new URL("./" + n, import.meta.url).href)));
  for (const t of [f, b]) { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; }
  billTex = { front: f, back: b, photo: true };
}
/** US-style $20 bill, long side along +Y, gripped short end at the origin (a little of it inside the fist). Printed both sides. */
export function makeBill() {
  if (!billTex) billTex = billTextures();
  const L = 0.156, Wd = 0.066, inFist = 0.022;
  const geo = new THREE.PlaneGeometry(L, Wd, 16, 4);
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i);
    const u = (x + L / 2) / L;                                     // 0 at the gripped end
    p.setXYZ(i, -y, u * L - inFist, 0.012 * u * u - 0.004 * Math.cos((y / Wd) * Math.PI));   // long axis -> +Y, slight bend + cupping
  }
  geo.computeVertexNormals();
  const backTex = billTex.back.clone(); backTex.needsUpdate = true; backTex.repeat.x = -1; backTex.offset.x = 1;   // reads correctly from behind
  const g = new THREE.Group(); g.name = "bill20";
  const pv = new THREE.Group(); g.add(pv);
  const tint = billTex.photo ? "#f2f2f2" : "#c2c2c2";
  pv.add(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: billTex.front, color: tint, roughness: 0.8, side: THREE.FrontSide })));
  pv.add(new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: backTex, color: tint, roughness: 0.8, side: THREE.BackSide })));
  // for hands.hold(..., { mode: "pinch" }): pinched short edge at y = -inFist, far edge at y = L - inFist, sheet centre line z
  g.userData.pinch = { edge: -inFist, far: L - inFist, depth: 0.013, width: Wd, midZ: -0.0039, farZ: 0.008, thick: 0.0015 };
  return selfOrient(shadowed(g), pv, new THREE.Vector3(0, 0, 1), toCamera);
}

/* ---------------------------------------------------------------- wallet */
/** Brown leather bi-fold wallet (closed), long side along +Y, origin at its centre; a bill peeks out of the top. */
export function makeWallet() {
  const W = 0.088, H = 0.11, T = 0.016;
  const tex = canvasTexture(512, 640, (g, w, h) => {
    g.fillStyle = "#6b3f22"; g.fillRect(0, 0, w, h);
    const r = rng(21);
    for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "30,15,5" : "160,110,70"},${0.05 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 2 + r() * 3, 1 + r() * 2); }
    g.strokeStyle = "#d9b98a"; g.lineWidth = 4; g.setLineDash([12, 9]); g.strokeRect(26, 26, w - 52, h - 52);
    g.setLineDash([]); g.strokeStyle = "rgba(20,10,4,0.5)"; g.lineWidth = 3; g.strokeRect(14, 14, w - 28, h - 28);
  });
  tex.colorSpace = THREE.SRGBColorSpace;
  const geo = new RoundedBoxGeometry(W, H, T, 3, 0.006);
  const leather = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.62, color: "#ffffff" });
  const g = new THREE.Group(); g.name = "wallet";
  const pv = new THREE.Group(); g.add(pv);
  pv.add(new THREE.Mesh(geo, leather));
  // fold seam down one long side and a peeking banknote
  const seam = new THREE.Mesh(new THREE.CylinderGeometry(T * 0.52, T * 0.52, H * 0.96, 12, 1, false, 0, Math.PI), new THREE.MeshStandardMaterial({ color: "#5a331b", roughness: 0.6 }));
  seam.rotation.y = -Math.PI / 2; seam.position.x = -W / 2 + 0.002; pv.add(seam);
  const note = new THREE.Mesh(new THREE.BoxGeometry(W * 0.8, 0.02, 0.003), new THREE.MeshStandardMaterial({ color: "#a9b99a", roughness: 0.8 }));
  note.position.set(0.004, H / 2 - 0.004, 0.0); note.rotation.z = 0.04; pv.add(note);
  // hands.hold() seats it flat in the palm with the fingers wrapped over its top edge (mode "palm"); pass { mode: "stick" } for the old fist grip
  g.userData.grip = "palm"; g.userData.box = [W, H, T];
  return selfOrient(shadowed(g), pv, new THREE.Vector3(0, 0, 1), toCamera);
}

/* ---------------------------------------------------------------- chalk */
/** White chalk stick 0.08 m x 0.012 m along +Y, origin at the gripped end, worn rounded tip at +Y. */
export function makeChalk() {
  const r = 0.006, L = 0.08;
  const pts = [[0, 0], [r * 0.9, 0], [r, 0.0015], [r, L - 0.008], [r * 0.85, L - 0.004], [r * 0.55, L - 0.001], [0, L]].map(([x, y]) => new THREE.Vector2(x, y));
  const geo = new THREE.LatheGeometry(pts, 14);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#f4f2ec", roughness: 1, emissive: "#202020" }));
  m.name = "chalk";
  m.userData.length = L; m.userData.radius = r;      // for hands.hold(..., { mode: "pencil" })
  return shadowed(m);
}

/* ---------------------------------------------------------------- bouquet */
function roseGeometry(R, seed) {
  const r = rng(seed), parts = [];
  const bud = new THREE.SphereGeometry(R * 0.36, 10, 8); bud.scale(1, 1.25, 1); bud.translate(0, R * 0.15, 0); parts.push(bud);
  const rings = [[4, 0.5, 0.18, 0.42], [5, 0.72, 0.28, 0.42], [6, 0.92, 0.4, 0.4], [7, 1.0, 0.55, 0.36]];
  rings.forEach(([n, rad, theta0, thetaLen], k) => {
    for (let i = 0; i < n; i++) {
      const phi = (i / n) * Math.PI * 2 + k * 0.7 + r() * 0.4;
      const petal = new THREE.SphereGeometry(R * rad, 7, 4, phi, (Math.PI * 2 / n) * 1.35, theta0 * Math.PI, thetaLen * Math.PI);
      petal.translate(0, -R * rad * Math.cos(theta0 * Math.PI) * 0.55 + R * 0.12, 0);
      parts.push(petal);
    }
  });
  return mergeGeometries(parts.map((p) => p.toNonIndexed()));
}
/** Bridal bouquet: white roses, greenery, baby's breath and a satin ribbon. Grip at the origin, flowers on top, stems below. */
export function makeBouquet() {
  const g = new THREE.Group(); g.name = "bouquet";
  const petal = new THREE.MeshStandardMaterial({ color: "#ece6da", roughness: 0.82, side: THREE.DoubleSide });
  const blush = new THREE.MeshStandardMaterial({ color: "#ecd6cd", roughness: 0.82, side: THREE.DoubleSide });
  const leafMat = new THREE.MeshStandardMaterial({ color: "#3f6b3a", roughness: 0.6, side: THREE.DoubleSide });
  const euc = new THREE.MeshStandardMaterial({ color: "#7d9a86", roughness: 0.7, side: THREE.DoubleSide });
  const stemMat = new THREE.MeshStandardMaterial({ color: "#5d7d3a", roughness: 0.7 });
  const ribbon = new THREE.MeshPhysicalMaterial({ color: "#fbf8f2", roughness: 0.35, sheen: 1, sheenColor: new THREE.Color("#ffffff") });
  const roseA = roseGeometry(0.026, 1), roseB = roseGeometry(0.023, 2);
  const C = new THREE.Vector3(0, 0.07, 0), domeR = 0.075;
  const up = new THREE.Vector3(0, 1, 0);
  const place = (mesh, polar, az, rOut = domeR) => {
    const n = new THREE.Vector3(Math.sin(polar) * Math.cos(az), Math.cos(polar), Math.sin(polar) * Math.sin(az));
    mesh.position.copy(C).addScaledVector(n, rOut);
    mesh.quaternion.setFromUnitVectors(up, n);
    g.add(mesh); return n;
  };
  place(new THREE.Mesh(roseA, petal), 0, 0);
  for (let i = 0; i < 6; i++) place(new THREE.Mesh(i % 3 === 1 ? roseB : roseA, i % 3 === 1 ? blush : petal), 0.55, i * Math.PI / 3 + 0.2);
  for (let i = 0; i < 9; i++) place(new THREE.Mesh(i % 2 ? roseB : roseA, i % 4 === 2 ? blush : petal), 1.05, i * Math.PI * 2 / 9, domeR * 0.95);
  // leaves and eucalyptus between and under the roses
  const leafGeo = new THREE.SphereGeometry(0.03, 8, 4); leafGeo.scale(0.42, 1, 0.08); leafGeo.translate(0, 0.03, 0);
  const eucGeo = new THREE.CircleGeometry(0.008, 10);
  for (let i = 0; i < 12; i++) {
    const az = i * Math.PI * 2 / 12 + 0.15, n = place(new THREE.Mesh(leafGeo, leafMat), 1.42, az, domeR * 0.92);
    g.children[g.children.length - 1].rotateY(0.5);
    // a eucalyptus sprig: a few round leaves along a short curve
    for (let k = 0; k < 3; k++) {
      const e = new THREE.Mesh(eucGeo, euc);
      e.position.copy(C).addScaledVector(n, domeR * (0.9 + k * 0.12)).add(new THREE.Vector3(0, -0.01 * k, 0));
      e.lookAt(e.position.clone().add(n)); e.rotateX(0.6 + k * 0.2); g.add(e);
    }
  }
  // baby's breath
  const dots = [], r = rng(7);
  for (let i = 0; i < 70; i++) {
    const polar = 0.2 + r() * 1.2, az = r() * Math.PI * 2, rr = domeR * (1.05 + r() * 0.25);
    const s = new THREE.SphereGeometry(0.0022, 5, 4);
    s.translate(C.x + Math.sin(polar) * Math.cos(az) * rr, C.y + Math.cos(polar) * rr, C.z + Math.sin(polar) * Math.sin(az) * rr);
    dots.push(s);
  }
  g.add(new THREE.Mesh(mergeGeometries(dots), new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.7 })));
  // stems: a bundle converging at the grip
  const stems = [];
  for (let i = 0; i < 13; i++) {
    const a = i * 2.4, rad = 0.004 + (i % 4) * 0.004;
    const top = new THREE.Vector3(Math.cos(a) * rad * 1.5, 0.065, Math.sin(a) * rad * 1.5), bot = new THREE.Vector3(Math.cos(a) * rad * 0.9, -0.16 - (i % 3) * 0.008, Math.sin(a) * rad * 0.9);
    const cyl = new THREE.CylinderGeometry(0.0032, 0.0035, top.distanceTo(bot), 6);
    cyl.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, top.clone().sub(bot).normalize()));
    cyl.translate((top.x + bot.x) / 2, (top.y + bot.y) / 2, (top.z + bot.z) / 2);
    stems.push(cyl);
  }
  g.add(new THREE.Mesh(mergeGeometries(stems), stemMat));
  // satin ribbon wrap with a bow and two tails
  const wrap = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.02, 0.09, 18), ribbon); wrap.position.y = -0.015; g.add(wrap);
  const loopGeo = new THREE.TorusGeometry(0.014, 0.004, 6, 14); loopGeo.scale(1.3, 0.8, 0.6);
  for (const s of [-1, 1]) {
    const loop = new THREE.Mesh(loopGeo, ribbon); loop.position.set(s * 0.016, 0.012, 0.022); loop.rotation.z = s * 0.3; g.add(loop);
    const tail = new THREE.Mesh(new THREE.PlaneGeometry(0.012, 0.09), new THREE.MeshPhysicalMaterial({ color: "#fbf8f2", roughness: 0.35, sheen: 1, side: THREE.DoubleSide }));
    tail.position.set(s * 0.01, -0.035, 0.024); tail.rotation.set(0.15, 0, s * 0.18); g.add(tail);
  }
  const knot = new THREE.Mesh(new THREE.SphereGeometry(0.0065, 8, 6), ribbon); knot.position.set(0, 0.012, 0.024); g.add(knot);
  return gripInFist(shadowed(g));
}

/* ---------------------------------------------------------------- cane */
/** Old man's wooden walking cane, 0.9 m. Origin = top of the crook (where the fist closes); crook bar along +Z, shaft down -Y. */
export function makeCane({ length = 0.9 } = {}) {
  const R = 0.045, rTube = 0.012;
  const wood = new THREE.MeshStandardMaterial({ color: "#5a361c", roughness: 0.42, metalness: 0.0 });
  const g = new THREE.Group(); g.name = "cane";
  const crook = new THREE.Mesh(new THREE.TorusGeometry(R, rTube, 10, 22, Math.PI), wood);
  crook.rotation.y = Math.PI / 2; crook.position.y = -R; g.add(crook);     // arc from (z=-R) over the top (origin) to (z=+R)
  const hook = new THREE.Mesh(new THREE.CylinderGeometry(rTube * 0.95, rTube, 0.025, 10), wood); hook.position.set(0, -R - 0.012, R); g.add(hook);
  const hookEnd = new THREE.Mesh(new THREE.SphereGeometry(rTube * 0.95, 10, 8), wood); hookEnd.position.set(0, -R - 0.025, R); g.add(hookEnd);
  const shaftLen = length - R - 0.025;
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(rTube, rTube * 0.85, shaftLen, 10), wood); shaft.position.set(0, -R - shaftLen / 2, -R); g.add(shaft);
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(rTube * 1.18, rTube * 1.18, 0.018, 14), new THREE.MeshStandardMaterial({ color: "#c9a24a", metalness: 0.9, roughness: 0.3 }));
  collar.position.set(0, -R - 0.012, -R); g.add(collar);
  const tip = new THREE.Mesh(new THREE.CylinderGeometry(rTube * 1.05, rTube * 1.15, 0.03, 12), new THREE.MeshStandardMaterial({ color: "#151515", roughness: 0.9 }));
  tip.position.set(0, -length + 0.015, -R); g.add(tip);
  return shadowed(g);
}

/* ---------------------------------------------------------------- books */
function spineTexture(title, sub, bg, fg) {
  return canvasTexture(192, 1152, (g, w, h) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    speckle(g, w, h, title.length, 600, "rgba(0,0,0,0.08)", 3);
    g.fillStyle = fg; g.fillRect(0, 60, w, 10); g.fillRect(0, 82, w, 4); g.fillRect(0, h - 70, w, 10); g.fillRect(0, h - 92, w, 4);
    g.save(); g.translate(w / 2, h / 2); g.rotate(Math.PI / 2);
    g.textAlign = "center"; g.textBaseline = "middle";
    g.font = `bold 76px ${SERIF}`; g.fillText(title, -40, -8);
    g.font = `40px ${SERIF}`; g.fillText(sub, 360, 0);
    g.restore();
  });
}
/** Three law textbooks carried at the side, gripped by their top edge. Built for mode "stick": the grip axis +Y runs along the
 *  top edge (spines at the +Y / index-finger end, so they face forward when the arm hangs); the stack rolls itself to hang down. */
export function makeBooks() {
  const out = new THREE.Group(); out.name = "books";
  const pv = new THREE.Group(); out.add(pv);
  const g = new THREE.Group(); g.rotation.x = -Math.PI / 2; pv.add(g);   // stack built hanging down -Y with spines +Z, turned so spines -> +Y, hang -> +Z
  const pageTex = canvasTexture(256, 256, (c, w, h) => { c.fillStyle = "#efe8d6"; c.fillRect(0, 0, w, h); c.strokeStyle = "rgba(120,100,70,0.25)"; for (let i = 0; i < w; i += 3) { c.beginPath(); c.moveTo(i, 0); c.lineTo(i, h); c.stroke(); } });
  const pages = new THREE.MeshStandardMaterial({ map: pageTex, roughness: 0.9 });
  const BOOKS = [
    { t: 0.042, title: "CONTRACT LAW", sub: "8th ed.", bg: "#7a1d22", fg: "#e2c063", dy: 0.0 },
    { t: 0.036, title: "CRIMINAL LAW", sub: "Cases", bg: "#1f3557", fg: "#e7d9b0", dy: -0.012 },
    { t: 0.048, title: "CONSTITUTIONAL LAW", sub: "Vol. II", bg: "#2f4a2c", fg: "#e2c063", dy: -0.004 }
  ];
  const Hb = 0.24, Wb = 0.17, cover = 0.003;
  const total = BOOKS.reduce((s, b) => s + b.t, 0);
  let x = -total / 2;
  BOOKS.forEach((b, i) => {
    const book = new THREE.Group();
    const coverMat = new THREE.MeshStandardMaterial({ color: b.bg, roughness: 0.55 });
    const spine = new THREE.MeshStandardMaterial({ map: spineTexture(b.title, b.sub, b.bg, b.fg), roughness: 0.5 });
    const block = new THREE.Mesh(new THREE.BoxGeometry(b.t - cover * 2, Hb - 0.008, Wb - 0.006), pages); block.position.z = -0.003; book.add(block);
    for (const s of [-1, 1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(cover, Hb, Wb), coverMat); c.position.x = s * (b.t / 2 - cover / 2); book.add(c); }
    const sp = new THREE.Mesh(new THREE.BoxGeometry(b.t, Hb, cover), [coverMat, coverMat, coverMat, coverMat, spine, coverMat]); sp.position.z = Wb / 2 - cover / 2; book.add(sp);
    book.position.set(x + b.t / 2, -Hb / 2 + 0.04 + b.dy, (i - 1) * 0.006);
    book.rotation.z = (i - 1) * 0.015;
    x += b.t;
    g.add(book);
  });
  return selfOrient(shadowed(out), pv, new THREE.Vector3(0, 0, 1), downward);
}

/* ---------------------------------------------------------------- face accessories */
// The current face frame of an actor: eye positions, eye midpoint, the face's axes (right = +X, up = +Y, forward = +Z at load)
// and scale, all in world space for the current pose. Built from the glint dots buildFace attached to the head.
function faceFrame(actor) {
  actor.root.updateMatrixWorld(true);
  const k = actor.height / 1.75, d0 = actor.faceDebug?.d ?? 0.09 * k;
  const q = new THREE.Quaternion(), s = new THREE.Vector3();
  let eyes;
  if (actor.faceParts && actor.faceParts.length >= 2) {
    const dot = actor.faceParts[0];
    dot.getWorldQuaternion(q); dot.getWorldScale(s);
    const off = new THREE.Vector3(-d0 * 0.06, d0 * 0.05, 0.007 * k).multiplyScalar(s.x).applyQuaternion(q);
    eyes = actor.faceParts.slice(0, 2).map((p) => p.getWorldPosition(new THREE.Vector3()).sub(off));
  } else {
    actor.root.getWorldQuaternion(q); actor.root.getWorldScale(s);
    const c = actor.headCenter(new THREE.Vector3()).add(new THREE.Vector3(0, 0.01 * k, 0.05 * k).applyQuaternion(q));
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(q).multiplyScalar(d0 / 2);
    eyes = [c.clone().add(right), c.clone().sub(right)];
  }
  const right = new THREE.Vector3(1, 0, 0).applyQuaternion(q), up = new THREE.Vector3(0, 1, 0).applyQuaternion(q), fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(q);
  if (eyes[0].clone().sub(eyes[1]).dot(right) < 0) eyes.reverse();      // eyes[0] = +X side
  const mid = eyes[0].clone().add(eyes[1]).multiplyScalar(0.5);
  const meshes = { skin: [], all: [] };
  actor.model.traverse((c) => { if (!c.isMesh || !c.geometry) return; const n = c.material?.name || ""; if (/^Skin/.test(n) || /^Eye/.test(n)) meshes.skin.push(c); if (!/Eye/.test(n)) meshes.all.push(c); });
  for (const m of [...meshes.skin, ...meshes.all]) if (m.isSkinnedMesh) m.computeBoundingSphere();
  const ray = new THREE.Raycaster();
  // distance along `dir` from p (world) to the first surface hit coming from outside, or null
  const surface = (p, dir, list, reach = 0.5) => {
    ray.set(p.clone().addScaledVector(dir, reach), dir.clone().negate()); ray.far = reach * 2;
    const h = ray.intersectObjects(list, false)[0];
    return h ? reach - h.distance : null;   // signed offset of the surface from p along dir
  };
  return { k, d: d0 * s.x, scale: s.x, q, eyes, mid, right, up, fwd, meshes, surface };
}
// build `group` in face units (x right, y up, z forward, origin at the eye midpoint), then attach it to `bone`
function attachInFaceFrame(actor, F, group, origin, bone) {
  group.position.copy(origin); group.quaternion.copy(F.q); group.scale.setScalar(F.scale);
  group.updateMatrixWorld(true);
  (bone || actor.head).attach(group);
  return group;
}

/** Round wire (or horn-rimmed: round=false) glasses on the actor's head bone, lenses in front of the eyes. Returns the group. */
export function addGlasses(actor, { color = null, round = true, lensTint = "#cfe3ff" } = {}) {
  if (!actor.head) return null;
  const F = faceFrame(actor), d = F.d / F.scale, k = F.k;   // d, sizes in face units (scale applied by the group)
  // how far forward the face reaches around the eyes (eyes, brow, nose bridge, cheeks), so the lenses float just in front
  let front = 0.01 * k;
  // (the nose itself is skipped: it passes between the lenses under the bridge)
  for (const [ox, oy] of [[0.5, 0], [-0.5, 0], [0.4, 0.38], [-0.4, 0.38], [0.6, 0.3], [-0.6, 0.3], [0.5, -0.35], [-0.5, -0.35], [0.85, 0], [-0.85, 0]]) {
    const p = F.mid.clone().addScaledVector(F.right, ox * F.d).addScaledVector(F.up, oy * F.d);
    const z = F.surface(p, F.fwd, F.meshes.skin);
    if (z !== null) front = Math.max(front, z / F.scale);
  }
  const bridgeZ = (() => { const z = F.surface(F.mid, F.fwd, F.meshes.skin); return z === null ? front : z / F.scale; })();
  // head half-width at the temples (including hair) and the depth of the ears
  let half = d * 1.15;
  for (const s of [1, -1]) {
    const p = F.mid.clone().addScaledVector(F.fwd, -0.05 * k * F.scale);
    const z = F.surface(p, F.right.clone().multiplyScalar(s), F.meshes.all);
    if (z !== null) half = Math.max(half, z / F.scale);
  }
  const R = d * (round ? 0.36 : 0.37), tube = round ? d * 0.026 : d * 0.05;
  const lensZ = front + tube + 0.004 * k;
  const frameMat = new THREE.MeshStandardMaterial(round
    ? { color: color ?? "#c8a24e", metalness: 0.95, roughness: 0.25 }
    : { color: color ?? "#2a1a12", metalness: 0.1, roughness: 0.35 });
  const g = new THREE.Group(); g.name = "glasses";
  const lensGlass = new THREE.MeshPhysicalMaterial({ color: lensTint, transparent: true, opacity: 0.08, roughness: 0.25, metalness: 0, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 0.3 });
  const cx = d / 2;
  for (const s of [1, -1]) {
    let rim;
    if (round) rim = new THREE.TorusGeometry(R, tube, 8, 36);
    else {   // soft rounded-square horn rim
      const pts = [];
      for (let i = 0; i < 40; i++) { const a = (i / 40) * Math.PI * 2, c = Math.cos(a), sn = Math.sin(a); const e = 2 / 3.2; pts.push(new THREE.Vector3(Math.sign(c) * Math.pow(Math.abs(c), e) * R * 1.08, Math.sign(sn) * Math.pow(Math.abs(sn), e) * R * 0.86, 0)); }
      rim = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 48, tube, 8, true);
    }
    const m = new THREE.Mesh(rim, frameMat); m.position.set(s * cx, 0, lensZ); g.add(m);
    const lens = new THREE.Mesh(new THREE.CircleGeometry(R * (round ? 0.98 : 1.02), 32), lensGlass); lens.position.set(s * cx, 0, lensZ - 0.0005); if (!round) lens.scale.set(1.06, 0.84, 1); lens.renderOrder = 2; g.add(lens);
    // hinge + temple arm back to the ear, bending down behind it
    const hx = s * (cx + R * (round ? 1 : 1.08)), earZ = -0.075 * k, earX = s * Math.max(half + tube * 0.5, Math.abs(hx) * 0.98);
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(hx, R * 0.25, lensZ), new THREE.Vector3(hx + s * tube * 1.5, R * 0.25, lensZ - 0.01 * k),
      new THREE.Vector3(earX, R * 0.2, lensZ - 0.035 * k), new THREE.Vector3(earX, R * 0.12, earZ), new THREE.Vector3(earX * 0.97, -R * 0.35, earZ - 0.02 * k)
    ]);
    g.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 24, tube * (round ? 0.8 : 0.6), 6, false), frameMat));
    if (!round) { const hinge = new THREE.Mesh(new THREE.BoxGeometry(tube * 1.6, tube * 2.4, tube * 2.5), frameMat); hinge.position.set(hx, R * 0.25, lensZ - 0.003 * k); g.add(hinge); }
    // nose pad resting on the bridge
    const pad = new THREE.Mesh(new THREE.SphereGeometry(d * 0.03, 6, 5), new THREE.MeshStandardMaterial({ color: "#e8e4dc", transparent: true, opacity: 0.6, roughness: 0.2 }));
    pad.position.set(s * (cx - R * 0.78), -R * 0.42, Math.max(bridgeZ + d * 0.03, lensZ - 0.012 * k)); g.add(pad);
  }
  // bridge arcing over the nose
  const bx = cx - R * (round ? 0.98 : 1.05);
  const bz = Math.max(lensZ, bridgeZ + tube * 1.5);   // the bridge clears the nose
  const bridge = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(-bx, R * 0.2, lensZ), new THREE.Vector3(0, R * 0.55, bz + 0.002 * k), new THREE.Vector3(bx, R * 0.2, lensZ)), 12, tube * 0.9, 6, false);
  g.add(new THREE.Mesh(bridge, frameMat));
  if (!round) { const brow = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(new THREE.Vector3(-bx, R * 0.6, lensZ + 0.001), new THREE.Vector3(0, R * 0.68, lensZ + 0.002 * k), new THREE.Vector3(bx, R * 0.6, lensZ + 0.001)), 10, tube * 0.7, 6, false); g.add(new THREE.Mesh(brow, frameMat)); }
  g.traverse((c) => { if (c.isMesh) { c.castShadow = c.material !== lensGlass; c.frustumCulled = false; } });
  return attachInFaceFrame(actor, F, g, F.mid);
}

/** A bushy moustache under the nose and above the mouth mesh (the mouth stays visible when it opens). Returns the group. */
export function addMoustache(actor, color = "#e4e0d8") {
  if (!actor.head) return null;
  const F = faceFrame(actor), d = F.d / F.scale, k = F.k;
  const mouthW = actor.mouth ? actor.mouth.getWorldPosition(new THREE.Vector3()) : F.mid.clone().addScaledVector(F.up, -1.18 * F.d);
  // mouth in face units relative to the eye midpoint
  const rel = mouthW.clone().sub(F.mid), my = rel.dot(F.up) / F.scale;
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.95 });
  const g = new THREE.Group(); g.name = "moustache";
  const baseY = my + d * 0.31;                                   // centre line: just under the nose, above the mouth's top edge
  const r = rng(31);
  const droop = (u) => -u * u * d * 0.15 + d * 0.01 * (1 - u);
  // face depth along the moustache line, sampled by ray casts so the lobes hug the face
  const NS = 6, zs = [];
  for (let i = 0; i <= NS; i++) {
    const u = i / NS, x = d * (0.02 + u * 0.42), y = baseY + droop(u);
    let z = null;
    for (const s of [1, -1]) {
      const p = F.mid.clone().addScaledVector(F.right, s * x * F.scale).addScaledVector(F.up, y * F.scale);
      const h = F.surface(p, F.fwd, F.meshes.skin);
      if (h !== null) z = Math.max(z ?? -1, h / F.scale);
    }
    zs.push(z);
  }
  for (let i = 0; i <= NS; i++) if (zs[i] === null) zs[i] = zs.find((v) => v !== null) ?? d * 0.6;
  const zAt = (u) => { const f = Math.min(NS - 1e-6, Math.max(0, u * NS)), i = Math.floor(f); return zs[i] + (zs[i + 1] - zs[i]) * (f - i); };
  // two drooping walrus lobes: sculpted ellipsoids, tapering outward, with combed hair ridges and a ragged lower edge
  for (const s of [1, -1]) {
    const geo = new THREE.SphereGeometry(1, 32, 14), p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const px = p.getX(i), py = p.getY(i), pz = p.getZ(i);
      const u = (px + 1) / 2, taper = 1 - 0.55 * Math.pow(u, 1.5);
      let Y = baseY + droop(u) + py * d * 0.135 * taper;
      if (py < -0.3) Y -= d * 0.014 * (0.5 + 0.5 * Math.sin(px * 53 + 1.7)) * (-py);
      let Z = zAt(u) - d * 0.015 + ((pz + 1) / 2) * d * 0.11 * taper;
      if (pz > 0) Z += pz * d * 0.009 * Math.sin(px * 34 + py * 5);
      p.setXYZ(i, s * d * (-0.01 + u * 0.45), Y, Z);
    }
    if (s < 0) { const ix = geo.index.array; for (let t = 0; t < ix.length; t += 3) { const a = ix[t]; ix[t] = ix[t + 2]; ix[t + 2] = a; } }
    geo.computeVertexNormals();
    g.add(new THREE.Mesh(geo, mat));
  }
  // loose strands poking out along the lower edge for bushiness
  const strand = new THREE.ConeGeometry(d * 0.011, d * 0.07, 4);
  for (let i = 0; i < 44; i++) {
    const v = (i / 43) * 2 - 1, s = Math.sign(v) || 1, u = Math.min(1, Math.abs(v) * 1.02);
    const x = s * d * (0.015 + u * 0.43), y = baseY + droop(u) - d * 0.12 * (1 - 0.55 * Math.pow(u, 1.5));
    const m = new THREE.Mesh(strand, mat);
    m.position.set(x, y, zAt(u) + d * 0.045 * (1 - 0.5 * u));
    m.rotation.z = Math.PI + s * (0.1 + u * 0.6) + (r() - 0.5) * 0.35;
    m.rotation.x = -0.3;
    g.add(m);
  }
  g.traverse((c) => { if (c.isMesh) { c.castShadow = true; c.frustumCulled = false; } });
  return attachInFaceFrame(actor, F, g, F.mid);
}

/** A small bow tie at the collar, attached to the neck bone (or opts.bone). Returns the group. */
export function addBowtie(actor, color = "#7a1d2a", { bone = null } = {}) {
  const target = bone || actor.neck || actor.chest; if (!target) return null;
  actor.root.updateMatrixWorld(true);
  const k = actor.height / 1.75;
  const q = actor.root.getWorldQuaternion(new THREE.Quaternion()), sc = actor.root.getWorldScale(new THREE.Vector3()).x;
  const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(q), up = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
  const neckP = target.getWorldPosition(new THREE.Vector3());
  // the collar: a bit below the neck joint, on the front surface of the body
  const meshes = []; actor.model.traverse((c) => { if (c.isMesh && !/Eye/.test(c.material?.name || "")) { meshes.push(c); if (c.isSkinnedMesh) c.computeBoundingSphere(); } });
  const p = neckP.clone().addScaledVector(up, -0.035 * k * sc);
  const ray = new THREE.Raycaster(p.clone().addScaledVector(fwd, 0.5), fwd.clone().negate(), 0, 1);
  const hit = ray.intersectObjects(meshes, false)[0];
  const pos = hit ? hit.point.clone().addScaledVector(fwd, 0.008 * k * sc) : p.addScaledVector(fwd, 0.07 * k * sc);
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.5 });
  const g = new THREE.Group(); g.name = "bowtie";
  const wing = new THREE.ConeGeometry(0.022 * k, 0.04 * k, 4, 1); wing.rotateY(Math.PI / 4); wing.scale(1, 1, 0.45);
  for (const s of [1, -1]) { const w = new THREE.Mesh(wing, mat); w.rotation.z = s * Math.PI / 2; w.position.x = s * 0.02 * k; g.add(w); }
  const knot = new THREE.Mesh(new RoundedBoxGeometry(0.014 * k, 0.016 * k, 0.012 * k, 2, 0.003 * k), mat); knot.position.z = 0.002 * k; g.add(knot);
  g.position.copy(pos); g.quaternion.copy(q); g.scale.setScalar(sc);
  g.updateMatrixWorld(true);
  target.attach(g);
  return shadowed(g);
}

/* ---------------------------------------------------------------- upright grip helper
   hands.hold(mode "upright") puts the prop at the hands' fist centre (which sits on the curled fingers) with only a yaw.
   For a bundle of stems that reads as "floating next to the hand", so the bouquet re-seats itself after every update: it finds
   the nearest hand of any actor, moves into the hollow of that fist and runs its stems along the knuckle line (flowers up).
   Disable with prop.userData.autoGrip = false. */
const _hb = { c: new THREE.Vector3(), a: new THREE.Vector3(), b: new THREE.Vector3(), q: new THREE.Quaternion(), pq: new THREE.Quaternion() };
function gripInFist(group) {
  group.userData.autoGrip = true;
  group.updateMatrixWorld = function (force) {
    THREE.Object3D.prototype.updateMatrixWorld.call(this, force);
    if (!this.userData.autoGrip || !this.parent) return;
    let root = this; while (root.parent) root = root.parent;
    const here = this.getWorldPosition(_hb.a);
    let best = null, bd = 0.2;
    root.traverse((o) => { if (o.isBone && /^Middle2[LR]$/.test(o.name)) { const dd = o.getWorldPosition(_hb.b).distanceTo(here); if (dd < bd) { bd = dd; best = o; } } });
    if (!best) return;
    const side = best.name.slice(-1), hand = best.parent?.parent; if (!hand) return;
    const bone = (n) => hand.getObjectByName(n + side);
    const parts = ["Middle1", "Middle2", "Middle3", "Index2", "Ring2"].map(bone).filter(Boolean);
    const ix = bone("Index2"), px = bone("Pinky2"); if (!ix || !px || parts.length < 3) return;
    const c = _hb.c.set(0, 0, 0); for (const p of parts) c.add(p.getWorldPosition(_hb.b)); c.multiplyScalar(1 / parts.length);
    const axis = ix.getWorldPosition(_hb.a).sub(px.getWorldPosition(_hb.b)).normalize();
    if (axis.y < 0) axis.negate();
    axis.lerp(new THREE.Vector3(0, 1, 0), 0.35).normalize();                 // stems lean toward upright, like a real bouquet
    _hb.q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), axis);
    this.parent.updateWorldMatrix(true, false);
    this.parent.getWorldQuaternion(_hb.pq).invert();
    this.quaternion.copy(_hb.pq.multiply(_hb.q));
    this.position.copy(this.parent.worldToLocal(c.clone()));
    THREE.Object3D.prototype.updateMatrixWorld.call(this, true);
  };
  return group;
}
