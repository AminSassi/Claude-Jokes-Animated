// Renders a story to MP4: drives headless Chrome frame by frame and pipes the frames into ffmpeg.
// Usage: node render.mjs <story-folder> [--audio audio/file.mp3] [--from 0] [--to end] [--fps 30] [--w 1920] [--h 1080] [--out file.mp4] [--gpu] [--subs 0]
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const story = args[0];
const opt = (name, fallback) => { const i = args.indexOf("--" + name); return i < 0 ? fallback : args[i + 1]; };
const flag = (name) => args.includes("--" + name);
const fps = Number(opt("fps", 30)), W = Number(opt("w", 1920)), H = Number(opt("h", 1080));
// ports: fixed by default; --port N uses N for the server and N+1200 for Chrome, so several chunk renders can run side by side
const port = Number(opt("port", 8150)), debugPort = args.includes("--port") ? port + 1200 : 9333;
const chromePath = opt("chrome", "C:/Program Files/Google/Chrome/Application/chrome.exe");
const ffmpegPath = opt("ffmpeg", process.env.FFMPEG || "ffmpeg");
const audioFile = opt("audio", null);
const outFile = path.resolve(root, opt("out", `renders/${story}.mp4`));
fs.mkdirSync(path.dirname(outFile), { recursive: true });
const peekDir = opt("peek", null) ? path.resolve(root, opt("peek")) : null, peekEvery = Number(opt("peekEvery", 6));
if (peekDir) fs.mkdirSync(peekDir, { recursive: true });

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const children = [];
function cleanup() { for (const c of children) { try { c.kill(); } catch {} } }
process.on("exit", cleanup);
process.on("SIGINT", () => process.exit(1));

// 1. local server
const server = spawn(process.execPath, [path.join(root, "serve.mjs"), String(port)], { stdio: "ignore" });
children.push(server);

// 2. headless Chrome
const profile = fs.mkdtempSync(path.join(os.tmpdir(), "film-render-"));
const gl = flag("gpu") ? ["--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist"] : ["--use-angle=swiftshader", "--enable-unsafe-swiftshader"];
const chrome = spawn(chromePath, ["--headless=new", `--remote-debugging-port=${debugPort}`, `--user-data-dir=${profile}`, `--window-size=${W},${H}`,
  "--hide-scrollbars", "--force-device-scale-factor=1", "--disable-gpu-sandbox", "--no-first-run", "--mute-audio", ...gl, "about:blank"], { stdio: "ignore" });
children.push(chrome);

async function target() {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${debugPort}/json/list`)).json();
      const page = list.find((t) => t.type === "page");
      if (page) return page.webSocketDebuggerUrl;
    } catch {}
    await sleep(250);
  }
  throw new Error("Chrome did not start");
}

const ws = new WebSocket(await target());
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let nextId = 1;
const pending = new Map();
ws.onmessage = (ev) => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) { const { res, rej } = pending.get(msg.id); pending.delete(msg.id); msg.error ? rej(new Error(msg.error.message)) : res(msg.result); }
};
const send = (method, params = {}) => new Promise((res, rej) => { const id = nextId++; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async (expression) => {
  const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
  return r.result.value;
};

await send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: 1, mobile: false });
const subs = opt("subs", "1");
await send("Page.navigate", { url: `http://127.0.0.1:${port}/stories/${story}/index.html?ui=0&t=0&w=${W}&h=${H}&subs=${subs}` });
for (let i = 0; i < 240; i++) { if (await evaluate("window.__ready === true").catch(() => false)) break; await sleep(500); }
if (!(await evaluate("window.__ready === true"))) throw new Error("The story page did not become ready");
const info = await evaluate("(() => { const gl = document.querySelector('canvas').getContext('webgl2'); const e = gl.getExtension('WEBGL_debug_renderer_info'); return { duration: __film.duration, gpu: e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : 'unknown' }; })()");
// stop the page's own render loop so only our seeks draw
await evaluate("(() => { const c = document.querySelector('canvas'); window.__frame = (t) => new Promise((res) => { __seek(t); requestAnimationFrame(() => requestAnimationFrame(() => res(__film.time))); }); return true; })()");

const from = Number(opt("from", 0)), to = Math.min(Number(opt("to", info.duration)), info.duration);
const first = Math.round(from * fps), last = Math.round(to * fps);
console.log(`Rendering ${story}: ${from}s to ${to}s, ${last - first} frames at ${W}x${H}, ${fps} fps. Renderer: ${info.gpu}`);

// 3. ffmpeg, fed PNG frames on stdin
const audioArgs = audioFile ? ["-ss", String(from), "-i", path.resolve(root, audioFile)] : [];
const mapArgs = audioFile ? ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-t", String(to - from)] : [];
const ff = spawn(ffmpegPath, ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "png", "-i", "-", ...audioArgs, ...mapArgs,
  "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", outFile], { stdio: ["pipe", "inherit", "inherit"] });
children.push(ff);
const ffDone = new Promise((res, rej) => { ff.on("exit", (code) => (code === 0 ? res() : rej(new Error("ffmpeg exited with code " + code)))); ff.on("error", rej); });

const started = Date.now();
for (let f = first; f < last; f++) {
  await evaluate(`__frame(${f / fps})`);
  const shot = await send("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: W, height: H, scale: 1 } });
  const buf = Buffer.from(shot.data, "base64");
  // --peek <dir> [--peekEvery 6]: also drop every Nth frame as a PNG so reviewers can audit while the render is still running
  if (peekDir && f % peekEvery === 0) fs.writeFileSync(path.join(peekDir, `f_${String(f).padStart(5, "0")}.png`), buf);
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once("drain", r));
  const done = f - first + 1;
  if (done % 30 === 0 || f === last - 1) {
    const per = (Date.now() - started) / done / 1000;
    console.log(`frame ${done}/${last - first}  ${per.toFixed(2)} s/frame  about ${Math.round(per * (last - first - done))} s left`);
  }
}
ff.stdin.end();
await ffDone;
ws.close();
cleanup();
console.log("Wrote " + outFile);
process.exit(0);
