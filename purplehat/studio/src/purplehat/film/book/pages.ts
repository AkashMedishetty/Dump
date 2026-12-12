import { fibre, GRAPHITE, INK, PAPER, type Fonts } from "./textures";
import { canvasTexture } from "./util";

export type Photos = Partial<Record<"stage" | "letters" | "badges" | "scan", HTMLImageElement | null>>;

/** A real print clipped to the page: white border, slight turn, soft shadow, a paperclip, a pencilled caption. */
export function clipPhoto(ctx: CanvasRenderingContext2D, img: HTMLImageElement | null | undefined, x: number, y: number, w: number, rot: number, caption: string, f: Fonts) {
  if (!img) return;
  const h = (w - 44) * (img.height / img.width) + 64;
  ctx.save();
  ctx.translate(x + w / 2, y + h / 2);
  ctx.rotate(rot);
  ctx.shadowColor = "rgba(60,44,28,0.3)";
  ctx.shadowBlur = 26;
  ctx.shadowOffsetX = 10;
  ctx.shadowOffsetY = 14;
  ctx.fillStyle = "#fbf9f4";
  ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.shadowColor = "rgba(0,0,0,0)";
  ctx.drawImage(img, -w / 2 + 22, -h / 2 + 22, w - 44, h - 64);
  const cg = ctx.createLinearGradient(w / 2 - 160, h / 2 - 160, w / 2, h / 2);
  cg.addColorStop(0, "rgba(255,255,255,0)");
  cg.addColorStop(1, "rgba(255,255,255,0.22)");
  ctx.fillStyle = cg;
  ctx.fillRect(-w / 2, -h / 2, w, h);
  ctx.strokeStyle = "rgba(120,122,126,0.95)";
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.roundRect(-w / 2 + 70, -h / 2 - 40, 44, 150, 22);
  ctx.stroke();
  ctx.beginPath();
  ctx.roundRect(-w / 2 + 80, -h / 2 - 24, 24, 104, 12);
  ctx.stroke();
  ctx.restore();
  ctx.fillStyle = GRAPHITE;
  ctx.font = `400 30px ${f.hand}`;
  ctx.fillText(caption, x + 20, y + h + 60);
}

/** Printed pages for the film's spreads. 28 × 21 cm → 2048 × 1536. All content is illustrative and says so. */
const W = 2048;
const H = 1536;
const L = 170;

/** A right page: fibre, gutter on the left, scored hinge lines for its pop-up, a folio. */
export function pageTexture(f: Fonts, folio: string, hinges: number[], seed: number) {
  return canvasTexture(W, H, (ctx) => {
    fibre(ctx, W, H, PAPER, seed, 1);
    const g = ctx.createLinearGradient(0, 0, 160, 0);
    g.addColorStop(0, "rgba(110,88,60,0.16)");
    g.addColorStop(1, "rgba(110,88,60,0)");
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 160, H);
    ctx.strokeStyle = "rgba(120,100,76,0.16)";
    ctx.lineWidth = 2;
    hinges.forEach((z) => {
      const y = ((z + 10.5) / 21) * H;
      ctx.beginPath();
      ctx.moveTo(W * 0.1, y);
      ctx.lineTo(W * 0.9, y);
      ctx.stroke();
    });
    ctx.fillStyle = "rgba(36,33,29,0.7)";
    ctx.textAlign = "center";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "8px";
    ctx.fillText(`PURPLEHAT  ·  ${folio}`, W / 2, H - 70);
    ctx.letterSpacing = "0px";
  });
}

type Ctx = CanvasRenderingContext2D;

/** Shared left-page furniture: fibre, gutter on the right, a mono header with ILLUSTRATIVE and a rule. */
function leftPage(ctx: Ctx, f: Fonts, seed: number, head: string) {
  fibre(ctx, W, H, PAPER, seed, 1);
  const g = ctx.createLinearGradient(W, 0, W - 170, 0);
  g.addColorStop(0, "rgba(110,88,60,0.18)");
  g.addColorStop(1, "rgba(110,88,60,0)");
  ctx.fillStyle = g;
  ctx.fillRect(W - 170, 0, 170, H);
  ctx.fillStyle = INK;
  ctx.font = `400 22px ${f.mono}`;
  ctx.letterSpacing = "8px";
  ctx.fillText(head, L, 190);
  ctx.fillStyle = "rgba(36,33,29,0.55)";
  ctx.fillText("ILLUSTRATIVE", L, 228);
  ctx.letterSpacing = "0px";
  ctx.fillStyle = "rgba(36,33,29,0.8)";
  ctx.fillRect(L, 256, 1400, 2);
}

