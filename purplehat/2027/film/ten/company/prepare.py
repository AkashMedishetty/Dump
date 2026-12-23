"""Makes what the sets of "In good company." load from the work folder and what is not in the repository: the silk simulation and the traced light of the glass. Needs a few minutes, once per computer.
python ten/company/prepare.py            from the film folder, with the same Python that renders; what exists is kept"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'company'
SILK = '/opt/phe/work/sim/silk.npz'
LIGHTS = (30.0, 24.4, 44.0, 14.0, 39.0)          # height of the sun in c01/c02, c03, c04, c05, c07; what is missing here is made by the set itself
def main():
    from ten.company import sim_silk
    from ten.company.things import tumbler_mesh, tri, light_map, IOR, TINT, WATER, lin
    if not os.path.exists(SILK): os.makedirs(os.path.dirname(SILK), exist_ok=True); sim_silk.main(SILK)
    for el in LIGHTS: V, F, K, S = tumbler_mesh(WATER); T, ix = tri(F); light_map(V, T, [IOR[K[i]] for i in ix], [lin(TINT[K[i]]) for i in ix], el, key='w%gb' % WATER); print('light', el, flush=True)
if __name__ == '__main__': main()
