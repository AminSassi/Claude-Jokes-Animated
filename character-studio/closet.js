// The closet: swaps clothes on the character's own bones, tints them, and keeps outfits in outfits.json next to the page.
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
const LABEL = { Top_Knit: "V-neck knit", Top_Tee: "T-shirt", Top_Turtleneck: "Turtleneck", Top_Blouse: "Blouse", Top_Jumper: "Big jumper", Top_Shirt: "Button shirt", Top_Polo: "Polo shirt", Bottom_Wide: "Wide trousers", Bottom_Jeans: "Jeans", Bottom_Crop: "Cropped trousers", Bottom_Chinos: "Chinos", Bottom_Suit: "Suit trousers", Shoes_Boots: "Boots", Shoes_Sneakers: "Sneakers", Shoes_Flats: "Flats", Shoes_Leather: "Leather shoes" };
const COLOURS = { top: ["#f3efe8", "#24262b", "#b3524f", "#e3a9a0", "#d9a441", "#4f7a5b", "#3f6fa8", "#a9c8e4", "#6d4a7f"], bottom: ["#2b3148", "#3d5f8c", "#8fb0d0", "#24262b", "#8a8f98", "#c9b28d", "#6b4a34", "#59633f", "#efe9dd"], shoes: ["#25201f", "#f2f0ec", "#7a4526", "#b98a5a", "#a33b3b", "#33466b", "#d9a7a0", "#6c7076", "#4d5a3c"] };
const TITLE = { top: "Top", bottom: "Trousers", shoes: "Shoes" };
export const START = { woman: { top: "Top_Knit", topC: "#b3524f", bottom: "Bottom_Wide", bottomC: "#2b3148", shoes: "Shoes_Boots", shoesC: "#25201f" }, man: { top: "Top_Shirt", topC: "#90b0d3", bottom: "Bottom_Chinos", bottomC: "#4d4e58", shoes: "Shoes_Leather", shoesC: "#7a4b33" } };
// pieces that are part of the character's own model
const OWN = { man: { Top_Shirt: /^(Shirt|Belt|Buckle)/, Bottom_Chinos: /^Trousers/, Shoes_Leather: /^Shoes/ } };
START.oldman = { top: "Top_Jumper", topC: "#8a5a44", bottom: "Bottom_Suit", bottomC: "#5d5a52", shoes: "Shoes_Leather", shoesC: "#4a2f22" }; OWN.oldman = OWN.man;
START.oldwoman = { top: "Top_Blouse", topC: "#a98fb5", bottom: "Bottom_Wide", bottomC: "#54505c", shoes: "Shoes_Flats", shoesC: "#5b3a36" };
const KEEP = /_Sole|Lace|Leather$|Belt|Buckle|Metal/;   // soles, laces and the belt keep their own colour
const plain = (THREE, map, uv) => {   // the same cloth picture without its colour, so any colour can go on it
  const w = Math.min(2048, map.image.width), h = Math.min(2048, map.image.height), c = document.createElement("canvas"); c.width = w; c.height = h; const x = c.getContext("2d", { willReadFrequently: true }); x.drawImage(map.image, 0, 0, w, h); const d = x.getImageData(0, 0, w, h), p = d.data; let t = [0, 0, 0], n = 0;
  for (let j = 0; j < uv.count; j += 5) { const f = v => v - Math.floor(v), i = 4 * (Math.floor(f(uv.getY(j)) * (h - 1)) * w + Math.floor(f(uv.getX(j)) * (w - 1))); t[0] += p[i]; t[1] += p[i + 1]; t[2] += p[i + 2]; n++; } t = t.map(v => v / n); const k = 226 / (.3 * t[0] + .59 * t[1] + .11 * t[2]);
  for (let i = 0; i < p.length; i += 4) p[i] = p[i + 1] = p[i + 2] = Math.min(255, k * (.3 * p[i] + .59 * p[i + 1] + .11 * p[i + 2])); x.putImageData(d, 0, 0);
  const q = new THREE.CanvasTexture(c); Object.assign(q, { flipY: map.flipY, wrapS: map.wrapS, wrapT: map.wrapT, colorSpace: map.colorSpace, anisotropy: 16, channel: map.channel }); q.repeat.copy(map.repeat); q.offset.copy(map.offset); return q;
};
const slotOf = n => n.startsWith("Top_") ? "top" : n.startsWith("Bottom_") ? "bottom" : "shoes";
const el = (t, p = {}, ...k) => { const e = Object.assign(document.createElement(t), p); e.append(...k); return e; };

