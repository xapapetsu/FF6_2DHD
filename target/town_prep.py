"""Narshe town (Map_20010): where the street, the snow and the crags are, where people walk, and what the original already hides behind roofs.  town_prep.py <maps folder> <work folder>"""
import cv2, glob, importlib, json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); import mapdata
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); PLACE = os.environ.get('PLACE', 'town'); L = importlib.import_module(PLACE+'_levels'); PAD = getattr(L, 'MARGIN', 100); m = mapdata.Map(L.MAP); W, H = m.w, m.h
def pic(names): return np.array([np.frombuffer(bytes(r), np.uint8).reshape(-1, 4) for r in m.draw(names)])[..., [2, 1, 0]].astype(np.float32)
low = pic(['BottomLayer', 'GroundLayer'])
if L.SIZE: low[:, L.SIZE[0]:] = low[:, L.SIZE[0]-1:L.SIZE[0]]; low[L.SIZE[1]:] = low[L.SIZE[1]-1:L.SIZE[1]]                                                      # beyond the edge of the drawing everything goes on as it is there
low = cv2.GaussianBlur(low, (0, 0), 1.6); b, g, r = [low[..., k] for k in range(3)]
snow = L.cover_like(b, g, r) if hasattr(L, 'cover_like') else b > 128; crag = ~snow & (b-r < 14) & (r-b < 7);                                    # timber is brown, so a house front is not a crag
street = ~snow & ~crag
if getattr(L, 'WILD', False): crag, street = ~snow, snow & False                                                                                            # out in the wild whatever is not snow is rock
def tidy(q, least):
    q = (cv2.GaussianBlur(q.astype(np.float32), (0, 0), 2.2) > .5).astype(np.uint8)
    for v in (1, 0):
        n, lab, st, _ = cv2.connectedComponentsWithStats((q == v).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if st[i, 4] < least: q[lab == i] = 1-v
    return q
snow, crag = tidy(snow, 260), tidy(crag, 500); street = cv2.morphologyEx(((snow == 0) & (crag == 0)).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))      # thin strips are only the edge between rock and snow
if not L.PAVED: street[:] = 0
col = np.array(L.collision(m) if hasattr(L, 'collision') else m.col['GroundCollision']).reshape(H, W); walk = sorted((x, y) for y in range(H) for x in range(W) if col[y, x] != 1); filled = lambda n: n in m.layers and np.array([[bool(g_) and (not L.COVERS or np.mean([v for q in m.tile_rows(g_) for v in q[3::4]])/255 > L.COVERS) for g_ in q] for q in np.array(m.layers[n]).reshape(H, W).tolist()]); over = filled('UpperLayer') | np.array(filled('CeilLayer')) | np.zeros((H, W), bool)
if hasattr(L, 'prepare'): L.prepare(walk)                                                                                                  # these heights are worked out from the ways
hidden = [(x, y) for x, y in walk if over[y, x] or over[max(y-1, 0), x]]                                                                   # the original draws a roof over these, so nobody expects to see a person there
W_ = set(walk); tiles = np.zeros((H*16, W*16), np.uint8); path = np.ones_like(tiles)
for x, y in walk:
    tiles[y*16:y*16+16, x*16:x*16+16] = 1
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        if (x+dx, y+dy) in W_: cv2.line(path, (x*16+8, y*16+8), ((x+dx)*16+8, (y+dy)*16+8), 0, 1)
seen = tiles.copy()
for x, y in hidden: seen[y*16:y*16+16, x*16:x*16+16] = 0
crag[tiles == 1] = 0; p = lambda q, mode='edge': np.pad(q, PAD, mode=mode); snow, crag, street, tiles, seen, path = map(p, (snow, crag, street, tiles, seen, path))
north = np.full(seen.shape, 400, np.float32)
for y in range(1, seen.shape[0]): north[y] = np.where(seen[y] == 1, 0, np.minimum(north[y-1]+1, 400))
dt = lambda q: cv2.distanceTransform(q.astype(np.uint8), cv2.DIST_L2, 5); np.savez_compressed(out+'/masks.npz', snow=snow, crag=crag, street=street, way=dt(path), off=dt(1-tiles), instreet=dt(street), outstreet=dt(1-street), incrag=dt(crag), north=north, pad=PAD)
json.dump({'walk': walk, 'hidden': hidden, 'fence': [(x, y) for x, y in walk if col[y, x] == 4]}, open(out+'/walk.json', 'w'))
v = np.zeros(snow.shape+(3,), np.uint8); v[street == 1] = (120, 70, 50); v[snow == 1] = (230, 210, 190); v[crag == 1] = (50, 70, 50); v[tiles == 1] = v[tiles == 1]//2+np.array([0, 90, 0], np.uint8); v[(tiles == 1) & (seen == 0)] = (60, 60, 220); cv2.imwrite(out+'/masks.png', v[PAD:-PAD, PAD:-PAD])
S = {k: cv2.imread(p, -1) for k in '12' for p in glob.glob(f'{src}/chars/{k}_*.png')[:1]}   # the game's character sheets, only for test pictures; without them the pictures show an empty town
def cut(name, k, x, y):
    im = S[k]; n, lab, st, c = cv2.connectedComponentsWithStats(cv2.dilate((im[:, :, 3] > 20).astype(np.uint8), np.ones((3, 3), np.uint8))); i = 1+np.argmin(np.hypot(c[1:, 0]-x, c[1:, 1]-y)); l, t, w, h = st[i, :4]; q = im[t:t+h, l:l+w].copy(); q[lab[t:t+h, l:l+w] != i] = 0
    while (lambda e: e[e[:, 3] > 20][:, :3].max(initial=0))(q[-3]) < 40: q = q[:-1]                                                        # the sheet keeps a black bar under the feet
    ys, xs = np.nonzero(q[:, :, 3] > 20); q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; cv2.imwrite(f'{out}/{name}.png', q); print(name, q.shape[1], q.shape[0], end='; ')
