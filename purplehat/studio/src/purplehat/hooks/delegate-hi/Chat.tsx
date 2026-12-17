/**
 * The phone and its chat, drawn from scratch (no third-party UI assets): a generic green-tinted messenger with
 * bubbles, ticks, timestamps, a typing indicator and five attachment cards for the made-up "Demo Conference 2027".
 * Everything is world space (see world.ts). Colours inside the screen are the chat's own neutral UI colours;
 * the cards' content is set in the PhE palette.
 */
import React from "react";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, clamp01, dropLandAt, keys, lerp, prog, springAt } from "../../../phe/motion";
import QR from "./qr.json";
import {
  ANCHOR, BUBBLE_W, CHAT_TOP, FPS, HEADER_H, HEADER_Y, INPUT_H, KB_H, KB_ROWS, KEY, MEDIA, PHONE, SCREEN, SCREEN_BOTTOM, SEND_R, STAMP_R,
  STATUS_H, T, chatLayout, inputY, kbOpen, kbTop, keyCentre, sendCentre, typingWindow, type Placed,
} from "./world";

export const UI = {
  wall: "#E6EBE0",
  bar: "#F6F7F3",
  hair: "#D9DED6",
  inBubble: "#FFFFFF",
  outBubble: "#D4F2C4",
  text: "#16201A",
  meta: "#6E7A72",
  green: "#1E8A5A",
  kb: "#D2D5DA",
  key: "#FFFFFF",
  keyDark: "#ABB0B9",
  skin: "#B97F58",
  skinDark: "#9E6847",
  nail: "#E5C2A6",
  track: "#E4E8E2",
};

const Txt: React.FC<{ x: number; y: number; size: number; w?: number; fill?: string; anchor?: "start" | "middle" | "end"; ls?: number; caps?: boolean; children: React.ReactNode; op?: number }> = ({
  x, y, size, w = 400, fill = UI.text, anchor = "start", ls = 0, caps, children, op,
}) => (
  <text x={x} y={y} fontFamily={FONT_STACK} fontSize={size} fontWeight={w} fill={fill} textAnchor={anchor} letterSpacing={`${ls}em`} opacity={op} style={{ textTransform: caps ? "uppercase" : undefined }}>
    {children}
  </text>
);

const ticks = (x: number, y: number, read: boolean) => (
  <g transform={`translate(${x} ${y})`} fill="none" stroke={read ? C.violet400 : UI.meta} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round">
    <path d="M0 -6 L5 -1 L14 -12" />
    <path d="M8 -1 L9 -1 L18 -12" />
  </g>
);
const Meta: React.FC<{ x: number; y: number; time?: string; out?: boolean; read?: boolean }> = ({ x, y, time = "10:58", out, read }) => (
  <g>
    <Txt x={out ? x - 26 : x} y={y} size={19} fill={UI.meta} anchor="end">{time}</Txt>
    {out ? ticks(x - 20, y, !!read) : null}
  </g>
);

/** bubble with a small tail at the top corner (generic, drawn here) */
const Bubble: React.FC<{ w: number; h: number; side: "in" | "out"; fill: string }> = ({ w, h, side, fill }) => {
  const r = 22;
  const tail = side === "in" ? `M 0 0 L -12 0 Q -4 8 0 18 Z` : `M ${w} 0 L ${w + 12} 0 Q ${w + 4} 8 ${w} 18 Z`;
  return (
    <g>
      <rect x={0} y={0} width={w} height={h} rx={r} fill={fill} />
      <rect x={side === "in" ? 0 : w - r} y={0} width={r} height={r} fill={fill} />
      <path d={tail} fill={fill} />
    </g>
  );
};

// ------------------------------------------------------------------ cards

/** pops that peak on their beat: the spring starts a couple of frames early */
const popIn = (f: number, at: number) => springAt(f, FPS, at - 4, { damping: 11, mass: 0.7, stiffness: 210 });
const rise = (f: number, at: number, d = 8) => prog(f, at, d, "enter");

const Caption: React.FC<{ y: number; text: string; f: number; at: number }> = ({ y, text, f, at }) => (
  <g>
    <Txt x={24} y={y + 40} size={28} op={rise(f, at + 4, 6)}>{text}</Txt>
    <Meta x={BUBBLE_W - 18} y={y + 80} />
  </g>
);

