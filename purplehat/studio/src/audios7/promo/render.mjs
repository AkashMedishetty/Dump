// Render Audios 7 "Cue 7" stills or video chunks with a tiny public dir (public/audios7/promo holds only
// score.wav) and delete the bundle afterwards: every bundle copies its public dir into $TMPDIR, and the project's
// full public/ is 1.5 GB. Run through the render lock from the Remotion project root:
//   node /Users/akash/CTX/Websites/Audios7/tools/run-locked.mjs promo --lock=render --min-mem=1800 --min-disk=2800 --wait=1800 --max=300 -- \
//     node src/audios7/promo/render.mjs still Audios7Cue7 30,75,120,240 out/audios7/promo/stills 0.5
//   ... -- node src/audios7/promo/render.mjs video Audios7Cue7 0-149 out/audios7/promo/cue7_916_000-149.mp4 0.6667
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../..");
const [mode, id, range, out, scaleArg] = process.argv.slice(2);
if (!["still", "video"].includes(mode) || !id || !range || !out) {
  console.error("usage: node render.mjs still <id> <f1,f2,...> <outDir> [scale] | video <id> <from-to> <out.mp4> [scale]");
  process.exit(2);
}
const scale = Number(scaleArg ?? 1);
const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "a7cue7-bundle-"));
try {
  const serveUrl = await bundle({ entryPoint: path.join(here, "index.ts"), publicDir: path.join(root, "public/audios7/promo"), outDir, enableCaching: false });
  const composition = await selectComposition({ serveUrl, id, inputProps: {} });
  if (mode === "still") {
    fs.mkdirSync(out, { recursive: true });
    for (const f of range.split(",").map(Number)) {
      const file = path.join(out, `${id}_f${String(f).padStart(3, "0")}.jpg`);
      const t0 = Date.now();
      await renderStill({ serveUrl, composition, frame: f, output: file, imageFormat: "jpeg", jpegQuality: 90, scale, inputProps: {}, chromiumOptions: { gl: "angle" } });
      console.log("STILL", file, `${((Date.now() - t0) / 1000).toFixed(1)} s`);
    }
  } else {
    const [a, b] = range.split("-").map(Number);
    const t0 = Date.now();
    await renderMedia({
      serveUrl,
      composition,
      codec: "h264",
      crf: 20,
      pixelFormat: "yuv420p",
      audioCodec: "aac",
      audioBitrate: "192k",
      imageFormat: "jpeg",
      jpegQuality: 90,
      concurrency: 2,
      frameRange: [a, b],
      scale,
      outputLocation: out,
      inputProps: {},
      chromiumOptions: { gl: "angle" },
    });
    console.log("RENDERED", out, `${((Date.now() - t0) / 1000 / (b - a + 1)).toFixed(2)} s/frame`);
  }
} finally {
  fs.rmSync(outDir, { recursive: true, force: true });
}
