// Poly Pizza bulk downloader (used 2026-11-16 to build the 29-character library).
// No API key needed: the user page HTML embeds every bundle's models with their S3 ids, and the GLB lives at static.poly.pizza/<S3ID>.glb.
// Usage: node polypizza-fetch.mjs <outDir> [user=Quaternius] ["Bundle Name" ...]
//   default bundles: the four Quaternius character packs.
import fs from "node:fs";
import path from "node:path";

const UA = { "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36" };
const BS = String.fromCharCode(92);
const clean = (s) => s.split(BS + "u002F").join("/");          // the page JSON escapes "/" as /
const outDir = process.argv[2] || "characters";
const user = process.argv[3] || "Quaternius";
const want = process.argv.length > 4 ? process.argv.slice(4) : ["Ultimate Modular Men Pack", "Ultimate Modular Women Pack", "Animated Men Pack", "Animated Women Pack"];

// 1) bundles -> [{ id: PublicID, s3: S3ID }]
const page = clean(await (await fetch("https://poly.pizza/u/" + user, { headers: UA })).text());
const bundles = {};
for (const name of want) {
  const at = page.indexOf('"Name":"' + name + '"');
  if (at < 0) { console.log("bundle not found:", name); continue; }
  const start = page.lastIndexOf('{"Models":[', at);
  bundles[name] = [...page.slice(start, at).matchAll(/"PublicID":"([^"]+)","S3ID":"([^"]+)"/g)].map((m) => ({ id: m[1], s3: m[2] }));
  console.log(name, "models:", bundles[name].length);
}

// 2) download each GLB, read its JSON chunk for clips/bones/materials, write manifest.json
function glbInfo(buf) {
  const len = buf.readUInt32LE(12);
  const j = JSON.parse(buf.slice(20, 20 + len).toString("utf8"));
  return { animations: (j.animations || []).map((a) => a.name), bones: j.skins?.[0]?.joints?.length ?? 0, meshes: (j.meshes || []).length,
    materials: (j.materials || []).map((m) => m.name), extensions: j.extensionsRequired || [] };
}
fs.mkdirSync(path.join(outDir, "models"), { recursive: true });
const manifest = [], used = new Set();
for (const [pack, models] of Object.entries(bundles)) {
  for (const m of models) {
    const html = clean(await (await fetch("https://poly.pizza/m/" + m.id, { headers: UA })).text());
    const title = (html.match(/property="og:title" content="([^"]+)"/) || html.match(/"Title":"([^"]+)"/) || [])[1] || m.id;
    const licence = (html.match(/"Licence":"([^"]+)"/) || html.match(/(CC0|CC-BY[^"<]{0,10})/) || [])[1] || "unknown";
    const name = title.replace(/ by Quaternius.*$/i, "").replace(/\s*[-|].*Poly Pizza.*$/i, "").replace(/^Free\s+/i, "").replace(/\s+3D Model.*$/i, "").trim();
    let slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
    if (pack.startsWith("Animated")) slug += "-lite";
    while (used.has(slug)) slug += "-2";
    used.add(slug);
    const res = await fetch(`https://static.poly.pizza/${m.s3}.glb`, { headers: UA });   // also: .glb.br (brotli), .jpg (thumbnail)
    if (!res.ok) { console.log("FAILED", name, res.status); continue; }
    const buf = Buffer.from(await res.arrayBuffer());
    if (buf.slice(0, 4).toString() !== "glTF") { console.log("NOT GLB", name); continue; }
    const file = `models/${slug}.glb`;
    fs.writeFileSync(path.join(outDir, file), buf);
    manifest.push({ id: slug, name, pack, file, bytes: buf.length, licence, author: user, source: "https://poly.pizza/m/" + m.id, s3: m.s3, ...glbInfo(buf) });
    console.log(slug.padEnd(30), String(buf.length).padStart(8), licence);
  }
}
fs.writeFileSync(path.join(outDir, "manifest.json"), JSON.stringify(manifest, null, 1));
console.log("total:", manifest.length);