if len(S) == 2: cut('terra_up', '1', 124, 172); cut('terra_front', '1', 124, 100); cut('locke_up', '2', 52, 209); cut('locke_front', '2', 124, 171)
print('\nwalkable', len(walk), 'hidden in the original', len(hidden), 'shares snow %.2f crag %.2f street %.2f'%(snow.mean(), crag.mean(), street.mean()))

# ---- heights: the ground people walk on, the crags between, and how high a rock may be before it hides somebody
exec(f'from {PLACE}_levels import *')
col2 = np.array(m.col.get('UpperCollision', [1]*(W*H))).reshape(H, W); roof = filled('CeilLayer') | np.zeros((H, W), bool); layer = [(x, y, False) for x, y in walk]+[(x, y, True) for y in range(H) for x in range(W) if col2[y, x] != 1 and (col[y, x] != 1 or not hasattr(L, 'BUILT_BY'))]; h_, w_ = snow.shape; yy, xx = np.mgrid[0:h_, 0:w_].astype(np.float32)-PAD
dist = lambda q: cv2.distanceTransform((~q).astype(np.uint8), cv2.DIST_L2, 5) if q.any() else np.full(q.shape, 1e4, np.float32); box = lambda a, x0, y0, x1, y1: a[int(y0)+PAD:int(y1)+PAD, int(x0)+PAD:int(x1)+PAD]
area = np.zeros((LAYERS, h_, w_), bool); cap = np.full(snow.shape, 1e3, np.float32); need = np.full(snow.shape, 1e3, np.float32); info = []; shelf = {(x, y) for x, y, _ in SHELF}; over2 = set(map(tuple, hidden))
for x, y, up in layer:
    kind, z = lane(x, y, up); hid = (x, y) in over2 if not up else bool(roof[y, x] or roof[y-1, x]); info.append((x, y, int(up), str(kind), float(z(y*16)), float(z(y*16+16)), bool(hid)))
    if isinstance(kind, int) and not (up and (x, y) in shelf): box(area[kind], x*16, y*16, x*16+16, y*16+16)[:] = True
    elif not isinstance(kind, int) and not (x == 31 and kind == 'stairs'):
        for j in range(16): w_x = 6 if kind == 'stairs' else 0; long_ = broad(x, y, up); q = box(cap, x*16-w_x, y*16+j-6*long_, x*16+16+w_x, y*16+j+1+6*long_); q[:] = np.minimum(q, z(y*16+j)-(23 if long_ else 7))
    if not hid and (x, y) not in DOORS | COVERED:
        for j in range(16): q = box(need, x*16-4, y*16+j, x*16+20, y*16+j+1); q[:] = np.minimum(q, z(y*16+j))
