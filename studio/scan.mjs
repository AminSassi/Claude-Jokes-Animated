// Runs a story's continuity checker in headless Chrome and prints the problems it finds.
// Usage: node scan.mjs <story-folder> [fps]
import { spawn } from "node:child_process";
import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const root = path.dirname(fileURLToPath(import.meta.url));
const story = process.argv[2], fps = Number(process.argv[3] || 10);
const port = 8190 + Math.floor(Math.random() * 20), dbg = 9500 + Math.floor(Math.random() * 90);
const kids = []; process.on("exit", () => kids.forEach((c) => { try { c.kill(); } catch {} }));
kids.push(spawn(process.execPath, [path.join(root, "serve.mjs"), String(port)], { stdio: "ignore" }));
kids.push(spawn("C:/Program Files/Google/Chrome/Application/chrome.exe", ["--headless=new", `--remote-debugging-port=${dbg}`, `--user-data-dir=${fs.mkdtempSync(path.join(os.tmpdir(), "scan-"))}`,
  "--window-size=540,960", "--use-angle=d3d11", "--enable-gpu", "--ignore-gpu-blocklist", "--disable-gpu-sandbox", "--mute-audio", "about:blank"], { stdio: "ignore" }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let url; for (let i = 0; i < 80 && !url; i++) { try { url = (await (await fetch(`http://127.0.0.1:${dbg}/json/list`)).json()).find((t) => t.type === "page")?.webSocketDebuggerUrl; } catch {} if (!url) await sleep(250); }
const ws = new WebSocket(url); await new Promise((r) => (ws.onopen = r));
let id = 1; const pend = new Map(); const errs = [];
ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id && pend.has(m.id)) { const p = pend.get(m.id); pend.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } if (m.method === "Runtime.exceptionThrown") errs.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
const send = (method, params = {}) => new Promise((res, rej) => { const n = id++; pend.set(n, { res, rej }); ws.send(JSON.stringify({ id: n, method, params })); });
const ev = async (expression) => { const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
await send("Runtime.enable");
await send("Page.navigate", { url: `http://127.0.0.1:${port}/stories/${story}/index.html?ui=0&t=0&w=270&h=480` });
let ok = false; for (let i = 0; i < 120 && !ok; i++) { ok = await ev("window.__ready === true").catch(() => false); if (!ok) await sleep(500); }
if (!ok) { console.log("PAGE NOT READY", errs.join("\n")); process.exit(1); }
const expr = process.argv[4];
if (expr) { console.log(JSON.stringify(await ev(expr), null, 1)); process.exit(0); }
const out = await ev(`__scan(${fps})`);
console.log(out.length ? out.join("\n") : "no problems found");
if (errs.length) console.log("page errors:\n" + errs.join("\n"));
process.exit(0);
