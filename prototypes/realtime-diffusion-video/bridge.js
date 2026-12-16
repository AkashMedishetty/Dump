// bridge.js — browser side of the FluxRT bridge (bridge/phe_fluxrt_bridge.py).
// Protocol (one WebSocket, default ws://localhost:8765):
//   browser → bridge  binary [0x00][JPEG]          camera plate at the bridge resolution
//                     text {t:'world', id}          switch prompt (from worlds.json)
//                     text {t:'keepsake', worlds}   freeze the last frame, render it in each world, compose a 2×2 sheet
//   bridge → browser  binary [0x01][JPEG]          live restyled frame
//                     binary [0x02][JPEG]          keepsake sheet (2×2, same cell order as requested)
//                     text {t:'hello', width, height, engine, worlds}   {t:'status', fps, latency, gpu_mb, world}
//                     text {t:'keepsake', id, url, qr}                  where the guest can download it (LAN / synced folder)
// The piece never waits on the bridge: if it is absent or stalls (>1.5 s without a frame) the fallback print styles take over.

export function createBridge() {
  const b = { url: '', state: 'off', hello: null, status: null, frame: null, frameT: 0, sheet: null, keepsake: null, sent: 0, recv: 0 };
  let ws = null, retry = 0, inflight = false, sendCv = null, lastSend = 0, wantOn = false;
  const subs = { frame: [], sheet: [], keepsake: [] };
  b.on = (k, f) => subs[k].push(f);

  function connect() {
    if (!wantOn || !b.url) return;
    try { ws = new WebSocket(b.url); } catch (e) { console.warn('[bridge] bad url', b.url); b.state = 'off'; return; }
    ws.binaryType = 'arraybuffer'; b.state = 'connecting';
    ws.onopen = () => { b.state = 'open'; inflight = false; };
    ws.onclose = () => { b.state = wantOn ? 'retrying' : 'off'; ws = null; if (wantOn) retry = setTimeout(connect, 3000); };
    ws.onerror = () => {}; // onclose follows; the kit only warns, never errors
    ws.onmessage = async (ev) => {
      if (typeof ev.data === 'string') {
        let m; try { m = JSON.parse(ev.data); } catch { return; }
        if (m.t === 'hello') { b.hello = m; b.state = 'live'; }
        else if (m.t === 'status') b.status = m;
        else if (m.t === 'keepsake') { b.keepsake = m; subs.keepsake.forEach(f => f(m)); }
        else if (m.t === 'ack') inflight = false;
        return;
      }
      const u8 = new Uint8Array(ev.data), tag = u8[0];
      try {
        const bmp = await createImageBitmap(new Blob([u8.subarray(1)], { type: 'image/jpeg' }));
        if (tag === 1) { b.frame?.close?.(); b.frame = bmp; b.frameT = performance.now(); b.recv++; inflight = false; subs.frame.forEach(f => f(bmp)); }
        else if (tag === 2) { b.sheet?.close?.(); b.sheet = bmp; subs.sheet.forEach(f => f(bmp)); }
      } catch (e) { console.warn('[bridge] bad frame', e); }
    };
  }
  b.enable = (on, url) => {
    if (url !== undefined && url !== b.url) { b.url = url; if (ws) ws.close(); }
    wantOn = !!on && !!b.url; clearTimeout(retry);
    if (wantOn && !ws) connect();
    if (!wantOn && ws) { ws.close(); b.state = 'off'; }
  };
  /** live = we have a recent AI frame */
  b.live = () => b.state === 'live' && b.frame && performance.now() - b.frameT < 1500;
  /** send the camera plate (any canvas) at the bridge's resolution, at most one frame in flight, ≤ maxFps */
  b.send = (canvas, maxFps = 30) => {
    if (b.state !== 'live' || !b.hello || ws?.readyState !== 1) return;
    const now = performance.now();
    if (inflight && now - lastSend < 250) return;
    if (now - lastSend < 1000 / maxFps) return;
    const w = b.hello.width, h = b.hello.height;
    if (!sendCv) sendCv = document.createElement('canvas');
    if (sendCv.width !== w || sendCv.height !== h) { sendCv.width = w; sendCv.height = h; }
    sendCv.getContext('2d').drawImage(canvas, 0, 0, w, h);
    inflight = true; lastSend = now;
    sendCv.toBlob(async (blob) => {
      if (!blob || ws?.readyState !== 1) { inflight = false; return; }
      const body = new Uint8Array(await blob.arrayBuffer()), msg = new Uint8Array(body.length + 1);
      msg[0] = 0; msg.set(body, 1); ws.send(msg); b.sent++;
    }, 'image/jpeg', 0.86);
  };
  const sendJSON = (o) => { if (ws?.readyState === 1) ws.send(JSON.stringify(o)); };
  b.setWorld = (id) => sendJSON({ t: 'world', id });
  b.requestKeepsake = (worlds) => { b.sheet = null; b.keepsake = null; sendJSON({ t: 'keepsake', worlds }); };
  return b;
}
