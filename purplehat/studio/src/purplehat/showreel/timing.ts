// Beat map at 120 BPM / 30 fps: one beat = 15 frames. Every cut is on a beat.
export const FPS = 30;
export const BEAT = 15;
export const TOTAL = 450;
export const STANDBY_END = 30;
export const CUE_LEN = 30;
export const GO_START = 330;

export type CueDef = { n: number; label: string; lines: string[]; detail: string; dark?: boolean };

export const CUES: CueDef[] = [
  { n: 1, label: "DESIGN & BRANDING", lines: ["Design &", "branding"], detail: "Key art · print · wayfinding" },
  { n: 2, label: "WEBSITES & APPS", lines: ["Websites", "& apps"], detail: "Custom software" },
  { n: 3, label: "BRAND ACTIVATIONS", lines: ["Brand", "activations"], detail: "Crowds, drawn in" },
  { n: 4, label: "EXPERIENTIAL TECH", lines: ["Experiential", "tech"], detail: "Mapping · interactive displays", dark: true },
  { n: 5, label: "PRODUCTION", lines: ["Production"], detail: "Sets · AV · lighting", dark: true },
  { n: 6, label: "EVENT MANAGEMENT", lines: ["Event", "management"], detail: "Run of show, called live" },
  { n: 7, label: "CONFERENCES & PCO", lines: ["Conferences", "& PCO"], detail: "Registration · abstracts · programmes" },
  { n: 8, label: "MICE", lines: ["MICE"], detail: "Travel · stays · expos" },
  { n: 9, label: "CORPORATE", lines: ["Corporate"], detail: "Offsites · annual days · launches", dark: true },
  { n: 10, label: "WEDDINGS", lines: ["Weddings"], detail: "Décor · guests · the day itself" },
];

export const cueStart = (i: number) => STANDBY_END + i * CUE_LEN;

// Proof flashes: last 5 frames of cues 2, 4, 6, 8 (the whoosh peaks there).
export const FLASH_LEN = 5;
export const PHOTOS = [
  { after: 2, src: "purplehat/showreel/opai-desk.jpg", caption: "OPAI 2025 · HYDERABAD" },
  { after: 4, src: "purplehat/showreel/mbse-stage.jpg", caption: "MBSE SUMMIT 2025 · PUNE" },
  { after: 6, src: "purplehat/showreel/anmpicon-letters.jpg", caption: "ANMPICON 2025 · HYDERABAD" },
  { after: 8, src: "purplehat/showreel/mbse-laminates.jpg", caption: "MBSE SUMMIT 2025 · BADGES" },
].map((p) => ({ ...p, from: cueStart(p.after) - FLASH_LEN }));
