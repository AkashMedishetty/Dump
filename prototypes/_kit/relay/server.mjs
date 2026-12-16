// Phone-controller relay — zero dependencies (Node ≥ 18). Minimal WebSocket server (RFC 6455) on the http upgrade.
//   node prototypes/_kit/relay/server.mjs [port=8787]
// Phones open http://<this-machine-ip>:8787/ (a touchpad page); the piece connects as a screen to ws://<host>:8787/ws
// (enable "Phone controllers" in the operator panel). Phone → screens: {t:'p', id, x, y, down} (x,y 0..1), {t:'bye', id},
// and any custom {t:'...'} message. Screen → phones: anything sent with input.sendPhone(msg) (msg.to = id targets one phone).
import http from 'http'; import crypto from 'crypto'; import fs from 'fs'; import os from 'os'; import path from 'path';

const PORT = +(process.argv[2] || process.env.PORT || 8787);
const PHONE_HTML = fs.readFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'phone.html'));
const clients = new Set(); let nextId = 1;

function frame(str) { // server → client, unmasked text frame
  const p = Buffer.from(str); const n = p.length;
  const h = n < 126 ? Buffer.from([0x81, n]) : n < 65536 ? Buffer.from([0x81, 126, n >> 8, n & 255]) : (() => { const b = Buffer.alloc(10); b[0] = 0x81; b[1] = 127; b.writeBigUInt64BE(BigInt(n), 2); return b; })();
  return Buffer.concat([h, p]);
}
function send(c, msg) { if (!c.sock.destroyed) c.sock.write(frame(typeof msg === 'string' ? msg : JSON.stringify(msg))); }

function onMessage(c, text) {
  let m; try { m = JSON.parse(text); } catch { return; }
  if (m.t === 'hello') { c.role = m.role === 'screen' ? 'screen' : 'phone'; if (c.role === 'phone') send(c, { t: 'welcome', id: c.id }); return; }
  if (c.role === 'phone') { m.id = c.id; for (const o of clients) if (o.role === 'screen') send(o, m); }
  else for (const o of clients) if (o.role === 'phone' && (!m.to || m.to === o.id)) send(o, m);
}

function attach(sock) {
  const c = { sock, id: String(nextId++), role: 'phone', buf: Buffer.alloc(0), parts: [] };
  clients.add(c);
  sock.on('data', (d) => {
    c.buf = Buffer.concat([c.buf, d]);
    for (;;) {
      const b = c.buf; if (b.length < 2) return;
      const fin = b[0] & 0x80, op = b[0] & 0x0f, masked = b[1] & 0x80; let len = b[1] & 0x7f, o = 2;
      if (len === 126) { if (b.length < 4) return; len = b.readUInt16BE(2); o = 4; }
      else if (len === 127) { if (b.length < 10) return; len = Number(b.readBigUInt64BE(2)); o = 10; }
      if (len > 1 << 20) return sock.destroy();
      const mo = o; if (masked) o += 4; if (b.length < o + len) return;
      const p = Buffer.from(b.subarray(o, o + len)); if (masked) for (let i = 0; i < len; i++) p[i] ^= b[mo + (i & 3)];
      c.buf = b.subarray(o + len);
      if (op === 0x8) { sock.end(Buffer.from([0x88, 0])); return; }
      if (op === 0x9) { sock.write(Buffer.concat([Buffer.from([0x8a, p.length]), p])); continue; }
      if (op === 0x1 || op === 0x0) { c.parts.push(p); if (fin) { onMessage(c, Buffer.concat(c.parts).toString()); c.parts = []; } }
    }
  });
  const bye = () => { if (!clients.delete(c)) return; if (c.role === 'phone') for (const o of clients) if (o.role === 'screen') send(o, { t: 'bye', id: c.id }); };
  sock.on('close', bye); sock.on('error', bye);
}

const srv = http.createServer((q, r) => {
  if (q.url === '/' || q.url.startsWith('/?')) { r.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }); return r.end(PHONE_HTML); }
  r.writeHead(404); r.end();
});
srv.on('upgrade', (q, sock) => {
  const key = q.headers['sec-websocket-key'];
  if (!key || q.headers.upgrade?.toLowerCase() !== 'websocket') return sock.destroy();
  const accept = crypto.createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64');
  sock.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
  sock.setNoDelay(true); attach(sock);
});
srv.listen(PORT, () => {
  const ips = Object.values(os.networkInterfaces()).flat().filter(a => a && a.family === 'IPv4' && !a.internal).map(a => a.address);
  console.log(`relay on :${PORT}\n  phones → ${ips.map(ip => `http://${ip}:${PORT}/`).join('  ') || `http://localhost:${PORT}/`}\n  screen → ws://<host>:${PORT}/ws`);
});
