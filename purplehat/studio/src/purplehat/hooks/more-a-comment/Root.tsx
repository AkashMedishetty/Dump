import React from "react";
import { Composition } from "remotion";
import { PheHookMoreAComment, MORE_A_COMMENT_FRAMES } from "./MoreAComment";

/** PheHook-more-a-comment (appended to src/phe/PheRoot.tsx). Silent: render.sh muxes the score after render. */
export const MoreACommentCompositions: React.FC = () => (
  <Composition id="PheHook-more-a-comment" component={PheHookMoreAComment} durationInFrames={MORE_A_COMMENT_FRAMES} fps={30} width={1080} height={1920} defaultProps={{ blur: true }} />
);
