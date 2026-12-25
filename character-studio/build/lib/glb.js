// One room or object -> one .glb: only what is visible, every loose helper removed, walls / ceiling / sky marked for the viewer.
import { GLTFExporter } from "https://cdn.jsdelivr.net/npm/three@0.186.0/examples/jsm/exporters/GLTFExporter.js";
const { THREE } = window.L, V = THREE.Vector3;
const alpha = m => m.transparent || m.alphaTest > 0;
export function tidy(g, name) {
  g.updateWorldMatrix(true, true); const U = g.userData, tag = new Map(); (U.walls || []).forEach(W => { const q = W.userData.wall; tag.set(W, { wall: [...q.n.toArray(), ...q.p.toArray()] }); }); if (U.ceil) tag.set(U.ceil, { ceil: 1 }); g.traverse(o => { if (o.userData.sky) tag.set(o, { sky: 1 }); if (o.isLight) tag.set(o, { light: o.userData.i ?? o.intensity, decay: o.decay }); });
  // floor and ceiling end at the walls
  if (U.walls && U.W) { const w = Math.abs(U.W.right.position.x) * 2, d = Math.abs(U.W.back.position.z) * 2; for (const [o, y] of [[U.floor, 0], [U.ceil, 1]]) if (o) { const p = o.geometry.parameters; if (p?.width > w + .1) { const G = new THREE.PlaneGeometry(w + .02, d + .02), u = G.attributes.uv; for (let i = 0; i < u.count; i++) u.setXY(i, .5 + (u.getX(i) - .5) * w / p.width, .5 + (u.getY(i) - .5) * d / p.height); o.geometry = G; } } }
  const gone = []; g.traverse(o => { if (!o.visible || o.isSkinnedMesh || o.isBone || o.isPoints || o.isLine || o.isSprite || o.isCamera) gone.push(o); }); gone.forEach(o => o.removeFromParent());
  let odd = 0; g.traverse(o => { const t = tag.get(o); o.userData = t || {}; if (o.isMesh) { o.geometry.userData = {}; const f = m => { m.userData = {}; if (m.isShaderMaterial) { odd++; return new THREE.MeshStandardMaterial({ color: "#999" }); } if (m.isMeshBasicMaterial) m.name ||= "Unlit"; for (const k in m) if (m[k]?.isTexture) { m[k].userData = { mimeType: k === "map" && alpha(m) ? "image/png" : "image/jpeg" }; } return m; }; o.material = Array.isArray(o.material) ? o.material.map(f) : f(o.material); } });
  g.name = name; g.visible = true; return { odd, removed: gone.length };
}
export async function save(g, name) { const r = tidy(g, name); await L.idle(150); const b = await new GLTFExporter().parseAsync(g, { binary: true, onlyVisible: false, maxTextureSize: 1024 }); const q = await fetch(`/save?f=raw/${name}.glb`, { method: "POST", body: b }); if (!q.ok) throw new Error("save " + q.status); return { ...r, mb: +(b.byteLength / 1e6).toFixed(1) }; }
