#!/usr/bin/env python3
"""PhE FluxRT bridge — runs FluxRT (FLUX.2-klein-4B, real-time img2img) on the GPU PC and serves it to the
"Other Worlds" browser piece over one WebSocket, plus optional Spout / virtual-camera output for TouchDesigner,
Resolume or OBS, and a small HTTP server for guest keepsakes (with QR codes).

    # on the GPU PC, inside the FluxRT checkout's environment (see README → "GPU box")
    python phe_fluxrt_bridge.py --fluxrt ~/FluxRT --config fluxrt_config.json
    # no GPU? the same protocol with flat OpenCV stand-in styles, to rehearse the show and test the network
    python phe_fluxrt_bridge.py --mock

Protocol (see ../bridge.js):
    browser → bridge  binary 0x00 + JPEG (camera plate) · {"t":"world","id"} · {"t":"prompt","text"} · {"t":"keepsake","worlds":[ids]}
    bridge → browser  binary 0x01 + JPEG (live) · binary 0x02 + JPEG (2×2 keepsake sheet, quadrants in request order)
                      {"t":"hello",...} · {"t":"status",...} · {"t":"keepsake","id","url","qr"}
Original code for PurpleHat Events. FluxRT (tensorforger/FluxRT) is public domain (Unlicense); FLUX.2-klein-4B weights are Apache-2.0.
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import functools
import http.server
import json
import os
import pathlib
import shlex
import socket
import subprocess
import sys
import threading
import time
from collections import deque

import cv2
import numpy as np

try:
    import websockets
except ImportError:  # pragma: no cover
    sys.exit("pip install websockets  (see bridge/requirements.txt)")

HERE = pathlib.Path(__file__).resolve().parent
PIECE = HERE.parent
VERSION = 1

# brand palette (BGR) for the mock styles and the keepsake print
NIGHT, WHITE, VIOLET = (10, 6, 7), (235, 241, 244), (110, 13, 42)


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


# ───────────────────────────── engines ─────────────────────────────
class FluxEngine:
    """Thin wrapper over FluxRT's StreamProcessor (shared-memory in/out, inference + scheduler subprocesses)."""

    name = "fluxrt"

    def __init__(self, fluxrt_dir: pathlib.Path, config: pathlib.Path, int8: bool):
        config = config.resolve()
        sys.path.insert(0, str(fluxrt_dir / "src"))
        os.chdir(fluxrt_dir)  # FluxRT resolves model folders (FLUX.2-klein-4B, RIFE-safetensors, …) from its repo root
        from fluxrt import StreamProcessor  # noqa: E402

        self.sp = StreamProcessor(str(config))
        if int8:
            self.sp.enable_quantization()
        self.inp, self.out = self.sp.get_input_tensor(), self.sp.get_output_tensor()
        r, o = self.sp.get_resolution(), self.sp.get_out_resolution()
        self.width, self.height, self.out_w, self.out_h = r["width"], r["height"], o["width"], o["height"]
        self.settle = 0.9  # seconds to let a new prompt flow through steps + interpolation for a keepsake tile

    def start(self):
        self.sp.start()

    def stop(self):
        self.sp.stop()

    def ready(self) -> bool:
        return self.sp.is_ready()

    def set_world(self, w: dict):
        self.sp.set_prompt(w["prompt"])
        self.sp.set_seed(int(w.get("seed", 52)))
        self.sp.set_steps(int(w.get("steps", 2)))

    def set_prompt(self, text: str):
        self.sp.set_prompt(text)

    def push(self, bgr: np.ndarray):
        self.inp.copy_from(bgr)

    def pull(self) -> np.ndarray | None:
        return self.out.to_numpy() if self.ready() else None

    @property
    def latency(self) -> float:
        return float(self.sp.get_last_processing_time())

    @property
    def gpu_mb(self) -> int:
        return int(self.sp.get_reserved_memory())


