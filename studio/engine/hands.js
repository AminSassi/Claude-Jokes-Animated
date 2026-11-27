// Natural hands for the Quaternius rigs (Wrist / Index1-4 / Middle1-4 / Ring1-4 / Pinky1-4 / Thumb1-3 bones).
//  - every visible character gets slightly relaxed, curled fingers instead of flat mannequin hands
//  - hold(actor, side, prop, opts): fingers close into a fist, the prop is seated inside the fist and,
//    for sticks, its long axis runs through the fist across the knuckles (optionally rolling the wrist so it points a chosen way)
//  - fingertip grips (opt-in modes, contact-checked against the hand's real skinned vertices):
//      "pencil": chalk/pen pinched by thumb + index (+ middle) tips, sticking out ~4.5 cm along aim; hold.tip(out) = writing tip
//      "pinch":  a bill/card pinched at one short edge between thumb pad and index pad, extending along aim, print toward face;
//                hold.grabPoint(out) / hold.farEnd(out); { seat: false } only shapes a receiving hand (handovers)
//      "palm":   a flat box (wallet) lying in the palm, fingers wrapped over its top edge, thumb across it (makeWallet's default)
// All of it is layered on top of the animation for one render and undone afterwards (the mixer skips bones that did not change,
// so permanent edits would accumulate).
import * as THREE from "three";

const FINGERS = ["Index", "Middle", "Ring", "Pinky"];
const JOINTS = [[2, 1.15], [3, 1.35], [4, 0.9]];   // [bone index, fist curl in radians]; the "1" bones sit inside the palm

