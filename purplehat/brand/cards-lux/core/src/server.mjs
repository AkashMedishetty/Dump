// Tiny static server for the WebGL renderer (ES modules can't load from file://).
import http from 'http';
import fs from 'fs';
import path from 'path';
import { OUT, frontStrokes, backType } from './design.mjs';

const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.json': 'application/json' };
export function startServer() {
  const art = { front: frontStrokes('#fff'), back: backType('#fff') };
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(req.url.split('?')[0]);
    if (u.startsWith('/art/')) { res.writeHead(200, { 'content-type': 'text/plain' }); return res.end(art[u.slice(5)] || ''); }
    let f = null;
    if (u.startsWith('/three/')) f = path.join(OUT, 'node_modules/three', u.slice(7));
    else if (u.startsWith('/scene/')) f = path.join(OUT, 'src/scene', u.slice(7));
    if (!f || !fs.existsSync(f)) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(0, '127.0.0.1', () => r({ srv, url: `http://127.0.0.1:${srv.address().port}` })));
}
