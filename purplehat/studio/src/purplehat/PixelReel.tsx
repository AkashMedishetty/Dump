import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const C = {
  ink: "#12081f",
  plum: "#2b123e",
  violet: "#7c3aed",
  lavender: "#b69cff",
  gold: "#ffd166",
  ivory: "#fff7eb",
};

const clamp = (n: number) => Math.max(0, Math.min(1, n));
const inOut = (frame: number, from: number, duration = 12) =>
  clamp((frame - from) / duration);

const PixelText: React.FC<{
  children: React.ReactNode;
  size?: number;
  color?: string;
  wide?: boolean;
  style?: React.CSSProperties;
}> = ({ children, size = 28, color = C.ivory, wide, style }) => (
  <div
    style={{
      color,
      fontFamily: "monospace",
      fontWeight: 800,
      fontSize: size,
      lineHeight: 1.05,
      letterSpacing: wide ? "0.11em" : "-0.055em",
      textTransform: "uppercase",
      textShadow: `3px 3px 0 ${C.ink}, 0 0 18px rgba(18,8,31,0.8)`,
      ...style,
    }}
  >
    {children}
  </div>
);

const World: React.FC<{ src: string; dim?: number; drift?: number }> = ({
  src,
  dim = 0.3,
  drift = 16,
}) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const x = interpolate(frame % 180, [0, 180], [-drift, drift]);
  const scale = interpolate(frame % 180, [0, 180], [1.04, 1.09]);
  return (
    <AbsoluteFill style={{ overflow: "hidden", backgroundColor: C.ink }}>
      <Img
        src={staticFile(src)}
        style={{
          width,
          height,
          objectFit: "cover",
          transform: `translateX(${x}px) scale(${scale})`,
          filter: "saturate(1.08) contrast(1.04)",
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(11,5,22,0.64) 0%, rgba(14,5,26,0.08) 45%, rgba(10,4,18,0.55) 100%)",
          opacity: dim,
        }}
      />
    </AbsoluteFill>
  );
};

const Mascot: React.FC<{
  x: number;
  y: number;
  scale?: number;
  role?: "walk" | "checklist" | "camera" | "headset" | "trophy";
}> = ({
  x,
  y,
  scale = 1,
  role = "walk",
}) => {
  const frame = useCurrentFrame();
  const cells = {
    walk: { col: 1 + Math.floor((frame / 6) % 3), row: 0 },
    checklist: { col: 0, row: 1 },
    camera: { col: 2, row: 1 },
    headset: { col: 3, row: 1 },
    trophy: { col: 4, row: 1 },
  }[role];
  const celebrating = role === "trophy";
  const bob = celebrating ? Math.abs(Math.sin(frame / 5)) * -18 : Math.sin(frame / 5) * 4;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y + bob,
        width: 216 * scale,
        height: 360 * scale,
        filter: "drop-shadow(0 14px 12px rgba(0,0,0,0.42))",
        overflow: "hidden",
      }}
    >
      <Img
        src={staticFile("purplehat/mascot-sprites-alpha.png")}
        style={{
          position: "absolute",
          width: 216 * scale * 5,
          height: 360 * scale * 2,
          left: -cells.col * 216 * scale,
          top: -cells.row * 360 * scale,
          maxWidth: "none",
        }}
      />
    </div>
  );
};

const Progress: React.FC<{ label: string; value: number; count: string }> = ({
  label,
  value,
  count,
}) => (
  <div style={{ width: "100%" }}>
    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10 }}>
      <PixelText size={15} wide color={C.gold}>{label}</PixelText>
      <PixelText size={15} color={C.ivory}>{count}</PixelText>
    </div>
    <div style={{ height: 18, border: `3px solid ${C.ivory}`, background: "rgba(18,8,31,0.72)", padding: 3 }}>
      <div style={{ height: "100%", width: `${value}%`, background: `linear-gradient(90deg, ${C.violet}, ${C.lavender}, ${C.gold})`, boxShadow: `0 0 14px ${C.lavender}` }} />
    </div>
  </div>
);

