"""Checks the world map against the game's own: atlas_check.py <work folder> <folder with the finished files>     See atlas_build.sh
Does the ground lie where people stand, does anything stand where they walk, is there a house or an opening at every way in, and where would rock or a roof hide whoever walks there?"""
import json, os, struct, sys, time; from atlas_kit import *
work, out = sys.argv[1:3]; NAME = 'Map_10010'; t0 = time.time(); Q = np.load(work+'/land.npz'); attr, walk, land = Q['attr'], Q['walk'], Q['land'] > .5; raw = np.memmap(f'{out}/{NAME}.world', np.uint8, 'r'); n, nl, W, H = struct.unpack('<4i', bytes(raw[4:20])); v = np.frombuffer(raw[len(raw)-20*n:], CORNER); kind = v['n'][::3, 3].view(np.uint8)
def stands(x, y):                                                                                                       # exactly what src/Heights.cs does with the file
    b = open(f'{out}/{NAME}.heights', 'rb').read(); w, h = struct.unpack('<2i', b[4:12]); left, top, step, first = struct.unpack('<4f', b[12:28]); z = np.frombuffer(b, '<i2', offset=28).reshape(w, h)*.01
    a, c = (x-left)/step, np.clip((top-y-first)/step, 0, h-1.001); i, j = np.floor(a).astype(int), c.astype(int); a, c = a-i, c-j; i, k = i % w, (i+1) % w; s, n = z[i, j]*(1-a)+z[k, j]*a, z[i, j+1]*(1-a)+z[k, j+1]*a; return s+(n-s)*c
