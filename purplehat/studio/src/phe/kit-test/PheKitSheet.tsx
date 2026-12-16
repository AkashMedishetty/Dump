/**
 * PheKitSheet: QA sheet for the kit (not a deliverable). Nine pattern systems in a 3x3 grid that build in over 2 s,
 * each labelled, plus one row of transition plates at their midpoint. Flat Warm White ground.
 */
import React from "react";
import { useCurrentFrame } from "remotion";
import { PheFrame } from "../Layout";
import { C } from "../tokens";
import { PATTERNS, type PatternName } from "../Patterns";
import { Label } from "../Type";
import { prog } from "../motion";

const NAMES = Object.keys(PATTERNS) as PatternName[];
const TITLE: Record<PatternName, string> = { ToggleField: "Toggle field", Ripple: "Ripple", StrokeGapDot: "Stroke gap dot", Constellation: "Constellation", Monogram: "Monogram", Lanes: "Lanes", HalftoneCapsule: "Halftone", Supergraphic: "Supergraphic", Orbit: "Orbit" };

export const PheKitSheet: React.FC = () => {
  const frame = useCurrentFrame();
  const p = prog(frame, 0, 60, "travel");
  const cw = 320, ch = 480, gx = 30, x0 = (1080 - 3 * cw - 2 * gx) / 2, y0 = 220;
  return (
    <PheFrame ground="warm">
      {NAMES.map((n, i) => {
        const P = PATTERNS[n] as React.FC<Record<string, unknown>>;
        const x = x0 + (i % 3) * (cw + gx), y = y0 + Math.floor(i / 3) * (ch + 70);
        return (
          <g key={n}>
            <rect x={x} y={y} width={cw} height={ch} fill={C.white} />
            <P x={x} y={y} w={cw} h={ch} u={48} progress={p} t={frame / 30} seed={i + 3} />
            <Label text={TITLE[n]} x={x} baseline={y + ch + 40} frame={frame} />
          </g>
        );
      })}
    </PheFrame>
  );
};
