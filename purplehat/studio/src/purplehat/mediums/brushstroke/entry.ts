// Stand-alone root for this medium only (QA stills without bundling the other films). The compositions are also
// registered in src/phe/PheRoot.tsx.
import React from "react";
import { registerRoot } from "remotion";
import { PheMediumBrushstroke } from "./index";

registerRoot(() => React.createElement(PheMediumBrushstroke));