r, c = np.nonzero(walk); x, y = c*T+8., r*T+13.; h = stands(x, y); print(f'{n//3} triangles, {nl} lamps, {len(c)} tiles to walk on, people stand {h.min():.1f} to {h.max():.1f} high'); bad = h < WATER+1; print('under water:', int(bad.sum()), [(int(a), int(b), round(float(q), 1)) for a, b, q in zip(c[bad], r[bad], h[bad])][:12] or 'nobody')
# the corners of everything that is solid, and points between them
part = kind >> 4; k = kind & 15; tri = np.nonzero((k != 14) & (k != 15))[0]; p = v['p'].reshape(-1, 3, 3); shade = v['s'].reshape(-1, 3, 4)[:, 0, 2]; ground = tri[(k[tri] == EARTH) & (shade[tri] < 250)]; other = tri[~np.isin(tri, ground, assume_unique=True)]
trunk = (k[other] == WOOD) & (shade[other] < 77); other = other[~trunk]; print(len(ground), 'triangles of land,', len(other), 'of things people built and stones,', int(trunk.sum()), 'of trunks')
g = np.full((SIZE//4, SIZE//4), -99., np.float32); low = -g; q = p[ground]; e = np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1); w = np.array([(a, b, 9-a-b) for a in range(10) for b in range(10-a)], np.float32)/9; q = np.concatenate([q.reshape(-1, 3), np.einsum('kc,tcx->tkx', w, q[e > 4.5]).reshape(-1, 3)]); i, j = ((OY-q[:, 1])/4).astype(int), ((q[:, 0]+OX)/4).astype(int); ok = (i >= 0) & (i < SIZE//4) & (j >= 0) & (j < SIZE//4); np.maximum.at(g, (i[ok], j[ok]), q[ok, 2]); np.minimum.at(low, (i[ok], j[ok]), q[ok, 2])
q = p[other]; q = q[(abs(q[:, 0, 0]) < OX) & (abs(q[:, 0, 1]) < OY)]; e = np.clip(np.ceil(np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1)/1.2), 1, 50).astype(int); P = []
for s in np.unique(e): a, b = np.meshgrid(np.arange(s+1), np.arange(s+1)); o = a+b <= s; w = np.stack([s-a[o]-b[o], a[o], b[o]], 1)/s; P.append(np.einsum('kc,tcx->tkx', w.astype(np.float32), q[e == s]).reshape(-1, 3))
P = np.concatenate(P); px, py, pz = P[:, 0]+OX, OY-P[:, 1], P[:, 2]; cell = (py//T).astype(int)*TILES+(px//T).astype(int); order = np.argsort(cell, kind='stable'); cell, px, py, pz = cell[order], px[order], py[order], pz[order]
i, j = (y/4).astype(int), (x/4).astype(int); deep = np.maximum(h-g[i, j], 0)+np.minimum(h-low[i, j], 0); off = (abs(deep) > 1) & (attr[r, c] != 18); print('ground elsewhere than the feet:', int(off.sum()), [(int(a), int(b), round(float(d), 1)) for a, b, d in zip(c[off], r[off], deep[off])][:12])
way = []
for a, b, z in zip(c, r, h):
    s = slice(*np.searchsorted(cell, [b*TILES+a, b*TILES+a+1])); f = (abs(px[s]-a*T-8) < 4) & (py[s] > b*T+10) & (py[s] < b*T+17) & (pz[s] > z+4) & (pz[s] < z+21)
    if f.any() and attr[b, a] not in (2, 21, 22, 24): way.append((int(a), int(b), int(f.sum()), int(attr[b, a])))
print('something in the way:', len(way)); print('  ', way[:40])
# rock that closes the way has to look like it: beside every way it is stone, and high enough to be seen
tile = lambda a, f: f(a.reshape(TILES, 8, TILES, 8), (1, 3)); wall = np.isin(attr, (19, 20)) & ~walk & (cv2.dilate(walk.astype(np.uint8), np.ones((3, 3))) > 0) & (tile(Q['sea'], np.mean) < .3); flat = wall & ((tile(Q['h'], np.max) < 6) | (tile(Q['rock'], np.max) < .8)); print(f'rock beside the ways: {int(wall.sum())} tiles, of these look open: {int(flat.sum())}', [(int(b), int(a), round(float(tile(Q["h"], np.max)[a, b]), 1)) for a, b in np.argwhere(flat)][:30])
# how much of somebody the camera cannot see, looking over whatever stands south of them
top = np.maximum(cv2.resize(g, (N, N), interpolation=cv2.INTER_LINEAR), -99); np.maximum.at(top, ((py/F).astype(int) % N, (px/F).astype(int) % N), pz); d = np.arange(6, 260, 2.)[None, :]; seen = np.zeros(len(c))
for a in (-5, 0, 5):
    for b in (4, 11, 18, 25): f = top[((y[:, None]+2+d)/F).astype(int) % N, ((x[:, None]+a)/F).astype(int) % N]; seen += ~(f > h[:, None]+b+d*SLOPE+.8).any(1)/12
hid = seen < .5; print(f'more than half hidden by rock or houses: {int(hid.sum())} tiles of {len(c)}'); print('  ', [(int(a), int(b), round(float(s), 2), int(attr[b, a])) for a, b, s in zip(c[hid], r[hid], seen[hid])][:60])
# no opening may show the sky: from the camera's side a line into it has to end at something
T_, hole = v['p'].reshape(-1, 3, 3), []
for c_, r_, timber in MOUTHS:
    w_ = 6.2 if timber else 6.8; o = np.array([mid_x(c_)-OX, OY-foot_y(r_), 0]); z_ = float(stands(np.array([mid_x(c_)]), np.array([foot_y(r_)+4.]))[0]); near = T_[(abs(T_[:, 0, 0]-o[0]) < 40) & (abs(T_[:, 0, 1]-o[1]) < 60)].astype(float); a = near[:, 0]; e1, e2 = near[:, 1]-a, near[:, 2]-a; miss = 0
    for q, up, side in [(q, up, side) for q in np.linspace(-.99, .99, 23) for up in np.linspace(.5, 9, 8) for side in (-.12, 0, .12)]:
            s, d = o+(q*w_, -2.6, z_+up), np.array([side, 1, -SLOPE]); k_ = np.cross(d, e2); det = (e1*k_).sum(1); det = np.where(abs(det) < 1e-9, 1e-9, det); t_ = s-a; u = (t_*k_).sum(1)/det; w = np.cross(t_, e1); m_ = (w*d).sum(1)/det; l = (w*e2).sum(1)/det; miss += not ((u >= 0) & (m_ >= 0) & (u+m_ <= 1) & (l > 0) & (l < 50)).any()
    if miss: hole.append((c_, r_, miss))
print('openings that show the sky:', hole or 'none')
# every way in: is there something built, or an opening, within reach?
E = json.load(open(os.path.join(os.path.dirname(work.rstrip('/')), NAME, 'entity_default.json'), encoding='utf-8-sig')); ways = set()
for l in E['layers']:
    for o in l.get('objects', []):
        q = {a['name']: a['value'] for a in o.get('properties', [])}
        if q.get('map_id', 0) > 0 and q.get('object_type') == 3: ways.add((int(o['x']//T), int(o['y']//T)-1, q['map_id']))
built = np.zeros((TILES, TILES), int); np.add.at(built, (cell//TILES, cell % TILES), 1); lone = [w for w in sorted(ways) if built[max(w[1]-2, 0):w[1]+2, max(w[0]-1, 0):w[0]+2].sum() < 3000]; print(len(ways), 'ways in, without anything built:', lone); print('took', round(time.time()-t0, 1), 's')
