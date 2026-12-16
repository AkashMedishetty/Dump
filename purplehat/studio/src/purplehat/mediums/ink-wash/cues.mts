// @ts-nocheck -- plain Node script, bundled with esbuild so scene.ts (and its JSON import) runs unchanged:
//   npx esbuild src/purplehat/mediums/ink-wash/cues.mts --bundle --platform=node --format=esm --outfile=/tmp/x/cues.mjs && node /tmp/x/cues.mjs > cues.json
// Every brush act that carries a `sound` weight in scene.ts becomes a foley cue on the frame it touches the paper.
import { buildVertical, MARK_STROKES, T } from "./scene";

const cues = [];
const rec = (kind) => (a, o) => {
  if (o && o.sound) cues.push({ kind, f: o.t0, dur: o.dur, v: o.sound, x: Array.isArray(a) ? a[0][0] : a.x, w: o.w ?? 0, layer: o.layer ?? (kind === "stroke" ? "line" : kind === "dab" ? "line" : "wash") });
};
const em = {
  stroke: rec("stroke"), wash: rec("wash"), dab: rec("dab"),
  shade: (c, b, o) => rec("wash")(c, o),
  knock() {}, knockEllipse() {}, mist() {}, ripples() {}, markStroke() {},
};
buildVertical(em, { x: 90, y: 760, k: 1.367 });
for (const [id, t0, dur] of MARK_STROKES) cues.push({ kind: "mark", id, f: t0, dur, v: 1, x: 300, w: 33, layer: "mark" });
cues.sort((a, b) => a.f - b.f);
process.stdout.write(JSON.stringify({ fps: T.fps, bpm: T.bpm, beat: T.beat, frames: T.frames, T, cues }, null, 1));
