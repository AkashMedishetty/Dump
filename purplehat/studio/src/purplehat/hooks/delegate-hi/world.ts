/**
 * World geometry for "A delegate just typed hi": the phone, its chat layout over time, the keyboard, and the camera.
 * World units are px at camera zoom 1 (the phone is 800 x 1700, centred in a 1080 x 1920 world).
 *
 * screen = rotate(r) * (world - cam) * z + (540, ay)
 */
import TL from "./timeline.json";
import { EASE, clamp01, keys, lerp, prog, type Ease } from "../../../phe/motion";

export const T = TL;
export const FPS = TL.fps;
export const BEAT = 15;

export const PHONE = { x: 140, y: 110, w: 800, h: 1700, r: 118 };
export const SCREEN = { x: 158, y: 128, w: 764, h: 1664, r: 100 };
export const STATUS_H = 70;
export const HEADER_H = 116;
export const HEADER_Y = SCREEN.y + STATUS_H; // 198
export const CHAT_TOP = HEADER_Y + HEADER_H; // 314
export const HOME_H = 40;
export const KB_H = 600;
export const INPUT_H = 120;
export const SCREEN_BOTTOM = SCREEN.y + SCREEN.h; // 1792

// ------------------------------------------------------------------ keyboard

/** 0 closed .. 1 open */
export const kbOpen = (f: number) => 1 - prog(f, T.hook.open[0] + 1, 12, EASE.travel);
export const kbTop = (f: number) => SCREEN_BOTTOM - KB_H * kbOpen(f);
export const inputY = (f: number) => SCREEN_BOTTOM - HOME_H * (1 - kbOpen(f)) - KB_H * kbOpen(f) - INPUT_H;
export const chatBottom = (f: number) => inputY(f) - 18;

export const KEY = { w: 65.8, h: 92, gap: 10, pitch: 112 };
export const KB_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"];
/** world centre of a letter key with the keyboard fully open */
export function keyCentre(ch: string) {
  const top0 = SCREEN_BOTTOM - KB_H + 30;
  for (let r = 0; r < KB_ROWS.length; r++) {
    const i = KB_ROWS[r].indexOf(ch);
    if (i < 0) continue;
    const inset = r === 0 ? 0 : r === 1 ? (KEY.w + KEY.gap) / 2 : (KEY.w + KEY.gap) * 1.5;
    const x = SCREEN.x + 8 + inset + i * (KEY.w + KEY.gap) + KEY.w / 2;
    return { x, y: top0 + r * KEY.pitch + KEY.h / 2 };
  }
  throw new Error("no key " + ch);
}
export const SEND_R = 38;
export const sendCentre = (f: number) => ({ x: SCREEN.x + SCREEN.w - 20 - SEND_R, y: inputY(f) + INPUT_H / 2 - 6 });

// ------------------------------------------------------------------ chat

export type MsgId = "today" | "hi" | "typing" | "badge" | "map" | "sessions" | "poll" | "cert";
export interface Msg { id: MsgId; side: "in" | "out" | "mid"; w: number; h: number; at: number; gone?: number }

export const BUBBLE_W = 640;
export const POP_LEAD = 4;
export const CARD_HEIGHTS = { badge: 446, map: 526, sessions: 536, poll: 476, cert: 576 } as const;

/** The message list in order. `at` is the frame it starts to appear; typing bubbles vanish (`gone`) when the card lands. */
export function messages(): Msg[] {
  const m: Msg[] = [
    { id: "today", side: "mid", w: 120, h: 44, at: -100 },
    { id: "hi", side: "out", w: 168, h: 76, at: T.hook.send + 2 },
  ];
  for (const c of T.cards) {
    // the stack starts to make room (and the bubble starts to pop) a few frames early, so it peaks on the beat
    m.push({ id: c.id as MsgId, side: "in", w: BUBBLE_W, h: CARD_HEIGHTS[c.id as keyof typeof CARD_HEIGHTS], at: c.at - POP_LEAD });
  }
  return m;
}
export const MSGS = messages();
const GAP = 16;

/** typing bubble shown in the bottom slot before card k lands */
export const typingWindow = (k: number): [number, number] => [T.typing[k], T.cards[k].at - POP_LEAD];

/** eased "presence" of a message in the stack: how much of its height pushes the stack up (0..1) */
const presence = (f: number, at: number) => prog(f, at, 9, EASE.enter);

