// =====================================================================================================================
// BUSINESS-CARD MOCKUP HOOK for the brand guidelines (05 Applications → Business cards pages).
//
// The guidelines no longer draw the signature cards inline: every business-card page is built from this one list.
// To drop in new card options (e.g. from brand/cards-lux/), add entries at the TOP of CARD_MOCKUPS — the order here
// is the order in the guidelines. Paths are relative to brand/guidelines/ (so brand/cards-lux/x.png = '../cards-lux/x.png').
// Entries whose file does not exist yet are skipped silently, so placeholders can be listed before the files land.
//
//   src     PNG/JPG mockup (any size; shown with object-fit: contain, ideally 16:10 like 2400 × 1500)
//   title   card name shown in the caption
//   spec    one line: stock · finishes · colours
//   bg      page colour behind the image (match the mockup's own background so it reads full-bleed)
//   dark    true if bg is dark (caption turns light)
//   kind    'hero' = gets its own full-page spread + a tile on the overview; 'detail' = macro close-up (shown 2-up)
//   files   optional: print PDF(s) to cite in the caption
// =====================================================================================================================
export const CARD_MOCKUPS = [
  // ---- new options from brand/cards-lux/ go here, e.g.:
  // { src: '../cards-lux/<option-1>-mockup.png', title: '<Option 1>', spec: '<stock · finishes>', bg: '#1B1A1F', dark: true, kind: 'hero' },
  // { src: '../cards-lux/<option-1>-detail.png', title: '<Option 1> — detail', spec: '', bg: '#000', dark: true, kind: 'detail' },
  // { src: '../cards-lux/<option-2>-mockup.png', title: '<Option 2>', spec: '…', bg: '#D9D3C7', kind: 'hero' },
  // ---- earlier signature cards
  { src: 'cards/PhE-BusinessCard-M-mockup.png', title: 'Monolith', kind: 'hero', bg: '#1B1A1F', dark: true,
    spec: 'Violet board · blind-debossed PhE · Electric Blue foil dots · blue painted edge', files: 'cards/PhE-BusinessCard-M-Monolith-*.pdf' },
  { src: 'cards/PhE-BusinessCard-W-mockup.png', title: 'Window', kind: 'hero', bg: '#D9D3C7',
    spec: 'Warm White triplex · letterpress PhE · capsule die-cut window onto an Electric Blue core', files: 'cards/PhE-BusinessCard-W-Window-*.pdf' },
  { src: 'cards/PhE-BusinessCard-M-detail.png', title: 'Monolith — detail', kind: 'detail', bg: '#2A0D6E', dark: true, spec: 'Blind deboss · Electric Blue foil' },
  { src: 'cards/PhE-BusinessCard-W-detail.png', title: 'Window — detail', kind: 'detail', bg: '#F4F1EB', spec: 'Die-cut window onto the blue core' },
  { src: 'cards/PhE-BusinessCard-A-mockup.png', title: 'Ripple', kind: 'hero', bg: '#E6E2DA',
    spec: 'White triplex, blue core · letterpress ripple · foil person', files: 'cards/PhE-BusinessCard-A-Signature-Ripple-*.pdf' },
];
