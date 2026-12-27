"""python ph.py <hdri|tex|model> <id> [res] ...   fetches from Poly Haven (CC0) into /opt/phe/cache/ph; several at once: kind:id:res"""
import sys, os, json, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
D = '/opt/phe/cache/ph/'; UA = ['curl', '-sSfL', '-A', 'blender-asset-script/1.0', '--retry', '3', '--max-time', '180']
def js(i):
    p = D+'files/%s.json' % i; os.makedirs(D+'files', exist_ok=True)
    if not os.path.exists(p): sp.run(UA+['-o', p, 'https://api.polyhaven.com/files/'+i], check=True)
    return json.load(open(p))
def pull(u, p, size=0):
    if os.path.exists(p) and (not size or os.path.getsize(p) == size): return
    os.makedirs(os.path.dirname(p), exist_ok=True); sp.run(UA+['-o', p+'.part', u], check=True); os.replace(p+'.part', p)
def jobs(kind, i, res):
    F = js(i)
    if kind == 'hdri': e = F['hdri'].get(res) or F['hdri'][sorted(F['hdri'], key=lambda r: abs(int(r[:-1])-int(res[:-1])))[0]]; x = e.get('hdr') or e['exr']; return [(x['url'], D+'hdri/%s_%s.%s' % (i, res, 'hdr' if 'hdr' in e else 'exr'), x['size'])]
    if kind == 'tex':
        out = []
        for m in ('Diffuse', 'nor_gl', 'Rough', 'Displacement', 'AO', 'arm', 'Metal'):
            if m in F and res in F[m]: x = F[m][res]; f = 'png' if m in ('Displacement',) and 'png' in x else 'jpg' if 'jpg' in x else list(x)[0]; out.append((x[f]['url'], D+'tex/%s/%s_%s.%s' % (i, m, res, f), x[f]['size']))
        return out
    e = F['blend'].get(res) or F['blend'][sorted(F['blend'])[0]]; e = e['blend']; b = D+'model/%s/' % i; return [(e['url'], b+i+'.blend', e['size'])]+[(v['url'], b+k, v['size']) for k, v in e.get('include', {}).items()]
if __name__ == '__main__':
    J = []
    for a in sys.argv[1:]:
        k, i, r = (a.split(':')+['2k'])[:3]
        try: J += jobs(k, i, r)
        except Exception as e: print('NO', a, repr(e)[:150])
    with ThreadPoolExecutor(8) as ex: R = list(ex.map(lambda j: pull(*j), J))
    print(len(J), 'files', round(sum(os.path.getsize(p) for _, p, _ in J)/1e6), 'MB')
