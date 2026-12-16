// plate.js — the "camera plate" the worlds are rendered from, at the frame's aspect (long side 960 px):
//   lum  : the picture (live camera, or a synthetic gallery room with people for demo / capture / no-camera)
//   mask : the person matte (MediaPipe selfie segmentation live, or the synthetic figures)
// The same lum canvas is what gets sent to the FluxRT bridge, so the AI sees exactly what the fallback sees.

const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const sstep = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const g = (v) => { const c = Math.round(clamp(v) * 255); return `rgb(${c},${c},${c})`; };

export function createPlate() {
  const lum = document.createElement('canvas'), mask = document.createElement('canvas');
  const room = document.createElement('canvas');
  const L = lum.getContext('2d', { willReadFrequently: false }), Mk = mask.getContext('2d');
  const plate = { lum, mask, w: 0, h: 0, source: 'scene' };
  const walkers = new Map(); // per person: smoothed x, walk phase

  plate.resize = (fw, fh) => {
    const s = 960 / Math.max(fw, fh);
    const w = Math.round(fw * s), h = Math.round(fh * s);
    if (w === plate.w && h === plate.h) return;
    plate.w = lum.width = mask.width = room.width = w; plate.h = lum.height = mask.height = room.height = h;
    drawRoom();
  };

  // ---------- the synthetic room: a quiet gallery with an arched doorway, two pilasters and a sphere on a plinth ----------
  function drawRoom() {
    const c = room.getContext('2d'), W = plate.w, H = plate.h, s = H, cx = W / 2, hz = 0.7 * H;
    c.fillStyle = g(0.62); c.fillRect(0, 0, W, H);
    // wall light pool from the upper left (source data only: the print styles quantise it into lines / dots / layers)
    let gr = c.createRadialGradient(cx - 0.45 * s, 0.05 * s, 0, cx - 0.45 * s, 0.05 * s, 1.5 * s);
    gr.addColorStop(0, g(0.95)); gr.addColorStop(1, g(0.6)); c.fillStyle = gr; c.fillRect(0, 0, W, hz);
    // floor
    gr = c.createLinearGradient(0, hz, 0, H); gr.addColorStop(0, g(0.5)); gr.addColorStop(1, g(0.26)); c.fillStyle = gr; c.fillRect(0, hz, W, H - hz);
    c.fillStyle = g(0.3); c.fillRect(0, hz - 0.012 * s, W, 0.012 * s); // skirting
    // pilasters
    for (const sx of [-1, 1]) {
      const x = cx + sx * 0.66 * s, pw = 0.07 * s;
      c.fillStyle = g(sx < 0 ? 0.8 : 0.62); c.fillRect(x - pw / 2, 0, pw, hz - 0.012 * s);
      c.fillStyle = g(sx < 0 ? 0.6 : 0.42); c.fillRect(x + (sx < 0 ? pw / 2 - 0.016 * s : -pw / 2), 0, 0.016 * s, hz - 0.012 * s);
    }
    // arched doorway: architrave, deep interior, lit threshold
    const aw = 0.44 * s, top = 0.1 * s, ar = aw / 2;
    const arch = (inset) => { c.beginPath(); c.moveTo(cx - ar + inset, hz); c.lineTo(cx - ar + inset, top + ar); c.arc(cx, top + ar, ar - inset, Math.PI, 0); c.lineTo(cx + ar - inset, hz); c.closePath(); };
    // the doorway opens onto a bright white room: the guest is always silhouetted against "another world"
    arch(-0.034 * s); c.fillStyle = g(0.4); c.fill();
    arch(0); c.fillStyle = g(0.97); c.fill();
    c.save(); arch(0); c.clip();
    c.fillStyle = g(0.84); c.fillRect(cx - ar, hz - 0.16 * s, aw, 0.16 * s);
    c.fillStyle = g(0.72); c.fillRect(cx + ar - 0.045 * s, top, 0.045 * s, hz); // reveal on the shadow side
    c.restore();
    c.beginPath(); c.moveTo(cx - ar, hz); c.lineTo(cx + ar, hz); c.lineTo(cx + ar * 1.4, H); c.lineTo(cx - ar * 1.4, H); c.closePath();
    gr = c.createLinearGradient(0, hz, 0, H); gr.addColorStop(0, g(0.82)); gr.addColorStop(1, g(0.4)); c.fillStyle = gr; c.fill();
    // plinth + sphere (lit from the upper left)
    const px = cx + 0.5 * s, pt = 0.5 * s, pwid = 0.13 * s;
    c.fillStyle = g(0.66); c.fillRect(px - pwid / 2, pt, pwid, hz + 0.05 * s - pt);
    c.fillStyle = g(0.84); c.beginPath(); c.moveTo(px - pwid / 2, pt); c.lineTo(px + pwid / 2, pt); c.lineTo(px + pwid / 2 - 0.015 * s, pt - 0.02 * s); c.lineTo(px - pwid / 2 + 0.015 * s, pt - 0.02 * s); c.fill();
    c.fillStyle = g(0.45); c.fillRect(px + pwid / 2 - 0.03 * s, pt, 0.03 * s, hz + 0.05 * s - pt);
    const sr = 0.07 * s, sy = pt - 0.02 * s - sr;
    gr = c.createRadialGradient(px - sr * 0.4, sy - sr * 0.45, sr * 0.05, px, sy, sr);
    gr.addColorStop(0, g(0.96)); gr.addColorStop(0.7, g(0.5)); gr.addColorStop(1, g(0.24));
    c.fillStyle = gr; c.beginPath(); c.arc(px, sy, sr, 0, 7); c.fill();
    c.fillStyle = 'rgba(0,0,0,0.28)'; c.beginPath(); c.ellipse(px + 0.1 * s, hz + 0.055 * s, 0.11 * s, 0.014 * s, 0, 0, 7); c.fill();
  }

  // ---------- a figure: simple tailored silhouette with a 2-bone arm IK and a walk cycle ----------
  // f: { x (plate px), presence, walk (phase), stride (0..1), arms: [{ raise, pinch }] for screen-left / screen-right }
  function pose(f) {
    const H = plate.h, Hf = 0.8 * H, feet = 0.955 * H, x = f.x;
    const P = (u, v) => [x + u * Hf, feet + v * Hf];
    const sw = Math.sin(f.walk) * 0.075 * f.stride;
    const arms = f.arms.map((a, i) => {
      const sx = i === 0 ? -1 : 1;
      const [shx, shy] = P(sx * 0.118, -0.79);
      const rest = [sx * 0.165 + (i === 0 ? sw : -sw) * 0.5, -0.43];
      const up = [sx * 0.29, -0.7];
      const r = sstep(a.raise);
      const [tx, ty] = P(rest[0] + (up[0] - rest[0]) * r, rest[1] + (up[1] - rest[1]) * r);
      const A = 0.2 * Hf, B = 0.19 * Hf;
      const dx = tx - shx, dy = ty - shy, d = Math.hypot(dx, dy) || 1, dd = clamp(d, 1, A + B - 0.5);
      const ang = Math.atan2(dy, dx), ca = clamp((A * A + dd * dd - B * B) / (2 * A * dd), -1, 1);
      const el = ang + sx * Math.acos(ca);
      return { sh: [shx, shy], el: [shx + Math.cos(el) * A, shy + Math.sin(el) * A], hand: [shx + dx / d * dd, shy + dy / d * dd], pinch: a.pinch, raise: r };
    });
    return { H, Hf, feet, x, P, sw, arms };
  }
  function figure(c, f, maskOnly) {
    const { Hf, feet, x, P, sw, arms } = pose(f);
    const col = (v) => maskOnly ? '#fff' : g(v);
    c.lineCap = 'round'; c.lineJoin = 'round';
    // legs: tapered trouser legs with a walk cycle, shoes
    for (const [sx, ph] of [[-1, sw], [1, -sw]]) {
      const lift = Math.max(0, Math.cos(f.walk + (sx < 0 ? 0 : Math.PI))) * 0.02 * f.stride;
      const [hx, hy] = P(sx * 0.05, -0.49), [kx, ky] = P(sx * 0.052 + ph * 0.5, -0.26 - lift * 0.5), [fx, fy] = P(sx * 0.052 + ph, -0.03 - lift);
      c.fillStyle = col(0.19); c.beginPath();
      c.moveTo(hx - 0.05 * Hf, hy); c.lineTo(hx + 0.05 * Hf, hy); c.lineTo(kx + 0.034 * Hf, ky); c.lineTo(fx + 0.027 * Hf, fy); c.lineTo(fx - 0.027 * Hf, fy); c.lineTo(kx - 0.036 * Hf, ky); c.closePath(); c.fill();
      c.fillStyle = col(0.08); c.beginPath(); c.ellipse(fx + sx * 0.012 * Hf, fy + 0.008 * Hf, 0.045 * Hf, 0.019 * Hf, 0, 0, 7); c.fill();
    }
    // coat: sloped shoulders, gentle waist, flared hem, lapels
    c.fillStyle = col(0.27); c.beginPath();
    c.moveTo(...P(-0.06, -0.852)); c.bezierCurveTo(...P(-0.12, -0.845), ...P(-0.145, -0.83), ...P(-0.142, -0.77));
    c.bezierCurveTo(...P(-0.135, -0.66), ...P(-0.112, -0.58), ...P(-0.116, -0.5));
    c.lineTo(...P(-0.128, -0.39)); c.quadraticCurveTo(...P(0, -0.375), ...P(0.128, -0.39));
    c.lineTo(...P(0.116, -0.5)); c.bezierCurveTo(...P(0.112, -0.58), ...P(0.135, -0.66), ...P(0.142, -0.77));
    c.bezierCurveTo(...P(0.145, -0.83), ...P(0.12, -0.845), ...P(0.06, -0.852)); c.closePath(); c.fill();
    if (!maskOnly) {
      c.fillStyle = g(0.84); c.beginPath(); c.moveTo(...P(-0.04, -0.852)); c.lineTo(...P(0.04, -0.852)); c.lineTo(...P(0.004, -0.66)); c.lineTo(...P(-0.004, -0.66)); c.closePath(); c.fill();
      c.fillStyle = g(0.2); for (const sx of [-1, 1]) { c.beginPath(); c.moveTo(...P(sx * 0.04, -0.852)); c.lineTo(...P(sx * 0.062, -0.84)); c.lineTo(...P(sx * 0.03, -0.72)); c.lineTo(...P(sx * 0.006, -0.66)); c.closePath(); c.fill(); }
      c.fillStyle = g(0.33); c.fillRect(x - 0.003 * Hf, feet - 0.66 * Hf, 0.006 * Hf, 0.26 * Hf);
    }
    // neck, hair volume, face
    c.fillStyle = col(0.6); c.fillRect(x - 0.021 * Hf, feet - 0.888 * Hf, 0.042 * Hf, 0.05 * Hf);
    c.fillStyle = col(0.11); c.beginPath(); c.ellipse(...P(0.003, -0.938), 0.061 * Hf, 0.07 * Hf, 0.08, 0, 7); c.fill();
    c.fillStyle = col(0.72); c.beginPath(); c.ellipse(...P(0, -0.905), 0.046 * Hf, 0.059 * Hf, 0, 0, 7); c.fill();
    if (!maskOnly) { c.fillStyle = g(0.11); c.beginPath(); c.ellipse(...P(-0.012, -0.952), 0.055 * Hf, 0.028 * Hf, -0.25, Math.PI * 0.95, Math.PI * 2.05); c.fill(); }
    // arms
    for (const a of arms) {
      c.strokeStyle = col(0.31); c.lineWidth = 0.062 * Hf; c.beginPath(); c.moveTo(...a.sh); c.lineTo(...a.el); c.stroke();
      c.lineWidth = 0.052 * Hf; c.beginPath(); c.moveTo(...a.el); c.lineTo(...a.hand); c.stroke();
      c.fillStyle = col(0.66); c.beginPath(); c.ellipse(...a.hand, 0.026 * Hf, 0.031 * Hf, 0, 0, 7); c.fill();
    }
  }

  /** advance walk cycles (call from update with the fixed dt). people: [{ id, x (plate px) }] */
  plate.step = (people, dt) => {
    const H = plate.h, seen = new Set();
    for (const p of people) {
      let wk = walkers.get(p.id); if (!wk) { wk = { x: p.x, walk: 0, stride: 0 }; walkers.set(p.id, wk); }
      const speed = dt > 0 ? Math.abs(p.x - wk.x) / dt / H : 0; wk.x = p.x;
      wk.walk += speed * dt * 11; wk.stride += (clamp(speed * 3.2) - wk.stride) * Math.min(1, dt * 6);
      p.walk = wk.walk; p.stride = wk.stride; seen.add(p.id);
    }
    for (const id of walkers.keys()) if (!seen.has(id)) walkers.delete(id);
  };
  /** hand positions (plate px) for people that have been stepped */
  plate.hands = (people) => people.flatMap(p => pose(p).arms.map((a, i) => ({ id: p.id + ':' + i, x: a.hand[0], y: a.hand[1], pinch: a.pinch, raise: a.raise, presence: p.presence })));

  /** draw the synthetic plate. people: stepped [{ id, x (plate px), presence, walk, stride, arms }] */
  plate.scene = (people) => {
    plate.source = 'scene';
    const W = plate.w, H = plate.h;
    L.globalAlpha = 1; L.drawImage(room, 0, 0);
    Mk.globalAlpha = 1; Mk.fillStyle = '#000'; Mk.fillRect(0, 0, W, H);
    for (const p of [...people].sort((a, b) => a.x - b.x)) {
      L.fillStyle = `rgba(0,0,0,${0.3 * p.presence})`; L.beginPath(); L.ellipse(p.x + 0.12 * H, 0.962 * H, 0.2 * H, 0.022 * H, 0, 0, 7); L.fill();
      L.globalAlpha = p.presence; Mk.globalAlpha = p.presence;
      figure(L, p, false); figure(Mk, p, true);
      L.globalAlpha = 1; Mk.globalAlpha = 1;
    }
  };

  /** live plate from the camera: draw the kit's mapped video + mask, cropped to the frame rect (output px). */
  plate.camera = (input, frame) => {
    plate.source = 'camera';
    const k = plate.w / frame[2];
    L.setTransform(k, 0, 0, k, -frame[0] * k, -frame[1] * k); L.fillStyle = '#000'; L.fillRect(frame[0], frame[1], frame[2], frame[3]);
    const ok = input.drawVideo(L, 1); L.setTransform(1, 0, 0, 1, 0, 0);
    Mk.setTransform(k, 0, 0, k, -frame[0] * k, -frame[1] * k); Mk.fillStyle = '#000'; Mk.fillRect(frame[0], frame[1], frame[2], frame[3]);
    if (input.mask) input.drawMask(Mk); Mk.setTransform(1, 0, 0, 1, 0, 0);
    return ok;
  };

  plate.reset = () => walkers.clear();
  return plate;
}
