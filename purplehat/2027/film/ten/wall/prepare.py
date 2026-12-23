"""Works out everything that the sets keep in /opt/phe/cache: the plaster, the fire, the solids and all cuts, the bodies of the audience. Nothing of it is in the repository, all of it comes from the code and is the same on every computer.
FILM=wall python ten/wall/prepare.py          once before several workers start: they would otherwise write the same files at the same time"""
import os, sys, time; H = os.path.dirname(os.path.abspath(__file__)); os.environ['FILM'] = 'wall'; sys.path[:0] = [os.path.dirname(os.path.dirname(H))]
from remember.film import start
start(10, 1); t = time.time()
from ten.wall.things import *
from ten.wall import a02_brick as B, a05_fourth as D, a07_off as O, flames
from line.crowd import bodies
skin(); flames.fire(); S = solids(); cut(S, B.cells(), 'bricks'); cut(S, B.SIDES, 'sides'); cut(S, D.shards()[0], 'shards5'); cut(S, D.SIDES, 'sides5'); cut(S, O.blocks()[0], 'blocks4'); M = O.mark_blocks(); cut(*M, 'mark4')
bodies([(s, 'rest') for s in (1, 3, 5, 7, 8, 11)], ('#090C2A', '#0F174C')); print('ready after %.0f s' % (time.time()-t))