const BadgeCard: React.FC<{ f: number; at: number; hits: number[] }> = ({ f, at, hits }) => {
  const mh = 340;
  const n = QR.size, q = 212 / n, qx = 360, qy = 92;
  const mods: React.ReactNode[] = [];
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      if (QR.rows[y][x] !== "1") continue;
      const finder = (x < 7 && y < 7) || (x >= n - 7 && y < 7) || (x < 7 && y >= n - 7);
      // pseudo-random build order; finders first
      const h = ((x * 73856093) ^ (y * 19349663)) >>> 0;
      const d = finder ? 0 : 1 + (h % 1000) / 1000 * 10;
      const s = clamp01((f - (at + 2 + d)) / 2.5);
      if (s <= 0) continue;
      const k = EASE.overshoot(s);
      const cx = qx + (x + 0.5) * q, cy = qy + (y + 0.5) * q;
      mods.push(<rect key={x + "_" + y} x={cx - (q * k) / 2} y={cy - (q * k) / 2} width={q * k + 0.4} height={q * k + 0.4} fill={C.ink} />);
    }
  const scan = prog(f, hits[0], 9, "travel");
  const scanOn = f >= hits[0] && f < hits[0] + 12;
  const vf = springAt(f, FPS, hits[0] - 2, "snappy");
  const chip = popIn(f, hits[1]);
  const br = (sx: number, sy: number) => `M ${sx * 22} 0 L 0 0 L 0 ${sy * 22}`;
  const pad = lerp(40, 10, clamp01(vf));
  return (
    <g>
      <rect x={0} y={0} width={MEDIA.w} height={mh} rx={16} fill={C.warm} />
      <path d={`M 0 16 A 16 16 0 0 1 16 0 L ${MEDIA.w - 16} 0 A 16 16 0 0 1 ${MEDIA.w} 16 L ${MEDIA.w} 64 L 0 64 Z`} fill={C.violet} />
      <Txt x={26} y={42} size={19} w={500} fill={C.warm} ls={0.18} caps>Demo Conference 2027</Txt>
      <Txt x={MEDIA.w - 26} y={42} size={19} w={500} fill={C.violet200} ls={0.18} caps anchor="end">Delegate</Txt>
      <Txt x={26} y={140} size={46} w={500} fill={C.ink} ls={-0.02}>Aarav Mehta</Txt>
      <Txt x={26} y={180} size={25} fill={UI.meta}>Northwind Labs</Txt>
      <line x1={26} x2={320} y1={210} y2={210} stroke={C.sand} strokeWidth={2} />
      <Txt x={26} y={250} size={24} w={500} fill={C.ink}>12–13 Mar 2027</Txt>
      <Txt x={26} y={284} size={22} fill={UI.meta}>Gate 2 · All access</Txt>
      <Txt x={26} y={318} size={17} w={500} fill={C.violet400} ls={0.16} caps>ID DC27-0412</Txt>
      <rect x={qx - 8} y={qy - 8} width={212 + 16} height={212 + 16} rx={8} fill={C.white} />
      {mods}
      {/* viewfinder brackets + scan line */}
      {f >= hits[0] - 2 ? (
        <g stroke={C.violet} strokeWidth={5} strokeLinecap="round" fill="none">
          <path transform={`translate(${qx - pad} ${qy - pad})`} d={br(1, 1)} />
          <path transform={`translate(${qx + 212 + pad} ${qy - pad})`} d={br(-1, 1)} />
          <path transform={`translate(${qx - pad} ${qy + 212 + pad})`} d={br(1, -1)} />
          <path transform={`translate(${qx + 212 + pad} ${qy + 212 + pad})`} d={br(-1, -1)} />
        </g>
      ) : null}
      {scanOn ? <rect x={qx - 14} y={qy - 6 + scan * 224} width={240} height={5} rx={2.5} fill={C.violet} /> : null}
      {chip > 0.01 ? (
        <g transform={`translate(${qx + 106} ${qy + 106}) scale(${chip})`}>
          <rect x={-104} y={-30} width={208} height={60} rx={30} fill={C.violet} />
          <path d="M -72 0 L -62 10 L -44 -10" stroke={C.warm} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          <Txt x={-32} y={9} size={24} w={500} fill={C.warm}>Checked in</Txt>
        </g>
      ) : null}
    </g>
  );
};

/** polyline cut at fraction u of its length */
function partial(pts: Array<[number, number]>, u: number) {
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  let left = u * seg.reduce((a, b) => a + b, 0);
  let d = `M ${pts[0][0]} ${pts[0][1]}`;
  for (let i = 0; i < seg.length && left > 0; i++) {
    const t = Math.min(1, left / seg[i]);
    d += ` L ${lerp(pts[i][0], pts[i + 1][0], t)} ${lerp(pts[i][1], pts[i + 1][1], t)}`;
    left -= seg[i];
  }
  return d;
}
const draw = (f: number, a: number, d: number) => EASE.pen(clamp01((f - a) / d));

