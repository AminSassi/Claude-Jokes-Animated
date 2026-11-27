// Royal throne room: dais and throne at the back (z = -6), red carpet to the doors (z = +9),
// pillars, banners, sun shafts, a golden fruit bowl, a side door for the guards and the Canadian's covered crate.
import * as THREE from "three";
import { makeBanana } from "../hands.js";

function canvasTexture(w, h, draw) {
  const canvas = document.createElement("canvas");
  canvas.width = w; canvas.height = h;
  draw(canvas.getContext("2d"), w, h);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

export function buildThrone(stage) {
  const scene = stage.scene;
  const set = new THREE.Group(); scene.add(set);
  scene.fog = new THREE.Fog("#2a1f1a", 16, 34);

  const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...extra });
  const box = (parent, w, h, d, material, x, y, z, shadow = true) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = shadow; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const cyl = (parent, rt, rb, h, material, x, y, z, seg = 20) => {
    const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = true; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };
  const gold = mat("#d9a63a", { roughness: 0.28, metalness: 0.85 });
  const stone = mat("#cbbfa8", { roughness: 0.85 });
  const stoneDark = mat("#8f8473", { roughness: 0.9 });
  const velvet = mat("#8e1b22", { roughness: 0.95 });

  // marble checker floor
  const marble = canvasTexture(512, 512, (g, w, h) => {
    for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) {
      g.fillStyle = (x + y) % 2 ? "#e8e0d0" : "#b9ab93"; g.fillRect(x * 128, y * 128, 128, 128);
      g.strokeStyle = "rgba(90,70,50,0.25)"; g.lineWidth = 2; g.strokeRect(x * 128, y * 128, 128, 128);
    }
    g.strokeStyle = "rgba(120,100,80,0.18)"; g.lineWidth = 1.5;
    let s = 3; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 40; i++) { g.beginPath(); let px = r() * w, py = r() * h; g.moveTo(px, py); for (let k = 0; k < 5; k++) { px += (r() - 0.5) * 60; py += (r() - 0.5) * 60; g.lineTo(px, py); } g.stroke(); }
  });
  marble.wrapS = marble.wrapT = THREE.RepeatWrapping; marble.repeat.set(7, 10);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 20), new THREE.MeshStandardMaterial({ map: marble, roughness: 0.25, metalness: 0.05 }));
  floor.rotation.x = -Math.PI / 2; floor.position.z = 1.5; floor.receiveShadow = true; set.add(floor);

  // red carpet with gold edges, from the doors up to the dais
  box(set, 2.2, 0.02, 14, velvet, 0, 0.011, 2.4, false);
  box(set, 0.08, 0.024, 14, gold, -1.1, 0.012, 2.4, false); box(set, 0.08, 0.024, 14, gold, 1.1, 0.012, 2.4, false);

  // walls and ceiling
  const wallTex = canvasTexture(512, 512, (g, w, h) => {
    g.fillStyle = "#c9b99c"; g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) for (let col = -1; col < 5; col++) {
      const off = (row % 2) * 64, tone = 0.88 + ((row * 5 + col * 11) % 7) / 40;
      g.fillStyle = `rgb(${201 * tone | 0},${185 * tone | 0},${156 * tone | 0})`;
      g.fillRect(col * 128 + off + 3, row * 64 + 3, 122, 58);
    }
  });
  wallTex.wrapS = wallTex.wrapT = THREE.RepeatWrapping;
  const wallMat = (rx, ry) => { const t = wallTex.clone(); t.needsUpdate = true; t.repeat.set(rx, ry); return new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }); };
  box(set, 14, 7, 0.4, wallMat(7, 3.5), 0, 3.5, -7.6);
  box(set, 0.4, 7, 5.7, wallMat(3, 3.5), -6.6, 3.5, -5.65);
  box(set, 0.4, 7, 12.5, wallMat(6.2, 3.5), -6.6, 3.5, 5.25);
  box(set, 0.4, 4.2, 1.8, wallMat(1, 2.1), -6.6, 4.9, -1.9);

  // the punishment room behind the side door: torch-lit stone, a barrel, a helpful sign
  const cell = new THREE.Group(); set.add(cell);
  const cellStone = mat("#6d6458", { roughness: 0.95 });
  box(cell, 3.6, 0.1, 5.4, mat("#4a433b", { roughness: 0.95 }), -8.6, 0.0, -1.9, false);
  box(cell, 3.6, 0.2, 5.4, mat("#3a2a1e"), -8.6, 3.3, -1.9, false);
  box(cell, 0.3, 3.4, 5.4, cellStone, -10.45, 1.7, -1.9);
  box(cell, 3.6, 3.4, 0.3, cellStone, -8.6, 1.7, -4.65);
  box(cell, 3.6, 3.4, 0.3, cellStone, -8.6, 1.7, 0.85);
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.86, 20), mat("#7a5532", { roughness: 0.85 }));
  barrel.position.set(-7.25, 0.43, -1.9); barrel.castShadow = true; barrel.receiveShadow = true; cell.add(barrel);
  for (const y of [0.14, 0.72]) { const hoop = new THREE.Mesh(new THREE.TorusGeometry(0.345, 0.018, 6, 24), mat("#2b2b2b", { metalness: 0.7, roughness: 0.4 })); hoop.rotation.x = Math.PI / 2; hoop.position.set(-7.25, y, -1.9); cell.add(hoop); }
  const rule = (() => {
    const t = canvasTexture(512, 256, (g, w, h) => { g.fillStyle = "#e8d9b0"; g.fillRect(0, 0, w, h); g.strokeStyle = "#5a3a1a"; g.lineWidth = 10; g.strokeRect(8, 8, w - 16, h - 16);
      g.fillStyle = "#5a1a12"; g.textAlign = "center"; g.font = "900 64px Georgia, serif"; g.fillText("ONE PIECE", w / 2, 108); g.fillText("AT A TIME", w / 2, 190); });
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 0.7), new THREE.MeshStandardMaterial({ map: t, roughness: 0.9 }));
    m.position.set(-10.28, 2.1, -1.9); m.rotation.y = Math.PI / 2; cell.add(m); return m;
  })();
  // shelves of confiscated fruit
  box(cell, 0.5, 0.06, 2.2, mat("#5a3a22"), -10.05, 1.15, -3.3);
  const cellLight = new THREE.PointLight("#ff9a40", 9, 7, 1.4); cellLight.position.set(-9.2, 2.6, -1.0); cell.add(cellLight);
  const cellTorch = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.32, 10), new THREE.MeshBasicMaterial({ color: "#ffb347", toneMapped: false })); cellTorch.position.set(-10.2, 2.7, -0.3); cell.add(cellTorch);
  box(set, 0.4, 7, 20, wallMat(10, 3.5), 6.6, 3.5, 1.5);
  // front wall with the grand doorway (3 m x 4.2 m) and daylight outside
  box(set, 5.5, 7, 0.4, wallMat(2.75, 3.5), -4.25, 3.5, 11.4);
  box(set, 5.5, 7, 0.4, wallMat(2.75, 3.5), 4.25, 3.5, 11.4);
  box(set, 3.0, 2.8, 0.4, wallMat(1.5, 1.4), 0, 5.6, 11.4);
  box(set, 3.4, 0.35, 0.3, stoneDark, 0, 4.35, 11.15);
  const daylight = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 4.4), new THREE.MeshBasicMaterial({ color: "#fff1d2", toneMapped: false }));
  daylight.position.set(0, 2.1, 11.62); daylight.rotation.y = Math.PI; set.add(daylight);
  const frontLeafMat = mat("#4a2f1c", { roughness: 0.8 });
  const frontLeaves = [-1, 1].map((s) => {
    const hinge = new THREE.Group(); hinge.position.set(s * 1.5, 0, 11.17); set.add(hinge);
    box(hinge, 1.5, 4.2, 0.1, frontLeafMat, -s * 0.75, 2.1, 0);
    box(hinge, 0.06, 4.2, 0.13, mat("#2b1b10"), -s * 1.47, 2.1, 0, false);
    const r = new THREE.Mesh(new THREE.TorusGeometry(0.12, 0.02, 6, 16), gold); r.position.set(-s * 1.05, 1.5, -0.07); hinge.add(r);
    return { hinge, s };
  });
  function setFrontDoor(open) { for (const { hinge, s } of frontLeaves) hinge.rotation.y = s * open * 1.35; }
  setFrontDoor(0);
  box(set, 14, 0.3, 20, mat("#5a3b28", { roughness: 0.9 }), 0, 7, 1.5, false);
  for (let z = -6; z <= 10; z += 2.5) box(set, 13.2, 0.35, 0.35, mat("#4a2f1f"), 0, 6.7, z, false);

  // pillars down both sides of the carpet
  for (const x of [-3.6, 3.6]) for (const z of [-4.2, -0.6, 3.0, 6.6]) {
    cyl(set, 0.36, 0.36, 6.2, stone, x, 3.4, z, 24);
    box(set, 0.95, 0.3, 0.95, stoneDark, x, 0.15, z); box(set, 0.95, 0.3, 0.95, stoneDark, x, 6.55, z);
    cyl(set, 0.4, 0.4, 0.1, gold, x, 0.35, z, 24);
  }

  // tall windows on the right wall with warm sun shafts
  for (const z of [-3.0, 1.6, 6.0]) {
    box(set, 0.1, 3.4, 1.3, mat("#ffe9b8", { emissive: "#ffd98a", emissiveIntensity: 1.6 }), 6.38, 3.6, z, false);
    box(set, 0.16, 3.6, 0.12, stoneDark, 6.36, 3.6, z - 0.7); box(set, 0.16, 3.6, 0.12, stoneDark, 6.36, 3.6, z + 0.7);
    box(set, 0.16, 0.12, 0.2, stoneDark, 6.36, 3.6, z);
    const shaft = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 9), new THREE.MeshBasicMaterial({ color: "#ffd890", transparent: true, opacity: 0.07, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending }));
    shaft.position.set(3.6, 2.6, z); shaft.rotation.set(0, 0, -0.62); set.add(shaft);
  }

  // banners on the back wall and torches on the left wall
  const crest = canvasTexture(256, 512, (g, w, h) => {
    g.fillStyle = "#8e1b22"; g.fillRect(0, 0, w, h);
    g.fillStyle = "#d9a63a"; g.fillRect(12, 0, 10, h); g.fillRect(w - 22, 0, 10, h);
    g.beginPath(); g.moveTo(0, h); g.lineTo(w / 2, h - 60); g.lineTo(w, h); g.fillStyle = "#2a1f1a"; g.fill();
    g.fillStyle = "#d9a63a"; g.font = "900 120px Georgia, serif"; g.textAlign = "center"; g.fillText("♛", w / 2, 230);
  });
  for (const x of [-4.4, 4.4]) {
    const banner = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 3.6), new THREE.MeshStandardMaterial({ map: crest, roughness: 0.95 }));
    banner.position.set(x, 4.2, -7.38); set.add(banner);
    box(set, 1.8, 0.08, 0.08, gold, x, 6.05, -7.35);
  }
  const flames = [];
  for (const z of [-3.0, 1.6, 6.0]) {
    box(set, 0.12, 0.5, 0.12, mat("#3a2a1e"), -6.3, 2.5, z);
    const flame = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.32, 10), new THREE.MeshBasicMaterial({ color: "#ffb347", toneMapped: false }));
    flame.position.set(-6.3, 2.92, z); set.add(flame); flames.push(flame);
    const light = new THREE.PointLight("#ff9a40", 4, 6, 1.6); light.position.set(-6.0, 3.0, z); set.add(light);
  }

  // dais, throne and the princess's chair
  box(set, 6.4, 0.3, 3.0, stoneDark, 0, 0.15, -5.9);
  box(set, 5.2, 0.3, 2.4, stone, 0, 0.45, -6.1);
  box(set, 2.2, 0.32, 0.6, velvet, 0, 0.16, -4.15);
  const throne = new THREE.Group(); throne.position.set(0, 0.6, -6.6); set.add(throne);
  box(throne, 1.3, 0.5, 1.0, gold, 0, 0.25, 0);
  box(throne, 1.1, 0.12, 0.9, velvet, 0, 0.56, 0.02);
  box(throne, 1.3, 2.4, 0.18, gold, 0, 1.2, -0.45);
  box(throne, 1.0, 1.9, 0.06, velvet, 0, 1.25, -0.34);
  box(throne, 0.16, 0.5, 0.95, gold, -0.62, 0.75, 0); box(throne, 0.16, 0.5, 0.95, gold, 0.62, 0.75, 0);
  for (const x of [-0.58, 0, 0.58]) { const orb = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 10), gold); orb.position.set(x, 2.5, -0.45); throne.add(orb); }

  // the golden fruit bowl the king keeps pointing at: bananas, grapes, apples, oranges, a melon
  const bowl = new THREE.Group(); bowl.position.set(2.15, 0, -4.35); set.add(bowl);
  cyl(bowl, 0.18, 0.28, 0.9, gold, 0, 0.45, 0, 20);
  const dish = new THREE.Mesh(new THREE.SphereGeometry(0.62, 28, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2.4), mat("#d9a63a", { roughness: 0.28, metalness: 0.85, side: THREE.DoubleSide }));
  dish.position.y = 1.32; dish.castShadow = true; bowl.add(dish);
  const fruitMat = { banana: mat("#f2cf3a", { roughness: 0.55 }), grape: mat("#5a2a6e", { roughness: 0.3 }), apple: mat("#c8261d", { roughness: 0.35 }), orange: mat("#f08a1c", { roughness: 0.6 }), melon: mat("#4f8a2f", { roughness: 0.5 }), stem: mat("#4b3a22") };
  const banana = (parent, x, y, z, ry, s = 1) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.set(0, ry, 0); g.scale.setScalar(s); parent.add(g);
    const b = makeBanana(0.3, 0.034, fruitMat.banana); b.rotation.x = 1.3; g.add(b);
    return g;
  };
  const bunch = (parent, x, y, z, ry, s = 1) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; parent.add(g); for (let i = 0; i < 5; i++) banana(g, (i - 2) * 0.018, i * 0.012, 0, (i - 2) * 0.3, s); return g; };
  const grapes = (parent, x, y, z, s = 1, n = 22) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); parent.add(g);
    let k = 5; const r = () => (k = (k * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) { const layer = Math.floor(i / 5), rad = 0.07 - layer * 0.012, a = i * 2.39 + r(); const b = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 8), fruitMat.grape); b.position.set(Math.cos(a) * rad, -layer * 0.042, Math.sin(a) * rad); b.castShadow = true; g.add(b); }
    const st = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.06, 5), fruitMat.stem); st.position.y = 0.04; g.add(st);
    return g;
  };
  const ball = (parent, m, r, x, y, z) => { const b = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 12), m); b.position.set(x, y, z); b.castShadow = true; parent.add(b); return b; };
  ball(bowl, fruitMat.melon, 0.2, -0.1, 1.42, -0.12);
  for (const [x, z] of [[0.22, 0.1], [-0.25, 0.2], [0.05, 0.3]]) ball(bowl, fruitMat.apple, 0.075, x, 1.36, z);
  for (const [x, z] of [[0.3, -0.18], [-0.32, -0.05]]) ball(bowl, fruitMat.orange, 0.08, x, 1.37, z);
  const bowlBananas = bunch(bowl, -0.05, 1.55, 0.08, 1.75, 1.0);
  const bowlGrapes = grapes(bowl, -0.2, 1.62, 0.12, 1.25);
  bowlGrapes.rotation.z = 0.5;

  // side door on the left wall (where the guards take people)
  const doorFrame = new THREE.Group(); doorFrame.position.set(-6.38, 0, -1.9); set.add(doorFrame);
  box(doorFrame, 0.3, 3.0, 0.22, stoneDark, 0.05, 1.5, -1.0); box(doorFrame, 0.3, 3.0, 0.22, stoneDark, 0.05, 1.5, 1.0); box(doorFrame, 0.3, 0.25, 2.2, stoneDark, 0.05, 3.0, 0);
  const leafMat = mat("#5a3a22", { roughness: 0.85 });
  const leaves = [-1, 1].map((s) => {
    const hinge = new THREE.Group(); hinge.position.set(0.12, 0, s * 0.88); doorFrame.add(hinge);
    const leaf = box(hinge, 0.08, 2.75, 0.88, leafMat, 0, 1.38, -s * 0.44);
    for (const y of [0.6, 2.2]) box(hinge, 0.1, 0.07, 0.86, mat("#2b2b2b", { metalness: 0.7, roughness: 0.4 }), 0.01, y, -s * 0.44);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.06, 0.012, 6, 14), gold); ring.position.set(0.07, 1.3, -s * 0.78); ring.rotation.y = Math.PI / 2; hinge.add(ring);
    return { hinge, s };
  });
  function setDoor(open) { for (const { hinge, s } of leaves) hinge.rotation.y = s * open * 1.45; }
  setDoor(0);

  // the Canadian's crate: covered by a cloth until the reveal
  const crate = new THREE.Group(); set.add(crate);
  const plank = mat("#a9814f", { roughness: 0.9 });
  box(crate, 0.9, 0.55, 0.6, plank, 0, 0.275, 0);
  for (const y of [0.08, 0.47]) { box(crate, 0.92, 0.07, 0.62, mat("#7d5b33"), 0, y, 0); }
  const pineMat = canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = "#b57a1e"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "#5e3b0c"; g.lineWidth = 6;
    for (let i = -8; i < 16; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32 + 256, 256); g.stroke(); g.beginPath(); g.moveTo(i * 32 + 256, 0); g.lineTo(i * 32, 256); g.stroke(); }
    g.fillStyle = "#e3b44a"; for (let y = 16; y < 256; y += 32) for (let x = 16; x < 256; x += 32) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); }
  });
  const pine = new THREE.MeshStandardMaterial({ map: pineMat, roughness: 0.75 });
  const leaf = mat("#3f7a2a", { roughness: 0.7, flatShading: true });
  const pineapple = (parent, x, y, z, tilt = 0) => {
    const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.z = tilt; parent.add(g);
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.13, 16, 12), pine); body.scale.set(1, 1.45, 1); body.castShadow = true; g.add(body);
    for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.26 + (i % 3) * 0.06, 4), leaf); const a = i * 0.7; c.position.set(Math.cos(a) * 0.03, 0.29, Math.sin(a) * 0.03); c.rotation.set(Math.sin(a) * 0.45, 0, -Math.cos(a) * 0.45); g.add(c); }
    return g;
  };
  [[-0.25, -0.12], [0.05, -0.12], [0.3, -0.1], [-0.2, 0.15], [0.12, 0.14]].forEach(([x, z], i) => pineapple(crate, x, 0.68, z, (i - 2) * 0.12));
  pineapple(crate, -0.05, 0.98, 0.02, 0.2);
  // lid with a maple-leaf stamp
  const stamp = canvasTexture(256, 256, (g, w, h) => {
    g.fillStyle = "#b08654"; g.fillRect(0, 0, w, h);
    g.strokeStyle = "rgba(80,50,20,0.35)"; g.lineWidth = 3; for (let y = 42; y < h; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.fillStyle = "#b3262c";
    const P = [[0.5, 0.08], [0.56, 0.24], [0.66, 0.18], [0.63, 0.38], [0.82, 0.28], [0.78, 0.4], [0.92, 0.44], [0.74, 0.56], [0.78, 0.64], [0.53, 0.62], [0.52, 0.88], [0.48, 0.88], [0.47, 0.62], [0.22, 0.64], [0.26, 0.56], [0.08, 0.44], [0.22, 0.4], [0.18, 0.28], [0.37, 0.38], [0.34, 0.18], [0.44, 0.24]];
    g.beginPath(); P.forEach(([x, y], i) => (i ? g.lineTo(x * w, y * h) : g.moveTo(x * w, y * h))); g.closePath(); g.fill();
  });
  const lid = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.06, 0.66), [plank, plank, new THREE.MeshStandardMaterial({ map: stamp, roughness: 0.85 }), plank, plank, plank]);
  lid.castShadow = true; crate.add(lid);
  const front = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.36), new THREE.MeshStandardMaterial({ map: stamp, roughness: 0.85, transparent: false }));
  front.position.set(0, 0.29, 0.305); crate.add(front);
  // until the reveal the pineapples sit inside (only their crowns would poke out, so they start hidden)
  const fruitInside = crate.children.filter((c) => c.isGroup);
  function revealCrate(k) {
    // 0 = closed, 1 = lid knocked off to the side
    const e = Math.min(1, k * 1.4);
    lid.position.set(0.15 * e + 0.55 * e * e, 0.585 + Math.sin(e * Math.PI) * 0.35 - e * 0.55, 0.0);
    lid.rotation.set(0, 0, -e * 1.9);
    fruitInside.forEach((p, i) => { p.visible = k > 0.001; p.position.y = (i === fruitInside.length - 1 ? 0.98 : 0.68) - 0.35 * (1 - Math.min(1, k * 2)); });
  }
  revealCrate(0);

  // hand props: a bunch of bananas and a little sack of grapes
  const handBananas = new THREE.Group(); bunch(handBananas, 0, 0, 0, 0, 1.0);
  const handGrapes = new THREE.Group(); grapes(handGrapes, 0, 0, 0, 1.0, 20);

  // a little pile in the corner: the previous suitors' fruit (a running gag in the background)
  const pile = new THREE.Group(); pile.position.set(-5.4, 0, -5.8); set.add(pile);
  for (let i = 0; i < 7; i++) banana(pile, (i % 3) * 0.12 - 0.12, 0.04 + Math.floor(i / 3) * 0.04, (i % 2) * 0.1, i, 0.9);
  ball(pile, fruitMat.apple, 0.07, 0.25, 0.07, 0.1); ball(pile, fruitMat.orange, 0.075, -0.2, 0.075, 0.18);

  function lights() {
    stage.key.color.set("#ffe2b0"); stage.key.intensity = 3.0; stage.key.position.set(7, 9, 3); stage.key.target.position.set(0, 0, -2);
    stage.fill.intensity = 0.5;
    stage.rim.color.set("#ff9a5a"); stage.rim.intensity = 2.4; stage.rim.position.set(-4, 5, -8);
    stage.renderer.toneMappingExposure = 0.9;
    stage.grade.uniforms.tint.value.set(1.04, 0.98, 0.9);
    scene.environmentIntensity = 0.3;
  }
  lights();
  function tick(t) { flames.forEach((f, i) => { f.scale.set(1, 0.85 + Math.sin(t * 13 + i * 2) * 0.12 + Math.sin(t * 7.3 + i) * 0.08, 1); }); }

  return { setDoor, setFrontDoor, revealCrate, crate, handBananas, handGrapes, bowl, bowlBananas, bowlGrapes, tick, throneSeat: [0, -6.4] };
}
