/**
 * Synthetic placeholder footage so the templates can be previewed before real clips exist. Rendered once to
 * public/overlays/placeholder.mp4 (clip A, a night load-in: dolly forward over a floor grid) and
 * public/overlays/placeholder-b.mp4 (clip B, a dressed hall in daylight: people crossing, slow push).
 * Both carry a running timecode so speed changes read clearly. Swap them for real footage via the template props.
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { C } from "../../phe/tokens";
import { FONT_STACK } from "../../phe/tokens";
import { usePheFont } from "../../phe/Type";

export const PLACEHOLDER_SEC = 14;

const tc = (frame: number, fps: number) => {
  const s = Math.floor(frame / fps), f = frame % fps;
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}:${String(f).padStart(2, "0")}`;
};

const Tag: React.FC<{ y: number; name: string; frame: number; fps: number; dark: boolean }> = ({ y, name, frame, fps, dark }) => (
  <g fontFamily={FONT_STACK} textAnchor="middle" fill={dark ? C.violet200 : C.violet400}>
    <text x={540} y={y} fontSize={30} fontWeight={500} letterSpacing="0.2em">{`PLACEHOLDER · ${name}`}</text>
    <text x={540} y={y + 52} fontSize={40} fontWeight={500} style={{ fontVariantNumeric: "tabular-nums" }}>{tc(frame, fps)}</text>
  </g>
);

/** Clip A: night load-in. Dolly forward: floor lines rush toward camera, flight cases roll past, truss lights blink. */
export const PlaceholderA: React.FC = () => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const vx = 540, vy = 820; // vanishing point
  const floor: React.ReactNode[] = [];
  for (let i = -9; i <= 9; i++) floor.push(<line key={"r" + i} x1={vx} y1={vy} x2={540 + i * 260} y2={1920} stroke={C.violet400} strokeWidth={3} />);
  // depth lines: z in (0,1], projected y = vy + (1920 - vy) * (zNear / z)
  for (let k = 0; k < 14; k++) {
    const z = ((k + ((t * 0.9) % 1)) / 14) ** 2.2; // moves toward camera
    const y = vy + (1920 - vy) * z;
    floor.push(<line key={"d" + k} x1={0} x2={1080} y1={y} y2={y} stroke={C.violet400} strokeWidth={2 + 4 * z} />);
  }
  // flight cases rolling toward camera on two lanes
  const cases = [0, 0.37, 0.71].map((ph, i) => {
    const z = ((t * 0.32 + ph) % 1) ** 2;
    const s = 0.12 + 1.6 * z;
    const lane = i % 2 ? 1 : -1;
    const cx = vx + lane * 420 * s;
    const cy = vy + (1920 - vy) * z * 0.92;
    return (
      <g key={"c" + i} transform={`translate(${cx} ${cy}) scale(${s})`}>
        <rect x={-150} y={-220} width={300} height={220} fill={C.sand} />
        <rect x={-150} y={-220} width={300} height={26} fill={C.violet200} />
        <rect x={-150} y={-26} width={300} height={26} fill={C.violet200} />
        <rect x={-30} y={-140} width={60} height={34} rx={8} fill={C.violet400} />
      </g>
    );
  });
  // truss with lights
  const truss: React.ReactNode[] = [];
  const ty = 470 + 18 * Math.sin(t * 0.8);
  truss.push(<rect key="tb" x={-20} y={ty} width={1120} height={16} fill={C.violet200} />, <rect key="tb2" x={-20} y={ty + 70} width={1120} height={16} fill={C.violet200} />);
  for (let i = 0; i < 14; i++) {
    const x = -20 + i * 84 - ((t * 40) % 84);
    truss.push(<line key={"z" + i} x1={x} y1={ty + 8} x2={x + 42} y2={ty + 78} stroke={C.violet200} strokeWidth={8} />, <line key={"y" + i} x1={x + 42} y1={ty + 78} x2={x + 84} y2={ty + 8} stroke={C.violet200} strokeWidth={8} />);
  }
  const lights = [140, 330, 540, 750, 940].map((x, i) => {
    const on = Math.sin(t * 5 + i * 1.7) > -0.2;
    return (
      <g key={"l" + i}>
        <rect x={x - 26} y={ty + 86} width={52} height={60} rx={10} fill={C.violet400} />
        <circle cx={x} cy={ty + 160} r={22} fill={on ? C.warm : C.violet400} />
        {on ? <polygon points={`${x - 18},${ty + 170} ${x + 18},${ty + 170} ${x + 150 * Math.sin(t + i)},${vy + 260} ${x - 120 + 150 * Math.sin(t + i)},${vy + 260}`} fill={C.violet} opacity={0.55} /> : null}
      </g>
    );
  });
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <rect x={0} y={vy} width={1080} height={1920 - vy} fill="#22163F" />
        {floor}
        {lights}
        {truss}
        {cases}
        <text x={540} y={1180} textAnchor="middle" fontFamily={FONT_STACK} fontSize={220} fontWeight={500} letterSpacing="-0.04em" fill="none" stroke={C.violet400} strokeWidth={4}>Clip A</text>
        <Tag y={1680} name="CLIP A · NIGHT LOAD-IN" frame={frame} fps={fps} dark />
      </svg>
    </AbsoluteFill>
  );
};

