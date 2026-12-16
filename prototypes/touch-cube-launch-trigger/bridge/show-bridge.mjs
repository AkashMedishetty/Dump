// show-bridge — zero-dependency glue between the cube, the show screen and the show's other systems (Node ≥ 18).
//   node bridge/show-bridge.mjs [config.json] [--dry]
//
//   cube (Ethernet, OSC/UDP → :9000)  ──►  bridge  ──►  show screen(s) over WebSocket ws://<this-pc>:8790/ws
//   show screen state/cues            ──►  bridge  ──►  cube (/cube/state), lighting / laser / media (OSC), Art-Net DMX
//   desk or QLab (/show/go /show/reset /show/arm) ──► bridge ──► show screen (backup GO from the stage manager)
//
// --dry logs every outgoing message instead of sending it (rehearse cue mapping without the venue network).
import http from 'http'; import crypto from 'crypto'; import dgram from 'dgram'; import fs from 'fs'; import path from 'path';

const here = path.dirname(new URL(import.meta.url).pathname);
const args = process.argv.slice(2), DRY = args.includes('--dry');
const cfgPath = args.find(a => a.endsWith('.json')) || path.join(here, 'config.json');
const cfg = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const t0 = Date.now(), log = (...a) => console.log(`[bridge ${((Date.now() - t0) / 1000).toFixed(1).padStart(7)}s]`, ...a);

// ---------------- OSC (1.0: int32, float32, string; no bundles needed) ----------------
const pad4 = (n) => (n + 3) & ~3;
const oscStr = (s) => { const b = Buffer.from(String(s) + '\0'); const o = Buffer.alloc(pad4(b.length)); b.copy(o); return o; };
export function oscEncode(addr, list = []) {
  let tags = ',', parts = [];
  for (const v of list) {
    if (typeof v === 'number' && Number.isInteger(v)) { tags += 'i'; const b = Buffer.alloc(4); b.writeInt32BE(v); parts.push(b); }
    else if (typeof v === 'number') { tags += 'f'; const b = Buffer.alloc(4); b.writeFloatBE(v); parts.push(b); }
    else { tags += 's'; parts.push(oscStr(v)); }
  }
  return Buffer.concat([oscStr(addr), oscStr(tags), ...parts]);
}
export function oscDecode(buf) {
  let o = 0; const str = () => { const e = buf.indexOf(0, o); const s = buf.toString('utf8', o, e); o = pad4(e + 1); return s; };
  const addr = str(); if (o >= buf.length) return { addr, args: [] };
  const tags = str(), out = [];
  for (const t of tags.slice(1)) {
    if (t === 'i') { out.push(buf.readInt32BE(o)); o += 4; } else if (t === 'f') { out.push(buf.readFloatBE(o)); o += 4; }
    else if (t === 's') out.push(str()); else if (t === 'T') out.push(1); else if (t === 'F') out.push(0);
  }
  return { addr, args: out };
}

// ---------------- Art-Net (ArtDmx) ----------------
const universes = new Map();       // universe → { data: Buffer(512), seq }
function artDmx(u) {
  const U = universes.get(u); U.seq = (U.seq % 255) + 1;
  const h = Buffer.alloc(18); h.write('Art-Net\0', 0, 'latin1'); h.writeUInt16LE(0x5000, 8); h[10] = 0; h[11] = 14;
  h[12] = U.seq; h[13] = 0; h[14] = u & 0xff; h[15] = (u >> 8) & 0x7f; h.writeUInt16BE(512, 16);
  return Buffer.concat([h, U.data]);
}

// ---------------- UDP ----------------
const udp = dgram.createSocket({ type: 'udp4', reuseAddr: true });
udp.on('listening', () => { udp.setBroadcast(true); log(`OSC in on udp/${cfg.oscIn}`); });
udp.on('error', (e) => log('udp error', e.message));
function udpSend(buf, host, port, what) {
  if (DRY || !host) { log(`${DRY ? 'dry' : 'no host'} →`, what); return; }
  udp.send(buf, port, host, (e) => e && log('send failed', host, port, e.message));
}
function sendTarget(name, act) {
  const T = cfg.targets[name]; if (!T) return log('unknown target', name);
  if (T.type === 'osc') udpSend(oscEncode(act.osc, act.args || []), T.host, T.port, `${name} ${act.osc} ${JSON.stringify(act.args || [])}`);
  else if (T.type === 'artnet') {
    const u = T.universe || 0; if (!universes.has(u)) universes.set(u, { data: Buffer.alloc(512), seq: 0 });
    const U = universes.get(u), ch = Math.max(1, Math.min(512, act.channel)) - 1;
    U.data[ch] = act.value ?? 255; udpSend(artDmx(u), T.host, 6454, `${name} artnet u${u} ch${act.channel}=${U.data[ch]}`);
    if (act.holdMs) setTimeout(() => { U.data[ch] = 0; udpSend(artDmx(u), T.host, 6454, `${name} artnet u${u} ch${act.channel}=0`); }, act.holdMs);
  }
}
setInterval(() => { for (const [u] of universes) { const T = Object.values(cfg.targets).find(t => t.type === 'artnet' && (t.universe || 0) === u); if (T && !DRY) udp.send(artDmx(u), 6454, T.host); } }, 1000); // Art-Net keep-alive

