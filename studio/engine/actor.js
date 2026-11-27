// Actor: loads a library character, polishes its look, and layers acting on top of its animation clips.
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import * as SkeletonUtils from "three/addons/utils/SkeletonUtils.js";

const loader = new GLTFLoader();
const cache = new Map();
export const LIBRARY = new URL("../characters/", import.meta.url).href;

export const SKIN = { fair: "#f2c9a8", light: "#e3b089", tan: "#c98f63", brown: "#96613f", deep: "#5f3b28" };
export const HAIR = { black: "#1b1716", brown: "#4a2c1b", chestnut: "#7a4425", blond: "#c79a4b", red: "#a8421f", grey: "#9a9a9c", white: "#e6e3dc" };

// Per-material surface tuning, keyed by the material names the models ship with.
function surface(name) {
  if (/^Skin/.test(name)) return { roughness: 0.58, lift: 0.0 };
  if (/^Hair|Eyebrows|Moustache/.test(name)) return { roughness: 0.5, lift: 0.02 };
  if (/^Eye$/.test(name)) return { roughness: 0.12, lift: 0.0 };
  if (/Metal|Gold|Earrings|Visor/.test(name)) return { roughness: 0.3, metalness: 0.85, lift: 0.05 };
  if (/^(Black|Suit|Swat)/.test(name)) return { roughness: 0.7, lift: 0.012 };
  return { roughness: 0.82, lift: 0.05 };
}

// Smooth shading with hard creases: vertices that share a position share a normal,
// unless their faces meet at more than the crease angle.
function polishGeometry(mesh, crease) {
  const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry;
  const pos = g.attributes.position;
  const count = pos.count;
  g.computeBoundingBox();
  const size = g.boundingBox.getSize(new THREE.Vector3());
  const cell = Math.max(size.x, size.y, size.z) * 1e-5 || 1e-9;
  const faceN = new Float32Array(count * 3);
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  for (let i = 0; i < count; i += 3) {
    a.fromBufferAttribute(pos, i); b.fromBufferAttribute(pos, i + 1); c.fromBufferAttribute(pos, i + 2);
    n.copy(c).sub(b).cross(a.sub(b)); // area-weighted
    for (let k = 0; k < 3; k++) { faceN[(i + k) * 3] = n.x; faceN[(i + k) * 3 + 1] = n.y; faceN[(i + k) * 3 + 2] = n.z; }
  }
  const buckets = new Map();
  for (let i = 0; i < count; i++) {
    const key = Math.round(pos.getX(i) / cell) + "," + Math.round(pos.getY(i) / cell) + "," + Math.round(pos.getZ(i) / cell);
    let list = buckets.get(key);
    if (!list) buckets.set(key, (list = []));
    list.push(i);
  }
  const normals = new Float32Array(count * 3);
  const cosCrease = Math.cos(crease);
  const mine = new THREE.Vector3(), other = new THREE.Vector3(), sum = new THREE.Vector3();
  for (const list of buckets.values()) {
    for (const i of list) {
      mine.set(faceN[i * 3], faceN[i * 3 + 1], faceN[i * 3 + 2]);
      const len = mine.length() || 1;
      sum.set(0, 0, 0);
      for (const j of list) {
        other.set(faceN[j * 3], faceN[j * 3 + 1], faceN[j * 3 + 2]);
        const ol = other.length();
        if (ol > 0 && mine.dot(other) / (len * ol) >= cosCrease) sum.add(other);
      }
      sum.normalize();
      normals[i * 3] = sum.x; normals[i * 3 + 1] = sum.y; normals[i * 3 + 2] = sum.z;
    }
  }
  g.setAttribute("normal", new THREE.BufferAttribute(normals, 3));
  mesh.geometry = g;
}

async function loadSource(id) {
  if (!cache.has(id)) {
    cache.set(id, loader.loadAsync(LIBRARY + "models/" + id + ".glb").then((gltf) => {
      gltf.scene.traverse((child) => { if (child.isMesh) polishGeometry(child, THREE.MathUtils.degToRad(62)); });
      return gltf;
    }));
  }
  return cache.get(id);
}

const q = new THREE.Quaternion();

