import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

/**
 * 16-Bit Super Mario World Video Composition for PurpleHat Events
 * High energy retro arcade experience complete with Multi-World transitions,
 * Mario pixel sprites, ? blocks, coins, level flags, and castle victory!
 */

export const MARIO_WORLD_REEL_FRAMES = 900; // 30 seconds @ 30fps

// Color Tokens for Retro 16-Bit Palette
const C = {
  skyBlue: "#5c94fc",
  undergroundBg: "#0f0826",
  sunsetBg: "#fc7460",
  castleBg: "#180e29",
  grassGreen: "#00a800",
  grassDark: "#006800",
  dirtBrown: "#c84c0c",
  brickRed: "#b84418",
  coinGold: "#f8d820",
  marioRed: "#e40058",
  marioBlue: "#0000bc",
  purpleHat: "#8b5cf6",
  purpleHatDark: "#4c1d95",
  ivory: "#f8f8f8",
  black: "#000000",
};

// --- RETRO PIXEL SPRITES (SVG 16x16 Pixel Grid Scaling) ---

/** 16-Bit Mario Pixel Sprite Component */
const MarioSprite: React.FC<{
  action?: "run" | "jump" | "flag" | "victory";
  scale?: number;
  hasHat?: boolean;
}> = ({ action = "run", scale = 5, hasHat = true }) => {
  const frame = useCurrentFrame();

  const runStep = Math.floor((frame / 4) % 3);
  const isJumping = action === "jump";
  const isVictory = action === "victory";

  const hatColor = hasHat ? C.purpleHat : C.marioRed;

  return (
    <svg
      width={16 * scale}
      height={16 * scale}
      viewBox="0 0 16 16"
      style={{
        imageRendering: "pixelated",
        filter: "drop-shadow(4px 4px 0px rgba(0,0,0,0.5))",
      }}
    >
      {/* Hat */}
      <rect x="3" y="1" width="6" height="1" fill={hatColor} />
      <rect x="2" y="2" width="9" height="1" fill={hatColor} />

      {/* Face & Hair */}
      <rect x="2" y="3" width="3" height="1" fill="#8c5200" />
      <rect x="5" y="3" width="2" height="1" fill="#fce0a8" />
      <rect x="7" y="3" width="1" height="1" fill="#000000" />
      <rect x="8" y="3" width="2" height="1" fill="#fce0a8" />
      <rect x="2" y="4" width="1" height="2" fill="#8c5200" />
      <rect x="3" y="4" width="1" height="1" fill="#fce0a8" />
      <rect x="4" y="4" width="3" height="1" fill="#8c5200" />
      <rect x="7" y="4" width="4" height="1" fill="#fce0a8" />
      <rect x="3" y="5" width="2" height="1" fill="#8c5200" />
      <rect x="5" y="5" width="5" height="1" fill="#fce0a8" />

      {/* Mustache */}
      <rect x="6" y="5" width="4" height="1" fill="#000000" />

      {/* Shirt & Overalls Body */}
      {!isVictory ? (
        <>
          <rect x="3" y="6" width="6" height="1" fill={hatColor} />
          <rect x="2" y="7" width="8" height="1" fill={hatColor} />
          <rect x="1" y="8" width="10" height="1" fill={hatColor} />

          {/* Overalls */}
          <rect x="4" y="9" width="4" height="3" fill={C.marioBlue} />
          <rect x="3" y="9" width="1" height="2" fill={C.marioBlue} />
          <rect x="8" y="9" width="1" height="2" fill={C.marioBlue} />
          <rect x="4" y="9" width="1" height="1" fill={C.coinGold} />
          <rect x="7" y="9" width="1" height="1" fill={C.coinGold} />
        </>
      ) : (
        /* Victory pose arms raised */
        <>
          <rect x="1" y="4" width="2" height="4" fill={hatColor} />
          <rect x="9" y="4" width="2" height="4" fill={hatColor} />
          <rect x="3" y="6" width="6" height="3" fill={C.marioBlue} />
          <rect x="4" y="9" width="4" height="3" fill={C.marioBlue} />
        </>
      )}

      {/* Legs & Shoes */}
      {isJumping ? (
        <>
          <rect x="1" y="11" width="3" height="2" fill={C.marioBlue} />
          <rect x="8" y="12" width="4" height="2" fill="#8c5200" />
        </>
      ) : runStep === 1 ? (
        <>
          <rect x="2" y="12" width="3" height="2" fill="#8c5200" />
          <rect x="7" y="12" width="3" height="2" fill="#8c5200" />
        </>
      ) : (
        <>
          <rect x="3" y="12" width="3" height="3" fill="#8c5200" />
          <rect x="7" y="12" width="3" height="3" fill="#8c5200" />
        </>
      )}
    </svg>
  );
};