/** Printed rows: time in mono, what in the book serif, a note in italic, hairline under each. */
function rows(ctx: Ctx, f: Fonts, items: readonly (readonly [string, string, string])[], y0: number, pitch: number, width = 1000) {
  items.forEach(([t, what, note], i) => {
    const y = y0 + i * pitch;
    ctx.fillStyle = INK;
    ctx.font = `400 26px ${f.mono}`;
    ctx.fillText(t, L + 70, y);
    ctx.font = `400 46px ${f.book}`;
    ctx.fillText(what, L + 250, y);
    if (note) {
      ctx.font = `italic 400 32px ${f.book}`;
      ctx.fillStyle = "rgba(36,33,29,0.66)";
      ctx.fillText(note, L + 250, y + 42);
    }
    ctx.fillStyle = "rgba(36,33,29,0.14)";
    ctx.fillRect(L, y + 70, width, 1.5);
  });
}

function pencil(ctx: Ctx, size = 36, width = 2.6) {
  ctx.strokeStyle = GRAPHITE;
  ctx.fillStyle = GRAPHITE;
  ctx.lineWidth = width;
  ctx.lineCap = "round";
  ctx.lineJoin = "round";
  return (text: string, x: number, y: number, fnt: string) => {
    ctx.font = `400 ${size}px ${fnt}`;
    ctx.fillText(text, x, y);
  };
}

function arrow(ctx: Ctx, x0: number, y0: number, x1: number, y1: number, bow = 26) {
  ctx.beginPath();
  ctx.moveTo(x0, y0);
  ctx.quadraticCurveTo((x0 + x1) / 2, (y0 + y1) / 2 - bow, x1, y1);
  ctx.stroke();
  const a = Math.atan2(y1 - ((y0 + y1) / 2 - bow), x1 - (x0 + x1) / 2);
  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(x1 - 18 * Math.cos(a - 0.45), y1 - 18 * Math.sin(a - 0.45));
  ctx.moveTo(x1, y1);
  ctx.lineTo(x1 - 18 * Math.cos(a + 0.45), y1 - 18 * Math.sin(a + 0.45));
  ctx.stroke();
}

function tick(ctx: Ctx, x: number, y: number) {
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(x + 12, y + 14);
  ctx.lineTo(x + 34, y - 18);
  ctx.stroke();
}