const LevelUp: React.FC<{ show: boolean; title: string; rows: string[]; badge: string }> = ({ show, title, rows, badge }) => {
  const frame = useCurrentFrame();
  const opacity = show ? 1 : 0;
  const burst = 1 + Math.sin(frame / 2) * 0.035;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", opacity }}>
      <div style={{ position: "absolute", width: 900 * burst, height: 900 * burst, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,209,102,0.56) 0%, rgba(124,58,237,0.18) 35%, transparent 67%)" }} />
      <div style={{ width: 850, padding: "42px 48px", background: "rgba(25,10,45,0.94)", border: `5px solid ${C.gold}`, boxShadow: `0 0 0 10px ${C.plum}, 0 0 70px rgba(255,209,102,0.58)` }}>
        <PixelText size={25} wide color={C.gold} style={{ textAlign: "center", marginBottom: 18 }}>LEVEL UP!</PixelText>
        <PixelText size={46} color={C.ivory} style={{ textAlign: "center", marginBottom: 30 }}>{title}</PixelText>
        {rows.map((row) => <PixelText key={row} size={20} color={C.lavender} style={{ padding: "8px 0" }}>✦ {row}</PixelText>)}
        <div style={{ marginTop: 28, display: "inline-block", padding: "12px 17px", border: `3px solid ${C.gold}`, color: C.gold, background: C.ink }}>
          <PixelText size={16} color={C.gold}>{badge}</PixelText>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const PURPLEHAT_PIXEL_REEL_FRAMES = 840;

export const PurpleHatPixelReel: React.FC = () => {
  const frame = useCurrentFrame();
  const scene = frame < 330 ? 0 : frame < 570 ? 1 : 2;
  const local = scene === 0 ? frame : scene === 1 ? frame - 330 : frame - 570;
  const level1 = frame >= 210 && frame < 330;
  const level2 = frame >= 450 && frame < 570;
  const cta = frame >= 690;
  const title = scene === 0 ? "WORLD 1 · PLAN" : scene === 1 ? "WORLD 2 · BUILD" : "WORLD 3 · SHOWTIME";
  const image = scene === 0 ? "purplehat/world-plan.png" : scene === 1 ? "purplehat/world-build.png" : "purplehat/world-showtime.png";
  const bar = clamp((local - 30) / 150) * 100;

  return (
    <AbsoluteFill style={{ background: C.ink, overflow: "hidden" }}>
      <World src={image} dim={scene === 2 ? 0.18 : 0.28} />
      <div style={{ position: "absolute", top: 88, left: 64, right: 64, opacity: level1 || level2 || cta ? 0 : 1 }}>
        <PixelText size={20} wide color={C.gold}>{title}</PixelText>
        <PixelText size={58} style={{ marginTop: 18 }}>{scene === 0 ? "THE MOMENT\nSTARTS HERE" : scene === 1 ? "IDEAS BECOME\nEXPERIENCE" : "EVERY DETAIL\nIN ITS PLACE"}</PixelText>
      </div>
      {scene === 0 && <Mascot x={Math.min(650, 50 + local * 3.2)} y={1230} scale={1.05} role={local > 145 ? "checklist" : "walk"} />}
      {scene === 1 && <Mascot x={540} y={1240} scale={1.05} role="headset" />}
      {scene === 2 && <Mascot x={635} y={1215} scale={1.12} role={local > 80 ? "trophy" : "camera"} />}
      {!level1 && !level2 && !cta && <div style={{ position: "absolute", left: 64, right: 64, bottom: 105 }}><Progress label={scene === 0 ? "VISION LOCKED" : scene === 1 ? "SHOW BUILD" : "MOMENT: LIVE"} value={bar} count={scene === 0 ? "01/03" : scene === 1 ? "02/03" : "03/03"} /></div>}
      <LevelUp show={level1} title="EVENT STRATEGY" rows={["Creative direction", "Venue planning", "Run of show"]} badge="ONE CLEAR PLAN" />
      <LevelUp show={level2} title="LIVE PRODUCTION" rows={["Stage + AV", "Spatial design", "Guest journey"]} badge="SHOW READY" />
      <AbsoluteFill style={{ background: C.ink, opacity: cta ? inOut(frame, 690, 22) : 0, alignItems: "center", justifyContent: "center", padding: 74 }}>
        <div style={{ textAlign: "center" }}>
          <PixelText size={28} wide color={C.gold}>MISSION COMPLETE</PixelText>
          <PixelText size={72} color={C.ivory} style={{ marginTop: 55 }}>PURPLEHAT</PixelText>
          <PixelText size={39} color={C.lavender}>EVENTS</PixelText>
          <div style={{ height: 4, background: C.gold, margin: "36px auto", width: 380 }} />
          <PixelText size={25} color={C.ivory}>MAKE THE MOMENT.</PixelText>
          <PixelText size={17} wide color={C.lavender} style={{ marginTop: 30 }}>EXPERIENCES MADE TO BE REMEMBERED</PixelText>
          <div style={{ marginTop: 64, border: `3px solid ${C.gold}`, padding: "18px 24px" }}><PixelText size={21} color={C.gold}>LET'S MAKE YOURS →</PixelText></div>
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", inset: 16, border: `2px solid rgba(255,209,102,${0.16 + Math.sin(frame / 15) * 0.07})`, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};