class MockEngine:
    """No-GPU stand-in with the same interface: flat brand-palette OpenCV styles and a simulated pipeline delay.
    For rehearsals, network tests and CI. It is not diffusion and should never face guests."""

    name = "mock"

    def __init__(self, width=640, height=320, latency=0.2):
        self.width, self.height, self.out_w, self.out_h = width, height, width, height
        self._lat, self.style, self.q, self.last = latency, 0, deque(maxlen=64), None
        self.settle = latency * 2 + 0.1

    def start(self):
        pass

    def stop(self):
        pass

    def ready(self):
        return self.last is not None or bool(self.q)

    def set_world(self, w):
        self.style = int(w.get("style", 0))

    def set_prompt(self, text):
        pass

    def push(self, bgr):
        self.q.append((time.time() + self._lat, self.stylize(bgr, self.style)))

    def pull(self):
        now = time.time()
        while self.q and self.q[0][0] <= now:
            self.last = self.q.popleft()[1]
        return self.last

    latency = property(lambda self: self._lat)
    gpu_mb = property(lambda self: 0)

    @staticmethod
    def stylize(bgr, style):
        h, w = bgr.shape[:2]
        g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
        out = np.empty((h, w, 3), np.uint8)
        pal = lambda m, a, b: np.where(m[..., None], np.array(b, np.uint8), np.array(a, np.uint8))  # noqa: E731
        if style == 0:  # contour
            q = np.floor(cv2.GaussianBlur(g, (0, 0), 3) * 14)
            e = (cv2.Laplacian(q, cv2.CV_32F) != 0)
            out[:] = pal(e, NIGHT, WHITE)
        elif style == 1:  # linocut
            yy = np.arange(h)[:, None] + np.zeros((1, w))
            out[:] = pal(((yy / 7.0) % 1.0) < (1 - g) * 0.95, WHITE, VIOLET)
        elif style == 2:  # halftone
            c = 8
            small = cv2.resize(g, (w // c, h // c), interpolation=cv2.INTER_AREA)
            out[:] = NIGHT
            for j in range(small.shape[0]):
                for i in range(small.shape[1]):
                    r = int(c * 0.55 * np.sqrt(small[j, i]))
                    if r > 0:
                        cv2.circle(out, (i * c + c // 2, j * c + c // 2), r, WHITE, -1, cv2.LINE_AA)
        elif style == 3:  # cut paper
            s = cv2.GaussianBlur(g, (0, 0), 4)
            out[:] = NIGHT
            out[s > 0.3] = VIOLET
            out[s > 0.6] = WHITE
        else:  # mosaic
            c = 10
            small = cv2.resize(g, (w // c, h // c), interpolation=cv2.INTER_AREA)
            lv = np.clip(np.round(small * 2), 0, 2).astype(int)
            tiles = np.array([NIGHT, VIOLET, WHITE], np.uint8)[lv]
            out[:] = cv2.resize(tiles, (w, h), interpolation=cv2.INTER_NEAREST)
            out[::c, :] = (30, 28, 32)
            out[:, ::c] = (30, 28, 32)
        return out


# ───────────────────────────── outputs ─────────────────────────────
class Outputs:
    """Optional extra sinks: Spout (Windows, name 'OtherWorlds') and a virtual webcam (OBS / v4l2loopback)."""

    def __init__(self, spout: bool, vcam: bool, w: int, h: int):
        self.spout = self.vcam = None
        if spout:
            try:
                import SpoutGL  # type: ignore

                self.spout = SpoutGL.SpoutSender()
                self.spout.setSenderName("OtherWorlds")
                log("Spout sender: OtherWorlds")
            except Exception as e:  # noqa: BLE001
                log("Spout unavailable:", e)
        if vcam:
            try:
                import pyvirtualcam  # type: ignore

                self.vcam = pyvirtualcam.Camera(width=w, height=h, fps=30, fmt=pyvirtualcam.PixelFormat.BGR)
                log("Virtual camera:", self.vcam.device)
            except Exception as e:  # noqa: BLE001
                log("Virtual camera unavailable:", e)

    def send(self, bgr):
        if self.spout is not None:
            rgb = np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
            self.spout.sendImage(rgb, rgb.shape[1], rgb.shape[0], 0x1907, False, 0)  # GL_RGB
        if self.vcam is not None and bgr.shape[1] == self.vcam.width and bgr.shape[0] == self.vcam.height:
            self.vcam.send(bgr)


# ───────────────────────────── keepsakes ─────────────────────────────
def keepsake_print(tiles: list[np.ndarray], title: str) -> np.ndarray:
    """The guest's download: the four worlds on a night ground with generous margins and a quiet caption."""
    th, tw = tiles[0].shape[:2]
    m, gap, foot = int(tw * 0.08), int(tw * 0.03), int(tw * 0.22)
    W, H = m * 2 + tw * 2 + gap, m * 2 + th * 2 + gap + foot
    img = np.full((H, W, 3), NIGHT, np.uint8)
    for i, t in enumerate(tiles[:4]):
        x, y = m + (i % 2) * (tw + gap), m + (i // 2) * (th + gap)
        img[y:y + th, x:x + tw] = t
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore

        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(pil)
        font = PIECE.parent / "_kit" / "fonts" / "DMSans.ttf"
        f1 = ImageFont.truetype(str(font), int(foot * 0.28)) if font.exists() else ImageFont.load_default()
        f2 = ImageFont.truetype(str(font), int(foot * 0.13)) if font.exists() else ImageFont.load_default()
        y0 = m + th * 2 + gap + int(foot * 0.22)
        d.text((m, y0), title, fill=WHITE[::-1], font=f1)
        d.text((m, y0 + int(foot * 0.42)), "PURPLEHAT EVENTS", fill=(143, 135, 170), font=f2)
        img = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    except Exception:  # noqa: BLE001  (PIL optional: the print still works without the caption)
        pass
    return img


def qr_png(url: str, path: pathlib.Path) -> bool:
    try:
        import qrcode  # type: ignore

        q = qrcode.QRCode(border=2, box_size=10, error_correction=qrcode.constants.ERROR_CORRECT_M)
        q.add_data(url)
        q.make(fit=True)
        q.make_image(fill_color="#07060A", back_color="#F4F1EB").save(path)
        return True
    except Exception as e:  # noqa: BLE001
        log("QR not generated (pip install qrcode[pil]):", e)
        return False


class KeepsakeHTTP(http.server.SimpleHTTPRequestHandler):
    """Serves /k/<id>.jpg (print), /k/<id>/qr.png and /k/<id> (a minimal download page) from the keepsake folder."""

    def __init__(self, *a, root: pathlib.Path, **kw):
        self.root = root
        super().__init__(*a, directory=str(root), **kw)

    def log_message(self, *a):
        pass

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

    def do_GET(self):  # noqa: N802
        p = self.path.split("?")[0].strip("/").split("/")
        if len(p) == 2 and p[0] == "k" and p[1].endswith(".jpg"):
            self.path = f"/{p[1][:-4]}/print.jpg"
        elif len(p) == 3 and p[0] == "k" and p[2] == "qr.png":
            self.path = f"/{p[1]}/qr.png"
        elif len(p) == 2 and p[0] == "k" and (self.root / p[1]).is_dir():
            body = (f'<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><title>Your keepsake</title>'
                    f'<body style="margin:0;background:#07060A;color:#F4F1EB;font:500 16px system-ui;text-align:center">'
                    f'<img src="/k/{p[1]}.jpg" style="width:100%;max-width:900px;display:block;margin:0 auto">'
                    f'<p><a style="color:#F4F1EB" download href="/k/{p[1]}.jpg">Save image</a></p></body>').encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        else:
            self.send_error(404)
            return
        super().do_GET()


# ───────────────────────────── server ─────────────────────────────
class Bridge:
    def __init__(self, args, engine, worlds):
        self.a, self.engine, self.worlds = args, engine, {w["id"]: w for w in worlds}
        self.order = [w["id"] for w in worlds]
        self.world = self.order[0]
        self.clients: set = set()
        self.last_input: np.ndarray | None = None
        self.busy = False
        self.sent, self.fps, self._fps_t = 0, 0.0, time.time()
        self.cam = None
        if args.camera is not None:
            self.cam = cv2.VideoCapture(args.camera)
            log("Bridge-owned camera", args.camera, "open" if self.cam.isOpened() else "FAILED")
        self.out = Outputs(args.spout, args.vcam, engine.out_w, engine.out_h)
        self.kdir = pathlib.Path(args.keepsakes).resolve()
        self.kdir.mkdir(parents=True, exist_ok=True)
        self.public = (args.public_base or f"http://{lan_ip()}:{args.http_port}").rstrip("/")

    def hello(self):
        e = self.engine
        return {"t": "hello", "v": VERSION, "engine": e.name, "width": e.width, "height": e.height, "out_width": e.out_w,
                "out_height": e.out_h, "worlds": self.order, "world": self.world, "keepsakes": self.public}

    def set_world(self, wid):
        if wid in self.worlds:
            self.world = wid
            self.engine.set_world(self.worlds[wid])

    def fit(self, bgr):
        e = self.engine
        return bgr if bgr.shape[:2] == (e.height, e.width) else cv2.resize(bgr, (e.width, e.height), interpolation=cv2.INTER_AREA)

    async def handler(self, ws, *_):
        self.clients.add(ws)
        log("client +", ws.remote_address, f"({len(self.clients)})")
        await ws.send(json.dumps(self.hello()))
        try:
            async for msg in ws:
                if isinstance(msg, (bytes, bytearray)):
                    if msg and msg[0] == 0 and self.cam is None:
                        bgr = cv2.imdecode(np.frombuffer(msg, np.uint8, offset=1), cv2.IMREAD_COLOR)
                        if bgr is not None:
                            self.last_input = self.fit(bgr)
                            if not self.busy:
                                self.engine.push(self.last_input)
                    continue
                try:
                    m = json.loads(msg)
                except ValueError:
                    continue
                t = m.get("t")
                if t == "world":
                    self.set_world(m.get("id"))
                elif t == "prompt" and isinstance(m.get("text"), str):
                    self.engine.set_prompt(m["text"][:600])
                elif t == "keepsake" and not self.busy:
                    asyncio.create_task(self.keepsake(ws, [w for w in m.get("worlds", []) if w in self.worlds][:4]))
        except websockets.ConnectionClosed:
            pass
        finally:
            self.clients.discard(ws)
            log("client -", f"({len(self.clients)})")

    async def keepsake(self, ws, worlds):
        if len(worlds) < 4 or self.last_input is None:
            return
        self.busy = True
        try:
            frame, tiles = self.last_input.copy(), []
            for wid in worlds:
                self.engine.set_world(self.worlds[wid])
                t_end = time.time() + self.engine.settle
                while time.time() < t_end:
                    self.engine.push(frame)
                    await asyncio.sleep(1 / 60)
                tile = self.engine.pull()
                tiles.append(tile if tile is not None else np.zeros((self.engine.out_h, self.engine.out_w, 3), np.uint8))
            self.set_world(self.world)
            sheet = np.vstack([np.hstack(tiles[0:2]), np.hstack(tiles[2:4])])
            ok, jpg = cv2.imencode(".jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
            if ok:
                await ws.send(b"\x02" + jpg.tobytes())
            kid = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
            d = self.kdir / kid
            d.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(d / "sheet.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
            cv2.imwrite(str(d / "print.jpg"), keepsake_print(tiles, self.a.title), [cv2.IMWRITE_JPEG_QUALITY, 92])
            url = f"{self.public}/k/{kid}"
            has_qr = qr_png(url, d / "qr.png")
            if self.a.upload_cmd:  # e.g. "rclone copy {dir} r2:keepsakes/{id}" — then set --public-base to that bucket's URL
                cmd = self.a.upload_cmd.format(dir=shlex.quote(str(d)), id=kid)
                subprocess.Popen(cmd, shell=True)  # noqa: S602 (operator-supplied command)
            await ws.send(json.dumps({"t": "keepsake", "id": kid, "url": url, "qr": f"{self.public}/k/{kid}/qr.png" if has_qr else None}))
            log("keepsake", kid, worlds)
        finally:
            self.busy = False

    async def pump(self):
        """Live loop: (optional) camera in → engine; engine out → browsers, Spout, virtual camera."""
        period, last_id = 1 / self.a.fps, None
        while True:
            t0 = time.time()
            if self.cam is not None and not self.busy:
                ok, f = self.cam.read()
                if ok:
                    if self.a.mirror:
                        f = cv2.flip(f, 1)
                    self.last_input = self.fit(f)
                    self.engine.push(self.last_input)
            out = None if self.busy else self.engine.pull()
            if out is not None:
                self.out.send(out)
                if self.clients:
                    ok, jpg = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, self.a.jpeg])
                    if ok:
                        websockets.broadcast(self.clients, b"\x01" + jpg.tobytes())
                        self.sent += 1
            now = time.time()
            if now - self._fps_t >= 1.0:
                self.fps, self.sent, self._fps_t = self.sent / (now - self._fps_t), 0, now
                if self.clients:
                    websockets.broadcast(self.clients, json.dumps({"t": "status", "fps": round(self.fps, 1), "latency": round(self.engine.latency, 3),
                                                                   "gpu_mb": self.engine.gpu_mb, "world": self.world, "busy": self.busy}))
            await asyncio.sleep(max(0.0, period - (time.time() - t0)))


def serve_http(root: pathlib.Path, port: int):
    srv = http.server.ThreadingHTTPServer(("0.0.0.0", port), functools.partial(KeepsakeHTTP, root=root))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


async def amain(args):
    worlds = json.loads(pathlib.Path(args.worlds).read_text())["worlds"]
    if args.mock:
        engine = MockEngine(*map(int, args.mock_size.split("x")))
    else:
        if not args.fluxrt:
            sys.exit("--fluxrt <path to the FluxRT checkout> is required (or use --mock)")
        engine = FluxEngine(pathlib.Path(args.fluxrt).expanduser().resolve(), pathlib.Path(args.config), args.int8)
    br = Bridge(args, engine, worlds)
    engine.set_world(br.worlds[br.world])
    engine.start()
    serve_http(br.kdir, args.http_port)
    log(f"engine {engine.name} {engine.width}x{engine.height} → {engine.out_w}x{engine.out_h}")
    log(f"WebSocket ws://{lan_ip()}:{args.port}   keepsakes {br.public}/k/<id>")
    log("In the piece: panel (C) → Piece → Bridge URL, or open index.html?bridge=ws://<this-pc>:%d" % args.port)
    try:
        async with websockets.serve(br.handler, args.host, args.port, max_size=8 * 1024 * 1024, compression=None):
            await br.pump()
    finally:
        engine.stop()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--fluxrt", help="path to the FluxRT checkout (models live in its root)")
    p.add_argument("--config", default=str(HERE / "fluxrt_config.json"), help="FluxRT config JSON (resolution, cache, interpolation, …)")
    p.add_argument("--worlds", default=str(PIECE / "worlds.json"), help="style deck shared with the browser piece")
    p.add_argument("--int8", action="store_true", help="int8 FLUX.2-klein-4B (24 GB cards)")
    p.add_argument("--mock", action="store_true", help="no GPU: flat OpenCV stand-in styles, same protocol")
    p.add_argument("--mock-size", default="640x320")
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--http-port", type=int, default=8766)
    p.add_argument("--fps", type=float, default=30, help="max frames/s sent to browsers and sinks")
    p.add_argument("--jpeg", type=int, default=85)
    p.add_argument("--camera", type=int, default=None, help="bridge reads this camera itself (ignores browser frames)")
    p.add_argument("--mirror", action="store_true", help="mirror the bridge-owned camera")
    p.add_argument("--spout", action="store_true", help="also send to Spout as 'OtherWorlds' (Windows)")
    p.add_argument("--vcam", action="store_true", help="also send to a virtual webcam (needs OBS / v4l2loopback)")
    p.add_argument("--keepsakes", default=str(HERE / "keepsakes"), help="folder for guest keepsakes")
    p.add_argument("--public-base", default="", help="URL guests reach the keepsakes at (default http://<lan-ip>:<http-port>)")
    p.add_argument("--upload-cmd", default="", help='run after each keepsake, e.g. "rclone copy {dir} r2:bucket/{id}"')
    p.add_argument("--title", default="Four worlds. One you.", help="caption on the guest print")
    args = p.parse_args()
    # resolve operator paths before FluxEngine changes the working directory to the FluxRT checkout
    for k in ("config", "worlds", "keepsakes"):
        setattr(args, k, str(pathlib.Path(getattr(args, k)).expanduser().resolve()))
    try:
        asyncio.run(amain(args))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