/** People: a circle (person) on a pill (place). Brand-friendly stand-ins for guests crossing the room. */
const Person: React.FC<{ x: number; y: number; s: number; c: string; step: number }> = ({ x, y, s, c, step }) => (
  <g transform={`translate(${x} ${y + Math.abs(Math.sin(step)) * -6 * s}) scale(${s})`}>
    <rect x={-34} y={-190} width={68} height={150} rx={34} fill={c} />
    <circle cx={0} cy={-226} r={30} fill={c} />
    <rect x={-26 + 10 * Math.sin(step)} y={-50} width={20} height={50} rx={10} fill={c} />
    <rect x={6 - 10 * Math.sin(step)} y={-50} width={20} height={50} rx={10} fill={c} />
  </g>
);

/** Clip B: a dressed hall by day. Static-ish camera (slow push) so callouts can pin to the LED wall, truss, riser, tables. */
export const PlaceholderB: React.FC = () => {
  usePheFont();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const push = 1 + 0.025 * (t / PLACEHOLDER_SEC);
  const bars = Array.from({ length: 7 }, (_, i) => {
    const h = 60 + 110 * (0.5 + 0.5 * Math.sin(t * 3 + i * 0.9));
    return <rect key={i} x={290 + i * 74} y={880 - h} width={46} height={h} rx={23} fill={i === 3 ? C.blue : C.violet200} />;
  });
  const tables = [[250, 1330, 1], [800, 1390, 1.05], [520, 1600, 1.25]].map(([x, y, s], i) => (
    <g key={"t" + i} transform={`translate(${x} ${y}) scale(${s})`}>
      {Array.from({ length: 8 }, (_, k) => {
        const a = (k / 8) * Math.PI * 2;
        return <circle key={k} cx={Math.cos(a) * 150} cy={Math.sin(a) * 52} r={18} fill={C.violet400} />;
      })}
      <ellipse cx={0} cy={0} rx={120} ry={40} fill={C.white} />
      <ellipse cx={0} cy={0} rx={120} ry={40} fill="none" stroke={C.violet200} strokeWidth={4} />
      <rect x={-6} y={-60} width={12} height={56} fill={C.violet400} />
      <circle cx={0} cy={-66} r={14} fill={C.violet200} />
    </g>
  ));
  const people = [
    { y: 1150, s: 0.55, v: 90, ph: 0, c: C.violet },
    { y: 1240, s: 0.7, v: -120, ph: 300, c: C.violet400 },
    { y: 1470, s: 0.95, v: 150, ph: 700, c: C.ink },
    { y: 1800, s: 1.35, v: -210, ph: 120, c: C.violet },
  ].map((p, i) => {
    const span = 1500;
    const x = ((((p.ph + p.v * t) % span) + span) % span) - 210;
    return <Person key={"p" + i} x={x} y={p.y} s={p.s} c={p.c} step={t * Math.abs(p.v) * 0.05} />;
  });
  return (
    <AbsoluteFill style={{ background: "#EFEAE1" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <g transform={`translate(540 900) scale(${push}) translate(-540 -900)`}>
          <rect x={0} y={1080} width={1080} height={840} fill="#E2DACB" />
          {Array.from({ length: 11 }, (_, i) => <line key={"f" + i} x1={540 + (i - 5) * 60} y1={1080} x2={540 + (i - 5) * 300} y2={1920} stroke="#D6CCB9" strokeWidth={3} />)}
          {[0, 1].map((k) => <rect key={"pl" + k} x={k ? 960 : 40} y={160} width={80} height={920} fill="#DED6C6" />)}
          <rect x={60} y={380} width={960} height={18} fill={C.violet400} />
          {[230, 400, 680, 850].map((x, i) => (
            <g key={"lt" + i}>
              <rect x={x - 22} y={398} width={44} height={50} rx={10} fill={C.violet} />
              <circle cx={x} cy={462} r={18} fill={Math.sin(t * 4 + i) > 0 ? C.warm : C.violet200} />
            </g>
          ))}
          <rect x={240} y={560} width={600} height={340} fill={C.ink} />
          {bars}
          <rect x={160} y={900} width={760} height={100} fill={C.violet400} />
          <rect x={160} y={900} width={760} height={14} fill={C.violet} />
          {tables}
        </g>
        {people}
        <text x={540} y={300} textAnchor="middle" fontFamily={FONT_STACK} fontSize={150} fontWeight={500} letterSpacing="-0.04em" fill="none" stroke="#D6CCB9" strokeWidth={4}>Clip B</text>
        <Tag y={1700} name="CLIP B · DRESSED HALL" frame={frame} fps={fps} dark={false} />
      </svg>
    </AbsoluteFill>
  );
};
