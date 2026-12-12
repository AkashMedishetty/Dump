import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { BookLayer } from "./BookLayer";

/** Book-only lab: frame = film frame (60 fps), so stills line up with the film's clock. */
export const PurpleHatBookLab: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <BookLayer t={t} frame={frame} width={width} height={height} active />
    </AbsoluteFill>
  );
};
