// usage: node stills.mjs <comp> <outdir> <frames comma> [blur 0/1]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";

const [comp, outdir, framesArg, blurArg] = process.argv.slice(2);
const studio = "/home/user/Dump/purplehat/studio";
const BX = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const cacheFile = "/tmp/claude-0/s/199845414859/scratchpad/onetake/bundle-path.txt";
let serveUrl;
if (process.env.REBUNDLE !== "0" || !fs.existsSync(cacheFile)) {
  serveUrl = await bundle({ entryPoint: path.join(studio, "src/phe/entry.ts"), publicDir: path.join(studio, "public") });
  fs.writeFileSync(cacheFile, serveUrl);
} else serveUrl = fs.readFileSync(cacheFile, "utf8");
const inputProps = { muted: true, blur: blurArg !== "0" };
const composition = await selectComposition({ serveUrl, id: comp, inputProps, browserExecutable: BX });
fs.mkdirSync(outdir, { recursive: true });
for (const f of framesArg.split(",").map(Number)) {
  const output = path.join(outdir, `${comp}-${String(f).padStart(3, "0")}.png`);
  await renderStill({ serveUrl, composition: { ...composition, props: { ...composition.props, ...inputProps } }, frame: f, output, inputProps: { ...composition.props, ...inputProps }, browserExecutable: BX });
  console.log(output);
}
