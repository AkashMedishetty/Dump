"""Makes what the set loads and the repository does not hold: the simulation of the balls. python ten/ask/prepare.py"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))]
from ten.ask.balls import load
print({k: v.shape for k, v in load().items()})
