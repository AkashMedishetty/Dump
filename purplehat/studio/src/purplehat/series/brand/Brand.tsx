import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { Lockup } from "../Lockup";

/** Film 8 — One system, every surface (Design & branding). Pure Swiss motion (R27 / R2 / R3): one idea per frame,
 *  the dot as protagonist, words that do what they say, a HUD. Problem → solution → MARK · TYPE · COLOUR · GRID ·
 *  SYSTEM → outcome → v6. 37.5 s + 8.5 s at 60 fps. */
export const BRAND_FPS = 60;
const MAIN = 59.5; // 0–30 brief→grid · 30–52 icons, motion, finish, applied, in the room · 52–59.5 system + outcome
const CHAPTERS: [string, string, number][] = [["00", "BRIEF", 0], ["01", "MARK", 9], ["02", "TYPE", 14], ["03", "COLOUR", 19], ["04", "GRID", 24], ["05", "ICONS", 30], ["06", "MOTION", 33.5], ["07", "FINISH", 37], ["08", "APPLIED", 41.5], ["09", "IN THE ROOM", 48.5], ["10", "SYSTEM", 52]];
const END = 8;
export const BRAND_FRAMES = Math.round((MAIN + END) * BRAND_FPS);
const K = { violet: "#5A2DE6", lilac: "#D4C7FF", paper: "#F4F1EC", ink: "#17112B", grey: "#CFCBC4" };
const AV = '"Avenir Next", Avenir, "Helvetica Neue", sans-serif';
const MONO = 'Menlo, "JetBrains Mono", monospace';

const cl = (x: number) => Math.max(0, Math.min(1, x));
const pr = (t: number, a: number, b: number) => cl((t - a) / (b - a));
const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
const expoOut = (x: number) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x));
const expoInOut = (x: number) => (x <= 0 ? 0 : x >= 1 ? 1 : x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2);
const quartIn = (x: number) => x * x * x * x;
const backOut = (x: number, s = 1.6) => 1 + (s + 1) * Math.pow(x - 1, 3) + s * Math.pow(x - 1, 2);

/** a line of type that rises out of a mask (R2) */
const Rise: React.FC<{ t: number; at: number; out?: number; size: number; color?: string; weight?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, at, out = 99, size, color = K.ink, weight = 700, children, style }) => {
  const a = expoOut(pr(t, at, at + 0.55));
  const b = expoInOut(pr(t, out, out + 0.4));
  if (a <= 0 || b >= 1) return null;
  return (
    <div style={{ overflow: "hidden", lineHeight: 1.0, paddingBottom: size * 0.08 }}>
      <div style={{ fontFamily: AV, fontWeight: weight, fontSize: size, letterSpacing: -size * 0.035, color, transform: `translateY(${(1 - a) * 110 - b * 110}%)`, whiteSpace: "nowrap", ...style }}>{children}</div>
    </div>
  );
};

/** v6 tile path */
const tilePath = (x: number, y: number, s: number, r: number[]) => {
  const [tl, tr, br, bl] = r.map((v) => Math.max(0, Math.min(s, v)));
  return `M ${x + tl} ${y} L ${x + s - tr} ${y} A ${tr} ${tr} 0 0 1 ${x + s} ${y + tr} L ${x + s} ${y + s - br} A ${br} ${br} 0 0 1 ${x + s - br} ${y + s} L ${x + bl} ${y + s} A ${bl} ${bl} 0 0 1 ${x} ${y + s - bl} L ${x} ${y + tl} A ${tl} ${tl} 0 0 1 ${x + tl} ${y} Z`;
};
const TILES = [
  { sx: -1, sy: -1, outer: 0, inner: 2 },
  { sx: 1, sy: -1, outer: 1, inner: 3 },
  { sx: 1, sy: 1, outer: 2, inner: 0 },
  { sx: -1, sy: 1, outer: 3, inner: 1 },
];

