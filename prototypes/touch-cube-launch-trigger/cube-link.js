// cube-link.js — talks to the physical cube (or its simulator) from the show screen.
// Three transports, all optional and all feeding the same pad state:
//   1. USB serial (Web Serial, Chrome/Edge): the cube's ESP32 on a USB cable or USB-over-Cat6 extender.
//      First connection needs one operator click (panel → "Connect cube (USB)"); afterwards the port is re-opened
//      automatically on load and on replug.
//   2. Show bridge (WebSocket → bridge/show-bridge.mjs): the cube on Ethernet sends OSC/UDP to the bridge, which
//      relays pads here and turns our cues into OSC / Art-Net for lighting, lasers and the media server.
//   3. BroadcastChannel 'touch-cube': the hardware simulator (sim.html) open in another tab or window of the same browser.
//
// Line protocol (serial, 115200 8N1, '\n' terminated) — identical meaning as the OSC addresses in brackets:
//   cube → host   HELLO <fw> <pads>        [/cube/hello s i]      on boot and every reconnect
//                 PAD <i> <0|1>            [/cube/pad i i]        palm on / off pad i (0-based)
//                 HB <uptime_ms> <mask>    [/cube/hb i i]         heartbeat, 1 Hz, with the current pad mask
//   host → cube   STATE <NAME> [n]         [/cube/state s i]      STANDBY ATTRACT ENGAGE HOLD COUNT GO REVEAL RESET
//                 PING                     [/cube/ping]
// Cues for lighting / lasers / media (bridge only): { t:'cue', name } — names in README → "Cue sheet".
// Remote control from the bridge (desk / QLab OSC /show/go /show/reset /show/arm): { t:'cmd', c:'go'|'reset'|'arm', v }.

