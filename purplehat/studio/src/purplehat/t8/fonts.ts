import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";
import { loadFont as loadMono } from "@remotion/google-fonts/JetBrainsMono";
import { loadFont as loadSerif } from "@remotion/google-fonts/InstrumentSerif";
import { loadFont as loadSans } from "@remotion/google-fonts/InterTight";

// All free Google Fonts (OFL).
const unbounded = loadUnbounded("normal", { weights: ["400", "800", "900"], subsets: ["latin"] });
const mono = loadMono("normal", { weights: ["400", "700"], subsets: ["latin"] });
const serif = loadSerif("italic", { weights: ["400"], subsets: ["latin"] });
const sans = loadSans("normal", { weights: ["500", "700", "900"], subsets: ["latin"] });

export const F = {
  num: `"${unbounded.fontFamily}"`,
  mono: `"${mono.fontFamily}"`,
  serif: `"${serif.fontFamily}"`,
  sans: `"${sans.fontFamily}"`,
};

export const fontsReady = () =>
  Promise.all([unbounded.waitUntilDone(), mono.waitUntilDone(), serif.waitUntilDone(), sans.waitUntilDone()]).then(() =>
    Promise.all([
      document.fonts.load(`900 400px ${F.num}`),
      document.fonts.load(`800 400px ${F.num}`),
      document.fonts.load(`700 40px ${F.mono}`),
      document.fonts.load(`400 40px ${F.mono}`),
      document.fonts.load(`italic 400 40px ${F.serif}`),
      document.fonts.load(`700 40px ${F.sans}`),
      document.fonts.load(`900 40px ${F.sans}`),
    ]),
  );
