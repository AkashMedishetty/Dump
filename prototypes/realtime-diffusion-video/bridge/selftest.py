#!/usr/bin/env python3
"""Protocol self-test: plays the browser against a running bridge (use --mock for a no-GPU check).

    python phe_fluxrt_bridge.py --mock &      # or the real FluxRT bridge on the GPU PC
    python selftest.py ws://localhost:8765

Checks: hello → live frames come back → a world switch → a 4-world keepsake (sheet + QR + download page). Exit 1 on failure.
"""
import asyncio
import json
import sys
import time
import urllib.request

import cv2
import numpy as np
import websockets


def plate(w, h, t):
    img = np.full((h, w, 3), 150, np.uint8)
    cv2.circle(img, (int(w * (0.5 + 0.2 * np.sin(t))), int(h * 0.45)), h // 5, (40, 40, 40), -1)
    cv2.rectangle(img, (0, int(h * 0.7)), (w, h), (90, 90, 90), -1)
    return cv2.imencode(".jpg", img)[1].tobytes()


async def main(url):
    async with websockets.connect(url, max_size=16 * 1024 * 1024) as ws:
        hello = json.loads(await ws.recv())
        assert hello["t"] == "hello", hello
        w, h, worlds = hello["width"], hello["height"], hello["worlds"]
        print(f"hello: {hello['engine']} {w}x{h}, worlds {worlds}")
        frames, status, t0 = 0, None, time.time()

        async def feed(seconds):
            end = time.time() + seconds
            while time.time() < end:
                await ws.send(b"\x00" + plate(w, h, time.time() - t0))
                await asyncio.sleep(1 / 30)

        feeder = asyncio.create_task(feed(3.0))
        while not feeder.done():
            try:
                m = await asyncio.wait_for(ws.recv(), 0.5)
            except asyncio.TimeoutError:
                continue
            if isinstance(m, bytes) and m[0] == 1:
                frames += 1
                if frames == 1:
                    img = cv2.imdecode(np.frombuffer(m, np.uint8, offset=1), cv2.IMREAD_COLOR)
                    print("first frame", img.shape, f"after {time.time() - t0:.2f}s")
                if frames == 10:
                    await ws.send(json.dumps({"t": "world", "id": worlds[1]}))
            elif isinstance(m, str):
                status = json.loads(m)
        assert frames > 20, f"only {frames} live frames"
        print(f"live frames: {frames} in 3 s · status {status}")

        await ws.send(json.dumps({"t": "keepsake", "worlds": worlds[:4]}))
        sheet = meta = None
        end = time.time() + 30
        while time.time() < end and (sheet is None or meta is None):
            m = await ws.recv()
            if isinstance(m, bytes) and m[0] == 2:
                sheet = cv2.imdecode(np.frombuffer(m, np.uint8, offset=1), cv2.IMREAD_COLOR)
            elif isinstance(m, str) and json.loads(m).get("t") == "keepsake":
                meta = json.loads(m)
        assert sheet is not None and meta, "no keepsake"
        assert sheet.shape[1] == 2 * hello["out_width"] and sheet.shape[0] == 2 * hello["out_height"], sheet.shape
        print("keepsake sheet", sheet.shape, meta)
        for u in (meta["url"], meta["url"] + ".jpg", meta["qr"]):
            if not u:
                continue
            u = u.replace(u.split("/")[2].split(":")[0], "127.0.0.1", 1)
            with urllib.request.urlopen(u, timeout=5) as r:
                print("GET", u, r.status, r.headers.get("Content-Type"), len(r.read()), "bytes")
    print("OK")


if __name__ == "__main__":
    try:
        asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "ws://localhost:8765"))
    except AssertionError as e:
        print("FAIL", e)
        sys.exit(1)
