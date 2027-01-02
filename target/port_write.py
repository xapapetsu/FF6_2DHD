"""Joins the sections of South Figaro, adds its lawns, its water and what lies under it, and writes the .world file of map 38, how high people stand there, and which doors and machines move.
port_write.py prep <work folder>        where people can walk and where grass may grow, for port_scene.py
port_write.py <work folder> <out folder>        See port_build.sh"""
import cv2, math, numpy as np, os, struct, sys, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, here+'/../tools']; import importlib; L = importlib.import_module(os.environ.get('PORT_PLACE', 'port')+'_levels')      # port: the town, ferry: the pier with the ship
OX = OY = 512; PITCH, FOV, TALL = 42, 24, 240; T = 16; X0, Y0, X1, Y1 = L.AREA; SUN, SUNPOWER, SKYPOWER = (-.58, -.46, .67), .92, .46
TURF, GLASS, QUAY, WATER, LEAF = 5, 4, 11, 14, 15; unit = lambda v: np.asarray(v, float)/np.linalg.norm(v); smooth = lambda t: (lambda q: q*q*(3-2*q))(np.clip(t, 0, 1))
def value(x, y, seed):
    xi, yi = np.floor(x), np.floor(y); f, g = x-xi, y-yi; u, v = f*f*(3-2*f), g*g*(3-2*g); h = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def fbm(x, y, seed, n=3): return sum(value(x*2**i, y*2**i, seed+i)*.5**i for i in range(n))/sum(.5**i for i in range(n))
away = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)                                        # how far it is to the nearest place where m is true

def prep(work):
    import mapdata; m = mapdata.Map(L.MAP); g = np.array(m.col['GroundCollision']).reshape(64, 64); x, y = np.meshgrid(np.arange(X0, X1)+.5, np.arange(Y0, Y1)+.5); c, r = np.floor(x/T).astype(int), np.floor(y/T).astype(int); tile = lambda f: np.array([[f(a, b) for a in range(-20, 85)] for b in range(-22, 90)])[np.clip(r+22, 0, 111), np.clip(c+20, 0, 104)]
    ok = np.zeros((64, 64), bool); todo = [(1, 28), (23, 2), (47, 2), (55, 33), (9, 47), (40, 47), (47, 46)]                                # everything that can be reached from the ways into the town
    while todo:
        a, b = todo.pop()
        if 0 <= a < 64 and 0 <= b < 64 and not ok[b, a] and g[b, a] != 1: ok[b, a] = True; todo += [(a+1, b), (a-1, b), (a, b+1), (a, b-1)]
    walk = tile(lambda a, b: 0 <= a < 64 and 0 <= b < 64 and ok[b, a]); box = lambda rs, e=0: np.any([(x >= a-e) & (x < c_+e) & (y >= b-e) & (y < d+e) for a, b, c_, d in rs], 0)
    way = np.full(x.shape, 1e9); wob = 11*(fbm(x*.05, y*.05, 5)-.5)+5*(fbm(x*.19, y*.19, 9)-.5)
    for pts, w in L.ROADS:
        for (a, b), (c_, d) in zip(pts, pts[1:]): t = np.clip(((x-a)*(c_-a)+(y-b)*(d-b))/((c_-a)**2+(d-b)**2), 0, 1); way = np.minimum(way, np.hypot(x-a-t*(c_-a), y-b-t*(d-b))-w)
    inner = away(~box(L.STREET)); street = (way+wob < 0) | (inner+wob*.8 > 3); wet, slab = tile(L.wet).astype(bool), tile(L.slab).astype(bool); house = box(L.HOUSES.values()) & ~box(L.OPEN_UNDER.values()); wall = box(L.TOP+L.LANDING); garden = box([v[1:5] for v in L.GREENS]); busy = walk | wet | slab | house | wall | (way < 0) | garden; far = away(busy)
    street &= ~(wet | slab | house | wall | garden); turf = ~(wet | slab | house | wall | garden | street); land = smooth((far-26)/110)*(3+15*fbm(x*.011, y*.011, 21)); np.savez(work+'/walk.npz', at=(X0, Y0), walk=walk, far=far.astype(np.float32), street=street, turf=turf, land=land.astype(np.float32), garden=garden)
    np.savez(work+'/masks.npz', pad=0, mid=(OX, OY), ground=np.zeros((1, 1), np.float32)); np.savez(work+'/fields.npz', none=np.zeros((2, 2))); print('walk', int(ok.sum()), 'tiles, turf', round(float(turf.mean()), 2))