for m_ in MOUTHS:                                                                                                                      # level ground under the timber of the mine doors and under the barrels
    u_, v_ = door_uv(m_, xx, yy); q = ((np.abs(u_) < DOOR_W/2+6) & (v_ > -12) & (v_ < 12)) | ((np.abs(u_*hand(m_)-BARREL_AT[0]) < 8) & (np.abs(v_-BARREL_AT[1]) < 8.5)); cap[q] = np.minimum(cap[q], m_[2]-.5)
for c, a, b, zt, zb in STONE_STAIRS: box(area[STREET], c*16, a*16, c*16+16, b*16+16)[:] = True
under = (cap < 900) & ~area.any(0); deck_ = np.zeros(snow.shape, bool); [box(deck_, x*16, y*16, x*16+16, y*16+16).fill(True) for x, y, u_ in layer if not isinstance(lane(x, y, u_)[0], int)]; under &= deck_
for c0, r0, c1, r1, z in LOOSE_DECKS: q = box(cap, c0*16-2, r0*16-1, c1*16+18, r1*16+17); q[:] = np.minimum(q, z-7); q = box(under, c0*16, r0*16, c1*16+16, r1*16+16); q[:] |= ~box(area.any(0), c0*16, r0*16, c1*16+16, r1*16+16)
for x0, y0, x1, y1, z in DEEP: q = box(cap, x0, y0, x1, y1); q[:] = np.minimum(q, z)
if FIELDS:
    _, field = cv2.connectedComponents((snow == 1).astype(np.uint8), connectivity=4)
    for x, y, k in FIELDS: assert field[y+PAD, x+PAD], (x, y); area[k] |= (field == field[y+PAD, x+PAD]) & ~area.any(0)
for x0, y0, x1, y1, k in FORCE:
    for i in range(LAYERS): box(area[i], x0, y0, x1, y1)[:] = i == k
    box(under, x0, y0, x1, y1)[:] = False
one = lambda f: np.array([f(v) for v in range(-PAD, h_-PAD)], np.float32)[:, None]
zs = np.stack(level_heights(xx, yy, one, snow.shape)).astype(np.float32); d = np.stack([dist(area[k]) for k in range(LAYERS)])+np.array(SOFTNESS, np.float32)[:, None, None]; pick = np.argmin(d, 0); anyarea = area.any(0)
from snow_ways import octaves
X64, Y64 = xx.astype(np.float64), yy.astype(np.float64); fbm = lambda k, s, n=3: octaves(X64*k, Y64*k, s, n)
# where two levels touch, the original only has square corners: make them round and uneven, but never closer to anybody than half a person
mine = {}; [mine.setdefault(q, set()).add((x, y)) for x, y, u_ in layer for q in [lane(x, y, u_)[0]] if isinstance(q, int)]; middle = np.full(d.shape, 1e4, np.float32); fixed = under.copy()
for k, s_ in mine.items():
    q = np.ones(snow.shape, np.uint8); [cv2.line(q, (x*16+8+PAD, y*16+8+PAD), ((x+a)*16+8+PAD, (y+b)*16+8+PAD), 0, 1) for x, y in s_ for a, b in ((0, 0), (1, 0), (0, 1)) if (x+a, y+b) in s_]; middle[k] = dist(q == 0)