const MapCard: React.FC<{ f: number; at: number; hits: number[] }> = ({ f, at, hits }) => {
  const mh = 420;
  const wall = { stroke: C.ink, strokeWidth: 5, fill: "none", strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  const d1 = draw(f, at, 7), d2 = draw(f, at + 2, 7);
  const dash = (p: number) => ({ pathLength: 1, strokeDasharray: "1 1", strokeDashoffset: 1 - p });
  const rooms: Array<[string, number, number, number, number]> = [
    ["Hall A", 20, 20, 250, 200],
    ["Hall B", 370, 20, 600, 200],
    ["Room 204", 20, 260, 210, 400],
    ["Entry", 210, 260, 390, 400],
    ["Café", 390, 260, 600, 400],
  ];
  const hb = prog(f, hits[1] + 7, 6, "enter");
  const pin = { x: ANCHOR.mapPin.x - MEDIA.x, y: ANCHOR.mapPin.y - MEDIA.y };
  const xf = dropLandAt(f, hits[0], FPS, { fromPx: 260, unit: 1 });
  const pinOn = f >= hits[0] - 8;
  const ring = clamp01((f - hits[0]) / 14);
  const routePts: Array<[number, number]> = [[pin.x, pin.y - 34], [pin.x, 230], [485, 230], [485, 210]];
  const rp = draw(f, hits[1], 9);
  const lab = popIn(f, hits[0] + 3);
  const chipB = popIn(f, hits[1] + 9);
  return (
    <g>
      <rect x={0} y={0} width={MEDIA.w} height={mh} rx={16} fill="#FBFAF7" />
      {rooms.map(([name, x0, y0, x1, y1], i) => (
        <g key={name}>
          {name === "Hall B" ? <rect x={x0 + 3} y={y0 + 3} width={x1 - x0 - 6} height={(y1 - y0 - 6) * hb} fill={C.violet100} /> : null}
          <Txt x={(x0 + x1) / 2} y={y0 > 200 ? y0 + 46 : (y0 + y1) / 2 + 9} size={name.length > 6 ? 22 : 25} w={500} anchor="middle" fill={name === "Hall B" && hb > 0.5 ? C.violet : UI.meta} op={rise(f, at + 4 + i, 5)}>
            {name}
          </Txt>
        </g>
      ))}
      {/* walls draw along their centre lines; door gaps left open */}
      <path d="M 20 20 L 600 20 L 600 400 L 330 400 M 270 400 L 20 400 L 20 20" {...wall} {...dash(d1)} />
      <path d="M 20 200 L 110 200 M 170 200 L 250 200 L 250 20 M 370 20 L 370 200 L 455 200 M 515 200 L 600 200" {...wall} {...dash(d2)} />
      <path d="M 20 260 L 80 260 M 140 260 L 210 260 L 210 400 M 210 330 L 210 400 M 390 400 L 390 260 L 450 260 M 510 260 L 600 260 M 270 260 L 330 260 M 210 260 L 230 260 M 370 260 L 390 260" {...wall} {...dash(d2)} />
      {/* route: a dotted line that runs out from the pin to Hall B's door */}
      {rp > 0 ? <path d={partial(routePts, rp)} fill="none" stroke={C.violet} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" strokeDasharray="0.1 15" /> : null}
      {f >= hits[1] + 8 ? <circle cx={485} cy={206} r={9 * popIn(f, hits[1] + 8)} fill={C.violet} /> : null}
      {/* you are here */}
      {pinOn ? (
        <g>
          {ring > 0 && ring < 1 ? <circle cx={pin.x} cy={pin.y} r={16 + 44 * EASE.arrive(ring)} fill="none" stroke={C.violet} strokeWidth={4 * (1 - ring)} /> : null}
          <g transform={`translate(${pin.x + xf.x} ${pin.y + 16 + xf.y}) scale(${xf.sx} ${xf.sy})`}>
            <circle cx={0} cy={-16} r={16} fill={C.violet} stroke={C.white} strokeWidth={5} />
          </g>
        </g>
      ) : null}
      {lab > 0.01 ? (
        <g transform={`translate(${pin.x + 30} ${pin.y}) scale(${lab})`}>
          <rect x={0} y={-24} width={170} height={46} rx={23} fill={C.ink} />
          <Txt x={85} y={7} size={21} w={500} fill={C.warm} anchor="middle">You are here</Txt>
        </g>
      ) : null}
      {chipB > 0.01 ? (
        <g transform={`translate(485 ${110 + 46}) scale(${chipB})`}>
          <rect x={-86} y={-22} width={172} height={44} rx={22} fill={C.violet} />
          <Txt x={0} y={7} size={20} w={500} fill={C.warm} anchor="middle">11:00 · 2 min</Txt>
        </g>
      ) : null}
    </g>
  );
};

const SessionsCard: React.FC<{ f: number; at: number; hits: number[] }> = ({ f, at, hits }) => {
  const mh = 430;
  const rows: Array<[string, string, string]> = [
    ["09:30", "Opening keynote", "Hall A"],
    ["11:00", "Design for crowds", "Hall B"],
    ["13:30", "Lunch + expo", "Café"],
    ["15:00", "Closing panel", "Hall A"],
  ];
  const live = popIn(f, hits[0]);
  const hl = prog(f, hits[0] - 3, 6, "enter");
  // capsule toggle (the brand's people + places switch) on the last row
  const ta = prog(f, hits[1] - 6, 3, EASE.anticipate);
  const on = prog(f, hits[1] - 3, 6, EASE.overshoot);
  const tx = 470, ty = 70 + 3 * 90 + 45;
  return (
    <g>
      <rect x={0} y={0} width={MEDIA.w} height={mh} rx={16} fill={C.white} />
      <Txt x={24} y={46} size={19} w={500} fill={C.violet400} ls={0.16} caps>Wed 12 Mar · Day 1</Txt>
      <Txt x={MEDIA.w - 24} y={46} size={19} fill={UI.meta} anchor="end">4 sessions</Txt>
      {hl > 0 ? <rect x={8} y={70 + 90 + 4} width={(MEDIA.w - 16) * hl} height={82} rx={12} fill={C.violet100} /> : null}
      {rows.map(([t, title, room], i) => {
        const y0 = 70 + i * 90;
        const p = rise(f, at + 1 + i * 1.5, 5);
        const dy = (1 - p) * 30;
        const past = i === 0;
        return (
          <g key={i} transform={`translate(0 ${dy})`} opacity={p}>
            <line x1={24} x2={MEDIA.w - 24} y1={y0} y2={y0} stroke={UI.track} strokeWidth={2} />
            <Txt x={24} y={y0 + 40} size={27} w={600} fill={past ? UI.meta : C.ink}>{t}</Txt>
            <Txt x={124} y={y0 + 40} size={27} w={500} fill={past ? UI.meta : C.ink}>{title}</Txt>
            <Txt x={124} y={y0 + 72} size={21} fill={UI.meta}>{room}</Txt>
          </g>
        );
      })}
      {live > 0.01 ? (
        <g transform={`translate(${MEDIA.w - 90} ${70 + 90 + 45}) scale(${live})`}>
          <rect x={-66} y={-22} width={132} height={44} rx={22} fill={C.violet} />
          <circle cx={-40} cy={0} r={6 + 1.5 * Math.sin(f * 0.5)} fill={C.warm} />
          <Txt x={6} y={7} size={20} w={600} fill={C.warm} anchor="middle" ls={0.12} caps>Live</Txt>
        </g>
      ) : null}
      {/* toggle */}
      <g transform={`translate(${tx} ${ty})`} opacity={rise(f, at + 9, 6)}>
        <Txt x={-16} y={7} size={20} w={500} fill={on > 0.5 ? C.violet : UI.meta} anchor="end">{on > 0.5 ? "Reminder on" : "Remind me"}</Txt>
        <rect x={0} y={-22} width={84} height={44} rx={22} fill={on > 0.5 ? C.violet : C.white} stroke={on > 0.5 ? C.violet : UI.meta} strokeWidth={3} />
        <circle cx={22 + 40 * clamp01(on) - 4 * ta} cy={0} r={15 * (1 + 0.18 * Math.sin(Math.PI * clamp01(on)))} fill={on > 0.5 ? C.warm : UI.meta} />
      </g>
    </g>
  );
};

const POLL_OPTS = ["AI at live events", "Sustainable venues", "Hybrid stages"];
/** vote counts per option at each vote frame (timeline.pollVotes): "Sustainable venues" overtakes on the beat (frame 180) */
const POLL_KEYS = [
  [41, 60, 82, 104, 120, 140, 160, 172, 186, 200, 212],
  [18, 30, 52, 90, 141, 190, 240, 280, 321, 360, 387],
  [27, 40, 55, 70, 82, 95, 108, 118, 128, 140, 149],
];
function pollCounts(f: number): number[] {
  return POLL_KEYS.map((ks) => {
    let v = ks[0];
    T.pollVotes.forEach((vf, i) => {
      v += (ks[i + 1] - ks[i]) * EASE.arrive(clamp01((f - (vf - 2)) / 3));
    });
    return Math.round(v);
  });
}
const PollCard: React.FC<{ f: number; at: number; hits: number[] }> = ({ f, at, hits }) => {
  const c = pollCounts(f);
  const tot = c.reduce((a, b) => a + b, 0);
  const lead = c.indexOf(Math.max(...c));
  const mine = prog(f, hits[1] - 3, 5, EASE.overshoot);
  return (
    <g>
      <Txt x={24} y={46} size={19} w={500} fill={C.violet400} ls={0.16} caps>Live poll · Hall B</Txt>
      <Txt x={24} y={96} size={33} w={500} fill={UI.text}>What should we cover next?</Txt>
      <Txt x={24} y={130} size={20} fill={UI.meta}>Select one · {tot} votes</Txt>
      {POLL_OPTS.map((o, i) => {
        const y0 = 176 + i * 86;
        const p = rise(f, at + 1 + i * 1.5, 5);
        const w = (556 * c[i]) / Math.max(1, tot);
        const isLead = i === lead;
        return (
          <g key={i} opacity={p} transform={`translate(0 ${(1 - p) * 24})`}>
            <circle cx={40} cy={y0} r={15} fill={i === 1 && mine > 0 ? C.violet : "none"} stroke={i === 1 && mine > 0 ? C.violet : UI.meta} strokeWidth={3} />
            {i === 1 && mine > 0 ? <path d={`M ${32} ${y0} l 6 6 l 11 -12`} transform={`translate(${40} ${y0}) scale(${mine}) translate(${-40} ${-y0})`} stroke={C.white} strokeWidth={3.5} fill="none" strokeLinecap="round" strokeLinejoin="round" /> : null}
            <Txt x={70} y={y0 + 9} size={27} w={isLead ? 600 : 400}>{o}</Txt>
            <Txt x={BUBBLE_W - 24} y={y0 + 9} size={25} w={600} fill={isLead ? C.violet : UI.meta} anchor="end">{c[i]}</Txt>
            <rect x={58} y={y0 + 30} width={556} height={12} rx={6} fill={UI.track} />
            <rect x={58} y={y0 + 30} width={Math.max(12, w)} height={12} rx={6} fill={isLead ? C.violet : C.violet200} />
          </g>
        );
      })}
      <line x1={0} x2={BUBBLE_W} y1={418} y2={418} stroke={UI.track} strokeWidth={2} />
      <Txt x={BUBBLE_W / 2} y={454} size={25} w={500} fill={C.violet} anchor="middle">View votes</Txt>
      <Meta x={BUBBLE_W - 18} y={454} />
    </g>
  );
};

/** the certificate's stamp, as the hero dot: returns stamp centre in card-local coords plus its pose */
export function stampPose(f: number) {
  const s = T.stamp;
  if (f < s - 4) return null;
  // falls from the camera (big) and slams flat on the beat, squash, settle
  const fall = clamp01((f - (s - 4)) / 4);
  const k = f < s ? lerp(2.8, 1, EASE.drop(fall)) : 1;
  const d = f - s;
  const sq = d >= 0 && d < 6 ? 0.22 * Math.sin((Math.PI * d) / 6) * Math.exp(-d / 4) : 0;
  return { k, sx: k * (1 + sq), sy: k * (1 - sq * 0.8), o: 1 };
}
export const Stamp: React.FC<{ x: number; y: number; f: number; detail?: number }> = ({ x, y, f, detail = 1 }) => {
  const p = stampPose(f);
  if (!p) return null;
  return (
    <g transform={`translate(${x} ${y}) scale(${p.sx} ${p.sy})`}>
      <circle cx={0} cy={0} r={STAMP_R} fill={C.blue} />
      {detail > 0.01 ? (
        <g transform={`scale(${detail})`}>
          <circle cx={0} cy={0} r={STAMP_R - 9} fill="none" stroke={C.white} strokeWidth={2.5} />
          <path d="M -17 1 L -5 13 L 18 -12" stroke={C.white} strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      ) : null}
    </g>
  );
};

const CertCard: React.FC<{ f: number; at: number; hits: number[]; hideStamp?: boolean }> = ({ f, at, hideStamp }) => {
  const mh = 470;
  const st = { x: ANCHOR.certStamp.x - MEDIA.x, y: ANCHOR.certStamp.y - MEDIA.y };
  const ink = f >= T.stamp ? clamp01((f - T.stamp) / 10) : 0;
  const jolt = f >= T.stamp && f < T.stamp + 6 ? 3 * Math.sin((f - T.stamp) * 2.4) * Math.exp(-(f - T.stamp) / 2) : 0;
  return (
    <g>
      <rect x={0} y={0} width={MEDIA.w} height={mh} rx={16} fill="#ECEAE4" />
      <g transform={`translate(0 ${jolt})`}>
        <rect x={40} y={22} width={540} height={330} fill={C.white} />
        <rect x={52} y={34} width={516} height={306} fill="none" stroke={C.violet} strokeWidth={2.5} />
        <Txt x={310} y={92} size={17} w={500} fill={C.violet} ls={0.24} caps anchor="middle">Certificate of attendance</Txt>
        <Txt x={310} y={162} size={44} w={500} fill={C.ink} anchor="middle" ls={-0.02}>Aarav Mehta</Txt>
        <Txt x={310} y={202} size={20} fill={UI.meta} anchor="middle">attended Demo Conference 2027</Txt>
        <Txt x={310} y={232} size={17} fill={UI.meta} anchor="middle">12–13 March 2027</Txt>
        <line x1={96} x2={262} y1={300} y2={300} stroke={C.ink} strokeWidth={1.5} />
        <path d="M 104 292 q 14 -26 26 -4 t 24 -2 q 10 -16 22 0 t 30 -6" fill="none" stroke={C.ink} strokeWidth={2.2} strokeLinecap="round" />
        <Txt x={96} y={322} size={14} fill={UI.meta}>Programme chair</Txt>
        {ink > 0 && ink < 1 ? <circle cx={st.x} cy={st.y} r={STAMP_R + 10 + 50 * EASE.arrive(ink)} fill="none" stroke={C.violet} strokeWidth={5 * (1 - ink)} /> : null}
        {hideStamp ? null : <Stamp x={st.x} y={st.y} f={f} />}
      </g>
      <rect x={20} y={378} width={56} height={68} rx={10} fill={C.ink} />
      <Txt x={48} y={420} size={16} w={700} fill={C.warm} anchor="middle">PDF</Txt>
      <Txt x={94} y={406} size={25} w={500} fill={UI.text}>Certificate_Aarav_Mehta.pdf</Txt>
      <Txt x={94} y={438} size={20} fill={UI.meta}>1 page · 214 kB</Txt>
    </g>
  );
};

const CARD_UI: Record<string, { comp: React.FC<{ f: number; at: number; hits: number[]; hideStamp?: boolean }>; caption?: string; mh: number }> = {
  badge: { comp: BadgeCard, caption: "Your badge is ready, Aarav.", mh: 340 },
  map: { comp: MapCard, caption: "Hall B is a 2 min walk from you.", mh: 420 },
  sessions: { comp: SessionsCard, caption: "Here's your day.", mh: 430 },
  poll: { comp: PollCard, mh: 0 },
  cert: { comp: CertCard, caption: "Thanks for coming. Your certificate:", mh: 470 },
};

const MsgView: React.FC<{ m: Placed; f: number; hideHi?: boolean; hideStamp?: boolean }> = ({ m, f, hideHi, hideStamp }) => {
  if (m.id === "today") {
    return (
      <g transform={`translate(${m.x} ${m.y})`}>
        <rect x={0} y={0} width={m.w} height={m.h} rx={12} fill={UI.bar} />
        <Txt x={m.w / 2} y={30} size={20} w={500} fill={UI.meta} anchor="middle">Today</Txt>
      </g>
    );
  }
  if (m.id === "hi") {
    if (hideHi) return null;
    return (
      <g transform={`translate(${m.x} ${m.y})`}>
        <Bubble w={m.w} h={m.h} side="out" fill={UI.outBubble} />
        <Txt x={22} y={50} size={32}>hi</Txt>
        <Meta x={m.w - 14} y={58} out read={f >= T.typing[0]} />
      </g>
    );
  }
  const c = T.cards.find((x) => x.id === m.id)!;
  const ui = CARD_UI[m.id];
  const s = popIn(f, m.at + 4);
  const sx = 0.5 + 0.5 * s, sy = 0.35 + 0.65 * s;
  const Comp = ui.comp;
  return (
    <g transform={`translate(${m.x} ${m.y + m.h}) scale(${sx} ${sy}) translate(0 ${-m.h})`}>
      <Bubble w={m.w} h={m.h} side="in" fill={UI.inBubble} />
      {m.id === "poll" ? (
        <Comp f={f} at={m.at} hits={c.hits} />
      ) : (
        <>
          <g transform={`translate(${MEDIA.x} ${MEDIA.y})`}>
            <Comp f={f} at={m.at} hits={c.hits} hideStamp={hideStamp} />
          </g>
          <Caption y={MEDIA.y + ui.mh} text={ui.caption!} f={f} at={m.at} />
        </>
      )}
    </g>
  );
};

const TypingBubble: React.FC<{ f: number; y: number; k: number }> = ({ f, y, k }) => {
  const [a, b] = typingWindow(k);
  if (f < a || f >= b) return null;
  const s = springAt(f, FPS, a, "snappy");
  return (
    <g transform={`translate(${SCREEN.x + 22} ${y + 66}) scale(${s}) translate(0 -66)`}>
      <Bubble w={112} h={66} side="in" fill={UI.inBubble} />
      {[0, 1, 2].map((i) => (
        <circle key={i} cx={34 + i * 22} cy={33 - 7 * Math.max(0, Math.sin(((f - a) * 0.55 - i * 0.9)))} r={7} fill={UI.meta} />
      ))}
    </g>
  );
};

// ------------------------------------------------------------------ phone furniture

const StatusBar: React.FC = () => (
  <g>
    <Txt x={SCREEN.x + 70} y={SCREEN.y + 50} size={27} w={600} fill={UI.text}>10:58</Txt>
    <rect x={SCREEN.x + SCREEN.w / 2 - 96} y={SCREEN.y + 16} width={192} height={52} rx={26} fill="#0B0A10" />
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={SCREEN.x + SCREEN.w - 168 + i * 10} y={SCREEN.y + 46 - 6 - i * 4} width={7} height={8 + i * 4} rx={1.5} fill={UI.text} />
    ))}
    <rect x={SCREEN.x + SCREEN.w - 112} y={SCREEN.y + 28} width={46} height={22} rx={6} fill="none" stroke={UI.text} strokeWidth={2} opacity={0.5} />
    <rect x={SCREEN.x + SCREEN.w - 109} y={SCREEN.y + 31} width={34} height={16} rx={3.5} fill={UI.text} />
    <rect x={SCREEN.x + SCREEN.w - 63} y={SCREEN.y + 35} width={3} height={8} rx={1.5} fill={UI.text} opacity={0.5} />
  </g>
);

