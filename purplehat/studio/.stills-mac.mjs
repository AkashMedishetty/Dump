// usage: node stills.mjs outdir frame1 frame2 ...  (run from purplehat/studio)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";
const [out, ...frames] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const BX = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const serveUrl = await bundle({ entryPoint: path.resolve("src/phe/entry.ts") });
const browser = await openBrowser("chrome", { browserExecutable: BX });
const comp = await selectComposition({ serveUrl, id: "PheHook-more-a-comment", puppeteerInstance: browser, browserExecutable: BX });
for (const fr of frames) {
  await renderStill({ composition: comp, serveUrl, output: path.join(out, `f${String(fr).padStart(3, "0")}.png`), frame: Number(fr), puppeteerInstance: browser, browserExecutable: BX });
  process.stdout.write(fr + " ");
}
await browser.close({ silent: true });
console.log("done");