if sys.argv[1] == 'prep': prep(sys.argv[2]); sys.exit()
work, dst = sys.argv[1:3]; LAND = getattr(L, 'LAND', True); COLS, ROWS, SECTIONS = [getattr(L, k, v) for k, v in (('COLS', 64), ('ROWS', 64), ('SECTIONS', ('ground', 'wall', 'north', 'south', 'green')))]
if LAND: A = np.load(work+'/walk.npz'); far, street, turfy, land, garden = A['far'], A['street'], A['turf'], A['land'], A['garden']
look = lambda m, x, y: m[np.clip(np.asarray(y-Y0).astype(int), 0, m.shape[0]-1), np.clip(np.asarray(x-X0).astype(int), 0, m.shape[1]-1)]

# ---- where people stand: columns are tiles, along the way north it is exact to the pixel
def heights():
    low, up = [np.zeros((COLS, ROWS*T)) for _ in 'ab'], [np.zeros((COLS, ROWS*T)) for _ in 'ab']
    for c in range(COLS):
        for j in range(ROWS*T):
            for k, u in ((0, False), (1, True)): z, s = L.stand(c, j+.5, u); low[k][c, j] = z; up[k][c, j] = -s                             # the second pair of tables counts to the north
    with open(f'{dst}/{L.MAP}.heights', 'wb') as f:
        f.write(b'F6H2'+struct.pack('<2i', COLS, ROWS))
        for t in (low, up): f.write(np.round(np.stack(t)*100).astype('<i2').tobytes())
def parts():
    q = ['# see src/Parts.cs.  swing part, x y of the door, hinge x y z, degrees, seconds, reach']
    for (n, x, y, z), (c, r) in zip(L.DOORS, L.GAME_DOORS): q.append(f'swing 1 {c*T+8:g} {(r+1)*T:g} {x-6.75:g} {y+1.2:g} {z+15:g} 82 0.5 24')
    q.append('# the machines that lift water out of the canal: chain part, x y z, way x y z, units a second, reach.  spin part, x y z, axis x y z, degrees a second, reach')
    for (x, y), s in zip(L.PUMPS, (1, 1)): z = L.PUMP_FOOT+15; q += [f'chain 2 {x-12.8:g} {y+.5:g} -8 0 0 16 14 46', f'chain 3 {x+12.8:g} {y+.5:g} -8 0 0 -16 14 46', f'spin 4 {x:g} {y+1:g} {z:g} 0 1 0 64 16']
    q.append('# the boats rock on the water: sway part, x y z, axis x y z, degrees, seconds, reach'); q += [f'sway 5 {b[1]:g} {b[2]:g} {L.WATER+2:g} {math.cos(b[3]):.3f} {-math.sin(b[3]):.3f} 0 {1.1 if b[0] == "sail" else 2.4} {(5.2, 4.1, 4.6, 6.3)[i]} {95 if b[0] == "sail" else 44}' for i, b in enumerate(L.BOATS)]
    q += getattr(L, 'MORE_PARTS', [])
    open(f'{dst}/{L.MAP}.parts', 'w', newline='\n').write('\n'.join(q)+'\n')
    if hasattr(L, 'SMOKE'): open(f'{dst}/{L.MAP}.smoke', 'w', newline='\n').write(''.join(f'{x:g} {y:g} {to}   # {why}\n' for x, y, to, why in L.SMOKE))

