// QA stills: node src/purplehat/weeks/w05/tools/stills.mjs <outdir> f1 f2 ...   ("cover" renders the cover still)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../../../..");
const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.join(here, "../entry.ts"), publicDir: path.join(root, "public") });
const browser = await openBrowser("chrome", { browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" });
for (const f of frames) {
  const cover = f === "cover";
  const id = cover ? "PheWeek-05-cover" : "PheWeek-05";
  const composition = await selectComposition({ serveUrl, id, puppeteerInstance: browser, inputProps: { muted: true } });
  await renderStill({ composition, serveUrl, output: path.join(out, cover ? "cover.png" : `w05-${String(f).padStart(3, "0")}.png`), frame: cover ? 0 : Number(f), puppeteerInstance: browser, inputProps: cover ? { muted: true, still: "cover" } : { muted: true }, timeoutInMilliseconds: 180000 });
}
await browser.close({ silent: true });
