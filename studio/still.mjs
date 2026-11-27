// Fast GPU stills. Usage:
//   node still.mjs <page-path?query> <out.png> [--w 1280] [--h 720] [--times 1,2.5,9] [--cols 4] [--settle 400]
// With --times the page must expose window.__seek(t); frames are joined into one contact sheet.
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (name, fallback) => { const i = args.indexOf("--" + name); return i < 0 ? fallback : args[i + 1]; };
const page = args[0], out = path.resolve(args[1]);
const W = Number(opt("w", 1280)), H = Number(opt("h", 720)), settle = Number(opt("settle", 400));
const times = opt("times", null)?.split(",").map(Number);
const port = 8160 + Math.floor(Math.random() * 30), debugPort = 9400 + Math.floor(Math.random() * 90);
const ffmpeg = process.env.FFMPEG || "C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe";
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const kids = [];
process.on("exit", () => { for (const c of kids) { try { c.kill(); } catch {} } });

kids.push(spawn(process.execPath, [path.join(root, "serve.mjs"), String(port)], { stdio: "ignore" }));
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "film-still-"));
kids.push(spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", `--remote-debugging-port=${debugPort}`, `--user-data-dir=${profile}`,
  `--window-size=${W},${H}`, "--hide-scrollbars", "--force-device-scale-factor=1", "--disable-gpu-sandbox", "--no-first-run", "--mute-audio",
  "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "about:blank"], { stdio: "ignore" }));

let wsUrl;
for (let i = 0; i < 80 && !wsUrl; i++) {
  try { wsUrl = (await (await fetch(`http://127.0.0.1:${debugPort}/json/list`)).json()).find((t) => t.type === "page")?.webSocketDebuggerUrl; } catch {}
  if (!wsUrl) await sleep(250);
}
const ws = new WebSocket(wsUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let id = 1; const pending = new Map(); const logs = [];
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); }
  if (m.method === "Runtime.exceptionThrown") logs.push("EXCEPTION: " + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === "Runtime.consoleAPICalled" && ["error", "warning"].includes(m.params.type)) logs.push(m.params.type + ": " + m.params.args.map((a) => a.value ?? a.description).join(" "));
};
const send = (method, params = {}) => new Promise((res, rej) => { const n = id++; pending.set(n, { res, rej }); ws.send(JSON.stringify({ id: n, method, params })); });
const evaluate = async (expression) => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };

await send("Runtime.enable");
await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false });
await send("Page.navigate", { url: `http://127.0.0.1:${port}/${page}` });
let ready = false;
for (let i = 0; i < 120 && !ready; i++) { ready = await evaluate("window.__ready === true").catch(() => false); if (!ready) await sleep(500); }
if (logs.length) console.log(logs.slice(0, 12).join("\n"));
if (!ready) { console.log("PAGE NOT READY"); process.exit(1); }
const grab = async () => Buffer.from((await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: W, height: H, scale: 1 } })).data, "base64");
const raf = "new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true))))";

if (!times) {
  await sleep(settle);
  fs.writeFileSync(out, await grab());
} else {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "film-frames-"));
  let n = 0;
  for (const t of times) {
    await evaluate(`(__seek(${t}), ${raf})`);
    fs.writeFileSync(path.join(dir, `f${String(n++).padStart(3, "0")}.png`), await grab());
  }
  const cols = Number(opt("cols", Math.min(4, times.length))), rows = Math.ceil(times.length / cols);
  const r = spawnSync(ffmpeg, ["-y", "-loglevel", "error", "-framerate", "1", "-i", path.join(dir, "f%03d.png"), "-vf", `scale=${Math.round(1920 / cols)}:-1,tile=${cols}x${rows}`, "-frames:v", "1", out]);
  if (r.status !== 0) console.log(String(r.stderr));
}
if (logs.length > 12) console.log(`(${logs.length} console messages)`);
console.log("wrote " + out);
ws.close();
process.exit(0);
