// Office set with two moods: "day1" (bright welcome morning, busy desks) and "week4" (sunset, emptied out).
import * as THREE from "three";

function canvasTexture(w, h, draw) {
  const canvas = document.createElement("canvas");
  canvas.width = w; canvas.height = h;
  draw(canvas.getContext("2d"), w, h);
  const texture = new THREE.CanvasTexture(canvas);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

function sign(lines, width, height, { bg = "#f4f1ea", fg = "#1c2430", weight = 700, glow = 0, border = null } = {}) {
  lines = [].concat(lines);
  const texture = canvasTexture(1024, Math.round((1024 * height) / width), (g, w, h) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    if (border) { g.strokeStyle = border; g.lineWidth = 18; g.strokeRect(9, 9, w - 18, h - 18); }
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    const rowH = h / lines.length;
    lines.forEach((text, i) => {
      let size = Math.min(rowH * 0.62, 150) * (i === 0 ? 1 : 0.62);
      g.font = `${weight} ${size}px 'Segoe UI', Arial, sans-serif`;
      while (g.measureText(text).width > w * 0.86 && size > 16) { size -= 3; g.font = `${weight} ${size}px 'Segoe UI', Arial, sans-serif`; }
      g.fillText(text, w / 2, rowH * (i + 0.5) + 3);
    });
  });
  const material = new THREE.MeshStandardMaterial({ map: texture, roughness: 0.75 });
  if (glow) { material.emissive = new THREE.Color("#ffffff"); material.emissiveMap = texture; material.emissiveIntensity = glow; }
  return new THREE.Mesh(new THREE.PlaneGeometry(width, height), material);
}

function skyline(sunset) {
  return canvasTexture(2048, 512, (g, w, h) => {
    const sky = g.createLinearGradient(0, 0, 0, h);
    if (sunset) { sky.addColorStop(0, "#3b3a6b"); sky.addColorStop(0.45, "#d9736a"); sky.addColorStop(0.8, "#ffc27a"); sky.addColorStop(1, "#ffe2a8"); }
    else { sky.addColorStop(0, "#6fb1f0"); sky.addColorStop(0.7, "#cfe8ff"); sky.addColorStop(1, "#f2f8ff"); }
    g.fillStyle = sky; g.fillRect(0, 0, w, h);
    let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (const [shade, base, tall] of sunset ? [["#7a4a66", 0.5, 0.3], ["#3d2b4a", 0.62, 0.3]] : [["#a9c3dc", 0.5, 0.3], ["#7f9dbb", 0.62, 0.3]]) {
      let x = -20;
      while (x < w) {
        const bw = 50 + rnd() * 90, bh = h * (1 - base) + rnd() * h * tall;
        g.fillStyle = shade; g.fillRect(x, h - bh, bw, bh);
        g.fillStyle = sunset ? "rgba(255,214,140,0.75)" : "rgba(255,255,255,0.35)";
        for (let wy = h - bh + 10; wy < h - 8; wy += 16) for (let wx = x + 8; wx < x + bw - 10; wx += 14) if (rnd() > (sunset ? 0.55 : 0.4)) g.fillRect(wx, wy, 7, 9);
        x += bw + 4 + rnd() * 14;
      }
    }
  });
}

