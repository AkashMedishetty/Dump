import React from "react";
import { AbsoluteFill } from "remotion";
import { Dot, DotState, Key, Portal, along } from "./Dot";
import { Rise } from "./prims";
import { W, pr } from "./theme";

export type WorldDef = {
  n: number;
  bg: string;
  title: string[];
  sub: string;
  color: string;
  subColor: string;
  titleSize?: number;
  // Dot choreography from the handoff point; must end (t = 2) where the next world should open.
  keys: (s: DotState) => Key[];
  landings: number[];
  // Optional override of the dot (path following, recolour, hide): return null to use the keys.
  dot?: (t: number, base: DotState) => DotState;
  Scene: React.FC<{ t: number; dot: (t: number) => DotState }>;
};

export const dotFn = (def: WorldDef, start: DotState) => {
  const keys = def.keys(start);
  return (t: number) => {
    const b = along(keys, t);
    return def.dot ? def.dot(t, b) : b;
  };
};

export const WorldView: React.FC<{ def: WorldDef; t: number; start: DotState }> = ({ def, t, start }) => {
  const dot = dotFn(def, start);
  const size = def.titleSize ?? 112;
  const top = 1150;
  const step = size * 1.24 * 0.92;
  return (
    <Portal p={pr(t, 0, 0.5)} x={start.x} y={start.y} r0={start.r}>
      <AbsoluteFill style={{ background: def.bg, overflow: "hidden" }}>
        <def.Scene t={t} dot={dot} />
        <Rise
          t={t}
          y={top}
          start={0.42}
          exit={1.62}
          lines={def.title.map((text) => ({ text, size, color: def.color }))}
        />
        <Rise
          t={t}
          y={top + step * def.title.length + 22}
          start={0.66}
          stagger={0.007}
          dur={0.7}
          exit={1.58}
          lines={[{ text: def.sub, size: 33, weight: 500, color: def.subColor, ls: 0.01 }]}
        />
        <Dot at={dot} t={t} landings={def.landings} />
      </AbsoluteFill>
    </Portal>
  );
};

export const lastKey = (def: WorldDef, start: DotState): DotState => {
  const f = dotFn(def, start);
  return f(2.0);
};

export const CENTER_X = W / 2;
