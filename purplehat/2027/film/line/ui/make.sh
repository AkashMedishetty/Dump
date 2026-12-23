#!/bin/bash
# ui/make.sh: every picture that a screen, a card or the poster in the film shows -> /opt/phe/work/line/ui
cd "$(dirname "$0")"; U=/opt/phe/work/line/ui; mkdir -p $U
python3 - "$U" <<'P'
import sys; U = sys.argv[1]; s = open('cards.html').read().replace('QRDATA', open('../../room/qr.txt').read().strip()); open(U+'/cards.html', 'w').write(s)
i = s.index('id=form'); a, b = s[:i], s[i:]; [open(U+'/cards%d.html' % k, 'w').write(a+b.replace('Zoya', n, 1)) for k, n in enumerate(('', 'Z', 'Zo', 'Zoy'))]
P
for x in "form 900 420" "btn 900 230" "ticket 980 1320" "map 1100 860" "seat 900 640"; do set -- $x; node shot.js $U/cards.html $U/$1.png $2 $3 1 $1; done
for k in 0 1 2 3; do node shot.js $U/cards$k.html $U/form$k.png 900 420 1 form; done
