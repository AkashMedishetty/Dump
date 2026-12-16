/**
 * Sound cue export for the plotter film (run with node after bundling with esbuild; see NOTES in videos-2027/plotter):
 *   esbuild cues.ts --bundle --platform=node --format=esm --outfile=/tmp/cues.mjs && node /tmp/cues.mjs 9x16 > cues-9x16.json
 * Per frame: how long the pen was down, how far it drew (plot units), how many times it landed. Plus the film's
 * scripted events (cuts, marker strokes, dot dabs, glyphs). score.py turns this into the soundtrack.
 */
import { buildScene, planPlot, itemAt } from "./scene";
import { LAYOUTS, plotOrder, type Format } from "./layouts";
import { T, FPS, BEAT, makeClock } from "./timeline";

const format = (process.argv[2] ?? "9x16") as Format;
const L = LAYOUTS[format];
const scene = buildScene(L.spec);
const plot = planPlot(scene, plotOrder(L.spec.watchRow), scene.anchors.watchStart);
const clock = makeClock(plot, `row-${String(L.spec.watchRow).padStart(2, "0")}`);

const frames: Array<{ down: number; ink: number; lands: number }> = [];
const SUB = 8;
for (let f = 0; f < T.plotEnd + 1; f++) {
  let down = 0, ink = 0, lands = 0;
  for (let k = 0; k < SUB; k++) {
    const c0 = clock.at(f + k / SUB), c1 = clock.at(f + (k + 1) / SUB);
    if (c1 <= 0) continue;
    const i0 = Math.max(0, itemAt(plot, c0)), i1 = Math.max(0, itemAt(plot, c1));
    lands += Math.max(0, i1 - i0) + (c0 < 0 && c1 >= 0 ? 1 : 0);
    const it = plot.items[i1];
    if (it && c1 >= it.t0 && c1 <= it.t1) down += 1 / SUB;
    // ink laid in this sub-step (clipped to pen-down time)
    for (let i = i0; i <= i1 && i < plot.items.length; i++) {
      const q = plot.items[i];
      ink += Math.max(0, Math.min(c1, q.t1) - Math.max(c0, q.t0));
    }
  }
  frames.push({ down: +down.toFixed(3), ink: +ink.toFixed(1), lands });
}

const tagGlyphs = "We compose".replace(/ /g, "").length + "experiences.".length;
const glyphs = Array.from({ length: tagGlyphs }, (_, i) => T.tag[0] + (i * (T.tag[1] - T.tag[0])) / tagGlyphs);

console.log(JSON.stringify({
  fps: FPS, beat: BEAT, duration: T.end, format,
  cuts: [T.cutB, T.cutC, T.cut], plotEnd: T.plotEnd, plateLine: T.plateLine,
  armOut: T.armOut, armIn: T.armIn, glide: T.glide,
  marker: Object.entries(T.marker).map(([id, [a, b]]) => ({ id, a, b })),
  dots: T.dots, dotFill: T.dotFill, armLeave: T.armLeave,
  word: T.word, glyphs, url: T.url,
  frames,
}));
