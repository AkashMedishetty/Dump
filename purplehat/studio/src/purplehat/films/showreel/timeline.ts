/**
 * "Standby… GO": PurpleHat brand showreel beat sheet. 30 s, 30 fps, 120 bpm (one beat = 15 frames).
 * Pure data, no imports, so scripts/phe-cues.mjs can read it with Node and write the cue list for
 * scripts/phe_score.py.
 *
 *   0-60     intro: the cue light hangs on standby, drops and lands as the full stop of "Standby."
 *   60-690   seven cues, 90 frames (6 beats) each. Beat 0 = GO (the hero dot lands, the scene plays),
 *            beat 4 = STANDBY for the next cue (copy drops away), beat 5 = the dot hops to the next cue.
 *   690-735  "Go." the dot lands as its full stop on the downbeat.
 *   735-900  end card: the dot hops in to become the logo's E dot; tagline + URL; 3.8 s hold.
 */
export const FPS = 30;
export const BPM = 120;
export const DURATION = 900;
export const BEAT = 15;
const B = (n: number) => Math.round(n * (60 / BPM) * FPS);

export const SERVICES = [
  { id: "event", name: ["Event", "management."], wide: ["Event", "management."], tag: "Concept to curtain call" },
  { id: "conf", name: ["Conferences", "& PCO."], wide: ["Conferences", "& PCO."], tag: "Programme · delegates · speakers" },
  { id: "mice", name: ["MICE."], wide: ["MICE."], tag: "Travel · stay · venues" },
  { id: "corp", name: ["Corporate", "events."], wide: ["Corporate", "events."], tag: "Launches · town halls · offsites" },
  { id: "exp", name: ["Experiential", "installations."], wide: ["Experiential", "installations."], tag: "Spaces people step into" },
  { id: "brand", name: ["Branding", "& design."], wide: ["Branding", "& design."], tag: "Identities · stages · signage" },
  { id: "web", name: ["Websites", "& apps."], wide: ["Websites", "& apps."], tag: "Sites · registration · apps" },
] as const;

/** cue i starts (GO) at CUE[i] */
export const CUE = SERVICES.map((_, i) => B(4) + i * B(6));
/** frames within a cue */
export const LOCAL = {
  textIn: 2, // label + headline rise
  standby: 60, // beat 4: HUD flips to STANDBY for the next cue
  textOut: 65, // copy drops away
  sceneOut: 64, // scene shapes retract
  heroDepart: 75, // beat 5: the dot hops to the next cue, landing on its GO
};

export const TL = {
  standbyBlink: [B(0), B(1)], // the cue light blinks on standby
  introLand: B(2), // 30: lands as the full stop of "Standby."
  introText: 6,
  introOut: 38, // the word drops away while the light settles, clearing the stage before cue 01 draws on
  introDepart: 46,
  go: B(46), // 690: the final call, the dot lands as the full stop of "Go."
  goText: B(46) - 10,
  goOut: B(48) + 2, // 722
  goPulses: [B(47), B(48)], // the light pulses on the beats while the call holds
  hudOut: B(48) + 8,
  endDepart: B(50) - 3, // 747
  endBeats: [B(50), B(50) + 8, B(51)] as [number, number, number], // 750, 758, 765: P, h, E land
};

/**
 * Sound cues (seconds) for scripts/phe_score.py.
 */
