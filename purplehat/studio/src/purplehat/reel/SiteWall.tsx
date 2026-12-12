import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "../t8/fonts";
import { C, cl, inCubic, lerp, outBack, outExpo, pr } from "../t8/theme";

/** The sites (slug = capture file stem) — every one is real work. */
export const SITES: { name: string; slug: string; url: string }[] = [
  { name: "TGASICON 2026", slug: "tgasicon-2026", url: "tgasicon2026.com" },
  { name: "Neurotrauma 2026", slug: "neurotrauma-2026-new-build", url: "neurotrauma2026.com" },
  { name: "OSSAPCON 2026", slug: "ossapcon-2026-new-build", url: "ossapcon2026.com" },
  { name: "TASM 2026", slug: "tasm-2026", url: "tasm2026.com" },
  { name: "IHC 2026 India", slug: "ihc-2026-india", url: "ihc2026india.org" },
  { name: "ISCSGCON 2026", slug: "iscsgcon-2026-hyderabad", url: "iscsgcon2026hyderabad.com" },
  { name: "TASCON 2026", slug: "tascon-2026", url: "tascon2026.com" },
  { name: "IACTS CME 2026", slug: "iacts-technocollege-cme-2026", url: "iactstechnocollegecme2026.com" },
  { name: "ISSH Midterm CME", slug: "issh-midterm-cme-2026", url: "isshmidtermcme2026.com" },
  { name: "Epilepsy Association", slug: "epilepsy-association-secunderabad", url: "epilepsyassociation-secunderabad.in" },
  { name: "Call for Blood", slug: "call-for-blood-foundation", url: "callforbloodfoundation.com" },
];

const Browser: React.FC<{ slug: string; url: string; w: number; start: number }> = ({ slug, url, w, start }) => {
  const h = w * (900 / 1440);
  return (
    <div style={{ width: w, borderRadius: 14, overflow: "hidden", background: "#fff", boxShadow: "0 30px 60px rgba(23,17,43,0.28), 0 6px 14px rgba(23,17,43,0.18)" }}>
      <div style={{ height: 30, background: "#ece9f3", display: "flex", alignItems: "center", gap: 7, padding: "0 12px" }}>
        {["#ff6058", "#ffbd2e", "#28c940"].map((c) => (
          <div key={c} style={{ width: 10, height: 10, borderRadius: 5, background: c }} />
        ))}
        <div style={{ marginLeft: 10, flex: 1, height: 18, borderRadius: 9, background: "#fff", fontFamily: F.mono, fontSize: 11, color: "#6b6580", display: "flex", alignItems: "center", padding: "0 10px" }}>{url}</div>
      </div>
      <div style={{ width: w, height: h, overflow: "hidden" }}>
        <OffthreadVideo src={staticFile(`reel/sites/${slug}-desktop.mp4`)} startFrom={start} muted style={{ width: w, height: h, objectFit: "cover" }} />
      </div>
    </div>
  );
};

const Phone: React.FC<{ slug: string; w: number; start: number }> = ({ slug, w, start }) => {
  const h = w * (932 / 430);
  return (
    <div style={{ width: w + 16, padding: 8, borderRadius: 42, background: "#17112b", boxShadow: "0 30px 60px rgba(23,17,43,0.32)" }}>
      <div style={{ width: w, height: h, borderRadius: 34, overflow: "hidden", position: "relative", background: "#fff" }}>
        <OffthreadVideo src={staticFile(`reel/sites/${slug}-phone.mp4`)} startFrom={start} muted style={{ width: w, height: h, objectFit: "cover" }} />
        <div style={{ position: "absolute", top: 8, left: "50%", marginLeft: -36, width: 72, height: 20, borderRadius: 10, background: "#17112b" }} />
      </div>
    </div>
  );
};

