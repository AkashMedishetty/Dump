// Render one Audios 7 logo composition with a tiny public dir and delete the bundle afterwards
// (each bundle copies its public dir into $TMPDIR; the full project public/ is several GB).
// Run through the lock, from the Remotion project root:
//   node /Users/akash/CTX/Websites/Audios7/tools/run-locked.mjs render --lock=render --min-mem=2500 --min-disk=3000 --wait=3600 --max=3600 -- \
//     node src/audios7/logo/render.mjs A7Logo169 /Users/akash/CTX/Websites/Audios7/.work/reel/logo/Audios7_Logo_16x9.mp4
import { bundle } from "@remotion/bundler";
import { renderMedia, selectComposition } from "@remotion/renderer";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../..");
const [id, out] = process.argv.slice(2);
if (!id || !out) {
  console.error("usage: node render.mjs <compositionId> <out.mp4>");
  process.exit(2);
}
const outDir = fs.mkdtempSync(path.join(os.tmpdir(), "a7logo-bundle-"));
try {
  const serveUrl = await bundle({ entryPoint: path.join(here, "index.ts"), publicDir: path.join(root, "public/audios7/logo"), outDir });
  const composition = await selectComposition({ serveUrl, id, inputProps: {} });
  let last = -1;
  await renderMedia({
    serveUrl,
    composition,
    codec: "h264",
    crf: 17,
    pixelFormat: "yuv420p",
    audioCodec: "aac",
    imageFormat: "jpeg",
    jpegQuality: 92,
    concurrency: 2,
    outputLocation: out,
    inputProps: {},
    chromiumOptions: { gl: "angle" },
    onProgress: ({ progress }) => {
      const p = Math.floor(progress * 10);
      if (p !== last) {
        last = p;
        console.log(`[${id}] ${p * 10}%`);
      }
    },
  });
  console.log("RENDERED", out);
} finally {
  fs.rmSync(outDir, { recursive: true, force: true });
}
