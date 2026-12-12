// 30 s cut — same show, one bar per cue. 120 BPM / 30 fps: beat = 15 frames, bar = 60.
// 0–60 STANDBY + cue-list roll · 60–660 ten cues · 660–780 montage · 780–900 GO + lockup.
import { CUES } from "./timing";

export const T30 = { TOTAL: 900, STANDBY_END: 60, CUE_LEN: 60, MONTAGE: 660, GO: 780 };
export const cueStart30 = (i: number) => T30.STANDBY_END + i * T30.CUE_LEN;

const pad = (n: number) => String(n).padStart(2, "0");
export const ROLL = CUES.map((c) => `${pad(c.n)} · ${c.label}`);

// Four called lines per cue: PurpleHat's scope, from docs/CONNECTED-EXPERIENCES.md.
export const ROWS: string[][] = [
  ["IDENTITY & MARKS", "KEY ART", "PRINT & COLLATERAL", "WAYFINDING · MOTION"],
  ["CUSTOM WEBSITES", "MOBILE APPS", "CUSTOM SOFTWARE", "REGISTRATION & CHECK-IN"],
  ["BRAND-LED CONCEPTS", "PARTICIPATION APPS", "FABRICATED INSTALLS", "ON-GROUND DELIVERY"],
  ["PROJECTION MAPPING", "TOUCHDESIGNER SYSTEMS", "RFID · NFC", "INTERACTIVE DISPLAYS"],
  ["STAGE & SET DESIGN", "SCENIC FABRICATION", "AV · LED · LIGHTING", "RIGGING · INSTALL · STRIKE"],
  ["PLANNING", "VENDORS & LOGISTICS", "CREW & SHOW-CALLING", "BRIEF TO LOAD-OUT"],
  ["REGISTRATION & PAYMENTS", "BADGING", "ABSTRACTS · PROGRAMMES", "CERTIFICATES"],
  ["MEETINGS", "INCENTIVE TRAVEL", "CONFERENCES", "EXHIBITIONS"],
  ["LAUNCHES & OPENINGS", "SUMMITS · TOWN HALLS", "TEAM OFFSITES", "ANNUAL DAYS"],
  ["DÉCOR & FLORALS", "MANDAP & SCENIC", "SOUND & LIGHTING", "GUESTS · THE DAY"],
];

// Proof flashes: the last 10 frames of cues 2, 4, 6, 8.
export const FLASH30 = 10;
export const PHOTOS30 = [
  { after: 2, src: "purplehat/showreel/opai-desk.jpg", caption: "OPAI 2025 · HYDERABAD" },
  { after: 4, src: "purplehat/showreel/mbse-stage.jpg", caption: "MBSE SUMMIT 2025 · PUNE" },
  { after: 6, src: "purplehat/showreel/anmpicon-letters.jpg", caption: "ANMPICON 2025 · HYDERABAD" },
  { after: 8, src: "purplehat/showreel/mbse-laminates.jpg", caption: "MBSE SUMMIT 2025 · BADGES" },
].map((p) => ({ ...p, from: cueStart30(p.after) - FLASH30 }));

// Montage: 16 eighth-note slots (7.5 frames). "n" = a service name, "p" = a photo from the floor.
export const SLOT = 7.5;
export const MONTAGE: ({ k: "n"; i: number } | { k: "p"; src: string; caption: string })[] = [
  { k: "n", i: 0 },
  { k: "p", src: "purplehat/showreel/mbse-crew.jpg", caption: "MBSE SUMMIT 2025 · REGISTRATION" },
  { k: "n", i: 1 },
  { k: "n", i: 2 },
  { k: "p", src: "purplehat/showreel/opai-scan.jpg", caption: "OPAI 2025 · CHECK-IN" },
  { k: "n", i: 3 },
  { k: "n", i: 4 },
  { k: "p", src: "purplehat/showreel/anmpicon-letters.jpg", caption: "ANMPICON 2025" },
  { k: "n", i: 5 },
  { k: "n", i: 6 },
  { k: "p", src: "purplehat/showreel/mbse-laminates.jpg", caption: "MBSE SUMMIT 2025" },
  { k: "n", i: 7 },
  { k: "n", i: 8 },
  { k: "p", src: "purplehat/showreel/opai-desk.jpg", caption: "OPAI 2025" },
  { k: "n", i: 9 },
  { k: "p", src: "purplehat/showreel/mbse-stage.jpg", caption: "MBSE SUMMIT 2025 · MAIN STAGE" },
];
