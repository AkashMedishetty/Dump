import React from "react";
import { useCurrentFrame } from "remotion";
import {
  DOT_IDS,
  GEOMETRY,
  LOCKUPS,
  WORDMARK,
  hasMark,
  pose,
  restPose,
  resolve,
  viewBox,
  wordClipTop,
  wordsOf,
  type Pose,
  type Variant,
} from "./phe-logo.js";

/**
 * The PhE mark, driven frame-accurately from Remotion's useCurrentFrame.
 *
 * This is the same geometry and the same 'draw-drop' choreography as the copied
 * PheLogo.tsx; the only difference is that the pose is computed from the current
 * frame during render instead of being applied by an animation loop in an
 * effect. That makes the logo deterministic at every frame of a render.
 */
export interface PheLogoFrameProps {
  layout?: "mark" | "primary" | "horizontal" | "stacked" | "pill";
  variant?: Variant;
  color?: string;
  dotColor?: string;
  background?: string | null;
  padding?: number | "clear";
  size?: number | string;
  title?: string;
  /** Frames per second of the composition. */
  fps?: number;
  /** Frames into the draw-drop preset. */
  frame?: number;
  /** Speed multiplier; 1 = the preset's 5 s duration. */
  speed?: number;
  /** A fixed pose, e.g. restPose(). */
  frozen?: Pose;
}

const n = (v: number) => +v.toFixed(2);

const dotTransform = (d: { x: number; y: number; r: number }, q: { x: number; y: number; sx: number; sy: number }) =>
  `translate(${n(d.x + q.x)} ${n(d.y + d.r + q.y)}) scale(${n(q.sx)} ${n(q.sy)})`;

export const PheLogoFrame: React.FC<PheLogoFrameProps> = ({
  layout = "mark",
  variant = "twotone",
  color = "#111111",
  dotColor = "#2563EB",
  background = null,
  padding,
  size,
  title = "PurpleHat Events",
  fps = 30,
  frame = 0,
  speed = 1.25,
  frozen,
}) => {
  const current = useCurrentFrame();
  const { color: fg, dotColor: dg, background: bg } = resolve({ variant, color, dotColor, background });
  const vb = viewBox(layout, padding ?? (bg ? "clear" : 0));
  const clipId = React.useId().replace(/[^a-zA-Z0-9_-]/g, "");
  const t = (frozen ? 0 : ((frame ?? current) / fps) * speed);
  const ps = frozen ?? pose("draw-drop", t);
  const words = wordsOf(layout);
  const sizeStyle: React.CSSProperties = size === undefined ? {} : { height: size, width: "auto" };
  const dotById = Object.fromEntries(GEOMETRY.dots.map((d) => [d.id, d]));

  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox={vb.map((v) => +v.toFixed(2)).join(" ")}
      role="img"
      aria-label={title}
      className="phe-logo"
      style={{ overflow: "visible", display: "block", ...sizeStyle }}
    >
      <title>{title}</title>
      {bg && <rect x={vb[0]} y={vb[1]} width={vb[2]} height={vb[3]} fill={bg} />}
      {hasMark(layout) && (
        <>
          <g fill="none" stroke={fg} strokeWidth={GEOMETRY.w} strokeLinecap="round" strokeLinejoin="round">
            {GEOMETRY.strokes.map((s) => {
              const [a, b] = ps.strokes[s.id];
              const hidden = b - a <= 1e-4;
              const partial = a > 0 || b < 1;
              return (
                <path
                  key={s.id}
                  d={s.d}
                  pathLength={1}
                  className={`phe-part phe-${s.id}`}
                  style={
                    hidden
                      ? { visibility: "hidden" }
                      : partial
                        ? { strokeDasharray: `${n(b - a)} 3`, strokeDashoffset: -n(a) }
                        : undefined
                  }
                />
              );
            })}
          </g>
          <g fill={dg}>
            {DOT_IDS.map((id) => {
              const d = dotById[id];
              const q = ps.dots[id];
              return (
                <g key={id} transform={dotTransform(d, q)} opacity={n(q.o)}>
                  <circle cx={0} cy={-GEOMETRY.rd} r={GEOMETRY.rd} className={`phe-dot phe-dot-${id}`} />
                </g>
              );
            })}
          </g>
        </>
      )}
      {(LOCKUPS[layout]?.shapes ?? []).map((d, i) => (
        <path key={i} d={d} fill={fg} fillRule="evenodd" />
      ))}
      {words.length > 0 && (
        <>
          <defs>
            <clipPath id={clipId}>
              <rect x={vb[0] - 1e3} y={wordClipTop(layout)} width={vb[2] + 2e3} height={1e4} />
            </clipPath>
          </defs>
          <g clipPath={`url(#${clipId})`}>
            <g fill={fg} className="phe-wordmark" transform={`translate(0 ${n(ps.word.y)})`} opacity={n(ps.word.o)}>
              {words.map((w) => (
                <path key={w.text} d={WORDMARK.texts[w.text].d} transform={`translate(${w.x} ${w.y}) scale(${w.k})`} />
              ))}
            </g>
          </g>
        </>
      )}
    </svg>
  );
};

export { restPose };
export default PheLogoFrame;