// Layer a rotation on top of whatever the animation clip last wrote to a bone.
// The mixer skips writing a bone whose value did not change, so the clip pose is remembered
// here instead of multiplying into the bone every frame (which would accumulate).
function layer(state, bone, euler) {
  if (!state.ready || !bone.quaternion.equals(state.out)) { state.base.copy(bone.quaternion); state.ready = true; }
  bone.quaternion.copy(state.base).multiply(q.setFromEuler(euler));
  state.out.copy(bone.quaternion);
}
const layerState = () => ({ base: new THREE.Quaternion(), out: new THREE.Quaternion(), ready: false });
const e = new THREE.Euler();
const restore = (state, bone) => { if (!state.ready || !bone.quaternion.equals(state.out)) { state.base.copy(bone.quaternion); state.ready = true; } bone.quaternion.copy(state.base); };
const p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), want = new THREE.Vector3(), qd = new THREE.Quaternion(), qw = new THREE.Quaternion(), qp = new THREE.Quaternion();

// Rotate a bone so it points from itself toward its child along a world direction, blended by w.
function aim(bone, child, dir, w) {
  bone.getWorldPosition(p1); child.getWorldPosition(p2);
  qd.setFromUnitVectors(p2.sub(p1).normalize(), dir);
  bone.getWorldQuaternion(qw).premultiply(qd);
  bone.parent.getWorldQuaternion(qp).invert();
  bone.quaternion.slerp(qp.multiply(qw), w);
  bone.updateWorldMatrix(false, true);
}

// Arm poses as directions [outward, up, forward] for the upper arm and the forearm.
export const GESTURES = {
  raise:     { upper: [0.45, 0.8, 0.25],  lower: [0.05, 1, 0.05] },
  halfRaise: { upper: [0.5, -0.45, 0.45], lower: [0.12, 1, 0.12] },
  oath:      { upper: [0.6, -0.55, 0.3],  lower: [0.05, 1, 0.1] },
  point:     { upper: [0.1, 0.0, 1],      lower: [0.0, 0.02, 1] },
  pointSide: { upper: [1, 0.05, 0.25],    lower: [1, 0.08, 0.15] },
  pointOut:  { upper: [0.45, 0.05, 1],    lower: [0.4, 0.1, 1] },
  warn:      { upper: [0.5, -0.8, 0.3],   lower: [0.2, 0.9, 0.45] },
  spread:    { upper: [0.75, -0.6, 0.3],  lower: [0.8, 0.15, 0.6] },
  shrug:     { upper: [0.3, -0.95, 0.05], lower: [0.6, 0.7, 0.4] },
  hips:      { upper: [0.8, -0.6, -0.3],  lower: [-0.6, -0.55, 0.5] },
  facepalm:  { upper: [0.12, -0.45, 0.9], lower: [-0.3, 0.9, 0.3] },
  clutch:    { upper: [0.55, 0.45, 0.45], lower: [-0.6, 0.75, -0.15] },
  armsUp:    { upper: [0.5, 0.85, 0.15],  lower: [0.3, 0.95, 0.1] },
  chop:      { upper: [0.35, -0.8, 0.45], lower: [0.1, 0.4, 0.9] },
  timid:     { upper: [0.15, -0.9, 0.35], lower: [-0.55, 0.25, 0.8] },
  present:   { upper: [0.3, -0.25, 0.95], lower: [0.12, 0.6, 0.8] },
  grab:      { upper: [0.35, -0.75, 0.55], lower: [-0.45, -0.15, 0.88] },
  holdSpear: { upper: [0.12, -0.95, 0.12], lower: [0.06, 0.12, 1] },
  brace:     { upper: [0.28, -0.8, 0.5],  lower: [0.12, -0.55, 0.82] },
  thrust:    { upper: [0.18, -0.7, 0.7],  lower: [0.05, -0.45, 0.9] },
  belly:     { upper: [0.2, -0.9, 0.3],   lower: [-0.75, 0.1, 0.65] }
};
const armState = () => ({ u: new THREE.Vector3(0, -1, 0), l: new THREE.Vector3(0, -1, 0), tu: new THREE.Vector3(0, -1, 0), tl: new THREE.Vector3(0, -1, 0), w: 0, tw: 0, rate: 6, wobble: 0, su: layerState(), sl: layerState() });