const Header: React.FC<{ f: number }> = ({ f }) => {
  const typing = T.typing.some((a, k) => f >= a && f < T.cards[k].at);
  const y = HEADER_Y, mid = y + HEADER_H / 2;
  return (
    <g>
      <rect x={SCREEN.x} y={y} width={SCREEN.w} height={HEADER_H} fill={UI.bar} />
      <line x1={SCREEN.x} x2={SCREEN.x + SCREEN.w} y1={y + HEADER_H} y2={y + HEADER_H} stroke={UI.hair} strokeWidth={2} />
      <path d={`M ${SCREEN.x + 44} ${mid - 16} l -16 16 l 16 16`} stroke={UI.green} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={SCREEN.x + 100} cy={mid} r={34} fill={C.violet} />
      <Txt x={SCREEN.x + 100} y={mid + 9} size={24} w={600} fill={C.warm} anchor="middle">DC</Txt>
      <Txt x={SCREEN.x + 150} y={mid - 6} size={29} w={600} fill={UI.text}>Demo Conference 2027</Txt>
      <Txt x={SCREEN.x + 150} y={mid + 26} size={21} fill={typing ? UI.green : UI.meta}>{typing ? "typing…" : "online"}</Txt>
      {[0, 1, 2].map((i) => (
        <circle key={i} cx={SCREEN.x + SCREEN.w - 38} cy={mid - 14 + i * 14} r={3.6} fill={UI.text} />
      ))}
    </g>
  );
};

