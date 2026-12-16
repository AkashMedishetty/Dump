/**
 * Beat sheet for "The event, as a machine" (hairline isometric). 120 bpm at 30 fps.
 * Import-free on purpose: node runs it directly to export the sound cues (score.py reads them).
 */
export const FPS = 30;
export const BPM = 120;
export const BEAT = (60 / BPM) * FPS; // 15 frames
export const B = (n: number) => Math.round(n * BEAT);

/** every event of the film, in frames */
export const T = {
  // 1 · arrival / registration (the pen plots the desk, the guest drops in)
  plot1: 0,
  drop: B(2.5), // marble lands in the P groove
  gate: B(3.5), // barrier lifts
  roll1: [B(4), B(5.5)] as [number, number], // up the stem, round to the printer
  print: B(6), // plunger stamps, a badge slides out
  // 2 · corridor
  roll2: [B(7), B(11.5)] as [number, number], // loop, corridor, up the h, to the doors
  doors: B(11), // doors part
  roll3: [B(11.75), B(12.75)] as [number, number], // over the arch into the catapult cup
  fire: B(13.5), // catapult throws
  land2: B(14.5), // lands on the apron of the stage (E top)
  // 3 · plenary
  roll4: [B(15), B(16)] as [number, number], // to centre stage
  seats: B(16), // the room turns to face
  hoist: B(17), // truss rises
  lamps: B(18), // lamps tilt, beams draw
  screen: B(19), // screen scans on
  roll5: [B(20), B(22.5)] as [number, number], // round the house to the seat (E socket)
  seat: B(22.5),
  // 4 · the whole machine, then it folds into the mark
  pull: [B(20.5), B(24)] as [number, number],
  tick: [B(24), B(25), B(26)] as number[], // ensemble ticks
  fold: B(26.25),
  rise: [B(27), B(29)] as [number, number], // camera rises to plan
  ink: [B(29), B(30.4)] as [number, number], // ink fills the grooves = the mark
  dots: [B(30.5), B(31), B(31.5)] as [number, number, number], // P, h land; E (the guest) answers
  word: B(32),
  tag: B(32.5),
  url: B(33.25),
  end: B(33.25) + 90,
};
export const DURATION = T.end;

/** sound cues for score.py (seconds) */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(3);
  const c: Array<Record<string, unknown>> = [];
  const add = (f: number, kind: string, extra: Record<string, unknown> = {}) => c.push({ t: s(f), kind, ...extra });
  add(T.plot1, "pen", { dur: s(B(2.2)) });
  add(T.drop, "marble", { v: 0.9 });
  add(T.drop + 7, "marble", { v: 0.35 });
  add(T.drop + 11, "marble", { v: 0.15 });
  add(T.gate, "clack", { v: 0.7 });
  add(T.roll1[0], "roll", { dur: s(T.roll1[1] - T.roll1[0]) });
  add(T.print, "stamp", { v: 0.9 });
  add(T.print + 4, "slide", { v: 0.6 });
  add(T.roll2[0], "roll", { dur: s(T.roll2[1] - T.roll2[0]), v: 0.8 });
  add(T.roll2[0] + 8, "pen", { dur: 1.4, v: 0.5 });
  for (let i = 0; i < 12; i++) add(T.roll2[0] + 10 + i * 5, "tock", { v: 0.25 + 0.03 * (i % 4), note: i % 7 });
  add(T.doors, "slide", { v: 0.8 });
  add(T.roll3[0], "roll", { dur: s(T.roll3[1] - T.roll3[0]), v: 0.6 });
  add(T.roll3[1], "clack", { v: 0.45 });
  add(T.fire - 3, "spring", { v: 0.7 });
  add(T.fire, "throw", { v: 0.9 });
  add(T.land2, "marble", { v: 0.9 });
  add(T.land2 + 7, "marble", { v: 0.3 });
  add(T.roll4[0], "roll", { dur: s(T.roll4[1] - T.roll4[0]), v: 0.5 });
  add(T.seats, "ripple", { v: 0.6 });
  add(T.hoist, "winch", { dur: s(B(1)), v: 0.8 });
  add(T.lamps, "relay", { v: 0.9 });
  add(T.screen, "scan", { dur: s(B(1.2)), v: 0.7 });
  add(T.roll5[0], "roll", { dur: s(T.roll5[1] - T.roll5[0]), v: 0.9 });
  add(T.seat, "seat", { v: 1 });
  T.tick.forEach((f, i) => add(f, "tick", { v: 0.7, note: [0, 4, 7][i] }));
  add(T.fold, "fold", { dur: s(T.rise[1] - T.fold), v: 0.8 });
  add(T.ink[0], "ink", { dur: s(T.ink[1] - T.ink[0]), v: 0.7 });
  T.dots.forEach((f, i) => add(f, "drop", { v: 1, note: [0, 2, 4][i] }));
  add(T.word, "sign", { v: 1 });
  return { name: "phe-medium-isometric", duration: +(DURATION / FPS).toFixed(3), bpm: BPM, fps: FPS, beat0: 0, cues: c };
}