export function createCubeLink({ pads = 4, bridgeUrl = '', capture = false, onPad, onStatus, onCmd } = {}) {
  const link = {
    pads: new Array(8).fill(false),            // latest pad state from hardware/sim (OR-ed across transports)
    status: { serial: 'off', bridge: 'off', sim: false, fw: '', lastSeen: 0 },
    connectSerial, setBridge, send, close,
  };
  const src = { serial: new Array(8).fill(false), bridge: new Array(8).fill(false), sim: new Array(8).fill(false) };
  const merge = () => { for (let i = 0; i < 8; i++) { const v = src.serial[i] || src.bridge[i] || src.sim[i]; if (v !== link.pads[i]) { link.pads[i] = v; onPad?.(i, v); } } };
  const setPad = (from, i, v) => { if (i >= 0 && i < 8) { src[from][i] = !!v; link.status.lastSeen = performance.now(); merge(); } };
  const clearFrom = (from) => { src[from].fill(false); merge(); };
  const stat = (k, v) => { if (link.status[k] !== v) { link.status[k] = v; onStatus?.(link.status); } };
  if (capture) return link;                     // capture: never touch hardware

  // ---------- 3. simulator on the same machine ----------
  let bc = null;
  try {
    bc = new BroadcastChannel('touch-cube');
    bc.onmessage = (e) => { const m = e.data || {}; if (m.t === 'pad') { stat('sim', true); setPad('sim', m.i, m.down); } else if (m.t === 'hello') { stat('sim', true); } else if (m.t === 'bye') { stat('sim', false); clearFrom('sim'); } };
    bc.postMessage({ t: 'screen' });
  } catch { bc = null; }

  // ---------- 1. Web Serial ----------
  let port = null, writer = null, reading = false, warned = false;
  async function openPort(p) {
    try {
      await p.open({ baudRate: 115200 });
    } catch (e) { if (!/already open/i.test(e.message)) { if (!warned) console.warn('[cube] serial open failed', e.message); warned = true; return; } }
    port = p; stat('serial', 'open');
    writer = p.writable.getWriter();
    readLoop(p);
    sendLine('PING');
  }
  async function readLoop(p) {
    if (reading) return; reading = true;
    const dec = new TextDecoder(); let buf = '';
    try {
      while (p.readable) {
        const reader = p.readable.getReader();
        try {
          for (;;) {
            const { value, done } = await reader.read(); if (done) break;
            buf += dec.decode(value, { stream: true });
            let n; while ((n = buf.indexOf('\n')) >= 0) { parseLine(buf.slice(0, n).trim()); buf = buf.slice(n + 1); }
            if (buf.length > 512) buf = '';
          }
        } finally { reader.releaseLock(); }
      }
    } catch (e) { console.warn('[cube] serial lost', e.message); }
    reading = false; port = null; writer = null; stat('serial', 'lost'); clearFrom('serial');
  }
  function parseLine(l) {
    const [cmd, a, b] = l.split(/\s+/);
    if (cmd === 'PAD') setPad('serial', +a, +b === 1);
    else if (cmd === 'HB') { const m = +b | 0; for (let i = 0; i < 8; i++) src.serial[i] = !!(m >> i & 1); link.status.lastSeen = performance.now(); merge(); }
    else if (cmd === 'HELLO') stat('fw', `${a} · ${b} pads`);
  }
  function sendLine(s) { if (writer) writer.write(new TextEncoder().encode(s + '\n')).catch(() => {}); }
  /** must be called from a user gesture the first time (panel button) */
  async function connectSerial() {
    if (!navigator.serial) { console.warn('[cube] Web Serial not available — use Chrome/Edge, or the show bridge'); return; }
    try { const p = await navigator.serial.requestPort(); await openPort(p); } catch (e) { console.warn('[cube] no port chosen', e.message); }
  }
  if (navigator.serial) {
    navigator.serial.getPorts().then(ps => ps[0] && openPort(ps[0])).catch(() => {});
    navigator.serial.addEventListener('connect', (e) => { if (!port) openPort(e.target); });
    navigator.serial.addEventListener('disconnect', () => { stat('serial', 'lost'); clearFrom('serial'); });
  }

  // ---------- 2. show bridge (WebSocket) ----------
  let ws = null, wsUrl = '', retry = 0, wsWarned = false;
  function setBridge(url) {
    wsUrl = url || ''; clearTimeout(retry);
    if (ws) { ws.onclose = null; ws.close(); ws = null; }
    clearFrom('bridge');
    if (!wsUrl) { stat('bridge', 'off'); return; }
    connectWS();
  }
  function connectWS() {
    stat('bridge', 'connecting');
    try { ws = new WebSocket(wsUrl); } catch (e) { ws = null; retry = setTimeout(connectWS, 3000); return; }
    ws.onopen = () => { stat('bridge', 'open'); wsWarned = false; ws.send(JSON.stringify({ t: 'hello', role: 'screen' })); };
    ws.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m.t === 'pad') setPad('bridge', m.i, m.down); else if (m.t === 'hb') { for (let i = 0; i < 8; i++) src.bridge[i] = !!(m.mask >> i & 1); link.status.lastSeen = performance.now(); merge(); } else if (m.t === 'hello') stat('fw', `${m.fw} · ${m.pads} pads`); else if (m.t === 'cmd') onCmd?.(m); };
    ws.onclose = () => { if (!wsWarned) console.warn('[cube] bridge not reachable at', wsUrl, '— retrying'); wsWarned = true; ws = null; stat('bridge', 'lost'); clearFrom('bridge'); retry = setTimeout(connectWS, 3000); };
    ws.onerror = () => {};
  }
  if (bridgeUrl) setBridge(bridgeUrl);

  /** show → cube/bridge/sim: { t:'state', s:'COUNT', n:3 } or { t:'cue', name:'go' } */
  function send(m) {
    if (m.t === 'state') sendLine(`STATE ${m.s}${m.n != null ? ' ' + m.n : ''}`);
    if (ws && ws.readyState === 1) ws.send(JSON.stringify(m));
    bc?.postMessage(m);
  }
  function close() { setBridge(''); bc?.close(); }
  addEventListener('beforeunload', () => bc?.postMessage({ t: 'screen-bye' }));
  return link;
}
