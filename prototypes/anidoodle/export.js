// export.js — operator tools: a 9:16 "making-of" reel of one guest's drawing (WebM/MP4 via MediaRecorder),
// the wall as a PNG, and the drawing archive as JSON. Runs off-stage on its own canvas, so it never
// touches the wall's clock. Reels are rendered frame by frame (requestFrame), so they never drop frames.
import { MEDIA } from './media.js';

const pad3 = (n) => String(n).padStart(3, '0');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;

export function download(blob, name) {
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: name });
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}
export const downloadJSON = (obj, name) => download(new Blob([JSON.stringify(obj)], { type: 'application/json' }), name);

/** draw one reel frame at time t (s). Layout in a 1080×1920 frame; the drawing is the hero. */
export function reelFrame(g, d, t, { W = 1080, H = 1920, theme, colors, medium, mopts, copy, replay = 4.6, lead = 0.5 }) {
  const u = Math.min(W, H);
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  g.fillStyle = theme.colors.bg; g.fillRect(0, 0, W, H);
  const p = clamp((t - lead) / replay);
  const S = W * 0.82, x0 = (W - S) / 2, y0 = H * 0.47 - S / 2;
  g.save(); g.translate(x0, y0); g.scale(S, S); MEDIA[medium].draw(g, d, p, colors, S, mopts); g.restore();
  const txt = (s, x, y, px, w = 500, col = theme.colors.ink, align = 'center', track = 0) => { g.font = theme.fontCSS(px, w); g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.letterSpacing = track + 'em'; g.fillText(s, x, y); g.letterSpacing = '0em'; };
  txt(String(copy.reelTop || 'Drawn live').toUpperCase(), W / 2, H * 0.105, u * 0.026, 500, theme.colors.muted, 'center', 0.16);
  txt(copy.event || copy.title || '', W / 2, H * 0.145, u * 0.056, 600, theme.colors.ink, 'center', -0.02);
  const fin = clamp((t - lead - replay) / 0.6);
  g.globalAlpha = 0.35 + 0.65 * fin;
  txt(`${copy.numberPrefix || 'No.'} ${pad3(d.no)}`, W / 2, H * 0.795, u * 0.034, 500, theme.colors.ink, 'center', 0.02);
  txt(String(MEDIA[medium].label).toUpperCase(), W / 2, H * 0.825, u * 0.022, 500, theme.colors.muted, 'center', 0.16);
  g.globalAlpha = 1;
  if (theme.logo && theme.logo.kind !== 'none') theme.logo.draw(g, W / 2, H * 0.915, W * 0.2, { align: 'center', color: theme.colors.ink, dotColor: theme.colors.accent });
}

export async function exportReel(d, o) {
  const fps = 30, W = 1080, H = 1920, lead = 0.5, replay = o.replay || 4.6, hold = 2.4, N = Math.round((lead + replay + hold) * fps);
  const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  const stream = c.captureStream(0), track = stream.getVideoTracks()[0];
  const types = ['video/mp4;codecs=avc1', 'video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'];
  const mimeType = types.find(t => window.MediaRecorder && MediaRecorder.isTypeSupported(t));
  if (!mimeType) { console.warn('[anidoodle] MediaRecorder unavailable: exporting a PNG of the finished drawing instead'); reelFrame(g, d, 99, { ...o, W, H, lead, replay }); return new Promise(r => c.toBlob(b => { download(b, `drawing-${pad3(d.no)}.png`); r(); })); }
  const rec = new MediaRecorder(stream, { mimeType, videoBitsPerSecond: 10e6 }), chunks = [];
  rec.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  const done = new Promise(r => rec.onstop = r);
  rec.start();
  for (let i = 0; i < N; i++) { reelFrame(g, d, i / fps, { ...o, W, H, lead, replay }); track.requestFrame?.(); await sleep(1000 / fps); o.onProgress?.(i / N); }
  rec.stop(); await done;
  const ext = mimeType.includes('mp4') ? 'mp4' : 'webm';
  download(new Blob(chunks, { type: mimeType.split(';')[0] }), `drawing-${pad3(d.no)}-reel.${ext}`);
}
