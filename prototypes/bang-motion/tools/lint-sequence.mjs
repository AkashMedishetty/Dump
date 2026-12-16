#!/usr/bin/env node
// lint-sequence.mjs — mechanical "is this a slide deck?" and PhE brand checks for an opener sequence.
// Our own adaptation of the structural checks in Bang Motion's SKILL.md (MIT, bangtutorial/bang-motion):
// rules an agent (or a person) can verify in the data instead of by feel.
//
//   node prototypes/bang-motion/tools/lint-sequence.mjs [path/to/sequence.js] [--theme path/to/client.json]
//
// Exit 0 = pass (warnings allowed), 1 = at least one rule failed.
import path from 'path'; import fs from 'fs'; import { pathToFileURL } from 'url';

const args = process.argv.slice(2);
const here = path.dirname(new URL(import.meta.url).pathname);
const file = path.resolve(args.find(a => a.endsWith('.js')) || path.join(here, '..', 'sequence.js'));
const ti = args.indexOf('--theme'), themeFile = ti >= 0 ? path.resolve(args[ti + 1]) : null;
const { SEQ, COPY } = await import(pathToFileURL(file).href);
const theme = themeFile ? JSON.parse(fs.readFileSync(themeFile, 'utf8')) : null;
const copy = { ...COPY, ...(theme?.copy || {}) };

const fails = [], warns = [], oks = [];
const rule = (ok, id, msg, level = 'fail') => (ok ? oks : level === 'warn' ? warns : fails).push(`${id}: ${msg}`);
const beats = SEQ.beats;

// 1. No fading sections: scenes change because the camera or the world moves
const fadeExits = beats.filter(b => /fade|dissolve|crossfade/i.test(b.exit || ''));
rule(!fadeExits.length, 'no-fading-sections', fadeExits.length ? `beats exit by fading: ${fadeExits.map(b => b.id).join(', ')}` : 'every beat exits by a camera or world move');

// 2. Varied transitions: no two consecutive exits alike, at least three kinds overall
const exits = beats.map(b => b.exit).filter(e => e && e !== 'hold');
const repeats = exits.filter((e, i) => i && e === exits[i - 1]);
rule(!repeats.length && new Set(exits).size >= Math.min(3, exits.length), 'varied-transitions', `exits: ${exits.join(' → ')}`);

// 3. A persistent subject in every beat
const noSubj = beats.filter(b => !b.subject);
rule(!!SEQ.subject && !noSubj.length, 'persistent-subject', noSubj.length ? `no subject in: ${noSubj.map(b => b.id).join(', ')}` : `"${SEQ.subject}" is in every beat`);

// 4. At most two text levels per beat
const crowded = beats.filter(b => new Set((b.text || []).map(t => t.level)).size > 2 || (b.text || []).length > 2);
rule(!crowded.length, 'two-text-levels', crowded.length ? `more than two text levels in: ${crowded.map(b => b.id).join(', ')}` : 'max two text levels per beat');

// 5. Legible: no text under 30 px on a 1080 px short side (and 0.028 u at any resolution)
const small = beats.flatMap(b => (b.text || []).filter(t => t.size * 1080 < 30).map(t => `${b.id}.${t.key} (${Math.round(t.size * 1080)} px)`));
rule(!small.length, 'min-text-size', small.length ? `too small: ${small.join(', ')}` : 'all text ≥ 30 px at 1080');

// 6. Copy is short: an opener carries one feeling
const long = beats.flatMap(b => (b.text || []).filter(t => t.level === 1 && String(copy[t.key] || '').length > 18).map(t => `${t.key}="${copy[t.key]}"`));
rule(!long.length, 'short-copy', long.length ? `level-1 lines over 18 characters: ${long.join(', ')}` : 'level-1 lines ≤ 18 characters', 'warn');
const missing = beats.flatMap(b => (b.text || []).filter(t => copy[t.key] == null).map(t => t.key));
rule(!missing.length, 'copy-present', missing.length ? `no copy for: ${missing.join(', ')}` : 'every text key has copy');

// 7. Sentence case, no shouting, no automatic full stops on headlines
const shout = Object.entries(copy).filter(([k, v]) => typeof v === 'string' && v.length > 3 && v === v.toUpperCase() && /[A-Z]/.test(v));
const stops = beats.flatMap(b => (b.text || []).filter(t => t.level === 1 && /\.$/.test(copy[t.key] || '')).map(t => t.key));
rule(!shout.length && !stops.length, 'sentence-case', shout.length || stops.length ? `all-caps: ${shout.map(s => s[0]).join(', ') || '-'}; full stops: ${stops.join(', ') || '-'}` : 'sentence case, no headline full stops', 'warn');

