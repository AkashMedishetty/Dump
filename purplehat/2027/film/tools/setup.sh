#!/bin/bash
# Makes a fresh Linux machine ready for the films: Blender as a Python module, the typeface, recorded instruments and noises (all CC0). About 5 GB under /opt/phe.
# bash tools/setup.sh          safe to run again; prints what is missing at the end
P=${PHE:-/opt/phe}; mkdir -p $P/{ttf,samples,cache,work,fonts}; cd $P || exit 1; export GIT_TERMINAL_PROMPT=0
blender() { command -v uv >/dev/null || python3 -m pip install -q uv; [ -x b3d/bin/python ] || uv venv -q --python 3.13 b3d; VIRTUAL_ENV=$P/b3d uv pip install -q bpy==5.3.1 scipy numpy pillow opencv-python-headless soundfile numba OpenEXR scikit-image soxr pyloudnorm fonttools brotli; }
type_() { cd $P/fonts; [ -d node_modules/@fontsource-variable/anek-latin ] || { npm init -y >/dev/null 2>&1; npm i --silent @fontsource-variable/anek-latin; }; }
cut_() { [ -f $P/ttf/AnekLatin-ExpandedExtraBold.ttf ] || $P/b3d/bin/python - $P <<'PY'
import sys, glob
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
P = sys.argv[1]; src = glob.glob(P+'/fonts/node_modules/@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2')[0]
for n, wd, wg in (('ExpandedExtraBold', 125, 800), ('ExpandedSemiBold', 125, 600), ('SemiBold', 100, 600), ('Medium', 100, 500), ('CondensedSemiBold', 75, 600), ('ExpandedMedium', 125, 500)): g = inst(TTFont(src), dict(wdth=wd, wght=wg)); g.flavor = None; g.save('%s/ttf/AnekLatin-%s.ttf' % (P, n))
PY
}
repo() { cd $P/samples; [ -d "$2/.git" ] || git clone -q --filter=blob:none --no-checkout --depth 1 https://github.com/$1.git $2; cd $2 && git sparse-checkout init --no-cone 2>/dev/null; printf '%s\n' "${@:3}" > .git/info/sparse-checkout; git read-tree -mu HEAD; }
sounds() {
  repo sonic-pi-net/sonic-pi sp '/etc/samples/**' &
  repo sgossner/VSCO-2-CE vsco '/LICENSE' '/Strings/**' '/Percussion/**' '/Brass/**' '/Keys/Upright Piano/**' '/VSCO 1 Percussion/drums/**' &
  I='/Idiophones/Struck Idiophones'; repo sgossner/VCSL vcsl '/LICENSE' "$I/Slapstick/**" "$I/Ratchet/**" "$I/Claps/**" "$I/Cajon/**" "$I/Cabasa/**" "$I/Woodblock/**" "$I/Guiro/**" "$I/Shaker, Large/**" "$I/Shaker, Small/**" "$I/Finger Cymbals/**" "$I/Claves/**" "$I/Anvil/**" "$I/Hand Chimes/**" "$I/Slit Drum/**" "$I/Hi-Hat Cymbal/**" "$I/Suspended Cymbal 1/**" "$I/Brake Drum/**" "$I/Flexatone/**" "$I/Gong 2/**" "$I/Marimba/**" '/Idiophones/Friction Idiophones/Wine Glasses/**' '/Membranophones/Struck Membranophones/Frame Drum/**' '/Membranophones/Struck Membranophones/Bass Drum 1/**' '/Membranophones/Struck Membranophones/Bass Drum 2/**' '/Membranophones/Other Membranophones/**' "$I/Gong 1/**" '/Chordophones/Zithers/Dan Tranh/Normal/**' '/Chordophones/Zithers/Dan Tranh/Gliss/**' &
  ( repo iwenzhou/kenney .kenney '/Audio (295 files)/Casino sounds (50 sounds)/**' '/Audio (295 files)/RPG sounds (50 sounds)/**' '/Audio (295 files)/UI sounds (50 sounds)/**'; mkdir -p ../kenney/ui; cp "Audio (295 files)/Casino sounds (50 sounds)/"* "Audio (295 files)/RPG sounds (50 sounds)/"* ../kenney/; cp "Audio (295 files)/UI sounds (50 sounds)/"* ../kenney/ui/ ) &
  wait; }
(blender) & (type_) & (sounds) & wait; cut_
for f in b3d/bin/python ttf/AnekLatin-ExpandedMedium.ttf samples/sp/etc/samples/README.md samples/vsco/LICENSE samples/vcsl/LICENSE samples/kenney/cardPlace1.ogg samples/kenney/ui/click1.ogg; do [ -e $P/$f ] || echo "MISSING $f"; done
$P/b3d/bin/python -c "import bpy, cv2, scipy, numba, soundfile, OpenEXR, skimage, soxr; print('Blender', bpy.app.version_string, 'is ready')" 2>&1 | tail -1
