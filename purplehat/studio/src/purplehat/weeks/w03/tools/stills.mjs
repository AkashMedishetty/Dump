// Render selected stills of PheWeek-03 (bundles once). usage: node src/purplehat/weeks/w03/tools/stills.mjs outdir f1 f2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [out, ...frames] = process.argv.slice(2);
const BX = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const studio = "/home/user/Dump/purplehat/studio";
const serveUrl = await bundle({ entryPoint: path.join(studio, "src/purplehat/weeks/w03/entry.ts"), webpackOverride: (c) => c, publicDir: path.join(studio, "public") });
const composition = await selectComposition({ serveUrl, id: "PheWeek-03", browserExecutable: BX });
for (const f of frames) {
  await renderStill({ serveUrl, composition, frame: Number(f), output: path.join(out, `f${String(f).padStart(3, "0")}.png`), browserExecutable: BX });
  process.stdout.write(f + " ");
}
