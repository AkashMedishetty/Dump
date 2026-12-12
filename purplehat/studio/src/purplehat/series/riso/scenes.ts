/** The ten cues of a show day, drawn as ink masks in poster space (1000 × 1250). lt = seconds into the cue (on twos),
 *  B = beat length. Every scene draws into the three inks: v (violet), p (pink), k (black). */
import { Inks, tint } from "./riso";

export const PW = 1000;
export const PH = 1250;
const COND = '"Avenir Next Condensed", "Avenir Next", sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const outExpo = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const outBack = (x: number, s = 1.7) => Math.max(0, 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2));
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

type G = CanvasRenderingContext2D;

export function word(g: G, s: string, x: number, y: number, size: number, o: { outline?: number; align?: CanvasTextAlign; font?: string; weight?: number; fill?: string | CanvasPattern; track?: number } = {}) {
  g.save();
  g.font = `${o.weight ?? 800} ${size}px ${o.font ?? COND}`;
  g.textAlign = o.align ?? "left";
  g.textBaseline = "alphabetic";
  if (o.track) (g as unknown as { letterSpacing: string }).letterSpacing = `${o.track}px`;
  if (o.outline) {
    g.lineWidth = o.outline;
    g.lineJoin = "round";
    g.strokeText(s, x, y);
  } else {
    if (o.fill) g.fillStyle = o.fill;
    g.fillText(s, x, y);
  }
  g.restore();
}

/** a Saul-Bass cut-paper person: head, tapered torso, two legs; pose: arms "down" | "up" | "pull" | "point" */
export function person(g: G, x: number, y: number, h: number, pose = "down", step = 0) {
  const u = h / 10;
  g.save();
  g.translate(x, y);
  g.beginPath();
  g.arc(0, -h + u * 1.1, u * 1.05, 0, Math.PI * 2);
  g.fill();
  g.beginPath();
  g.moveTo(-u * 1.6, -h + u * 2.6);
  g.lineTo(u * 1.6, -h + u * 2.6);
  g.lineTo(u * 1.0, -u * 4.4);
  g.lineTo(-u * 1.0, -u * 4.4);
  g.closePath();
  g.fill();
  const leg = (dx: number, ph: number) => {
    g.beginPath();
    g.moveTo(dx - u * 0.45, -u * 4.6);
    g.lineTo(dx + u * 0.45, -u * 4.6);
    g.lineTo(dx + u * 0.4 + Math.sin(ph) * u * 1.2, 0);
    g.lineTo(dx - u * 0.4 + Math.sin(ph) * u * 1.2, 0);
    g.closePath();
    g.fill();
  };
  leg(-u * 0.6, step);
  leg(u * 0.6, step + Math.PI);
  const arm = (side: number, ang: number) => {
    g.save();
    g.translate(side * u * 1.45, -h + u * 2.9);
    g.rotate(ang * side);
    g.fillRect(-u * 0.35, 0, u * 0.7, u * 3.6);
    g.restore();
  };
  if (pose === "up") {
    arm(-1, 2.7);
    arm(1, 2.7);
  } else if (pose === "pull") {
    arm(-1, 2.9);
    arm(1, 2.5);
  } else if (pose === "point") {
    arm(-1, 0.15);
    arm(1, 1.9);
  } else {
    arm(-1, 0.18);
    arm(1, 0.18);
  }
  g.restore();
}

/** a box truss drawn progressively (0–1): two chords and the zig-zag lacing */
function truss(g: G, x0: number, y: number, x1: number, d: number, prog: number, lw = 5) {
  const xe = lerp(x0, x1, prog);
  g.lineWidth = lw;
  g.beginPath();
  g.moveTo(x0, y);
  g.lineTo(xe, y);
  g.moveTo(x0, y + d);
  g.lineTo(xe, y + d);
  const n = Math.floor(((x1 - x0) / d) * prog);
  for (let i = 0; i < n; i++) {
    const a = x0 + i * d;
    g.moveTo(a, y);
    g.lineTo(a + d, y + d);
    g.moveTo(a + d, y);
    g.lineTo(a + d, y + d);
  }
  g.stroke();
}

