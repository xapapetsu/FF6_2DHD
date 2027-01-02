"""The land of the world map: reads the map from the game and makes mountains, plains, deserts, beaches and the bed of the sea from it.  atlas_land.py <work folder>     See atlas_build.sh"""
import json, sys, time; from atlas_kit import *; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); import mapdata
work = sys.argv[1]; R = np.random.default_rng(11); t0 = time.time(); say = lambda *a: print(*a, round(time.time()-t0, 1), 's', flush=True)
m = mapdata.Map('Map_10010'); grid = lambda name, k: np.array(mapdata.flat(json.loads(m.files[name].decode('utf-8-sig')))[k]).reshape(TILES, TILES); tiles, attr, walk = grid('tilemap.json', 'BottomLayer'), grid('attribute.json', 'BottomAttribute'), grid('transportation.json', 'Transportation01') == 0
w, h_, _, px = m.sheet; sheet = np.frombuffer(px, np.uint8).reshape(h_, w, 4).reshape(h_//T, T, w//T, T, 4).swapaxes(1, 2).reshape(-1, T, T, 4); pic = sheet[tiles-1].swapaxes(1, 2).reshape(SIZE, SIZE, 4); up = lambda a: np.kron(a, np.ones((T, T), a.dtype)); r_, g, b, a_ = [pic[..., i].astype(np.int16) for i in range(4)]; say('map read')

# ---- what lies where, from the colours of the drawn map and from what the game says about each tile
A, X, Y = up(attr.astype(np.uint8)), *np.meshgrid(np.arange(SIZE, dtype=np.float32)+.5, np.arange(SIZE, dtype=np.float32)+.5); sea = blur((a_ < 128) | (A == 18), 1.6) > .5; feet = np.zeros((SIZE, SIZE), np.uint8)
for r, c in np.argwhere(walk & (attr != 18)):                                                                            # somebody can walk on many tiles of the shore that are mostly water: there the beach reaches as far as their feet
    [cv2.line(feet, (int(c*T+8), int(r*T+13)), (int((c+i)*T+8), int((r+j)*T+13)), 255, 11, cv2.LINE_AA) for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 1)) if 0 <= c+i < TILES and r+j < TILES and walk[r+j, c+i] and attr[r+j, c+i] != 18]
feet = blur(feet/255, 3.2); sea &= feet < .5; plain = blur((g > 205) & (r_ > 100) & (b > 100) & (r_ < 200), 9); sand = blur((r_ > 225) & (b < 200) & (g > 180) & (A == 15), 3.5); block = np.isin(A, (19, 20, 11, 21, 22)); M = blur((r_ > g*.93) & block & ~sea, 4) > .46; free = up(walk.astype(np.uint8)) > 0
for c, r, _ in MOUTHS: M[(abs(X-mid_x(c)) < 24) & (Y < foot_y(r)) & (Y > foot_y(r)-26)] = True; M[(abs(X-mid_x(c)) < 9) & (Y >= foot_y(r)) & (Y < foot_y(r)+20)] = False; M[(abs(X-mid_x(c)) < 17) & (Y >= foot_y(r)+2) & (Y < foot_y(r)+14)] = False
M &= ~(free & ~block); inside = away(~M); shore = away(sea); deep = away(~sea, 256); snowy = blur((r_ > 200) & (g > 235) & (b > 190) & block, 7); say('masks')
x2, y2 = np.meshgrid(np.arange(N, dtype=np.float32)*F, np.arange(N, dtype=np.float32)*F); thin = lambda a: a[::F, ::F]; d2 = thin(inside)

