"""The two cloth simulations of "Give us an empty room.": the satin and the ribbon. About two minutes, once.   python room/prepare.py"""
import os, sys, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); SIM = '/opt/phe/work/sim/'; os.makedirs(SIM, exist_ok=True)
for n in ('satin', 'ribbon'):
    if not os.path.exists(SIM+n+'.npz'): sp.run([sys.executable, '-W', 'ignore', '%s/sim_%s.py' % (H, n), SIM+n+'.npz'], check=True)
