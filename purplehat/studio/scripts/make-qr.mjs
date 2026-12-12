/**
 * Generates the QR codes for the closing card.
 *
 * Rendered ahead of time into public/brand/ rather than generated at render
 * time, so `qrcode` stays a devDependency and never has to run inside the
 * browser bundle 2145 times.
 *
 * Colours come from the brochure palette so the codes look designed rather than
 * pasted in: brand ink on cream, not black on white. Error correction is set to
 * "H" (~30% recoverable) because these get scanned off a phone screen playing a
 * compressed video, which is about the worst case a QR code can face.
 *
 * Usage: node scripts/make-qr.mjs
 */
import QRCode from "qrcode";
import { mkdir } from "node:fs/promises";

const OUT = "public/brand";

const TARGETS = [
  { file: "qr-home.png", url: "https://tgasicon2026.com" },
  { file: "qr-register.png", url: "https://tgasicon2026.com/register" },
  { file: "qr-abstracts.png", url: "https://tgasicon2026.com/abstracts" },
];

await mkdir(OUT, { recursive: true });

for (const { file, url } of TARGETS) {
  await QRCode.toFile(`${OUT}/${file}`, url, {
    errorCorrectionLevel: "H",
    type: "png",
    width: 900,
    margin: 1,
    color: {
      dark: "#1A1206", // brand ink
      light: "#FBF7EC", // creamLit, matches the card it sits on
    },
  });
  console.log(`[qr] ${file}  ->  ${url}`);
}

console.log("done");