/** Spread 2, left: the delegates' itinerary, a boarding-pass stub, pencil ticks. */
export function miceNotes(f: Fonts) {
  return canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 61, "ITINERARY · DELEGATES");
    rows(
      ctx,
      f,
      [
        ["DAY 0", "Arrivals", "meet & greet at the gate"],
        ["", "Transfers", "coaches every 20 minutes"],
        ["", "Check-in", "keys waiting, rooms by floor"],
        ["DAY 1", "Plenary", "the hall, 09:30"],
        ["DAY 2", "Exhibition floor", "stands A–F, open 10:00"],
        ["DAY 3", "Incentive", "the city, by evening"],
      ],
      350,
      124,
      900,
    );
    const p = pencil(ctx);
    [350, 474, 598].forEach((y) => tick(ctx, L + 1000, y - 14));
    p("coach 2 → 5 min late", L + 1060, 490, f.hand);
    arrow(ctx, L + 1050, 478, L + 1000, 470, 10);
    // boarding-pass stub, stapled
    ctx.save();
    ctx.translate(1560, 1170);
    ctx.rotate(-0.05);
    ctx.shadowColor = "rgba(60,44,28,0.22)";
    ctx.shadowBlur = 18;
    ctx.shadowOffsetY = 8;
    ctx.fillStyle = "#faf7f0";
    ctx.fillRect(-300, -140, 600, 280);
    ctx.shadowColor = "rgba(0,0,0,0)";
    ctx.fillStyle = "rgba(90,45,230,0.85)";
    ctx.fillRect(-300, -140, 600, 36);
    ctx.fillStyle = INK;
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "6px";
    ctx.fillText("BOARDING PASS", -270, -70);
    ctx.letterSpacing = "0px";
    ctx.font = `400 92px ${f.display}`;
    ctx.fillText("HYD", -270, 30);
    ctx.fillText("PNQ", 90, 30);
    ctx.font = `400 40px ${f.book}`;
    ctx.fillText("→", 0, 18);
    ctx.font = `400 20px ${f.mono}`;
    ctx.fillStyle = "rgba(36,33,29,0.6)";
    ctx.fillText("GROUP · 42 PAX · ILLUSTRATIVE", -270, 100);
    ctx.setLineDash([6, 8]);
    ctx.strokeStyle = "rgba(36,33,29,0.3)";
    ctx.beginPath();
    ctx.moveTo(180, -104);
    ctx.lineTo(180, 140);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
    p("all 42 in ✓", 1330, 1400, f.hand);
    // a pencilled route sketch
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(L + 300, 1210, 150, 0, Math.PI * 2);
    ctx.stroke();
    arrow(ctx, L + 250, 1250, L + 420, 1140, 70);
    p("HYD", L + 200, 1290, f.hand);
    p("PNQ", L + 400, 1120, f.hand);
  });
}

/** Spread 3, left: the activation plan — a crowd-flow sketch round the pavilion, cue times. */
export function activationNotes(f: Fonts, ph: Photos = {}) {
  return canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 67, "ACTIVATION · LAUNCH NIGHT");
    rows(
      ctx,
      f,
      [
        ["18:30", "Gates", "queue loops left, water at the turn"],
        ["19:10", "Crowd in", "phones out, the wall is live"],
        ["19:40", "Reveal", "projection, three passes, 90 s"],
        ["20:00", "Photo moment", "the pavilion, lit"],
      ],
      350,
      128,
      980,
    );
    const p = pencil(ctx);
    // plan: pavilion arc, queue loops, projector position
    const cx = L + 520;
    const cy = 1180;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.arc(cx, cy, 170, Math.PI, Math.PI * 2);
    ctx.lineTo(cx + 170, cy + 20);
    ctx.lineTo(cx - 170, cy + 20);
    ctx.closePath();
    ctx.stroke();
    for (let i = 0; i < 3; i++) {
      ctx.beginPath();
      ctx.ellipse(cx - 330, cy + 60 - i * 40, 110 - i * 20, 34, 0, 0, Math.PI * 2);
      ctx.stroke();
    }
    arrow(ctx, cx - 220, cy + 110, cx - 60, cy + 70, 30);
    ctx.strokeRect(cx - 20, cy + 190, 40, 28);
    ctx.setLineDash([10, 10]);
    ctx.beginPath();
    ctx.moveTo(cx, cy + 190);
    ctx.lineTo(cx - 150, cy - 90);
    ctx.moveTo(cx, cy + 190);
    ctx.lineTo(cx + 150, cy - 90);
    ctx.stroke();
    ctx.setLineDash([]);
    p("projector", cx + 40, cy + 220, f.hand);
    p("queue", cx - 430, cy + 150, f.hand);
    p("reveal on the beat", L + 1060, 610, f.hand);
    arrow(ctx, L + 1050, 600, L + 1000, 606, 8);
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.ellipse(L + 40, 606, 58, 30, -0.1, 0, Math.PI * 2);
    ctx.stroke();
    clipPhoto(ctx, ph.letters, 1290, 900, 560, 0.04, "ANMPICON 2025 · AIG, Hyderabad", f);
  });
}

