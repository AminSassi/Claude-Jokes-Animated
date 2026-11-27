// Parallel chunk renderer: splits a story into time ranges, renders them side by side (each its own server + headless Chrome),
// drops review frames for auditors while rendering, then joins the parts and muxes the audio.
// Usage:
//   node render-chunks.mjs <story> --cuts 0,12,24,36 --end 103.6 [--jobs 4] [--w 1080 --h 1920] [--audio audio/x.m4a] [--out renders/x.mp4] [--only 2,3] [--peekEvery 6]
//   --only re-renders just those chunk numbers (parts already on disk are reused), then re-joins everything.
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const story = args[0];
const opt = (n, d) => { const i = args.indexOf("--" + n); return i < 0 ? d : args[i + 1]; };
const ff = process.env.FFMPEG || "C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe";
const W = opt("w", "1080"), H = opt("h", "1920"), jobs = Number(opt("jobs", 4)), peekEvery = opt("peekEvery", "6");
const end = Number(opt("end"));
const cuts = opt("cuts").split(",").map(Number);
const bounds = [...cuts, end];
const only = opt("only", null)?.split(",").map(Number) ?? null;
const work = path.join(root, "renders", story + "-chunks");
fs.mkdirSync(work, { recursive: true });
const out = path.resolve(root, opt("out", `renders/${story}.mp4`));

const tasks = [];
for (let i = 0; i < bounds.length - 1; i++) if (!only || only.includes(i)) tasks.push(i);
console.log(`chunks: ${bounds.length - 1}, rendering ${tasks.join(",")} with ${jobs} parallel jobs`);

function runChunk(i) {
  return new Promise((res, rej) => {
    const from = bounds[i], to = bounds[i + 1];
    const part = path.join(work, `part_${String(i).padStart(2, "0")}.mp4`);
    const peek = path.join(work, `peek_${String(i).padStart(2, "0")}`);
    fs.rmSync(peek, { recursive: true, force: true });
    const a = [path.join(root, "render.mjs"), story, "--gpu", "--w", W, "--h", H, "--from", String(from), "--to", String(to), "--out", part,
      "--port", String(8300 + i * 7), "--peek", peek, "--peekEvery", peekEvery];
    const log = fs.createWriteStream(path.join(work, `log_${String(i).padStart(2, "0")}.txt`));
    const p = spawn(process.execPath, a, { cwd: root, env: { ...process.env, FFMPEG: ff } });
    p.stdout.pipe(log); p.stderr.pipe(log);
    p.on("exit", (code) => { console.log(`chunk ${i} (${from}-${to}s) ${code === 0 ? "done" : "FAILED " + code}`); code === 0 ? res() : rej(new Error("chunk " + i)); });
  });
}

const queue = [...tasks];
await Promise.all(Array.from({ length: Math.min(jobs, queue.length) }, async () => { while (queue.length) await runChunk(queue.shift()); }));

// join (stream copy) + mux audio
const list = path.join(work, "list.txt");
fs.writeFileSync(list, bounds.slice(0, -1).map((_, i) => `file 'part_${String(i).padStart(2, "0")}.mp4'`).join("\n"));
const silent = path.join(work, "joined.mp4");
let r = spawnSync(ff, ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", silent], { stdio: "inherit" });
if (r.status !== 0) process.exit(1);
const audio = opt("audio", null);
if (audio) {
  r = spawnSync(ff, ["-y", "-loglevel", "error", "-i", silent, "-i", path.resolve(root, audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-shortest", "-movflags", "+faststart", out], { stdio: "inherit" });
} else fs.copyFileSync(silent, out);
console.log(r.status === 0 ? "Wrote " + out : "mux failed");