// ---------------- cube ----------------
let cubeAddr = cfg.cube.host ? { host: cfg.cube.host, port: cfg.cube.port } : null, cubeSeen = 0, cubeInfo = null, padMask = 0;
function toCube(addr, a) { if (cubeAddr) udpSend(oscEncode(addr, a), cubeAddr.host, cubeAddr.port, `cube ${addr} ${a.join(' ')}`); }
udp.on('message', (buf, rinfo) => {
  let m; try { m = oscDecode(buf); } catch { return; }
  if (m.addr.startsWith('/cube/')) {
    if (!cfg.cube.host) cubeAddr = { host: rinfo.address, port: cfg.cube.port };
    if (!cubeSeen) log('cube online at', rinfo.address);
    cubeSeen = Date.now();
    if (m.addr === '/cube/pad') { const [i, d] = m.args; padMask = d ? padMask | (1 << i) : padMask & ~(1 << i); toScreens({ t: 'pad', i, down: !!d }); log(`pad ${i + 1} ${d ? 'ON' : 'off'}`); }
    else if (m.addr === '/cube/hb') { padMask = m.args[1] | 0; toScreens({ t: 'hb', mask: padMask, up: m.args[0] }); }
    else if (m.addr === '/cube/hello') { cubeInfo = { fw: m.args[0], pads: m.args[1] }; toScreens({ t: 'hello', ...cubeInfo }); log('cube hello', cubeInfo); }
    else if (m.addr === '/cube/go') { log('cube fired GO (standalone)'); }
  } else if (m.addr === '/show/go') { toScreens({ t: 'cmd', c: 'go' }); log('control: GO'); }
  else if (m.addr === '/show/reset') { toScreens({ t: 'cmd', c: 'reset' }); log('control: reset'); }
  else if (m.addr === '/show/arm') { toScreens({ t: 'cmd', c: 'arm', v: !!m.args[0] }); log('control: arm', !!m.args[0]); }
});
setInterval(() => { if (cubeSeen && Date.now() - cubeSeen > 3000) { log('cube silent for 3 s'); cubeSeen = 0; toScreens({ t: 'hb', mask: 0 }); } }, 1000);

// ---------------- WebSocket (RFC 6455, text frames) ----------------
const clients = new Set();
const frame = (s) => { const p = Buffer.from(s), n = p.length; const h = n < 126 ? Buffer.from([0x81, n]) : n < 65536 ? Buffer.from([0x81, 126, n >> 8, n & 255]) : null; return h ? Buffer.concat([h, p]) : Buffer.alloc(0); };
const wsSend = (c, m) => { if (!c.sock.destroyed) c.sock.write(frame(JSON.stringify(m))); };
function toScreens(m) { for (const c of clients) if (c.role === 'screen') wsSend(c, m); }
let lastState = '';
function fromClient(c, text) {
  let m; try { m = JSON.parse(text); } catch { return; }
  if (m.t === 'hello') { c.role = m.role || 'screen'; log(`${c.role} connected (${clients.size} clients)`); if (c.role === 'screen' && cubeInfo) wsSend(c, { t: 'hello', ...cubeInfo }); return; }
  if (c.role === 'cube-sim' && m.t === 'pad') { toScreens(m); return; }
  if (m.t === 'state') {
    const key = `${m.s} ${m.n ?? ''}`.trim(); if (key !== lastState) { log('state', key); lastState = key; }
    toCube('/cube/state', m.n != null ? [m.s, m.n | 0] : [m.s]);
    for (const o of clients) if (o.role === 'cube-sim') wsSend(o, m);
  } else if (m.t === 'cue') {
    const acts = cfg.cues[m.name]; log('cue', m.name, acts ? `→ ${acts.length} action(s)` : '(unmapped)');
    for (const a of acts || []) sendTarget(a.to, a);
  }
}
const srv = http.createServer((q, r) => {
  r.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' });
  r.end(JSON.stringify({ ok: true, cube: cubeSeen ? { ...cubeAddr, ...cubeInfo, padMask } : null, clients: [...clients].map(c => c.role), state: lastState }, null, 2));
});
srv.on('upgrade', (q, sock) => {
  const key = q.headers['sec-websocket-key']; if (!key) return sock.destroy();
  const acc = crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  sock.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${acc}\r\n\r\n`);
  sock.setNoDelay(true);
  const c = { sock, role: 'screen', buf: Buffer.alloc(0), parts: [] }; clients.add(c);
  sock.on('data', (d) => {
    c.buf = Buffer.concat([c.buf, d]);
    for (;;) {
      const b = c.buf; if (b.length < 2) return;
      const fin = b[0] & 0x80, op = b[0] & 0x0f, masked = b[1] & 0x80; let len = b[1] & 0x7f, o = 2;
      if (len === 126) { if (b.length < 4) return; len = b.readUInt16BE(2); o = 4; } else if (len === 127) return sock.destroy();
      const mo = o; if (masked) o += 4; if (b.length < o + len) return;
      const p = Buffer.from(b.subarray(o, o + len)); if (masked) for (let i = 0; i < len; i++) p[i] ^= b[mo + (i & 3)];
      c.buf = b.subarray(o + len);
      if (op === 0x8) { sock.end(Buffer.from([0x88, 0])); return; }
      if (op === 0x9) { sock.write(Buffer.concat([Buffer.from([0x8a, p.length]), p])); continue; }
      if (op === 0x1 || op === 0x0) { c.parts.push(p); if (fin) { fromClient(c, Buffer.concat(c.parts).toString()); c.parts = []; } }
    }
  });
  const bye = () => { if (clients.delete(c)) log(`${c.role} left`); };
  sock.on('close', bye); sock.on('error', bye);
});

if (import.meta.url === `file://${process.argv[1]}`) {
  udp.bind(cfg.oscIn);
  srv.listen(cfg.http, () => log(`WebSocket ws://<this-pc>:${cfg.http}/ws · status http://<this-pc>:${cfg.http}/ · config ${path.basename(cfgPath)}${DRY ? ' · DRY RUN' : ''}`));
}