function sunburst(g: G, cx: number, cy: number, r: number, n: number, rot: number) {
  for (let i = 0; i < n; i++) {
    const a0 = rot + (i / n) * Math.PI * 2;
    const a1 = a0 + Math.PI / n;
    g.beginPath();
    g.moveTo(cx, cy);
    g.lineTo(cx + Math.cos(a0) * r, cy + Math.sin(a0) * r);
    g.lineTo(cx + Math.cos(a1) * r, cy + Math.sin(a1) * r);
    g.closePath();
    g.fill();
  }
}

/** R22's lined-paper band: a cream strip with ruled lines that slides across, framed by black bars */
function band(ink: Inks, y: number, h: number, text: string, prog: number, size = 70) {
  const k = ink.k;
  k.fillRect(0, y - 10, PW, 10);
  k.fillRect(0, y + h, PW, 10);
  ink.v.fillStyle = tint(ink.v, "v", 0.12);
  ink.v.fillRect(0, y, PW, h);
  ink.v.fillStyle = "#000";
  for (let i = 1; i < 4; i++) ink.v.fillRect(0, y + (h * i) / 4, PW, 2);
  const n = Math.floor(prog * text.length);
  word(k, text.slice(0, n), 40, y + h / 2 + size * 0.36, size, { weight: 800, track: 2 });
}

type Scene = { time: string; cue: string; hud?: boolean; draw: (ink: Inks, t: number, B: number) => void };

const CHAOS = ["CABLES", "BADGES", "MICS", "CATERING", "LED WALL", "SLIDES", "VIP DESK", "WI-FI", "CHAIRS", "SIGNAGE", "POWER", "QUEUE", "CLICKER", "LANYARDS"];

function chaosCards(ink: Inks, t: number, B: number, drop: number) {
  CHAOS.forEach((c, i) => {
    const at = (i % 7) * B * 0.5 + (i > 6 ? 0.25 : 0);
    const d = pr(t, at, at + 0.35);
    if (d <= 0) return;
    const fall = i === 5 ? drop : 0;
    const x = 90 + rnd(i * 3) * 760;
    const y = lerp(-300, 180 + rnd(i * 5) * 820, outBack(d, 1.2)) + fall * 900;
    const rot = (rnd(i * 7) - 0.5) * 1.3 + Math.sin(t * 3 + i) * 0.05 + fall * 1.2;
    for (const g of [ink.k, ink.v]) {
      g.save();
      g.translate(x, y);
      g.rotate(rot);
    }
    ink.v.fillStyle = tint(ink.v, "v", i % 3 === 0 ? 0.9 : 0.35);
    ink.v.fillRect(0, 0, 230, 120);
    ink.k.lineWidth = 5;
    ink.k.strokeRect(0, 0, 230, 120);
    word(ink.k, c, 18, 76, 40, { weight: 800 });
    for (const g of [ink.k, ink.v]) g.restore();
  });
}

