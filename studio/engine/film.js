// Film: a deterministic timeline of shots, cues, subtitles and title cards.
// Time only moves forward in fixed steps, so the same frame always looks the same;
// seeking backwards replays the story from zero without drawing.
import * as THREE from "three";

const EASE = {
  linear: (x) => x,
  inout: (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2),
  out: (x) => 1 - Math.pow(1 - x, 3)
};

export class Film {
  constructor({ stage, actors, duration, fps = 30, setup, shots, cues = [], subtitles = [], cards = [], fades = [], overlay, onStep = null }) {
    Object.assign(this, { stage, actors, duration, fps, setup, shots, subtitles, cards, fades, overlay, onStep });
    this.cues = [...cues].sort((a, b) => a.t - b.t);
    this.look = new THREE.Vector3();
    this.tmp = new THREE.Vector3();
    this.reset();
  }

  reset() {
    this.time = 0;
    this.cueIndex = 0;
    for (const actor of Object.values(this.actors)) actor.reset();
    this.setup(this.actors, this);
  }

  step(dt) {
    while (this.cueIndex < this.cues.length && this.cues[this.cueIndex].t <= this.time + 1e-9) {
      this.cues[this.cueIndex++].run(this.actors, this);
    }
    if (this.onStep) this.onStep(this);
    for (const actor of Object.values(this.actors)) actor.update(dt);
    this.time += dt;
  }

  seek(t) {
    t = Math.max(0, Math.min(t, this.duration));
    if (t < this.time - 1e-6) this.reset();
    const h = 1 / this.fps;
    while (this.time < t - 1e-6) this.step(Math.min(h, t - this.time));
    if (this.time === 0) this.step(0);
  }

  advance(dt) {
    const target = Math.min(this.time + dt, this.duration);
    const h = 1 / this.fps;
    while (this.time < target - 1e-6) this.step(Math.min(h, target - this.time));
  }

  applyCamera() {
    const t = this.time;
    const shot = this.shots.find((s) => t >= s.t0 && t < s.t1) ?? this.shots[this.shots.length - 1];
    const k = EASE[shot.ease ?? "inout"](THREE.MathUtils.clamp((t - shot.t0) / (shot.t1 - shot.t0), 0, 1));
    const a = shot.from, b = shot.to ?? shot.from;
    const cam = this.stage.camera;
    cam.position.set(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k);
    this.look.set(a[3] + (b[3] - a[3]) * k, a[4] + (b[4] - a[4]) * k, a[5] + (b[5] - a[5]) * k);
    if (shot.track) {
      // keep an actor's head in frame: blend the look target toward it
      this.actors[shot.track].headWorld(this.tmp);
      this.look.lerp(this.tmp, shot.trackWeight ?? 1);
    }
    // gentle handheld drift so locked-off shots still feel alive
    const sh = shot.shake ?? 0.012, d = cam.position.distanceTo(this.look);
    this.look.x += (Math.sin(t * 1.31) + 0.5 * Math.sin(t * 2.9 + 1.3)) * sh * d * 0.6;
    this.look.y += (Math.sin(t * 1.77 + 0.7) + 0.5 * Math.sin(t * 3.7)) * sh * d * 0.45;
    cam.position.y += Math.sin(t * 1.1 + 2.0) * sh * 0.25;
    cam.fov = (a[6] ?? 35) + ((b[6] ?? a[6] ?? 35) - (a[6] ?? 35)) * k;
    cam.updateProjectionMatrix();
    cam.lookAt(this.look);
    let focus = cam.position.distanceTo(this.look);
    if (shot.focus) focus = cam.position.distanceTo(this.actors[shot.focus].headWorld(this.tmp));
    this.stage.setFocus(focus, shot.aperture ?? 0.006);
  }

  render() {
    this.applyCamera();
    if (this.overlay) this.overlay(this);
    this.stage.render();
  }
}

