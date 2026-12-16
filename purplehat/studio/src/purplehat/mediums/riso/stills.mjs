// QA stills: node src/purplehat/mediums/riso/stills.mjs <compId> <outdir> f1 f2 ...   (then sheet.py for a contact sheet)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../../..");
const [comp, out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.join(here, "entry.ts"), publicDir: path.join(root, "public") });
const browser = await openBrowser("chrome", { browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" });
const composition = await selectComposition({ serveUrl, id: comp, puppeteerInstance: browser });
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, output: path.join(out, `${comp}-${String(f).padStart(3, "0")}.png`), frame: Number(f), puppeteerInstance: browser, timeoutInMilliseconds: 180000 });
  console.log("still", f, Date.now() - t0, "ms");
}
await browser.close({ silent: true });
