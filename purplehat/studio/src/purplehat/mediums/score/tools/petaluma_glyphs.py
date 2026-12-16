import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
f = TTFont(sys.argv[1]); cmap = f.getBestCmap(); gs = f.getGlyphSet()
upm = f['head'].unitsPerEm
want = {"gClef":0xE050,"timeSig4":0xE084,"noteheadBlack":0xE0A4,"restQuarter":0xE4E5,"dynamicMP":0xE52C,"dynamicP":0xE520,"dynamicMF":0xE52D,"fermataAbove":0xE4C0,"barlineFinal":0xE032}
out = {"upm":upm}
for k,cp in want.items():
    g = cmap.get(cp)
    if not g: print("missing",k); continue
    p = SVGPathPen(gs); gs[g].draw(p); b = BoundsPen(gs); gs[g].draw(b)
    out[k] = {"d": p.getCommands(), "adv": gs[g].width, "bbox": b.bounds}
json.dump(out, open(sys.argv[2],"w"))
print({k:(v["bbox"] if isinstance(v,dict) else v) for k,v in out.items()})
