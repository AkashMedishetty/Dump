import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, staticFile, useCurrentFrame } from "remotion";
import { Grain } from "./Grain";
import { PheLogoFrame } from "./phe/PheLogoFrame";

export const TarangLogoEnd: React.FC = () => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 149], [1.06, 1.16], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: (t: number) => t * t * (3 - 2 * t),
  });
  const LOCKUP_WIDTH = Math.round(1080 * 0.62);
  const LOCKUP_ASPECT = 438.99 / 250.55;
  const LOCKUP_HEIGHT = Math.round(LOCKUP_WIDTH / LOCKUP_ASPECT);
  return (
    <AbsoluteFill style={{ backgroundColor: "#2A0D6E", overflow: "hidden" }}>
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <OffthreadVideo
          src={staticFile("proxy/IMG_0793.mp4")}
          startFrom={Math.round(4 * 30)}
          endAt={Math.round(4 * 30) + 150}
          muted
          style={{
            position: "absolute",
            width: "100%",
            height: "100%",
            objectFit: "cover",
            transform: `scale(${scale})`,
            filter: "blur(14px) brightness(0.55) saturate(0.8)",
          }}
        />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: "#2A0D6E", opacity: 0.82 }} />
      <Grain opacity={0.04} frequency={0.8} blend="overlay" />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div
          style={{
            width: LOCKUP_WIDTH,
            height: LOCKUP_HEIGHT,
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
          }}
        >
          <PheLogoFrame
            layout="primary"
            variant="twotone-reversed"
            color="#F4F1EB"
            dotColor="#2563EB"
            frame={frame}
            background={null}
            size={LOCKUP_HEIGHT}
            fps={30}
            speed={1.0}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export default TarangLogoEnd;