const Keyboard: React.FC<{ f: number; pressed: string | null }> = ({ f, pressed }) => {
  const open = kbOpen(f);
  if (open <= 0.001) return null;
  const top = kbTop(f);
  const dy = top - (SCREEN_BOTTOM - KB_H);
  const keysEl: React.ReactNode[] = [];
  let balloon: React.ReactNode = null;
  KB_ROWS.forEach((row) =>
    [...row].forEach((ch) => {
      const k = keyCentre(ch);
      const down = pressed === ch;
      keysEl.push(
        <g key={ch}>
          <rect x={k.x - KEY.w / 2} y={k.y - KEY.h / 2 + dy} width={KEY.w} height={KEY.h} rx={10} fill={down ? UI.keyDark : UI.key} />
          <Txt x={k.x} y={k.y + 12 + dy} size={36} anchor="middle" fill={UI.text}>{ch}</Txt>
        </g>,
      );
      if (down) {
        const bw = KEY.w * 1.6, bh = 150;
        balloon = (
          <g key="balloon">
            <path
              d={`M ${k.x - bw / 2} ${k.y - KEY.h / 2 - bh + dy + 16} a 16 16 0 0 1 16 -16 h ${bw - 32} a 16 16 0 0 1 16 16 v ${bh - 40} q 0 18 -${(bw - KEY.w) / 2} 30 v ${KEY.h / 2 + 10} h -${KEY.w} v -${KEY.h / 2 + 10} q -${(bw - KEY.w) / 2} -12 -${(bw - KEY.w) / 2} -30 Z`}
              fill={UI.key}
              stroke={UI.keyDark}
              strokeWidth={1.5}
            />
            <Txt x={k.x} y={k.y - KEY.h / 2 - 58 + dy} size={76} anchor="middle" fill={UI.text}>{ch}</Txt>
          </g>
        );
      }
    }),
  );
  const r3 = keyCentre("z").y + dy, r4 = r3 + KEY.pitch;
  const lx = SCREEN.x + 8, rx = SCREEN.x + SCREEN.w - 8;
  return (
    <g>
      <rect x={SCREEN.x} y={top} width={SCREEN.w} height={KB_H + 40} fill={UI.kb} />
      {keysEl}
      <rect x={lx} y={r3 - KEY.h / 2} width={96} height={KEY.h} rx={10} fill={UI.keyDark} />
      <path d={`M ${lx + 48} ${r3 - 20} l 20 20 h -10 v 16 h -20 v -16 h -10 Z`} fill={UI.text} />
      <rect x={rx - 96} y={r3 - KEY.h / 2} width={96} height={KEY.h} rx={10} fill={UI.keyDark} />
      <path d={`M ${rx - 68} ${r3} l 14 -16 h 34 v 32 h -34 Z`} fill="none" stroke={UI.text} strokeWidth={3} strokeLinejoin="round" />
      <rect x={lx} y={r4 - KEY.h / 2} width={160} height={KEY.h} rx={10} fill={UI.keyDark} />
      <Txt x={lx + 80} y={r4 + 10} size={28} anchor="middle">123</Txt>
      <rect x={lx + 172} y={r4 - KEY.h / 2} width={SCREEN.w - 16 - 172 - 172} height={KEY.h} rx={10} fill={UI.key} />
      <Txt x={SCREEN.x + SCREEN.w / 2} y={r4 + 10} size={28} anchor="middle">space</Txt>
      <rect x={rx - 160} y={r4 - KEY.h / 2} width={160} height={KEY.h} rx={10} fill={UI.keyDark} />
      <Txt x={rx - 80} y={r4 + 10} size={28} anchor="middle">return</Txt>
      {balloon}
    </g>
  );
};