export function buildOffice(stage) {
  const scene = stage.scene;
  const set = new THREE.Group(), day1 = new THREE.Group(), week4 = new THREE.Group();
  scene.add(set); set.add(day1, week4);
  scene.fog = null;

  const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...extra });
  const box = (parent, w, h, d, material, x, y, z, shadow = true) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), typeof material === "string" ? mat(material) : material);
    mesh.position.set(x, y, z); mesh.castShadow = shadow; mesh.receiveShadow = true; parent.add(mesh); return mesh;
  };

  // floor: warm wood planks
  const wood = canvasTexture(512, 512, (g, w, h) => {
    g.fillStyle = "#9a7350"; g.fillRect(0, 0, w, h);
    for (let row = 0; row < 8; row++) {
      const y = row * 64, off = (row % 2) * 128;
      for (let col = -1; col < 3; col++) {
        const tone = 0.9 + ((row * 7 + col * 13) % 9) / 45;
        g.fillStyle = `rgb(${154 * tone | 0},${115 * tone | 0},${80 * tone | 0})`;
        g.fillRect(col * 256 + off + 1, y + 1, 254, 62);
      }
    }
  });
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping; wood.repeat.set(9, 7);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(26, 20), new THREE.MeshStandardMaterial({ map: wood, roughness: 0.42, metalness: 0.0 }));
  floor.rotation.x = -Math.PI / 2; floor.position.z = 2; floor.receiveShadow = true; set.add(floor);
  box(set, 7.2, 0.02, 4.6, mat("#2c4a5e", { roughness: 1 }), 0.5, 0.01, -0.1, false);
  box(set, 6.6, 0.024, 4.0, mat("#3c6480", { roughness: 1 }), 0.5, 0.012, -0.1, false);

  // shell
  const wall = mat("#ece5d8"), accent = mat("#2f6f73"), trim = mat("#3a4350");
  box(set, 24, 0.9, 0.3, wall, 0, 0.45, -7.2);
  box(set, 24, 0.8, 0.3, wall, 0, 3.4, -7.2);
  for (let x = -11; x <= 11; x += 2.2) box(set, 0.16, 2.2, 0.34, trim, x, 1.95, -7.2);
  box(set, 24, 0.08, 0.5, trim, 0, 0.92, -7.05);
  const skyDay = skyline(false), skySunset = skyline(true);
  const sky = new THREE.Mesh(new THREE.PlaneGeometry(46, 11.5), new THREE.MeshBasicMaterial({ map: skyDay, toneMapped: false, color: "#d2d2d2" }));
  sky.position.set(0, 3.2, -12); set.add(sky);
  box(set, 0.3, 3.8, 20, accent, -11.3, 1.9, 2);
  box(set, 0.3, 3.8, 20, wall, 11.3, 1.9, 2);
  box(set, 26, 0.2, 20, mat("#f1ede6"), 0, 3.9, 2, false);
  box(set, 0.06, 0.16, 20, trim, -11.12, 0.08, 2, false);

  // left wall: doorway + company motto
  box(set, 0.12, 2.3, 1.5, mat("#1c2228"), -11.12, 1.15, 0.5, false);
  box(set, 0.16, 2.45, 0.12, wall, -11.1, 1.22, -0.3); box(set, 0.16, 2.45, 0.12, wall, -11.1, 1.22, 1.3); box(set, 0.16, 0.12, 1.72, wall, -11.1, 2.4, 0.5);
  for (const z of [4.3, -5.2]) {
    const motto = sign(["BRIGHTSIDE", "INC.", "Our people are our", "greatest resource"], 3.0, 2.0, { bg: "#2f6f73", fg: "#f6f1e4" });
    motto.rotation.y = Math.PI / 2; motto.position.set(-11.12, 2.3, z); set.add(motto);
  }

  // right wall: cafeteria doorway with a warm glow
  box(set, 0.12, 2.5, 2.4, mat("#ffcf8a", { emissive: "#ffb45a", emissiveIntensity: 0.75 }), 1.1, 1.25, -7.0, false).scale.set(18, 1, 0.05);
  box(set, 0.14, 2.65, 0.2, trim, -0.05, 1.32, -6.96); box(set, 0.14, 2.65, 0.2, trim, 2.25, 1.32, -6.96);
  const cafe = sign("CAFETERIA", 2.7, 0.56, { bg: "#f6c343", fg: "#2a2416", glow: 0.35 });
  cafe.position.set(1.1, 2.95, -6.9); set.add(cafe);
  const teamPoster = sign(["TEAMWORK", "makes the dream work"], 3.2, 1.5, { bg: "#e9a23b", fg: "#2b2118" });
  teamPoster.rotation.y = -Math.PI / 2; teamPoster.position.set(11.12, 2.2, 0.1); set.add(teamPoster);
  box(set, 0.7, 1.9, 0.9, mat("#c2413a", { roughness: 0.4 }), 10.7, 0.95, 1.6);                       // vending machine
  box(set, 0.05, 1.1, 0.6, mat("#ffe9c9", { emissive: "#ffd9a0", emissiveIntensity: 1.2 }), 10.33, 1.15, 1.6, false);
  box(set, 0.36, 0.9, 0.36, mat("#f2f2f0"), 10.7, 0.45, 3.2);                                          // water cooler
  const jug = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.42, 14), mat("#7fc4ef", { roughness: 0.15, transparent: true, opacity: 0.8 }));
  jug.position.set(10.7, 1.12, 3.2); jug.castShadow = true; set.add(jug);

  // ceiling lights
  const panel = mat("#ffffff", { emissive: "#fff6e6", emissiveIntensity: 2.2 });
  for (const z of [-5, -1.5, 2]) for (const x of [-8, -4, 0, 4, 8]) box(set, 1.6, 0.04, 0.5, panel, x, 3.78, z, false);
  const shade = mat("#22303a", { roughness: 0.5 }), bulb = mat("#fff0c8", { emissive: "#ffd98a", emissiveIntensity: 3 });
  for (const x of [-1.6, 0.5, 2.6]) {
    const s = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.3, 20, 1, true), shade); s.material.side = THREE.DoubleSide; s.position.set(x, 3.0, -0.3); set.add(s);
    box(set, 0.02, 0.7, 0.02, trim, x, 3.5, -0.3, false);
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), bulb); b.position.set(x, 2.93, -0.3); set.add(b);
  }

  // desks: two rows behind the meeting spot
  const top = mat("#e3d2b3", { roughness: 0.55 }), leg = mat("#4d5661"), dark = mat("#1e242b", { roughness: 0.5 });
  const screen = mat("#9fd3ff", { emissive: "#6fb6ff", emissiveIntensity: 0.9 });
  const chairColors = ["#3f6fb5", "#c2553d", "#4d9a78", "#8a5fb0", "#d49a2a"];
  const seats = [];
  let n = 0;
  for (const z of [-4.0, -5.6]) for (const x of [-8.4, -6, -3.6, -1.2, 1.2, 3.6, 6, 8.4]) {
    box(set, 1.6, 0.05, 0.8, top, x, 0.74, z);
    for (const [dx, dz] of [[-0.72, -0.32], [0.72, -0.32], [-0.72, 0.32], [0.72, 0.32]]) box(set, 0.05, 0.72, 0.05, leg, x + dx, 0.36, z + dz);
    box(set, 0.66, 0.4, 0.03, dark, x, 1.1, z - 0.14); box(set, 0.6, 0.34, 0.012, screen, x, 1.1, z - 0.122, false);
    box(set, 0.08, 0.16, 0.08, dark, x, 0.85, z - 0.14); box(set, 0.44, 0.02, 0.15, mat("#e8e6e1"), x, 0.775, z + 0.14);
    box(set, 0.09, 0.11, 0.09, mat(chairColors[(n + 2) % 5]), x + 0.5, 0.82, z + 0.1);
    const chair = mat(chairColors[n++ % 5], { roughness: 0.65 });
    box(set, 0.48, 0.07, 0.46, chair, x, 0.45, z + 0.66); box(set, 0.46, 0.52, 0.06, chair, x, 0.78, z + 0.9); box(set, 0.06, 0.42, 0.06, leg, x, 0.21, z + 0.66);
    box(set, 0.5, 0.04, 0.5, leg, x, 0.02, z + 0.66);
    seats.push({ x, z: z + 0.42, facing: Math.PI });
  }

  // plants
  const leaf = mat("#3f8a55", { flatShading: true }), pot = mat("#d9d2c4", { roughness: 0.9 });
  for (const [x, z, s] of [[-10.4, -6.2, 1.2], [10.4, -6.2, 1.2], [-10.5, 4.2, 1], [10.5, -4.4, 0.9], [-4.9, -6.5, 0.8], [4.9, -6.5, 0.8]]) {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.22 * s, 0.16 * s, 0.45 * s, 10), pot); p.position.set(x, 0.225 * s, z); p.castShadow = true; set.add(p);
    for (let i = 0; i < 6; i++) {
      const blob = new THREE.Mesh(new THREE.IcosahedronGeometry((0.2 + (i % 3) * 0.06) * s, 0), leaf);
      blob.position.set(x + Math.sin(i * 2.4) * 0.16 * s, (0.62 + i * 0.17) * s, z + Math.cos(i * 2.4) * 0.16 * s); blob.rotation.set(i, i * 2, i * 3); blob.castShadow = true; set.add(blob);
    }
  }

  // day 1 dressing: welcome banner and balloons
  const banner = sign(["WELCOME", "TO THE TEAM!"], 2.7, 1.15, { bg: "#24406b", fg: "#ffffff" });
  banner.rotation.y = -Math.PI / 2; banner.position.set(4.7, 3.0, 0.1); day1.add(banner);
  box(day1, 0.015, 0.4, 0.015, trim, 4.7, 3.7, -1.2, false); box(day1, 0.015, 0.4, 0.015, trim, 4.7, 3.7, 1.4, false);
  const balloonColors = ["#e2483d", "#f6c343", "#3f8fd6", "#4dab72", "#b565c9"];
  [[4.7, 3.2, -1.55], [4.8, 2.92, -1.8], [4.6, 2.8, -1.45], [4.7, 3.2, 1.75], [4.8, 2.92, 2.0], [4.6, 2.8, 1.65]].forEach(([x, y, z], i) => {
    const b = new THREE.Mesh(new THREE.SphereGeometry(0.2, 18, 14), mat(balloonColors[i % 5], { roughness: 0.25 }));
    b.scale.y = 1.2; b.position.set(x, y, z); b.castShadow = true; day1.add(b);
  });

  // manager desks: nameplates on both days; by week four they are abandoned
  const managerDesks = [];
  [[0, "TEAM LEADER"], [3, "SUPERVISOR"], [6, "PROJECT MANAGER"]].forEach(([i, title]) => {
    const seat = seats[i], x = seat.x, z = seat.z - 0.42;
    const plate = new THREE.Group(); plate.position.set(x - 0.38, 0.765, z + 0.3); set.add(plate);
    const face = sign([title], 0.36, 0.09, { bg: "#20262e", fg: "#f2d27a", weight: 800 });
    face.position.set(0, 0.045, 0.012); face.rotation.x = -0.35; plate.add(face);
    box(plate, 0.37, 0.1, 0.02, mat("#5a3d22", { roughness: 0.4 }), 0, 0.045, 0, true).rotation.x = -0.35;
    // week four: cold coffee, a hopeful note, a jacket left on the chair
    const mug = new THREE.Mesh(new THREE.CylinderGeometry(0.045, 0.04, 0.1, 14), mat("#f4f1ea", { roughness: 0.35 }));
    mug.position.set(x + 0.32, 0.815, z + 0.18); mug.castShadow = true; week4.add(mug);
    const coffee = new THREE.Mesh(new THREE.CircleGeometry(0.04, 14), mat("#3b2416", { roughness: 0.2 }));
    coffee.rotation.x = -Math.PI / 2; coffee.position.set(x + 0.32, 0.857, z + 0.18); week4.add(coffee);
    const note = sign(["BACK IN", "5 MIN"], 0.12, 0.12, { bg: "#ffe766", fg: "#2b2b2b", weight: 800 });
    note.position.set(x + 0.14, 1.17, z - 0.11); note.rotation.z = 0.08; week4.add(note);
    const jacket = box(week4, 0.44, 0.34, 0.07, mat("#2b3346", { roughness: 0.9 }), x, 0.86, z + 0.95);
    jacket.rotation.x = -0.12;
    managerDesks.push({ title, x, z });
  });

  // trash bins: tidy on day one, overflowing once the janitor is gone
  const bin = (parent, x, z) => {
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.17, 0.5, 18, 1, true), mat("#59636e", { roughness: 0.5, side: THREE.DoubleSide }));
    m.position.set(x, 0.25, z); m.castShadow = true; parent.add(m); return m;
  };
  bin(day1, -6.4, -1.9);
  bin(week4, -6.4, -1.9);
  const paper = mat("#f2efe6", { roughness: 0.95, flatShading: true }), cup = mat("#c94a3a", { roughness: 0.5 });
  let r = 11; const rnd = () => (r = (r * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 26; i++) {
    const heap = i < 16;
    const ball = new THREE.Mesh(new THREE.IcosahedronGeometry(0.055 + rnd() * 0.035, 0), i % 7 === 3 ? cup : paper);
    const ang = rnd() * Math.PI * 2, rad = heap ? rnd() * 0.16 : 0.28 + rnd() * 0.55;
    ball.position.set(-6.4 + Math.cos(ang) * rad, heap ? 0.52 + rnd() * 0.22 - rad * 0.6 : 0.05, -1.9 + Math.sin(ang) * rad);
    ball.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3); ball.castShadow = true; week4.add(ball);
  }
  const pizza = box(week4, 0.42, 0.05, 0.42, mat("#c9a26b", { roughness: 0.9 }), -6.0, 0.03, -1.35); pizza.rotation.y = 0.5;

  // the notice board: one missing poster, and it is the janitor
  const board = new THREE.Group(); board.position.set(-5.5, 0, -2.6); board.rotation.y = Math.PI / 2 - 0.25; week4.add(board);
  box(board, 1.9, 1.3, 0.06, mat("#b08a5a", { roughness: 0.95 }), 0, 1.5, 0);
  box(board, 0.06, 2.15, 0.06, leg, -0.88, 1.07, -0.05); box(board, 0.06, 2.15, 0.06, leg, 0.88, 1.07, -0.05);
  const poster = new THREE.Mesh(new THREE.PlaneGeometry(0.82, 1.06), new THREE.MeshStandardMaterial({ roughness: 0.9, map: canvasTexture(400, 520, (g) => {
    g.fillStyle = "#fffaf0"; g.fillRect(0, 0, 400, 520);
    g.fillStyle = "#c8221b"; g.font = "900 76px 'Segoe UI', Arial"; g.textAlign = "center"; g.fillText("MISSING", 200, 86);
    g.fillStyle = "#e9e3d2"; g.fillRect(90, 108, 220, 200);
    g.fillStyle = "#e3b21d"; g.beginPath(); g.ellipse(200, 168, 64, 40, 0, Math.PI, 0); g.fill(); g.fillRect(126, 166, 148, 10);
    g.fillStyle = "#d9a57c"; g.beginPath(); g.arc(200, 214, 44, 0, 7); g.fill();
    g.fillStyle = "#6b4a2b"; g.fillRect(168, 236, 64, 12);
    g.fillStyle = "#f08c1e"; g.beginPath(); g.ellipse(200, 316, 96, 56, 0, Math.PI, 0); g.fill();
    g.fillStyle = "#1c2430"; g.font = "900 52px 'Segoe UI', Arial"; g.fillText("JANITOR", 200, 372);
    g.font = "700 26px 'Segoe UI', Arial"; g.fillText("Last seen near", 200, 420); g.fillText("the CAFETERIA", 200, 452);
    g.fillStyle = "#c8221b"; g.font = "800 28px 'Segoe UI', Arial"; g.fillText("REWARD!", 200, 500);
  }) }));
  poster.position.set(0, 1.5, 0.04); poster.rotation.z = -0.025; board.add(poster);
  for (const [px, py] of [[-0.36, 1.98], [0.36, 1.98]]) {
    const pin = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 6), mat("#c8221b", { roughness: 0.3 })); pin.position.set(px, py, 0.05); board.add(pin);
  }

  // the janitor's abandoned mop and bucket, next to the board
  const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.32, 18, 1, true), mat("#e3b21d", { roughness: 0.45, side: THREE.DoubleSide }));
  bucket.position.set(-4.75, 0.16, -2.05); bucket.castShadow = true; week4.add(bucket);
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.185, 18), mat("#6f8f9f", { roughness: 0.1 })); water.rotation.x = -Math.PI / 2; water.position.set(-4.75, 0.27, -2.05); week4.add(water);
  const mop = box(week4, 0.035, 1.5, 0.035, mat("#8a6a45"), -4.92, 0.78, -2.3); mop.rotation.x = -0.2; mop.rotation.z = 0.12;
  const wet = sign(["CAUTION", "WET FLOOR"], 0.36, 0.56, { bg: "#f2c417", fg: "#1c1c1c" });
  wet.position.set(-4.2, 0.3, -2.45); wet.rotation.set(0, 0.6, 0); wet.castShadow = true; week4.add(wet);
  const wetBack = wet.clone(); wetBack.rotateY(Math.PI); week4.add(wetBack);

  const moods = {
    day1: { sky: skyDay, key: ["#fff1dc", 2.9, [6, 8, 7]], fill: 0.55, rim: ["#bcd6ff", 2.2, [-4, 5, -9]], exposure: 0.86, tint: [1, 1, 1], panel: 1.5, env: 0.36 },
    week4: { sky: skySunset, key: ["#ffb877", 2.9, [-8, 4.2, 7]], fill: 0.42, rim: ["#ff9a5a", 2.6, [3, 3.5, -9]], exposure: 0.98, tint: [1.05, 0.98, 0.9], panel: 0.9, env: 0.3 }
  };
  function setMood(name) {
    const m = moods[name];
    day1.visible = name === "day1"; week4.visible = name === "week4";
    sky.material.map = m.sky;
    stage.key.color.set(m.key[0]); stage.key.intensity = m.key[1]; stage.key.position.set(...m.key[2]); stage.key.target.position.set(0, 0, -1);
    stage.fill.intensity = m.fill;
    stage.rim.color.set(m.rim[0]); stage.rim.intensity = m.rim[1]; stage.rim.position.set(...m.rim[2]);
    stage.renderer.toneMappingExposure = m.exposure;
    stage.grade.uniforms.tint.value.set(...m.tint);
    panel.emissiveIntensity = m.panel;
    scene.environmentIntensity = m.env;
  }
  setMood("day1");
  return { setMood, seats, managerDesks };
}
