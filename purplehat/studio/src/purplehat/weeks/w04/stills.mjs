// QA stills for PheWeek-04: node src/purplehat/weeks/w04/stills.mjs <outdir> 0,60,240   (run from purplehat/studio)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
const [outDir, list] = process.argv.slice(2);
const BX = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const serveUrl = await bundle({ entryPoint: path.resolve("src/purplehat/weeks/w04/entry.ts") });
const browser = await openBrowser("chrome", { browserExecutable: BX });
const comp = await selectComposition({ serveUrl, id: "PheWeek-04", puppeteerInstance: browser });
for (const f of list.split(",").map(Number)) {
  await renderStill({ composition: comp, serveUrl, frame: f, output: path.join(outDir, `f${String(f).padStart(3, "0")}.png`), puppeteerInstance: browser });
  process.stdout.write(f + " ");
}
await browser.close({ silent: true });
console.log("done");
