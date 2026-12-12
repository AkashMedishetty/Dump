import React from "react";
import { FONT, K, TL, cl, expoInOut, pr, svcCut } from "./theme";
import { WORLDS } from "./worlds";

const DARK = new Set([K.ink, K.violet, K.deep, "#120E2A", "#0B0816", "#2A0F2E"]);

// Ten segments that fill as the worlds play; the number and the world's index ride on top.
export const Progress: React.FC<{ f: number }> = ({ f }) => {
  const inA = expoInOut(pr(f, TL.SVC0 + 10, TL.SVC0 + 40));
  const outA = 1 - expoInOut(pr(f, TL.MONTAGE - 20, TL.MONTAGE + 6));
  const a = inA * outA;
  if (a <= 0) return null;
  const i = Math.max(0, Math.min(WORLDS.length - 1, Math.floor((f - TL.SVC0) / TL.BAR)));
  const w = WORLDS[i];
  const fg = DARK.has(w.bg) ? K.paper : K.ink;
  const seg = (900 - 9 * 8) / 10;
  return (
    <div style={{ position: "absolute", left: 90, top: 232, width: 900, height: 60, opacity: a }}>
      {WORLDS.map((_, k) => {
        const fill = cl((f - svcCut(k)) / TL.BAR);
        const left = k * (seg + 8);
        return (
          <React.Fragment key={k}>
            <div style={{ position: "absolute", left, top: 0, width: seg, height: 5, borderRadius: 3, background: fg, opacity: 0.22 }} />
            <div style={{ position: "absolute", left, top: 0, width: seg * fill, height: 5, borderRadius: 3, background: fg }} />
          </React.Fragment>
        );
      })}
      <div style={{ position: "absolute", left: 0, top: 22, fontFamily: FONT, fontWeight: 600, fontSize: 24, letterSpacing: "0.08em", color: fg }}>
        {String(i + 1).padStart(2, "0")}
        <span style={{ opacity: 0.45 }}>{"  /  10"}</span>
      </div>
      <div style={{ position: "absolute", right: 0, top: 22, fontFamily: FONT, fontWeight: 600, fontSize: 24, letterSpacing: "0.08em", color: fg, opacity: 0.6 }}>
        PurpleHat Events
      </div>
    </div>
  );
};
