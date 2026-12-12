import React from "react";
import { Audio, Composition, registerRoot, staticFile, useVideoConfig } from "remotion";
import { Dim } from "./Fx";
import { RoomsReel } from "./Rooms";
import { FPS, T } from "./timing";

/**
 * Standalone entry for the REEL-ROOMS lane ("Five rooms, one crew"). Never registered in src/Root.tsx.
 * Render from the Remotion project root, through the Audios7 render lock, with the lane's tiny public dir:
 *   npx remotion render src/audios7/rooms/index.tsx RoomsReel169 out.mp4 --public-dir=public/audios7/rooms
 * The full pipeline (both shapes, silent cuts, stills sheets) is
 * /Users/akash/CTX/Websites/Audios7/.work/reel/rooms/render.sh.
 * Note: a <Freeze>-tiled contact-sheet composition rendered frame 0 in every cell, so the stills
 * sheet is cut from the finished MP4 with ffmpeg instead.
 */
const Reel: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <Dim.Provider value={{ w: width, h: height }}>
      <RoomsReel />
      {/* score-v2.wav = score.wav through loudnorm (I -14 LUFS, true peak -1.5 dBTP); v1 encoded at +1.8 dBTP and clipped. */}
      <Audio src={staticFile("score-v2.wav")} />
    </Dim.Provider>
  );
};

const Root: React.FC = () => (
  <>
    <Composition id="RoomsReel169" component={Reel} durationInFrames={T.end} fps={FPS} width={1920} height={1080} />
    <Composition id="RoomsReel916" component={Reel} durationInFrames={T.end} fps={FPS} width={1080} height={1920} />
  </>
);

registerRoot(Root);