export interface Placed extends Msg { x: number; y: number; p: number }
/** World position (top-left) of every message at frame f, stacked bottom-up from the input bar. */
export function chatLayout(f: number): Placed[] {
  let bottom = chatBottom(f);
  // typing bubble occupies the slot before a card lands
  let typingH = 0;
  T.cards.forEach((c, k) => {
    const [a, b] = typingWindow(k);
    if (f >= a && f < b + 4) typingH = Math.max(typingH, (66 + GAP) * prog(f, a, 6, EASE.enter) * (1 - prog(f, b, 4, EASE.enter)));
  });
  bottom -= typingH;
  const out: Placed[] = [];
  for (let i = MSGS.length - 1; i >= 0; i--) {
    const m = MSGS[i];
    const p = presence(f, m.at);
    if (p <= 0) continue;
    const h = m.h * p + GAP * p;
    const y = bottom - m.h; // the newest message grows from its bottom edge
    const x = m.side === "out" ? SCREEN.x + SCREEN.w - 22 - m.w : m.side === "in" ? SCREEN.x + 22 : SCREEN.x + SCREEN.w / 2 - m.w / 2;
    out.push({ ...m, x, y, p });
    bottom -= h;
  }
  return out.reverse();
}
export const placed = (f: number, id: MsgId) => chatLayout(f).find((m) => m.id === id);
/** where a message will rest once it has landed (and before the next lands) */
export function restOf(id: MsgId, f: number) {
  const m = placed(f, id);
  if (!m) throw new Error("not placed " + id + " at " + f);
  return m;
}
/** world y of the typing bubble's top */
export const typingY = (f: number) => chatBottom(f) - 66;

// ------------------------------------------------------------------ card-local anchors (relative to the bubble top-left)

export const MEDIA = { x: 10, y: 10, w: BUBBLE_W - 20 };
export const ANCHOR = {
  badgeQR: { x: MEDIA.x + 466, y: MEDIA.y + 198 },
  mapPin: { x: MEDIA.x + 300, y: MEDIA.y + 356 },
  mapHallB: { x: MEDIA.x + 485, y: MEDIA.y + 110 },
  sessLive: { x: MEDIA.x + 300, y: MEDIA.y + 205 },
  sessToggle: { x: MEDIA.x + 512, y: MEDIA.y + 385 },
  pollMid: { x: 320, y: 260 },
  certStamp: { x: MEDIA.x + 490, y: MEDIA.y + 290 },
};
export const STAMP_R = 50;

export function anchorAt(id: MsgId, a: { x: number; y: number }, f: number) {
  const m = restOf(id, f);
  return { x: m.x + a.x, y: m.y + a.y };
}

// ------------------------------------------------------------------ camera

export interface Cam { x: number; y: number; z: number; r: number; ay: number }
type Key = [number, Partial<Cam>, (keyof typeof EASE | Ease)?];

const BASE_Z = 1.25;
/** phone bottom edge sits at this screen y in the base framing; the sticker lives on the Warm White below it */
export const BASE_PHONE_BOTTOM = 1318;
/** base framing: newest card in the bottom slot, phone bottom at BASE_PHONE_BOTTOM */
const frameCard = (_id: MsgId, _f: number, dy = 0, z = BASE_Z): Partial<Cam> => ({ x: 540, y: PHONE.y + PHONE.h - (BASE_PHONE_BOTTOM - 960) / z + dy, z, ay: 960 });

