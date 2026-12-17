/**
 * Week 8 sound-cue export. Bundle and run:
 *   npx esbuild src/purplehat/weeks/w08/cues.ts --bundle --platform=node --format=esm --loader:.json=json --outfile=/tmp/w08cues.mjs && node /tmp/w08cues.mjs > cues.json
 * Per frame: whether the pen is down, how much ink it laid (paper units) and how many times it landed, plus the
 * film's scripted events. score.py turns this into the soundtrack.
 */
import { itemAt } from "../../mediums/plotter/scene";
import { getFilm, T, FPS, BEAT, DURATION, type Pass } from "./film";

const F = getFilm();
const passes: Array<{ p: Pass; kind: string }> = [];
F.badges.forEach((b, i) => b.passes.forEach((p) => passes.push({ p, kind: `b${i}-${p.tool}` })));
passes.push({ p: F.line.pass, kind: "line" });

const SUB = 8;
const frames: Array<{ down: number; ink: number; lands: number; tool: string }> = [];
for (let f = 0; f < DURATION; f++) {
  let down = 0, ink = 0, lands = 0, tool = "";
  for (const { p, kind } of passes) {
    if (f < p.f0 - 1 || f > p.f1 + 1) continue;
    tool = kind;
    for (let k = 0; k < SUB; k++) {
      const c0 = p.clock(f + k / SUB), c1 = p.clock(f + (k + 1) / SUB);
      if (c1 < 0 || c0 > p.plot.total) continue;
      const i0 = Math.max(0, itemAt(p.plot, c0)), i1 = Math.max(0, itemAt(p.plot, c1));
      lands += Math.max(0, i1 - i0);
      const it = p.plot.items[i1];
      if (it && c1 >= it.t0 && c1 <= it.t1) down += 1 / SUB;
      for (let i = i0; i <= i1 && i < p.plot.items.length; i++) {
        const q = p.plot.items[i];
        ink += Math.max(0, Math.min(c1, q.t1) - Math.max(c0, q.t0));
      }
    }
  }
  frames.push({ down: +down.toFixed(3), ink: +ink.toFixed(1), lands, tool });
}

console.log(JSON.stringify({
  fps: FPS, beat: BEAT, duration: DURATION,
  land: T.land, arrive: T.arrive,
  passes: passes.map(({ p, kind }) => ({ kind, f0: p.f0, f1: p.f1 })),
  /** close-ups, where the plot runs near real time */
  macro: [[0, 30], [104, 128], [197, 210], [278, 304]],
  cascade: T.cascade, cascadeDur: T.cascadeDur,
  line: T.line, pan: T.pan, armIn: T.armIn,
  marker: Object.entries(T.marker).map(([id, [a, b]]) => ({ id, a, b })),
  dots: T.dots, dotFill: T.dotFill, armLeave: T.armLeave,
  word: T.word, glyphs: F.end.glyphT, url: T.url,
  frames,
}));