/** 16-Bit Question ? Block */
const QuestionBlock: React.FC<{ scale?: number; hit?: boolean }> = ({
  scale = 5,
  hit = false,
}) => {
  const frame = useCurrentFrame();
  const bounce = hit ? Math.sin(frame / 2) * -8 : 0;
  const pulse = Math.floor((frame / 6) % 2);

  return (
    <div
      style={{
        width: 16 * scale,
        height: 16 * scale,
        transform: `translateY(${bounce}px)`,
        imageRendering: "pixelated",
      }}
    >
      <svg width={16 * scale} height={16 * scale} viewBox="0 0 16 16">
        <rect
          x="0"
          y="0"
          width="16"
          height="16"
          fill={hit ? "#8c5200" : C.coinGold}
        />
        <rect x="1" y="1" width="14" height="14" fill={hit ? "#c84c0c" : "#e49810"} />
        <rect x="2" y="2" width="12" height="12" fill={hit ? "#683000" : pulse ? C.coinGold : "#fcb818"} />

        {!hit ? (
          <>
            <rect x="6" y="4" width="4" height="1" fill="#000" />
            <rect x="5" y="5" width="2" height="2" fill="#000" />
            <rect x="9" y="5" width="2" height="2" fill="#000" />
            <rect x="7" y="7" width="2" height="2" fill="#000" />
            <rect x="7" y="10" width="2" height="2" fill="#000" />
          </>
        ) : (
          <>
            <rect x="3" y="3" width="2" height="2" fill="#000" />
            <rect x="11" y="3" width="2" height="2" fill="#000" />
            <rect x="3" y="11" width="2" height="2" fill="#000" />
            <rect x="11" y="11" width="2" height="2" fill="#000" />
          </>
        )}
      </svg>
    </div>
  );
};

/** 16-Bit Brick Block */
const BrickBlock: React.FC<{ scale?: number }> = ({ scale = 5 }) => (
  <svg
    width={16 * scale}
    height={16 * scale}
    viewBox="0 0 16 16"
    style={{ imageRendering: "pixelated" }}
  >
    <rect x="0" y="0" width="16" height="16" fill="#000000" />
    <rect x="1" y="1" width="14" height="14" fill={C.brickRed} />
    <rect x="1" y="5" width="14" height="1" fill="#000000" />
    <rect x="1" y="10" width="14" height="1" fill="#000000" />
    <rect x="7" y="1" width="1" height="4" fill="#000000" />
    <rect x="11" y="6" width="1" height="4" fill="#000000" />
    <rect x="4" y="11" width="1" height="4" fill="#000000" />
  </svg>
);

/** 16-Bit Spinning Coin */
const CoinSprite: React.FC<{ scale?: number }> = ({ scale = 4 }) => {
  const frame = useCurrentFrame();
  const step = Math.floor((frame / 4) % 4);
  const widths = [8, 6, 2, 6];
  const w = widths[step];
  const offX = (16 - w) / 2;

  return (
    <svg
      width={16 * scale}
      height={16 * scale}
      viewBox="0 0 16 16"
      style={{ imageRendering: "pixelated" }}
    >
      <rect x={offX} y="3" width={w} height="10" fill="#000000" />
      <rect x={offX + 1} y="4" width={w - 2} height="8" fill={C.coinGold} />
      <rect x={offX + 2} y="5" width={Math.max(1, w - 4)} height="6" fill="#ffffff" />
    </svg>
  );
};

