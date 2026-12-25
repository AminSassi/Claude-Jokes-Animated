// Local-only static server. /changes tells the open page to reload when a file is edited.
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const root = path.dirname(fileURLToPath(import.meta.url)), port = 5190;
const types = { ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".glb": "model/gltf-binary", ".png": "image/png", ".jpg": "image/jpeg", ".json": "application/json" };
const clients = new Set(); let t;
fs.watch(root, { recursive: true }, (_, f) => { if (!/^(index\.html|models[\\/][^\\/]+\.glb)$/.test(f || "")) return; clearTimeout(t); t = setTimeout(() => clients.forEach(c => c.write("data: reload\n\n")), 200); });
http.createServer((q, r) => {
  const url = decodeURIComponent(new URL(q.url, "http://x").pathname);
  if (url === "/changes") { r.writeHead(200, { "Content-Type": "text/event-stream", "Cache-Control": "no-store" }); r.write(":ok\n\n"); clients.add(r); q.on("close", () => clients.delete(r)); return; }
  if (url === "/outfits" && q.method === "POST") {   // the closet saves here; only from this page
    if (q.headers.origin !== "http://localhost:" + port || !/^application\/json/.test(q.headers["content-type"] || "")) { r.writeHead(403); return r.end(); }
    let b = ""; q.on("data", d => { b += d; if (b.length > 1e6) q.destroy(); }); q.on("end", () => { try { const j = JSON.parse(b); if (!j.outfits || !j.worn) throw 0; const p = path.join(root, "outfits.json"); fs.writeFileSync(p + ".tmp", JSON.stringify(j, null, 1)); fs.renameSync(p + ".tmp", p); r.writeHead(204); } catch { r.writeHead(400); } r.end(); }); return; }
  const f = path.join(root, url === "/" ? "index.html" : url);
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end("not found"); }
  r.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream", "Cache-Control": "no-store" }); fs.createReadStream(f).pipe(r);
}).listen(port, "127.0.0.1", () => console.log("Character studio on http://localhost:" + port));
