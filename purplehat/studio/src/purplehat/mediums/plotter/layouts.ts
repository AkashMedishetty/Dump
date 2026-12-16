/**
 * Plotter film: the two recompositions (9:16 reel, 16:9 landscape). Each has its own plate, hall camera, mark
 * placement and end-card layout; the timeline (timeline.ts) is shared.
 */
import { GEOMETRY } from "../../../phe/brand/phe-logo.js";
import type { PlateSpec } from "./scene";

export type Format = "9x16" | "16x9";

export interface FormatLayout {
  frameW: number;
  frameH: number;
  /** where the plate's top-left sits on screen at the reveal (zoom 1) */
  plateAt: [number, number];
  spec: PlateSpec;
  /** end card: the mark's viewBox origin on screen (px) and scale (px per unit) — equal to the plate's mark scale */
  end: { markX: number; markY: number; tagX: number; tagBaselines: [number, number]; tagSize: number; tagLh: number; urlX: number; urlBaseline: number };
}

const k916 = 720 / GEOMETRY.width;
const k169 = 640 / GEOMETRY.width;

export const LAYOUTS: Record<Format, FormatLayout> = {
  "9x16": {
    frameW: 1080,
    frameH: 1920,
    plateAt: [90, 236],
    spec: {
      W: 900, H: 1440, f: 740, cx: 450, cy: 470, eye: 6, hall: 12,
      mark: { x: 90, y: 836, k: k916 },
      rowNear: 4.2, rowCount: 16, watchRow: 1, seed: 20270117,
    },
    end: { markX: 180, markY: 560, tagX: 180 + 0.75 * k916, tagBaselines: [1168, 1280], tagSize: 104, tagLh: 112, urlX: 180 + 0.75 * k916, urlBaseline: 1432 },
  },
  "16x9": {
    frameW: 1920,
    frameH: 1080,
    plateAt: [210, 90],
    spec: {
      W: 1500, H: 900, f: 1050, cx: 750, cy: 250, eye: 7.5, hall: 16,
      mark: { x: 430, y: 610, k: k169 },
      rowNear: 10.4, rowCount: 10, watchRow: 2, seed: 20270118,
    },
    end: { markX: 200, markY: 332, tagX: 1030, tagBaselines: [416, 528], tagSize: 104, tagLh: 112, urlX: 1030, urlBaseline: 680 },
  },
};

/** plot order (vpype-style layers, told as a story): one row of the audience (the first shot watches a head being
 * drawn), the lectern + speaker and the LED wall, the rig and its beams, the stage, the room, then the
 * rest of the audience and the dark of the house (so the mark only appears at the very end), and finally the plate line. */
export const plotOrder = (watchRow: number) => [
  `row-${String(watchRow).padStart(2, "0")}`, "stage-props", "stage-led", "lightA", "beamA", "lights", "beams", "truss", "hoist",
  "stage-drape", "stage-floor", "prosc", "ceiling", "walls", "row-*", "stage-lip", "house", "plate",
];
