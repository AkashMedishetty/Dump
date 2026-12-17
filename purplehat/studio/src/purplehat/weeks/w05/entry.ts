/** Stand-alone render entry for PheWeek-05 (same ids as in src/phe/PheRoot.tsx), used by tools/stills.mjs for QA. */
import React from "react";
import { registerRoot } from "remotion";
import { W05Compositions } from "./index";
registerRoot(() => React.createElement(W05Compositions));
