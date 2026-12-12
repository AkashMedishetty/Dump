import React from "react";
import { F } from "./fonts";
import { AT, BAR, C, DROP, END, H, LOCK, SERVICES, W, cl, inCubic, lerp, mix, outExpo, pr } from "./theme";

/** foreground colour for the HUD over whatever scene is behind it */
export function fgAt(t: number): string {
  if (t < AT(7)) return mix(C.ink, C.cream, pr(t, 1.6, 1.85));
  if (t < AT(6)) return C.cream;
  if (t < AT(5)) return C.ink;
  if (t < AT(4)) return mix(C.ink, C.cream, pr(t - AT(5), 1.55, 1.8));
  if (t < AT(3)) return C.cream;
  if (t < AT(2)) return mix(C.ink, C.cream, pr(t - AT(3), 1.7, 1.85));
  if (t < AT(1)) return mix(C.cream, C.ink, pr(t - AT(2), 1.7, 1.85));
  if (t < AT(0)) return mix(C.ink, C.cream, pr(t - AT(1), 1.25, 1.4));
  if (t < DROP) return mix(C.cream, C.ink, pr(t - AT(0), 1.6, 1.8));
  if (t < LOCK) return mix(C.ink, C.cream, pr(t - DROP, 1.5, 1.8));
  return mix(C.cream, C.ink, pr(t - LOCK, 2.5, 3.0));
}

const fmt = (s: number) => {
  const v = Math.max(0, s);
  const sec = Math.floor(v);
  const cs = Math.floor((v - sec) * 100);
  return `00:${String(sec).padStart(2, "0")}.${String(cs).padStart(2, "0")}`;
};

const HOOK = ["EVERY EVENT", "IS A COUNTDOWN."];

export const Hud: React.FC<{ t: number }> = ({ t }) => {
  const fg = fgAt(t);
  // which number is on screen
  const n = t < DROP ? 8 - Math.floor(t / BAR) : -1;
  const local = t < DROP ? t - AT(n) : 0;
  // the timer: counts to the doors; after the doors it says so; it resets during the loop's last half bar
  const resetting = t > END - 0.5;
  const timer = t < DROP ? `DOORS IN ${fmt(DROP - t)}` : resetting ? `DOORS IN ${fmt(DROP)}` : `DOORS OPEN${Math.floor(t * 4) % 2 ? " ●" : "  "}`;
  // hook title: visible on frame 0, leaves at 1.3 s; rebuilt at the end of the loop
  const hookOut = pr(t, 1.25, 1.6);
  const hookIn = pr(t, END - 0.7, END - 0.12);
  const hookVis = t < 2 || t > END - 0.8;
  const labelIn = outExpo(pr(local, 0.48, 0.9));
  const labelOut = inCubic(pr(local, 1.62, 1.82));
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g fontFamily={F.mono} fontSize={24} letterSpacing={4} fill={fg}>
        <circle cx={66} cy={88} r={9} fill={C.purple} />
        <text x={88} y={96} fontWeight={700}>
          PURPLEHAT
        </text>
        <text x={W - 60} y={96} textAnchor="end">
          {timer}
        </text>
      </g>
      {/* hook */}
      {hookVis &&
        HOOK.map((ln, li) => (
          <g key={li}>
            {[...ln].map((ch, i) => {
              const k = li * 12 + i;
              const out = inCubic(cl(hookOut * 1.6 - k * 0.025));
              const inn = t > END - 0.8 ? outExpo(cl(hookIn * 1.5 - k * 0.02)) : 1;
              const op = t < 2 ? 1 - out : inn;
              if (op <= 0.001) return null;
              const x = 540 + (i - (ln.length - 1) / 2) * (li === 0 ? 58 : 50);
              const y = 230 + li * 96 - out * 120 + (1 - inn) * 60;
              return (
                <text key={i} x={x} y={y} textAnchor="middle" fontFamily={F.sans} fontWeight={900} fontSize={li === 0 ? 92 : 80} fill={fg} opacity={op}>
                  {ch}
                </text>
              );
            })}
          </g>
        ))}
      {/* T–n and the service under the numeral */}
      {n >= 0 && labelIn > 0 && labelOut < 1 && (
        <g opacity={1 - labelOut} transform={`translate(0 ${(1 - labelIn) * 40 - labelOut * 30})`}>
          <text x={540} y={1500} textAnchor="middle" fontFamily={F.mono} fontWeight={700} fontSize={28} letterSpacing={8} fill={n === 4 || n === 2 ? C.lavender : C.purple}>
            {`T–${n}`}
          </text>
          <text x={540} y={1578} textAnchor="middle" fontFamily={F.serif} fontStyle="italic" fontSize={70} fill={fg}>
            {SERVICES[n]}
          </text>
        </g>
      )}
      {/* progress ticks 8 → 0 */}
      {t < DROP + 0.3 && (
        <g opacity={1 - pr(t, DROP, DROP + 0.3)}>
          {Array.from({ length: 9 }, (_, i) => {
            const num = 8 - i;
            const x = lerp(180, 900, i / 8);
            const cur = num === n;
            const done = num > n;
            return (
              <g key={i}>
                <rect x={x - 11} y={1808} width={22} height={22} fill={cur ? C.purple : done ? fg : "none"} stroke={cur ? C.purple : fg} strokeWidth={2} opacity={cur || done ? 1 : 0.45} />
                <text x={x} y={1866} textAnchor="middle" fontFamily={F.mono} fontSize={20} fill={fg} opacity={cur ? 1 : 0.5}>
                  {num}
                </text>
              </g>
            );
          })}
        </g>
      )}
    </svg>
  );
};