/** the mark under construction: square → guides → split → corners round → 45° → petals (exact v6 geometry) */
const MarkBuild: React.FC<{ t: number; size: number; color: string; accent: string; guides?: boolean }> = ({ t, size, color, accent, guides = true }) => {
  const a = size / 2;
  const appear = expoOut(pr(t, 0, 0.5));
  const split = expoInOut(pr(t, 0.9, 1.5));
  const gap = (size / 18) * split;
  const rOuter = expoInOut(pr(t, 1.6, 2.3));
  const rInner = expoInOut(pr(t, 2.3, 3.0));
  const rot = 45 * expoInOut(pr(t, 3.1, 3.9));
  const acc = expoInOut(pr(t, 3.6, 4.2));
  const g = guides ? 1 - pr(t, 3.9, 4.4) : 0;
  return (
    <svg width={size * 2.2} height={size * 2.2} viewBox={`${-size * 1.1} ${-size * 1.1} ${size * 2.2} ${size * 2.2}`} style={{ overflow: "visible" }}>
      {g > 0 && (
        <g stroke={K.violet} strokeWidth={1.5} opacity={g * appear} fill="none">
          <line x1={-size} y1={0} x2={size} y2={0} strokeDasharray="6 6" />
          <line x1={0} y1={-size} x2={0} y2={size} strokeDasharray="6 6" />
          <circle r={a * Math.SQRT2} strokeDasharray="2 8" />
          {rOuter > 0.05 && <path d={`M ${-a - gap / 2} ${-gap / 2} A ${a} ${a} 0 0 1 ${-gap / 2} ${-a - gap / 2}`} strokeWidth={2} />}
          <text x={a + 18} y={-a + 4} fontFamily={MONO} fontSize={18} fill={K.violet} stroke="none">{`a = ${Math.round(a)}`}</text>
          {rOuter > 0.5 && <text x={a + 18} y={-a + 30} fontFamily={MONO} fontSize={18} fill={K.violet} stroke="none">r = a</text>}
          {rot > 2 && <text x={a + 18} y={-a + 56} fontFamily={MONO} fontSize={18} fill={K.violet} stroke="none">{`θ = ${Math.round(rot)}°`}</text>}
        </g>
      )}
      <g transform={`rotate(${rot}) scale(${appear})`}>
        {TILES.map((tile, i) => {
          const r = [0, 0, 0, 0];
          r[tile.outer] = a * rOuter;
          r[tile.inner] = a * rInner;
          const ov = 1.2 * (1 - cl(gap));
          const x = tile.sx < 0 ? -a - gap / 2 + ov : gap / 2 - ov;
          const y = tile.sy < 0 ? -a - gap / 2 + ov : gap / 2 - ov;
          const c = i === 1 ? (acc > 0.5 ? accent : color) : color;
          return <path key={i} d={tilePath(x, y, a, r)} fill={c} />;
        })}
      </g>
    </svg>
  );
};

/** a generic grey "template" poster card (the problem) */
const Generic: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <div style={{ width: w, height: h, background: "#fff", borderRadius: 6, padding: w * 0.08, display: "flex", flexDirection: "column", gap: h * 0.04, boxShadow: "0 1px 0 rgba(0,0,0,0.06)" }}>
    <div style={{ height: h * 0.45, background: K.grey, borderRadius: 3 }} />
    <div style={{ height: h * 0.07, width: "80%", background: "#b7b2aa", borderRadius: 2 }} />
    <div style={{ height: h * 0.05, width: "60%", background: K.grey, borderRadius: 2 }} />
    <div style={{ height: h * 0.05, width: "70%", background: K.grey, borderRadius: 2 }} />
  </div>
);

