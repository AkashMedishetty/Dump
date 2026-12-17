/** Sound cue list for score.py: node --no-warnings src/purplehat/weeks/w06/cues.mts > cues.json */
import { buildWalker } from "./walk.ts";
import { BPM, DOTS, FLOOR, FPS, O, T, TOTAL, VISITORS, bf } from "./timeline.ts";

const s = (f: number) => +(f / FPS).toFixed(4);
const walkers = VISITORS.map((d, i) => buildWalker(d, i, bf));
const c: Array<Record<string, unknown>> = [];
const panX = (x: number) => Math.max(-0.7, Math.min(0.7, (x - 540) / 700));
const W = FLOOR.cols * FLOOR.pitch, H = FLOOR.rows * FLOOR.pitch;
for (const w of walkers) {
  for (const st of w.steps) {
    const onFloor = st.x > FLOOR.x && st.x < FLOOR.x + W && st.y > FLOOR.y && st.y < FLOOR.y + H;
    c.push({ t: s(st.f), kind: "step", v: onFloor ? 1 : 0.55, pan: panX(st.x), voice: st.v, idx: st.k, floor: onFloor, together: !!st.together, y: (st.y - FLOOR.y) / H });
  }
}
c.push({ t: s(T.wake), kind: "wake", dur: 0.6, v: 1, pan: 0 });
c.push({ t: s(T.sensorDraw[0]), kind: "draw", dur: 0.7, v: 0.5, pan: 0 });
for (let i = 0; i < 5; i++) c.push({ t: s(T.rings + i * 7.5), kind: "ping", v: 0.6, pan: -0.5 + 0.25 * i, note: i });
c.push({ t: s(T.think), kind: "data", dur: (T.answer - T.think) / FPS, v: 0.5, pan: 0 });
c.push({ t: s(T.meetLine), kind: "draw", dur: 0.25, v: 0.6, pan: 0 });
c.push({ t: s(T.pulse), kind: "pulse", v: 1, pan: 0 });
c.push({ t: s(T.clear), kind: "clear", dur: 0.8, v: 0.8, pan: 0 });
c.push({ t: s(T.draw[0]), kind: "pen", dur: (T.draw[1] - T.draw[0]) / FPS, v: 0.7, pan: -0.15 });
T.land.forEach((f, i) => c.push({ t: s(f), kind: "land", v: 1, pan: panX(Object.values(DOTS)[i][0]), note: i }));
c.push({ t: s(T.word), kind: "rise", dur: 0.35, v: 0.3, pan: 0 });
c.push({ t: s(T.tag), kind: "rise", dur: 0.4, v: 0.35, pan: 0 });
c.push({ t: s(T.land[2] + 4), kind: "sign", v: 0.8, pan: 0 });
for (const k of ["hook", "sense", "think", "answer"] as const) c.push({ t: s(T[k]), kind: "tick", v: 0.4, pan: 0 });
c.sort((a, b) => (a.t as number) - (b.t as number));
const out = {
  name: "phe-week-06", duration: TOTAL / FPS, bpm: BPM, fps: FPS, beat0: O / FPS,
  marks: { wake: s(T.wake), sense: s(T.sense), think: s(T.think), answer: s(T.answer), meet: s(T.meetLine), pulse: s(T.pulse), clear: s(T.clear), land: T.land.map(s), word: s(T.word), end: s(TOTAL) },
  cues: c,
};
if (process.argv[2] === "--strides") {
  for (const w of walkers) w.def.legs.forEach((l, i) => console.log(w.def.id, i, "len", w.paths[i].len.toFixed(0), "N", Math.round(l.b1 - l.b0), "stride", (w.paths[i].len / Math.round(l.b1 - l.b0)).toFixed(1)));
} else process.stdout.write(JSON.stringify(out, null, 1) + "\n");