for x0, x1, y, a_, b_ in WALLS: box(fixed, x0-12, y-14, x1+12, y+12)[:] = True
for x0, x1, y0, y1, a_, b_ in STEPS: box(fixed, x0-6, y0-6, x1+6, y1+6)[:] = True
for x0, y0, x1, y1, z in FOOT: box(fixed, x0-4, y0-4, x1+4, y1+4)[:] = True
uneven = np.clip((fbm(.09, 95)-.3)/.4, 0, 1)
for k in ORDER:
    M = pick == k; other = np.argmin(np.where((np.arange(LAYERS) == k)[:, None, None], 1e9, d), 0); zo = np.take_along_axis(zs, other[None], 0)[0]; keep = cv2.GaussianBlur((dist(~M)-dist(M)).astype(np.float32), (0, 0), 3.5) > .8+3*uneven; now = np.take_along_axis(middle, pick[None], 0)[0]; here = np.take_along_axis(zs, pick[None], 0)[0]
    pick = np.where(M & ~keep & (zs[k]-zo > 6) & (middle[k] > 5.2) & ~fixed, other, np.where(~M & keep & (zs[k]-here > 6) & (now > 8.6) & ~fixed, k, pick))
zg = np.take_along_axis(zs, pick[None], 0)[0]
for x0, y0, x1, y1 in CRAG: box(crag, x0, y0, x1, y1)[:] = 1
WILD_ = getattr(L, 'WILD', False); FOLLOWS = getattr(L, 'ROCKY', True) in (False, 'both')                                                     # the rock follows the slope of the mountain; 'both': and it is also where the original draws it
if WILD_:                                                                                                                                  # too steep for snow to stay means bare rock; elsewhere snow has drifted up against the foot of the rocks, here more and there less
    zs[0], wall_, maze, edge_ = L.snow_ways.terraces(zs[0], tiles == 1, L.TERRACES, fbm, xx, yy); zs[1:] = zs[0]; zg = zs[0].copy(); gy_, gx_ = np.gradient(cv2.GaussianBlur(zs[0], (0, 0), 1.5)); steep = cv2.dilate((np.hypot(gx_, gy_) > getattr(L, 'SLIDES', .85)).astype(np.uint8), np.ones((7, 7), np.uint8)); crag[:] *= bool(getattr(L, 'ROCKY', True)); crag = tidy(crag, 1500) if getattr(L, 'ROCKY', True) == 'both' else crag; crag[(steep == 1) & (tiles == 0) & (dist(tiles == 1) < (130 if getattr(L, 'ROCKY', True) is True else 9e9))] = 1
    wide_ = L.wider(tiles == 1) if hasattr(L, 'wider') else tiles < 0; crag[wide_] = 0
    deep_ = dist(crag == 0); crag[(deep_ < 1+9.5*np.clip((fbm(.045, 170)-.36)/.3, 0, 1)) & (deep_ < 12) & (steep == 0)] = 0; crag[maze] = (wall_ | (steep == 1) & (tiles == 0))[maze]
    off_ = dist(tiles == 1); brim = np.clip((fbm(.05, 180)-.50)/.10, 0, 1)*np.clip((off_-3.5)/3, 0, 1)*np.clip((30-off_)/8, 0, 1)*FOLLOWS*~wide_; crag[brim > .3] = 1                                                       # boulders along the brim of the abyss
    for x0, y0, x1, y1 in [*L.CLEARED, *((a-24, b-24, c+24, d+28) for a, b, c, d, _ in getattr(L, 'town', list)())]: box(crag, x0, y0, x1, y1)[:] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(crag, connectivity=8); crag[(st[:, 4] < 110)[lab] & (crag == 1)] = 0; n, lab, st, _ = cv2.connectedComponentsWithStats(1-crag, connectivity=4); crag[(st[:, 4] < 40)[lab] & (crag == 0) & (tiles == 0)] = 1                  # neither crumbs nor pin holes
