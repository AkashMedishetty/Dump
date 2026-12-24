"""Makes what the sets of "2 a.m." load: the thirteen open typefaces of the sample cards (from npm, @fontsource), the screens and backdrops (art.py), the two cloths (cloth.py, some minutes). It is not in the repository, it comes from the code.
python ten/twoam/prepare.py          only what is missing"""
import os, sys, shutil, subprocess as sp
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
from ten.twoam import art
P = os.path.abspath('/opt/phe/fonts'); gone = lambda *N: any(not os.path.exists(art.OUT+n) for n in N); os.makedirs(art.OUT, exist_ok=True); PACK = ['@fontsource/'+n.split('-latin-')[0] for n in art.FACES.values()]
if any(not os.path.exists('/opt/phe/ttf/twoam-%s.ttf' % k) and not os.path.exists(art.FS_+n.split('-latin-')[0]+'/files/'+n+'-normal.woff2') for k, n in art.FACES.items()): sp.run([shutil.which('npm') or 'npm', 'i', '--no-audit', '--no-fund', *PACK], cwd=P, check=True)
[art.ttf(k) for k in art.FACES]
if gone('old.png', 'nice.png', *('call%02d.png' % i for i in range(18)), *('talk%d.png' % i for i in range(9)), *('late-call%02d.png' % i for i in range(18)), *('late-talk%d.png' % i for i in range(9))): art.main()
for k in ('duvet', 'flight'):
    if gone(k+'.npz'): sp.run([sys.executable, '-W', 'ignore', os.path.join(H, 'cloth.py'), k], check=True)
