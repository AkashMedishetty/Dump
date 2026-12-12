import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { FontGate } from "./fonts";
import { Counter } from "./Counter";
import { DRIFT, GRADE, GradeDefs } from "./Grade";
import { Grain } from "./Grain";
import { SpeedRamp, punchFor } from "./SpeedRamp";
import { Hook, LogoLine, Payoff, StatSlate, TeamLine } from "./components/Type";
import { PheLogoFrame } from "./phe/PheLogoFrame";
import { bedSrc, focusOf, footageSrc, resolveBlender } from "./assets";
import { logoLayout } from "./layout";
import {
  FPS,
  HOOK_FROM,
  HOOK_TO,
  LOGO_FRAME,
  LOGO_SPEED,
  PAYOFF_FRAME,
  PORTAL_FLASHES,
  SHOTS,
  STAT_LINES,
  TEAM_FROM,
  TEAM_TO,
  TOTAL_FRAMES,
  WHITE,
  pickShots,
  shotAt,
  type PickSegment,
  type Shot,
} from "./Timeline";

/**
 * The film: 14 shots, 810 frames, one timeline, two shapes.
 *
 * The picture is assembled, not authored: Blender renders the studio world as one
 * continuous camera per section, the proxies are cut by `picks.json`, and this
 * file decides only what shows where. Every shot lives in its own `<Sequence>`,
 * so a shot can be replaced - a slate by a plate, a plate by the real render -
 * without touching anything else, and without the two masters drifting apart.
 *
 * ## What is Blender's and what is Remotion's
 *
 * The treatment splits the work deliberately: Blender owns the studio, the tear,
 * the field of tickets and the stat portals (it can hold the light and the
 * shutter of one camera across a whole section); Remotion owns the cut, the
 * footage, the counter, the type and the grain. Transitions that are motivated
 * by a real object - the red scan line into the first scan, the CINEMA TICKET
 * wall into a 3D ticket, the passer-by that wipes back to white - are in the
 * plates, so the assembly cuts on the beat and lets the plates carry the move.
 *
 * ## The slates
 *
 * Until a plate exists this shows a slate: the shot number, what the shot is,
 * and the file that would replace it. Black would be indistinguishable from a
 * broken render, and a slate is what an edit actually looks like the day before
 * the last plates land.
 */

const FILL: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover" };

