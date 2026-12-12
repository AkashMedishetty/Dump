import React, { useMemo } from "react";
import { F } from "./fonts";
import { glyphMask, inside } from "./glyph";
import { C, H, W, cl, mix, outBack, outCubic, pr, rng } from "./theme";

const STEP = 44;
const HALL = { x0: 70, x1: 1010, y0: 400, y1: 1420 };

/** T–5 · event management: a seat map; the booked seats sell out in seconds and spell the 5. */
export const S5: React.FC<{ t: number }> = ({ t }) => {
  const seats = useMemo(() => {
    const m = glyphMask("5");
    const r = rng(55);
    const out: { x: number; y: number; row: number; booked: boolean; at: number }[] = [];
    let row = 0;
    for (let y = HALL.y0 + STEP / 2; y < HALL.y1; y += STEP, row++) {
      for (let x = HALL.x0 + STEP / 2; x < HALL.x1; x += STEP) {
        // a booked seat needs most of its footprint inside the numeral
        const hit = [
          [0, 0],
          [-12, -10],
          [12, -10],
          [-12, 10],
          [12, 10],
        ].filter(([dx, dy]) => inside(m, x + dx, y + dy)).length;
        out.push({ x, y, row, booked: hit >= 4, at: r() });
      }
    }
    return out;
  }, []);
  const booked = seats.filter((s) => s.booked).length;
  const plan = outCubic(pr(t, 0, 0.42));
  const dim = pr(t, 1.55, 1.875);
  const sold = Math.round(booked * cl(pr(t, 0.32, 1.05) * 1.02));
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <rect width={W} height={H} fill={C.cream} />
      {/* stage + plan lines */}
      <g opacity={plan}>
        <rect x={HALL.x0 + 140} y={300} width={(HALL.x1 - HALL.x0 - 280) * plan} height={52} rx={6} fill={C.ink} />
        <text x={540} y={334} textAnchor="middle" fontFamily={F.mono} fontWeight={700} fontSize={22} letterSpacing={10} fill={C.cream}>
          STAGE
        </text>
        <rect x={HALL.x0 - 10} y={HALL.y0 - 16} width={HALL.x1 - HALL.x0 + 20} height={HALL.y1 - HALL.y0 + 26} fill="none" stroke={C.ink} strokeOpacity={0.25} strokeWidth={2} strokeDasharray="10 8" />
        <text x={HALL.x0} y={HALL.y1 + 46} fontFamily={F.mono} fontSize={20} fill={C.ink} opacity={0.6}>
          {`HALL A · ${seats.length} SEATS`}
        </text>
        <text x={HALL.x1} y={HALL.y1 + 46} textAnchor="end" fontFamily={F.mono} fontWeight={700} fontSize={20} fill={C.purple}>
          {`SOLD ${sold} / ${booked}`}
        </text>
      </g>
      {seats.filter((s) => !s.booked).map((s, i) => {
        const appear = outCubic(pr(plan * 1.2 - (s.row / 24) * 0.5, 0, 0.5));
        if (appear <= 0) return null;
        const at = 0.32 + s.at * 0.68;
        const b = s.booked ? outBack(pr(t, at, at + 0.16), 3) : 0;
        const fill = s.booked ? mix(C.cream, mix(C.purple, C.lavender, dim), cl(b)) : "none";
        const sc = s.booked ? 1 + 0.35 * Math.sin(Math.PI * cl(pr(t, at, at + 0.16))) : 1;
        return (
          <g key={i} transform={`translate(${s.x} ${s.y}) scale(${sc * appear})`} opacity={s.booked ? 1 : 0.55 * (1 - dim * 0.7)}>
            <rect x={-15} y={-6} width={30} height={22} rx={6} fill={fill} stroke={s.booked && b > 0.5 ? "none" : C.purple} strokeOpacity={0.55} strokeWidth={2} />
            <rect x={-15} y={-15} width={30} height={7} rx={3.5} fill={s.booked && b > 0.3 ? fill : "none"} stroke={s.booked && b > 0.5 ? "none" : C.purple} strokeOpacity={0.55} strokeWidth={2} />
          </g>
        );
      })}
      {/* house to half: the dimmer comes down from the top */}
      {dim > 0 && (
        <>
          <defs>
            <linearGradient id="s5dim" x1="0" y1="0" x2="0" y2="1">
              <stop offset={0} stopColor={C.ink} stopOpacity={1} />
              <stop offset={Math.min(1, dim * 1.6)} stopColor={C.ink} stopOpacity={0.94} />
              <stop offset={Math.min(1, dim * 1.6 + 0.25)} stopColor={C.ink} stopOpacity={0} />
            </linearGradient>
          </defs>
          <rect width={W} height={H} fill="url(#s5dim)" style={{ mixBlendMode: "multiply" }} />
          <rect width={W} height={H} fill={C.ink} opacity={dim * 0.75} />
        </>
      )}
      {seats.filter((s) => s.booked).map((s, i) => {
        const appear = outCubic(pr(plan * 1.2 - (s.row / 24) * 0.5, 0, 0.5));
        if (appear <= 0) return null;
        const at = 0.32 + s.at * 0.68;
        const b = s.booked ? outBack(pr(t, at, at + 0.16), 3) : 0;
        const fill = s.booked ? mix(C.cream, mix(C.purple, C.lavender, dim), cl(b)) : "none";
        const sc = s.booked ? 1 + 0.35 * Math.sin(Math.PI * cl(pr(t, at, at + 0.16))) : 1;
        return (
          <g key={i} transform={`translate(${s.x} ${s.y}) scale(${sc * appear})`} opacity={s.booked ? 1 : 0.55 * (1 - dim * 0.7)}>
            <rect x={-15} y={-6} width={30} height={22} rx={6} fill={fill} stroke={s.booked && b > 0.5 ? "none" : C.purple} strokeOpacity={0.55} strokeWidth={2} />
            <rect x={-15} y={-15} width={30} height={7} rx={3.5} fill={s.booked && b > 0.3 ? fill : "none"} stroke={s.booked && b > 0.5 ? "none" : C.purple} strokeOpacity={0.55} strokeWidth={2} />
          </g>
        );
      })}
    </svg>
  );
};
