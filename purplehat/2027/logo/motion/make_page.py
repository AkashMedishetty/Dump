"""python make_page.py      writes sting.html: the logo's arrival as one self-contained page. Open it to see it play. render(seconds) draws any moment."""
import json, os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+'/..'); import make as M
L = M.L; X = M.X; W, HT = M.W, M.HT; parts = []
import re
def box(d):
    n = [float(v) for v in re.findall(r'-?\d+\.?\d*', d)]; x, y = n[0::2], n[1::2]; return (min(x)+max(x))/2, (min(y)+max(y))/2
for i, k in ((0, 'P'), (2, 'h-stem'), (3, 'h-arch'), (4, 'E-top'), (6, 'E-bowl')): d = L['outline_parts'][k]; parts.append(dict(id=k, d=d, n=i, c=box(d), kind='stroke'))
for i, d in zip((8, 9, 10), L['dots']): parts.append(dict(id='dot-'+d['id'], x=d['x'], y=d['y'], r=L['rd'], n=i, c=(d['x'], d['y']), kind='dot'))
y1 = HT+1.55*X; y2 = y1+1.02*X; a = M.words(M.N1, 600, W, y=y1)[0]; b = M.words(M.N2, 500, W, y=y2)[0]
parts += [dict(id='name', d=a, n=13, c=(W/2, y1-14), kind='name'), dict(id='line', d=b, n=15, c=(W/2, y2-9), kind='name')]
json.dump(parts, open(H+'/parts.json', 'w'))
open(H+'/sting.html', 'w').write(open(H+'/sting.src.html').read().replace('/*PARTS*/[]', json.dumps(parts))); print(len(parts), 'parts')
