"""Makes what the sets of "Free to gather." keep in the work folder: who of the thousand chairs goes where, and the trails they leave in the dew. A minute, once per computer.
python ten/independence/prepare.py            from the film folder, with the same Python that renders; what exists is kept"""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(os.path.dirname(H))]; os.environ['FILM'] = 'independence'
if __name__ == '__main__':
    os.makedirs('/opt/phe/work/ten/independence', exist_ok=True)
    from ten.independence.i03_one import glide, plan_, trails
    a, b = plan_(); trails(glide, a, b); print('ready')