// 8. Every ground change has a visible trigger close to it
for (let i = 1; i < beats.length; i++) {
  const a = beats[i - 1], b = beats[i];
  if (a.ground !== b.ground) {
    const tr = b.groundTrigger;
    const near = tr && tr.at <= b.at + 0.05 && b.at - tr.at <= 1.2;
    rule(!!near, 'triggered-colour-change', `${a.ground} → ${b.ground} at ${b.at}s ${tr ? `by "${tr.by}" at ${tr.at}s` : 'has no trigger'}`);
  }
}

// 9. Grounds are on-brand: PhE allows night (projection-safe black) and paper (Warm White) only
const badGround = beats.filter(b => !(SEQ.grounds || []).includes(b.ground) || /violet|purple/i.test(b.ground));
rule(!badGround.length, 'phe-grounds', badGround.length ? `off-brand grounds: ${badGround.map(b => `${b.id}=${b.ground}`).join(', ')}` : `grounds ⊂ {${SEQ.grounds.join(', ')}}`);
if (theme?.colors) {
  const hex = (c) => { const n = parseInt(String(c).replace('#', '').slice(0, 6), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const violetish = (c) => { const [r, g, b] = hex(c); return b > g + 25 && r > g && b > 60 && r < 200; };
  const vg = ['bg', 'paper'].filter(k => theme.colors[k] && violetish(theme.colors[k]));
  rule(!vg.length || !String(theme.name || '').startsWith('phe'), 'no-violet-ground', vg.length ? `violet ground in ${vg.join(', ')}` : 'no violet grounds');
}

// 10. The camera never sits still for long (breathing drift is added on top and does not count)
const cam = SEQ.camera;
let longest = 0, at = 0;
for (let i = 1; i < cam.length; i++) {
  const a = cam[i - 1], b = cam[i], still = a[1] === b[1] && a[2] === b[2] && Math.abs(a[3] - b[3]) < 0.02;
  if (still && b[0] - a[0] > longest) { longest = b[0] - a[0]; at = a[0]; }
}
rule(longest <= 2.5, 'camera-moves', longest ? `longest still stretch ${longest.toFixed(1)}s from ${at}s` : 'the camera has an authored move in every stretch');
const travels = cam.filter((k, i) => i && (k[1] !== cam[i - 1][1] || k[2] !== cam[i - 1][2])).length;
rule(travels >= 2, 'camera-travels', `${travels} real camera travels (pans/tilts through the world)`);

// 11. Timing: an opener is 8–40 s to the payoff, beats ≥ 1.2 s, beats contiguous
rule(SEQ.landAt >= 8 && SEQ.landAt <= 40, 'length', `payoff lands at ${SEQ.landAt}s`);
const short = beats.filter(b => b.dur < 1.2 && b.kind !== 'cue');
rule(!short.length, 'beat-length', short.length ? `rushed beats: ${short.map(b => b.id).join(', ')}` : 'every beat ≥ 1.2 s', 'warn');
const gaps = beats.slice(1).filter((b, i) => Math.abs(beats[i].at + beats[i].dur - b.at) > 0.05);
rule(!gaps.length, 'contiguous', gaps.length ? `gaps/overlaps before: ${gaps.map(b => b.id).join(', ')}` : 'beats are contiguous');

// 12. Template skeleton smell (opener-konsep: hook → feature → feature → promise → logo → CTA)
const kinds = beats.map(b => b.kind);
rule(!(kinds.filter(k => /feature|card|tile/.test(k)).length >= 2 && kinds.includes('cta')), 'no-template-skeleton', `structure: ${kinds.join(' → ')}`);

console.log(`lint ${path.relative(process.cwd(), file)}${themeFile ? ' + ' + path.relative(process.cwd(), themeFile) : ''}`);
for (const o of oks) console.log('  ok    ' + o);
for (const w of warns) console.log('  warn  ' + w);
for (const f of fails) console.log('  FAIL  ' + f);
console.log(fails.length ? `\n${fails.length} rule(s) failed — rework before showing anyone.` : '\npass');
process.exit(fails.length ? 1 : 0);
