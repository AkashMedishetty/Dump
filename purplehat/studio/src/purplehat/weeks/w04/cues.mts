// @ts-nocheck -- plain Node script (type stripping needs the .ts extensions)
/**
 * Exports the sound cues of PheWeek-04 from the same simulation and beat sheet the film draws:
 *   node --experimental-strip-types --no-warnings src/purplehat/weeks/w04/cues.mts > /path/cues.json
 *   python3 src/purplehat/weeks/w04/score.py /path/cues.json /path/score.wav
 */
import { simulate, PHASE } from "../../mediums/crowd/sim.ts";
import { venueW04, HALL } from "./venue.ts";
import { SIM, SIM_OFFSET, T, TOTAL, FPS, BPM, CUES, B } from "./timeline.ts";

const ven = venueW04();
const sim = simulate(ven, { frames: TOTAL + SIM_OFFSET + 4, ...SIM, entOpen: T.doors + SIM_OFFSET });
const n = sim.n;
const film = (sf) => sf - SIM_OFFSET;
const seats = [];
for (let i = 0; i < n; i++) {
  if (sim.seatF[i] < 0) continue;
  const s = ven.seats[sim.seat[i]];
  seats.push({ f: film(sim.seatF[i]), x: Math.max(-1, Math.min(1, (s.p.x / 1080) * 2 - 1)), d: (s.p.y - ven.rows[0].seats[0].p.y) / 400 });
}
// per film frame: people walking inside the house, people still outside, mean pan of walkers
const crowd = [];
for (let f = 0; f < TOTAL; f++) {
  const sf = f + SIM_OFFSET;
  let inside = 0, outside = 0, sx = 0;
  for (let i = 0; i < n; i++) {
    const p = sim.phase[sf * n + i];
    if (p === PHASE.off || p === PHASE.seated) continue;
    const x = sim.pos[(sf * n + i) * 2], y = sim.pos[(sf * n + i) * 2 + 1];
    if (y < HALL.y1) { inside++; sx += (x / 1080) * 2 - 1; } else outside++;
  }
  crowd.push([inside, outside, inside ? sx / inside : 0]);
}
const relight = B(27.5) - 12, hop = B(27.5) + 3;
const lead = 0.8 * 0.6 * FPS; // endCardTimes(): strokes start this many frames before the first dot
const end = { beats: T.end, strokes: T.end[0] - lead, word: T.end[2] + 2, tag: T.end[2] + 4, url: T.end[2] + 8 };
process.stderr.write(`[w04] agents ${n}, seated ${seats.length}, last seat f${Math.max(...seats.map((s) => s.f))}\n`);
process.stdout.write(JSON.stringify({ fps: FPS, bpm: BPM, total: TOTAL, T, cues: CUES, seats, crowd, relight, hop, end }));