export class Actor {
  constructor(source, spec) {
    this.spec = spec;
    this.name = spec.name ?? spec.model;
    this.root = new THREE.Group();
    const model = SkeletonUtils.clone(source.scene);
    this.model = model;
    this.root.add(model);

    const colors = spec.colors ?? {};
    const materials = new Map();
    model.traverse((child) => {
      if (!child.isMesh) return;
      child.castShadow = true;
      child.receiveShadow = true;
      child.frustumCulled = false;
      const original = child.material;
      if (!materials.has(original)) {
        const m = original.clone();
        const s = surface(m.name);
        m.roughness = s.roughness;
        m.metalness = s.metalness ?? 0;
        m.vertexColors = false;
        m.flatShading = false;
        const key = Object.keys(colors).find((k) => m.name === k || m.name.startsWith(k));
        if (key) m.color.set(colors[key]);
        else m.color.offsetHSL(0, 0.04, s.lift);
        materials.set(original, m);
      }
      child.material = materials.get(original);
    });

    // normalise height, feet on the floor
    model.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(model);
    const scale = (spec.height ?? 1.75) / Math.max(box.max.y - box.min.y, 0.001);
    model.scale.multiplyScalar(scale);
    model.position.y = -box.min.y * scale;
    this.height = spec.height ?? 1.75;

    this.bones = {};
    model.traverse((child) => { if (child.isBone) this.bones[child.name] = child; });
    this.head = this.bones.Head;
    this.neck = this.bones.Neck;
    this.chest = this.bones.Chest;

    this.buildFace(model, spec);

    this.mixer = new THREE.AnimationMixer(model);
    this.actions = {};
    for (const clip of source.animations) this.actions[clip.name.split("|").pop().replace(/^(Man|Female|Woman)_/, "")] = this.mixer.clipAction(clip);
    this.active = null;

    // acting overlays: each is a level 0..1 that eases toward its target
    this.act = { talk: 0, nod: 0, shake: 0, lookYaw: 0, lookPitch: 0, lean: 0, smile: 0, gasp: 0, tilt: 0, energy: 0, laugh: 0 };
    this.goal = { ...this.act };
    this.arms = {};
    for (const side of ["R", "L"]) {
      const upper = this.bones["UpperArm" + side], lower = this.bones["LowerArm" + side];
      const hand = lower && lower.children.find((c) => c.isBone);
      if (upper && lower && hand) this.arms[side] = { ...armState(), upper, lower, hand, sign: side === "R" ? -1 : 1 };
    }
    this.turn = null;
    this.lookTarget = null;
    this.voice = null;
    this.phase = spec.phase ?? Math.abs(Math.sin((spec.model.length + (spec.name ?? "").length) * 12.9898)) * 6;
    this.clock = 0;
    this.layers = { head: layerState(), neck: layerState(), chest: layerState() };
    this.play(spec.clip ?? "Idle", { fade: 0 });
  }

