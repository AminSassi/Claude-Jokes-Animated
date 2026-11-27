// Builds audio/professor/mix.m4a = VO + real recorded sound effects (CC0 / CC-BY, see sfx/licences.json).
// Cue times are anchored to words.json with after(t, ...words) so they follow the VO; the story is animated to the printed table.
// Levels: every SFX slice is measured (loudest 50 ms RMS) and set relative to the VO's speech level (rel, in dB),
// the SFX bus is then side-chain ducked under the voice, and the master is loudness-normalised to -14 LUFS / -1.5 dBTP.
// Usage: node audio/professor/build-mix.mjs
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const dir = path.dirname(fileURLToPath(import.meta.url));
const sfxDir = path.join(dir, "sfx");
const ff = process.env.FFMPEG || "C:/Users/ma267/tools/ffmpeg/bin/ffmpeg.exe";
const WORDS = JSON.parse(fs.readFileSync(path.join(dir, "words.json"), "utf8"));
const clean = (w) => w.toLowerCase().replace(/[^a-z0-9']/g, "");
const after = (t, ...words) => {
  for (let i = 0; i < WORDS.length; i++) if (WORDS[i].s >= t && words.every((w, j) => WORDS[i + j] && clean(WORDS[i + j].w).startsWith(w))) return WORDS[i].s;
  return null;
};
const run = (args) => spawnSync(ff, ["-hide_banner", ...args], { encoding: "utf8", maxBuffer: 1 << 27 });
const rmsWindows = (file, ss = 0, dur = null, extra = "") => {
  const trim = `atrim=start=${ss}${dur ? `:duration=${dur}` : ""},`;
  const r = run(["-i", file, "-af", `${trim}aresample=44100,aformat=channel_layouts=mono${extra},asetnsamples=2205,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level`, "-f", "null", "-"]);
  return [...r.stderr.matchAll(/RMS_level=(-?[\d.]+|-inf)/g)].map((m) => (m[1] === "-inf" ? -120 : Number(m[1])));
};
const pct = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
const probeDur = (file) => { const m = /Duration: (\d+):(\d+):([\d.]+)/.exec(run(["-i", file]).stderr); return m ? m[1] * 3600 + m[2] * 60 + Number(m[3]) : 0; };

const VO = path.join(dir, "vo.mp3");
const voDur = probeDur(VO);
const voWin = rmsWindows(VO).filter((v) => v > -45);
const voRef = pct(voWin, 0.9);          // loud speech level (50 ms RMS, 90th percentile of voiced windows)

/* ---------- anchors (fallbacks = the brief's approximate times) ---------- */
const A = (v, f) => (v === null ? f : v);
const office = A(after(7, "office"), 7.66);
const T = {
  snatch: 0.9,
  chair: A(after(3.5, "zero"), 3.88) + 0.04,           // 3.92 he jumps up on "zero"
  door: office - 0.11,                                   // 7.55 door shoved open
  bet: A(after(9.5, "bet"), 10.06),
  one: A(after(26, "one"), 26.36),
  two: A(after(32, "two"), 32.94),
  three: A(after(38, "and", "three"), 38.22),
  think: A(after(44.5, "the", "professor"), 44.82),
  ah: A(after(51.5, "ah"), 51.9),
  heres: A(after(54.5, "here's"), 55.14),
  so: A(after(60, "so"), 60.26),
  cls: A(after(62, "class"), 62.18),
  oh: A(after(65.5, "oh"), 65.94),
  first: A(after(67.5, "first"), 67.88),
  twenty: A(after(71, "20"), 71.46),
  second: A(after(78, "second"), 78.66),
  third: A(after(89, "third"), 89.8),
  boyfriend: A(after(92, "boyfriend"), 93.26),
  bucks: A(after(93.5, "bucks"), 94.1),
  legal: A(after(100, "legal"), 100.38)
};

/* ---------- cues ----------
   at = time the sound's HIT lands; hit = where that hit sits inside the slice (s from slice start)
   ss/dur = slice of the source file; rel = loudest 50 ms of the slice relative to the VO speech level (dB) */
const cues = [];
const cue = (label, file, at, o = {}) => cues.push({ label, file, at, ss: 0, dur: null, hit: 0, rel: -14, fi: 0.005, fo: 0.05, pan: 0, ...o });

cue("paper snatched off the desk", "paper_grab.mp3", T.snatch, { ss: 0.0, dur: 0.95, hit: 0.15, rel: -11, fo: 0.2, pan: 0.15 });
cue("chair scrapes back", "chair_scrape.mp3", T.chair, { ss: 0.9, dur: 1.05, hit: 0.1, rel: -15, fo: 0.25, pan: -0.2 });
const stepSlices = [0.13, 0.58, 1.08, 1.53, 2.08, 2.53, 3.08, 3.58];
const doorAt = T.door;
// classroom version: he marches up the aisle to the professor's desk (5.1-8.2 s), no door
[0, 1, 2, 3, 4, 5].forEach((i) => cue(`aisle footstep ${i + 1}`, "steps_tile.mp3", 5.25 + i * 0.47, { ss: stepSlices[i % 8], dur: 0.42, hit: 0.03, rel: -17 + i * 0.4, fo: 0.15, filter: "lowpass=f=2600", pan: (i % 2 ? 0.1 : -0.1) }));
cue("palm slaps the desk", "palm_table.mp3", T.bet, { ss: 0, dur: 0.9, hit: 0.01, rel: -9, fo: 0.3 });
cue("desk thump (body)", "table_hit.mp3", T.bet, { ss: 1.36, dur: 0.6, hit: 0.04, rel: -15, fo: 0.3 });
// chalk only touches the board in the animation windows 27.85-31.35, 34.30-36.35, 39.85-43.00 (real strokes with gaps inside)
cue("chalk board line 1", "chalk_1.mp3", 27.85, { ss: 0.0, dur: 3.5, hit: 0, rel: -17, fi: 0.02, fo: 0.15, pan: 0.18 });
cue("chalk board line 2", "chalk_2.mp3", 34.30, { ss: 0.0, dur: 2.05, hit: 0, rel: -17, fi: 0.02, fo: 0.15, pan: 0.18 });
cue("chalk board line 3", "chalk_3.mp3", 39.85, { ss: 0.88, dur: 3.15, hit: 0, rel: -17, fi: 0.02, fo: 0.15, pan: 0.18 });
cue("time-lapse whoosh", "whoosh_soft.mp3", T.think - 0.02, { ss: 0.25, dur: 1.9, hit: 0.6, rel: -15, fi: 0.1, fo: 0.6 });
// clock: ticks speeding up from 0.55 s apart to 0.12 s apart (time-lapse), last tick ~51.0
{
  const t0 = T.think, t1 = T.ah - 0.9;
  const tickSlices = [0.0, 0.7, 1.45, 2.15, 2.9, 3.6, 4.4, 5.1];
  let t = t0, n = 0;
  while (t <= t1 + 1e-6) {
    const u = (t - t0) / (t1 - t0);
    cue(n === 0 ? "clock ticks speeding up (first)" : "clock tick", "clock_tick.mp3", t, { ss: tickSlices[n % 8], dur: 0.22, hit: 0.03, rel: -21 + 3 * u, fo: 0.08, pan: -0.25, group: "clock" });
    t += 0.55 * Math.pow(0.12 / 0.55, u);
    n++;
  }
}
cue("wallet opened", "wallet_open.mp3", T.heres - 0.54, { ss: 1.55, dur: 0.95, hit: 0.1, rel: -15, fo: 0.2, pan: -0.1 });
cue("crisp banknote snap", "paper_money.mp3", T.heres + 0.06, { ss: 3.12, dur: 0.5, hit: 0.06, rel: -10, fo: 0.15, pan: -0.05 });
cue("bill handed over (paper flick)", "paper_money.mp3", T.heres + 0.66, { ss: 1.28, dur: 0.6, hit: 0.05, rel: -15, fo: 0.2, pan: 0.1 });
[0, 1, 2, 3, 4].forEach((i) => cue(`smart student walks up ${i + 1}`, "steps_tile.mp3", 61.45 + i * 0.45, { ss: stepSlices[(3 + i) % 8], dur: 0.42, hit: 0.03, rel: -16 - Math.min(i, 2) * 1.2, fo: 0.15, pan: 0.2 - i * 0.08 }));
cue("soft church bell (wedding)", "church_bell.mp3", T.first + 0.02, { ss: 0.35, dur: 2.4, hit: 0.1, rel: -17, fi: 0.02, fo: 1.2, filter: "lowpass=f=3200" });
cue("party popper", "cork_pop.mp3", T.twenty + 0.04, { ss: 0.05, dur: 0.6, hit: 0.05, rel: -12, fo: 0.15, pan: 0.1 });
cue("confetti flutter", "paper_rustle.mp3", T.twenty + 0.14, { ss: 0.15, dur: 0.95, hit: 0.0, rel: -19, fi: 0.05, fo: 0.4, pan: -0.1 });
cue("night crickets ambience", "crickets.mp3", T.second - 0.06, { ss: 0.5, dur: T.third - T.second + 0.06, hit: 0, rel: -24, fi: 1.6, fo: 1.3, filter: "highpass=f=900" });
cue("house door opens (night creak)", "door_open_creak.mp3", 79.25, { ss: 0.0, dur: 2.0, hit: 0.1, rel: -17, fo: 0.5, pan: -0.25 });
cue("house door closes (soft latch)", "door_open_close.mp3", 83.2, { ss: 1.2, dur: 1.2, hit: 0.17, rel: -17, fi: 0.03, fo: 0.4, pan: -0.25 });
cue("record scratch", "record_scratch.mp3", T.boyfriend - 0.01, { ss: 0.62, dur: 1.0, hit: 0.08, rel: -11, fo: 0.25 });
cue("dramatic sting (dun-DUN)", "sting_dun.mp3", T.bucks + 1.35, { ss: 0.6, dur: 3.9, hit: 0.7, rel: -11, fo: 1.2 });
cue("professor faints onto the rug (thud)", "body_fall.mp3", 100.2, { ss: 0.0, dur: 0.85, hit: 0.08, rel: -12, fo: 0.3, filter: "lowpass=f=2500" });
cue("whole class bursts out laughing (studio audience)", "audience_laugh.mp3".replace(".mp3", ".wav"), 99.6, { ss: 0.0, dur: 5.6, hit: 0.35, rel: -9, fi: 0.25, fo: 1.6 });
cue("rimshot ba-dum-tss", "rimshot.mp3", T.legal + 0.37, { ss: 0.0, dur: 2.0, hit: 0.0, rel: -8, fo: 0.5 });

/* ---------- measure and build ---------- */
for (const c of cues) {
  c.file = path.join(sfxDir, c.file);
  if (!fs.existsSync(c.file)) throw new Error("missing " + c.file);
  const w = rmsWindows(c.file, c.ss, c.dur, c.filter ? "," + c.filter : "");
  c.peak = Math.max(...w);
  c.gain = voRef + c.rel - c.peak;
  c.start = Math.max(0, c.at - c.hit);
}
const files = [...new Set(cues.map((c) => c.file))];
const args = ["-y", "-loglevel", "error", "-i", VO];
files.forEach((f) => args.push("-i", f));
const chains = [];
const uses = new Map(files.map((f) => [f, cues.filter((c) => c.file === f).length]));
for (const f of files) {
  const n = uses.get(f), idx = files.indexOf(f) + 1;
  chains.push(`[${idx}:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo${n > 1 ? `,asplit=${n}` : ""}${Array.from({ length: n }, (_, k) => `[f${idx}_${k}]`).join("")}`);
}
const used = new Map();
cues.forEach((c, i) => {
  const idx = files.indexOf(c.file) + 1, k = used.get(idx) || 0; used.set(idx, k + 1);
  const d = c.dur ?? 30;
  const L = Math.min(1, 1 - c.pan).toFixed(3), R = Math.min(1, 1 + c.pan).toFixed(3);
  const ms = Math.round(c.start * 1000);
  chains.push(`[f${idx}_${k}]atrim=start=${c.ss}:duration=${d},asetpts=PTS-STARTPTS${c.filter ? "," + c.filter : ""},volume=${c.gain.toFixed(2)}dB,afade=t=in:d=${c.fi},afade=t=out:st=${Math.max(0, d - c.fo).toFixed(3)}:d=${c.fo},pan=stereo|c0=${L}*c0|c1=${R}*c1,adelay=${ms}|${ms}[s${i}]`);
});
const total = voDur + 3;
chains.push(`${cues.map((_, i) => `[s${i}]`).join("")}amix=inputs=${cues.length}:duration=longest:normalize=0[sfx]`);
chains.push(`[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,apad=whole_dur=${total.toFixed(3)},asplit=2[vo][sc]`);
chains.push(`[sfx][sc]sidechaincompress=threshold=0.06:ratio=2.5:attack=15:release=280:knee=6[sfxd]`);
const stems = process.argv.includes("--stems");   // also write vo-stem.wav / sfx-stem.wav (pre-master) for level checks
if (stems) chains.push(`[vo]asplit=2[vo][vost]`, `[sfxd]asplit=2[sfxd][sfxst]`);
chains.push(`[vo][sfxd]amix=inputs=2:duration=first:normalize=0,atrim=duration=${total.toFixed(3)}[out]`);
const pre = path.join(dir, "mix-pre.wav");
args.push("-filter_complex", chains.join(";"), "-map", "[out]", "-ar", "44100", "-c:a", "pcm_f32le", pre);
if (stems) args.push("-map", "[vost]", "-c:a", "pcm_f32le", path.join(dir, "vo-stem.wav"), "-map", "[sfxst]", "-c:a", "pcm_f32le", "-t", total.toFixed(3), path.join(dir, "sfx-stem.wav"));
let r = spawnSync(ff, args, { encoding: "utf8", maxBuffer: 1 << 27 });
if (r.status !== 0) { console.log(r.stderr); process.exit(1); }

// two-pass loudness normalisation to -14 LUFS, true peak -1.5 dB
const m1 = run(["-i", pre, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr;
const j = JSON.parse(m1.slice(m1.lastIndexOf("{"), m1.lastIndexOf("}") + 1));
const ln = `loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`;
const out = path.join(dir, "mix.m4a");
r = run(["-y", "-loglevel", "error", "-i", pre, "-af", `${ln},alimiter=limit=0.84:attack=2:release=50:level=false,aresample=44100`, "-ar", "44100", "-ac", "2", "-c:a", "aac", "-b:a", "192k", out]);
if (r.status !== 0) { console.log(r.stderr); process.exit(1); }
fs.unlinkSync(pre);

/* ---------- report ---------- */
const fmt = (t) => t.toFixed(2).padStart(6);
console.log(`VO ${voDur.toFixed(2)} s, speech ref ${voRef.toFixed(1)} dB RMS(50ms); mix ${total.toFixed(2)} s -> ${out}`);
console.log(" time(hit)  start   rel dB  sound                                   file");
let clockShown = 0;
for (const c of [...cues].sort((a, b) => a.at - b.at)) {
  if (c.group === "clock") { if (clockShown++) continue; const ticks = cues.filter((x) => x.group === "clock"); console.log(`${fmt(c.at)}  ${fmt(c.start)}   ${String(c.rel).padStart(4)}   clock: ${ticks.length} ticks ${ticks[0].at.toFixed(2)}-${ticks[ticks.length - 1].at.toFixed(2)} speeding up   clock_tick.mp3`); continue; }
  console.log(`${fmt(c.at)}  ${fmt(c.start)}   ${String(c.rel).padStart(4)}   ${c.label.padEnd(40)}${path.basename(c.file)}`);
}
