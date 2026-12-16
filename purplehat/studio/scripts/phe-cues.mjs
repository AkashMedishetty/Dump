#!/usr/bin/env node
// Print a PhE composition's sound cue list (JSON) for scripts/phe_score.py.
// Usage: node scripts/phe-cues.mjs [src/phe/kit-test/timeline.ts] > public/phe/audio/kit-test.cues.json
// Needs Node >= 22.18 (runs the timeline's TypeScript directly; it must stay import-free).
import { pathToFileURL } from "node:url";
import path from "node:path";

const file = path.resolve(process.argv[2] ?? "src/phe/kit-test/timeline.ts");
const mod = await import(pathToFileURL(file).href);
process.stdout.write(JSON.stringify(mod.cues(), null, 2) + "\n");
