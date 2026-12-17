/**
 * Beat sheet for PhE 2027 week 2, "Conferences & PCO" (Anatomy · Fig. 01), drawn as a hairline isometric machine.
 * 120 bpm at 30 fps (a beat is 15 frames). Import-free on purpose: node runs it directly to export the sound cues.
 */
export const FPS = 30;
export const BPM = 120;
export const BEAT = (60 / BPM) * FPS;
export const B = (n: number) => Math.round(n * BEAT);

export const T = {
  // hook: "What a PCO actually does." — the full stop is the delegate
  hookIn: 2,
  stop: B(1.5), // the blue full stop lands
  plotReg: B(2), // the pen starts drawing the registration lane under the question
  hookOut: B(3.25),
  fall: B(3.5), // the full stop leaves the sentence
  pad: B(4.5), // ...and lands on the arrival pad
  readout: B(4),
  plotProg: B(4),
  // 01 programme & abstracts
  c1: B(5),
  sheets: [0, 1, 2, 3, 4, 5].map((i) => B(5) + Math.round(i * 7.5)), // each abstract drops in on a half beat
  snap: B(8.25), // the rest of the programme snaps in on 16ths
  // 02 registration & badging
  c2: B(9),
  toDesk: [B(8.75), B(9.75)] as [number, number],
  print: B(10),
  gate: B(11),
  plotHall: B(9.5),
  toSeat: [B(11), B(16)] as [number, number], // through the gate, the door, down the aisle, into the seat
  // 03 hall, stage & AV
  c3: B(13),
  fill: B(13.25), // delegates fill the rows on 16ths
  screen: B(16.5),
  lamps: B(17),
  // 04 speakers & sessions
  c4: B(18),
  rail: [B(18), B(19.5)] as [number, number], // a session leaves the programme for the ready room
  slide: B(19.5), // the session's slide builds on the screen
  speaker: [B(19.75), B(20.5)] as [number, number], // the speaker hops to the lectern
  // 05 delegate journey
  pull: [B(21.5), B(23)] as [number, number],
  c5: B(22),
  route: [B(22), B(24.5)] as [number, number],
  // fold + signature
  fold: B(25.5),
  heroDepart: B(28) + 0,
  beats: [B(28.5), B(29), B(29.5)] as [number, number, number],
  end: B(36),
};
export const DURATION = T.end;

/** sound cues for score.py (seconds) */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(3);
  const c: Array<Record<string, unknown>> = [];
  const add = (f: number, kind: string, extra: Record<string, unknown> = {}) => c.push({ t: s(f), kind, ...extra });
  add(T.stop, "stop", { v: 1 });
  add(T.plotReg, "pen", { dur: 1.6, v: 0.7 });
  add(T.hookOut, "slide", { v: 0.5 });
  add(T.pad, "marble", { v: 0.9 });
  add(T.plotProg, "pen", { dur: 1.4, v: 0.5 });
  T.sheets.forEach((f, i) => {
    add(f + 6, "paper", { v: 0.6 });
    add(f + 13, "stamp", { v: 0.55 + 0.05 * (i % 2) });
    add(f + 24, "tock", { v: 0.32, note: [0, 2, 4, 1, 3, 5][i] });
  });
  for (let i = 0; i < 6; i++) add(T.snap + Math.round(i * 3.75), "tock", { v: 0.22, note: 4 + i });
  add(T.toDesk[0], "roll", { dur: s(T.toDesk[1] - T.toDesk[0]), v: 0.5 });
  add(T.print, "stamp", { v: 0.9 });
  add(T.print + 3, "slide", { v: 0.6 });
  add(T.gate, "clack", { v: 0.7 });
  add(T.toSeat[0] + 2, "roll", { dur: s(T.toSeat[1] - T.toSeat[0] - 4), v: 0.55 });
  add(T.plotHall, "pen", { dur: 2.2, v: 0.45 });
  for (let i = 0; i < 10; i++) add(T.fill + Math.round(i * 3.75), "seatfill", { v: 0.5, note: i });
  add(T.toSeat[1], "seat", { v: 1 });
  add(T.screen, "scan", { dur: 0.6, v: 0.6 });
  add(T.lamps, "relay", { v: 0.8 });
  add(T.rail[0], "slide", { v: 0.6 });
  add(T.rail[0] + 2, "roll", { dur: s(T.rail[1] - T.rail[0] - 2), v: 0.35 });
  add(T.slide, "scan", { dur: 0.5, v: 0.5 });
  add(T.speaker[1], "seat", { v: 0.7 });
  add(T.speaker[1] + 1, "relay", { v: 0.6 });
  add(T.c5, "pen", { dur: s(T.route[1] - T.route[0]), v: 0.55 });
  add(T.fold, "fold", { dur: 1.0, v: 0.8 });
  T.beats.forEach((f, i) => add(f, "drop", { v: 1, note: [0, 2, 4][i] }));
  add(T.beats[2] + 4, "sign", { v: 1 });
  return { name: "phe-week-02", duration: +(DURATION / FPS).toFixed(3), bpm: BPM, fps: FPS, beat0: 0, cues: c };
}