let KEYS: Key[] | null = null;
function camKeys(): Key[] {
  if (KEYS) return KEYS;
  const h = keyCentre("h"), i = keyCentre("i");
  const s = sendCentre(0);
  const at = (k: number) => T.cards[k].at;
  const anc = (id: MsgId, a: { x: number; y: number }, f: number) => anchorAt(id, a, f);
  const qr = anc("badge", ANCHOR.badgeQR, at(0) + 12);
  const pin = anc("map", ANCHOR.mapPin, at(1) + 12);
  const hallB = anc("map", ANCHOR.mapHallB, at(1) + 12);
  const live = anc("sessions", ANCHOR.sessLive, at(2) + 12);
  const tog = anc("sessions", ANCHOR.sessToggle, at(2) + 12);
  const poll = anc("poll", ANCHOR.pollMid, at(3) + 12);
  const stamp = anc("cert", ANCHOR.certStamp, at(4) + 12);
  KEYS = [
    // hook: macro inside the window (anchor y 1390): on the keys, then over to the send button
    [0, { x: (h.x + i.x) / 2 + 30, y: (h.y + i.y) / 2 - 40, z: 2.25, r: -2, ay: 1390 }],
    [10, { x: (h.x + i.x) / 2 + 40, y: (h.y + i.y) / 2 - 50, z: 2.4, r: -1.6, ay: 1390 }, "pulse"],
    [15, { x: s.x - 40, y: s.y + 90, z: 2.6, r: 0, ay: 1390 }, (u) => EASE.overshoot(u)],
    // send: pull back and up to the chat (the window opens to full frame)
    [17, { x: s.x - 60, y: s.y + 60, z: 2.5, ay: 1380 }, "arrive"],
    [29, { ...frameCard("badge", 0, 30, BASE_Z * 0.95), r: 1.2 }, (u) => EASE.travel(u)],
    // 01 badge
    [33, { ...frameCard("badge", 0, 0, BASE_Z * 1.05), r: 0.6 }, "overshoot"],
    [42, { ...frameCard("badge", 0), r: 0 }, "pulse"],
    [48, { x: qr.x - 50, y: qr.y + 10, z: 1.85, r: -2.5, ay: 960 }, "overshoot"],
    [62, { x: qr.x - 30, y: qr.y, z: 1.92, r: -2.2, ay: 960 }, "pulse"],
    [70, { ...frameCard("map", 0, 0, BASE_Z * 0.97), r: 0 }, "travel"],
    // 02 map
    [77, { ...frameCard("map", 0, 0, BASE_Z * 1.05), r: 1.2 }, "overshoot"],
    [87, { ...frameCard("map", 0), r: 0.8 }, "pulse"],
    [93, { x: pin.x + 20, y: pin.y - 60, z: 1.95, r: 2, ay: 1000 }, "overshoot"],
    [103, { x: pin.x + 30, y: pin.y - 70, z: 2.0, r: 2, ay: 1000 }, "pulse"],
    [112, { x: hallB.x - 40, y: hallB.y + 70, z: 1.8, r: -1, ay: 960 }, "travel"],
    [118, { ...frameCard("sessions", 0, 0, BASE_Z * 0.97), r: 0 }, "travel"],
    // 03 sessions
    [122, { ...frameCard("sessions", 0, 0, BASE_Z * 1.05), r: -1.2 }, "overshoot"],
    [132, { ...frameCard("sessions", 0), r: -0.8 }, "pulse"],
    [138, { x: live.x + 40, y: live.y + 30, z: 1.7, r: -1.6, ay: 960 }, "overshoot"],
    [147, { x: live.x + 50, y: live.y + 50, z: 1.72, r: -1.6, ay: 960 }, "pulse"],
    [153, { x: tog.x - 70, y: tog.y - 10, z: 2.0, r: 1.5, ay: 960 }, "overshoot"],
    [160, { x: tog.x - 75, y: tog.y - 10, z: 2.03, r: 1.5, ay: 960 }, "pulse"],
    // 04 poll (slow dolly while the votes come in)
    [165, { ...frameCard("poll", 0, 0, BASE_Z * 1.0), r: 1 }, "travel"],
    [168, { ...frameCard("poll", 0, 0, BASE_Z * 1.06), r: 1 }, "overshoot"],
    [206, { x: poll.x + 30, y: poll.y + 20, z: 1.6, r: -0.5, ay: 960 }, "pulse"],
    // 05 certificate, stamp, push in on the stamp
    [211, { ...frameCard("cert", 0, 0, BASE_Z * 0.98), r: 0 }, "travel"],
    [215, { ...frameCard("cert", 0, 0, BASE_Z * 1.05), r: -1 }, "overshoot"],
    [224, { ...frameCard("cert", 0, 0, BASE_Z * 1.03), r: -0.6 }, "pulse"],
    [240, { ...frameCard("cert", 0, 0, BASE_Z * 1.1), r: -0.3 }, "pulse"],
    [253, { x: stamp.x, y: stamp.y, z: 2.6, r: 0, ay: 960 }, EASE.anticipate],
    // speed-ramp pull-out: slow off the mark, violent in the middle, then the phone drops out of frame
    [T.pull[1], { x: stamp.x - 10, y: stamp.y - 160, z: 0.42, r: -12, ay: 960 }, (u) => Easing3(u)],
    [T.drop - 2, { y: stamp.y - 160 + 3400 }, "drop"],
  ];
  return KEYS;
}
/** speed ramp: hold-ish for the first 25% (slow-mo), then a hard rush, then a short catch */
function Easing3(u: number) {
  const a = 0.28;
  if (u < a) return 0.04 * (u / a) ** 2;
  const v = (u - a) / (1 - a);
  return 0.04 + 0.96 * (1 - (1 - v) ** 3.2);
}