/** A slate for a shot that has no plate yet. Small grey type on the studio white. */
const Slate: React.FC<{ shot: Shot; portrait: boolean }> = ({ shot, portrait }) => {
  const { width, height } = useVideoConfig();
  const size = portrait ? width * 0.021 : width * 0.013;
  const nn = String(shot.blender ?? shot.id).padStart(2, "0");
  return (
    <AbsoluteFill style={{ backgroundColor: WHITE }}>
      <div
        style={{
          position: "absolute",
          left: portrait ? width * 0.075 : width * 0.06,
          bottom: portrait ? height * 0.3 : height * 0.16,
          maxWidth: portrait ? width * 0.72 : width * 0.5,
          fontFamily: "Inter, Helvetica Neue, Arial, sans-serif",
          color: "#8A8A86",
          fontSize: size,
          fontWeight: 500,
          letterSpacing: "0.01em",
          lineHeight: 1.32,
        }}
      >
        <div style={{ letterSpacing: "0.16em", textTransform: "uppercase", marginBottom: size * 0.6 }}>
          Shot {nn}
        </div>
        {shot.name}
        <div style={{ opacity: 0.7, marginTop: size * 0.8 }}>
          renders/shots/shot{nn}_{portrait ? "9x16" : "16x9"}.mp4
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** A Blender plate - the section render if it exists, else its styleframe, else a slate. */
const Plate: React.FC<{ shot: Shot; portrait: boolean }> = ({ shot, portrait }) => {
  const resolved = shot.blender ? resolveBlender(shot.blender, portrait) : null;
  const declared = shot.plate ? { src: staticFile(shot.plate), transparent: false } : null;
  const plate = declared ?? resolved;
  if (!plate) return <Slate shot={shot} portrait={portrait} />;
  const trim = shot.plateFrom ?? 0;
  if (plate.src.endsWith(".png")) return <Img src={plate.src} style={FILL} />;
  return (
    <OffthreadVideo
      src={plate.src}
      muted
      trimBefore={trim > 0 ? trim : undefined}
      // The tear and the barcode run at 1.35x: see PLATE_RATE in the timeline.
      playbackRate={shot.rate ?? 1}
      // `transparent` is what makes a ProRes 4444 plate composite instead of
      // painting black over the footage underneath it - the stat portals are a
      // holdout, and without this the three flashes would never be seen.
      transparent={plate.transparent}
      style={FILL}
    />
  );
};

/**
 * One cut of footage: its speed ramp, its crop, the shared grade and the drift.
 * Every cut of picture in the film goes through here, flashes included, so no
 * cut can be graded differently by accident.
 */
const Cut: React.FC<{ seg: PickSegment; portrait: boolean }> = ({ seg, portrait }) => (
  <SpeedRamp
    src={footageSrc(seg.clip)}
    in_s={seg.in_s}
    durationInFrames={seg.frames}
    ramp={seg.ramp}
    focus={focusOf(seg)}
    punch={punchFor(seg.punch, portrait)}
    filter={GRADE}
    zoom={DRIFT}
    dark={seg.dark}
  />
);

/**
 * Shot 9's real-footage flashes. They are mounted *before* the plate in the same
 * sequence, so each one is only ever visible through the portal Blender held
 * transparent for it - the plate is the picture, and these are what is behind
 * it. One flash per portal, at the portal's own timing, not the beat's.
 */
const PortalFlashes: React.FC<{ portrait: boolean; base: number }> = ({ portrait, base }) => (
  <>
    {PORTAL_FLASHES.map((flash) => {
      const seg = pickShots(flash.slot)?.segments[0];
      if (!seg) return null;
      // `base` is the plate's own sequence start. Remotion nests Sequences, so a
      // flash mounted inside shot 9's sequence has to be placed relative to that
      // sequence, not in absolute frames - `from={flash.from}` here would put a
      // 15.8 s flash at 31.4 s and nothing would ever be seen through a portal.
      const from = flash.from - base;
      if (from < 0) return null;
      return (
        <Sequence key={flash.slot} from={from} durationInFrames={flash.to - flash.from} name={flash.what}>
          <Cut seg={seg} portrait={portrait} />
        </Sequence>
      );
    })}
  </>
);

/**
 * A footage shot: its cuts, in order, each on its own ramp, in its own sequence.
 * The cuts' lengths come from `picks.json` - the same frames the picker snapped
 * to the measured grid - so the picture can never be cut a frame off the music.
 */
const Footage: React.FC<{ slot: number; portrait: boolean }> = ({ slot, portrait }) => {
  const pick = pickShots(slot);
  if (!pick) return null;
  let at = 0;
  const cuts = pick.segments.map((seg) => {
    const from = at;
    at += seg.frames;
    return (
      <Sequence key={seg.index} from={from} durationInFrames={seg.frames} name={`${seg.clip} (cut ${seg.index})`}>
        <Cut seg={seg} portrait={portrait} />
      </Sequence>
    );
  });
  return <AbsoluteFill style={{ backgroundColor: "#000" }}>{cuts}</AbsoluteFill>;
};

/**
 * The mark, draw-dropping, with the line under it.
 *
 * Mounted inside shot 12's own sequence, so its local frame is the logo's frame:
 * no offset to keep in sync. `LOGO_SPEED` is arithmetic, not taste - the preset
 * lands its three dots at t = 2.55, 2.95 and 3.35 s, and 3.35 x 30 / 3.35 = 30
 * frames, so the third dot lands 1.0 s into the shot, on frame 786 (26.2 s).
 * The mark then holds, complete and sharp, to the end of the reel at 27.0 s -
 * no fade to white.
 */
const Logo: React.FC<{ portrait: boolean }> = ({ portrait }) => {
  const local = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const { markHeight } = logoLayout({ width, height, portrait });
  return (
    <AbsoluteFill
      style={{
        backgroundColor: WHITE,
        justifyContent: "center",
        alignItems: "center",
        flexDirection: "column",
        gap: width * 0.018,
      }}
    >
      {/* The mark is sized by *width* - 46% of the frame in 9:16, 28% in 16:9 -
          and its height follows from the drawing's own aspect (the mark's viewBox
          is 438.99 x 159.84, so 2.747 : 1). Sizing it by height was the bug: at
          0.42 x width as a height the mark drew 1,248 px wide and ran off both
          edges. */}
      <PheLogoFrame
        layout="mark"
        variant="twotone"
        color="#2A0D6E"
        dotColor="#2563EB"
        size={`${Math.round(markHeight)}px`}
        frame={local}
        fps={FPS}
        speed={LOGO_SPEED}
      />
      <LogoLine portrait={portrait} />
    </AbsoluteFill>
  );
};

export const Reel: React.FC<{ muted?: boolean }> = ({ muted = true }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const portrait = height > width;
  const shot = shotAt(frame);
  const stat = STAT_LINES.find((s) => frame >= s.from && frame < s.to);

  return (
    <FontGate>
      <AbsoluteFill style={{ backgroundColor: WHITE }}>
        {/* The grade's filter declaration. Mounted once, before any footage
            references it. */}
        <GradeDefs />
        {/* The picture. Fourteen sequences, each with its own source of truth. */}
        {SHOTS.map((s) => (
          <Sequence key={s.id} from={s.from} durationInFrames={s.to - s.from} name={`${s.id}. ${s.name}`}>
            {s.source === "blender" ? (
              <>
                {/* Shot 9's portals have real footage behind them. */}
                {s.id === 9 ? <PortalFlashes portrait={portrait} base={s.from} /> : null}
                <Plate shot={s} portrait={portrait} />
              </>
            ) : s.source === "footage" && s.slot !== undefined ? (
              <Footage slot={s.slot} portrait={portrait} />
            ) : s.source === "logo" ? (
              <Logo portrait={portrait} />
            ) : null}
          </Sequence>
        ))}

        {/* The payoff, over the packed hall, from the landing to the logo. */}
        <Sequence from={PAYOFF_FRAME} durationInFrames={LOGO_FRAME - PAYOFF_FRAME} name="9,379 checked in.">
          <Payoff portrait={portrait} />
        </Sequence>

        {/* The type that rides the picture. */}
        <Hook from={HOOK_FROM} to={HOOK_TO} portrait={portrait} />
        <TeamLine from={TEAM_FROM} to={TEAM_TO} portrait={portrait} />
        {stat ? (
          <Sequence key={stat.value} from={stat.from} durationInFrames={stat.to - stat.from} name={stat.value}>
            <StatSlate value={stat.value} label={stat.label} portrait={portrait} />
          </Sequence>
        ) : null}

        {/* The counter, over everything except the grain. */}
        {shot ? <Counter portrait={portrait} /> : null}

        {/* Film grain. Last, so it sits on the type and the counter too - a print
            does not have clean type and dirty picture. */}
        <Grain opacity={0.05} frequency={0.8} blend="overlay" />

        {/* Silent master by default: the deliverable is two files, one of them
            without the bed. The bed fades out over the last 0.5 s, ending at
            27.0. */}
        {muted ? null : (
          <Audio
            src={bedSrc()}
            volume={(f) => {
              const fadeFrom = TOTAL_FRAMES - 15;
              return f <= fadeFrom ? 1 : Math.max(0, 1 - (f - fadeFrom) / 15);
            }}
          />
        )}
      </AbsoluteFill>
    </FontGate>
  );
};
