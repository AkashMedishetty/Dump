/**
 * Footage usage audit.
 *
 * The registry carries 40-odd usable slots and the campaign runs to fifteen
 * films, so there is no excuse for the same plate appearing in six of them. But
 * "am I reusing footage?" is not a question anyone can answer by reading fifteen
 * files - the reuse is invisible precisely because it is spread out.
 *
 * So it gets measured. This prints every slot with the films that reference it,
 * and every slot nothing references at all.
 *
 * Usage: node scripts/footage-audit.mjs [--unused]
 */
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const FILM_DIR = "src/tgasicon/films";
const ASSETS = "src/tgasicon/assets.ts";

/** Every slot in the FootageSlot union, in declaration order. */
const declared = [
  ...readFileSync(ASSETS, "utf8").matchAll(/^\s*\|\s*"([a-z0-9-]+)"/gm),
].map((m) => m[1]);

/** Slots the registry documents as deliberately out of the cut. */
const parked = new Set([
  "hyd-street-life",
  "hyd-metro",
  "hyd-tankbund-dusk",
  "hyd-tankbund-walkway",
  "hyd-tankbund-bridge",
  "hyd-findistrict-skyline",
]);

/**
 * Sources, split per film rather than per file.
 *
 * `slate.tsx` holds eleven films, so counting by file hides most of the reuse it
 * is meant to find - a slot appearing in three files could be three films or
 * thirteen. The slate is therefore cut into sections on its `const <name> =
 * film(` declarations, and each section attributed to its own film.
 */
const sources = [];
for (const file of readdirSync(FILM_DIR).filter((f) => /\.tsx?$/.test(f))) {
  if (["kit.tsx", "beats.tsx", "shell.tsx", "registry.ts"].includes(file)) continue;
  const src = readFileSync(join(FILM_DIR, file), "utf8");

  if (file !== "slate.tsx") {
    sources.push({ film: file.replace(/\.tsx?$/, ""), src });
    continue;
  }

  /**
   * Shot arrays are declared *above* the film that uses them, so splitting the
   * file on `const x = film(` alone attributes every montage to the previous
   * film. That is not a cosmetic error: it inflated four slots into the
   * "overused" bucket and hid the films actually responsible.
   *
   * So the arrays are collected separately and folded into whichever film
   * mentions them by name.
   */
  const arrays = [
    ...src.matchAll(/^const (\w+): readonly Shot\[\] = \[[\s\S]*?^\];/gm),
  ].map((m) => ({ name: m[1], body: m[0] }));

  // Cut the arrays out of the file before splitting it. An array physically
  // sitting between film A and film B lands inside A's slice, so A appears to
  // reference it by name and inherits every slot in it - which is how `saveDate`
  // came out owning three venue plates it never touches.
  let stripped = src;
  for (const a of arrays) stripped = stripped.replace(a.body, "");

  const marks = [...stripped.matchAll(/^const (\w+) = film\(/gm)];
  marks.forEach((m, i) => {
    const end = i + 1 < marks.length ? marks[i + 1].index : stripped.length;
    let body = stripped.slice(m.index, end);
    for (const a of arrays) {
      if (new RegExp(`\\b${a.name}\\b`).test(body)) body += "\n" + a.body;
    }
    sources.push({ film: m[1], src: body });
  });
}

const uses = new Map(declared.map((s) => [s, []]));

for (const { film, src } of sources) {
  const found = new Set();
  for (const m of src.matchAll(/slot(?:Portrait)?[:=]\s*"([a-z0-9-]+)"/g)) {
    found.add(m[1]);
  }
  for (const slot of found) {
    if (!uses.has(slot)) {
      console.error(`! ${film} references unknown slot "${slot}"`);
      continue;
    }
    uses.get(slot).push(film);
  }
}

const unused = declared.filter(
  (s) => uses.get(s).length === 0 && !parked.has(s),
);

if (process.argv.includes("--unused")) {
  console.log(unused.join("\n"));
  process.exit(0);
}

/**
 * Two pools are structurally shared and flagging them is crying wolf.
 *
 * `surg-*` is six slots, and eight of the fifteen films need clinical texture -
 * a floor of roughly four films per surgical slot is arithmetic, not laziness.
 *
 * `PORTRAIT_NATIVE` in assets.ts is four slots whose portrait masters are native
 * resolution rather than an enlarged centre crop. They are deliberately reused as
 * `slotPortrait` alternates across films, because the alternative is a soft
 * vertical cut - and the vertical cut is the one that gets watched.
 */
const structural = new Set([
  "surg-theatre",
  "surg-or-team",
  "surg-team-wide",
  "surg-instruments",
  "surg-hands-needle",
  "surg-equipment",
  "hyd-metro-dusk",
  "hyd-tankbund-sunset",
  "hyd-sec-dusk",
  "hyd-hitec-dusk",
]);

const LIMIT = 4;

const rows = [...uses.entries()]
  .filter(([s]) => !parked.has(s))
  .sort((a, b) => b[1].length - a[1].length || a[0].localeCompare(b[0]));

console.log("SLOT                          USES  FILMS");
for (const [slot, films] of rows) {
  const mark =
    films.length > LIMIT && !structural.has(slot) ? " <-- overused" : "";
  console.log(
    `${slot.padEnd(30)}${String(films.length).padStart(4)}  ${films.join(", ")}${mark}`,
  );
}

console.log(`\nslots in registry (excluding parked): ${rows.length}`);
console.log(`slots used:                           ${rows.length - unused.length}`);
console.log(`slots never used:                     ${unused.length}`);
if (unused.length) console.log(`  ${unused.join("\n  ")}`);
