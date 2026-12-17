/**
 * Beat sheet for PheHook-run-of-show-vs-reality ("Run of Show vs. Reality").
 * 120 bpm at 30 fps: a beat is 15 frames. Import-free on purpose: node runs it directly to export the sound cues
 * (node --no-warnings scripts/phe-cues.mjs src/purplehat/hooks/run-of-show-vs-reality/timeline.ts).
 */
export const FPS = 30;
export const BPM = 120;
export const BEAT = (60 / BPM) * FPS; // 15
export const B = (n: number) => Math.round(n * BEAT);

/**
 * The printed schedule (left). It is on screen, complete, from frame 0 and never changes a character.
 * `at`: the frame the "now" playhead reaches the row (rows ahead of it are set in a light tint).
 */
export const LEFT = [
  { time: "9:00", text: "Keynote begins.", at: 0 },
  { time: "9:05", text: "Opening remarks.", at: B(4) },
  { time: "9:20", text: "Keynote.", at: B(9) },
  { time: "10:30", text: "Tea.", at: B(14) },
  { time: "11:00", text: "Panel.", at: B(20) },
  { time: "12:30", text: "Lunch.", at: 99999 },
];

export type Icon = "flyover" | "tally" | "connector" | "urn" | null;
/** What the crew is dealing with (right). `row`: the schedule row whose y the item lands on when it appears. */
export const RIGHT: Array<{ time: string; text: string; at: number; icon: Icon; row: number }> = [
  { time: "9:00", text: "Keynote speaker is in an auto on the flyover.", at: 5, icon: "flyover", row: 0 },
  { time: "9:05", text: "Chair stretches the opening remarks. Third anecdote.", at: B(5), icon: "tally", row: 1 },
  { time: "9:18", text: "Speaker runs in. Laptop: USB-C. Projector: HDMI.", at: B(8), icon: "connector", row: 2 },
  { time: "10:12", text: "Tea urns: still at the vendor.", at: B(13), icon: "urn", row: 3 },
  // the stack: faster and faster, every new line lands at the foot of the column and pushes the rest up
  { time: "10:20", text: "Mic 2 battery: blinking.", at: 240, icon: null, row: 5 },
  { time: "10:24", text: "Wi-Fi password was on a sticky note.", at: 249, icon: null, row: 5 },
  { time: "10:26", text: "Sticky note: gone.", at: 257, icon: null, row: 5 },
  { time: "10:31", text: "Hall B AC set to Arctic.", at: 264, icon: null, row: 5 },
  { time: "10:35", text: "Panellist wants \u201Cone tiny\u201D slide change.", at: 270, icon: null, row: 5 },
  { time: "10:39", text: "Badge printer jams.", at: 275, icon: null, row: 5 },
  { time: "10:42", text: "Chief guest is \u201Ctwo minutes away.\u201D", at: 279, icon: null, row: 5 },
  { time: "10:46", text: "Clicker dead. Spare clicker: also dead.", at: 283, icon: null, row: 5 },
  { time: "10:50", text: "Lunch count changed. Again.", at: 287, icon: null, row: 5 },
  { time: "10:53", text: "Someone unplugs the LED wall to charge a phone.", at: 290, icon: null, row: 5 },
  { time: "10:57", text: "Chief guest: still \u201Ctwo minutes away.\u201D", at: 293, icon: null, row: 5 },
  // the scroll slams to a stop with 11:00 level with 11:00
  { time: "11:00", text: "Panel starts. On time.", at: B(20), icon: null, row: 4 },
];

export const T = {
  cut: 0,
  stamp: 5, // right hook stamps in
  road: [B(2), B(2) + 14] as [number, number], // flyover draws
  pin: B(3),
  pulses: [B(4), B(5), B(6), B(7)],
  horn: [52, 100],
  tally: [B(5.5), B(6), B(6.5)],
  plugIn: 128,
  spin: [138, 162] as [number, number],
  nope: [164, 174] as [number, number],
  adapter: B(12),
  urn: [B(13) + 4, B(13) + 20] as [number, number],
  chaos: [B(16), B(20)] as [number, number],
  stop: B(20), // 11:00 lands: the scroll halts
  wipe: [B(21), B(21) + 12] as [number, number], // divider sweeps right
  recentre: [324, 344] as [number, number],
  ticks: [334, 337, 340, 343, 346, 349],
  chime: 356,
  payoff: 356, // "You only ever see this side." by word (3-frame stagger)
  dot: 386, // the blue full stop drops in
  out: 420, // schedule + payoff leave
  heroDepart: 438,
  beats: [B(30), B(30.5), B(31)] as [number, number, number], // end card dots: 450, 458, 465
  end: 560,
};
export const DURATION = T.end;

/** sound cues for score.py (seconds) */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(3);
  const c: Array<Record<string, unknown>> = [];
  const add = (f: number, kind: string, extra: Record<string, unknown> = {}) => c.push({ t: s(f), kind, ...extra });
  add(T.cut, "impact", { v: 1 });
  add(T.stamp, "stamp", { v: 1 });
  LEFT.forEach((r, i) => i > 0 && r.at < DURATION && add(r.at, "pen", { v: 0.7 }));
  RIGHT.forEach((r, i) => {
    if (i === 0) return;
    add(r.at, i < 4 ? "stamp" : i === RIGHT.length - 1 ? "slam" : "clack", { v: i < 4 ? 0.85 : 0.55 + 0.03 * Math.min(10, i - 4), note: i });
  });
  add(T.road[0], "draw", { dur: s(T.road[1] - T.road[0]), v: 0.5 });
  add(T.pin, "blip", { v: 0.7 });
  T.pulses.forEach((f) => add(f, "blip", { v: 0.4 }));
  T.horn.forEach((f) => add(f, "horn", { v: 0.8 }));
  T.tally.forEach((f, i) => add(f, "scratch", { v: 0.6 + 0.1 * i }));
  add(B(8) - 6, "swish", { v: 0.6 });
  add(B(13) - 6, "swish", { v: 0.6 });
  add(T.plugIn, "slide", { v: 0.5 });
  add(T.spin[0], "whir", { dur: s(T.spin[1] - T.spin[0]), v: 0.6 });
  add(T.nope[0], "nope", { v: 0.8 });
  add(T.adapter, "snap", { v: 1 });
  add(T.urn[0], "draw", { dur: s(T.urn[1] - T.urn[0]), v: 0.4 });
  add(T.chaos[0], "riser", { dur: s(T.wipe[0] - T.chaos[0]), v: 1 });
  add(T.wipe[0] - 3, "whoosh", { v: 1, dur: 0.7 });
  T.ticks.forEach((f, i) => add(f, "tick", { v: 0.35, note: i }));
  add(T.chime, "chime", { v: 0.9 });
  ["You", "only", "ever", "see", "this", "side"].forEach((_, i) => add(T.payoff + i * 3, "word", { v: 0.4, note: i }));
  add(T.dot, "pop", { v: 0.9 });
  add(T.out, "swish", { v: 0.35 });
  T.beats.forEach((f, i) => add(f, "drop", { v: 1, note: [0, 2, 4][i] }));
  add(T.beats[2] + 4, "sign", { v: 1 });
  return { name: "phe-hook-run-of-show-vs-reality", duration: +(DURATION / FPS).toFixed(3), bpm: BPM, fps: FPS, cues: c };
}
