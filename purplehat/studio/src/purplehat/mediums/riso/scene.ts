/**
 * The poster run. Five sheets come off the press, each printed in up to four drums:
 *   1 badge      a delegate badge drops in on its lanyard; "Conference season." prints under it
 *   2 people     the word, then a cascade of badges, overprinting it
 *   3 places     the house curtain opens on "Places"; a follow-spot finds the speaker (the blue dot)
 *   4 programme  the season as a tour poster: four real events, photos separated into violet + grey
 *   5 poster     the drums come into register as the PhE mark draws and its dots land: "We compose experiences."
 * Every function draws coverage into the Press masters for one frame; the press prints them.
 */
import { drawCanvas } from "../../../phe/brand/phe-logo.js";
import { drawDropPose, placeLogo, type LogoPlace } from "../../../phe/Logo";
import { EASE, dropLand } from "../../../phe/motion";
import { hash, type DrawOpts, type InkName, type Painter, type Press } from "./press";
import TL from "./timeline.json";

export type Fmt = "9x16" | "16x9";
export interface Photo {
  key: HTMLCanvasElement;
  mid: HTMLCanvasElement;
}
export type Photos = Record<"opai" | "mbse" | "anmpicon", Photo>;

export const SHOTS = TL.shots as Record<"badge" | "people" | "places" | "programme" | "poster", [number, number]>;
export const FRAMES = TL.frames;
export const FPS = TL.fps;