  // Adds what the models lack: a mouth that can open, eye highlights, and eyes that can blink.
  buildFace(model, spec) {
    this.eyeMeshes = [];
    this.faceParts = [];
    this.happyEyes = [];
    this.mouth = null;
    if (!this.head || spec.face === false) return;
    model.updateMatrixWorld(true);
    const k = this.height / 1.75;
    const headPos = this.head.getWorldPosition(new THREE.Vector3());
    const eyes = [];
    const v = new THREE.Vector3();
    model.traverse((child) => {
      if (!child.isMesh || child.material.name !== "Eye") return;
      this.eyeMeshes.push(child);
      const p = child.geometry.attributes.position;
      const side = [new THREE.Vector3(), new THREE.Vector3()], n = [0, 0];
      for (let i = 0; i < p.count; i++) {
        v.fromBufferAttribute(p, i);
        child.applyBoneTransform(i, v);
        v.applyMatrix4(child.matrixWorld);
        const s = v.x >= headPos.x ? 0 : 1;
        side[s].add(v); n[s]++;
      }
      for (let s = 0; s < 2; s++) if (n[s]) eyes.push(side[s].divideScalar(n[s]));
    });
    const hasEyes = eyes.length === 2;
    const mid = hasEyes ? eyes[0].clone().add(eyes[1]).multiplyScalar(0.5) : headPos.clone().add(new THREE.Vector3(0, 0.122 * k, 0.09 * k));
    const d = hasEyes ? eyes[0].distanceTo(eyes[1]) : 0.09 * k;
    this.faceDebug = { hasEyes, d, mid: mid.toArray(), head: headPos.toArray() };
    this.headCenterLocal = this.head.worldToLocal(mid.clone().add(new THREE.Vector3(0, -0.01 * k, -0.05 * k)));
    this.headRadius = 0.1 * k;

    // find the face surface under the mouth by casting a ray from the front
    const targets = [];
    model.traverse((child) => { if (child.isMesh && /^Skin/.test(child.material.name)) targets.push(child); });
    const ray = new THREE.Raycaster(new THREE.Vector3(mid.x, mid.y - d * 1.18, mid.z + 1), new THREE.Vector3(0, 0, -1));
    const hit = ray.intersectObjects(targets, false)[0];
    const mouthPos = hit ? hit.point.clone() : new THREE.Vector3(mid.x, mid.y - d * 1.18, mid.z + 0.008 * k);
    mouthPos.z += 0.0025 * k;
    this.faceDebug.mouthHit = !!hit;

    const mouth = new THREE.Mesh(
      new THREE.CircleGeometry(1, 20),
      new THREE.MeshStandardMaterial({ color: spec.mouthColor ?? "#3b1512", roughness: 0.55, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })
    );
    mouth.position.copy(mouthPos);
    this.mouthSize = d * 0.24;
    mouth.scale.set(this.mouthSize, this.mouthSize * 0.09, 1);
    this.root.add(mouth);
    this.root.updateMatrixWorld(true);
    this.head.attach(mouth);
    this.mouth = mouth;
    this.mouthBase = mouth.scale.clone();
    // laughing mouth: a wide "D" with a row of top teeth, shown instead of the oval while laughing
    const lm = new THREE.Group();
    const lip = new THREE.Mesh(new THREE.CircleGeometry(1, 24, Math.PI, Math.PI), mouth.material); lm.add(lip);
    const teeth = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.22), new THREE.MeshBasicMaterial({ color: "#f4efe6", polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })); teeth.position.set(0, -0.12, 0.001); lm.add(teeth);
    lm.position.copy(mouth.position); lm.quaternion.copy(mouth.quaternion); lm.position.add(new THREE.Vector3(0, this.mouthBase.x * 0.25, 0).applyQuaternion(mouth.quaternion));
    this.head.add(lm); lm.visible = false; this.laughMouth = lm;

    if (hasEyes) {
      const glint = new THREE.MeshBasicMaterial({ color: "#ffffff", polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
      for (const eye of eyes) {
        const dot = new THREE.Mesh(new THREE.CircleGeometry(d * 0.06, 10), glint);
        dot.position.set(eye.x - d * 0.06, eye.y + d * 0.05, eye.z + 0.007 * k);
        this.root.add(dot);
        this.root.updateMatrixWorld(true);
        this.head.attach(dot);
        this.faceParts.push(dot);
        // squeezed-shut "laughing" eye: a dark arch, shown instead of the eye while laughing
        const arch = new THREE.Mesh(new THREE.TorusGeometry(d * 0.15, d * 0.04, 6, 14, Math.PI), new THREE.MeshBasicMaterial({ color: "#2a1a14", polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }));
        arch.position.set(eye.x, eye.y - d * 0.03, eye.z + 0.006 * k);
        this.root.add(arch);
        this.root.updateMatrixWorld(true);
        this.head.attach(arch);
        arch.visible = false;
        this.happyEyes.push(arch);
      }
    }
  }

  play(name, { fade = 0.3, loop = true, speed = 1, at = null } = {}) {
    const next = this.actions[name];
    if (!next) return this;
    if (next !== this.active) {
      next.reset();
      next.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
      next.clampWhenFinished = true;
      next.setEffectiveWeight(1);
      if (fade > 0) next.fadeIn(fade);
      next.play();
      if (this.active) { if (fade > 0) this.active.fadeOut(fade); else this.active.stop(); }
      this.active = next;
    }
    next.timeScale = speed;
    if (at !== null) next.time = at;
    return this;
  }

  reset() {
    this.mixer.stopAllAction();
    this.active = null;
    this.clock = 0;
    this.move = null;
    this.turn = null;
    this.lookTarget = null;
    this.voice = null;
    this.root.scale.setScalar(1);
    for (const arm of Object.values(this.arms)) { arm.w = 0; arm.tw = 0; arm.wobble = 0; arm.su.ready = false; arm.sl.ready = false; }
    for (const st of Object.values(this.layers)) st.ready = false;
    for (const k of Object.keys(this.act)) { this.act[k] = 0; this.goal[k] = 0; }
    this.root.visible = true;
    this.play(this.spec.clip ?? "Idle", { fade: 0 });
    return this;
  }

  // Walk in a straight line to (x, z) over the given seconds, then stand and optionally turn to face a point.
  moveTo(x, z, seconds, { clip = "Walk", then = "Idle", face = null, speed = null, turn = true } = {}) {
    this.move = { from: this.root.position.clone(), to: new THREE.Vector3(x, 0, z), t: 0, seconds, then, face };
    if (turn) this.turnToward(x, z, 9);
    const metres = this.move.from.distanceTo(this.move.to);
    this.play(clip, { fade: 0.25, speed: speed ?? THREE.MathUtils.clamp(metres / seconds / 1.25, 0.5, 1.6) });
    return this;
  }

  // Turn the whole body smoothly to face a point.
  turnToward(x, z, rate = 5) {
    this.turn = { yaw: Math.atan2(x - this.root.position.x, z - this.root.position.z), rate };
    return this;
  }

  // Keep the head turned toward a point [x, z], another actor, or nothing (null).
  lookAt(target, pitch = 0) {
    this.lookTarget = target;
    this.goal.lookPitch = pitch;
    if (!target) this.goal.lookYaw = 0;
    return this;
  }

  lookAtPoint(x, z, pitch = 0) { return this.lookAt([x, z], pitch); }

  // Pose one or both arms. name = a GESTURES key, or null to let the arms return to the animation.
  gesture(name, { side = "R", rate = 6, wobble = 0 } = {}) {
    for (const s of side === "both" ? ["R", "L"] : [side]) {
      const arm = this.arms[s];
      if (!arm) continue;
      arm.rate = rate;
      arm.wobble = wobble;
      if (!name) { arm.tw = 0; continue; }
      const g = GESTURES[name];
      arm.tu.set(g.upper[0] * arm.sign, g.upper[1], g.upper[2]).normalize();
      arm.tl.set(g.lower[0] * arm.sign, g.lower[1], g.lower[2]).normalize();
      if (arm.w < 0.02) { arm.u.copy(arm.tu); arm.l.copy(arm.tl); }
      arm.tw = 1;
    }
    return this;
  }

  set(goals) { Object.assign(this.goal, goals); return this; }

  place(x, z, facing = 0) { this.root.position.set(x, 0, z); this.root.rotation.y = facing; return this; }

  faceToward(x, z) { this.root.rotation.y = Math.atan2(x - this.root.position.x, z - this.root.position.z); return this; }

  headWorld(target = new THREE.Vector3()) { return this.head.getWorldPosition(target); }

  headCenter(target = new THREE.Vector3()) {
    if (!this.headCenterLocal) return this.headWorld(target).add(new THREE.Vector3(0, 0.1, 0));
    return target.copy(this.headCenterLocal).applyMatrix4(this.head.matrixWorld);
  }

  update(dt) {
    this.clock += dt;
    const t = this.clock + this.phase;
    if (this.move) {
      const m = this.move;
      m.t = Math.min(m.t + dt / m.seconds, 1);
      this.root.position.lerpVectors(m.from, m.to, m.t);
      if (m.t >= 1) {
        this.move = null;
        this.play(m.then, { fade: 0.3 });
        if (m.face) this.turnToward(m.face[0], m.face[1], 6);
      }
    }
    if (this.turn) {
      let d = this.turn.yaw - this.root.rotation.y;
      d = Math.atan2(Math.sin(d), Math.cos(d));
      this.root.rotation.y += d * (1 - Math.exp(-this.turn.rate * dt));
      if (Math.abs(d) < 0.002) this.turn = null;
    }
    if (this.lookTarget) {
      const tp = this.lookTarget.root ? this.lookTarget.root.position : null;
      const tx = tp ? tp.x : this.lookTarget[0], tz = tp ? tp.z : this.lookTarget[1];
      let yaw = Math.atan2(tx - this.root.position.x, tz - this.root.position.z) - this.root.rotation.y;
      yaw = Math.atan2(Math.sin(yaw), Math.cos(yaw));
      this.goal.lookYaw = THREE.MathUtils.clamp(yaw, -1.15, 1.15);
    }
    this.mixer.update(dt);
    for (const k of Object.keys(this.act)) this.act[k] = THREE.MathUtils.damp(this.act[k], this.goal[k], 8, dt);
    const a = this.act;

    if (this.head) {
      // bones run along local Y: X nods, Y turns, Z tilts
      const talkNod = a.talk * (Math.sin(t * 7.3) * 0.045 + Math.sin(t * 3.1) * 0.05);
      const talkTurn = a.talk * Math.sin(t * 1.9) * 0.09;
      const nod = a.nod * Math.sin(this.clock * 9.5) * 0.24;
      const shake = a.shake * Math.sin(this.clock * 10.5) * 0.38;
      e.set(a.lookPitch * 0.6 + talkNod + nod, a.lookYaw * 0.6 + talkTurn + shake, a.tilt * 0.3 + a.talk * Math.sin(t * 2.7) * 0.04);
      layer(this.layers.head, this.head, e);
      if (this.neck) {
        e.set(a.lookPitch * 0.4, a.lookYaw * 0.4 + shake * 0.25, 0);
        layer(this.layers.neck, this.neck, e);
      }
    }
    if (this.mouth) {
      let open = this.voice !== null ? Math.max(this.voice, a.gasp * 0.9) : Math.max(a.talk * (0.25 + 0.75 * Math.abs(Math.sin(t * 9.1))) * (0.55 + 0.45 * Math.abs(Math.sin(t * 2.6))) * (1 + 0.5 * a.energy), a.gasp * 0.9);
      const L = a.laugh, haha = 0.55 + 0.45 * Math.abs(Math.sin(t * 9.5));
      const sx = this.mouthBase.x * ((1 - 0.18 * open - 0.3 * a.gasp + 0.35 * a.smile) * (1 - L) + 1.75 * L);
      const sy = this.mouthBase.x * ((0.09 + 0.62 * open) * (1 - L) + (0.2 + 0.42 * haha) * L);
      this.mouth.scale.set(sx, sy, this.mouthBase.z);
      if (this.laughMouth) {
        const lg = L > 0.45; this.laughMouth.visible = lg; this.mouth.visible = !lg;
        if (lg) this.laughMouth.scale.set(this.mouthBase.x * 2.1, this.mouthBase.x * (1.0 + 0.9 * haha), this.mouthBase.z);
      }
    }
    const blink = ((this.clock + this.phase * 1.7) % 3.6) < 0.11;
    const happy = a.laugh > 0.45;
    for (const eye of this.eyeMeshes) eye.visible = !blink && !happy;
    for (const part of this.faceParts) part.visible = !blink && !happy;
    for (const arch of this.happyEyes) arch.visible = happy;
    if (this.chest) {
      e.set(a.lean * 0.22 + a.talk * Math.sin(t * 2.3) * 0.03, a.talk * Math.sin(t * 1.3) * 0.06, 0);
      layer(this.layers.chest, this.chest, e);
    }
    let posed = false;
    for (const arm of Object.values(this.arms)) {
      restore(arm.su, arm.upper);
      restore(arm.sl, arm.lower);
      arm.w = THREE.MathUtils.damp(arm.w, arm.tw, arm.rate, dt);
      if (arm.w > 0.002) posed = true;
    }
    if (posed) {
      this.root.updateMatrixWorld(true);
      this.root.getWorldQuaternion(q);
      for (const arm of Object.values(this.arms)) {
        if (arm.w > 0.002) {
          const k = 1 - Math.exp(-arm.rate * dt);
          arm.u.lerp(arm.tu, k).normalize();
          arm.l.lerp(arm.tl, k).normalize();
          const wob = arm.wobble * (0.35 + 0.65 * a.talk);
          const ph = t * 6.1 + arm.sign;
          const w = arm.w * arm.w * (3 - 2 * arm.w);
          want.copy(arm.u); want.y += Math.sin(ph) * 0.1 * wob; want.z += Math.cos(ph * 0.7) * 0.08 * wob;
          aim(arm.upper, arm.lower, want.normalize().applyQuaternion(q), w);
          want.copy(arm.l); want.y += Math.sin(ph + 0.6) * 0.28 * wob; want.x += Math.cos(ph * 0.8) * 0.12 * wob;
          aim(arm.lower, arm.hand, want.normalize().applyQuaternion(q), w);
        }
        arm.su.out.copy(arm.upper.quaternion);
        arm.sl.out.copy(arm.lower.quaternion);
      }
    } else for (const arm of Object.values(this.arms)) { arm.su.out.copy(arm.upper.quaternion); arm.sl.out.copy(arm.lower.quaternion); }
  }
}

export async function loadActor(spec) {
  const source = await loadSource(spec.model);
  return new Actor(source, spec);
}