rock = ((crag == 1) & ~anyarea) | under
for x0, y0, x1, y1, z in FOOT: box(rock, x0-1, y0-1, x1+1, y1+1)[:] = False                                                             # a house stands on level ground
for x0, y0, x1, y1, z in FOOT:
    if z < 1 or z in GROUND_LEVELS: box(zg, x0-1, y0-1, x1+1, y1+1)[:] = z
n, lab, st, _ = cv2.connectedComponentsWithStats((~rock).astype(np.uint8), connectivity=4); has = np.zeros(n, bool); has[np.unique(lab[anyarea])] = True; land = has[lab] & ~rock; patch = ~rock & ~land
G_ = land.astype(np.float32); blur = lambda s: (cv2.GaussianBlur(zg*G_, (0, 0), s), cv2.GaussianBlur(G_, (0, 0), s)); a1, b1 = blur(13); a2, b2 = blur(60); mix = (a1+a2*.02+30*1e-5)/(b1+b2*.02+1e-5); dl = dist(land); dr = np.stack([dist(land & (pick == k)) for k in range(LAYERS)])
T = mix+np.minimum(60, .62*dl)*(.25+1.25*fbm(.016, 70))+7*(fbm(.05, 74)-.5); lift = 11*np.floor((T+5*(fbm(.03, 77)-.5))/11)+3.5*fbm(.06, 78); T = np.where(dl > 5, .85*lift+.15*T, T)
lump = fbm(.022, 70); courses = sum(((dl > 1.5+4.2*k) & ((k == 0) | (lump > .24+.085*k))).astype(np.float32) for k in range(5)); T = np.maximum(T, mix+12.5*courses+10*(fbm(.03, 80, 2)-.5))                      # broken courses that start right at the edge, as at the south gate
if WILD_ and FOLLOWS:                                                                                                 # a crag over an abyss: the rock follows the slope and breaks off in ledges, some of them with a bench in front
    near_ = np.clip(dl/7, 0, 1); h_1 = zg+16*(fbm(.017, 71)-.5)*near_; ledge = 17*np.floor(h_1/17+.9*(fbm(.012, 72)-.5)+.45*(fbm(.05, 73)-.5))+9; T = (h_1+(ledge-h_1)*(.35+.6*np.clip((lump-.3)/.3, 0, 1))*near_+7*(fbm(.05, 74)-.5)*near_+3.5*(fbm(.11, 75)-.45)+brim*(5+22*fbm(.045, 181))).astype(np.float32)