export function createHands(actorsList, { relaxed = 0.28 } = {}) {
  const saved = [];
  const holds = [];
  const grips = new Map();                   // "key|side" -> curl override (0..1) set from the story, e.g. a guard gripping a shoulder
  const PQ = new THREE.Quaternion(), Q = new THREE.Quaternion(), AX = new THREE.Vector3();
  const tmp = Array.from({ length: 8 }, () => new THREE.Vector3());

  function rotateWorld(bone, axisW, angle, keep = true) {
    if (keep) saved.push([bone, bone.quaternion.clone()]);
    bone.parent.getWorldQuaternion(PQ);
    AX.copy(axisW).applyQuaternion(PQ.invert()).normalize();
    bone.quaternion.premultiply(Q.setFromAxisAngle(AX, angle));
    bone.updateMatrixWorld(true);
  }
  const wp = (bone, out) => bone.getWorldPosition(out);
  const has = (a, side) => a.bones["Index2" + side] && a.bones["Pinky2" + side] && a.bones["Middle2" + side] && a.bones["Middle3" + side];
  // across the knuckles, pointing to the index/thumb side
  const lateral = (a, side, out) => out.copy(wp(a.bones["Index2" + side], tmp[0])).sub(wp(a.bones["Pinky2" + side], tmp[1])).normalize();

  // which way is "closing"? fingertips move toward the thumb's root
  function curlSign(a, side) {
    const key = "_curl" + side;
    if (a[key]) return a[key];
    const m1 = a.bones["Middle2" + side], tip = a.bones["Middle4" + side] || a.bones["Middle3" + side], thumb = a.bones["Thumb3" + side] || a.bones["Thumb2" + side];
    const lat = lateral(a, side, new THREE.Vector3()), q0 = m1.quaternion.clone();
    const dist = (s) => { m1.quaternion.copy(q0); m1.updateMatrixWorld(true); rotateWorld(m1, lat, 0.7 * s, false); return wp(tip, tmp[2]).distanceTo(wp(thumb, tmp[3])); };
    const dp = dist(1), dn = dist(-1);
    m1.quaternion.copy(q0); m1.updateMatrixWorld(true);
    return (a[key] = dp < dn ? 1 : -1);
  }
  function curl(a, side, amount) {
    if (amount <= 0.001) return;
    const s = curlSign(a, side), lat = lateral(a, side, tmp[4]).clone();
    for (const f of FINGERS) for (const [j, ang] of JOINTS) { const b = a.bones[f + j + side]; if (b) rotateWorld(b, lat, ang * amount * s * (f === "Index" ? 0.92 : 1)); }
    // thumb wraps over the fingers
    const t2 = a.bones["Thumb2" + side], t3 = a.bones["Thumb3" + side];
    const fingerDir = tmp[5].copy(wp(a.bones["Middle3" + side], tmp[6])).sub(wp(a.bones["Middle2" + side], tmp[7])).normalize();
    if (t2) rotateWorld(t2, fingerDir, 0.55 * amount * s * (side === "R" ? 1 : -1));
    if (t3) rotateWorld(t3, fingerDir, 0.45 * amount * s * (side === "R" ? 1 : -1));
  }
  // roll/turn the wrist so the grip axis points along aimW (limited, like a real wrist)
  function aimWrist(a, side, aimW, maxAngle = 1.3) {
    const lat = lateral(a, side, tmp[4]).clone();
    const angle = Math.min(maxAngle, lat.angleTo(aimW));
    if (angle < 0.02) return;
    const axis = new THREE.Vector3().crossVectors(lat, aimW).normalize();
    rotateWorld(a.arms[side].hand, axis, angle);
  }
  // the hollow of the fist
  function fistCenter(a, side, out) {
    const B = a.bones;
    out.set(0, 0, 0);
    for (const n of ["Middle2", "Middle3", "Index3", "Ring3", "Middle4"]) out.add(wp(B[n + side] || B["Middle3" + side], tmp[0]));
    return out.multiplyScalar(1 / 5);
  }

  /**
   * opts.mode: "stick" (long axis through the fist), "hang" (dangles below the fist, stays upright), "upright" (sits on top of the fist)
   * opts.axis: the prop's long axis in its own space (default +Y); opts.slide: where along that axis the fist grips (prop units from its origin)
   * opts.aim: () => world direction the grip axis should point (rolls the wrist), or null; opts.curl: how tight the fist is
   * Fingertip modes (see the file header): "pencil" { aim, wrist, protrude, aimLimit, twistLimit }, "pinch" { aim, face, wrist, seat },
   * "palm" { box, inset }. A prop can name its default mode with prop.userData.grip (makeWallet: "palm").
   */
  function hold(actor, side, obj, opts = {}) {
    const h = { actor, side, obj, mode: opts.mode || obj.userData.grip || "stick", axis: (opts.axis || new THREE.Vector3(0, 1, 0)).clone().normalize(), slide: opts.slide ?? 0,
      aim: opts.aim || null, curl: opts.curl ?? 1, offset: opts.offset || new THREE.Vector3(), on: true };
    obj.matrixAutoUpdate = true;
    if (h.mode === "pencil" || h.mode === "pinch" || h.mode === "palm") initFine(h, opts);
    holds.push(h);
    return h;
  }
  // finger counting: count(actor, "L", 3) holds up index+middle+ring (thumb folded over the pinky); null clears
  const counts = new Map();
  const count = (actor, side, n) => { if (n == null) counts.delete(actor.name + "|" + side); else counts.set(actor.name + "|" + side, n); };
  function countPose(a, side, n) {
    const s = curlSign(a, side), lat = lateral(a, side, tmp[4]).clone();
    FINGERS.forEach((f, i) => {
      const amt = i < n ? 0.0 : 1.4;
      for (const [j, ang] of JOINTS) { const b = a.bones[f + j + side]; if (b) rotateWorld(b, lat, ang * amt * s); }
    });
    // thumb folds across the palm over the curled fingers
    const fingerDir = new THREE.Vector3().copy(wp(a.bones["Middle3" + side], tmp[6])).sub(wp(a.bones["Middle2" + side], tmp[7])).normalize();
    const sg = s * (side === "R" ? 1 : -1);
    if (a.bones["Thumb1" + side]) rotateWorld(a.bones["Thumb1" + side], lat, -0.6 * s);
    if (a.bones["Thumb2" + side]) rotateWorld(a.bones["Thumb2" + side], fingerDir, 1.15 * sg);
    if (a.bones["Thumb3" + side]) rotateWorld(a.bones["Thumb3" + side], fingerDir, 0.8 * sg);
  }
  const grip = (actor, side, amount) => { if (amount == null) grips.delete(actor.name + "|" + side); else grips.set(actor.name + "|" + side, amount); };

  const C = new THREE.Vector3(), L = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  function apply() {
    restore();
    const busy = new Set();
    for (const h of holds) {
      const a = h.actor, vis = h.on && a.root.visible && has(a, h.side);
      if (h.fine) {                                          // pencil / pinch: fingertip grips (see below)
        if (h.seat) h.obj.visible = vis;
        if (!vis) continue;
        busy.add(a.name + "|" + h.side);
        applyFine(h);
        continue;
      }
      h.obj.visible = vis;
      if (!vis) continue;
      busy.add(a.name + "|" + h.side);
      if (h.aim) aimWrist(a, h.side, h.aim(a));
      curl(a, h.side, h.curl);
      fistCenter(a, h.side, C);
      if (h.mode === "stick") {
        lateral(a, h.side, L);
        h.obj.quaternion.setFromUnitVectors(h.axis, L);
        h.obj.position.copy(C).addScaledVector(L, -h.slide * h.obj.scale.y).add(h.offset);
      } else {
        h.obj.quaternion.setFromAxisAngle(UP, a.root.rotation.y);
        h.obj.position.copy(C).add(h.offset);
      }
      h.obj.updateMatrixWorld(true);
    }
    for (const a of actorsList()) {
      if (!a.root.visible) continue;
      for (const side of ["R", "L"]) {
        const key = a.name + "|" + side;
        if (busy.has(key) || !has(a, side)) continue;
        if (counts.has(key)) { countPose(a, side, counts.get(key)); continue; }
        curl(a, side, grips.has(key) ? grips.get(key) : relaxed);
      }
    }
  }
  function restore() {
    while (saved.length) { const [b, q] = saved.pop(); b.quaternion.copy(q); }
    for (const h of holds) if (h._orientSaved !== undefined) { h.obj.userData.orient = h._orientSaved; h._orientSaved = undefined; }
  }

  /* ================================================================ fingertip grips: "pencil" and "pinch"
     These pose each finger joint explicitly and test contact against the character's real skinned vertices (bind-pose
     vertices of each hand bone, carried by that bone), so the prop touches the finger pads instead of floating or cutting
     through the palm. The finger solve only depends on the animation's finger pose, so it is cached per hold. */
  const FB = ["Wrist", "Thumb1", "Thumb2", "Thumb3"]; for (const f of FINGERS) for (let j = 1; j <= 4; j++) FB.push(f + j);
  const M4 = new THREE.Matrix4(), V = new THREE.Vector3(), V2 = new THREE.Vector3();
  // bind-pose vertices of every hand bone, in that bone's space: { boneName: [{ mesh, bone, pts }] }
  function clouds(a, side) {
    const key = "_clouds" + side; if (a[key]) return a[key];
    const want = new Set(FB.map((n) => n + side)), out = {};
    a.root.traverse((m) => {
      if (!m.isSkinnedMesh) return;
      const g = m.geometry, pos = g.attributes.position, si = g.attributes.skinIndex, sw = g.attributes.skinWeight, per = new Map();
      if (!si || !sw) return;
      for (let i = 0; i < pos.count; i++) {
        let bi = 0, bw = -1; for (let k = 0; k < 4; k++) { const w = sw.getComponent(i, k); if (w > bw) { bw = w; bi = si.getComponent(i, k); } }
        const bone = m.skeleton.bones[bi]; if (!bone || !want.has(bone.name)) continue;
        V.fromBufferAttribute(pos, i).applyMatrix4(m.bindMatrix).applyMatrix4(m.skeleton.boneInverses[bi]);
        if (!per.has(bi)) per.set(bi, []);
        per.get(bi).push(V.x, V.y, V.z);
      }
      for (const [bi, arr] of per) { const bone = m.skeleton.bones[bi]; (out[bone.name] ||= []).push({ mesh: m, bone, pts: new Float32Array(arr) }); }
    });
    return (a[key] = out);
  }
  // call cb(worldPoint) for every vertex carried by the named bones (names without side)
  function each(a, side, names, cb) {
    const C = clouds(a, side);
    for (const n of names) for (const e of C[n + side] || []) {
      M4.multiplyMatrices(e.mesh.matrixWorld, e.mesh.bindMatrixInverse).multiply(e.bone.matrixWorld);
      const p = e.pts;
      for (let i = 0; i < p.length; i += 3) { V.set(p[i], p[i + 1], p[i + 2]).applyMatrix4(M4); cb(V); }
    }
  }
  function nearest(a, side, names, point, out) { let best = Infinity; each(a, side, names, (v) => { const d = v.distanceToSquared(point); if (d < best) { best = d; if (out) out.copy(v); } }); return Math.sqrt(best); }
  function farthest(a, side, names, point, out) { let best = -1; each(a, side, names, (v) => { const d = v.distanceToSquared(point); if (d > best) { best = d; out.copy(v); } }); return out; }
  function centroid(a, side, names, out) { const c = new THREE.Vector3(); let n = 0; each(a, side, names, (v) => { c.add(v); n++; }); return out.copy(n ? c.multiplyScalar(1 / n) : c); }
  const SEG = new THREE.Line3(), SP = new THREE.Vector3();
  function segDist(a, side, names, A, B) { SEG.set(A, B); let best = Infinity; each(a, side, names, (v) => { SEG.closestPointToPoint(v, true, SP); const d = SP.distanceToSquared(v); if (d < best) best = d; }); return Math.sqrt(best); }
  // smallest |distance| of the vertices to a sheet: rectangle from c along u (lu0..lu1), +-hw along w, normal n
  function sheetDist(a, side, names, c, u, lu0, lu1, w, hw, n) {
    let best = Infinity;
    each(a, side, names, (v) => { SP.copy(v).sub(c); const x = SP.dot(u), y = SP.dot(w); if (x < lu0 || x > lu1 || Math.abs(y) > hw) return; const d = Math.abs(SP.dot(n)); if (d < best) best = d; });
    return best;
  }
  function setBone(bone, q) { saved.push([bone, bone.quaternion.clone()]); bone.quaternion.copy(q); }
  // bend a finger's three outer joints by the given angles (radians, positive = closing)
  function bendFinger(a, side, f, angles, s, lat) {
    for (let j = 0; j < 3; j++) { const b = a.bones[f + (j + 2) + side]; if (b && angles[j]) rotateWorld(b, lat, angles[j] * s); }
  }
  // swing `bone` (turning point `tip` toward `target`, angles 0..maxAng) to the first angle where gap() <= want,
  // or, if it never gets there, to the angle where gap() is smallest. Returns the gap reached.
  function swing(a, side, bone, tip, target, gap, want, maxAng) {
    const q0 = bone.quaternion.clone(), o = wp(bone, new THREE.Vector3());
    const axis = new THREE.Vector3().crossVectors(tip.clone().sub(o), target.clone().sub(o));
    if (axis.lengthSq() < 1e-14) return gap();
    axis.normalize();
    const at = (ang) => { bone.quaternion.copy(q0); bone.updateMatrixWorld(true); rotateWorld(bone, axis, ang, false); return gap(); };
    const N = 16; let best = 0, bestG = Infinity, prev = 0, hit = -1;
    for (let i = 0; i <= N; i++) {
      const ang = (maxAng * i) / N, g = at(ang);
      if (g <= want) { hit = ang; break; }
      if (g < bestG) { bestG = g; best = ang; }
      prev = ang;
    }
    let ang = best;
    if (hit >= 0) { let lo = prev, hi = hit; if (hi > 0) for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (at(m) <= want) hi = m; else lo = m; } ang = hi; }
    saved.push([bone, q0]);
    return at(ang);
  }
  // bring the thumb pad to `gap` metres from `target`: swing from its root first, then from its two joints if that is not enough
  function swingThumb(a, side, target, want) {
    const g = () => nearest(a, side, ["Thumb3"], target);
    const t2 = a.bones["Thumb2" + side];
    const tipOf = () => farthest(a, side, ["Thumb3"], wp(t2, new THREE.Vector3()), new THREE.Vector3());
    let d = swing(a, side, a.bones["Thumb1" + side], tipOf(), target, g, want, 1.6);
    for (const n of ["Thumb2", "Thumb3"]) if (d > want + 0.0003 && a.bones[n + side]) d = swing(a, side, a.bones[n + side], tipOf(), target, g, want, 0.9);
    return d;
  }
  function bendThumb(a, side, s, k2, k3) {
    const fingerDir = new THREE.Vector3().copy(wp(a.bones["Middle3" + side], tmp[6])).sub(wp(a.bones["Middle2" + side], tmp[7])).normalize();
    const sg = s * (side === "R" ? 1 : -1);
    if (a.bones["Thumb2" + side]) rotateWorld(a.bones["Thumb2" + side], fingerDir, k2 * sg);
    if (a.bones["Thumb3" + side]) rotateWorld(a.bones["Thumb3" + side], fingerDir, k3 * sg);
  }

  function initFine(h, opts) {
    h.fine = true;
    h.seat = opts.seat !== false;                        // pinch with seat:false only shapes the hand (e.g. the receiving hand in a handover)
    h.wrist = opts.wrist ?? 0;                           // extra roll of the hand around the grip direction (radians)
    h.aimLimit = opts.aimLimit ?? 1.9;                   // max wrist bend toward aim (radians)
    h.twistLimit = opts.twistLimit ?? 1.6;               // max forearm twist used before bending (0 = plain shortest rotation)
    h.face = opts.face || null;
    h._orientFn = h.obj.userData.orient || null;         // the prop's own "which side faces out" rule (props.js: toward the camera)
    const ud = h.obj.userData;
    if (h.mode === "pencil") {
      h.length = opts.length ?? ud.length ?? 0.08;      // prop units along +axis from the origin (back end) to the tip
      h.radius = opts.radius ?? ud.radius ?? 0.006;
      h.protrude = opts.protrude ?? 0.045;               // metres of stick past the pinch
    } else if (h.mode === "palm") {
      h.box = opts.box ?? ud.box ?? [0.088, 0.11, 0.016]; // flat box (x, y, z in prop units, origin at its centre): back face (-z) on the palm, y across the palm
      h.inset = opts.inset ?? 0.004;                     // how far the box's top edge sits below the knuckle line (metres)
    } else {
      const pin = ud.pinch || {};
      h.edge = opts.edge ?? pin.edge ?? 0;               // prop-space y of the pinched short edge
      h.far = opts.far ?? pin.far ?? 0.15;               // prop-space y of the opposite edge
      h.depth = opts.depth ?? pin.depth ?? 0.012;        // how far in from the edge the fingers pinch (prop units)
      h.width = pin.width ?? 0.066;
      h.midZ = pin.midZ ?? 0;                            // prop-space z of the sheet's centre line at the pinch / far edge
      h.farZ = pin.farZ ?? 0;
      h.thick = pin.thick ?? 0.0015;
      h.tilt = opts.tilt ?? 0.1;                        // pinch plane: 0 = facing straight out of the thumb side of the index, + = turned toward the palm
    }
    h.cache = { key: "" };
    h._P = new THREE.Vector3(); h._D = new THREE.Vector3(); h._N = new THREE.Vector3();
    h.tip = (out = new THREE.Vector3()) => out.copy(h._D).multiplyScalar(h.mode === "pencil" ? h.protrude : 0).add(h._P);
    h.grabPoint = (out = new THREE.Vector3()) => out.copy(h._P);
    h.dir = (out = new THREE.Vector3()) => out.copy(h._D);
    h.normal = (out = new THREE.Vector3()) => out.copy(h._N);
    h.farEnd = (out = new THREE.Vector3()) => {
      if (h.mode !== "pinch" || !h.seat) return out.copy(h._D).multiplyScalar(h.mode === "pencil" ? h.protrude : (h.far - h.edge - h.depth) * h.obj.scale.y).add(h._P);
      return h.obj.localToWorld(out.set(0, h.far, h.farZ));
    };
  }

  function fingerKey(a, side) {
    let k = "";
    for (const n of FB) { const b = a.bones[n + side]; if (b) { const q = b.quaternion; k += Math.round(q.x * 1e4) + "," + Math.round(q.y * 1e4) + "," + Math.round(q.z * 1e4) + ";"; } }
    return k;
  }
  const REST = ["Wrist", "Index1", "Index2", "Middle1", "Middle2", "Ring1", "Ring2", "Ring3", "Ring4", "Pinky1", "Pinky2", "Pinky3", "Pinky4", "Thumb1", "Thumb2"];
  // pose the fingers for a fingertip grip; returns P (pinch point), D (direction the prop leaves the hand), N (thumb-side normal) in hand space
  function solveFingers(h) {
    const a = h.actor, side = h.side, hand = a.arms[side].hand, B = a.bones;
    const s = curlSign(a, side), lat = lateral(a, side, new THREE.Vector3());
    const mm = (x) => +(x * 1000).toFixed(1);
    const r = {};
    if (h.mode === "pencil") {
      // ring + pinky tucked into the palm, index bent toward the tip, thumb pre-bent at its joints
      bendFinger(a, side, "Ring", [1.25, 1.45, 0.9], s, lat);
      bendFinger(a, side, "Pinky", [1.3, 1.45, 0.9], s, lat);
      bendFinger(a, side, "Index", [0.55, 0.75, 0.4], s, lat);
      bendThumb(a, side, s, 0.15, 0.35);
      // thumb pad meets the index pad with the stick (diameter 2r) between them
      const thumbTip = farthest(a, side, ["Thumb3"], wp(B["Thumb2" + side], new THREE.Vector3()), new THREE.Vector3());
      const Pi = new THREE.Vector3(), Pt = new THREE.Vector3();
      for (let it = 0; it < 3; it++) {
        nearest(a, side, ["Index4"], it ? Pt : thumbTip, Pi);
        swingThumb(a, side, Pi, 2 * h.radius);
        nearest(a, side, ["Thumb3"], Pi, Pt);
      }
      const P = Pi.clone().add(Pt).multiplyScalar(0.5), n = Pt.clone().sub(Pi).normalize();
      // the stick runs from the web between thumb and index out through the pinch
      const web = wp(B["Index2" + side], new THREE.Vector3()).lerp(wp(B["Thumb2" + side], new THREE.Vector3()), 0.45);
      const D = P.clone().sub(web); D.addScaledVector(n, -D.dot(n)).normalize();
      const A = P.clone().addScaledVector(D, -(h.length * h.obj.scale.y - h.protrude)), T = P.clone().addScaledVector(D, h.protrude);
      // middle finger: curl to where its tip comes closest to the stick (first contact if it gets there), then lean it sideways onto it
      const midGap = () => segDist(a, side, ["Middle3", "Middle4"], A, T) - h.radius;
      const mb = [2, 3, 4].map((j) => B["Middle" + j + side]), mq = mb.map((b) => b.quaternion.clone()), MID = [0.6, 0.75, 0.45];
      mb.forEach((b, i) => saved.push([b, mq[i].clone()]));
      const setK = (k) => { mb.forEach((b, i) => b.quaternion.copy(mq[i])); mb[0].updateMatrixWorld(true); mb.forEach((b, j) => rotateWorld(b, lat, MID[j] * k * s, false)); return midGap(); };
      let bestK = 1, bestD = Infinity, prevK = 0.3;
      for (let k = 0.3; k <= 2.001; k += 0.1) {
        const d = setK(k);
        if (d <= 0.0008) { let lo = prevK, hi = k; for (let i = 0; i < 10; i++) { const m = (lo + hi) / 2; if (setK(m) <= 0.0008) hi = m; else lo = m; } bestK = hi; bestD = 0; break; }
        if (d < bestD) { bestD = d; bestK = k; }
        prevK = k;
      }
      setK(bestK);
      if (bestD > 0.0008) {
        const tip = centroid(a, side, ["Middle4"], new THREE.Vector3()), target = new THREE.Line3(A, T).closestPointToPoint(tip, true, new THREE.Vector3());
        swing(a, side, mb[0], tip, target, midGap, 0.0008, 0.45);
      }
      r.P = P; r.D = D; r.N = n;
      r.debug = {
        indexMM: mm(segDist(a, side, ["Index4"], A, T) - h.radius), thumbMM: mm(segDist(a, side, ["Thumb3"], A, T) - h.radius),
        middleMM: mm(segDist(a, side, ["Middle3", "Middle4"], A, T) - h.radius), index3MM: mm(segDist(a, side, ["Index3"], A, T) - h.radius),
        restMM: mm(segDist(a, side, REST, A, T) - h.radius)
      };
    } else if (h.mode === "palm") {
      const [bw, bh, bt] = h.box.map((v) => v * h.obj.scale.y);
      // palm normal = the way the fingers curl
      const m2 = B["Middle2" + side], q0 = m2.quaternion.clone(), t0 = wp(B["Middle4" + side], new THREE.Vector3());
      rotateWorld(m2, lat, 0.5 * s, false); const t1 = wp(B["Middle4" + side], new THREE.Vector3()); m2.quaternion.copy(q0); m2.updateMatrixWorld(true);
      const fdir = wp(m2, new THREE.Vector3()).sub(wp(hand, tmp[0])).normalize();
      const N = t1.sub(t0); N.addScaledVector(fdir, -N.dot(fdir)); N.addScaledVector(lat, -N.dot(lat)); N.normalize();
      let c = -Infinity; each(a, side, ["Wrist", "Index1", "Middle1", "Ring1", "Pinky1"], (v) => { c = Math.max(c, v.dot(N)); });
      const knuckles = wp(B["Index2" + side], new THREE.Vector3()).add(wp(B["Pinky2" + side], tmp[0])).multiplyScalar(0.5);
      const Y = lat.clone().addScaledVector(N, -lat.dot(N)).normalize(), X = new THREE.Vector3().crossVectors(Y, N);
      const F = fdir.clone().addScaledVector(N, -fdir.dot(N)).normalize();
      const P = knuckles.addScaledVector(F, -(bw / 2 + h.inset)); P.addScaledVector(N, c + bt / 2 + 0.001 - P.dot(N));
      const half = new THREE.Vector3(bw / 2, bh / 2, bt / 2), q = new THREE.Vector3(), Fx = X.clone();
      // which box axis runs along the fingers: x is +-F; use |.| so the sign does not matter
      const sdf = (v) => { SP.copy(v).sub(P); q.set(Math.abs(SP.dot(Fx)) - half.x, Math.abs(SP.dot(Y)) - half.y, Math.abs(SP.dot(N)) - half.z);
        const out = Math.hypot(Math.max(q.x, 0), Math.max(q.y, 0), Math.max(q.z, 0)); return out + Math.min(Math.max(q.x, q.y, q.z), 0); };
      const minSdf = (names) => { let m = Infinity; each(a, side, names, (v) => { m = Math.min(m, sdf(v)); }); return m; };
      // close each joint in turn until that part of the finger meets the box (fingers wrap over the top edge onto the front)
      const closeJoint = (bone, axis, sgn, maxAng, names) => {
        const qb = bone.quaternion.clone(); saved.push([bone, qb.clone()]);
        const at = (ang) => { bone.quaternion.copy(qb); bone.updateMatrixWorld(true); rotateWorld(bone, axis, ang * sgn, false); return minSdf(names) <= 0.0008; };
        let prev = 0, hit = -1;
        for (let i = 1; i <= 18; i++) { const ang = (maxAng * i) / 18; if (at(ang)) { hit = ang; break; } prev = ang; }
        let ang = maxAng;
        if (hit >= 0) { let lo = prev, hi = hit; for (let i = 0; i < 10; i++) { const m = (lo + hi) / 2; if (at(m)) hi = m; else lo = m; } ang = lo; }
        at(ang);
      };
      for (const fg of FINGERS) for (let j = 2; j <= 4; j++) {
        const b = B[fg + j + side]; if (!b) continue;
        const names = []; for (let k = j; k <= 4; k++) names.push(fg + k);
        closeJoint(b, lat, s, j === 4 ? 1.2 : 1.75, names);
      }
      // thumb comes across the front face
      const t2 = B["Thumb2" + side], tipOf = () => farthest(a, side, ["Thumb3"], wp(t2, new THREE.Vector3()), new THREE.Vector3());
      // thumb: swing each joint toward a point on the front face (thumb side), stopping at first contact
      const front = P.clone().addScaledVector(N, bt / 2 + 0.006).addScaledVector(Y, bh * 0.22).addScaledVector(F, bw * 0.1);
      const thumbParts = { Thumb1: ["Thumb1", "Thumb2", "Thumb3"], Thumb2: ["Thumb2", "Thumb3"], Thumb3: ["Thumb3"] };
      for (const [nm, parts] of Object.entries(thumbParts)) {
        const b = B[nm + side]; if (!b) continue;
        swing(a, side, b, tipOf(), front, () => minSdf(parts), 0.0008, nm === "Thumb1" ? 1.4 : 1.0);
      }
      r.P = P; r.D = Y; r.N = N;
      r.debug = { palmMM: mm(minSdf(["Wrist", "Index1", "Middle1", "Ring1", "Pinky1"])), thumbMM: mm(minSdf(["Thumb1", "Thumb2", "Thumb3"])), thumbParts: ["Thumb1", "Thumb2", "Thumb3"].map((n) => mm(minSdf([n]))) };
      for (const fg of FINGERS) r.debug[fg + "MM"] = mm(minSdf([fg + "2", fg + "3", fg + "4"]));
    } else {
      // pinch: index bent like a hook, the others curled loosely below it, thumb pad pressing on the side of the index tip
      bendFinger(a, side, "Middle", [0.95, 1.05, 0.6], s, lat);
      bendFinger(a, side, "Ring", [1.05, 1.15, 0.7], s, lat);
      bendFinger(a, side, "Pinky", [1.15, 1.2, 0.75], s, lat);
      bendFinger(a, side, "Index", [0.45, 0.8, 0.4], s, lat);
      bendThumb(a, side, s, 0.1, 0.2);
      // 1) thumb pad swings over to the index pad
      const Pi = new THREE.Vector3(), Pt = new THREE.Vector3();
      const t2 = B["Thumb2" + side], tipOf = () => farthest(a, side, ["Thumb3"], wp(t2, new THREE.Vector3()), new THREE.Vector3());
      nearest(a, side, ["Index4"], tipOf(), Pi);
      for (let it = 0; it < 2; it++) {
        swingThumb(a, side, Pi, 0.006);
        nearest(a, side, ["Thumb3"], Pi, Pt); nearest(a, side, ["Index4"], Pt, Pi);
      }
      // 2) the sheet's plane: normal from the index pad toward the thumb pad (local clusters of vertices round the contact)
      const mid0 = Pi.clone().add(Pt).multiplyScalar(0.5);
      const near = (names, R, out) => { out.set(0, 0, 0); let k = 0; each(a, side, names, (v) => { if (v.distanceTo(mid0) < R) { out.add(v); k++; } }); return k ? out.multiplyScalar(1 / k) : out.copy(mid0); };
      const n = near(["Thumb3"], 0.014, new THREE.Vector3()).sub(near(["Index4", "Index3"], 0.014, new THREE.Vector3())).normalize();
      const R2 = 0.022;
      const ci = () => { let c = -Infinity; each(a, side, ["Index3", "Index4"], (v) => { if (v.distanceTo(mid0) < R2) c = Math.max(c, v.dot(n)); }); return c; };
      const c = ci();
      const thumbGap = () => { let m = Infinity; each(a, side, ["Thumb3", "Thumb2"], (v) => { if (v.distanceTo(mid0) < R2) { const d = v.dot(n) - c; if (d < m) { m = d; Pt.copy(v); } } }); return m; };
      // 3) settle the thumb so its pad just meets the sheet (sheet thickness from the index): rotate its root along -n / +n
      { const t1 = B["Thumb1" + side], o = wp(t1, new THREE.Vector3()), tip = tipOf(), ax = new THREE.Vector3().crossVectors(tip.clone().sub(o), n.clone().negate());
        if (ax.lengthSq() > 1e-12) {
          ax.normalize();
          const q0 = t1.quaternion.clone(), f = (ang) => { t1.quaternion.copy(q0); t1.updateMatrixWorld(true); rotateWorld(t1, ax, ang, false); return thumbGap() - h.thick; };
          let best = 0, bestAbs = Math.abs(f(0)), lo = null, hi = null, prevA = -0.35, prevV = f(-0.35);
          for (let i = 1; i <= 28; i++) { const ang = -0.35 + i * 0.025, v = f(ang); if (Math.abs(v) < bestAbs) { bestAbs = Math.abs(v); best = ang; } if (lo === null && prevV > 0 && v <= 0) { lo = prevA; hi = ang; } prevA = ang; prevV = v; }
          if (lo !== null) { for (let i = 0; i < 12; i++) { const m = (lo + hi) / 2; if (f(m) > 0) lo = m; else hi = m; } best = (lo + hi) / 2; }
          saved.push([t1, q0]); f(best);
        }
      }
      const g = thumbGap();
      nearest(a, side, ["Index3", "Index4"], Pt, Pi);
      const P = Pi.clone().add(Pt).multiplyScalar(0.5); P.addScaledVector(n, c + h.thick / 2 - P.dot(n));
      // the direction the sheet leaves the hand: of 32 directions in the pinch plane, the ones where no finger crosses the sheet,
      // and of those the one closest to "away from the wrist"
      const len = (h.far - h.edge) * h.obj.scale.y, d0 = h.depth * h.obj.scale.y;
      const pref = P.clone().sub(wp(hand, new THREE.Vector3())); pref.addScaledVector(n, -pref.dot(n)).normalize();
      const e1 = pref.clone(), e2 = new THREE.Vector3().crossVectors(n, e1).normalize();
      const FING = ["Index1", "Index2", "Index3", "Index4", "Middle1", "Middle2", "Middle3", "Middle4", "Ring1", "Ring2", "Ring3", "Ring4", "Pinky1", "Pinky2", "Pinky3", "Pinky4", "Wrist"];
      const pts = []; each(a, side, FING, (v) => { pts.push(v.x - P.x, v.y - P.y, v.z - P.z, -1); }); each(a, side, ["Thumb1", "Thumb2", "Thumb3"], (v) => { pts.push(v.x - P.x, v.y - P.y, v.z - P.z, 1); });
      const clear = (Dd) => {
        const Ww = new THREE.Vector3().crossVectors(n, Dd); let m = Infinity;
        for (let i = 0; i < pts.length; i += 4) {
          const x = pts[i] * Dd.x + pts[i + 1] * Dd.y + pts[i + 2] * Dd.z; if (x < 0.004 || x > len - d0) continue;   // the pinch itself is allowed to touch
          const y = pts[i] * Ww.x + pts[i + 1] * Ww.y + pts[i + 2] * Ww.z; if (Math.abs(y) > h.width / 2) continue;
          m = Math.min(m, pts[i + 3] * (pts[i] * n.x + pts[i + 1] * n.y + pts[i + 2] * n.z) - h.thick / 2);
        }
        return m;
      };
      let D = pref.clone(), bestScore = -Infinity;
      for (let i = 0; i < 32; i++) {
        const t = (i / 32) * Math.PI * 2, Dd = e1.clone().multiplyScalar(Math.cos(t)).addScaledVector(e2, Math.sin(t));
        const cl = Math.min(clear(Dd), 0.004), score = cl * 1000 + Math.cos(t) * 0.5;   // clearance first (up to 4 mm), then the preferred way
        if (score > bestScore) { bestScore = score; D = Dd; }
      }
      r.P = P; r.D = D; r.N = n;
      const Wv = new THREE.Vector3().crossVectors(n, D).normalize();
      // signed clearance inside the sheet's rectangle: fingers must stay on the index side (-n), the thumb on its side (+n)
      const side_ = (names, sgn) => { let m = Infinity; each(a, side, names, (v) => { SP.copy(v).sub(P); const x = SP.dot(D), y = SP.dot(Wv); if (x < -d0 || x > len - d0 || Math.abs(y) > h.width / 2) return; m = Math.min(m, sgn * SP.dot(n)); }); return m; };
      r.debug = {
        thumbGapMM: mm(g - h.thick), pinchMM: mm(Pi.distanceTo(Pt)),
        fingersClearMM: mm(side_(["Index2", "Index3", "Index4", "Middle2", "Middle3", "Middle4", "Ring2", "Ring3", "Ring4", "Pinky2", "Pinky3", "Pinky4", "Wrist", "Index1", "Middle1", "Ring1", "Pinky1"], -1) - h.thick / 2),
        thumbClearMM: mm(side_(["Thumb1", "Thumb2", "Thumb3"], 1) - h.thick / 2)
      };
    }
    const inv = new THREE.Matrix4().copy(hand.matrixWorld).invert();
    r.P.applyMatrix4(inv); r.D.transformDirection(inv); r.N.transformDirection(inv);
    return r;
  }
  function applyFine(h) {
    const a = h.actor, side = h.side, hand = a.arms[side].hand;
    // 1) fingers, cached while the animation's finger pose is unchanged
    const key = fingerKey(a, side), bones = FB.map((n) => a.bones[n + side]).filter(Boolean);
    if (h.cache.key === key) {
      bones.forEach((b, i) => setBone(b, h.cache.quats[i]));
      hand.updateMatrixWorld(true);
    } else {
      const mark = saved.length;
      const before = bones.map((b) => b.quaternion.clone());
      const r = solveFingers(h);
      const quats = bones.map((b) => b.quaternion.clone());
      saved.length = mark;                                   // one undo entry per bone, holding the animation's quaternion
      bones.forEach((b, i) => saved.push([b, before[i]]));
      h.cache = { key, quats, P: r.P, D: r.D, N: r.N, debug: r.debug };
    }
    h.debug = h.cache.debug;
    const toW = () => { h._P.copy(h.cache.P).applyMatrix4(hand.matrixWorld); h._D.copy(h.cache.D).transformDirection(hand.matrixWorld); h._N.copy(h.cache.N).transformDirection(hand.matrixWorld); };
    toW();
    // 2) wrist: grip direction toward aim; pinch: roll so the sheet's printed side turns toward `face`; then the extra `wrist` roll
    const aimW = h.aim ? h.aim(a).clone().normalize() : null;
    if (aimW) {
      // like a real forearm + wrist: first twist the hand around the forearm (pronation, up to twistLimit) so the bend needed is the
      // smallest possible, then bend the wrist (up to aimLimit)
      const f = wp(hand, new THREE.Vector3()).sub(wp(a.arms[side].lower, tmp[0])).normalize();
      const pd = h._D.clone().addScaledVector(f, -h._D.dot(f)), pa = aimW.clone().addScaledVector(f, -aimW.dot(f));
      if (h.twistLimit > 0 && pd.lengthSq() > 1e-4 && pa.lengthSq() > 1e-4) {
        let tw = pd.angleTo(pa); if (new THREE.Vector3().crossVectors(pd, pa).dot(f) < 0) tw = -tw;
        tw = THREE.MathUtils.clamp(tw, -h.twistLimit, h.twistLimit);
        if (Math.abs(tw) > 1e-3) { rotateWorld(hand, f, tw); toW(); }
      }
      const ang = Math.min(h.aimLimit, h._D.angleTo(aimW)), ax = new THREE.Vector3().crossVectors(h._D, aimW);
      if (ang > 1e-3 && ax.lengthSq() > 1e-12) { rotateWorld(hand, ax.normalize(), ang); toW(); }
    }
    let front = null;
    if (h.mode === "pinch") {
      const f = h.face ? h.face(a) : (h._orientFn ? h._orientFn(h.obj) : null);
      if (f && f.lengthSq() > 1e-10) {
        front = f.clone().normalize();
        if (h.face) {
          const t = front.clone().addScaledVector(h._D, -front.dot(h._D)), nn = h._N.clone();
          if (t.lengthSq() > 1e-6) {
            t.normalize(); if (nn.dot(t) < 0) nn.negate();
            let ang = nn.angleTo(t); if (new THREE.Vector3().crossVectors(nn, t).dot(h._D) < 0) ang = -ang;
            if (Math.abs(ang) > 1e-3) { rotateWorld(hand, h._D.clone(), ang); toW(); }
          }
        }
      }
    }
    if (h.wrist) { rotateWorld(hand, h._D.clone(), h.wrist); toW(); }
    if (!h.seat) return;
    // 3) seat the prop
    const o = h.obj, sc = o.scale.y;
    if (h.mode === "pencil") {
      o.quaternion.setFromUnitVectors(h.axis, h._D);
      o.position.copy(h._P).addScaledVector(h._D, -(h.length * sc - h.protrude));
    } else if (h.mode === "palm") {
      const x = new THREE.Vector3().crossVectors(h._D, h._N).normalize();
      o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, h._D, h._N));
      if (h._orientSaved === undefined) h._orientSaved = o.userData.orient;
      const zf = h._N.clone(); o.userData.orient = () => zf;      // no self-roll: it lies in the palm
      o.position.copy(h._P);
    } else {
      const z = h._N.clone(); if (front && z.dot(front) < 0) z.negate();
      const x = new THREE.Vector3().crossVectors(h._D, z).normalize();
      o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, h._D, z));
      // keep the prop's own roll helper (props.js selfOrient) from turning the sheet: it aims at z for this render
      if (h._orientSaved === undefined) h._orientSaved = o.userData.orient;
      const zf = z.clone(); o.userData.orient = () => zf;
      o.position.copy(h._P);
      o.updateMatrixWorld(true);
      const p = o.localToWorld(new THREE.Vector3(0, h.edge + h.depth, h.midZ));
      o.position.add(h._P.clone().sub(p));
    }
    o.updateMatrixWorld(true);
  }
  // smallest distance between two hands' skinned vertices (metres), e.g. to check a handover
  function clearance(a1, s1, a2, s2) {
    const pts = []; each(a1, s1, FB, (v) => { pts.push(v.clone()); });
    let best = Infinity; each(a2, s2, FB, (v) => { for (const p of pts) { const d = p.distanceToSquared(v); if (d < best) best = d; } });
    return Math.sqrt(best);
  }
  return { hold, grip, count, apply, restore, clearance };
}

// a single banana built along +Y (stem at the origin), gently curved
export function makeBanana(length = 0.2, radius = 0.021, material) {
  const curve = new THREE.QuadraticBezierCurve3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, length * 0.55, length * 0.22), new THREE.Vector3(0, length, 0.02));
  const geo = new THREE.TubeGeometry(curve, 16, radius, 8, false);
  // taper the ends
  const pos = geo.attributes.position, p = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    p.fromBufferAttribute(pos, i);
    const u = THREE.MathUtils.clamp(p.y / length, 0, 1), k = 0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, u * 1.08 + 0.04));
    const c = curve.getPoint(u);
    p.x = c.x + (p.x - c.x) * k; p.z = c.z + (p.z - c.z) * k;
    pos.setXYZ(i, p.x, p.y, p.z);
  }
  geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, material); m.castShadow = true;
  const stem = new THREE.Mesh(new THREE.CylinderGeometry(radius * 0.35, radius * 0.45, 0.03, 6), new THREE.MeshStandardMaterial({ color: "#5a4a22", roughness: 0.8 }));
  stem.position.y = -0.012; m.add(stem);
  return m;
}
