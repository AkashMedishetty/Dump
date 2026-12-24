"""Works out what the set keeps in /opt/phe/cache (the flips of all discs) before several workers start.   FILM=waveback python ten/waveback/prepare.py"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.waveback import state
print(len(state.simulate()['ev']), 'flips')