const InputBar: React.FC<{ f: number; typed: string; caret: boolean; sendPress: number }> = ({ f, typed, caret, sendPress }) => {
  const y = inputY(f);
  const s = sendCentre(f);
  const hasText = typed.length > 0;
  const fx = SCREEN.x + 76, fw = SCREEN.w - 76 - 20 - SEND_R * 2 - 14;
  const sq = sendPress; // 0..1 press depth
  return (
    <g>
      <rect x={SCREEN.x} y={y} width={SCREEN.w} height={INPUT_H + 60} fill={UI.bar} />
      <line x1={SCREEN.x} x2={SCREEN.x + SCREEN.w} y1={y} y2={y} stroke={UI.hair} strokeWidth={2} />
      <path d={`M ${SCREEN.x + 38} ${y + INPUT_H / 2 - 6 - 16} v 32 M ${SCREEN.x + 22} ${y + INPUT_H / 2 - 6} h 32`} stroke={UI.meta} strokeWidth={4} strokeLinecap="round" />
      <rect x={fx} y={y + 20} width={fw} height={68} rx={34} fill={UI.inBubble} stroke={UI.hair} strokeWidth={2} />
      {hasText ? (
        <g>
          <Txt x={fx + 28} y={y + 66} size={32}>{typed}</Txt>
          {caret ? <rect x={fx + 28 + typed.length * 17 + 4} y={y + 36} width={3} height={38} fill={UI.green} /> : null}
        </g>
      ) : (
        <Txt x={fx + 28} y={y + 65} size={29} fill={UI.meta}>Message</Txt>
      )}
      {f >= T.hook.send && f < T.hook.send + 10 ? (
        <circle cx={s.x} cy={s.y} r={SEND_R + 6 + 60 * EASE.arrive((f - T.hook.send) / 10)} fill="none" stroke={C.blue} strokeWidth={6 * (1 - (f - T.hook.send) / 10)} />
      ) : null}
      <g transform={`translate(${s.x} ${s.y}) scale(${1 - 0.16 * sq} ${1 - 0.22 * sq})`}>
        <circle cx={0} cy={0} r={SEND_R} fill={hasText ? C.blue : UI.green} />
        {hasText ? (
          <path d="M -13 0 H 14 M 3 -12 L 15 0 L 3 12" stroke={C.white} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        ) : (
          <g fill="none" stroke={C.white} strokeWidth={4} strokeLinecap="round">
            <rect x={-7} y={-17} width={14} height={23} rx={7} fill={C.white} stroke="none" />
            <path d="M -12 -2 a 12 12 0 0 0 24 0 M 0 10 v 7" />
          </g>
        )}
      </g>
    </g>
  );
};

