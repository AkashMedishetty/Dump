// Render review stills from one bundle + one browser. Usage:
//   COMP=<id> [PUBLIC_DIR=public-film] node scripts/purplehat-showreel/stills.mjs 45 75 105 ...
// PUBLIC_DIR keeps the bundle small (the default public/ is ~1 GB and is copied into every bundle);
// the bundle is deleted afterwards so repeated runs never fill the disk.
import fs from "node:fs";
import path from "node:path";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import { enableTailwind } from "@remotion/tailwind-v4";

const frames = process.argv.slice(2).map(Number);
const envVariables = Object.fromEntries(Object.entries(process.env).filter(([k]) => k.startsWith("REMOTION_")));
const id = process.env.COMP || "PurpleHatShowreel15";
const outDir = path.resolve(id === "PurpleHatShowreel15" ? "out/purplehat/showreel/stills" : `out/purplehat/showreel/stills-${id}`);
const publicDir = process.env.PUBLIC_DIR ? path.resolve(process.env.PUBLIC_DIR) : undefined;
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), webpackOverride: enableTailwind, publicDir });
try {
  const browser = await openBrowser("chrome", { browserExecutable: process.env.BROWSER_EXE || null, chromiumOptions: { gl: "angle" } });
  const composition = await selectComposition({ serveUrl, id, puppeteerInstance: browser, envVariables });
  for (const frame of frames) {
    const output = path.join(outDir, `f${String(frame).padStart(3, "0")}.png`);
    await renderStill({ composition, serveUrl, frame, output, puppeteerInstance: browser, chromiumOptions: { gl: "angle" }, browserExecutable: process.env.BROWSER_EXE || null, envVariables });
    console.log(output);
  }
  await browser.close({ silent: true });
} finally {
  fs.rmSync(serveUrl, { recursive: true, force: true });
}
