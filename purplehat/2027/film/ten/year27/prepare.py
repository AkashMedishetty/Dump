"""Makes what the sets of this film load but the repository does not hold: the silk of August (about a minute). Run once per machine, after tools/setup.sh.
python ten/year27/prepare.py"""
import os, sys, subprocess
H = os.path.dirname(os.path.abspath(__file__)); OUT = '/opt/phe/work/sim/silk27.npz'
if os.path.exists(OUT): print('there already:', OUT)
else: subprocess.run([sys.executable, '-W', 'ignore', H+'/sim_silk.py', OUT], check=True)
