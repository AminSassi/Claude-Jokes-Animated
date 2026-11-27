// Builds audio/kingjoke/mix.m4a = VO + sound effects (a pop on each "piece", a cricket in the silence after "Pineapples").
// Timings come from words.json with the same anchors the story page uses.
// Usage: node audio/kingjoke/build-mix.mjs
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const ff = process.env.FFMPEG || "C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe";
const WORDS = JSON.parse(fs.readFileSync(path.join(dir, "words.json"), "utf8"));
const clean = (w) => w.toLowerCase().replace(/[^a-z']/g, "");
const after = (t, ...words) => {
  for (let i = 0; i < WORDS.length; i++) if (WORDS[i].s >= t && words.every((w, j) => WORDS[i + j] && clean(WORDS[i + j].w).startsWith(w))) return WORDS[i].s;
  return null;
};
const pops = [after(29, "one") ?? 29.1, after(29.3, "piece") ?? 29.7, after(29.9, "time") ?? 30.6, after(36.9, "grape") ?? 37.9].map((t) => t + 0.05);
const pine = after(40, "pineapple");
const sfx = [];
pops.forEach((t) => sfx.push({ t, src: "aevalsrc=exprs='0.9*sin(2*PI*(900-650*t/0.14)*t)*exp(-t*28)':d=0.18:s=44100" }));
if (pine !== null) sfx.push({ t: pine + 0.55, src: "aevalsrc=exprs='0.16*sin(2*PI*4400*t)*(0.5+0.5*sin(2*PI*28*t))*lt(mod(t\\,0.55)\\,0.16)':d=1.7:s=44100" });

const args = ["-y", "-loglevel", "error", "-i", path.join(dir, "vo.mp3")];
sfx.forEach((s) => args.push("-f", "lavfi", "-i", s.src));
const chains = sfx.map((s, i) => `[${i + 1}:a]adelay=${Math.round(s.t * 1000)}|${Math.round(s.t * 1000)},aformat=channel_layouts=stereo[s${i}]`);
const mix = `[0:a]aformat=channel_layouts=stereo[v];[v]${sfx.map((_, i) => `[s${i}]`).join("")}amix=inputs=${sfx.length + 1}:duration=first:normalize=0[out]`;
args.push("-filter_complex", [...chains, mix].join(";"), "-map", "[out]", "-c:a", "aac", "-b:a", "192k", path.join(dir, "mix.m4a"));
const r = spawnSync(ff, args, { stdio: "inherit" });
console.log(r.status === 0 ? `mix.m4a written (${sfx.length} effects; pops at ${pops.map((t) => t.toFixed(2)).join(", ")}${pine !== null ? ", cricket at " + (pine + 0.55).toFixed(2) : ", no pineapples line yet"})` : "ffmpeg failed");
