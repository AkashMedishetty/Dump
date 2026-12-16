// usage: node stills.mjs <compId> <outdir> f1 f2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
const [comp, out, ...frames] = process.argv.slice(2);
const root = "/home/user/Dump/purplehat/studio";
const serveUrl = await bundle({ entryPoint: path.join(root, "src/purplehat/mediums/ink-wash/entry.ts"), publicDir: path.join(root, "public") });
const browser = await openBrowser("chrome", { browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" });
const composition = await selectComposition({ serveUrl, id: comp, puppeteerInstance: browser });
for (const f of frames) {
  await renderStill({ composition, serveUrl, output: path.join(out, `${comp}-${f}.png`), frame: Number(f), puppeteerInstance: browser, timeoutInMilliseconds: 180000 });
  console.log("still", f);
}
await browser.close({ silent: true });
