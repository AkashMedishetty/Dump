/**
 * PheHook-delegate-hi: "A delegate just typed hi" (14 s, 1080 x 1920, 30 fps, 120 bpm).
 *
 * One idea: the smallest possible input (two letters) gets the whole event back. Setup: a thumb types "hi" in extreme
 * macro while the headline types itself. Payoff: five replies land on the beat (badge + QR, hall map, sessions, live
 * poll, certificate), then a speed-ramp pull-out and "No app. No queue. Just WhatsApp." The blue dot is the through-
 * line: the send button, the certificate's stamp, every full stop, and finally the E dot of the PhE mark.
 *
 * Sound: score.wav, made by score.py from timeline.json (the same file this reads), so every hit lands on its frame.
 */
import React from "react";
import { AbsoluteFill, Html5Audio, useCurrentFrame, useVideoConfig } from "remotion";
import { C, FONT_STACK } from "../../../phe/tokens";
import { EASE, breathe, clamp01, keys, lerp, prog, springAt } from "../../../phe/motion";
import { measure, TextBlock, layoutText, usePheFont, type TypeSpec } from "../../../phe/Type";
import { EndCard, endCardLayout } from "../../../phe/EndCard";
import { Dot } from "../../../phe/Dot";
import { matchDot, type DotGeom } from "../../../phe/Transitions";
import { contactSquash, settle } from "../../../phe/motion";
import { Phone, Stamp, Thumb, UI } from "./Chat";
import { ANCHOR, STAMP_R, T, anchorAt, camAt, camBlur, camTransform, keyCentre, placed, scrollBlur, sendCentre, toScreen } from "./world";
import scoreWav from "./score.wav";

export const DELEGATE_HI_FRAMES = T.frames;
const W = 1080, H = 1920;

// ------------------------------------------------------------------ type specs

const display = (size: number): TypeSpec => ({ size, lh: Math.round(size * 0.98), weight: 500, tracking: -0.045 });
const fit = (lines: string[], maxW: number, max: number) => {
  let s = max;
  while (s > 80 && Math.max(...lines.map((l) => measure(l, display(s)))) > maxW) s -= 2;
  return s;
};

// ------------------------------------------------------------------ hook

const HOOK_TOP = 900; // the macro window's top edge (screen) before it opens

function hookLayout() {
  const S = fit(["A delegate", "just typed"], 900, 190);
  const spec = display(S);
  const b1 = 236 + Math.round(S * 0.72);
  const head = layoutText(["A delegate", "just typed"], spec, 90, b1, { lh: spec.lh });
  const hiBase = head.baselines[1] + spec.lh + 6;
  return { S, spec, head, hiBase };
}

/** thumb pad position + lift over the hook (world) */
function thumbAt(f: number) {
  const h0 = keyCentre("h"), i0 = keyCentre("i"), s0 = sendCentre(0);
  const h = { x: h0.x + 6, y: h0.y + 18 }, i = { x: i0.x + 6, y: i0.y + 18 }, s = { x: s0.x + 30, y: s0.y + 40 };
  const k = T.hook;
  const x = keys(f, [[-4, h.x + 30], [k.keyH, h.x], [k.keyH + 3, h.x + 8, "arrive"], [k.keyI, i.x, "travel"], [k.keyI + 3, i.x + 10, "arrive"], [k.send, s.x, "travel"], [k.send + 3, s.x + 6, "arrive"], [k.send + 14, s.x + 420, "exit"]]);
  const y = keys(f, [[-4, h.y + 40], [k.keyH, h.y], [k.keyH + 3, h.y + 14, "arrive"], [k.keyI, i.y, "travel"], [k.keyI + 3, i.y + 20, "arrive"], [k.send, s.y, "travel"], [k.send + 3, s.y + 16, "arrive"], [k.send + 14, s.y + 700, "exit"]]);
  const press = (at: number) => (f >= at && f < at + 3 ? 1 - (f - at) / 3 : 0);
  const lift = keys(f, [[k.keyH, 0], [k.keyH + 3, 1, "arrive"], [k.keyI - 1, 1], [k.keyI, 0, "drop"], [k.keyI + 3, 1, "arrive"], [k.send - 2, 1.4, "travel"], [k.send, 0, "drop"], [k.send + 3, 0.8, "arrive"]]);
  return { x, y, lift, pressH: press(k.keyH), pressI: press(k.keyI) };
}

