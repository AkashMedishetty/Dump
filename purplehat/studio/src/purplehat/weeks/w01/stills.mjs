// QA stills: node src/purplehat/weeks/w01/stills.mjs <outdir> f1 f2 ...
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition, openBrowser } from "@remotion/renderer";
import path from "node:path";
import { fileURLToPath } from "node:url";
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, "../../../..");
const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.join(here, "entry.ts"), publicDir: path.join(root, "public") });
const browser = await openBrowser("chrome", { browserExecutable: "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" });
const composition = await selectComposition({ serveUrl, id: "PheWeek-01", puppeteerInstance: browser, inputProps: { muted: true } });
for (const f of frames) {
  await renderStill({ composition, serveUrl, output: path.join(out, `w01-${String(f).padStart(3, "0")}.png`), frame: Number(f), puppeteerInstance: browser, inputProps: { muted: true }, timeoutInMilliseconds: 180000 });
}
await browser.close({ silent: true });