const FONT = `PheSans, "DM Sans", Arial, sans-serif`;
const clamp = (v: number, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const seg = (f: number, a: number, b: number) => clamp((f - a) / (b - a));
const TAU = Math.PI * 2;

// ------------------------------------------------------------------ drawing helpers
function rr(g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) {
  g.beginPath();
  g.roundRect(x, y, w, h, Math.min(r, w / 2, h / 2));
}
const circ = (g: CanvasRenderingContext2D, x: number, y: number, r: number) => {
  g.beginPath();
  g.arc(x, y, Math.max(0.01, r), 0, TAU);
};

let mctx: CanvasRenderingContext2D | null = null;
function setFont(g: CanvasRenderingContext2D, size: number, weight: number, track: number) {
  g.font = `${weight} ${size}px ${FONT}`;
  (g as unknown as { letterSpacing: string }).letterSpacing = `${(track * size).toFixed(2)}px`;
  g.textBaseline = "alphabetic";
  g.textAlign = "left";
}
export function textW(s: string, size: number, weight = 500, track = 0) {
  if (!mctx) mctx = document.createElement("canvas").getContext("2d")!;
  setFont(mctx, size, weight, track);
  return mctx.measureText(s).width - track * size; // letter-spacing trails the last glyph
}
interface TextOpts extends DrawOpts {
  weight?: number;
  track?: number;
  align?: "left" | "center" | "right";
}
const textPainter = (s: string, x: number, y: number, size: number, o: TextOpts): Painter => (g) => {
  const weight = o.weight ?? 500, track = o.track ?? 0;
  setFont(g, size, weight, track);
  const w = textW(s, size, weight, track);
  const x0 = o.align === "center" ? x - w / 2 : o.align === "right" ? x - w : x;
  g.fillText(s, x0, y);
};
function text(P: Press, ink: InkName, s: string, x: number, y: number, size: number, o: TextOpts = {}) {
  P.draw(ink, textPainter(s, x, y, size, o), o);
}
/** fit a size so `s` is at most `w` px wide */
const fit = (s: string, w: number, max: number, weight = 500, track = 0) => Math.min(max, (w / textW(s, 100, weight, track)) * 100);

/** the drum's leading edge sweeping over [top, bot] from frame f0 (dur frames): returns clipY, or -1 before */
function pass(f: number, f0: number, top: number, bot: number, dur = 5) {
  if (f < f0) return -1;
  const u = clamp((f - f0 + 1) / dur);
  return lerp(top, bot + 2, u);
}

/** a transform wrapper: rotate by `a` about (px, py), then translate (dx, dy) */
const xf = (px: number, py: number, a: number, dx: number, dy: number, fn: Painter): Painter => (g) => {
  g.translate(px + dx, py + dy);
  g.rotate(a);
  g.translate(-px, -py);
  fn(g);
};

// ------------------------------------------------------------------ printer's marks (in every drum, so they show the register)
function marks(P: Press, fmt: Fmt, colourBar: boolean) {
  const { W, H } = P;
  const m = fmt === "9x16" ? 60 : 54, L = 34, o = 12;
  const crop: Painter = (g) => {
    g.lineWidth = 2;
    g.beginPath();
    for (const [cx, cy, sx, sy] of [[m, m, -1, -1], [W - m, m, 1, -1], [m, H - m, -1, 1], [W - m, H - m, 1, 1]] as const) {
      g.moveTo(cx + sx * o, cy);
      g.lineTo(cx + sx * (o + L), cy);
      g.moveTo(cx, cy + sy * o);
      g.lineTo(cx, cy + sy * (o + L));
    }
    g.stroke();
  };
  const target = (x: number, y: number): Painter => (g) => {
    g.lineWidth = 2;
    g.beginPath();
    g.arc(x, y, 11, 0, TAU);
    g.moveTo(x - 20, y);
    g.lineTo(x + 20, y);
    g.moveTo(x, y - 20);
    g.lineTo(x, y + 20);
    g.stroke();
  };
  const tx = fmt === "9x16" ? [[W / 2, m / 2 + 2], [W / 2, H - m / 2 - 2]] : [[m / 2 + 2, H / 2], [W - m / 2 - 2, H / 2]];
  for (const ink of ["grey", "violet", "blue", "night"] as InkName[]) {
    P.draw(ink, crop);
    for (const [x, y] of tx) P.draw(ink, target(x, y));
  }
  if (colourBar) {
    // a printer's colour bar in the foot margin: each drum at 100 / 60 / 30 %
    const s = fmt === "9x16" ? 26 : 22, gap = 6;
    const x0 = fmt === "9x16" ? W - 90 - 12 * (s + gap) + gap : W - 120 - 12 * (s + gap) + gap;
    const y0 = H - m - s + 1;
    (["violet", "blue", "grey", "night"] as InkName[]).forEach((ink, i) => {
      [1, 0.6, 0.3].forEach((t, j) => {
        const x = x0 + (i * 3 + j) * (s + gap);
        const sq: Painter = (g) => g.fillRect(x, y0, s, s);
        if (t === 1) P.draw(ink, sq);
        else P.draw(ink, sq, { tint: t });
      });
    });
  }
}

// ------------------------------------------------------------------ badges
interface BadgeStyle {
  card: "violet" | "tint" | "grey";
  head: InkName | "paper";
}
/**
 * A badge hanging from (cx, top) on a single-band lanyard, local units scaled by s. The whole thing is rotated
 * about a pivot `len` px above the clip (the wearer's neck, off the sheet) and dropped by dy.
 */
function miniBadge(P: Press, cx: number, top: number, s: number, st: BadgeStyle, ang: number, dy: number, len: number, strapInk: InkName = "grey") {
  const w = 200 * s, h = 276 * s, x = cx - w / 2;
  const T = (fn: Painter): Painter => xf(cx, top - len, ang, 0, dy, fn);
  // strap: one band from off the top down to the clip, with the lanyard's woven dots knocked out
  P.draw(strapInk, T((g) => g.fillRect(cx - 11 * s, top - len - 40, 22 * s, len + 40 - 18 * s)));
  P.knock([strapInk], T((g) => {
    g.beginPath();
    for (let y = top - 40 * s; y > top - len - 40; y -= 34 * s) {
      g.moveTo(cx + 3.2 * s, y);
      g.arc(cx, y, 3.2 * s, 0, TAU);
    }
    g.fill();
  }));
  // clip
  P.draw("grey", T((g) => {
    rr(g, cx - 13 * s, top - 30 * s, 26 * s, 52 * s, 7 * s);
    g.fill();
  }));
  // card
  if (st.card === "violet") {
    P.draw("violet", T((g) => {
      rr(g, x, top, w, h, 16 * s);
      g.fill();
    }));
  } else {
    P.draw("grey", T((g) => {
      rr(g, x, top, w, h, 16 * s);
      g.fill();
    }), { tint: st.card === "grey" ? 0.5 : 0.42 });
    P.draw(st.card === "grey" ? "grey" : "violet", T((g) => {
      g.beginPath();
      g.roundRect(x, top, w, 70 * s, [16 * s, 16 * s, 0, 0]);
      g.fill();
    }));
  }
  // slot (die-cut: paper through every drum), then the clip shows through it
  P.knock(true, T((g) => {
    rr(g, cx - 34 * s, top + 16 * s, 68 * s, 13 * s, 6.5 * s);
    g.fill();
  }));
  P.draw("grey", T((g) => g.fillRect(cx - 10 * s, top + 10 * s, 20 * s, 14 * s)));
  // the person: head + shoulders
  const head: Painter = T((g) => {
    circ(g, cx, top + 128 * s, 34 * s);
    g.fill();
  });
  const body: Painter = T((g) => {
    g.save();
    g.beginPath();
    g.rect(x, top, w, 222 * s);
    g.clip();
    rr(g, cx - 62 * s, top + 172 * s, 124 * s, 110 * s, 55 * s);
    g.fill();
    g.restore();
  });
  if (st.card === "grey") {
    P.draw("grey", head);
    P.draw("grey", body);
  } else if (st.head === "paper") {
    P.knock(["violet", "grey"], head);
    P.knock(["violet", "grey"], body);
  } else {
    P.draw(st.head, head, { knock: st.head === "blue" ? ["violet", "grey"] : undefined });
    P.draw(st.card === "violet" ? "grey" : "violet", body);
  }
  // name bars
  const barInk: InkName = st.card === "tint" ? "violet" : "grey";
  P.draw(barInk, T((g) => {
    rr(g, x + 26 * s, top + 236 * s, 110 * s, 12 * s, 6 * s);
    g.fill();
  }), st.card === "violet" ? { knock: ["violet"] } : {});
}

/** the hero badge of sheet 1: a delegate pass on a two-strap lanyard */
function heroBadge(P: Press, cx: number, top: number, s: number, ang: number, dy: number, f: number) {
  const w = 560 * s, h = 740 * s, x = cx - w / 2;
  const piv = top - 1000 * s;
  const T = (fn: Painter): Painter => xf(cx, piv, ang, 0, dy, fn);
  // two straps, blue, converging on the ring
  const strap = (side: number): Painter => (g) => {
    g.lineWidth = 34 * s;
    g.lineCap = "butt";
    g.beginPath();
    g.moveTo(cx + side * 14 * s, top - 92 * s);
    g.lineTo(cx + side * 205 * s, top - 1250 * s);
    g.stroke();
  };
  for (const side of [-1, 1]) {
    P.draw("blue", T(strap(side)));
    // woven dots along the strap
    P.knock(["blue"], T((g) => {
      const x0 = cx + side * 14 * s, y0 = top - 92 * s, x1 = cx + side * 205 * s, y1 = top - 1250 * s;
      const L = Math.hypot(x1 - x0, y1 - y0);
      g.beginPath();
      for (let d = 40 * s; d < L; d += 44 * s) {
        const u = d / L, px = lerp(x0, x1, u), py = lerp(y0, y1, u);
        g.moveTo(px + 5.5 * s, py);
        g.arc(px, py, 5.5 * s, 0, TAU);
      }
      g.fill();
    }));
  }
  // ring + clip in grey
  P.draw("grey", T((g) => {
    g.lineWidth = 9 * s;
    circ(g, cx, top - 74 * s, 22 * s);
    g.stroke();
    rr(g, cx - 22 * s, top - 54 * s, 44 * s, 104 * s, 10 * s);
    g.fill();
  }));
  // card: grey tint body, violet band
  P.draw("grey", T((g) => {
    rr(g, x, top, w, h, 34 * s);
    g.fill();
  }), { tint: 0.3, knock: ["blue"] });
  P.draw("violet", T((g) => {
    g.beginPath();
    g.roundRect(x, top, w, 196 * s, [34 * s, 34 * s, 0, 0]);
    g.fill();
  }), { knock: ["grey"] });
  // slot
  P.knock(true, T((g) => {
    rr(g, cx - 64 * s, top + 34 * s, 128 * s, 24 * s, 12 * s);
    g.fill();
  }));
  P.draw("grey", T((g) => g.fillRect(cx - 18 * s, top + 26 * s, 36 * s, 26 * s)));
  // DELEGATE, knocked out of the band (light is paper)
  P.knock(["violet"], T(textPainter("DELEGATE", cx, top + 150 * s, 44 * s, { align: "center", track: 0.26 })));
  // portrait: shoulders, then a paper gap, then the head (cut-paper layering)
  P.draw("violet", T((g) => {
    g.save();
    g.beginPath();
    g.rect(x, top, w, 600 * s);
    g.clip();
    rr(g, cx - 168 * s, top + 470 * s, 336 * s, 300 * s, 150 * s);
    g.fill();
    g.restore();
  }), { knock: ["grey"] });
  P.knock(["violet", "grey"], T((g) => {
    circ(g, cx, top + 352 * s, 112 * s);
    g.fill();
  }));
  P.draw("violet", T((g) => {
    circ(g, cx, top + 352 * s, 98 * s);
    g.fill();
  }));
  // name lines (no names: a pass is for anyone)
  P.draw("violet", T((g) => {
    rr(g, x + 56 * s, top + 640 * s, 290 * s, 26 * s, 13 * s);
    g.fill();
  }), { knock: ["grey"] });
  P.draw("night", T((g) => {
    rr(g, x + 56 * s, top + 684 * s, 180 * s, 18 * s, 9 * s);
    g.fill();
  }), { knock: ["grey"] });
  void f;
}

// ------------------------------------------------------------------ sheet 1: badge
function shotBadge(P: Press, f: number, f2: number, fmt: Fmt) {
  const v = fmt === "9x16";
  const cx = v ? 540 : 560, top = v ? 372 : 238, s = v ? 1 : 0.8;
  const land = 15;
  // fall (accelerating) then the lanyard's elastic catch, swing decaying
  let dy: number, ang: number;
  if (f2 < land) {
    const u = (f2 + 4) / (land + 4);
    dy = -(v ? 820 : 560) * (1 - u * u);
    ang = -0.05;
  } else {
    const t = (f2 - land) / 30;
    dy = 64 * s * Math.exp(-t / 0.2) * Math.sin((TAU * t) / 0.34 + 0.2);
    ang = -0.05 * Math.cos((TAU * t) / 1.5) * Math.exp(-t / 1.1);
  }
  heroBadge(P, cx, top, s, ang, dy, f);

  // headline: two passes on beats, the full stop is the one accent dot and lands on the next
  const size = v ? fit("Conference", 900, 168) : fit("Conference", 820, 196);
  const x = v ? 90 : 1000;
  const b1 = v ? 1320 : 500, b2 = b1 + size * 0.98;
  const c1 = pass(f, 45, b1 - size * 0.78, b1 + 6, 5);
  const c2 = pass(f, 60, b2 - size * 0.78, b2 + 6, 5);
  if (c1 > 0) text(P, "violet", "Conference", x, b1, size, { track: -0.035, clipY: c1 });
  if (c2 > 0) text(P, "violet", "season", x, b2, size, { track: -0.035, clipY: c2 });
  // full stop: drops and lands on f90
  const r = size * 0.083;
  const dx = x + textW("season", size, 500, -0.035) + r * 1.15;
  const dd = dropLand((f - 90) / 30, { unit: r / 12.75, fromPx: 900 });
  if (dd.o > 0) {
    P.draw("blue", (g) => {
      g.translate(dx, b2 + dd.y);
      g.scale(dd.sx, dd.sy);
      circ(g, 0, -r, r);
      g.fill();
    });
  }
}


// ------------------------------------------------------------------ sheet 2: people
function shotPeople(P: Press, f: number, f2: number, fmt: Fmt) {
  const v = fmt === "9x16";
  const f0 = SHOTS.people[0];
  // the word prints on the cut, huge, in grey
  const size = v ? fit("People", 900, 330) : 340;
  const bx = v ? 84 : 112, base = v ? 1452 : 980;
  const c = pass(f, f0, base - size * 0.76, base + size * 0.24, 6);
  if (c > 0) text(P, "grey", "People", bx, base, size, { track: -0.045, clipY: c });

  // a crowd of badges cascades in, back row to front, each its own person; the front row overprints the word
  type B = { x: number; top: number; s: number; st: BadgeStyle };
  const V = (card: BadgeStyle["card"], head: BadgeStyle["head"]): BadgeStyle => ({ card, head });
  const list: B[] = v
    ? [
        { x: 150, top: 380, s: 0.62, st: V("grey", "paper") },
        { x: 520, top: 320, s: 0.62, st: V("grey", "paper") },
        { x: 900, top: 420, s: 0.62, st: V("grey", "paper") },
        { x: 330, top: 640, s: 0.86, st: V("tint", "violet") },
        { x: 720, top: 600, s: 0.86, st: V("tint", "blue") },
        { x: 1010, top: 760, s: 0.86, st: V("tint", "violet") },
        { x: 190, top: 960, s: 1.14, st: V("violet", "paper") },
        { x: 590, top: 1010, s: 1.14, st: V("violet", "paper") },
      ]
    : [
        { x: 250, top: 170, s: 0.5, st: V("grey", "paper") },
        { x: 700, top: 130, s: 0.5, st: V("grey", "paper") },
        { x: 1150, top: 190, s: 0.5, st: V("grey", "paper") },
        { x: 1610, top: 150, s: 0.5, st: V("grey", "paper") },
        { x: 470, top: 330, s: 0.7, st: V("tint", "violet") },
        { x: 940, top: 300, s: 0.7, st: V("tint", "blue") },
        { x: 1390, top: 360, s: 0.7, st: V("tint", "violet") },
        { x: 1800, top: 320, s: 0.7, st: V("tint", "violet") },
        { x: 320, top: 560, s: 0.92, st: V("violet", "paper") },
        { x: 1100, top: 610, s: 0.92, st: V("violet", "paper") },
        { x: 1620, top: 570, s: 0.92, st: V("violet", "paper") },
      ];
  list.forEach((b, i) => {
    const land = f0 + 8 + Math.round(i * (v ? 4.5 : 3.4));
    const len = b.top + 60;
    let dy: number, ang: number;
    if (f2 < land) {
      const u = clamp((f2 - (land - 8)) / 8);
      if (u <= 0) return;
      dy = -(b.top + 300 * b.s + 80) * (1 - u * u);
      ang = 0;
    } else {
      const t = (f2 - land) / 30;
      dy = 30 * b.s * Math.exp(-t / 0.16) * Math.sin((TAU * t) / 0.28 + 0.15);
      const ph = hash(i * 13 + 5) * TAU;
      ang = (0.035 + 0.025 * hash(i)) * Math.sin((TAU * t) / (1.2 + 0.4 * hash(i + 9)) + ph) * Math.exp(-t / 1.6);
    }
    miniBadge(P, b.x, b.top, b.s, b.st, ang, dy, len, b.st.card === "violet" ? "violet" : "grey");
  });
}

// ------------------------------------------------------------------ sheet 3: places
function shotPlaces(P: Press, f: number, f2: number, fmt: Fmt) {
  const v = fmt === "9x16";
  const { W } = P;
  const f0 = SHOTS.places[0];
  const G = v
    ? { house: 1300, val: 236, floor: 1172, screen: [252, 420, 576, 330], lect: [712, 1000, 122], spk: [770, 938], src: [150, -60], heads: [1450, 1600], hr: [52, 64], hs: 150 }
    : { house: 810, val: 140, floor: 700, screen: [660, 214, 600, 318], lect: [1338, 560, 110], spk: [1392, 514], src: [360, -60], heads: [880, 990], hr: [44, 54], hs: 130 };

  const c = pass(f, f0, 0, G.house + 4, 6);
  if (c < 0) return;
  // curtains: closed on the cut, open with anticipation (computed first: the stage is only seen between them)
  const ou = seg(f2, f0 + 8, f0 + 30);
  const open = ou <= 0 ? 0 : EASE.anticipate(ou);
  const minW = v ? 132 : 230;
  const cw = lerp(W / 2 + 2, minW, open);
  const stageClip = (fn: Painter): Painter => (g) => {
    g.beginPath();
    g.rect(cw - 4, 0, W - 2 * cw + 8, G.floor + 2);
    g.clip();
    fn(g);
  };
  // the house: a solid grey flood (big fields are solid ink)
  P.draw("grey", (g) => g.fillRect(0, 0, W, G.house), { clipY: c });
  // the screen is light: paper
  const [sx, sy, sw, sh] = G.screen;
  P.knock(["grey"], stageClip((g) => g.fillRect(sx, sy, sw, sh)));
  const ws = v ? fit("Places", sw - 110, 190) : fit("Places", sw - 120, 170);
  P.draw("violet", stageClip(textPainter("Places", sx + sw / 2, sy + sh / 2 + ws * 0.35, ws, { align: "center", track: -0.035 })), { clipY: c });

  // the stage riser and its lip of light
  P.draw("violet", (g) => g.fillRect(0, G.floor, W, G.house - G.floor), { clipY: c });
  P.knock(["violet"], (g) => g.fillRect(0, G.floor + 10, W, 5));
  // lectern + speaker (the speaker's head is the blue dot)
  const [lx, ly, lw] = G.lect;
  P.draw("violet", stageClip((g) => {
    g.beginPath();
    g.moveTo(lx, ly);
    g.lineTo(lx + lw, ly);
    g.lineTo(lx + lw - 14, G.floor);
    g.lineTo(lx + 14, G.floor);
    g.closePath();
    g.fill();
    rr(g, G.spk[0] - 42, G.spk[1] + 36, 84, 90, 40);
    g.fill();
  }), { clipY: c });
  P.knock(["violet"], stageClip((g) => g.fillRect(lx + 6, ly + 8, lw - 12, 4)));

  // follow-spot: switches on, swings across, finds the speaker on the beat
  const on = f0 + 33, landF = f0 + 48;
  if (f2 >= on) {
    const u = seg(f2, on, landF);
    const e = EASE.overshoot(u);
    const tx = lerp(v ? 260 : 700, G.spk[0], e);
    const [ox, oy] = G.src;
    const hw = v ? 128 : 110;
    const beam = (k: number): Painter => (g) => {
      g.beginPath();
      g.moveTo(ox - 10 * k, oy);
      g.lineTo(ox + 10 * k, oy);
      g.lineTo(tx + hw * k, G.floor + 6);
      g.ellipse(tx, G.floor + 6, hw * k, 22 * k, 0, 0, Math.PI);
      g.lineTo(tx - hw * k, G.floor + 6);
      g.closePath();
      g.fill();
    };
    // halo: the flood thinned to a halftone, then the beam itself is paper (light is paper; it never thins violet)
    P.knock(["grey"], beam(1.42));
    P.draw("grey", (g) => {
      g.save();
      beam(1.42)(g);
      g.restore();
    }, { tint: 0.5 });
    P.knock(["grey"], beam(1));
  }
  // speaker head, blue, printed after the beam so it sits in the light
  P.draw("blue", stageClip((g) => {
    circ(g, G.spk[0], G.spk[1], v ? 36 : 32);
    g.fill();
  }), { clipY: c, knock: ["violet"] });

  // curtains: closed on the cut, open with anticipation; the pleats let the grey flood show through
  const ch = v ? G.floor - 20 : G.floor - 12;
  const rise = (v ? 90 : 60) * open;
  const curtain = (side: number): Painter => (g) => {
    // hem lifts toward the inner edge as the curtain is gathered back
    g.beginPath();
    if (side < 0) {
      g.moveTo(0, 0);
      g.lineTo(cw, 0);
      g.lineTo(cw, ch - rise);
      g.quadraticCurveTo(cw * 0.45, ch - rise * 0.15, 0, ch);
    } else {
      g.moveTo(W - cw, 0);
      g.lineTo(W, 0);
      g.lineTo(W, ch);
      g.quadraticCurveTo(W - cw * 0.45, ch - rise * 0.15, W - cw, ch - rise);
    }
    g.closePath();
    g.fill();
  };
  for (const side of [-1, 1]) {
    P.draw("violet", curtain(side), { clipY: c });
    P.knock(["violet"], (g) => {
      const n = 6;
      g.lineWidth = 5;
      for (let i = 1; i < n; i++) {
        const u = i / n;
        const xi = side < 0 ? cw * u : W - cw * u;
        g.beginPath();
        g.moveTo(xi, G.val);
        for (let y = G.val; y < ch - 30; y += 20) g.lineTo(xi + Math.sin(y / 70 + i * 1.7) * 6 * (1 - open * 0.5), y);
        g.stroke();
      }
    });
  }
  // valance with a scalloped hem
  P.draw("violet", (g) => {
    g.fillRect(0, 0, W, G.val);
    const r = v ? 45 : 40;
    for (let x = r; x < W + r; x += r * 2) {
      circ(g, x, G.val, r);
      g.fill();
    }
  }, { clipY: c, knock: ["grey"] });

  // the audience, in front of the house: two rows, the back row a halftone (further away), the front solid,
  // each head cut out of the row behind with a paper gap; they bob on the beat
  const beatBob = (i: number, row: number) => {
    let y = 0;
    for (const bf of [f0 + 60, f0 + 75, f0 + 90]) {
      const t = f2 - bf - ((i * 3 + row * 2) % 5);
      if (t >= 0 && t < 10) y -= Math.sin((Math.PI * t) / 10) * (7 + 4 * hash(i * 7 + row));
    }
    return y;
  };
  const cut = pass(f, f0 + 2, G.heads[0] - G.hr[0] - 20, P.H, 6);
  if (cut > 0)
    [0, 1].forEach((row) => {
      const hy = G.heads[row], r0 = G.hr[row], step = G.hs * (row ? 1.22 : 1);
      const off = row % 2 ? step * 0.5 : step * 0.1;
      for (let i = -1, x = off - step / 2; x < W + step; x += step, i++) {
        const jx = (hash(i * 31 + row * 7) - 0.5) * step * 0.22, r = r0 * (1 + (hash(i * 17 + row) - 0.5) * 0.16);
        const cx = x + jx, cy = hy + beatBob(i, row) + (hash(i + row * 3) - 0.5) * 18;
        const person = (pad: number): Painter => (g) => {
          circ(g, cx, cy, r + pad);
          g.fill();
          rr(g, cx - r * 1.55 - pad, cy + r * 1.08 - pad, r * 3.1 + pad * 2, 600, r * 1.3 + pad);
          g.fill();
        };
        if (row === 1) P.knock(["violet"], person(10), { clipY: cut });
        if (row === 0) P.draw("violet", person(0), { clipY: cut, tint: 0.62, knock: ["grey"] });
        else P.draw("violet", person(0), { clipY: cut, knock: ["grey"] });
      }
    });
}

// ------------------------------------------------------------------ sheet 4: programme (the season)
const SEASON: Array<{ name: string; detail: string; photo: keyof Photos | null }> = [
  { name: "OPAI 2025", detail: "ANNUAL CONFERENCE", photo: "opai" },
  { name: "MBSE Summit 2025", detail: "INCOSE INDIA · PCCOE PUNE", photo: "mbse" },
  { name: "ANMPICON 2025", detail: "AIG HOSPITAL, HYDERABAD", photo: "anmpicon" },
  { name: "TG ASICON 2026", detail: "", photo: null },
];

function shotProgramme(P: Press, f: number, f2: number, fmt: Fmt, photos: Photos) {
  const v = fmt === "9x16";
  const f0 = SHOTS.programme[0];
  const X = v ? 90 : 120, R = v ? 990 : 1800;
  // header
  const hb = v ? 330 : 150;
  const hc = pass(f, f0, hb - 30, hb + 6, 4);
  if (hc > 0) text(P, "night", "THE SEASON", X, hb, v ? 30 : 26, { track: 0.24, clipY: hc });
  // rules draw across (grey)
  const rule = (y: number, x0: number, x1: number, start: number) => {
    const u = EASE.travel(seg(f, start, start + 12));
    if (u <= 0) return;
    P.draw("grey", (g) => g.fillRect(x0, y, (x1 - x0) * u, 3));
  };
  rule(hb + 34, X, R, f0 + 2);
  const cells = SEASON.map((e, i) =>
    v
      ? { e, x: X, y: hb + 64 + i * 270, cw: 340, ch: 236, tx: X + 376, row: true }
      : { e, x: i % 2 ? 1000 : X, y: hb + 70 + Math.floor(i / 2) * 400, cw: 340, ch: 236, tx: (i % 2 ? 1000 : X) + 374, row: false },
  );
  cells.forEach((c, i) => {
    const fi = f0 + i * 15; // a row per beat, the first as the sheet lands
    if (v) rule(c.y + 264, X, R, f0 + 4 + i * 3);
    else if (i < 2) rule(c.y + 290, X, R, f0 + 4 + i * 3);
    if (f < fi) return;
    // the photo chip is a pasted-in print: it lands with a small turn and settles
    const ph = c.e.photo ? photos[c.e.photo] : null;
    const u = seg(f2, fi, fi + 8);
    const rot = ((i % 2 ? 1 : -1) * (1.2 + 2.6 * (1 - EASE.overshoot(u))) * Math.PI) / 180;
    const cy = c.y + 18 - 26 * (1 - EASE.arrive(u));
    const top = cy, bot = cy + c.ch;
    // drums in sequence: grey, then violet, then night
    const cg = pass(f, fi, top - 20, bot + 20, 5);
    const cv = pass(f, fi + 2, top - 20, bot + 20, 5);
    if (ph) {
      if (cg > 0) P.image("grey", ph.mid, c.x, cy, c.cw, c.ch, { rot, clipY: cg });
      if (cv > 0) P.image("violet", ph.key, c.x, cy, c.cw, c.ch, { rot, clipY: cv });
    } else if (cg > 0) {
      // no photo yet: the people + places capsule, printed as a halftone card
      const chip: Painter = (g) => {
        g.translate(c.x + c.cw / 2, cy + c.ch / 2);
        g.rotate(rot);
        g.translate(-c.cw / 2, -c.ch / 2);
      };
      P.draw("grey", (g) => {
        chip(g);
        g.fillRect(0, 0, c.cw, c.ch);
      }, { tint: 0.34, clipY: cg });
      if (cv > 0)
        P.draw("violet", (g) => {
          chip(g);
          const ph2 = c.ch * 0.42, pw = c.cw * 0.62;
          g.lineWidth = 12;
          rr(g, (c.cw - pw) / 2, (c.ch - ph2) / 2, pw, ph2, ph2 / 2);
          g.stroke();
          circ(g, (c.cw - pw) / 2 + pw - ph2 / 2, c.ch / 2, ph2 / 2 - 18);
          g.fill();
        }, { clipY: cv, knock: ["grey"] });
    }
    // type
    const ns = v ? fit("MBSE Summit 2025", R - c.tx, 60) : 54;
    const nb = c.y + (v ? 110 : 78);
    const ct = pass(f, fi + 2, nb - ns, nb + 10, 4);
    if (ct > 0) text(P, "violet", c.e.name, c.tx, nb, ns, { track: -0.02, clipY: ct });
    if (c.e.detail) {
      const ds = v ? 24 : 22, db = nb + (v ? 54 : 50);
      const cd = pass(f, fi + 4, db - ds, db + 6, 3);
      if (cd > 0) text(P, "night", c.e.detail, c.tx, db, ds, { track: 0.16, clipY: cd });
    }
  });
}

// ------------------------------------------------------------------ sheet 5: the PhE poster
export function posterLayout(fmt: Fmt) {
  if (fmt === "9x16") {
    const place = placeLogo("primary", { width: 760, left: 90, top: 470 });
    const tx = place.x + 0.75 * place.k;
    return { place, tx, tsize: 118, t1: 1196, t2: 1314, url: 1472, usize: 34 };
  }
  const place = placeLogo("primary", { width: 640, left: 150, top: 300, frameW: 1920, frameH: 1080 });
  const tx = 1010;
  return { place, tx, tsize: 112, t1: 520, t2: 634, url: 808, usize: 32 };
}

/** absolute frames of the end sheet */
export const POSTER = {
  strokes0: SHOTS.poster[0] + 4,
  beats: [SHOTS.poster[0] + 30, SHOTS.poster[0] + 45, SHOTS.poster[0] + 60] as [number, number, number],
  word: SHOTS.poster[0] + 63,
  tag: SHOTS.poster[0] + 70,
  url: SHOTS.poster[0] + 80,
  /** the drums are in register from here */
  register: SHOTS.poster[0] + 34,
};

function shotPoster(P: Press, f: number, fmt: Fmt) {
  const L = posterLayout(fmt);
  const pl: LogoPlace = L.place;
  const t = (f - POSTER.strokes0) / FPS;
  const sc = 0.95;
  const st = { P: [0.0, 0.5], "h-stem": [0.2, 0.46], "h-arch": [0.38, 0.68], "E-top": [0.46, 0.7], "E-bowl": [0.52, 0.9] } as Record<string, [number, number]>;
  const strokes = Object.fromEntries(Object.entries(st).map(([k, [a, b]]) => [k, [a * sc, b * sc]])) as never;
  const beats = POSTER.beats.map((b) => (b - POSTER.strokes0) / FPS) as [number, number, number];
  const word: [number, number] = [(POSTER.word - POSTER.strokes0) / FPS, (POSTER.word + 12 - POSTER.strokes0) / FPS];
  const pose = drawDropPose(Math.max(0, t), { drawEase: EASE.pen, strokes, beats, word, dropHeight: (pl.dot("P").y + 80) / pl.k });
  const opts = { layout: "primary" as const, x: pl.x, y: pl.y, scale: pl.k, pose };
  // strokes + wordmark: violet drum; dots: blue drum (each is its own separation)
  P.draw("violet", (g) => {
    drawCanvas(g, { ...opts, color: "#000", dotColor: "rgba(0,0,0,0)" });
  });
  P.draw("blue", (g) => {
    drawCanvas(g, { ...opts, color: "rgba(0,0,0,0)", dotColor: "#000" });
  });
  // tagline + URL
  const c1 = pass(f, POSTER.tag, L.t1 - L.tsize, L.t1 + 8, 4);
  const c2 = pass(f, POSTER.tag + 3, L.t2 - L.tsize, L.t2 + 30, 4);
  if (c1 > 0) text(P, "violet", "We compose", L.tx, L.t1, L.tsize, { track: -0.035, clipY: c1 });
  if (c2 > 0) text(P, "violet", "experiences.", L.tx, L.t2, L.tsize, { track: -0.035, clipY: c2 });
  const cu = pass(f, POSTER.url, L.url - 40, L.url + 10, 3);
  if (cu > 0) text(P, "night", "purplehatevents.in", L.tx, L.url, L.usize, { track: 0.02, weight: 500, clipY: cu });
}

// ------------------------------------------------------------------ the run
type Off = Record<InkName, [number, number]>;
const BASE: Record<keyof typeof SHOTS, Off> = {
  badge: { grey: [-8, 6], violet: [0, 0], blue: [6, -5], night: [-3, 3] },
  people: { grey: [7, -6], violet: [-3, 2], blue: [-6, 6], night: [3, -4] },
  places: { grey: [-7, -6], violet: [3, 4], blue: [7, 2], night: [0, 0] },
  programme: { grey: [7, 5], violet: [-2, -3], blue: [-6, 5], night: [3, 2] },
  poster: { grey: [-34, 22], violet: [0, 0], blue: [30, -26], night: [-22, -16] },
};

export function shotAt(f: number): keyof typeof SHOTS {
  for (const k of Object.keys(SHOTS) as (keyof typeof SHOTS)[]) if (f >= SHOTS[k][0] && f < SHOTS[k][1]) return k;
  return "poster";
}

/** sheet feed: the next blank sheet slides over the last print for FEED frames, landing on the shot's first beat */
export const FEED = 7;
export function feedAt(f: number): { next: keyof typeof SHOTS; u: number } | null {
  for (const k of ["people", "places", "programme", "poster"] as const) {
    const b = SHOTS[k][0];
    if (f >= b - FEED && f < b) return { next: k, u: (f - (b - FEED) + 1) / FEED };
  }
  return null;
}

export function drawFrame(P: Press, f: number, fmt: Fmt, photos: Photos, force?: keyof typeof SHOTS): { off: Off; seed: number } {
  const f2 = f - (f % 2); // drawings on twos; type and drum passes on ones
  const shot = force ?? shotAt(f);
  const seed = Math.floor(f / 2) + 1 + (force ? 5000 : 0);
  marks(P, fmt, shot === "poster");
  if (shot === "badge") shotBadge(P, f, f2, fmt);
  else if (shot === "people") shotPeople(P, f, f2, fmt);
  else if (shot === "places") shotPlaces(P, f, f2, fmt);
  else if (shot === "programme") shotProgramme(P, f, f2, fmt, photos);
  else shotPoster(P, f, fmt);

  const base = BASE[shot];
  const off = {} as Off;
  for (const [k, ink] of (["grey", "violet", "blue", "night"] as InkName[]).entries()) {
    let [x, y] = base[ink];
    let boil = 1.2;
    if (shot === "poster") {
      // the drums pull into register: a damped settle onto zero
      const t = Math.max(0, (f - SHOTS.poster[0]) / FPS);
      const k2 = Math.exp(-t / 0.32) * Math.cos(t * 7.5);
      x *= k2;
      y *= k2;
      boil = f >= POSTER.register ? 0 : 1.2;
      if (f >= POSTER.register) x = y = 0;
    }
    x += (hash(seed * 17 + k * 3) - 0.5) * 2 * boil;
    y += (hash(seed * 29 + k * 7) - 0.5) * 2 * boil;
    off[ink] = [x, y];
  }
  return { off, seed };
}
