// The closing shot: name and tagline, the question, the button. Q comes from outside (one shot, many films).
const FS = 100, STAY = 'PhE', GAP = '', act = {}; const Q = (window.ENDING || {}).q || ['Who counts', 'every chair?'];
function over(f) { say('PurpleHat Events', 'S', 68, 1030, f, 8, 999); say('We compose experiences.', 'M', 44, 1106, f, 14, 999); cta(f - 16, Q, { y: 440, yb: 1330, at: 14, press: 38 }) }
