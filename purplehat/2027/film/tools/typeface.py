"""Cuts the six styles of Anek Latin (OFL) that the films use out of the variable typeface: python tools/typeface.py [/opt/phe]
Before: npm i @fontsource-variable/anek-latin, in <folder>/fonts"""
import sys, os, glob
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
P = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '/opt/phe'); os.makedirs(P+'/ttf', exist_ok=True); src = glob.glob(P+'/fonts/node_modules/@fontsource-variable/anek-latin/files/anek-latin-latin-standard-normal.woff2')[0]
for n, wd, wg in (('ExpandedExtraBold', 125, 800), ('ExpandedSemiBold', 125, 600), ('SemiBold', 100, 600), ('Medium', 100, 500), ('CondensedSemiBold', 75, 600), ('ExpandedMedium', 125, 500)): g = inst(TTFont(src), dict(wdth=wd, wght=wg)); g.flavor = None; g.save('%s/ttf/AnekLatin-%s.ttf' % (P, n)); print(n)
