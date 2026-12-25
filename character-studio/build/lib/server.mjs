// Reads the video project (never writes there) and saves exports into character-studio/library. node server.mjs
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url)), src = path.resolve("D:/Work/Weird Stories"), lib = path.resolve(here, "../../library"), port = 5191;
const T = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".jpg": "image/jpeg", ".png": "image/png" };
http.createServer((q, r) => { const u = new URL(q.url, "http://x"), p = decodeURIComponent(u.pathname);
  if (p === "/save" && q.method === "POST") { const ok = ["http://localhost:" + port, "http://localhost:5190"].includes(q.headers.origin); if (ok) r.setHeader("Access-Control-Allow-Origin", q.headers.origin); if (!ok) { r.writeHead(403); return r.end(); } const n = u.searchParams.get("f"); if (!/^(raw|pics|people)\/[\w-]+\.(glb|jpg|json)$/.test(n)) { r.writeHead(400); return r.end(); } const f = path.join(lib, n), w = fs.createWriteStream(f + ".part"); q.pipe(w); w.on("finish", () => { fs.renameSync(f + ".part", f); r.end("ok"); }); return; }
  const [root, f] = p.startsWith("/lib/") ? [here, path.join(here, p.slice(5))] : p.startsWith("/library/") ? [lib, path.join(lib, p.slice(9))] : [src, path.join(src, p)];
  if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": T[path.extname(f)] || "application/octet-stream", "Cache-Control": "no-cache" }); fs.createReadStream(f).pipe(r);
}).listen(port, "127.0.0.1", () => console.log("exporter on " + port));