/** 16-Bit Green Warp Pipe */
const PipeSprite: React.FC<{ height?: number; scale?: number }> = ({
  height = 120,
  scale = 5,
}) => (
  <div style={{ display: "flex", flexDirection: "column", alignItems: "center" }}>
    <svg width={20 * scale} height={8 * scale} viewBox="0 0 20 8">
      <rect x="0" y="0" width="20" height="8" fill="#000000" />
      <rect x="1" y="1" width="18" height="6" fill={C.grassGreen} />
      <rect x="3" y="1" width="3" height="6" fill="#80d010" />
      <rect x="14" y="1" width="4" height="6" fill={C.grassDark} />
    </svg>
    <svg width={16 * scale} height={height} viewBox="0 0 16 20" preserveAspectRatio="none">
      <rect x="0" y="0" width="16" height="20" fill="#000000" />
      <rect x="1" y="0" width="14" height="20" fill={C.grassGreen} />
      <rect x="2" y="0" width="2" height="20" fill="#80d010" />
      <rect x="11" y="0" width="4" height="20" fill={C.grassDark} />
    </svg>
  </div>
);

/** 16-Bit Castle & PurpleHat Flag */
const CastleSprite: React.FC<{ flagRaised?: boolean }> = ({ flagRaised = false }) => {
  const frame = useCurrentFrame();
  const flagY = flagRaised ? interpolate(frame % 90, [0, 90], [80, 10]) : 80;

  return (
    <div style={{ position: "relative", width: 360, height: 320 }}>
      <div
        style={{
          position: "absolute",
          top: 10,
          left: 175,
          width: 8,
          height: 140,
          background: C.ivory,
          border: "2px solid #000",
        }}
      >
        <div
          style={{
            position: "absolute",
            top: -12,
            left: -4,
            width: 12,
            height: 12,
            borderRadius: "50%",
            background: C.coinGold,
            border: "2px solid #000",
          }}
        />
        <div
          style={{
            position: "absolute",
            top: flagY,
            left: 8,
            width: 65,
            height: 40,
            background: `linear-gradient(135deg, ${C.purpleHat}, ${C.purpleHatDark})`,
            border: "3px solid #000",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "4px 4px 0px rgba(0,0,0,0.4)",
          }}
        >
          <span
            style={{
              fontFamily: "monospace",
              fontSize: 10,
              fontWeight: 900,
              color: C.coinGold,
            }}
          >
            PHE
          </span>
        </div>
      </div>

      <svg width="360" height="200" viewBox="0 0 72 40" style={{ position: "absolute", bottom: 0, imageRendering: "pixelated" }}>
        <rect x="0" y="0" width="72" height="40" fill="#000000" />
        <rect x="2" y="2" width="68" height="36" fill="#707070" />
        <rect x="4" y="2" width="10" height="8" fill="#404040" />
        <rect x="20" y="2" width="10" height="8" fill="#404040" />
        <rect x="36" y="2" width="10" height="8" fill="#404040" />
        <rect x="52" y="2" width="10" height="8" fill="#404040" />
        <rect x="28" y="20" width="16" height="18" fill="#000000" />
      </svg>
    </div>
  );
};

// --- TOP HUD BAR ---
const RetroHUD: React.FC<{ score: number; coins: number; world: string; time: number }> = ({
  score,
  coins,
  world,
  time,
}) => (
  <div
    style={{
      position: "absolute",
      top: 50,
      left: 60,
      right: 60,
      zIndex: 100,
      display: "flex",
      justifyContent: "space-between",
      fontFamily: "monospace",
      fontWeight: 900,
      fontSize: 28,
      color: C.ivory,
      textShadow: "4px 4px 0px #000000, 0 0 12px rgba(0,0,0,0.8)",
      letterSpacing: "0.08em",
    }}
  >
    <div>
      <div style={{ color: C.purpleHat, fontSize: 22 }}>MARIO</div>
      <div>{String(score).padStart(6, "0")}</div>
    </div>

    <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
      <CoinSprite scale={2.5} />
      <span style={{ color: C.coinGold }}>×{String(coins).padStart(2, "0")}</span>
    </div>

    <div>
      <div style={{ color: C.purpleHat, fontSize: 22 }}>WORLD</div>
      <div style={{ color: C.coinGold }}>{world}</div>
    </div>

    <div>
      <div style={{ color: C.purpleHat, fontSize: 22 }}>TIME</div>
      <div>{String(Math.max(0, time)).padStart(3, "0")}</div>
    </div>
  </div>
);