# ---- lawns and earth; the water and its bed.  Every corner has its own shades, so that they change softly
def quads(xs, ys, keep, z, shade, flat=False):
    x, y = np.meshgrid(xs, ys); h = z(x, y); s = shade(x, y); p = np.stack([x-OX, OY-y, h], 2); e = 2.; n = np.zeros(p.shape); n[..., 2] = 1
    if not flat: n = np.stack([-(z(x+e, y)-z(x-e, y))/2/e, (z(x, y+e)-z(x, y-e))/2/e, np.ones(x.shape)], 2); n /= np.linalg.norm(n, axis=2)[..., None]
    q = lambda a: np.concatenate([np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:]], 2), np.stack([a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], 2)], 0).reshape(-1, 3, a.shape[-1]); mx, my = (x[:-1, :-1]+x[1:, 1:])/2, (y[:-1, :-1]+y[1:, 1:])/2; k = np.concatenate([keep(mx, my)]*2, 0).ravel(); return q(p)[k], q(n)[k], q(s)[k]
tiles = lambda f: np.array([[f(c, r) for c in range(-20, 85)] for r in range(-22, 90)]); WET, SALT = tiles(L.wet).astype(bool), tiles(L.salt).astype(bool); at_ = lambda m, x, y: m[np.clip(np.floor(y/T).astype(int)+22, 0, 111), np.clip(np.floor(x/T).astype(int)+20, 0, 104)]
def ground():
    paved = cv2.GaussianBlur((street | ~(turfy | garden)).astype(np.float32), (0, 0), 2.6); z = lambda x, y: look(land, x, y)*1.-.75*smooth((look(paved, x, y)-.35)/.4); wear = lambda x, y: np.stack([np.full(x.shape, .5), np.clip(look(paved, x, y)*1.25, 0, 1), np.full(x.shape, .5)], 2); roof = lambda x, y: np.any([(x > a+9) & (x < c-9) & (y > b+9) & (y < d-9) for a, b, c, d in L.TOP], 0)
    near = getattr(L, 'NEAR', (-80, -100, 1104, 800)); inner = lambda x, y: (x > near[0]) & (x < near[2]) & (y > near[1]) & (y < near[3]); a = quads(np.arange(near[0], near[2]+1, 4.), np.arange(near[1], near[3]+1, 4.), lambda x, y: ~at_(WET, x, y) & ~roof(x, y), z, wear)
    xs, ys = np.unique(np.r_[np.arange(X0+12, X1-8, 16), near[0], near[2]]), np.unique(np.r_[np.arange(Y0+10, Y1-8, 16), near[1], near[3]]); b = quads(xs.astype(float), ys.astype(float), lambda x, y: ~at_(WET, x, y) & ~inner(x, y) & (y < 1000), z, wear)
    hi = [quads(np.linspace(g[1], g[3], 17), np.linspace(g[2], g[4], 29), lambda x, y: x > 0, lambda x, y: np.full(x.shape, L.WALL+.2), lambda x, y: np.full((*x.shape, 3), (.5, 0, .5)), True) for g in L.HIGH_GREENS]; return [np.concatenate(v) for v in zip(a, b, *hi)]
