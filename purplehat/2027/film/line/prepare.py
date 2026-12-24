"""What the sets of "Drop us a line." load: the pictures on the phone, the cards and the poster. ui/make.sh draws them new; here the finished ones are put in place, on any computer.   python line/prepare.py"""
import os, sys, shutil, subprocess as sp; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), H+'/ui']
UI = '/opt/phe/work/line/ui/'; os.makedirs(UI, exist_ok=True)
for f in os.listdir(H+'/ui/made'):
    if not os.path.exists(UI+f): shutil.copy(H+'/ui/made/'+f, UI+f)
for n in ('phone', 'home'):
    if not os.path.exists(UI+n+'.npy'): sp.run([sys.executable, '-W', 'ignore', H+'/ui/lit.py', UI+n+'.png', UI+n+'.npy', '2340'], check=True)
