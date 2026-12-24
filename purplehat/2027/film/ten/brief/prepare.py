"""Makes what the sets of "Five lines." load: the card with its pressed lines as height and colour (card.py), the wall, the stamp, the postmark (art.py). It is not in the repository, it comes from the code.
python ten/brief/prepare.py          only what is missing"""
import os, sys, subprocess as sp
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.abspath('/opt/phe/work/ten/brief/ui'); gone = lambda *N: any(not os.path.exists(os.path.join(O, n)) for n in N); os.makedirs(O, exist_ok=True); C = ['card%d%s' % (k, e) for k in range(6) for e in ('.npz', '.png', '-ink.png')]; A = ['wall.png', 'stamp.png', 'post.png']
if gone(*C): sp.run([sys.executable, '-W', 'ignore', os.path.join(H, 'card.py'), O], check=True)
if gone(*A): sp.run([sys.executable, '-W', 'ignore', os.path.join(H, 'art.py'), O], check=True)
assert not gone(*C, *A), 'something is missing in '+O
