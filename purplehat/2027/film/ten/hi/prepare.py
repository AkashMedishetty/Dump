"""Draws what the sets of "Hi." load: the phone's screens, the badge, the map, the certificate, the stage (ui.js), the wall and the sky (walls.py). It is not in the repository, it comes from the code.
python ten/hi/prepare.py          only what is missing"""
import os, sys, subprocess as sp
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.abspath('/opt/phe/work/ten/hi/ui'); gone = lambda *N: any(not os.path.exists(os.path.join(O, n+'.png')) for n in N); os.makedirs(O, exist_ok=True)
if gone('s0', 's1', 's2', 's3', 'badge', 'cert', 'back', 'map'): sp.run(['node', os.path.join(H, 'ui.js'), O], check=True, env={**os.environ, 'NODE_PATH': os.environ.get('NODE_PATH', os.path.abspath('/opt/phe/fonts/node_modules'))})
if gone('wall', 'sky'): sp.run([sys.executable, '-W', 'ignore', os.path.join(H, 'walls.py'), O], check=True)
assert not gone('s0', 's1', 's2', 's3', 'badge', 'cert', 'back', 'map', 'wall', 'sky'), 'a picture is missing in '+O