/** applications of the identity (flat, guideline-style mockups) */
const App: React.FC<{ kind: string; w: number; h: number }> = ({ kind, w, h }) => {
  const s = Math.min(w, h);
  const base: React.CSSProperties = { width: w, height: h, borderRadius: s * 0.04, overflow: "hidden", position: "relative", fontFamily: AV };
  const mark = (sz: number, col = K.paper, acc = K.lilac) => (
    <svg width={sz} height={sz} viewBox={`${-sz / 2} ${-sz / 2} ${sz} ${sz}`}>
      <g transform="rotate(45)">
        {TILES.map((tile, i) => {
          const a = sz * 0.28;
          const r = [0, 0, 0, 0];
          r[tile.outer] = a;
          r[tile.inner] = a;
          const gp = sz * 0.03;
          return <path key={i} d={tilePath(tile.sx < 0 ? -a - gp / 2 : gp / 2, tile.sy < 0 ? -a - gp / 2 : gp / 2, a, r)} fill={i === 1 ? acc : col} />;
        })}
      </g>
    </svg>
  );
  if (kind === "badge")
    return (
      <div style={{ ...base, background: "#fff" }}>
        <div style={{ height: h * 0.3, background: K.violet, display: "flex", alignItems: "center", padding: `0 ${w * 0.08}px`, gap: w * 0.04 }}>
          {mark(h * 0.18)}
          <span style={{ color: K.paper, fontWeight: 700, fontSize: h * 0.07 }}>PurpleHat <span style={{ fontWeight: 400, color: K.lilac }}>Events.</span></span>
        </div>
        <div style={{ padding: w * 0.08 }}>
          <div style={{ fontWeight: 700, fontSize: h * 0.11, color: K.ink }}>DELEGATE</div>
          <div style={{ fontFamily: MONO, fontSize: h * 0.04, color: "#6b6580", marginTop: h * 0.02 }}>HALL A · DAY 01</div>
        </div>
        <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: h * 0.04, background: K.lilac }} />
      </div>
    );
  if (kind === "led")
    return (
      <div style={{ ...base, background: K.ink, display: "flex", alignItems: "center", justifyContent: "center", gap: w * 0.03 }}>
        {mark(h * 0.5)}
        <span style={{ color: K.paper, fontWeight: 700, fontSize: h * 0.2 }}>PurpleHat <span style={{ fontWeight: 400, color: K.lilac }}>Events.</span></span>
      </div>
    );
  if (kind === "sign")
    return (
      <div style={{ ...base, background: K.violet, padding: s * 0.1, color: K.paper, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div style={{ fontWeight: 700, fontSize: s * 0.2 }}>Hall A</div>
        <div style={{ fontSize: s * 0.32, fontWeight: 400 }}>→</div>
      </div>
    );
  if (kind === "social")
    return (
      <div style={{ ...base, background: K.paper, padding: s * 0.09, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div style={{ fontWeight: 700, fontSize: s * 0.13, color: K.ink, lineHeight: 1 }}>Save<br />the date<span style={{ color: K.violet }}>.</span></div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
          <span style={{ fontFamily: MONO, fontSize: s * 0.045, color: K.ink }}>12–14 · HALL A</span>
          {mark(s * 0.22, K.violet, K.lilac)}
        </div>
      </div>
    );
  if (kind === "phone")
    return (
      <div style={{ ...base, background: "#fff", border: `${s * 0.025}px solid ${K.ink}`, borderRadius: s * 0.12 }}>
        <div style={{ height: "30%", background: K.violet, display: "flex", alignItems: "flex-end", padding: s * 0.08 }}>
          <span style={{ color: K.paper, fontWeight: 700, fontSize: s * 0.11 }}>Programme</span>
        </div>
        {[0, 1, 2, 3].map((i) => (
          <div key={i} style={{ margin: `${s * 0.05}px ${s * 0.08}px 0`, height: s * 0.09, borderRadius: s * 0.02, background: i === 1 ? K.lilac : "#efedf3" }} />
        ))}
      </div>
    );
  return (
    <div style={{ ...base, background: K.lilac, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ fontWeight: 700, fontSize: s * 0.12, color: K.ink, textAlign: "center", lineHeight: 1.1 }}>Certificate<br /><span style={{ fontWeight: 400, fontSize: s * 0.07 }}>of attendance</span></div>
    </div>
  );
};

const Main: React.FC<{ startAt?: number; gStart?: number }> = ({ startAt = 0, gStart = 0 }) => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps + startAt;
  const tg = frame / fps + gStart;
  const portrait = H > W;
  const S = Math.min(W, H);
  const pad = portrait ? 60 : 72;
  const big = portrait ? 150 : 168;
  // backgrounds per section (hard cuts on the bar)
  const bg = t < 6 ? K.paper : t < 9 ? K.violet : t < 14 ? K.paper : t < 19 ? K.ink : t < 24 ? K.paper : t < 30 ? K.paper : t < 35 ? K.ink : K.paper;
  const textBlock = (children: React.ReactNode, top: number) => <div style={{ position: "absolute", left: pad, top }}>{children}</div>;

  // ── 0–6 the problem: a wall of identical templates
  let content: React.ReactNode = null;
  if (t < 6) {
    const cols = portrait ? 4 : 6;
    const rows = portrait ? 6 : 3;
    const cw = (W - pad * 2 - (cols - 1) * 18) / cols;
    const chh = cw * 1.3;
    const top = portrait ? 520 : 420;
    const fall = quartIn(pr(t, 5.2, 6));
    content = (
      <>
        {Array.from({ length: cols * rows }).map((_, i) => {
          const c = i % cols;
          const r = Math.floor(i / cols);
          const at = (c + r) * 0.05;
          const a = expoOut(pr(t, at, at + 0.6));
          const shuffle = Math.floor(t / 1) % 2 ? 1 : -1;
          const dx = t > 2 && t < 5 ? Math.sin((i + Math.floor(t * 2)) * 1.7) * 6 * shuffle : 0;
          return (
            <div key={i} style={{ position: "absolute", left: pad + c * (cw + 18) + dx, top: top + r * (chh + 18) + (1 - a) * 60 + fall * (300 + r * 80), opacity: a * (1 - fall) }}>
              <Generic w={cw} h={chh} />
            </div>
          );
        })}
        {textBlock(
          <>
            <Rise t={t} at={0.6} out={5.4} size={big * 0.8}>Every event</Rise>
            <Rise t={t} at={0.9} out={5.4} size={big * 0.8} color={K.violet}>looks the same.</Rise>
          </>,
          portrait ? 150 : 90,
        )}
      </>
    );
  }
  // ── 6–9 the solution: the dot drops, floods the frame
  if (t >= 6 && t < 9) {
    const lt = t - 6;
    const y = lerp(-200, H / 2, quartIn(pr(lt, -0.4, 0.45)));
    const squash = lt > 0.45 && lt < 0.7 ? 1 - Math.sin(pr(lt, 0.45, 0.7) * Math.PI) * 0.3 : 1;
    content = (
      <>
        <div style={{ position: "absolute", left: W / 2 - 40, top: y - 40, width: 80, height: 80, borderRadius: 80, background: K.lilac, transform: `scale(${1 / squash}, ${squash})`, opacity: 1 - pr(lt, 2.6, 2.9) }} />
        {textBlock(
          <>
            <Rise t={lt} at={0.7} size={big * 0.8} color={K.paper}>Unless it's</Rise>
            <Rise t={lt} at={0.95} size={big * 0.8} color={K.lilac}>built as a system.</Rise>
          </>,
          portrait ? H * 0.62 : H * 0.58,
        )}
      </>
    );
  }
  // ── 9–14 MARK: construction of the v6 mark
  if (t >= 9 && t < 14) {
    const lt = t - 9;
    content = (
      <>
        <div style={{ position: "absolute", left: W / 2 - S * 0.33, top: (portrait ? H * 0.42 : H * 0.5) - S * 0.33 }}>
          <MarkBuild t={lt} size={S * 0.3} color={K.ink} accent={K.violet} />
        </div>
        {textBlock(<Rise t={lt} at={0.2} size={big * 1.2}>Mark<span style={{ color: K.violet }}>.</span></Rise>, portrait ? 140 : 90)}
        <div style={{ position: "absolute", left: pad, bottom: portrait ? 230 : 140, fontFamily: MONO, fontSize: 20, letterSpacing: 2, color: K.ink, opacity: expoOut(pr(lt, 1, 1.6)) }}>
          SQUARE → FOUR TILES → CORNERS r = a → 45° → ONE ACCENT
        </div>
      </>
    );
  }
  // ── 14–19 TYPE: Avenir Next; weights snap on the beat, TRACKING tracks, the period is violet
  if (t >= 14 && t < 19) {
    const lt = t - 14;
    const weights = [400, 500, 600, 700];
    const wv = weights[Math.min(3, Math.floor(lt / 0.5))];
    const track = expoInOut(pr(lt, 2.4, 3.4)) - expoInOut(pr(lt, 4.2, 4.8));
    content = (
      <>
        <div style={{ position: "absolute", left: pad, top: portrait ? H * 0.2 : H * 0.12, fontFamily: AV, fontWeight: wv, fontSize: portrait ? 520 : 360, color: K.paper, letterSpacing: -20, lineHeight: 1 }}>
          Aa<span style={{ color: K.violet }}>.</span>
        </div>
        <div style={{ position: "absolute", left: pad, top: portrait ? H * 0.2 - 50 : H * 0.12 - 40, fontFamily: MONO, fontSize: 20, color: K.lilac, letterSpacing: 2 }}>{`AVENIR NEXT · ${["REGULAR", "MEDIUM", "DEMI", "BOLD"][weights.indexOf(wv)]} ${wv}`}</div>
        {lt > 2.2 && (
          <div style={{ position: "absolute", left: pad, top: portrait ? H * 0.58 : H * 0.5, fontFamily: AV, fontWeight: 700, fontSize: portrait ? 96 : 96, color: K.paper, letterSpacing: lerp(-3, portrait ? 30 : 46, track), opacity: expoOut(pr(lt, 2.2, 2.6)) }}>TRACKING</div>
        )}
        {textBlock(<Rise t={lt} at={0.1} size={big * 1.2} color={K.paper}>Type<span style={{ color: K.violet }}>.</span></Rise>, portrait ? H * 0.72 : H * 0.7)}
      </>
    );
  }
  // ── 19–24 COLOUR: four swatches deal in; the frame floods on the beat
  if (t >= 19 && t < 24) {
    const lt = t - 19;
    const sw: [string, string, string][] = [["Purple", K.violet, "#5A2DE6"], ["Lilac", K.lilac, "#D4C7FF"], ["Paper", K.paper, "#F4F1EC"], ["Ink", K.ink, "#17112B"]];
    const flood = lt > 3.5 ? sw[Math.min(3, Math.floor((lt - 3.5) / 0.375))] : null;
    const cw = portrait ? (W - pad * 2 - 30) / 2 : (W - pad * 2 - 3 * 24) / 4;
    const ch = portrait ? cw * 1.25 : cw * 1.2;
    content = (
      <>
        {sw.map(([name, col, hex], i) => {
          const a = backOut(pr(lt, 0.4 + i * 0.25, 0.95 + i * 0.25));
          const c = portrait ? i % 2 : i;
          const r = portrait ? Math.floor(i / 2) : 0;
          return (
            <div key={name} style={{ position: "absolute", left: pad + c * (cw + (portrait ? 30 : 24)), top: (portrait ? H * 0.3 : H * 0.3) + r * (ch + 30) + (1 - cl(a)) * 220, width: cw, height: ch, background: col, borderRadius: 14, border: col === K.paper ? `2px solid ${K.ink}` : "none", padding: 26, display: "flex", flexDirection: "column", justifyContent: "flex-end", opacity: cl(a * 3), transform: `rotate(${(1 - cl(a)) * (i - 1.5) * 6}deg)` }}>
              <div style={{ fontFamily: AV, fontWeight: 700, fontSize: 42, color: col === K.paper || col === K.lilac ? K.ink : K.paper }}>{name}</div>
              <div style={{ fontFamily: MONO, fontSize: 20, color: col === K.paper || col === K.lilac ? K.ink : K.paper, opacity: 0.75 }}>{hex}</div>
            </div>
          );
        })}
        {textBlock(<Rise t={lt} at={0.1} size={big * 1.2}>Colour<span style={{ color: K.violet }}>.</span></Rise>, portrait ? 140 : 90)}
        {flood && <AbsoluteFill style={{ background: flood[1], display: "flex", alignItems: "center", justifyContent: "center" }}><div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: 4, color: flood[1] === K.paper || flood[1] === K.lilac ? K.ink : K.paper }}>{flood[2]}</div></AbsoluteFill>}
      </>
    );
  }
  // ── 24–30 GRID: twelve columns draw; applications snap onto the grid on the beats
  if (t >= 24 && t < 30) {
    const lt = t - 24;
    const cols = 12;
    const gw = W - pad * 2;
    const colW = gw / cols;
    const draw = expoInOut(pr(lt, 0, 1.0));
    const items: [string, number, number, number, number, number][] = portrait
      ? [["badge", 0, 0.24, 4, 0.2, 1.0], ["social", 4, 0.24, 8, 0.2, 1.5], ["led", 0, 0.47, 12, 0.13, 2.0], ["sign", 0, 0.62, 5, 0.18, 2.5], ["phone", 5, 0.62, 3, 0.25, 3.0], ["cert", 8, 0.62, 4, 0.18, 3.5]]
      : [["badge", 0, 0.28, 2, 0.4, 1.0], ["led", 2, 0.28, 6, 0.2, 1.5], ["social", 8, 0.28, 4, 0.4, 2.0], ["sign", 2, 0.5, 3, 0.18, 2.5], ["phone", 5, 0.5, 1.5, 0.36, 3.0], ["cert", 0, 0.71, 2, 0.15, 3.5]];
    content = (
      <>
        <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          {Array.from({ length: cols + 1 }).map((_, i) => (
            <line key={i} x1={pad + i * colW} x2={pad + i * colW} y1={H * 0.18} y2={H * 0.18 + (H * 0.7) * cl(draw * 1.4 - i * 0.03)} stroke={K.violet} strokeWidth={1} opacity={0.5} />
          ))}
          <text x={pad} y={H * 0.18 - 14} fontFamily={MONO} fontSize={18} fill={K.violet}>12 COL · GUTTER 0 · MARGIN {pad}</text>
        </svg>
        {items.map(([kind, c0, y0, span, hh, at]) => {
          const a = expoOut(pr(lt, at, at + 0.45));
          if (a <= 0) return null;
          const w = span * colW - 12;
          const h = H * hh;
          return (
            <div key={kind} style={{ position: "absolute", left: pad + c0 * colW + 6, top: H * y0 + (1 - a) * 40, opacity: a }}>
              <App kind={kind} w={w} h={h} />
            </div>
          );
        })}
        {textBlock(<Rise t={lt} at={0.1} size={big * 0.9}>Grid<span style={{ color: K.violet }}>.</span></Rise>, portrait ? 60 : 30)}
      </>
    );
  }
  // ── 30–35 SYSTEM: everything at once on ink, pulling back into one coherent field
  if (t >= 30 && t < 35) {
    const lt = t - 30;
    const z = lerp(1.35, 0.92, expoInOut(pr(lt, 0, 3.5)));
    const kinds = ["badge", "led", "social", "sign", "phone", "cert", "social", "badge", "led", "sign", "cert", "phone"];
    const cols = portrait ? 3 : 4;
    const cw = (W * 0.9) / cols;
    const chh = cw * 0.78;
    content = (
      <>
        <div style={{ position: "absolute", left: W / 2, top: H / 2, transform: `translate(-50%,-50%) scale(${z})`, display: "grid", gridTemplateColumns: `repeat(${cols}, ${cw - 16}px)`, gap: 16 }}>
          {kinds.slice(0, portrait ? 12 : 12).map((k, i) => {
            const a = expoOut(pr(lt, i * 0.06, i * 0.06 + 0.5));
            return (
              <div key={i} style={{ opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
                <App kind={k} w={cw - 16} h={chh} />
              </div>
            );
          })}
        </div>
        <AbsoluteFill style={{ background: `linear-gradient(to bottom, ${K.ink}00 55%, ${K.ink}ee 85%)` }} />
        {textBlock(
          <>
            <Rise t={lt} at={1.2} size={big} color={K.paper}>One system<span style={{ color: K.violet }}>.</span></Rise>
          </>,
          portrait ? H * 0.8 : H * 0.72,
        )}
      </>
    );
  }
  // ── 35–37.5 outcome
  if (t >= 35) {
    const lt = t - 35;
    content = textBlock(
      <>
        <Rise t={lt} at={0.05} size={big}>One system.</Rise>
        <Rise t={lt} at={0.3} size={big} color={K.violet}>Every surface.</Rise>
        <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: 3, color: K.ink, marginTop: 28, opacity: expoOut(pr(lt, 0.9, 1.4)) }}>DESIGN & BRANDING · PURPLEHAT EVENTS</div>
      </>,
      portrait ? H * 0.36 : H * 0.3,
    );
  }
  return (
    <AbsoluteFill style={{ background: bg }}>
      {content}
      <Hud tg={tg} bg={bg} />
    </AbsoluteFill>
  );
};