export const SCENES: Scene[] = [
  {
    time: "",
    cue: "THE PROBLEM",
    draw: (ink, t, B) => {
      chaosCards(ink, t, B, 0);
      for (let j = 0; j < 4; j++) {
        const at = (j * 2 + 1) * B;
        const a = pr(t, at, at + 0.4);
        if (a <= 0 || a >= 1) continue;
        ink.p.fillStyle = tint(ink.p, "p", 0.9 * (1 - a));
        sunburst(ink.p, 200 + j * 220, 300 + (j % 2) * 600, 120 + a * 160, 12, j);
      }
      if (t > 4 * B) {
        ink.k.fillStyle = "#000";
        ink.k.fillRect(0, 930, PW, 260);
        ink.k.save();
        ink.k.globalCompositeOperation = "destination-out";
        word(ink.k, "EVERY SHOW DAY IS", 50, 1020, 64, { weight: 800 });
        word(ink.k, "A THOUSAND SMALL THINGS.", 50, 1120, 80, { weight: 800 });
        ink.k.restore();
      }
    },
  },
  {
    time: "",
    cue: "THE PROBLEM",
    draw: (ink, t, B) => {
      const drop = outExpo(pr(t, 1.5 * B, 3 * B));
      chaosCards(ink, 10, B, drop);
      if (drop > 0.6) {
        ink.p.fillStyle = "#000";
        ink.p.beginPath();
        ink.p.moveTo(520, 0);
        [[480, 200], [560, 380], [470, 560], [540, 760], [490, 940], [530, 1250], [560, 1250], [520, 940], [575, 760], [500, 560], [590, 380], [510, 200], [550, 0]].forEach(([x, y]) => ink.p.lineTo(x, y));
        ink.p.fill();
      }
      word(ink.k, "MISS ONE,", 50, 200, 150, { outline: 7 });
      if (t > 3.5 * B) word(ink.v, "AND THE ROOM", 50, 1060, 120, { fill: "#000" });
      if (t > 4.5 * B) word(ink.k, "FEELS IT.", 50, 1200, 140, { weight: 800 });
    },
  },
  {
    time: "",
    cue: "RUN OF SHOW",
    draw: (ink, t, B) => {
      ink.p.fillStyle = tint(ink.p, "p", 0.55);
      sunburst(ink.p, PW * 0.62, PH * 0.42, 900, 18, t * 0.12);
      ink.p.fillStyle = "#000";
      ink.p.beginPath();
      ink.p.arc(PW * 0.62, PH * 0.42, 210 * outBack(pr(t, 0.1, 0.6)), 0, Math.PI * 2);
      ink.p.fill();
      const words = ["RUN", "OF", "SHOW"];
      words.forEach((w, i) => {
        const s = outBack(pr(t, (i + 1) * B, (i + 1) * B + 0.25), 2.2);
        if (s <= 0) return;
        ink.k.save();
        ink.k.translate(70, 380 + i * 270);
        ink.k.scale(s, s);
        word(ink.k, w, 0, 0, 300, { outline: 9 });
        ink.k.restore();
        ink.v.save();
        ink.v.translate(82, 392 + i * 270);
        ink.v.scale(s, s);
        word(ink.v, w, 0, 0, 300, { fill: tint(ink.v, "v", 0.85) });
        ink.v.restore();
      });
      if (t > 4 * B) band(ink, 1040, 120, "WE RUN IT — CUE BY CUE.", pr(t, 4 * B, 6 * B), 60);
    },
  },
  {
    time: "06:30",
    cue: "CREW CALL",
    hud: true,
    draw: (ink, t, B) => {
      ink.v.fillStyle = tint(ink.v, "v", 0.25);
      word(ink.v, "CREW", -20, 1180, 520, { fill: tint(ink.v, "v", 0.25) });
      ink.k.strokeStyle = "#000";
      truss(ink.k, 60, 170, 940, 60, outExpo(pr(t, 0, 2.2 * B)), 6);
      // hoist line + two crew pulling, on twos
      const hoist = outExpo(pr(t, 2 * B, 6 * B));
      ink.k.lineWidth = 4;
      ink.k.beginPath();
      ink.k.moveTo(700, 230);
      ink.k.lineTo(700, lerp(980, 420, hoist));
      ink.k.moveTo(700, 230);
      ink.k.lineTo(380, 980);
      ink.k.stroke();
      ink.k.fillRect(640, lerp(980, 420, hoist), 120, 70);
      ink.p.fillStyle = "#000";
      const tug = Math.sin(t * 6) * 6;
      person(ink.p, 360 + tug, 1060, 300, "pull", t * 4);
      person(ink.p, 230 + tug, 1060, 280, "pull", t * 4 + 1);
      ink.k.fillRect(0, 1060, PW, 8);
      word(ink.k, "LOAD-IN · TRUSS UP · POWER ON", 60, 1150, 34, { font: MONO, weight: 700 });
    },
  },
  {
    time: "07:00",
    cue: "DELIVERIES",
    hud: true,
    draw: (ink, t, B) => {
      // a floor plan grid; crates drop into their marked squares on the beats
      ink.k.lineWidth = 2;
      for (let i = 0; i <= 10; i++) {
        ink.k.beginPath();
        ink.k.moveTo(100 + i * 80, 260);
        ink.k.lineTo(100 + i * 80, 1060);
        ink.k.moveTo(100, 260 + i * 80);
        ink.k.lineTo(900, 260 + i * 80);
        ink.k.stroke();
      }
      const crates: [number, number, number, number, string][] = [
        [1, 1, 3, 2, "STAGE"], [6, 1, 3, 1, "LED"], [1, 5, 2, 2, "F&B"], [5, 4, 4, 2, "SEATS"], [7, 7, 2, 2, "REG"], [3, 8, 3, 1, "AV"],
      ];
      crates.forEach(([cx, cy, w, h, lbl], i) => {
        const at = (i + 0.5) * B;
        const d = pr(t, at, at + 0.3);
        if (d <= 0) return;
        const yy = lerp(-400, 0, outBack(d, 1.4));
        const x = 100 + cx * 80;
        const y = 260 + cy * 80 + yy;
        ink.v.fillStyle = tint(ink.v, "v", i % 2 ? 0.9 : 0.45);
        ink.v.fillRect(x + 6, y + 6, w * 80 - 12, h * 80 - 12);
        ink.k.lineWidth = 5;
        ink.k.strokeRect(x + 6, y + 6, w * 80 - 12, h * 80 - 12);
        word(ink.k, lbl, x + 18, y + 52, 40, { weight: 800 });
      });
      ink.p.fillStyle = tint(ink.p, "p", 0.7);
      ink.p.beginPath();
      ink.p.arc(900, 1060, 70 + 6 * Math.sin(t * 5), 0, Math.PI * 2);
      ink.p.fill();
      word(ink.k, "VENDORS IN · 6 / 6 PLACED", 100, 1150, 34, { font: MONO, weight: 700 });
    },
  },
  {
    time: "07:15",
    cue: "SOUNDCHECK",
    hud: true,
    draw: (ink, t, B) => {
      for (let i = 0; i < 6; i++) {
        const age = (t - i * B) % (6 * B);
        if (age < 0) continue;
        const r = 120 + age * 420;
        ink.p.lineWidth = 26 * (1 - age / (6 * B));
        ink.p.beginPath();
        ink.p.arc(300, 640, r, 0, Math.PI * 2);
        ink.p.stroke();
      }
      ink.k.fillRect(200, 430, 200, 420);
      ink.k.save();
      ink.k.globalCompositeOperation = "destination-out";
      [[300, 540, 70], [300, 720, 95]].forEach(([x, y, r]) => {
        ink.k.beginPath();
        ink.k.arc(x, y, r, 0, Math.PI * 2);
        ink.k.fill();
      });
      ink.k.restore();
      ink.v.beginPath();
      [[300, 540, 70], [300, 720, 95]].forEach(([x, y, r]) => {
        ink.v.moveTo(x + r * 0.55, y);
        ink.v.arc(x, y, r * 0.55, 0, Math.PI * 2);
      });
      ink.v.fill();
      const one = t > 2 * B && t < 5 * B;
      const two = t > 4 * B;
      if (one) word(ink.k, "ONE,", 470, 560, 230, { outline: 8 });
      if (two) word(ink.v, "TWO.", 470, 800, 230, { fill: "#000" });
      ink.k.lineWidth = 5;
      ink.k.beginPath();
      for (let x = 60; x <= 940; x += 6) {
        const a = Math.sin(x * 0.05 + t * 9) * Math.sin(x * 0.011 + t * 2) * 70 * (0.4 + 0.6 * Math.abs(Math.sin(t * 3)));
        if (x === 60) ink.k.moveTo(x, 1020 + a);
        else ink.k.lineTo(x, 1020 + a);
      }
      ink.k.stroke();
      word(ink.k, "LAPEL · PODIUM · WALK-IN LOOP", 60, 1150, 34, { font: MONO, weight: 700 });
    },
  },
  {
    time: "07:45",
    cue: "STANDBY",
    hud: true,
    draw: (ink, t, B) => {
      const names = ["DELEGATE", "SPEAKER", "CREW", "FACULTY", "PRESS", "DELEGATE", "VOLUNTEER"];
      names.forEach((n, i) => {
        const at = i * B * 0.75;
        const d = pr(t, at, at + 0.2);
        if (d <= 0) return;
        const s = lerp(1.6, 1, outExpo(d));
        const rot = (rnd(i) - 0.5) * 0.5;
        const x = 250 + rnd(i + 9) * 500;
        const y = 330 + (i % 4) * 190 + rnd(i + 3) * 60;
        for (const g of [ink.k, ink.v]) {
          g.save();
          g.translate(x, y);
          g.rotate(rot);
          g.scale(s, s);
        }
        ink.k.fillStyle = "#000";
        ink.k.lineWidth = 6;
        ink.k.strokeRect(-130, -180, 260, 360);
        ink.v.fillStyle = tint(ink.v, "v", 1);
        ink.v.fillRect(-130, -180, 260, 90);
        ink.k.fillStyle = "#000";
        word(ink.k, n, -110, 30, 46, { weight: 800 });
        ink.k.fillRect(-110, 70, 120, 14);
        ink.k.fillRect(-110, 100, 80, 14);
        for (const g of [ink.k, ink.v]) g.restore();
      });
      if (t > 5 * B) band(ink, 1040, 120, "BADGES OUT · DESKS LIVE", pr(t, 5 * B, 7 * B), 54);
    },
  },
  {
    time: "08:00",
    cue: "REGISTRATION",
    hud: true,
    draw: (ink, t, B) => {
      word(ink.v, "WELCOME", -10, 300, 250, { fill: tint(ink.v, "v", 0.3) });
      ink.k.fillRect(560, 760, 380, 30);
      ink.k.fillRect(600, 790, 24, 270);
      ink.k.fillRect(880, 790, 24, 270);
      ink.k.fillRect(0, 1060, PW, 8);
      person(ink.k, 760, 760, 260, "point");
      for (let i = 0; i < 6; i++) {
        const x = ((t * 140 + i * 150) % 900) - 120;
        if (x > 540) continue;
        const near = x > 420;
        person(ink.p, x, 1060, 290, near ? "point" : "down", t * 6 + i);
        if (x > 380) {
          ink.v.fillStyle = "#000";
          ink.v.fillRect(x - 18, 860, 36, 52);
        }
      }
      word(ink.k, "NEXT, PLEASE", 560, 440, 64, { weight: 800 });
      word(ink.k, "QR · BADGE · KIT · HALL A", 60, 1150, 34, { font: MONO, weight: 700 });
    },
  },
  {
    time: "08:30",
    cue: "HOUSE LIGHTS",
    hud: true,
    draw: (ink, t, B) => {
      const dark = outExpo(pr(t, 0.2, 1.4 * B));
      ink.k.fillRect(0, 0, PW, PH * dark);
      if (dark > 0.98) {
        // the spot: a knockout cone where paper shows through as light
        ink.k.save();
        ink.k.globalCompositeOperation = "destination-out";
        const o = outExpo(pr(t, 2 * B, 3 * B));
        ink.k.beginPath();
        ink.k.moveTo(500 - 30 * o, 0);
        ink.k.lineTo(500 + 30 * o, 0);
        ink.k.lineTo(500 + 230 * o, 1060);
        ink.k.lineTo(500 - 230 * o, 1060);
        ink.k.closePath();
        ink.k.fill();
        ink.k.restore();
        ink.v.fillStyle = tint(ink.v, "v", 0.35);
        ink.v.beginPath();
        ink.v.moveTo(500 - 30 * o, 0);
        ink.v.lineTo(500 + 30 * o, 0);
        ink.v.lineTo(500 + 230 * o, 1060);
        ink.v.lineTo(500 - 230 * o, 1060);
        ink.v.fill();
        ink.k.fillStyle = "#000";
        ink.k.fillRect(430, 820, 140, 240);
        if (t > 4 * B) word(ink.p, "SHHH.", 500, 1180, 120, { align: "center", fill: "#000" });
      }
    },
  },
  {
    time: "09:00",
    cue: "KEYNOTE",
    hud: true,
    draw: (ink, t, B) => {
      ink.v.fillStyle = tint(ink.v, "v", 0.95);
      ink.v.fillRect(160, 130, 680, 380);
      ink.k.lineWidth = 8;
      ink.k.strokeRect(160, 130, 680, 380);
      ink.p.fillStyle = "#000";
      ink.p.beginPath();
      ink.p.arc(500, 320, 60 + 8 * Math.sin(t * 4), 0, Math.PI * 2);
      ink.p.fill();
      person(ink.k, 430, 900, 330, t % (2 * B) < B ? "point" : "up");
      ink.k.fillRect(520, 700, 150, 200);
      ink.k.fillRect(0, 900, PW, 10);
      for (let i = 0; i < 11; i++) {
        ink.k.beginPath();
        ink.k.arc(40 + i * 95, 1130 + (i % 2) * 18, 62, Math.PI, 0);
        ink.k.fill();
      }
      const w1 = outBack(pr(t, B, B + 0.3), 2);
      const w2 = outBack(pr(t, 2 * B, 2 * B + 0.3), 2);
      if (w1 > 0) word(ink.p, "KEY", 700, 760, 170 * w1, { fill: tint(ink.p, "p", 0.85) });
      if (w2 > 0) word(ink.k, "NOTE", 700, 890, 130 * w2, { outline: 6 });
      if (t > 4 * B) band(ink, 560, 100, "WELCOME, EVERYONE —", pr(t, 4 * B, 6 * B), 48);
    },
  },
  {
    time: "13:00",
    cue: "HALL CHANGE",
    hud: true,
    draw: (ink, t, B) => {
      // theatre rows morph into banquet rounds
      const m = outExpo(pr(t, 2 * B, 4.5 * B));
      ink.k.lineWidth = 3;
      for (let r = 0; r < 6; r++) {
        for (let c = 0; c < 8; c++) {
          const id = r * 8 + c;
          const tx = 140 + c * 102;
          const ty = 300 + r * 120;
          const table = Math.floor(id / 8);
          const ang = ((id % 8) / 8) * Math.PI * 2;
          const cx = [250, 500, 750, 250, 500, 750][table];
          const cy = [380, 380, 380, 760, 760, 760][table];
          const bx = cx + Math.cos(ang) * 110;
          const by = cy + Math.sin(ang) * 110;
          const x = lerp(tx, bx, m);
          const y = lerp(ty, by, m);
          ink.k.fillRect(x - 22, y - 22, 44, 44);
        }
      }
      if (m > 0.2) {
        ink.v.fillStyle = tint(ink.v, "v", 0.7);
        [[250, 380], [500, 380], [750, 380], [250, 760], [500, 760], [750, 760]].forEach(([x, y]) => {
          ink.v.beginPath();
          ink.v.arc(x, y, 80 * m, 0, Math.PI * 2);
          ink.v.fill();
        });
      }
      word(ink.p, m < 0.5 ? "THEATRE" : "BANQUET", 60, 1080, 150, { fill: tint(ink.p, "p", 0.9) });
      word(ink.k, "RESET IN 40 MIN · 48 CHAIRS · 6 ROUNDS", 60, 1170, 32, { font: MONO, weight: 700 });
    },
  },
  {
    time: "17:30",
    cue: "CLOSE",
    hud: true,
    draw: (ink, t, B) => {
      // thank-you, then load-out: each ink un-prints in turn
      const outP = pr(t, 3.5 * B, 4.5 * B);
      const outV = pr(t, 4.5 * B, 5.5 * B);
      const outK = pr(t, 5.5 * B, 7 * B);
      if (outP < 1) {
        ink.p.fillStyle = tint(ink.p, "p", 0.6 * (1 - outP));
        sunburst(ink.p, 500, 560, 900, 16, -t * 0.1);
      }
      if (outV < 1) {
        ink.v.fillStyle = tint(ink.v, "v", 0.95 * (1 - outV) + 0.05);
        word(ink.v, "THANK", 60, 520, 260, { fill: tint(ink.v, "v", Math.max(0.05, 0.95 * (1 - outV))) });
      }
      if (outK < 1) {
        ink.k.save();
        ink.k.globalAlpha = 1 - outK;
        word(ink.k, "THANK", 60, 520, 260, { outline: 8 });
        word(ink.k, "YOU.", 60, 790, 260, { outline: 8 });
        truss(ink.k, 60, 1000, 940, 50, 1 - outK, 5);
        word(ink.k, "LOAD-OUT · STRIKE · HOME", 60, 1150, 34, { font: MONO, weight: 700 });
        ink.k.restore();
      }
    },
  },
  {
    time: "",
    cue: "THE OUTCOME",
    draw: (ink, t, B) => {
      const a = outExpo(pr(t, 0, 1.2));
      ink.v.fillStyle = tint(ink.v, "v", 0.15 * a);
      ink.v.fillRect(0, 0, PW, PH);
      word(ink.k, "NOBODY SEES", 60, 330, 150, { outline: 7 });
      word(ink.k, "THE RUN OF SHOW.", 60, 480, 110, { outline: 6 });
      if (t > 2 * B) word(ink.v, "EVERYONE", 60, 760, 190, { fill: "#000" });
      if (t > 3 * B) word(ink.p, "FEELS IT.", 60, 940, 190, { fill: "#000" });
      if (t > 5 * B) {
        ink.k.fillRect(60, 1040, 880, 6);
        word(ink.k, "EVENT MANAGEMENT · PURPLEHAT EVENTS", 60, 1110, 38, { font: MONO, weight: 700 });
        word(ink.k, "PURPLEHATEVENTS.IN", 60, 1165, 38, { font: MONO, weight: 700 });
      }
    },
  },
];
