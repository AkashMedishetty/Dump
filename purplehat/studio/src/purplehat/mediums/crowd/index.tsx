import React from "react";
import { CrowdFilm, CROWD_FRAMES } from "./CrowdFilm";

export { CROWD_FRAMES };
/** 9:16, 1080x1920 */
export const PheMediumCrowd: React.FC = () => <CrowdFilm orient="v" />;
/** 16:9, 1920x1080 (a recomposition: its own plan, its own simulation) */
export const PheMediumCrowdWide: React.FC = () => <CrowdFilm orient="h" />;