def sky():                                                                                                            # how much of the sky the water sees when we look at it: 0 under a vault and close below a wall in the north, 1 in the open
    H = np.full((1260//2+180, 1700//2), -99., np.float32); n = np.clip(np.ceil(np.max(np.linalg.norm(tri-np.roll(tri, 1, 1), axis=2), axis=1)/2.5), 1, 30).astype(int)
    n[np.isin(own, [i for i, v in enumerate(names) if v in getattr(L, 'THIN', ())])] = 0                                # masts and ropes hide next to nothing
    for m in np.unique(n[n > 0]):
        i, j = np.meshgrid(np.arange(m+1), np.arange(m+1)); ok = i+j <= m; a, b = i[ok]/m, j[ok]/m; q = tri[n == m]; w = np.stack([1-a-b, a, b], 1)
        for k in range(0, len(q), 200000): v = np.einsum('kc,tcx->tkx', w, q[k:k+200000]).reshape(-1, 3); c, r = ((v[:, 0]+OX+20*T)/2).astype(int), ((OY-v[:, 1]+22*T)/2).astype(int); g = (c >= 0) & (c < H.shape[1]) & (r >= 0) & (r < H.shape[0]); np.maximum.at(H, (r[g], c[g]), v[g, 2])
    return H
def open_(H, x, y):
    c, r = ((x+20*T)/2).astype(int), ((y+22*T)/2).astype(int); out_ = np.zeros(x.shape, np.float32)
    for e in (.55, .78, 1.05):
        for s in (-.18, .18):
            hid = np.zeros(x.shape, bool)
            for d in range(0, 75): hid |= H[np.clip(r-d, 0, H.shape[0]-1), np.clip(c+int(d*s), 0, H.shape[1]-1)] > L.WATER+1.5+d*2*e
            out_ += ~hid
    return cv2.GaussianBlur(out_/6, (0, 0), 1.1)
def water():
    if not WET.any(): return [np.zeros((0, 3, 3))]*3, [np.zeros((0, 3, 3))]*3
    H = sky()
    fine = cv2.resize(WET.astype(np.uint8), None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST).astype(bool)                                     # two units to a cell
    for a, b, y, _ in L.MOUTHS: fine[int((y+22*T-30)/2):int((y+22*T)/2), int((a+20*T)/2):int((b+20*T)/2)] = True
    off = away(~fine)*2.; hulls = np.zeros(fine.shape, np.uint8)                                                     # foam also laps around the boats
    for i, v in enumerate(names):
        if v.startswith('boat'): q = tri[(own == i) & ((kind >> 4 == 5) | (v == 'boat ship'))].reshape(-1, 3); q = q[np.abs(q[:, 2]-L.WATER-1) < 2]; len(q) and cv2.fillConvexPoly(hulls, cv2.convexHull(np.round(np.column_stack([(q[:, 0]+OX+20*T)/2, (OY-q[:, 1]+22*T)/2])).astype(np.int32)), 1)
    off = np.minimum(off, away(hulls > 0)*2.+3.4); salt = cv2.GaussianBlur(cv2.resize(SALT.astype(np.float32), None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST), (0, 0), 14); sm = lambda m, x, y: cv2.remap(m.astype(np.float32), ((x+20*T)/2-.5).astype(np.float32), ((y+22*T)/2-.5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    shade = lambda x, y: np.stack([np.clip(sm(off, x, y)/48, 0, 1), np.clip(sm(salt, x, y)*1.1, 0, 1), open_(H, x, y)], 2); xs, ys = np.arange(-20*T, 85*T+1, 4.), np.arange(-22*T, 90*T+1, 4.); dry = lambda x, y: fine[np.clip(((y+22*T)/2).astype(int), 0, fine.shape[0]-1), np.clip(((x+20*T)/2).astype(int), 0, fine.shape[1]-1)]
    near = lambda x, y: sm(off, x, y) < 70; coarse = lambda v: np.floor(v/16)*16+8; lo = quads(xs, ys, lambda x, y: dry(x, y) & near(coarse(x), coarse(y)), lambda x, y: np.full(x.shape, L.WATER), shade, True); hi = quads(np.arange(-20*T, 85*T+1, 16.), np.arange(-22*T, 90*T+1, 16.), lambda x, y: dry(x, y) & ~near(x, y), lambda x, y: np.full(x.shape, L.WATER), shade, True)
    rough = lambda x, y: np.stack([.1+.5*fbm(x*.03, y*.03, 50), np.zeros(x.shape), fbm(x*.11, y*.11, 51)], 2); bed = quads(np.arange(-20*T, 85*T+1, 16.), np.arange(-22*T, 90*T+1, 16.), dry, lambda x, y: np.where(sm(salt, x, y) > .5, L.SEA_BED, L.CANAL_BED)+3*fbm(x*.05, y*.05, 52), rough, True); return [np.concatenate(v) for v in zip(lo, hi)], bed

# ---- all triangles of the town, without those that no camera ever sees.  The camera always looks north, so what faces north is only kept if it lies flat enough, or if it stands towards the sun and throws a shadow
tri, kind, shade, own, names, lights = [], [], [], [], [], []
for p in SECTIONS:
    q = np.load(f'{work}/part_{p}.npz'); tri.append(q['tri']); kind.append(q['kind']); shade.append(q['shade']); own.append(q['own']+len(names)); names += q['names'].tolist(); lights += q['lights'].tolist()
tri, kind, shade, own = map(np.concatenate, (tri, kind, shade, own)); n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; seen = (n@unit(SUN) > .05) | (kind > 15)
for turn in (-24, -12, 0, 12, 24):
    for pitch in (16, 30, 42, 56, 70): p, t = math.radians(pitch), math.radians(turn); seen |= n@np.array((math.sin(t)*math.cos(p), -math.cos(t)*math.cos(p), math.sin(p))) > 0
paint = ((kind & 15) == 13) & (shade[:, 2] > .90) & ~(np.isin(own, [i for i, v in enumerate(names) if v.startswith(('boat', 'painted'))]) & (np.abs(shade[:, 2, None]-(.985, .955, .925)).min(1) < .0008)); shade[paint, 2] *= .86                                            # the highest numbers are for the painted planks of the boats and for painted timber
was = len(tri); tri, kind, shade, own, n = tri[seen], kind[seen], shade[seen], own[seen], n[seen]; S = np.repeat(shade[:, None], 3, 1); N = np.repeat(n[:, None], 3, 1)
k = np.nonzero((kind & 15) == LEAF)[0]; grass = np.isin(own[k], [i for i, v in enumerate(names) if v == 'grass']); tip = np.clip(shade[k, 1], 0, 1); firs = shade[k, 2] < .2; s = np.column_stack([tip*np.where(grass, 0, np.where(firs, .8, .72))]*2+[tip]); S[k, :, 1] = np.where((shade[k, 2] > .66)[:, None], tip[:, None], s); m = np.where(grass[:, None], n[k]*.35+(0, 0, 1.), n[k]*.8+(0, 0, .45)); N[k] = (m/np.linalg.norm(m, axis=1)[:, None])[:, None]
started = time.time(); turf, (sea, bed) = ground() if LAND else [np.zeros((0, 3, 3))]*3, water(); print('ground and water', round(time.time()-started, 1), 's'); more = [(turf, TURF), (bed, QUAY), (sea, WATER)]; P = np.concatenate([tri]+[v[0] for v, _ in more]); N = np.concatenate([N]+[v[1] for v, _ in more]); S = np.concatenate([S]+[v[2] for v, _ in more]); K = np.concatenate([kind]+[np.full(len(v[0]), c, np.uint8) for v, c in more])
r = np.empty(len(P)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); r['p'] = P.reshape(-1, 3); r['n'][:, :3] = np.round(N.reshape(-1, 3)*127); r['n'][:, 3] = np.repeat(K, 3).view('i1'); r['s'][:, :3] = np.round(np.clip(S.reshape(-1, 3), 0, 1)*255); r['s'][:, 3] = 255; assert len(lights) <= 24, len(lights); body = r.tobytes()
SMOKES = (L.CHIMNEY[0]-OX, OY-L.CHIMNEY[1], L.CHIMNEY[2]) if hasattr(L, 'CHIMNEY') else (0, 0, 0)                       # a fire burns below this chimney
with open(f'{dst}/{L.MAP}.world', 'wb') as f:
    f.write(b'F6W2'+struct.pack('<4i', len(r), len(lights), COLS*T, ROWS*T)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, -(2+(L.WATER+100)/1000), 1, 0)); [f.write(struct.pack('<4f', *q)) for q in lights]; f.write(struct.pack('<8f', 0, 0, 900, 0, *SMOKES, .01)+struct.pack('<5f', *unit(SUN), SUNPOWER, SKYPOWER)+body)
heights(), parts(); big = sorted(((int((own == i).sum()), v) for i, v in enumerate(names)), reverse=True)[:12]; print('EXPORT triangles', len(P), 'built', len(tri), 'of', was, 'turf', len(turf[0]), 'water', len(sea[0]), 'lamps', len(lights), 'MB', round(len(body)/1e6, 1), big)
