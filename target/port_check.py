"""Checks South Figaro (or with PORT_PLACE=lodge the cabin in the woods) against the game's own map: port_check.py <folder with the .world file>
Is there ground under every tile that can be reached, does anything stand where people walk, are the doors where the game has them, and where does a roof hide somebody?"""
import math, numpy as np, os, struct, sys, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, here+'/../tools']; import importlib, mapdata; L = importlib.import_module(os.environ.get('PORT_PLACE', 'port')+'_levels'); HIGH, WIDE = L.ROWS, L.COLS
T, t0 = 16, time.time(); raw = open(f'{sys.argv[1]}/{L.MAP}.world', 'rb').read(); n, lamps = struct.unpack('<2i', raw[4:12]); v = np.frombuffer(raw[len(raw)-20*n:], [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); p = v['p'].reshape(-1, 3, 3); kind = v['n'][::3, 3].view(np.uint8)
m = mapdata.Map(L.MAP); picture = lambda q: np.array([np.frombuffer(bytes(v), np.uint8) for v in m.draw(q)]).reshape(HIGH*16, WIDE*16, 4)[..., :3].astype(int); over = [np.abs(picture(q)-(16, 8, 8)).sum(2) > 6 for q in (['UpperLayer', 'CeilLayer'], ['CeilLayer'])]; col = [np.array(m.col.get(k, [1]*(HIGH*WIDE))).reshape(HIGH, WIDE) for k in ('GroundCollision', 'UpperCollision')]; over = [np.zeros(over[0].shape, bool)]*2 if not m.col.get('GroundCollision') else over
def reach(g, todo):
    ok = np.zeros((HIGH, WIDE), bool)
    while todo:
        a, b = todo.pop()
        if not (0 <= a < WIDE and 0 <= b < HIGH) or ok[b, a] or g[b, a] in (1, 8, 10): continue
        ok[b, a] = True; todo += [(a+1, b), (a-1, b), (a, b+1), (a, b-1)]+([(a-1, b+1)] if a and g[b, a-1] == 10 else [])+([(a+1, b-1)] if a < WIDE-1 and g[b, a+1] == 8 else [])      # stairs are taken slantwise
    return ok
free = [reach(col[0], [(1, 28), (23, 2), (47, 2), (55, 33), (9, 47), (40, 47), (47, 46)]), reach(col[1], [(42, 26), (25, 7)])] if WIDE == 64 else [reach(c, list(L.START)) for c in col]; print('reachable: ground', free[0].sum(), 'upper', free[1].sum())
# every triangle as points, one or two units apart
solid = ((kind & 15) != 15) & ((kind & 15) != 14) & ((kind >> 4) == 0); q = p[solid]; k_ = kind[solid]; e = np.clip(np.ceil(np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1)/1.2), 1, 60).astype(int); P_, I_ = [], []
for s in np.unique(e):
    i, j = np.meshgrid(np.arange(s+1), np.arange(s+1)); ok = i+j <= s; a, b = i[ok]/s, j[ok]/s; w = np.stack([1-a-b, a, b], 1).astype(np.float32); ids = np.nonzero(e == s)[0]
    for o in range(0, len(ids), 100000): P_.append(np.einsum('kc,tcx->tkx', w, q[ids[o:o+100000]]).reshape(-1, 3)); I_.append(np.repeat(ids[o:o+100000], len(w)))
P_, I_ = np.concatenate(P_), np.concatenate(I_); x, y, z = P_[:, 0]+512, 512-P_[:, 1], P_[:, 2]; cell = np.floor(y/2).astype(int)*4096+np.floor(x/2).astype(int)+2048; order = np.argsort(cell, kind='stable'); cell, x, y, z, I_ = cell[order], x[order], y[order], z[order], I_[order]
def near(a, b, c, d):                                                                                                # the points in a box on the map
    out = [np.arange(*np.searchsorted(cell, [r*4096+math.floor(a/2)+2048, r*4096+math.floor(c/2)+2049])) for r in range(math.floor(b/2), math.floor(d/2)+1)]; i = np.concatenate(out); return i[(x[i] >= a) & (x[i] <= c) & (y[i] >= b) & (y[i] <= d)]
H = np.full((1100, 1100), -99.); ok = (x > -300) & (x < 1900) & (y > -300) & (y < 1900); np.maximum.at(H, (((y[ok]+300)/2).astype(int), ((x[ok]+300)/2).astype(int)), z[ok])
bad, way, hid = [], [], {}
for up in (0, 1):
    for r, c in zip(*np.nonzero(free[up])):
        h, s = L.stand(c, r*T+8, bool(up)); px, py = c*T+8, r*T+8+s; i = near(px-5, py-4, px+5, py+4); lo = z[i]; under = lo[lo < h+2.5]; top = under.max() if len(under) else -99
        if top < h-3: bad.append(f'{"upper" if up else "ground"} ({c},{r}) stands at {h:.0f}, highest thing under the feet {top:.0f}')
        j = near(px-4, py-1.5, px+4, py+2.5); j = j[(z[j] > h+4) & (z[j] < h+21)]
        if len(j): way.append((up, c, r, len(j), int(np.bincount(k_[I_[j]] & 15).argmax()), round(float(z[j].min()-h)), round(float(z[j].max()-h))))
        if up == 0 or col[0][r, c] != 9:
            seen = 0; pts = [(a, b) for a in (-5, 0, 5) for b in (3, 8, 13, 18, 23)]
            for a, b in pts: d = np.arange(3, 140, 1.5); seen += not (H[np.clip((py+d+300)/2, 0, 1099).astype(int), int((px+a+300)/2)] > h+b+d*math.tan(math.radians(42))+.8).any()
            hid[(up, c, r)] = 1-seen/len(pts)
print('no ground:', len(bad)); [print('  ', b) for b in bad[:30]]; names = 'brick coping timber iron glass turf slates plaster brass slab cobble quay dark new water leaf'.split(); print('something in the way:', len(way)); [print('  ', 'upper' if u else 'ground', (int(c), int(r)), 'points', n_, 'mostly', names[k], 'from', a, 'to', b, 'above the feet') for u, c, r, n_, k, a, b in way[:60]]
for (n_, a, b, h), (c, r) in zip(L.DOORS, L.GAME_DOORS):
    s = L.stand(c, r*T+8, h > 0)[1]; dx, dy = a-(c*T+8), b-((r+1)*T+s); print('door', n_, 'fits' if abs(dx) <= 1 and 0 <= dy <= 4 else f'IS OFF by {dx:g}, {dy:g}')
def mark(up, c, r): a, b = hid[(up, c, r)], over[up][max(0, r*T-8):r*T+14, c*T+2:c*T+14].mean(); return 'o' if a > .9 and b > .6 else '#' if a > .9 else '+' if a > .5 and b < .5 else 'v' if b > .9 and a < .3 else '.'
for up in (0, 1):
    print('hidden tiles,', 'upper' if up else 'ground', '(o hidden here and in the original, # only here, + more than half and only here, v only in the original, . seen)'); rows = np.nonzero(free[up].any(1))[0]
    for r in rows: print(f'{r:3d} '+''.join(' ' if not free[up][r, c] else mark(up, c, r) for c in range(WIDE)))
print('took', round(time.time()-t0), 's')
