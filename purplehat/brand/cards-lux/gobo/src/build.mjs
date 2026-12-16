// GOBO — one command: validate geometry, write print/CNC files, render photoreal mockups.
// node src/build.mjs            full build (print + all mockups at final resolution, ~15–25 min on CPU WebGL)
// node src/build.mjs --print    print/CNC files only (seconds)
// node src/build.mjs --preview  print + low-res mockup previews (fast check)
import path from 'path';
import { checks, GOBO } from './geom.mjs';
import { buildPrint } from './print.mjs';
import { renderShots } from './mockups.mjs';

const args = process.argv.slice(2);
console.log('GOBO · geometry checks');
let bad = 0;
for (const c of checks()) { console.log(`  ${c.ok ? 'ok  ' : 'FAIL'} ${c.what}: ${c.info}`); if (!c.ok) bad++; }
if (bad) { console.error(`${bad} check(s) failed — not writing files.`); process.exit(1); }

console.log('GOBO · print + CNC files');
for (const f of await buildPrint()) console.log('  ' + path.relative(GOBO, f));

if (!args.includes('--print')) {
  console.log('GOBO · mockups' + (args.includes('--preview') ? ' (preview)' : ''));
  await renderShots({ preview: args.includes('--preview'), ...(args.includes('--preview') ? { out: path.join(GOBO, 'mockups', 'preview') } : {}) });
}
console.log('done.');