// ------------------------------------------------------------------ type scene

const SENTENCES = [["No app."], ["No queue."], ["Just", "WhatsApp."]];
function typeLayout() {
  return SENTENCES.map((lines) => {
    const bare = lines.map((l) => l.replace(/\.$/, ""));
    const S = Math.min(fit(bare.map((l, i) => (i === bare.length - 1 ? l + "." : l)), 880, 300), 300);
    const spec = display(S);
    const lh = Math.round(S * 0.98);
    const blockH = (lines.length - 1) * lh + 0.92 * S;
    const b1 = Math.round(860 - blockH / 2 + 0.72 * S);
    const lay = layoutText(bare, spec, 90, b1, { lh });
    const r = S * 0.078;
    const last = lines.length - 1;
    const end = 90 + lay.lineWidths[last] - spec.tracking * S;
    const stop: DotGeom = { x: end + S * 0.035 + r, y: lay.baselines[last], r }; // Dot anchors at its bottom
    return { S, spec, lay, stop };
  });
}

/** one sentence: drops in on its hit (stretched + blurred for the 3 frames before), whips up and out before the next */
const Sentence: React.FC<{ t: ReturnType<typeof typeLayout>[number]; f: number; hit: number; next: number; last: boolean; sid: string; k: number }> = ({ t, f, hit, next, last, sid, k }) => {
  if (f < hit - 3) return null;
  // rises in from below like the next message in a chat, overshoots, settles
  const sc = keys(f, [[hit - 3, 1.18], [hit, 1, "drop"], [hit + 2, 1.025, "arrive"], [hit + 7, 1, "pulse"]]);
  const dy = keys(f, [[hit - 3, 620], [hit, 0, "drop"], [hit + 2, -14, "arrive"], [hit + 7, 0, "pulse"]]);
  // leave: up and out with blur (not the last one, which exits through its masks into the end card)
  const out = last ? 0 : keys(f, [[next - 4, 0], [next - 1, -1300, "drop"]]);
  if (out <= -1399) return null;
  const blur = f < hit ? 14 : out < -2 ? Math.min(30, -out * 0.05 + 8) : 0;
  const e = last ? (i: number) => prog(f, T.typeOut + i * 3, 8, "exit") : () => 0;
  const band = t.spec.size * 1.25;
  return (
    <g>
      {blur ? (
        <defs>
          <filter id={`${sid}-sb${k}`} x={-400} y={-1000} width={W + 800} height={H + 2000} filterUnits="userSpaceOnUse">
            <feGaussianBlur stdDeviation={`0 ${blur}`} />
          </filter>
        </defs>
      ) : null}
      <g transform={`translate(0 ${dy + out})`} filter={blur ? `url(#${sid}-sb${k})` : undefined}>
        {t.lay.lines.map((line, i) => {
          const ei = e(i);
          if (ei >= 1) return null;
          const y = t.lay.baselines[i];
          return (
            <g key={i}>
              <defs>
                <clipPath id={`${sid}-c${k}-${i}`}>
                  <rect x={-W} y={ei > 0 ? y - t.spec.size * 0.98 : -H} width={3 * W} height={ei > 0 ? band : 3 * H} />
                </clipPath>
              </defs>
              <g clipPath={`url(#${sid}-c${k}-${i})`}>
                <g transform={`translate(90 ${y - ei * band}) scale(${sc})`}>
                  <text x={0} y={0} fill={C.violet} fontFamily={FONT_STACK} fontWeight={t.spec.weight} fontSize={t.spec.size} letterSpacing={`${t.spec.tracking}em`}>
                    {line}
                  </text>
                </g>
              </g>
            </g>
          );
        })}
      </g>
    </g>
  );
};

/** the hero dot sitting in a full-stop slot: squash on landing, jelly settle, then a slow breathe */
function rest(f: number, at: DotGeom, land: number, fps: number, breatheOn = false) {
  const q = 0.32 * contactSquash(f, land, 3) + 0.3 * settle(f, land + 3, fps);
  const k = breatheOn && f > land + 14 ? breathe(f - land - 14, 1.0 * fps, 0.1) : 1;
  return { ...at, xf: { x: 0, y: 0, sx: (1 + 0.75 * q) * k, sy: (1 - q) * k, o: 1 } };
}