function interpCam(f: number): Cam {
  const k = camKeys();
  const filled: Array<[number, Cam, (keyof typeof EASE | Ease)?]> = [];
  let prev: Cam = { x: 540, y: 960, z: 1, r: 0, ay: 960 };
  for (const [fr, c, e] of k) {
    prev = { ...prev, ...c };
    filled.push([fr, prev, e]);
  }
  const ch = (key: keyof Cam) => keys(f, filled.map(([fr, c, e]) => [fr, c[key], e] as [number, number, (keyof typeof EASE | Ease)?]));
  return { x: ch("x"), y: ch("y"), z: ch("z"), r: ch("r"), ay: ch("ay") };
}

/** small damped shake after an impact */
const shake = (f: number, at: number, amp: number, dur = 10) => {
  const d = f - at;
  if (d < 0 || d > dur) return 0;
  return amp * Math.exp(-d / (dur / 3)) * Math.sin(d * 2.1);
};

/** the camera at frame f (fractional frames allowed, for motion-blur sampling) */
export function camAt(f: number): Cam {
  const c = interpCam(f);
  // handheld: slow, small, always on (except in the speed ramp)
  const hand = 1 - prog(f, 250, 6, "travel");
  c.x += hand * (2.2 * Math.sin(f * 0.071) + 1.3 * Math.sin(f * 0.173 + 1.2));
  c.y += hand * (2.0 * Math.sin(f * 0.059 + 0.4) + 1.1 * Math.sin(f * 0.191 + 2.1));
  c.r += hand * 0.18 * Math.sin(f * 0.047 + 0.8);
  // impacts
  c.y += shake(f, T.stamp, 9 / c.z, 12);
  c.x += shake(f, T.stamp + 1, 6 / c.z, 10);
  c.y += shake(f, T.hook.send, 4 / c.z, 6);
  return c;
}

export const camTransform = (c: Cam) => `translate(540 ${c.ay.toFixed(2)}) rotate(${c.r.toFixed(3)}) scale(${c.z.toFixed(4)}) translate(${(-c.x).toFixed(2)} ${(-c.y).toFixed(2)})`;

export function toScreen(c: Cam, x: number, y: number) {
  const dx = (x - c.x) * c.z, dy = (y - c.y) * c.z;
  const a = (c.r * Math.PI) / 180;
  return { x: 540 + dx * Math.cos(a) - dy * Math.sin(a), y: c.ay + dx * Math.sin(a) + dy * Math.cos(a) };
}

/** screen-space blur vector of the camera over a 180-degree shutter (half a frame) */
export function camBlur(f: number) {
  const a = camAt(f), b = camAt(f - 0.5);
  const pts = [[540, 700], [540, 1200], [300, 960], [800, 960]];
  let sx = 0, sy = 0;
  for (const [px, py] of pts) {
    // world point under this screen point at frame f
    const ang = (-a.r * Math.PI) / 180;
    const dx = (px - 540) / a.z, dy = (py - a.ay) / a.z;
    const wx = a.x + dx * Math.cos(ang) - dy * Math.sin(ang), wy = a.y + dx * Math.sin(ang) + dy * Math.cos(ang);
    const p1 = toScreen(a, wx, wy), p0 = toScreen(b, wx, wy);
    sx += p1.x - p0.x;
    sy += p1.y - p0.y;
  }
  sx /= pts.length;
  sy /= pts.length;
  const len = Math.hypot(sx, sy);
  if (len < 5) return null;
  const cap = f > 254 ? 34 : 16;
  return { std: Math.min(cap, len * 0.3), deg: (Math.atan2(sy, sx) * 180) / Math.PI };
}

/** vertical speed of the chat content (scroll) in world px per half frame */
export function scrollBlur(f: number) {
  const a = chatLayout(f), b = chatLayout(f - 0.5);
  const hi = (l: Placed[]) => l.find((m) => m.id === "today")?.y ?? 0;
  const v = hi(a) - hi(b);
  return Math.abs(v) < 3 ? 0 : Math.min(10, Math.abs(v) * 0.22);
}

export { clamp01, lerp };
