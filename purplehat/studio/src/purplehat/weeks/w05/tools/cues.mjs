// Print PheWeek-05's sound cues (JSON) for score.py. Node >= 22.18 runs the TS timeline directly.
//   node --no-warnings tools/cues.mjs > /tmp/w05.cues.json
import { pathToFileURL } from "node:url";
import path from "node:path";
const mod = await import(pathToFileURL(path.resolve(import.meta.dirname, "../timeline.ts")).href);
process.stdout.write(JSON.stringify(mod.cues(), null, 1) + "\n");