// ------------------------------------------------------------------ stickers (kinetic labels on each reply)

const STICKERS = ["Your badge + QR", "Hall map", "Today's sessions", "Live poll", "Certificate"];
const Sticker: React.FC<{ f: number }> = ({ f }) => {
  const k = T.cards.findIndex((c, i) => f >= c.at && f < (T.cards[i + 1]?.at ?? T.pull[0]));
  if (k < 0) return null;
  const at = T.cards[k].at;
  const end = T.cards[k + 1]?.at ?? T.pull[0];
  const s = springAt(f, 30, at - 3, { damping: 12, mass: 0.6, stiffness: 260 });
  const o = prog(f, end - 4, 4, "exit");
  const sc = s * (1 - o);
  if (sc <= 0.01) return null;
  const label = STICKERS[k];
  const size = 46;
  const tw = measure(label, { size, lh: size, weight: 500, tracking: -0.01 });
  const num = `0${k + 1}`;
  const nw = measure(num, { size: 28, lh: 28, weight: 500, tracking: 0.1 });
  const w = 44 + nw + 22 + tw + 40, h = 92;
  const rot = k % 2 ? 2.2 : -2.2;
  return (
    <g transform={`translate(${90} ${1426}) rotate(${rot * (1 - 0.4 * clamp01(s))}) scale(${sc})`}>
      <rect x={0} y={-h / 2} width={w} height={h} rx={h / 2} fill={C.violet} />
      <text x={44} y={10} fill={C.violet200} fontFamily={FONT_STACK} fontWeight={500} fontSize={28} letterSpacing="0.1em">{num}</text>
      <text x={44 + nw + 22} y={16} fill={C.warm} fontFamily={FONT_STACK} fontWeight={500} fontSize={size} letterSpacing="-0.01em">{label}</text>
    </g>
  );
};

// ------------------------------------------------------------------ the composition

