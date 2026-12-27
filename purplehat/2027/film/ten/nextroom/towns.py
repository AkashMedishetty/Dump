"""The towns of the earth as sparks. Reads the list of all towns with more than 1,000 people (GeoNames, CC BY 4.0, through github.com/lutangar/cities.json), the land (Natural Earth, public domain) and the lights at night (NASA, public domain) and writes towns.npz:
T  where each spark ends (unit vectors), U  where it stands in the round firework before it moves, w  how bright the place is at night, home  the index of Hyderabad; land.png  the land, 4096 x 2048.
python ten/nextroom/towns.py <folder with cities.json, ne_50m_land.geojson, lights_2048.png>       only needed once, the result lies in the repository"""
import sys, os, json, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__))
def unit(lat, lon): a, o = np.radians(lat), np.radians(lon); return np.stack([np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)], -1)
def main(D):
    C = json.load(open(D+'/cities.json')); lat, lon = np.array([float(c['lat']) for c in C]), np.array([float(c['lng']) for c in C]); k = np.unique(np.round(np.stack([lat, lon], 1), 2), axis=0, return_index=True)[1]; k.sort(); lat, lon = lat[k], lon[k]; C = [C[i] for i in k]
    home = min((i for i, c in enumerate(C) if c['country'] == 'IN' and c['name'] == 'Hyderabad'), key=lambda i: abs(lat[i]-17.38)+abs(lon[i]-78.46)); print(len(C), 'towns; home', C[home])
    im = cv2.imread(D+'/lights_2048.png', 0).astype(np.float32)/255; im = cv2.GaussianBlur(im, (0, 0), 1.2); h, w = im.shape; B = im[np.clip(((90-lat)/180*h).astype(int), 0, h-1), np.clip(((lon+180)/360*w).astype(int), 0, w-1)]; B = .35+1.0*np.sqrt(np.clip(B/np.percentile(B, 97), 0, 1.6))
    M = np.zeros((2048, 4096), np.uint8); P = [np.array(r) for f in json.load(open(D+'/ne_50m_land.geojson'))['features'] for poly in ([f['geometry']['coordinates']] if f['geometry']['type'] == 'Polygon' else f['geometry']['coordinates']) for r in poly]
    q = lambda r: np.int32(np.round(np.stack([(r[:, 0]+180)/360*4096, (90-r[:, 1])/180*2048], 1)*16)); cv2.fillPoly(M, [q(r) for r in P], 255, cv2.LINE_AA, 4); cv2.imwrite(H+'/land.png', M)
    T = unit(lat, lon); n = len(T); i = np.arange(n)+.5; z = 1-2*i/n; o = np.pi*(1+5**.5)*i; U = np.stack([np.sqrt(1-z*z)*np.cos(o), np.sqrt(1-z*z)*np.sin(o), z], -1); g = np.random.default_rng(7); U = U[g.permutation(n)]; X = U.copy()
    for it in range(260):                                                                    # the shortest way for everybody at once: in every direction the first goes to the first, the second to the second
        R = np.linalg.qr(g.normal(size=(3, 3)))[0]; G = np.zeros_like(X)
        for a in R: x, t = X@a, T@a; G[np.argsort(x)] += (np.sort(t)-np.sort(x))[:, None]*a
        X += G*(.5 if it < 200 else .8); X /= np.linalg.norm(X, axis=1)[:, None]
    from scipy.spatial import cKDTree
    d, j = cKDTree(T).query(X, workers=-1); print('moved by', np.degrees(np.median(np.arccos(np.clip((U*T[j]).sum(1), -1, 1)))), 'degrees in the middle; towns that got a spark: %.0f %%' % (100*len(np.unique(j))/n))
    free = np.setdiff1d(np.arange(n), j); first = np.zeros(n, bool); first[np.unique(j, return_index=True)[1]] = True; extra = np.where(~first)[0]                 # the second spark of a town goes to the nearest town that has none
    from scipy.spatial import cKDTree as K; t = K(T[free]); taken = np.zeros(len(free), bool)
    for r in range(12):
        left = extra[[not first[e] for e in extra]] if len(extra) else extra
        if not len(left): break
        dd, jj = t.query(X[left], k=min(8*(r+1), len(free)), workers=-1)
        for e, c in zip(left, jj):
            for q_ in c:
                if not taken[q_]: taken[q_] = True; j[e] = free[q_]; first[e] = True; break
    left = extra[[not first[e] for e in extra]]; j[left] = np.random.default_rng(1).permutation(free[~taken])[:len(left)]; print('towns that got a spark: %.1f %%' % (100*len(np.unique(j))/n))
    near = np.array([len(q) for q in cKDTree(T).query_ball_point(T, .022, workers=-1)], np.float32); B = B*np.clip((40/near)**.62, .12, 1.25)                                          # the list knows every village in Europe: where towns stand close, each one shines less
    np.savez_compressed(H+'/towns.npz', T=np.int16(np.round(T[j]*32767)), U=np.int16(np.round(U*32767)), w=np.uint8(np.clip(B[j]*120, 0, 255)), home=int(np.where(j == home)[0][0])); print(os.path.getsize(H+'/towns.npz')/1e6, 'MB')
if __name__ == '__main__': main(sys.argv[1])
