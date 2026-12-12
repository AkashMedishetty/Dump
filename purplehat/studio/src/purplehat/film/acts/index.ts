import { S3 } from "./s3-delegates";
import { S4 } from "./s4-occasion";
import { S5 } from "./s5-home";

/** Acts after the plaza, in order. The core shaders, particles, timeline and renderer iterate these. */
export const ACTS = [S3, S4, S5];
export const ACT_MAP = ACTS.map((a) => a.map).join("\n");
export const ACT_SHADE = ACTS.map((a) => a.shade).join("\n");
export const ACT_PARTICLES = ACTS.map((a) => a.particles).join("\n");