/** flat illustrated thumb, pad at (x, y), coming in from the lower right */
export const Thumb: React.FC<{ x: number; y: number; lift: number; ang?: number }> = ({ x, y, lift, ang = -32 }) => {
  const k = 1 + 0.06 * lift;
  return (
    <g transform={`translate(${x + 26 * lift} ${y + 30 * lift}) rotate(${ang}) scale(${k}) translate(0 70)`}>
      <path d="M -74 -10 C -74 -78 -40 -112 0 -112 C 40 -112 74 -78 74 -10 L 92 640 L -92 640 Z" fill={UI.skin} />
      <path d="M -50 -34 C -50 -78 -28 -96 0 -96 C 28 -96 50 -78 50 -34 L 48 56 C 30 66 -30 66 -48 56 Z" fill={UI.nail} />
      <path d="M -46 60 C -20 70 20 70 46 60" fill="none" stroke={UI.skinDark} strokeWidth={5} strokeLinecap="round" />
      <path d="M -60 210 C -30 222 30 222 60 210" fill="none" stroke={UI.skinDark} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

/** the whole phone in world space */
export const Phone: React.FC<{
  f: number;
  typed: string;
  caret: boolean;
  pressed: string | null;
  sendPress: number;
  hideHi?: boolean;
  hideStamp?: boolean;
  scrollBlurId?: string | null;
  sid: string;
}> = ({ f, typed, caret, pressed, sendPress, hideHi, hideStamp, scrollBlurId, sid }) => {
  const list = chatLayout(f);
  const iy = inputY(f);
  let typingY: number | null = null;
  T.cards.forEach((_, k) => {
    const [a, b] = typingWindow(k);
    if (f >= a && f < b) typingY = iy - 18 - 66;
  });
  return (
    <g>
      <defs>
        <clipPath id={`${sid}-screen`}>
          <rect x={SCREEN.x} y={SCREEN.y} width={SCREEN.w} height={SCREEN.h} rx={SCREEN.r} />
        </clipPath>
        <clipPath id={`${sid}-chat`}>
          <rect x={SCREEN.x} y={CHAT_TOP} width={SCREEN.w} height={Math.max(0, iy - CHAT_TOP)} />
        </clipPath>
      </defs>
      <rect x={PHONE.x} y={PHONE.y} width={PHONE.w} height={PHONE.h} rx={PHONE.r} fill={C.ink} />
      <rect x={PHONE.x - 6} y={PHONE.y + 300} width={6} height={110} rx={3} fill={C.ink} />
      <rect x={PHONE.x + PHONE.w} y={PHONE.y + 360} width={6} height={170} rx={3} fill={C.ink} />
      <g clipPath={`url(#${sid}-screen)`}>
        <rect x={SCREEN.x} y={SCREEN.y} width={SCREEN.w} height={SCREEN.h} fill={UI.wall} />
        <g clipPath={`url(#${sid}-chat)`}>
          <g filter={scrollBlurId ? `url(#${scrollBlurId})` : undefined}>
            {list.map((m) => (
              <MsgView key={m.id} m={m} f={f} hideHi={hideHi} hideStamp={hideStamp} />
            ))}
          </g>
          {typingY !== null ? <TypingBubble f={f} y={typingY} k={T.cards.findIndex((_, k) => f >= typingWindow(k)[0] && f < typingWindow(k)[1])} /> : null}
        </g>
        <rect x={SCREEN.x} y={SCREEN.y} width={SCREEN.w} height={STATUS_H} fill={UI.bar} />
        <StatusBar />
        <Header f={f} />
        <InputBar f={f} typed={typed} caret={caret} sendPress={sendPress} />
        <Keyboard f={f} pressed={pressed} />
        <rect x={SCREEN.x + SCREEN.w / 2 - 110} y={SCREEN_BOTTOM - 22} width={220} height={8} rx={4} fill={UI.text} />
      </g>
    </g>
  );
};

export { keys, lerp };