// --- LEVEL UP POPUP BANNER ---
const LevelUpCard: React.FC<{ show: boolean; title: string; subtitle: string; badge: string }> = ({
  show,
  title,
  subtitle,
  badge,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  
  if (!show) return null;

  const spr = spring({ frame, fps, config: { damping: 12 } });

  return (
    <div
      style={{
        position: "absolute",
        top: 320,
        left: 50,
        right: 50,
        zIndex: 90,
        transform: `scale(${spr})`,
        background: "rgba(15, 8, 38, 0.95)",
        border: `6px solid ${C.coinGold}`,
        boxShadow: `0 0 0 12px ${C.purpleHatDark}, 0 20px 60px rgba(0,0,0,0.8)`,
        padding: "36px 40px",
        textAlign: "center",
      }}
    >
      <div
        style={{
          fontFamily: "monospace",
          fontSize: 24,
          fontWeight: 900,
          color: C.coinGold,
          letterSpacing: "0.15em",
          marginBottom: 16,
          textShadow: "3px 3px 0px #000",
        }}
      >
        ★ EVENT STAGE UNLOCKED ★
      </div>

      <div
        style={{
          fontFamily: "monospace",
          fontSize: 44,
          fontWeight: 900,
          color: C.ivory,
          lineHeight: 1.1,
          marginBottom: 20,
          textShadow: "4px 4px 0px #000",
        }}
      >
        {title}
      </div>

      <div
        style={{
          fontFamily: "monospace",
          fontSize: 22,
          color: "#b69cff",
          marginBottom: 28,
        }}
      >
        {subtitle}
      </div>

      <div
        style={{
          display: "inline-block",
          padding: "10px 24px",
          background: C.purpleHat,
          border: `3px solid ${C.coinGold}`,
          color: C.ivory,
          fontFamily: "monospace",
          fontSize: 18,
          fontWeight: 900,
        }}
      >
        {badge}
      </div>
    </div>
  );
};

// --- MAIN MARIO WORLD REEL COMPONENT ---
export const MarioWorldReel: React.FC = () => {
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();

  const stage = frame < 240 ? 0 : frame < 480 ? 1 : frame < 700 ? 2 : 3;
  const localFrame = stage === 0 ? frame : stage === 1 ? frame - 240 : stage === 2 ? frame - 480 : frame - 700;

  const showPopup1 = frame >= 140 && frame < 240;
  const showPopup2 = frame >= 380 && frame < 480;
  const showPopup3 = frame >= 600 && frame < 700;
  const showVictory = frame >= 770;

  const score = Math.min(999990, Math.floor(frame * 1110));
  const coins = Math.min(99, Math.floor(frame / 9));
  const worldName = stage === 0 ? "1-1" : stage === 1 ? "1-2" : stage === 2 ? "1-3" : "1-4";
  const timer = Math.max(0, 300 - Math.floor(frame / 3));

  const bgGradient =
    stage === 0
      ? `linear-gradient(180deg, ${C.skyBlue} 0%, #a0c4ff 70%, ${C.grassGreen} 70%)`
      : stage === 1
      ? `linear-gradient(180deg, ${C.undergroundBg} 0%, #1c103f 80%, #35155d 100%)`
      : stage === 2
      ? `linear-gradient(180deg, ${C.sunsetBg} 0%, #f9a826 60%, ${C.purpleHatDark} 100%)`
      : `linear-gradient(180deg, ${C.castleBg} 0%, #2b0938 70%, ${C.dirtBrown} 100%)`;

  const marioX = stage === 3 ? Math.min(650, 100 + localFrame * 4.5) : (localFrame * 4.2) % (width + 100) - 50;
  const isJumping = (stage === 0 && localFrame > 60 && localFrame < 100) || (stage === 1 && localFrame > 80 && localFrame < 120);
  const marioY = isJumping ? 1220 - Math.sin(((localFrame % 40) / 40) * Math.PI) * 180 : 1220;

  return (
    <AbsoluteFill style={{ background: bgGradient, overflow: "hidden" }}>
      {/* CRT Scanline Overlay */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          zIndex: 80,
          pointerEvents: "none",
          backgroundImage: "repeating-linear-gradient(0deg, rgba(0,0,0,0.15), rgba(0,0,0,0.15) 2px, transparent 2px, transparent 4px)",
        }}
      />

      {/* TOP HUD BAR */}
      <RetroHUD score={score} coins={coins} world={worldName} time={timer} />

      {/* STAGE 0: WORLD 1-1 OVERWORLD */}
      {stage === 0 && (
        <>
          <div style={{ position: "absolute", top: 180, left: 100 - frame * 0.5, opacity: 0.9 }}>
            <div style={{ width: 140, height: 40, background: C.ivory, borderRadius: 20 }} />
          </div>
          <div style={{ position: "absolute", top: 240, left: 600 - frame * 0.8, opacity: 0.9 }}>
            <div style={{ width: 180, height: 50, background: C.ivory, borderRadius: 25 }} />
          </div>

          <div style={{ position: "absolute", top: 980, left: 240, display: "flex", gap: 0 }}>
            <BrickBlock scale={6} />
            <QuestionBlock scale={6} hit={localFrame > 80} />
            <BrickBlock scale={6} />
            <QuestionBlock scale={6} />
            <BrickBlock scale={6} />
          </div>

          {localFrame > 80 && (
            <div
              style={{
                position: "absolute",
                top: 860 - Math.sin((localFrame - 80) / 10) * 30,
                left: 330,
                zIndex: 40,
              }}
            >
              <div
                style={{
                  width: 50,
                  height: 50,
                  background: C.purpleHat,
                  border: `4px solid ${C.coinGold}`,
                  borderRadius: "50%",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: `0 0 20px ${C.purpleHat}`,
                  color: C.coinGold,
                  fontSize: 24,
                  fontWeight: 900,
                }}
              >
                ★
              </div>
            </div>
          )}

          <div style={{ position: "absolute", bottom: 200, right: 120 }}>
            <PipeSprite height={160} scale={6} />
          </div>
        </>
      )}

      {/* STAGE 1: WORLD 1-2 UNDERGROUND STAGE */}
      {stage === 1 && (
        <>
          <div style={{ position: "absolute", top: 120, left: 0, right: 0, display: "flex", flexWrap: "wrap" }}>
            {Array.from({ length: 12 }).map((_, i) => (
              <BrickBlock key={i} scale={6} />
            ))}
          </div>

          <div style={{ position: "absolute", bottom: 200, left: 100, right: 100, display: "flex", justifyContent: "space-between", alignItems: "flex-end", height: 300, opacity: 0.3 }}>
            {Array.from({ length: 16 }).map((_, i) => {
              const h = Math.abs(Math.sin((frame + i * 10) / 8)) * 260 + 40;
              return (
                <div
                  key={i}
                  style={{
                    width: 35,
                    height: h,
                    background: `linear-gradient(0deg, ${C.purpleHatDark}, ${C.purpleHat}, ${C.coinGold})`,
                  }}
                />
              );
            })}
          </div>

          <div
            style={{
              position: "absolute",
              top: 1020,
              left: 150 + Math.sin(localFrame / 20) * 120,
              display: "flex",
            }}
          >
            <BrickBlock scale={6} />
            <BrickBlock scale={6} />
            <BrickBlock scale={6} />
          </div>
        </>
      )}

      {/* STAGE 2: WORLD 1-3 SKY CANOPY */}
      {stage === 2 && (
        <>
          <div style={{ position: "absolute", top: 1050, left: 80, display: "flex" }}>
            <BrickBlock scale={6} />
            <QuestionBlock scale={6} hit />
            <BrickBlock scale={6} />
          </div>
          <div style={{ position: "absolute", top: 920, left: 500, display: "flex" }}>
            <QuestionBlock scale={6} />
            <QuestionBlock scale={6} />
          </div>

          <div style={{ position: "absolute", top: 700, left: 120, display: "flex", gap: 32 }}>
            {"PURPLEHAT".split("").map((char, i) => (
              <div key={i} style={{ textAlign: "center" }}>
                <CoinSprite scale={3.5} />
                <div style={{ fontFamily: "monospace", fontSize: 20, color: C.coinGold, fontWeight: 900, marginTop: 6 }}>
                  {char}
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {/* STAGE 3: WORLD 1-4 CASTLE & VICTORY */}
      {stage === 3 && (
        <>
          <div style={{ position: "absolute", bottom: 200, right: 80 }}>
            <CastleSprite flagRaised={showVictory} />
          </div>

          {showVictory && (
            <div style={{ position: "absolute", top: 250, left: 200 }}>
              <div style={{ fontSize: 60 }}>✨ 🎆 ✨</div>
            </div>
          )}
        </>
      )}

      {/* MARIO PLAYER SPRITE */}
      <div
        style={{
          position: "absolute",
          left: marioX,
          top: marioY,
          zIndex: 60,
        }}
      >
        <MarioSprite
          action={isJumping ? "jump" : showVictory ? "victory" : "run"}
          scale={6}
          hasHat={true}
        />
      </div>

      {/* PIXEL GROUND FLOOR */}
      <div
        style={{
          position: "absolute",
          bottom: 0,
          left: 0,
          right: 0,
          height: 200,
          background: stage === 1 ? "#35155d" : C.dirtBrown,
          borderTop: `16px solid ${stage === 1 ? C.purpleHat : C.grassGreen}`,
          boxShadow: "inset 0 10px 0 rgba(0,0,0,0.3)",
        }}
      />

      {/* LEVEL UP POPUPS */}
      <LevelUpCard
        show={showPopup1}
        title="CONCEPT & DIRECTION"
        subtitle="World 1-1 Cleared • Vision & Strategy Locked"
        badge="+1,000 EVENT POINTS"
      />
      <LevelUpCard
        show={showPopup2}
        title="LIVE STAGE & AV PRODUCTION"
        subtitle="World 1-2 Cleared • Stage, AV & Spatial Built"
        badge="+2,500 EVENT POINTS"
      />
      <LevelUpCard
        show={showPopup3}
        title="LUXURY GALAS & EXPERIENCES"
        subtitle="World 1-3 Cleared • Every Detail Mastered"
        badge="+5,000 EVENT POINTS"
      />

      {/* FINAL VICTORY END CARD */}
      {showVictory && (
        <AbsoluteFill
          style={{
            zIndex: 200,
            background: "rgba(12, 6, 28, 0.96)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            padding: 60,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontFamily: "monospace",
              fontSize: 28,
              fontWeight: 900,
              color: C.coinGold,
              letterSpacing: "0.2em",
              marginBottom: 30,
              textShadow: "4px 4px 0px #000",
            }}
          >
            ★ MISSION ACCOMPLISHED ★
          </div>

          <div
            style={{
              fontFamily: "monospace",
              fontSize: 64,
              fontWeight: 900,
              color: C.ivory,
              lineHeight: 1.1,
              marginBottom: 16,
              textShadow: "6px 6px 0px #000, 0 0 30px rgba(139, 92, 246, 0.8)",
            }}
          >
            PURPLEHAT
          </div>

          <div
            style={{
              fontFamily: "monospace",
              fontSize: 40,
              fontWeight: 900,
              color: C.purpleHat,
              letterSpacing: "0.3em",
              marginBottom: 40,
            }}
          >
            EVENTS
          </div>

          <div
            style={{
              width: 320,
              height: 6,
              background: C.coinGold,
              marginBottom: 40,
              boxShadow: `0 0 15px ${C.coinGold}`,
            }}
          />

          <div
            style={{
              fontFamily: "monospace",
              fontSize: 26,
              color: C.ivory,
              fontWeight: 800,
              marginBottom: 20,
            }}
          >
            THANK YOU PLAYER!
          </div>

          <div
            style={{
              fontFamily: "monospace",
              fontSize: 22,
              color: "#b69cff",
              maxWidth: 700,
              lineHeight: 1.5,
              marginBottom: 50,
            }}
          >
            YOUR NEXT EVENT IS READY FOR WORLD 1-1.
            <br />
            EXPERIENCES MADE TO BE REMEMBERED.
          </div>

          <div
            style={{
              padding: "20px 40px",
              border: `5px solid ${C.coinGold}`,
              background: C.purpleHatDark,
              color: C.coinGold,
              fontFamily: "monospace",
              fontSize: 24,
              fontWeight: 900,
              boxShadow: "6px 6px 0px #000",
            }}
          >
            START YOUR WORLD NOW →
          </div>
        </AbsoluteFill>
      )}

      {/* OUTER PIXEL BORDER */}
      <div
        style={{
          position: "absolute",
          inset: 16,
          border: `4px solid ${C.coinGold}`,
          pointerEvents: "none",
          zIndex: 150,
        }}
      />
    </AbsoluteFill>
  );
};
