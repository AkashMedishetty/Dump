import React, { useMemo } from "react";
import { F } from "./fonts";
import { NUM, glyphBounds } from "./glyph";
import { BEAT, C, H, W, cl, inCubic, inExpo, kick, lerp, mix, outBack, outCubic, outExpo, pr, spring } from "./theme";

const CMD = "doors.open()";

/** T–1 · websites, apps & software: the dot drops, squashes, stretches into a 1 — and the 1 becomes a terminal cursor. */
export const S1: React.FC<{ t: number }> = ({ t }) => {
  const b = useMemo(() => glyphBounds("1"), []);
  const stemW = 176;
  const stemX = b.x1 - stemW / 2 - 6;
  const base = b.y1;
  const H1 = b.y1 - b.y0;
  const impact = BEAT; // lands on beat 2
  // fall
  const fallP = pr(t, 0.1, impact);
  const r = 36;
  const fy = lerp(220, base - r, inCubic(fallP));
  // squash / stretch
  const sq = kick(t, impact, 18);
  const grow = spring(t - impact - 0.06, 1.9, 0.45);
  const hgt = t < impact + 0.06 ? 0 : lerp(r * 2, H1, cl(grow, 0, 1.15));
  const wid = lerp(r * 2, stemW, outCubic(pr(t, impact + 0.04, impact + 0.3)));
  const flag = outBack(pr(t, 0.82, 1.08), 2.2);
  // the 1 widens into the dark screen
  const open = inCubic(pr(t, 1.22, 1.46));
  const screenCol = mix(C.purple, C.ink, pr(t, 1.2, 1.4));
  const left = lerp(stemX - wid / 2, 0, open);
  const right = lerp(stemX + wid / 2, W, open);
  const top = lerp(base - hgt, 0, open);
  const bottom = lerp(base, H, open);
  // terminal typing: 3 characters per sixteenth from 1.42
  const typed = Math.max(0, Math.min(CMD.length, Math.floor((t - 1.42) / (BEAT / 4)) * 3));
  const blink = Math.floor(t / (BEAT / 2)) % 2 === 0;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <rect width={W} height={H} fill={C.cream} />
      {/* baseline */}
      <line x1={120} y1={base} x2={960} y2={base} stroke={C.ink} strokeOpacity={0.18 * (1 - open)} strokeWidth={3} />
      {t < impact + 0.06 ? (
        <ellipse
          cx={stemX}
          cy={t < impact ? fy : base - r * 0.45}
          rx={r * (t < impact ? lerp(1, 0.86, fallP) : 1.75)}
          ry={r * (t < impact ? lerp(1, 1.25, fallP) : 0.45)}
          fill={C.purple}
        />
      ) : (
        <>
          {/* the flag of the 1 */}
          {flag > 0 && open < 1 && (
            <g transform={`translate(${stemX - wid / 2 + 4} ${base - hgt + 2}) rotate(${lerp(-80, 0, cl(flag, 0, 1.2))})`} opacity={1 - open}>
              <path d={`M0 0 L0 ${118} L${-150} ${190} L${-150} ${84} Z`} fill={C.purple} />
            </g>
          )}
          <rect
            x={left}
            y={top}
            width={right - left}
            height={bottom - top}
            rx={lerp(Math.min(wid / 2, 38), 0, open)}
            fill={screenCol}
            transform={`translate(${stemX} ${base}) scale(${1 + 0.35 * sq} ${1 - 0.3 * sq}) translate(${-stemX} ${-base})`}
          />
        </>
      )}
      {/* the terminal */}
      {open > 0.9 && (
        <g fontFamily={F.mono} fontSize={86}>
          <text x={110} y={NUM.cy + 30} fill={C.purple} fontWeight={700}>
            ›
          </text>
          <text x={190} y={NUM.cy + 30} fill={C.cream}>
            {CMD.slice(0, typed)}
          </text>
          <rect x={190 + typed * 51.6 + 6} y={NUM.cy - 44} width={46} height={92} fill={C.purple} opacity={typed < CMD.length || blink ? 1 : 0.15} />
          <text x={110} y={NUM.cy - 120} fill={C.lavender} opacity={0.5} fontSize={28}>
            {"~/purplehat/show  ·  run of show v12"}
          </text>
        </g>
      )}
    </svg>
  );
};