export async function openCloset({ THREE, who, body, renderer, scene, base = "models/", root = document.getElementById("closet"), toggle = document.getElementById("closetBtn") }) {
  let file; try { file = await new GLTFLoader().loadAsync(`${base}closet_${who}.glb`); } catch { toggle.hidden = true; return null; }
  const bones = {}, own = [], G = {}, wear = { ...START[who] }; let skel, holder;
  body.traverse(o => { if (o.isBone) bones[o.name] = o; if (o.isSkinnedMesh) { skel ??= o; holder ??= o.parent; } });
  body.traverse(o => { if (/^(Shirt|Trousers|Shoes|Belt|BeltLoops)/.test(o.name) && (o.isSkinnedMesh || o.children.some(c => c.isSkinnedMesh))) own.push(o); });
  const mineOwn = OWN[who] || {}, seen = new Map();
  for (const n in mineOwn) body.traverse(o => { if (!o.isMesh || !(mineOwn[n].test(o.name) || mineOwn[n].test(o.parent.name))) return; if (!KEEP.test(o.material.name)) { if (!seen.has(o.material)) { const m = o.material.clone(); if (m.map) m.map = plain(THREE, m.map, o.geometry.attributes.uv); seen.set(o.material, m); } o.material = seen.get(o.material); } o.visible = false; (G[n] ??= []).push(o); });
  const parts = []; file.scene.traverse(o => { if (o.isSkinnedMesh) parts.push(o); });
  for (const m of parts) {   // same bones, same rest pose: only the skeleton is replaced
    const n = (/^(Top|Bottom|Shoes|Skin)_[A-Za-z]+/.exec(m.name) || /^(Top|Bottom|Shoes|Skin)_[A-Za-z]+/.exec(m.parent.name) || [m.material.name.replace("_Sole", "")])[0];
    const s = new THREE.Skeleton(m.skeleton.bones.map(b => bones[b.name]), m.skeleton.boneInverses); m.removeFromParent(); m.position.set(0, 0, 0); m.rotation.set(0, 0, 0); m.scale.set(1, 1, 1); holder.add(m); m.bind(s, new THREE.Matrix4());
    m.frustumCulled = false; m.castShadow = m.receiveShadow = true; m.visible = false; m.material.side = THREE.DoubleSide; if (m.material.map) m.material.map.anisotropy = 16; if (m.material.normalMap) m.material.normalMap.anisotropy = 16;
    if (n.startsWith("Skin_")) { m.material.polygonOffset = true; m.material.polygonOffsetFactor = 1; m.material.polygonOffsetUnits = 2; }
    (G[n] ??= []).push(m);
  }
  const bright = c => { const k = new THREE.Color(c); return .3 * k.r + .59 * k.g + .11 * k.b; };   // a dark cloth shines less
  const has = s => Object.keys(G).filter(n => !n.startsWith("Skin_") && slotOf(n) === s);
  const tint = (n, c) => G[n].forEach(m => { if (!KEEP.test(m.material.name)) { const q = m.material; q.color.set(/^BeltLoops/.test(m.name) ? wear.bottomC : c); if (q.sheen && q.sheenColor) { q.userData.shine ??= q.sheenColor.clone(); q.sheenColor.copy(q.userData.shine).multiplyScalar(Math.min(1, bright(c) / bright(START[who][slotOf(n) + "C"]))); } } });   // the loops belong to the trousers
  const apply = () => {
    const loose = OWN[who] && wear.top !== "Top_Shirt"; if (!OWN[who]) own.forEach(o => { o.visible = false; });
    for (const n in G) if (!n.startsWith("Skin_")) { const on = wear[slotOf(n)] === n; G[n].forEach(m => { m.visible = on && !(loose && /^(Belt|Buckle)/.test(m.name)); });   // a loose top hangs over the belt
      if (on) tint(n, wear[slotOf(n) + "C"]); }
    G.Skin_Arms?.forEach(m => { m.visible = /Tee|Polo/.test(wear.top); });
    G.Skin_Neck?.forEach(m => { m.visible = /Jumper|Tee/.test(wear.top); });
    G.Skin_Wrists?.forEach(m => { m.visible = /Jumper|Turtle|Blouse/.test(wear.top); });
    G.Skin_Ankles?.forEach(m => { m.visible = /Crop|Jeans/.test(wear.bottom) || /Flats|Sneakers|Leather/.test(wear.shoes); });
  };
  for (const s of ["top", "bottom", "shoes"]) if (!has(s).includes(wear[s])) wear[s] = has(s)[0];

  // small pictures of every piece, taken once from the real models
  const pics = {}; {
    const cam = new THREE.PerspectiveCamera(24, 1, .05, 20), size = renderer.getSize(new THREE.Vector2()), pr = renderer.getPixelRatio(), hid = [], bg = scene.background, fog = scene.fog; renderer.setPixelRatio(1); renderer.setSize(168, 168, false); scene.background = new THREE.Color("#dfe2e6"); scene.fog = null;
    scene.traverse(o => { if ((o.isMesh || o.isLine || o.isLineSegments) && o.visible) { hid.push(o); o.visible = false; } });
    const v = new THREE.Vector3(), all = Object.values(bones), was = all.map(b => [b.position.clone(), b.quaternion.clone(), b.scale.clone()]); skel.pose(); body.updateMatrixWorld(true);   // straight, not mid-step
    for (const n in G) { if (n.startsWith("Skin_")) continue; const s = slotOf(n), b = new THREE.Box3(); G[n].forEach(m => { m.visible = !/^(Belt|Buckle)/.test(m.name); if (!m.visible) return; const p = m.geometry.attributes.position; for (let i = 0; i < p.count; i += 23) { m.getVertexPosition(i, v); b.expandByPoint(m.localToWorld(v)); } }); tint(n, n === START[who][s] ? START[who][s + "C"] : { top: "#c9ccd2", bottom: "#4c5b78", shoes: "#8b6a52" }[s]);
      const c = b.getCenter(new THREE.Vector3()), d = b.getSize(new THREE.Vector3()), r = Math.max(d.x, d.y, s === "shoes" ? d.z * 1.15 : 0) / 2 / Math.tan(cam.fov * Math.PI / 360) * 1.12 + d.z / 2; cam.position.copy(c).add(s === "shoes" ? new THREE.Vector3(.55, .5, .75).normalize().multiplyScalar(r) : new THREE.Vector3(.18, .05, 1).normalize().multiplyScalar(r)); cam.lookAt(c); renderer.render(scene, cam); pics[n] = renderer.domElement.toDataURL("image/png"); G[n].forEach(m => { m.visible = false; }); }
    all.forEach((b, i) => { b.position.copy(was[i][0]); b.quaternion.copy(was[i][1]); b.scale.copy(was[i][2]); }); body.updateMatrixWorld(true); hid.forEach(o => { o.visible = true; }); scene.background = bg; scene.fog = fog; renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y);
  }
  let store = { outfits: {}, worn: {} }; try { const r = await fetch("/outfits.json", { cache: "no-store" }); if (r.ok) store = await r.json(); } catch {}
  store.outfits ??= {}; store.worn ??= {}; const mine = () => (store.outfits[who] ??= {});
  const say = t => { note.textContent = t; }; const note = el("p", { className: "note" }); note.setAttribute("role", "status");
  let queue = Promise.resolve();
  const keep = msg => { store.worn[who] = { ...wear }; const b = JSON.stringify(store, null, 1); queue = queue.then(() => fetch("/outfits", { method: "POST", headers: { "Content-Type": "application/json" }, body: b })).then(r => { if (!r.ok) throw 0; if (msg) say(msg); }).catch(() => say("Could not save. Check that the studio server is running, then try again.")); return queue; };
  const ok = o => o && ["top", "bottom", "shoes"].every(s => G[o[s]]);
  if (ok(store.worn[who])) Object.assign(wear, store.worn[who]);
  const change = (k, v) => { wear[k] = v; apply(); draw(); keep(); };
  const same = o => ["top", "bottom", "shoes", "topC", "bottomC", "shoesC"].every(k => o[k] === wear[k]);
  const name = el("input", { type: "text", maxLength: 40, placeholder: "Outfit name", id: "outfitName" }); name.setAttribute("aria-label", "Outfit name");
  const form = el("form", { className: "save" }, name, el("button", { type: "submit", textContent: "Save outfit" }));
  form.onsubmit = e => { e.preventDefault(); let n = name.value.trim(); if (!n) { let i = 1; while (mine()[`Outfit ${i}`]) i++; n = `Outfit ${i}`; } mine()[n] = { ...wear }; name.value = ""; draw(); keep(`Saved “${n}”.`); };
  const list = el("div", { className: "outfits" }), slots = el("div");
  const draw = () => {
    const at = document.activeElement?.dataset?.k;
    slots.replaceChildren(...["top", "bottom", "shoes"].map(s => el("section", {}, el("h2", { textContent: TITLE[s] }),
      el("div", { className: "pieces" }, ...has(s).map(n => { const b = el("button", { type: "button", onclick: () => change(s, n) }, el("img", { src: pics[n], alt: "" }), el("span", { textContent: LABEL[n] || n.split("_")[1] })); b.dataset.k = n; b.setAttribute("aria-pressed", wear[s] === n); return b; })),
      el("div", { className: "dots" }, ...COLOURS[s].map(c => { const b = el("button", { type: "button", onclick: () => change(s + "C", c), title: c }); b.style.background = c; b.dataset.k = s + c; b.setAttribute("aria-label", `${TITLE[s]} colour ${c}`); b.setAttribute("aria-pressed", wear[s + "C"] === c); return b; }), (() => { const i = el("input", { type: "color", value: wear[s + "C"], title: "Any colour" }); i.setAttribute("aria-label", `${TITLE[s]}: any colour`); i.oninput = () => { wear[s + "C"] = i.value; apply(); }; i.onchange = () => change(s + "C", i.value); return i; })()))));
    const names = Object.keys(mine()); list.replaceChildren(...(names.length ? names.map(n => { const o = mine()[n], w = el("button", { type: "button", className: "wear", onclick: () => { if (!ok(o)) return say(`“${n}” uses a piece that is no longer in the closet.`); Object.assign(wear, o); apply(); draw(); keep(`Wearing “${n}”.`); } }, ...["topC", "bottomC", "shoesC"].map(k => { const d = el("i"); d.style.background = o[k]; return d; }), el("span", { textContent: n })); w.dataset.k = "o" + n; w.setAttribute("aria-pressed", same(o)); const x = el("button", { type: "button", className: "x", textContent: "×", title: `Delete ${n}`, onclick: () => { delete mine()[n]; draw(); keep(`Deleted “${n}”.`); } }); x.setAttribute("aria-label", `Delete ${n}`); return el("div", {}, w, x); }) : [el("p", { className: "note", textContent: "No saved outfits yet. Choose clothes, then save them here." })]));
    if (at) root.querySelector(`[data-k="${CSS.escape(at)}"]`)?.focus({ preventScroll: true });
  };
  root.replaceChildren(slots, el("section", {}, el("h2", { textContent: "Saved outfits" }), list, form, note));
  const show = v => { root.hidden = !v; toggle.setAttribute("aria-expanded", v); document.body.classList.toggle("closetOpen", v); sessionStorage.setItem("closet", v ? 1 : ""); dispatchEvent(new Event("resize")); }; toggle.hidden = false; toggle.onclick = () => show(root.hidden); show(sessionStorage.getItem("closet") === "1");
  apply(); draw(); return { wear, apply, G, put: o => { Object.assign(wear, o); apply(); draw(); } };
}
