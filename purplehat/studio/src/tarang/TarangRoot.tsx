import React from "react";
import { Composition } from "remotion";
import { Reel } from "./Reel";
import { TarangLogoEnd } from "./LogoEnd";
import { FPS, TOTAL_FRAMES } from "./Timeline";

/**
 * The four deliverables of the Tarang reel.
 *
 * Two shapes and two sound states, and all four are the *same* component: a
 * silent master and a scored master of the same edit cannot drift, because there
 * is only one edit. Portrait 1080x1920 is the Instagram delivery; landscape
 * 1920x1080 is for the client's own use - a laptop, a website, a WhatsApp
 * forward - and cover-fills the portrait proxies on their focus points rather
 * than letterboxing them.
 *
 * The silent pair is what gets cut to picture; the scored pair is the same file
 * with `data/music/windburn_cut_29.38-59.38.wav` under it. Instagram will want
 * the silent one, because the in-app library track has to be added at 0:29 by
 * hand anyway - the platform will not let a licensed track be uploaded.
 *
 * This file is registered by `tarang-index.ts`, which is its own entry point:
 * the reel bundles without the conference, birthday, PurpleHat and stage
 * projects that share this repo.
 */
export const TarangRoot: React.FC = () => {
  return (
    <>
      <Composition id="TarangLogoEnd" component={TarangLogoEnd} durationInFrames={150} fps={FPS} width={1080} height={1920} />
      <Composition
        id="TarangReel"
        component={Reel}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
        defaultProps={{ muted: true }}
      />
      <Composition
        id="TarangReelL"
        component={Reel}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ muted: true }}
      />
      <Composition
        id="TarangReelAudio"
        component={Reel}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1080}
        height={1920}
        defaultProps={{ muted: false }}
      />
      <Composition
        id="TarangReelLAudio"
        component={Reel}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={1920}
        height={1080}
        defaultProps={{ muted: false }}
      />
    </>
  );
};

export default TarangRoot;
