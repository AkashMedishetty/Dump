#!/usr/bin/env python3
"""
Week 8: bake DM Sans (SIL OFL 1.1) outlines for every string the plotter draws, as flattened contours.
Instances the variable font per style (wght/opsz), applies GPOS pair kerning (formats 1 and 2) and tracking,
and writes ../glyphs.json: { style: { text: { w, glyphs: [{ ch, x, bb, c: [[x0,y0,x1,y1,...], ...] }] } } }.
Units: 1 = 1/1000 em, y down (baseline 0). Usage: python3 tools/glyphs.py public/phe/fonts/DMSans.ttf glyphs.json
"""
import json, math, sys
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen

STYLES = {
    # name: (wght, opsz, tracking em, strings)
    "title": (500, 40, -0.03, ["OPAI", "2025", "2026", "MBSE", "Summit", "MBSE Summit", "ANMPICON", "TG ASICON", "Four rooms.", "One call.", "We compose", "experiences."]),
    "body": (400, 24, 0.0, ["INCOSE India", "PCCOE, Pune", "AIG Hospital", "Hyderabad", "ESCI, Gachibowli", "11\u201313 Sept 2026", "2025"]),
    "label": (500, 14, 0.2, ["DELEGATE", "LOGBOOK", "01", "02", "03", "04", "NAME"]),
}


class Flat(BasePen):
    def __init__(self, gs, tol=6.0):
        super().__init__(gs)
        self.c, self.cur, self.tol = [], None, tol

    def _moveTo(self, p):
        self.cur = [p[0], -p[1]]
        self.c.append(self.cur)

    def _lineTo(self, p):
        self.cur += [p[0], -p[1]]

    def _n(self, pts):
        L = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        return max(2, math.ceil(L / self.tol))

    def _qCurveToOne(self, p1, p2):
        p0 = self._getCurrentPoint()
        n = self._n([p0, p1, p2])
        for k in range(1, n + 1):
            t = k / n
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.cur += [x, -y]

    def _curveToOne(self, p1, p2, p3):
        p0 = self._getCurrentPoint()
        n = self._n([p0, p1, p2, p3])
        for k in range(1, n + 1):
            t = k / n
            a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
            self.cur += [a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], -(a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])]

    def _closePath(self):
        if self.cur and len(self.cur) >= 4 and (abs(self.cur[0] - self.cur[-2]) > 1e-6 or abs(self.cur[1] - self.cur[-1]) > 1e-6):
            self.cur += self.cur[:2]

    _endPath = _closePath


def kerning(font):
    """pair -> xAdvance adjustment from GPOS 'kern' PairPos lookups"""
    gpos = font["GPOS"].table
    idx = set()
    for fr in gpos.FeatureList.FeatureRecord:
        if fr.FeatureTag == "kern":
            idx.update(fr.Feature.LookupListIndex)
    subs = []
    for i in sorted(idx):
        lk = gpos.LookupList.Lookup[i]
        for st in lk.SubTable:
            if lk.LookupType == 9:
                st = st.ExtSubTable
            if getattr(st, "LookupType", 2) == 2 or st.__class__.__name__ == "PairPos":
                subs.append(st)

    def get(a, b):
        for st in subs:
            cov = st.Coverage.glyphs
            if a not in cov:
                continue
            if st.Format == 1:
                ps = st.PairSet[cov.index(a)]
                for r in ps.PairValueRecord:
                    if r.SecondGlyph == b:
                        return getattr(r.Value1, "XAdvance", 0) or 0
            elif st.Format == 2:
                c1 = st.ClassDef1.classDefs.get(a, 0)
                c2 = st.ClassDef2.classDefs.get(b, 0)
                v = st.Class1Record[c1].Class2Record[c2].Value1
                x = getattr(v, "XAdvance", 0) or 0 if v is not None else 0
                if x:
                    return x
        return 0
    return get


def main(src, out):
    res = {}
    for name, (wght, opsz, track, strings) in STYLES.items():
        f = instancer.instantiateVariableFont(TTFont(src), {"wght": wght, "opsz": opsz})
        upm = f["head"].unitsPerEm
        cmap = f.getBestCmap()
        gs = f.getGlyphSet()
        kern = kerning(f)
        sty = {}
        for s in strings:
            x = 0.0
            glyphs = []
            prev = None
            for ch in s:
                g = cmap[ord(ch)]
                if prev is not None:
                    x += kern(prev, g) * 1000 / upm
                pen = Flat(gs)
                gs[g].draw(pen)
                cs = [[round(v * 1000 / upm + (x if i % 2 == 0 else 0), 2) for i, v in enumerate(c)] for c in pen.c if len(c) >= 6]
                xs = [v for c in cs for v in c[0::2]]
                ys = [v for c in cs for v in c[1::2]]
                bb = [min(xs), min(ys), max(xs), max(ys)] if xs else [x, 0, x, 0]
                glyphs.append({"ch": ch, "x": round(x, 2), "bb": [round(v, 2) for v in bb], "c": cs})
                x += gs[g].width * 1000 / upm + track * 1000
                prev = g
            sty[s] = {"w": round(x - track * 1000, 2), "glyphs": glyphs}
        res[name] = sty
    json.dump(res, open(out, "w"), separators=(",", ":"))
    print({k: list(v.keys()) for k, v in res.items()})


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