// DOM overlay: reel-style captions (a few words at a time, the spoken word lit up), title cards and fades.
// Subtitle text may mark emphasis with *asterisks*. Returns the function Film calls each frame.
export function createOverlay(root, { showSubtitles = true, colors = {}, labels = {} } = {}) {
  root.innerHTML = '<div class="fade"></div><div class="card"><div class="card-title"></div><div class="card-sub"></div></div><div class="cap"><div class="cap-who"></div><div class="cap-line"></div></div>';
  const fade = root.querySelector(".fade"), card = root.querySelector(".card"), title = root.querySelector(".card-title"), sub = root.querySelector(".card-sub");
  const cap = root.querySelector(".cap"), who = root.querySelector(".cap-who"), line = root.querySelector(".cap-line");
  const ramp = (t, t0, t1, edge) => Math.max(0, Math.min(1, (t - t0) / edge, (t1 - t) / edge));
  const prepared = new Map();
  function prepare(sub) {
    if (prepared.has(sub)) return prepared.get(sub);
    const words = [];
    let strong = false;
    for (let raw of sub.text.split(/\s+/)) {
      const opens = raw.startsWith("*"), closes = /\*[.,!?"']*$/.test(raw);
      if (opens) strong = true;
      words.push({ text: raw.replace(/\*/g, ""), strong });
      if (closes) strong = false;
    }
    const maxWords = sub.who ? 3 : 4, maxChars = sub.who ? 16 : 22;
    const chunks = [];
    let current = [];
    for (const w of words) {
      const len = current.reduce((n, x) => n + x.text.length + 1, 0) + w.text.length;
      if (current.length && (current.length >= maxWords || len > maxChars)) { chunks.push(current); current = []; }
      current.push(w);
      if (/[.!?,]$/.test(w.text) && current.length >= 2) { chunks.push(current); current = []; }
    }
    if (current.length) chunks.push(current);
    const weight = (w) => w.text.length + 2.5 + (/[.!?,]$/.test(w.text) ? 3 : 0);
    const total = words.reduce((n, w) => n + weight(w), 0);
    const span = (sub.t1 - sub.t0) * 0.94;
    let acc = 0;
    for (const [i, w] of words.entries()) { w.t0 = sub.times ? sub.times[i] : sub.t0 + (acc / total) * span; acc += weight(w); }
    const list = chunks.map((ws, i) => ({ words: ws, t0: ws[0].t0, t1: i + 1 < chunks.length ? chunks[i + 1][0].t0 : sub.t1 }));
    prepared.set(sub, list);
    return list;
  }
  let shown = null;
  return (film) => {
    const t = film.time;
    let black = 0;
    for (const f of film.fades) {
      if (t < f.t0 || t > f.t1) continue;
      const k = (t - f.t0) / (f.t1 - f.t0);
      black = Math.max(black, f.to === "black" ? k : 1 - k);
    }
    const c = film.cards.find((x) => t >= x.t0 && t < x.t1);
    if (c) {
      title.textContent = c.title;
      sub.textContent = c.sub ?? "";
      const k = ramp(t, c.t0, c.t1, 0.35);
      card.style.opacity = k;
      card.style.transform = "scale(" + (0.94 + 0.06 * k + 0.02 * (t - c.t0)) + ")";
      card.dataset.style = c.style ?? "over";
      if (c.style === "black") black = Math.max(black, ramp(t, c.t0 - 0.0001, c.t1, 0.35));
    } else card.style.opacity = 0;
    fade.style.opacity = black;

    const s = showSubtitles && film.subtitles.find((x) => t >= x.t0 && t < x.t1);
    const chunk = s && prepare(s).find((x) => t >= x.t0 && t < x.t1);
    if (!chunk) { cap.style.opacity = 0; shown = null; return; }
    if (shown !== chunk) {
      shown = chunk;
      line.replaceChildren(...chunk.words.map((w) => { const el = document.createElement("span"); el.textContent = w.text; el.className = "w" + (w.strong ? " strong" : ""); return el; }));
      who.textContent = s.who ? (labels[s.who] ?? s.who) : "";
      who.style.display = s.who ? "" : "none";
      cap.style.setProperty("--spk", colors[s.who ?? "narration"] ?? "#ffd23f");
      cap.dataset.kind = s.who ? "speech" : "narration";
    }
    let now = 0;
    chunk.words.forEach((w, i) => { if (t >= w.t0) now = i; });
    [...line.children].forEach((el, i) => { el.classList.toggle("said", i < now); el.classList.toggle("now", i === now); });
    const p = Math.min(1, (t - chunk.t0) / 0.16), back = 1 + 2.2 * Math.pow(p - 1, 3) + 1.2 * Math.pow(p - 1, 2);
    cap.style.opacity = Math.min(1, p * 2.5);
    cap.style.transform = "translate(-50%, -50%) scale(" + (0.8 + 0.2 * back) + ")";
  };
}
