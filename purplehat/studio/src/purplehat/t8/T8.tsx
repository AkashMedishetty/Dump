import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { fontsReady } from "./fonts";
import { Hud } from "./Hud";
import { S8 } from "./S8";
import { S7 } from "./S7";
import { S6 } from "./S6";
import { S5 } from "./S5";
import { S4 } from "./S4";
import { S3 } from "./S3";
import { S2 } from "./S2";
import { S0, S1 } from "./S10";
import { Doors, Lockup } from "./Finale";
import { AT, C, DROP, LOCK, inExpo, mix, pr } from "./theme";

export { FRAMES as PURPLEHAT_T8_FRAMES } from "./theme";

/** The world at time t (seconds): exactly one scene, plus the S8 → S7 iso tilt. */
const World: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (t < AT(7)) {
    const e = inExpo(pr(t, 1.55, 1.875));
    return (
      <AbsoluteFill style={{ backgroundColor: mix(C.cream, C.ink, e) }}>
        <AbsoluteFill
          style={{
            transform: `perspective(1800px) rotateX(${e * 64}deg) rotateZ(${-e * 38}deg) scale(${1 - e * 0.35}) translateY(${e * 260}px)`,
            opacity: 1 - pr(t, 1.8, 1.875),
          }}
        >
          <S8 t={t} />
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  if (t < AT(6)) return <S7 t={t - AT(7)} />;
  if (t < AT(5)) return <S6 t={t - AT(6)} />;
  if (t < AT(4)) return <S5 t={t - AT(5)} />;
  if (t < AT(3)) return <S4 t={t - AT(4)} />;
  if (t < AT(2)) return <S3 t={t - AT(3)} />;
  if (t < AT(1)) return <S2 t={t - AT(2)} />;
  if (t < AT(0)) return <S1 t={t - AT(1)} />;
  if (t < DROP) return <S0 t={t - AT(0)} />;
  if (t < LOCK) return <Doors t={t - DROP} />;
  return <Lockup t={t - LOCK} />;
};

const SAMPLES = Number(process.env.REMOTION_MB ?? 6);

/** "T–8": the countdown to doors. A seamless loop. */
export const PurpleHatT8: React.FC<{ muted?: boolean }> = ({ muted = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const [handle] = useState(() => delayRender("T8 fonts", { timeoutInMilliseconds: 60000 }));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    fontsReady().then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  if (!ready) return <AbsoluteFill style={{ backgroundColor: C.cream }} />;
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: C.cream }}>
      {SAMPLES > 1 ? (
        <CameraMotionBlur samples={SAMPLES} shutterAngle={180}>
          <World />
        </CameraMotionBlur>
      ) : (
        <World />
      )}
      <Hud t={t} />
      {!muted && <Audio src={staticFile("t8_score.wav")} />}
    </AbsoluteFill>
  );
};
