// Render QA stills of a composition with one bundle: node stills.mjs <compId> <outDir> <frame,frame,...>
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [id, outDir, list] = process.argv.slice(2);
const studio = path.resolve(import.meta.dirname, "../../../../..");
const BX = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
fs.mkdirSync(outDir, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.join(studio, "src/phe/entry.ts"), publicDir: path.join(studio, "public") });
const inputProps = { muted: true };
const composition = await selectComposition({ serveUrl, id, inputProps, browserExecutable: BX });
for (const f of list.split(",").map(Number)) {
  const output = path.join(outDir, `${id}-${String(f).padStart(4, "0")}.png`);
  await renderStill({ serveUrl, composition, frame: f, output, inputProps, browserExecutable: BX });
  console.log(output);
}