/** Spread 4, left: the cue sheet. Returns the GO position in canvas px, where the ring is pencilled live. */
export function cueSheet(f: Fonts, ph: Photos = {}) {
  const go: [number, number] = [L + 960, 1000];
  const tex = canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 71, "CUE SHEET · SHOW 1");
    ctx.fillStyle = "rgba(36,33,29,0.6)";
    ctx.font = `400 20px ${f.mono}`;
    ctx.letterSpacing = "6px";
    ctx.fillText("CUE", L + 20, 320);
    ctx.fillText("DEPT", L + 200, 320);
    ctx.fillText("ACTION", L + 400, 320);
    ctx.letterSpacing = "0px";
    const cues: [string, string, string][] = [
      ["LX 10", "Light", "house to half"],
      ["SND 4", "Sound", "walk-in out, VOG"],
      ["VID 7", "Video", "the opener on the wall"],
      ["LX 11", "Light", "beams, slow sweep"],
      ["LX 12", "Light", "full stage"],
    ];
    cues.forEach(([c, d, a], i) => {
      const y = 410 + i * 118;
      ctx.fillStyle = INK;
      ctx.font = `400 30px ${f.mono}`;
      ctx.fillText(c, L + 20, y);
      ctx.font = `italic 400 34px ${f.book}`;
      ctx.fillStyle = "rgba(36,33,29,0.7)";
      ctx.fillText(d, L + 200, y);
      ctx.fillStyle = INK;
      ctx.font = `400 44px ${f.book}`;
      ctx.fillText(a, L + 400, y);
      ctx.fillStyle = "rgba(36,33,29,0.14)";
      ctx.fillRect(L, y + 48, 1000, 1.5);
    });
    const p = pencil(ctx, 40);
    // standby bracket and marks
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(L + 1060, 380);
    ctx.lineTo(L + 1090, 380);
    ctx.lineTo(L + 1090, 910);
    ctx.lineTo(L + 1060, 910);
    ctx.stroke();
    p("SB", L + 1110, 660, f.hand);
    p("SB", L + 1110, 420, f.hand);
    ctx.font = `400 64px ${f.hand}`;
    ctx.fillText("GO", go[0] - 42, go[1] + 22);
    p("on the downbeat", go[0] + 90, go[1] + 14, f.hand);
    p("channel 1 · stage manager", L + 20, 1200, f.hand);
    p("doors 19:30 · show 20:00", L + 20, 1270, f.hand);
    ctx.lineWidth = 2;
    arrow(ctx, go[0] - 200, go[1] - 60, go[0] - 70, go[1] - 10, 20);
    clipPhoto(ctx, ph.stage, 1330, 1060, 500, 0.05, "MBSE Summit 2025 · the main stage", f);
  });
  return { tex, go };
}

/** Spread 5, left: the awards night running order. */
export function galaNotes(f: Fonts, ph: Photos = {}) {
  const dot: [number, number] = [0, 0];
  const tex = canvasTexture(W, H, (ctx) => {
    leftPage(ctx, f, 79, "RUNNING ORDER · AWARDS NIGHT");
    rows(
      ctx,
      f,
      [
        ["19:00", "Guests arrive", "the long table, lit"],
        ["19:45", "Welcome", "house to half, one voice"],
        ["20:00", "The awards", "six categories, walk-up 12 s"],
        ["21:15", "Dinner", "rounds of ten"],
        ["22:30", "Close", "cars from 22:45"],
      ],
      350,
      128,
      980,
    );
    const p = pencil(ctx);
    p("trophies stage left", L + 1060, 610, f.hand);
    arrow(ctx, L + 1050, 600, L + 1000, 606, 8);
    p("spot on the podium", L + 1060, 740, f.hand);
    ctx.lineWidth = 2;
    // table plan: rounds
    for (let r = 0; r < 2; r++)
      for (let c = 0; c < 5; c++) {
        ctx.beginPath();
        ctx.arc(L + 120 + c * 150, 1120 + r * 150, 46, 0, Math.PI * 2);
        ctx.stroke();
      }
    ctx.strokeRect(L + 120, 980, 600, 40);
    p("stage", L + 760, 1010, f.hand);
    // where the full stop goes: right after "Close" (row 5), on its baseline
    clipPhoto(ctx, ph.badges, 1300, 980, 540, 0.03, "MBSE 2025 · five badge classes", f);
    ctx.font = `400 46px ${f.book}`;
    dot[0] = L + 250 + ctx.measureText("Close").width + 9;
    dot[1] = 350 + 4 * 128 - 5;
  });
  return { tex, dot };
}