# ---- mountains: a peak every few tiles, higher towards the middle of the range, the snowy ones where the game draws snow
G = 46; pk = []; look = lambda a, x, y: a[int(y) % SIZE, int(x) % SIZE]
for j in range(SIZE//G):
    for i in range(SIZE//G):
        x, y = (i+.5+R.uniform(-.38, .38))*G, (j+.5+R.uniform(-.38, .38))*G; d = float(look(inside, x, y)); tall, slope, turn = R.uniform(-4, 16), R.uniform(.92, 1.25), R.uniform(0, 6.28, 3)
        if d > 9: pk.append((x, y, 20+.92*min(d, 96)+.25*max(d-96, 0)+tall, slope, turn))
n, _, box, mid = cv2.connectedComponentsWithStats((snowy > .10).astype(np.uint8)); pk += [(x, y-4, 62+.92*min(float(look(inside, x, y)), 100), 1.12, R.uniform(0, 6.28, 3)) for (x, y), s in zip(mid[1:], box[1:]) if s[4] > 30 and look(inside, x, y) > 14]; h = .34*np.minimum(d2, 60)
wx, wy = x2+14*(fbm(x2, y2, .03, .03, 1)-.5), y2+14*(fbm(x2, y2, .03, .03, 2)-.5)
for x, y, top, slope, ph in pk:
    i0, i1, j0, j1 = [int(np.clip(v, 0, N)) for v in ((x-130)/F, (x+130)/F, (y-130)/F, (y+130)/F)]; s = np.s_[j0:j1, i0:i1]; dx, dy = wx[s]-x, wy[s]-y; r = np.hypot(dx, dy*1.12); a = np.arctan2(dy, dx); h[s] = np.maximum(h[s], min(top, 162)-slope*r*(1+.16*np.sin(3*a+ph[0])+.13*np.sin(5*a+ph[1])+.08*np.sin(9*a+ph[2])))
h = (np.maximum(h+13*(ridged(x2, y2, .021, .021, 5)-.45)*smooth(d2/26), 0)*smooth(d2/3)).astype(np.float32); say('peaks', len(pk))
def rain(h, drops, steps, seed):                                                                                         # rain runs down and takes the rock with it
    R = np.random.default_rng(seed); cand = np.argwhere(h > 12); q = cand[R.integers(0, len(cand), drops)]+R.random((drops, 2)); v = np.zeros((drops, 2)); load = np.zeros(drops)
    for _ in range(steps):
        i, j = np.clip(q[:, 0].astype(int), 1, N-2), np.clip(q[:, 1].astype(int), 1, N-2); gr = np.stack([h[i+1, j]-h[i-1, j], h[i, j+1]-h[i, j-1]], 1)*.5; v = v*.55-gr; q = np.clip(q+v/(np.linalg.norm(v, axis=1)[:, None]+1e-6), 1, N-2); cap = np.linalg.norm(gr, axis=1)*.9
        take = np.where(load < cap, np.minimum((cap-load)*.14, .22), (cap-load)*.25); load += take; h += cv2.GaussianBlur(np.bincount(i*N+j, -take, N*N).reshape(N, N).astype(np.float32), (0, 0), .8)
    return np.maximum(h, 0)
for k in range(5): h = rain(h, int(M.sum()*.0265), 34, k)
say('rain'); h = np.minimum(h, 1.9*d2+3*ridged(x2, y2, .09, .09, 8, 2)*smooth(d2/8)); rib = ridged(x2, y2, .055, .040, 11, 3, wx=.5*fbm(x2, y2, .04, .04, 12)); h += (11*(rib-.52)+4.5*(ridged(x2, y2, .16, .13, 13, 2)-.5))*smooth(d2/14)*smooth(h/16); q = h/8.5+.9*fbm(x2, y2, .03, .03, 14); h += 3.0*(smooth((q % 1)*1.5)-(q % 1))*smooth(d2/10)*smooth(h/12); h = np.maximum(h, 0)
bank = 1.25*np.minimum(d2, 11)+6*(ridged(x2, y2, .060, .052, 17, 3)-.5)*smooth(d2/6)+2.5*(ridged(x2, y2, .17, .15, 18, 2)-.5)*smooth(d2/4); h = np.maximum(h, np.maximum(bank, 0)*smooth(d2/3))      # a ridge of a single tile closes the way as well: a bank of rock that reaches to the hip
for c, r, _ in MOUTHS: w = smooth((21-abs(x2-mid_x(c)))/7)*(y2 < foot_y(r))*(y2 > foot_y(r)-28); h = np.maximum(h, w*(29+5*fbm(x2, y2, .1, .1, 9)-.12*abs(x2-mid_x(c))+.25*(foot_y(r)-y2))*smooth((foot_y(r)-y2+1)/3.5))
# ---- nothing may stand between the camera and a place where somebody can walk: behind such a place the rock climbs no faster than the line of sight
lim = np.empty(h.shape, np.float32); cur = np.full(N, 150., np.float32); w2 = thin(free)
for j in range(-64, N):
    cur = np.where(w2[j], 5, np.minimum(cur+SLOPE*F, 999))
    for _ in range(2): cur = np.minimum(cur, np.minimum(np.roll(cur, 1), np.roll(cur, -1))+2.6*F)
    lim[j] = cur
lim = cv2.GaussianBlur(cv2.erode(lim, np.ones((1, 9))), (0, 0), 2.5); cut = h > lim; h = np.maximum(np.minimum(h, lim+5*(ridged(x2, y2, .05, .05, 4, 3)-.6)*smooth(h/10)), 0); say('line of sight')
tile = h.reshape(TILES, 8, TILES, 8).max((1, 3)); alone = np.isin(attr, (19, 20)) & ~walk & (tile < 8.5) & (cv2.dilate(walk.astype(np.uint8), np.ones((3, 3))) > 0) & (thin(sea).reshape(TILES, 8, TILES, 8).mean((1, 3)) < .3)
for r, c in np.argwhere(alone): s = np.s_[r*8:r*8+8, c*8:c*8+8]; h[s] = np.maximum(h[s], (11.5+3*(fbm(x2[s], y2[s], .2, .2, 19, 2)-.5))*(1-((x2[s]-c*T-7)**2+(y2[s]-r*T-8)**2)/8.6**2))      # what is left: single tiles of rock get a boulder

# ---- the land, its beaches, the bed of the sea, the dunes
m2, s2, w2 = thin(blur(M, 3)), thin(sand), thin(sea); off = thin(deep); roll = 3.4*fbm(x2, y2, .014, .014, 21)+1.1*fbm(x2, y2, .06, .06, 22); dune = s2*(5.5*ridged(x2, y2, .011, .030, 31, 2, wx=.35*fbm(x2, y2, .02, .02, 3), wy=x2*.008)); calm = np.ones(h.shape, np.float32); level = np.zeros(h.shape, np.float32)
for c, r, wide, slope in PADS: f = smooth((np.hypot(x2-c*T, y2-r*T)-wide)/slope); calm *= f; level += (1-f)*float(at(roll*.6+1.2, c*T, r*T))
ds = thin(shore)+5*(fbm(x2, y2, .07, .07, 41)-.5)*smooth(thin(shore)/4); beach = 9+24*smooth((fbm(x2, y2, .012, .012, 43, 2)-.48)*4); land = ((roll*(1-.6*s2)+dune)*calm+level*(1-calm))*smooth(ds/40)
z = land+h; z = np.where(w2, WATER-1.2-np.minimum(off*.24+np.maximum(off-9, 0)*.75+2*fbm(x2, y2, .05, .05, 55)*smooth(1.6-off/60), 60), (WATER-1.2)+(z-WATER+1.2)*smooth((ds+1)/beach)).astype(np.float32); z = np.maximum(z, np.where(thin(feet) > .1, WATER-1.2+2.3*smooth(thin(feet)*1.25), -99)).astype(np.float32); rock = np.clip(np.maximum(smooth((h-2)/7)*.9+.25*m2, .96*smooth((m2-.3)/.35)), 0, 1); st = np.stack([np.clip(thin(plain), 0, 1), np.clip(s2, 0, 1), rock], 2).astype(np.float32); say('heights', round(float(z.min()), 1), round(float(z.max()), 1))

# ---- triangles: pieces of 16 by 16 units, each only as fine as it has to be, and its edges as fine as those of its neighbours
def pattern(size, edge):                                                                                                 # size 1, 2, 4, 8: how many points one square spans; edge: the same for the north, east, south and west edge
    out = []; side = lambda a, b: 0 if a[0] == b[0] == 0 else 2 if a[0] == b[0] == 8 else 3 if a[1] == b[1] == 0 else 1 if a[1] == b[1] == 8 else None
    def tri(a, b, c):
        for p, q, o in ((a, b, c), (b, c, a), (c, a, b)):
            e = side(p, q)
            if e is not None and edge[e] < size: n = size//edge[e]; w = [(p[0]+(q[0]-p[0])*i//n, p[1]+(q[1]-p[1])*i//n) for i in range(n+1)]; out.extend([(u, v, o) for u, v in zip(w, w[1:])]); return
        out.append((a, b, c))
    if size == 8:
        if min(edge) >= 8: return [((0, 0), (8, 0), (8, 8)), ((0, 0), (8, 8), (0, 8))]
        for a, b in (((0, 8), (0, 0)), ((8, 8), (0, 8)), ((8, 0), (8, 8)), ((0, 0), (8, 0))): tri(a, b, (4, 4))
        return out
    for i in range(0, 8, size):
        for j in range(0, 8, size):
            a, b, c, d = (i, j), (i+size, j), (i+size, j+size), (i, j+size); other = (i == 0 and j+size == 8) or (i+size == 8 and j == 0)                # every corner of the piece belongs to two triangles
            for t in (((a, b, d), (b, c, d)) if other else ((a, b, c), (a, c, d))): tri(*t)
    return out
bx, by = np.meshgrid(np.arange(-BEYOND[0], TILES+BEYOND[2]), np.arange(-BEYOND[1], TILES+BEYOND[3]))
def level_of(fields, limits):                                                                                            # the coarsest squares that still show a piece as it is
    size = np.ones((TILES, TILES), int); big = [np.pad(f, ((0, 1), (0, 1)), 'wrap') for f in fields]
    for s in (2, 4, 8):
        bad = np.zeros((TILES, TILES), bool)
        for f, lim in zip(big, limits): rough = cv2.resize(f[::s, ::s], None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST); n = (N//s)+1; u = np.arange(N)/s; i = u.astype(int); a = (u-i)[None].astype(np.float32); c = f[::s, ::s]; c = c[:, i]*(1-a)+c[:, i+1]*a; c = c[i]*(1-a.T)+c[i+1]*a.T; bad |= (abs(c-f[:-1, :-1]).reshape(TILES, 8, TILES, 8).max((1, 3)) > lim)
        size = np.where((size == s//2) & ~bad, s, size)
    return size
def emit(mesh, z, shade, size, want, kind, keep=None, level=False):
    gy, gx = np.gradient(np.pad(z, 1, 'wrap'), F); n = np.stack([-gx, gy, np.ones_like(gx)], 2)[1:-1, 1:-1]; n /= np.linalg.norm(n, axis=2)[..., None]; n = np.broadcast_to(np.float32((0, 0, 1)), n.shape) if level else n; get = lambda a: a[by % TILES, bx % TILES]; me = get(size); ed = [np.minimum(me, get(np.roll(size, s, ax))) for s, ax in ((1, 0), (-1, 1), (-1, 0), (1, 1))]; key = me+16*ed[0]+256*ed[1]+4096*ed[2]+65536*ed[3]; ok = get(want)
    for k in np.unique(key[ok]):
        p = np.array(pattern(k & 15, [(k >> s) & 15 for s in (4, 8, 12, 16)])); c, r = bx[ok & (key == k)], by[ok & (key == k)]; row, col = (r[:, None, None]*8+p[None, ..., 0]).reshape(-1, 3), (c[:, None, None]*8+p[None, ..., 1]).reshape(-1, 3); i, j = row % N, col % N; t = np.stack([col*F, row*F, z[i, j]], 2).astype(np.float32); q = keep(t) if keep else slice(None); mesh.add(t[q], n[i, j][q], shade[i, j][q], kind)
def dry(t):                                                                                                              # without the doors of the caves
    c = t.mean(1); ok = np.ones(len(t), bool)
    for a, r, _ in MOUTHS: near = np.nonzero((abs(c[:, 0]-mid_x(a)) < 7) & (c[:, 1] > foot_y(r)-9) & (c[:, 1] < foot_y(r)+2))[0]; b0 = float(at(land, mid_x(a), foot_y(r)+4)); ok[near] = ~((t[near, :, 2].max(1) > 1.5+b0) & (t[near, :, 2].min(1) < 16.5+b0))
    return ok
stone, under = [q.reshape(TILES, 8, TILES, 8).any((1, 3)) for q in (thin(M), w2)]; lonely = cv2.distanceTransform((~walk).astype(np.uint8), cv2.DIST_L2, 5) > 9; size = level_of([z, st[..., 0], st[..., 1], st[..., 2]], [np.where(stone, np.where(lonely, 1.5, .8), np.where(under, .6, .26)), .15, .15, .2]); say('pieces', {int(k): int((size == k).sum()) for k in (1, 2, 4, 8)})
L = Mesh(); emit(L, z, st, size, np.ones(size.shape, bool), EARTH, dry); say('land', len(L), 'triangles')
W = Mesh(); dist = np.clip(off/48, 0, 1).astype(np.float32); wet = cv2.dilate(w2.astype(np.uint8), np.ones((3, 3))).reshape(TILES, 8, TILES, 8).any((1, 3)); emit(W, np.full(z.shape, WATER, np.float32), np.stack([dist, np.ones_like(dist), np.ones_like(dist)], 2), level_of([dist], [.07]), wet, SEA, level=True); say('sea', len(W), 'triangles')
np.save(work+'/part_land.npy', L.all()); np.save(work+'/part_sea.npy', W.all()); np.savez(work+'/land.npz', z=z, h=h.astype(np.float32), land=land.astype(np.float32), rock=rock, sand=s2, ds=ds.astype(np.float32), cut=cut, M=thin(M), sea=w2, attr=attr, walk=walk, tiles=tiles, calm=calm); say('written')
