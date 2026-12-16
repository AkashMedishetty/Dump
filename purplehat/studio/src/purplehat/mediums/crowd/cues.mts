// @ts-nocheck -- plain Node script (type stripping needs the .ts extensions)
/**
 * Exports the sound cues of PheMedium-crowd from the same simulation the film draws (plain Node, no bundler):
 *   node --experimental-strip-types --no-warnings src/purplehat/mediums/crowd/cues.mts v > /path/cues-v.json
 * Then: python3 src/purplehat/mediums/crowd/score.py /path/cues-v.json /path/score-v.wav
 */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { simulate, venueVertical, venueHorizontal, PHASE } from "./sim.ts";
import { SIM, SIM_OFFSET, T, TOTAL, FPS, BPM, FOLLOW } from "./timeline.ts";

const here = path.dirname(fileURLToPath(import.meta.url));
const src = fs.readFileSync(path.join(here, "../../../phe/brand/phe-logo.js"), "utf8");
const GEO = JSON.parse(src.match(/export const GEOMETRY = (\{.*?\});\n/)![1]);
const o = (process.argv[2] ?? "v") as "v" | "h";
const ven = o === "v" ? venueVertical(GEO) : venueHorizontal(GEO);
const sim = simulate(ven, { frames: TOTAL + SIM_OFFSET + 2, ...SIM[o] });
const n = sim.n;
const film = (sf: number) => sf - SIM_OFFSET;
const xn = (x: number) => Math.max(-1, Math.min(1, (x / ven.W) * 2 - 1));
const seats: { f: number; x: number; y: number; hall: number }[] = [];
const scans: { f: number; x: number }[] = [];
for (let i = 0; i < n; i++) {
  if (i === sim.you) continue;
  if (sim.seatF[i] >= 0) {
    const s = ven.seats[sim.seat[i]];
    seats.push({ f: film(sim.seatF[i]), x: xn(s.p.x), y: (s.p.y - ven.mark.y) / (160 * ven.mark.k), hall: s.hall });
  }
  if (sim.scanF[i] >= 0) scans.push({ f: film(sim.scanF[i]), x: xn(sim.pos[(sim.scanF[i] * n + i) * 2]) });
}
// walkers on screen per film frame (and their mean pan)
const walk: [number, number][] = [];
for (let f = 0; f < TOTAL; f++) {
  const sf = f + SIM_OFFSET;
  let c = 0, sx = 0;
  for (let i = 0; i < n; i++) {
    const p = sim.phase[sf * n + i];
    if (p === PHASE.off || p === PHASE.seated) continue;
    const y = sim.pos[(sf * n + i) * 2 + 1];
    if (y > ven.H + 20) continue;
    c++;
    sx += xn(sim.pos[(sf * n + i) * 2]);
  }
  walk.push([c, c ? sx / c : 0]);
}
const youSeat = film(sim.seatF[sim.you]);
const last = Math.max(...seats.filter((s) => true).map((s) => s.f));
process.stderr.write(`[crowd ${o}] agents ${n}, seats ${seats.length}, scans ${scans.length}, last seat f${last}, you (sim) f${youSeat}, you land f${T.youLand}, P f${film(sim.seatF[sim.dotAgents.P])} h f${film(sim.seatF[sim.dotAgents.h])}\n`);
process.stdout.write(JSON.stringify({ fps: FPS, bpm: BPM, total: TOTAL, T, follow: FOLLOW[o], seats, scans, walk, n }));