for k in range(LAYERS): T = np.maximum(T, zs[k]-1.5-.8*np.maximum(dr[k]-3, 0))
for k in range(LAYERS): T = np.minimum(T, zs[k]+15+6*(lump-.5)+4.5*np.maximum(dr[k]-4, 0))
if WILD_: T = np.where(maze, edge_, T)
for x0, y0, x1, y1, z in FOOT: q = box(need, x0-14, y1+3, x1+14, y1+6); q[:] = np.minimum(q, z+5)                                             # the front of a house stays in view
for x0, y0, x1, y1, z in SHOWN: q = box(need, x0, y0, x1, y1); q[:] = np.minimum(q, z)                          # a whole bridge stays in view
room = need.copy(); step = np.float32(.74)                                                          # .90 would just not hide anybody; a little lower shows more of the way
for y in range(1, h_): room[y] = np.minimum(room[y], room[y-1]+step)
T = np.minimum(np.minimum(T, room-2.5), cap); shelves = [(h['x0']-6, h['yb']-6, h['x1']+6, h['yf']+8, h['ledge']) for h in HOUSES if 'ledge' in h]                                # what a house on posts stands on
for x0, y0, x1, y1, z in shelves: u_ = np.hypot(np.maximum(np.maximum(x0-xx, xx-x1), 0), np.maximum(np.maximum(y0-yy, (yy-y1)*.4), 0)); T = np.minimum(T, z+4+u_*(.35+1.5*fbm(.02, 150))+9*(fbm(.06, 153)-.4))
for i in range(1, n):                                                                                                                     # snow fields nobody can reach lie on ledges
    q = lab == i
    if has[i] or st[i, 4] < 60 or WILD_: continue                                                                                          # (in the wild they follow the slope of the mountain)
    ring = cv2.dilate(q.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & rock; zg[q] = min(np.percentile(T[ring], 35), np.percentile((room-3)[q], 5)) if ring.any() else 40
if WILD_:                                                                                                                                  # a ledge must not hang over the land beside it like a sheet: what is too steep there is rock as well
    q = np.where(rock, -999, zg).astype(np.float32); top_ = cv2.dilate(q, np.ones((9, 9), np.uint8)); bot_ = cv2.erode(np.where(rock, 999, zg).astype(np.float32), np.ones((9, 9), np.uint8)); bad = cv2.morphologyEx(((top_-bot_ > 13) & ~rock & (dist((tiles == 1) | wide_) > 3)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool) & (tiles == 0) & ~wide_; T = np.where(bad & ~rock, np.minimum(np.minimum(np.maximum(top_, zg)+1.5+4*(fbm(.08, 199)-.4), room-2.5), cap), T); rock |= bad; land &= ~bad; patch &= ~bad; print('hanging snow turned to rock', int(bad.sum()))
for x0, y0, x1, y1, z in shelves: box(zg, x0+4, y0+4, x1-4, y1-4)[:] = z
pocket, free = np.zeros(snow.shape, bool), anyarea.copy(); [box(free, x*16, y*16, x*16+16, y*16+16).fill(False) for x, y in INSIDE]; [box(pocket, *q).fill(True) for q in PICTURE]; pocket &= ~free; dl2 = dist(land & ~pocket)
wob = 26*(fbm(.02, 120)-.5)+9*(fbm(.07, 123)-.5)                                                                                         # mountains come last and leave everything outside them as it is
for cx, y0, z0, left_, right_, back, high, slow, ledges, over in MOUNTAIN:                                                                                   # a steep face first, then shoulders that fall back, in courses like all other crags
    u_ = np.where(xx < cx, (cx-xx)/left_, (xx-cx)/right_)+wob/140; v_ = np.maximum((y0-yy)/back, 0); side = np.clip((cx-40-xx)/45, 0, 1)*(ledges > 0); front = y0+32*side; climb = 1-side*(1-np.clip((front-yy)/max(ledges, 1), .5, 1)); massif = np.clip(1.25*(1-np.maximum(u_, 0)**2.2-.5*v_**3), 0, 1)*(yy < front+1.2+.12*wob)*(np.clip((y0-yy)/slow, .12, 1) if slow else 1); on = (massif > .06) & ~(land & ~pocket if over else land)
    face = np.maximum((dl2 if over else dl)-1.5-3*(fbm(.08, 130)-.3), 0); rise = np.where(face < 26, face*2.6, 67.6+(face-26)*1.05)+22*(fbm(.03, 133)-.5); q = np.minimum(rise, (high*(.62+.38*massif)+44*(fbm(.018, 136)-.5))*climb); q = z0+.8*12.5*np.floor(q/12.5+.35*(lump-.5))+.2*q
    T = np.where(on, np.minimum(np.minimum(T+(np.maximum(q, T)-T)*np.clip(massif*2.2, 0, 1), room-2.5), cap), T); rock |= on; patch &= ~on
rock |= pocket; land &= ~pocket; patch &= ~pocket; dl = dist(land)
for m_ in MOUTHS:                                                                                                                      # rock that carries the mine: straight up behind the timber, then blending into the crag
    u_, v_ = door_uv(m_, xx, yy); u_ = u_*hand(m_); near_ = np.clip(1.6-np.hypot(np.maximum(np.abs(u_-4)-20, 0)/13, np.maximum(-v_-34, 0)/18), 0, 1)*(v_ < 6); up_ = np.maximum((dl-1)*2.7, np.where(np.abs(u_) < DOOR_W/2+7, (-v_-9.5)*14, 0)); lid = m_[2]+DOOR_H+15+16*(fbm(.05, 140)-.5)+.35*np.maximum(-v_-20, 0); lid = np.maximum(lid, np.minimum(lid+np.minimum(2.6*np.maximum(-v_-13, 0), 42), room-2.5)); q = np.minimum(m_[2]+up_, lid); on = (near_ > 0) & rock & ~land
    T = np.where(on, np.minimum(np.minimum(T+(np.maximum(q, T)-T)*near_, np.where(v_ < -10, 999, room-2.5)), cap), T)
_, nl = cv2.distanceTransformWithLabels(rock.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); of = np.zeros(nl.max()+1, np.float32); of[nl[~rock]] = zg[~rock]; zg = of[nl]                      # below the rock the ground goes on as it is beside it
S_ = np.where(rock, T, zg).astype(np.float32); K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)); low = cv2.erode(S_, K(9)); lip = ~rock & (zg-cv2.erode(S_, K(4)) > 6)
for x0, x1, y0, y1, a_, b_ in STEPS: box(lip, x0-3, y0-3, x1+3, y1+3)[:] = False
for x0, x1, y, a_, b_ in WALLS: box(lip, x0-7, y-9, x1+7, y+9)[:] = False
for x0, y0, x1, y1, z in FOOT: box(lip, x0+2, y0+2, x1-2, y1-2)[:] = False
edge = lip & (zg-cv2.erode(np.where(~rock | under, S_, 999), K(4)) > 6)                                                              # a bare wall between two levels
way2 = np.ones(snow.shape, np.uint8); sets = [{(x, y) for x, y, u_ in layer if u_ == q and (x, y) not in INSIDE} for q in (False, True)]                       # the middle of every way, on both levels
for q in (0, 1):
    for x, y in sets[q]:
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            if (x+dx, y+dy) in sets[q]: cv2.line(way2, (x*16+8+PAD, y*16+8+PAD), ((x+dx)*16+8+PAD, (y+dy)*16+8+PAD), 0, 1)
seen2 = need < 900; np.savez(out+'/fields.npz', surface=S_, ground=zg.astype(np.float32), rock=rock, low=low, lip=lip, edge=edge, room=np.minimum(room, 999), far=dist(seen2), level=pick.astype(np.uint8), patch=patch, inrock=dist(~rock), land=land, under=under, cap=np.minimum(cap, 999), allways=dist(way2 == 0), offall=dist(np.isfinite(need) & (need < 900)))
json.dump([q for q in info if q[:2] not in INSIDE], open(out+'/lanes.json', 'w')); print('heights: rock', round(float(rock.mean()), 2), 'top of the crags', round(float(T[rock].max())), 'patches', int((~has[1:]).sum()), 'edges', int(lip.sum()))
v = cv2.applyColorMap((np.clip(S_/130, 0, 1)*255).astype(np.uint8), cv2.COLORMAP_VIRIDIS); v[rock] = v[rock]*.75; v[lip] = (0, 0, 255)
for x0, y0, x1, y1, z in FOOT: cv2.rectangle(v, (int(x0)+PAD, int(y0)+PAD), (int(x1)+PAD, int(y1)+PAD), (255, 255, 255), 1)
cv2.imwrite(out+'/heights.png', v)