export function cues() {
  const s = (f: number) => +(f / FPS).toFixed(4);
  const c: Array<Record<string, unknown>> = [];
  const add = (f: number, kind: string, v: number, extra: Record<string, unknown> = {}) => c.push({ t: s(f), kind, v, ...extra });
  // intro
  add(TL.standbyBlink[0], "tick", 0.5, { pan: 0.1 });
  add(TL.standbyBlink[1], "tick", 0.5, { pan: 0.1 });
  add(TL.introText, "rise", 0.35, { dur: 0.45 });
  add(TL.introLand, "land", 1, { note: 4, pan: 0.15, bounces: { h1: 42, e: 0.36 } });
  add(TL.introOut, "whoosh", 0.35, { dur: 0.3 });
  const notes = [0, 2, 4, 1, 3, 5, 4];
  CUE.forEach((S, i) => {
    const prevDepart = i === 0 ? TL.introDepart : CUE[i - 1] + LOCAL.heroDepart;
    add(prevDepart, "whoosh", 0.3, { dur: (S - prevDepart) / FPS, pan: 0.2 });
    add(S, "land", 0.95, { note: notes[i], pan: 0.25 });
    add(S + LOCAL.textIn, "rise", 0.22, { dur: 0.4, pan: -0.3 });
    add(S + LOCAL.standby, "tick", 0.35, { pan: 0.4 });
    add(S + LOCAL.textOut, "whoosh", 0.22, { dur: 0.3, pan: -0.3 });
    const id = SERVICES[i].id;
    if (id === "event") {
      add(S - 12, "draw", 0.45, { dur: 0.8, pan: 0 });
      [1, 2, 3, 4].forEach((k) => add(S + k * BEAT, "pop", 0.75, { note: notes[i] + k, pan: -0.4 + k * 0.2 }));
    } else if (id === "conf") {
      add(S - 10, "draw", 0.4, { dur: 0.5, pan: 0.1 });
      add(S + 30, "toggle", 0.9, { pan: 0.15 });
      [34, 38, 42, 46, 50].forEach((f, k) => add(S + f, "tick", 0.22 + k * 0.03, { pan: -0.3 + k * 0.15 }));
    } else if (id === "mice") {
      add(S + 2, "draw", 0.35, { dur: 0.6, pan: -0.2 });
      add(S + 22, "whoosh", 0.55, { dur: 0.8, pan: 0.3 });
      add(S + 45, "land", 0.9, { note: 6, pan: 0.45, bounces: { h1: 20, e: 0.3 } });
    } else if (id === "corp") {
      add(S - 10, "draw", 0.4, { dur: 0.6 });
      add(S + 15, "toggle", 0.7, { pan: -0.2 });
      add(S + 30, "toggle", 0.8, { pan: 0 });
      add(S + 45, "toggle", 1, { pan: 0.2 });
    } else if (id === "exp") {
      add(S - 4, "rise", 0.3, { dur: 0.5, note: 2 });
      add(S + 10, "whoosh", 0.5, { dur: 1.6, pan: 0 });
      add(S + 60, "pop", 0.8, { note: 4, pan: 0.4 });
    } else if (id === "brand") {
      add(S - 10, "draw", 0.35, { dur: 0.7 });
      add(S + 2, "draw", 0.5, { dur: 0.55, pan: -0.2 });
      add(S + 45, "toggle", 1, { pan: 0.2 });
      add(S + 48, "rise", 0.3, { dur: 0.4, note: 4 });
    } else if (id === "web") {
      add(S - 10, "draw", 0.4, { dur: 0.6, pan: -0.2 });
      add(S + 4, "tick", 0.6, { pan: -0.2 });
      add(S + 30, "pop", 0.8, { note: 5, pan: 0.3 });
      add(S + 45, "toggle", 1, { pan: 0.3 });
    }
  });
  // the final call
  const last = CUE[CUE.length - 1] + LOCAL.heroDepart;
  add(last, "whoosh", 0.45, { dur: (TL.go - last) / FPS, pan: 0.2 });
  add(TL.goText, "rise", 0.45, { dur: 0.35 });
  add(TL.go, "land", 1, { note: 7, pan: 0.1, bounces: { h1: 30, e: 0.32 } });
  add(TL.go, "toggle", 0.6, { pan: 0 });
  add(TL.goOut, "whoosh", 0.4, { dur: 0.35 });
  TL.goPulses.forEach((f) => add(f, "tick", 0.3, { pan: 0.1 }));
  // end card
  add(TL.endBeats[0] - 14, "draw", 0.45, { dur: 0.6, pan: -0.3 });
  add(TL.endDepart, "whoosh", 0.3, { dur: (TL.endBeats[2] - TL.endDepart) / FPS, pan: 0.2 });
  add(TL.endBeats[0], "land", 1, { note: 0, pan: -0.35, bounces: { h1: 42, e: 0.36 } });
  add(TL.endBeats[1], "land", 1, { note: 2, pan: 0, bounces: { h1: 42, e: 0.36 } });
  add(TL.endBeats[2], "land", 1, { note: 4, pan: 0.35 });
  add(TL.endBeats[2], "sign", 0.8);
  add(TL.endBeats[2] + 2, "rise", 0.45, { dur: 0.4 });
  add(TL.endBeats[2] + 8, "tick", 0.3, { pan: -0.3 });
  c.sort((a, b) => (a.t as number) - (b.t as number));
  return {
    name: "phe-showreel-standby-go",
    duration: DURATION / FPS,
    bpm: BPM,
    key: "E",
    chords: [
      { beat: 0, chord: "IVmaj9" },
      { beat: 4, chord: "Imaj9" },
      { beat: 10, chord: "VIm9" },
      { beat: 16, chord: "IVmaj9" },
      { beat: 22, chord: "V6sus" },
      { beat: 28, chord: "Imaj9" },
      { beat: 34, chord: "IIm9" },
      { beat: 40, chord: "IVmaj9" },
      { beat: 45, chord: "V6sus" },
      { beat: 50, chord: "Imaj9" },
    ],
    plucks: { from: 4, to: 45, every: 0.5, v: 0.3 },
    cues: c,
  };
}