/** T–0 · the cursor becomes the dot, the dot inflates into the 0 like a countdown dial, and we zoom through it. */
export const S0: React.FC<{ t: number }> = ({ t }) => {
  const ring = { cx: NUM.cx, cy: NUM.cy, rx: 300, ry: 430 };
  // cursor → dot
  const m = outCubic(pr(t, 0, 0.36));
  const cur = { x: 190 + CMD.length * 51.6 + 29, y: NUM.cy - 0 };
  const dx = lerp(cur.x, ring.cx, m);
  const dy = lerp(cur.y, ring.cy, m);
  const dw = lerp(46, 76, m);
  const dh = lerp(92, 76, m);
  const pulse = 1 + 0.25 * (kick(t, BEAT * 1, 10) + kick(t, BEAT * 2, 10) + kick(t, BEAT * 3, 10));
  // the ring builds in quarters on the eighth notes from beat 1
  const quarters = [0, 1, 2, 3].map((i) => outExpo(pr(t, BEAT + (i * BEAT) / 2, BEAT + (i * BEAT) / 2 + 0.16)));
  const frac = quarters.reduce((a, q) => a + q, 0) / 4;
  const zoom = inExpo(pr(t, 1.42, 1.875));
  const scale = lerp(1, 48, zoom);
  const light = pr(t, 1.5, 1.875);
  const ticks = 60;
  const lit = Math.floor(frac * ticks);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="s0light" cx="50%" cy="46.3%" r="50%">
          <stop offset={0} stopColor={C.white} stopOpacity={1} />
          <stop offset={0.35} stopColor={C.lavender} stopOpacity={0.9} />
          <stop offset={1} stopColor={C.purple} stopOpacity={0} />
        </radialGradient>
        <path id="s0text" d={`M${ring.cx} ${ring.cy - 600} a${440} ${600} 0 1 1 -0.1 0`} />
      </defs>
      <rect width={W} height={H} fill={C.ink} />
      <g transform={`translate(${ring.cx} ${ring.cy}) scale(${scale}) translate(${-ring.cx} ${-ring.cy})`}>
        {/* dial ticks */}
        {Array.from({ length: ticks }, (_, i) => {
          const a = -Math.PI / 2 + (i / ticks) * Math.PI * 2;
          const r0 = 1.0;
          const on = i < lit;
          return (
            <line
              key={i}
              x1={ring.cx + Math.cos(a) * (ring.rx + 110) * r0}
              y1={ring.cy + Math.sin(a) * (ring.ry + 110) * r0}
              x2={ring.cx + Math.cos(a) * (ring.rx + (i % 5 === 0 ? 150 : 132))}
              y2={ring.cy + Math.sin(a) * (ring.ry + (i % 5 === 0 ? 150 : 132))}
              stroke={on ? C.lavender : C.purple}
              strokeOpacity={on ? 1 : 0.35}
              strokeWidth={i % 5 === 0 ? 6 : 3}
              opacity={pr(t, 0.2, 0.5)}
            />
          );
        })}
        {/* rotating text bezel */}
        <text fontFamily={F.mono} fontWeight={700} fontSize={26} letterSpacing={6} fill={C.lavender} opacity={0.75 * pr(t, 0.3, 0.6)}>
          <textPath href="#s0text" startOffset={-t * 220}>
            {"DOORS OPEN · 08:00 · HALL A · ".repeat(6)}
          </textPath>
        </text>
        {/* the 0 */}
        <path
          d={`M${ring.cx} ${ring.cy - ring.ry} A${ring.rx} ${ring.ry} 0 1 1 ${ring.cx - 0.01} ${ring.cy - ring.ry}`}
          fill="none"
          stroke={C.purple}
          strokeWidth={128}
          pathLength={1}
          strokeDasharray={`${frac} 1`}
        />
        <ellipse cx={ring.cx} cy={ring.cy} rx={ring.rx - 64} ry={ring.ry - 64} fill="url(#s0light)" opacity={light} />
        {/* the dot (from the cursor) */}
        {m < 1 ? (
          <rect x={dx - dw / 2} y={dy - dh / 2} width={dw} height={dh} rx={lerp(0, 38, m)} fill={C.purple} />
        ) : (
          <circle cx={ring.cx} cy={ring.cy} r={38 * pulse} fill={C.purple} />
        )}
      </g>
      <rect width={W} height={H} fill={C.white} opacity={pr(t, 1.72, 1.875)} />
    </svg>
  );
};
