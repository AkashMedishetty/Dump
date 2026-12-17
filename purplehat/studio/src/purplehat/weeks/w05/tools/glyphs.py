"""Extract the extra Petaluma (SIL OFL 1.1) glyphs this film needs: sharp, half notehead, forte, piano, quarter rest.
python3 tools/glyphs.py Petaluma.otf ../glyphs.ts"""
import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
f = TTFont(sys.argv[1]); cmap = f.getBestCmap(); gs = f.getGlyphSet()
want = {"accidentalSharp": 0xE262, "noteheadHalf": 0xE0A3, "dynamicForte": 0xE522, "dynamicPiano": 0xE520, "restQuarter": 0xE4E5, "noteheadBlack": 0xE0A4}
out = {}
for k, cp in want.items():
    g = cmap[cp]
    p = SVGPathPen(gs); gs[g].draw(p); b = BoundsPen(gs); gs[g].draw(b)
    out[k] = {"d": p.getCommands(), "adv": gs[g].width, "bbox": [round(v, 1) for v in b.bounds]}
with open(sys.argv[2], "w") as fh:
    fh.write("/**\n * Extra music symbols from Petaluma (Steinberg, 2018), SIL Open Font License 1.1 (see ../../mediums/score/PETALUMA-OFL.txt).\n"
             " * Extracted with tools/glyphs.py (fontTools). Units: 250 = one staff space, y up, SMuFL origin.\n */\n")
    fh.write("export const GLYPH5 = " + json.dumps(out, indent=1) + " as const;\nexport type Glyph5Name = keyof typeof GLYPH5;\n")
print({k: v["bbox"] for k, v in out.items()})