/** the Swiss HUD, on global time */
const Hud: React.FC<{ tg: number; bg: string }> = ({ tg, bg }) => {
  const { fps, width: W, height: H } = useVideoConfig();
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const fg = bg === K.paper || bg === K.lilac ? K.ink : K.paper;
  const chap = CHAPTERS.filter((c) => tg >= c[2]).pop()!;
  return (
    <AbsoluteFill style={{ padding: pad, pointerEvents: "none", fontFamily: MONO, fontSize: 16, letterSpacing: 2, color: fg }}>
      <div style={{ display: "flex", justifyContent: "space-between", opacity: 0.8 }}>
        <span>PURPLEHAT — DESIGN & BRANDING</span>
        <span>{`F ${String(Math.round(tg * fps)).padStart(4, "0")}`}</span>
      </div>
      <div style={{ position: "absolute", left: pad, right: pad, bottom: pad, display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div style={{ display: "flex", gap: 16, flexWrap: "wrap", maxWidth: portrait ? 700 : 1300 }}>
          {CHAPTERS.map(([n, w]) => (
            <span key={w} style={{ opacity: chap[1] === w ? 1 : 0.35, color: chap[1] === w && bg !== K.violet ? K.violet : fg, fontWeight: 700 }}>{`${n} ${w}`}</span>
          ))}
        </div>
        <div style={{ width: portrait ? 160 : 320, height: 3, background: `${fg}33`, flexShrink: 0 }}>
          <div style={{ height: 3, width: `${cl(tg / MAIN) * 100}%`, background: bg === K.violet ? K.paper : K.violet }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const ICON_PATHS: [string, string][] = [
  ["BADGE", "M6 3h12a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM10 3V1.5h4V3M12 7.5a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5M8 16h8M9 18.5h6"],
  ["SPEAKER", "M12 3a3 3 0 0 1 3 3v5a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3zM6 11a6 6 0 0 0 12 0M12 17v4M8 21h8"],
  ["AGENDA", "M4 5h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM3 10h18M8 3v4M16 3v4M7 14h3M7 17h6"],
  ["VENUE", "M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21zM12 7a2.5 2.5 0 1 1 0 5a2.5 2.5 0 1 1 0-5"],
  ["CHECK-IN", "M3 3h6v6H3zM15 3h6v6h-6zM3 15h6v6H3zM15 15h2v2h-2zM19 19h2v2h-2zM12 3v3M12 9v3h3M18 12h3"],
  ["STAGE", "M4 4h16v9H4zM2 20h20M7 20v-4h10v4M12 13v3"],
];

/** 30–52: the new sections — icons, motion, finish (Blender), applied (Blender), in the room (real photos) */
const More: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const lt = frame / fps;
  const tg = 30 + lt;
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const big = portrait ? 150 : 168;
  const f = portrait ? "portrait" : "landscape";
  let bg = K.paper;
  let content: React.ReactNode = null;
  const title = (s: string, at: number, out: number, color: string = K.ink, top = portrait ? 140 : 90) => (
    <div style={{ position: "absolute", left: pad, top }}>
      <Rise t={lt} at={at} out={out} size={big * 0.9} color={color}>
        {s}
        <span style={{ color: color === K.paper ? K.lilac : K.violet }}>.</span>
      </Rise>
    </div>
  );
  if (lt < 3.5) {
    // ICONS: six line icons draw themselves on a 24-unit grid
    const cols = portrait ? 2 : 3;
    const cell = portrait ? 300 : 300;
    const gx0 = portrait ? (W - cols * cell) / 2 : W * 0.38;
    const gy0 = portrait ? H * 0.3 : H * 0.18;
    content = (
      <>
        {ICON_PATHS.map(([name, d], i) => {
          const c = i % cols;
          const r = Math.floor(i / cols);
          const a = pr(lt, 0.2 + i * 0.18, 1.1 + i * 0.18);
          return (
            <div key={name} style={{ position: "absolute", left: gx0 + c * cell, top: gy0 + r * (cell + 20), width: cell - 30 }}>
              <svg width={cell - 30} height={cell - 30} viewBox="-2 -2 28 28">
                {[0, 6, 12, 18, 24].map((g) => (
                  <g key={g} stroke={K.violet} strokeWidth={0.05} opacity={0.5 * (1 - pr(lt, 2.6, 3.2))}>
                    <line x1={g} y1={0} x2={g} y2={24} />
                    <line x1={0} y1={g} x2={24} y2={g} />
                  </g>
                ))}
                <path d={d} fill="none" stroke={K.ink} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - expoOut(a)} />
              </svg>
              <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: 2, color: K.ink, opacity: expoOut(pr(lt, 0.8 + i * 0.18, 1.2 + i * 0.18)) }}>{name}</div>
            </div>
          );
        })}
        {title("Icons", 0.05, 3.2)}
        <div style={{ position: "absolute", left: pad, top: portrait ? 330 : 270, fontFamily: MONO, fontSize: 20, letterSpacing: 2, color: K.ink, opacity: expoOut(pr(lt, 0.5, 1)) * (1 - pr(lt, 3.1, 3.4)) }}>24 GRID · 1.6 STROKE · ROUND JOINS</div>
      </>
    );
  } else if (lt < 7) {
    // MOTION: the mark's animation, with its keyframes and easing laid out underneath
    bg = K.ink;
    const m = lt - 3.5;
    const vw = portrait ? W * 0.84 : W * 0.48;
    const vh = portrait ? vw * 0.95 : vw * (9 / 16);
    const keysT = [0, 0.8, 1.9, 3.3, 4.9];
    const names = ["SQUARE", "SPLIT", "PETALS", "DOT", "WORD"];
    const tl = portrait ? H * 0.68 : H * 0.72;
    const tlw = portrait ? W - pad * 2 : W * 0.48;
    const head = cl((m * 1.6) / 6.5);
    content = (
      <>
        <div style={{ position: "absolute", left: portrait ? pad : W * 0.44, top: portrait ? H * 0.22 : H * 0.17, width: vw, height: vh, overflow: "hidden", borderRadius: 8, opacity: expoOut(pr(m, 0.05, 0.5)) }}>
          <Sequence from={Math.round(3.5 * fps)} layout="none">
            <OffthreadVideo src={staticFile(`r32/v6_${f}.mp4`)} muted playbackRate={1.6} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Sequence>
        </div>
        <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          <g transform={`translate(${portrait ? pad : W * 0.44} ${tl})`}>
            <line x1={0} x2={tlw} y1={0} y2={0} stroke={K.paper} strokeOpacity={0.35} />
            {keysT.map((k, i) => {
              const x = (k / 6.5) * tlw;
              const on = head * 6.5 >= k;
              return (
                <g key={k} transform={`translate(${x} 0)`}>
                  <rect x={-7} y={-7} width={14} height={14} transform="rotate(45)" fill={on ? K.lilac : "none"} stroke={K.lilac} strokeWidth={1.5} />
                  <text y={34} fontFamily={MONO} fontSize={15} fill={K.paper} opacity={0.8} textAnchor="middle">{names[i]}</text>
                </g>
              );
            })}
            <line x1={head * tlw} x2={head * tlw} y1={-26} y2={14} stroke={K.violet} strokeWidth={3} />
            <g transform={`translate(0 ${portrait ? 90 : 80})`}>
              <path d={`M 0 60 C ${tlw * 0.2} 60, ${tlw * 0.15} 0, ${tlw * 0.42} 0`} fill="none" stroke={K.paper} strokeOpacity={0.6} strokeWidth={2} />
              <text x={tlw * 0.46} y={8} fontFamily={MONO} fontSize={15} fill={K.paper} opacity={0.75}>EXPO IN-OUT · 0.6 s</text>
            </g>
          </g>
        </svg>
        {title("Motion", 3.55, 6.7, K.paper)}
      </>
    );
  } else if (lt < 18.5) {
    // FINISH (Blender A) then APPLIED (Blender B): one plate, the edit cuts on the beat
    bg = "#000";
    const applied = lt >= 11.5;
    content = (
      <>
        <AbsoluteFill>
          <Sequence from={Math.round(7 * fps)} layout="none">
            <OffthreadVideo src={staticFile(`series/f8shots_${f}.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Sequence>
        </AbsoluteFill>
        <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0.0) 60%, rgba(0,0,0,0.45) 100%)" }} />
        <div style={{ position: "absolute", left: pad, bottom: portrait ? 220 : 130 }}>
          <Rise t={lt} at={applied ? 11.7 : 7.3} out={applied ? 18.1 : 11.2} size={big * 0.8} color={K.paper}>
            {applied ? "Applied" : "Finish"}
            <span style={{ color: K.lilac }}>.</span>
          </Rise>
          <div style={{ fontFamily: MONO, fontSize: portrait ? 20 : 19, letterSpacing: 2, color: K.paper, marginTop: 10, opacity: expoOut(pr(lt, applied ? 12.2 : 7.8, applied ? 12.7 : 8.3)) * (1 - pr(lt, applied ? 18.0 : 11.1, applied ? 18.3 : 11.4)) }}>
            {applied ? "TGASICON 2026 · STANDEE · BADGE · STAGE CONTENT" : "VIOLET FOIL · BLIND EMBOSS · 400 GSM"}
          </div>
        </div>
      </>
    );
  } else {
    // IN THE ROOM: real printed work from our events, cut out onto the grid
    const m = lt - 18.5;
    const photos = ["reel/photos/p01.jpg", "reel/photos/p15.jpg", "reel/photos/p03.jpg", "reel/photos/p20.jpg"];
    const caps = ["MBSE SUMMIT 2025 · DESK", "OPAI 2025 · REGISTRATION", "ANMPICON 2025 · BACKDROP", "OPAI 2025 · LETTERS"];
    const cols = 2;
    const cw = (W - pad * 2 - 24) / cols;
    const chh = cw * (portrait ? 0.78 : 0.42);
    content = (
      <>
        {photos.map((src, i) => {
          const a = expoOut(pr(m, 0.1 + i * 0.22, 0.7 + i * 0.22));
          const c = i % cols;
          const r = Math.floor(i / cols);
          return (
            <div key={src} style={{ position: "absolute", left: pad + c * (cw + 24), top: (portrait ? H * 0.24 : H * 0.24) + r * (chh + 56) + (1 - a) * 60, opacity: a }}>
              <Img src={staticFile(src)} style={{ width: cw, height: chh, objectFit: "cover", borderRadius: 4 }} />
              <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: 2, color: K.ink, marginTop: 10 }}>{caps[i]}</div>
            </div>
          );
        })}
        {title("In the room", 18.55, 21.7)}
      </>
    );
  }
  return (
    <AbsoluteFill style={{ background: bg }}>
      {content}
      <Hud tg={tg} bg={bg === "#000" ? K.ink : bg} />
    </AbsoluteFill>
  );
};

/** film 8's own ending: the grid stays; construction guides measure the mark as it lands; the dot that has been the
 *  protagonist rolls in along the baseline and becomes the full stop */
const Ending: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const pad = portrait ? 60 : 72;
  const colW = (W - pad * 2) / 12;
  const g = expoInOut(pr(t, 0, 0.9)) * (1 - pr(t, 6.6, 7.6));
  const guide = expoOut(pr(t, 0.6, 1.4)) * (1 - pr(t, 4.2, 5));
  const cy = H / 2 - (portrait ? W * 0.16 : H * 0.12);
  const roll = expoInOut(pr(t, 2.4, 3.6));
  const baseY = H / 2 + (portrait ? W * 0.12 : H * 0.11);
  return (
    <AbsoluteFill style={{ background: K.paper }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: 13 }).map((_, i) => (
          <line key={i} x1={pad + i * colW} x2={pad + i * colW} y1={0} y2={H * g} stroke={K.violet} strokeWidth={1} opacity={0.25} />
        ))}
        <g stroke={K.violet} strokeWidth={1.5} fill="none" opacity={guide}>
          <line x1={W / 2 - W * 0.3} x2={W / 2 + W * 0.3} y1={cy} y2={cy} strokeDasharray="6 6" />
          <line x1={W / 2} x2={W / 2} y1={cy - W * 0.2} y2={cy + W * 0.2} strokeDasharray="6 6" />
          <line x1={pad} x2={W - pad} y1={baseY} y2={baseY} />
          <text x={W / 2 + 14} y={cy - 14} fontFamily={MONO} fontSize={18} fill={K.violet} stroke="none">MARK · 45°</text>
          <text x={pad} y={baseY - 12} fontFamily={MONO} fontSize={18} fill={K.violet} stroke="none">BASELINE · AVENIR NEXT</text>
        </g>
      </svg>
      {roll < 1 && <div style={{ position: "absolute", left: lerp(-60, W / 2, roll) - 18, top: baseY - 36, width: 36, height: 36, borderRadius: 36, background: K.violet, transform: `rotate(${roll * 720}deg)` }} />}
      <Lockup p={pr(t, 1.0, 4.4)} W={W} H={H} tagline="DESIGN & BRANDING" />
    </AbsoluteFill>
  );
};

export const Brand: React.FC<{ muted?: boolean }> = ({ muted }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: K.paper }}>
      <Sequence durationInFrames={Math.round(30 * fps)}>
        <Main />
      </Sequence>
      <Sequence from={Math.round(30 * fps)} durationInFrames={Math.round(22 * fps)}>
        <More />
      </Sequence>
      <Sequence from={Math.round(52 * fps)} durationInFrames={Math.round(7.5 * fps)}>
        <Main startAt={30} gStart={52} />
      </Sequence>
      <Sequence from={Math.round(MAIN * fps)}>
        <Ending />
      </Sequence>
      {!muted && <Audio src={staticFile("series/brand_score.wav")} />}
    </AbsoluteFill>
  );
};