export const PheHookDelegateHi: React.FC<{ muted?: boolean; blur?: boolean }> = ({ muted = false, blur = true }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ready = usePheFont();
  if (!ready) return <AbsoluteFill style={{ background: C.warm }} />;
  const sid = "dh";
  const cam = camAt(f);
  const mb = blur && f < T.drop - 1 ? camBlur(f) : null;
  const sb = blur ? scrollBlur(f) : 0;

  // ---- hook state
  const hk = hookLayout();
  const typed = f < T.hook.keyI ? "h" : "hi";
  const sent = f >= T.hook.send + 4; // the field clears (and the button turns back into the mic) after the press
  const th = thumbAt(f);
  const pressed = f < T.hook.keyI && th.pressH > 0 ? "h" : f >= T.hook.keyI && f < T.hook.keyI + 3 ? "i" : null;
  const sendPress = f >= T.hook.send && f < T.hook.send + 5 ? Math.sin((Math.PI * (f - T.hook.send + 1)) / 6) : 0;
  const open = prog(f, T.hook.open[0], T.hook.open[1] - T.hook.open[0], "travel");
  const win = { x: lerp(36, 0, open), y: lerp(HOOK_TOP, 0, open), r: lerp(56, 0, open) };
  const flightEnd = T.hook.send + 12;

  // ---- world visibility
  const worldOn = f < T.drop - 1;
  const stampScreen = f >= T.pull[0] - 1 && f < T.lines[0];
  const hideStamp = f >= T.pull[0] - 1;

  // ---- the hero dot after the pull-out
  const ty = typeLayout();
  const stampW = anchorAt("cert", ANCHOR.certStamp, T.stamp + 8);
  const detach = T.pull[1] + 1; // the dot stays put while the phone is flung out of frame, then hops to the full stop
  const cD = camAt(detach);
  const sD = toScreen(cD, stampW.x, stampW.y);
  const stampGeom: DotGeom = { x: sD.x, y: sD.y + STAMP_R * cD.z, r: STAMP_R * cD.z };
  const stops = ty.map((t) => t.stop);
  let hero: React.ReactNode = null;
  if (f >= detach && f < 338) {
    let g: DotGeom & { xf?: ReturnType<typeof matchDot>["xf"] };
    const L0 = T.lines[0], L1 = T.lines[1], L2 = T.lines[2];
    if (f < L0) g = matchDot(f, fps, stampGeom, stops[0], detach, L0, 170);
    else if (f < L1 - 6) g = rest(f, stops[0], L0, fps);
    else if (f < L1) g = matchDot(f, fps, stops[0], stops[1], L1 - 6, L1, 90);
    else if (f < L2 - 6) g = rest(f, stops[1], L1, fps);
    else if (f < L2) g = matchDot(f, fps, stops[1], stops[2], L2 - 6, L2, 90);
    else g = rest(f, stops[2], L2, fps, true);
    hero = <Dot x={g.x} y={g.y} r={g.r} xf={g.xf} color={C.blue} />;
  }
  const typePunch = T.lines.reduce((z, h) => z + 0.045 * Math.exp(-Math.max(0, f - h) / 4) * (f >= h ? 1 : 0), 0);
  const typeShake = T.lines.reduce((y, h) => y + (f >= h && f < h + 8 ? 7 * Math.sin((f - h) * 2.3) * Math.exp(-(f - h) / 2.5) : 0), 0);

  // ---- hi flight (headline word -> chat bubble)
  let flight: React.ReactNode = null;
  if (f < flightEnd) {
    const hiW = measure(typed, hk.spec);
    const padX = hk.S * 0.2, bh = hk.S * 1.06;
    const from = { x: 90, y: hk.hiBase - hk.S * 0.8, w: hiW + padX * 2 - hk.spec.tracking * hk.S, h: bh, fs: hk.S };
    const hiMsg = placed(Math.max(f, T.hook.send + 3), "hi") ?? placed(T.hook.send + 12, "hi")!;
    const tl = toScreen(cam, hiMsg.x, hiMsg.y);
    const to = { x: tl.x, y: tl.y, w: hiMsg.w * cam.z, h: hiMsg.h * cam.z, fs: 32 * cam.z };
    const u = f < T.hook.send ? 0 : EASE.travel(clamp01((f - T.hook.send) / (flightEnd - T.hook.send)));
    const lift = f >= T.hook.send && f < T.hook.send + 4 ? Math.sin((Math.PI * (f - T.hook.send)) / 4) : 0;
    const arc = -Math.sin(Math.PI * u) * 120;
    const b = { x: lerp(from.x, to.x, u), y: lerp(from.y, to.y, u) + arc, w: lerp(from.w, to.w, u), h: lerp(from.h, to.h, u), fs: lerp(from.fs, to.fs, u) };
    const s = 1 + 0.06 * lift;
    const caretOn = f < T.hook.send && Math.floor(f / 5) % 2 === 0;
    // the bubble grows in as "hi" is typed (frame 0 already shows "h" in its bubble)
    const grow = springAt(f, fps, -3, { damping: 12, mass: 0.5, stiffness: 300 });
    const pop = f >= T.hook.keyI ? keys(f, [[T.hook.keyI, 1.08], [T.hook.keyI + 4, 1, "overshoot"]]) : 1;
    flight = (
      <g transform={`translate(${b.x} ${b.y + b.h}) scale(${s * pop * grow}) translate(${-b.x} ${-(b.y + b.h)})`}>
        <rect x={b.x} y={b.y} width={b.w} height={b.h} rx={Math.min(b.h * 0.3, 56)} fill={UI.outBubble} />
        <path d={`M ${b.x + b.w - b.h * 0.12} ${b.y} L ${b.x + b.w + b.h * 0.16} ${b.y} Q ${b.x + b.w + b.h * 0.02} ${b.y + b.h * 0.12} ${b.x + b.w - 2} ${b.y + b.h * 0.3} Z`} fill={UI.outBubble} />
        <text x={b.x + (b.h * 0.2 * b.fs) / hk.S} y={b.y + b.h * 0.76} fill={u > 0.6 ? UI.text : C.violet} fontFamily={FONT_STACK} fontWeight={u > 0.6 ? 400 : 500} fontSize={b.fs} letterSpacing={`${lerp(hk.spec.tracking, 0, u)}em`}>
          {typed}
        </text>
        {caretOn ? <rect x={b.x + padX + hiW + 8} y={b.y + b.h * 0.18} width={hk.S * 0.06} height={b.h * 0.64} fill={C.violet} /> : null}
      </g>
    );
  }

  const L = endCardLayout();
  const endHead = layoutText(["WhatsApp", "event setups"], "h1", L.place.x + 0.75 * L.place.k, 336);

  return (
    <AbsoluteFill style={{ background: C.warm }}>
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
        <defs>
          <clipPath id={`${sid}-win`}>
            <rect x={win.x} y={win.y} width={W - 2 * win.x} height={H - win.y + 200} rx={win.r} />
          </clipPath>
          {mb ? (
            <filter id={`${sid}-mb`} x={-W} y={-H} width={3 * W} height={3 * H} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
              <feGaussianBlur stdDeviation={`${mb.std.toFixed(2)} 0`} />
            </filter>
          ) : null}
          {sb > 0 ? (
            <filter id={`${sid}-sb`} x={-2000} y={-4000} width={6000} height={10000} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
              <feGaussianBlur stdDeviation={`0 ${sb.toFixed(2)}`} />
            </filter>
          ) : null}
        </defs>

        {/* ---------------- world: the phone under the camera, seen through the window */}
        {worldOn ? (
          <g clipPath={open < 1 ? `url(#${sid}-win)` : undefined}>
            <rect x={0} y={0} width={W} height={H} fill={C.warm} />
            <g transform={mb ? `rotate(${mb.deg.toFixed(3)} ${W / 2} ${H / 2})` : undefined} filter={mb ? `url(#${sid}-mb)` : undefined}>
              <g transform={mb ? `rotate(${(-mb.deg).toFixed(3)} ${W / 2} ${H / 2})` : undefined}>
                {mb ? <rect x={-W} y={-H} width={3 * W} height={3 * H} fill={C.warm} /> : null}
                <g transform={camTransform(cam)}>
                  <Phone f={f} typed={sent ? "" : typed} caret={false} pressed={pressed} sendPress={sendPress} hideHi={f < flightEnd} hideStamp={hideStamp} scrollBlurId={sb > 0 ? `${sid}-sb` : null} sid={sid} />
                  {f < T.hook.send + 14 ? <Thumb x={th.x} y={th.y} lift={th.lift} /> : null}
                </g>
              </g>
            </g>
          </g>
        ) : null}

        {/* stamp handed from the world to the screen during the pull-out (same pixels, so no visible cut) */}
        {stampScreen && f < detach ? (
          (() => {
            const p = toScreen(cam, stampW.x, stampW.y);
            const det = 1 - prog(f, T.pull[0] + 1, 6, "exit");
            return (
              <g transform={`translate(${p.x} ${p.y}) rotate(${cam.r}) scale(${cam.z})`}>
                <Stamp x={0} y={0} f={f} detail={det} />
              </g>
            );
          })()
        ) : null}

        {/* ---------------- hook headline */}
        {win.y > -200 && f < T.hook.open[1] ? (
          <g transform={`translate(0 ${(win.y - HOOK_TOP) * 1.08})`}>
            <TextBlock layout={hk.head} frame={f} color={C.violet} />
          </g>
        ) : null}
        {flight}

        {/* ---------------- kinetic labels on the replies */}
        <Sticker f={f} />

        {/* ---------------- payoff type: one sentence per hit, the blue dot is every full stop */}
        {f >= detach && f < 350 ? (
          <g transform={`translate(540 ${860 + typeShake}) scale(${1 + typePunch}) translate(-540 -860)`}>
            {ty.map((t, k) => (
              <Sentence key={k} t={t} f={f} hit={T.lines[k]} next={T.lines[k + 1] ?? 9999} last={k === ty.length - 1} sid={sid} k={k} />
            ))}
            {hero}
          </g>
        ) : null}

        {/* ---------------- end card */}
        {f >= 337 ? (
          <g>
            <TextBlock layout={endHead} frame={f} color={C.violet} reveal={{ start: T.end.head - 6, stagger: 3, dur: 9, by: "line" }} />
            <EndCard frame={f} fps={fps} beats={T.end.dots as [number, number, number]} heroFrom={stops[2]} heroDepart={T.end.heroDepart} />
          </g>
        ) : null}
      </svg>
      {muted ? null : <Html5Audio src={scoreWav} />}
    </AbsoluteFill>
  );
};
