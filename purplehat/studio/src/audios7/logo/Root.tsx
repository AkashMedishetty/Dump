import React from "react";
import { Composition } from "remotion";
import { LogoFilm, LOGO_FRAMES } from "./LogoFilm";

/** Audios 7 logo film. Plates come from render/logo/logo_truss.py (Blender 5.2); the public dir is public/audios7/logo. */
export const LogoRoot: React.FC = () => (
  <>
    <Composition id="A7Logo169" component={LogoFilm} durationInFrames={LOGO_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ plates: "l", muted: false }} />
    <Composition id="A7Logo916" component={LogoFilm} durationInFrames={LOGO_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ plates: "p", muted: false }} />
    <Composition id="A7Logo11" component={LogoFilm} durationInFrames={LOGO_FRAMES} fps={30} width={1080} height={1080} defaultProps={{ plates: "p", muted: false }} />
  </>
);