/** Section 7 — the wall of sites: a drifting 3D bento of browsers and phones, all scrolling. 6 s at 60 fps. */
export const SiteWall: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, width: W, height: H } = useVideoConfig();
  const t = frame / fps;
  const portrait = H > W;
  const B = 0.5; // beat at 120 BPM
  // portrait: three columns; landscape: five, with the first sites repeated so the wall stays full
  const nc = portrait ? 3 : 5;
  const colW = portrait ? 540 : 430;
  const slots = portrait ? SITES.length : 15;
  const cols: { kind: "b" | "p"; i: number; k: number }[][] = Array.from({ length: nc }, () => []);
  for (let k = 0; k < slots; k++) {
    const i = k % SITES.length;
    cols[k % nc].push({ kind: i % 4 === 1 ? "p" : "b", i, k });
  }
  const colTop = (ci: number) => (portrait ? 40 + (ci === 1 ? -200 : ci === 2 ? 120 : 0) : [-60, -260, 40, -180, -20][ci]);
  const drift = portrait ? lerp(160, -520, t / 6) : lerp(120, -260, t / 6);
  const tilt = lerp(1, 0.86, outExpo(pr(t, 0, 1.2)));
  const count = Math.min(SITES.length, Math.floor(pr(t, 0.4, 2.6) * SITES.length + 0.999));
  return (
    <AbsoluteFill style={{ background: C.cream, overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `perspective(2400px) rotateX(${20 * tilt}deg) rotateZ(${-12 * tilt}deg) translateY(${drift}px)`,
          transformOrigin: "50% 45%",
        }}
      >
        {cols.map((col, ci) => (
          <div key={ci} style={{ position: "absolute", left: W / 2 + (ci - (nc - 1) / 2) * colW - (colW - 60) / 2, top: colTop(ci), display: "flex", flexDirection: "column", gap: 40, width: colW - 60, alignItems: "center" }}>
            {col.map(({ kind, i, k }) => {
              const s = SITES[i];
              const at = (k * B) / 4; // on the 16ths
              const pop = outBack(pr(t, at, at + 0.35), 1.6);
              const start = Math.round((k * 37) % 120);
              return (
                <div key={k} style={{ transform: `translateY(${(1 - cl(pop)) * 220}px) scale(${0.85 + 0.15 * pop})`, opacity: cl(pop * 2) }}>
                  {kind === "b" ? <Browser slug={s.slug} url={s.url} w={portrait ? 460 : 360} start={start} /> : <Phone slug={s.slug} w={portrait ? 220 : 170} start={start} />}
                  <div style={{ fontFamily: F.mono, fontSize: 18, letterSpacing: 2, color: C.ink, marginTop: 12, opacity: 0.75 }}>{`${String(i + 1).padStart(2, "0")} · ${s.name.toUpperCase()}`}</div>
                </div>
              );
            })}
          </div>
        ))}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: portrait ? "linear-gradient(to top, rgba(246,244,239,0.97) 0%, rgba(246,244,239,0.9) 22%, rgba(246,244,239,0) 40%)" : "linear-gradient(to top right, rgba(246,244,239,0.97) 0%, rgba(246,244,239,0.88) 28%, rgba(246,244,239,0) 48%)" }} />
      {/* soft light from the top-left, a vignette, then the caption */}
      <AbsoluteFill style={{ background: "radial-gradient(120% 80% at 20% 0%, rgba(255,250,240,0.35), rgba(23,17,43,0) 50%, rgba(23,17,43,0.28) 100%)" }} />
      <Sequence from={Math.round(1.0 * fps)}>
        <AbsoluteFill style={{ justifyContent: "flex-end", padding: portrait ? "0 70px 150px" : "0 90px 80px" }}>
          <div style={{ fontFamily: F.mono, fontSize: 24, letterSpacing: 6, color: C.purple, fontWeight: 700 }}>WEBSITES & PLATFORMS</div>
          <div style={{ fontFamily: F.num, fontWeight: 800, fontSize: 96, lineHeight: 1, color: C.ink, marginTop: 14 }}>
            {String(count).padStart(2, "0")}
            <span style={{ fontFamily: F.serif, fontStyle: "italic", fontWeight: 400, fontSize: 64, marginLeft: 18 }}>conference sites</span>
          </div>
          <div style={{ fontFamily: F.mono, fontSize: 20, letterSpacing: 3, color: C.ink, opacity: 0.6, marginTop: 14 }}>REGISTRATION · ABSTRACTS · PROGRAMMES · 2024–26</div>
        </AbsoluteFill>
      </Sequence>
      <AbsoluteFill style={{ background: C.cream, opacity: 1 - outExpo(pr(t, 0, 0.25)) }} />
      <AbsoluteFill style={{ background: C.ink, opacity: inCubic(pr(t, 5.8, 6)) }} />
    </AbsoluteFill>
  );
};
