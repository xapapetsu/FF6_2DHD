"""A mine of Narshe (see mine_place.py): where people walk, where the floor ends, how high the rock may be, and where it falls away into the dark.  mine_prep.py <maps folder> <work folder>"""
import cv2, glob, json, numpy as np, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); import mapdata
from mine_place import *
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); FRONT = globals().get('FRONT', 0); PAD = 100+FRONT; W, H = COLS*16, ROWS*16; m = mapdata.Map(MAP); ROW = globals().get('ROW', 0); col = np.array(m.col['GroundCollision']).reshape(m.h, m.w)[ROW:]      # ROW: the first row the game shows
if 'BELOW' in globals(): col = np.where(np.array(m.col['UpperCollision']).reshape(m.h, m.w)[ROW:] != 1, 0, col)      # a cave with two storeys
col = np.pad(col, ((0, max(ROWS-len(col), 0)), (0, 0)), constant_values=1)                                       # beyond the map there is rock
walk = sorted((x, y) for y in range(ROWS) for x in range(COL, COL+COLS) if col[y, x] != 1 and (x, y) not in SHUT); kinds = {q: lane(*q) for q in walk}; shape = (H+2*PAD, W+2*PAD); yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)-PAD
box = lambda a, x0, y0, x1, y1: a[max(int(round(y0))+PAD, 0):int(round(y1))+PAD, max(int(round(x0))+PAD, 0):int(round(x1))+PAD]
dist = lambda q: cv2.distanceTransform((~q).astype(np.uint8), cv2.DIST_L2, 5) if q.any() else np.full(q.shape, 1e4, np.float32)
def value(x, y, seed):
    xi, yi = np.floor(x), np.floor(y); f, g_ = x-xi, y-yi; u_, v_ = f*f*(3-2*f), g_*g_*(3-2*g_); q = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1
    return (q(xi, yi)*(1-u_)+q(xi+1, yi)*u_)*(1-v_)+(q(xi, yi+1)*(1-u_)+q(xi+1, yi+1)*u_)*v_
X64, Y64 = xx.astype(np.float64), yy.astype(np.float64); fbm = lambda k, s, n=3: (sum(value(X64*k*2**i, Y64*k*2**i, s+i)*.5**i for i in range(n))/sum(.5**i for i in range(n))).astype(np.float32)

# ---- the floor: every place the game lets somebody walk, the floor of the original picture beside it, and an uneven edge that never comes closer than half a person
pic = np.array([np.frombuffer(bytes(r), np.uint8).reshape(-1, 4) for r in m.draw(['BottomLayer', 'GroundLayer'])])[ROW*16:ROW*16+H, COL*16:COL*16+W, :3].astype(np.float32); pic = np.pad(pic, ((0, H-len(pic)), (0, 0), (0, 0))); soft = cv2.GaussianBlur(pic, (0, 0), 2.2); r, g, b = [soft[..., k] for k in range(3)]
blue = floor_like(r, g, b) if 'floor_like' in globals() else (b > 46) & (b-r > 16) & (g-r > 2); n, lab, st, _ = cv2.connectedComponentsWithStats(blue.astype(np.uint8), connectivity=4); tiles = np.zeros((H, W), bool)
for c, r_ in walk:
    if isinstance(kinds[c, r_][0], int): tiles[r_*16:r_*16+16, int(X(c)):int(X(c))+16] = True
floor = np.isin(lab, [i for i in np.unique(lab[tiles]) if i]) & blue; near_ = dist(tiles) < 20; floor = np.pad((floor & near_) | tiles, PAD)
for *q, k in NOOK: box(floor, *q)[:] = True
S_ = set(walk); way = np.ones(shape, np.uint8); solid_ = way.copy()                    # solid_: the same lines, but only where one walks on the ground
for c, r_ in walk:
    for a, b_ in ((0, 0), (1, 0), (0, 1)):
        o = (c+a, r_+b_)
        if o in S_ and abs(kinds[c, r_][1](Y(r_)+(16 if b_ else 8))-kinds[o][1](Y(r_)+(16 if b_ else 8))) < 6: cv2.line(way, (int(X(c))+8+PAD, r_*16+8+PAD), (int(X(o[0]))+8+PAD, o[1]*16+8+PAD), 0, 1)
        if o in S_ and isinstance(kinds[c, r_][0], int) and isinstance(kinds[o][0], int): cv2.line(solid_, (int(X(c))+8+PAD, r_*16+8+PAD), (int(X(o[0]))+8+PAD, o[1]*16+8+PAD), 0, 1)
way = cv2.distanceTransform(way, cv2.DIST_L2, 5); sd = cv2.GaussianBlur((dist(~floor)-dist(floor)).astype(np.float32), (0, 0), 4.5); land = (sd > -1.5+5*(fbm(.07, 5)-.5)) | ((cv2.distanceTransform(solid_, cv2.DIST_L2, 5) if 'EARTHY' in globals() else way) < 11.2)

# ---- stairs, bridges and the steps out are built, there is no ground
under, cap, need = np.zeros(shape, bool), np.full(shape, 999, np.float32), np.full(shape, 999, np.float32)
for c, a, b, zt, zb in STAIRS:
    for y in range(int(a), int(b)): q = box(cap, X(c)-2.5, y, X(c)+18.5, y+1); q[:] = np.minimum(q, ramp(y, a, zt, b, zb)-6.5)
    w = .8 if 'EARTHY' in globals() else 2.5; box(under, X(c)-w, a+.6, X(c)+16+w, b-.6)[:] = True
for x0, y0, x1, y1, how, za, zb in BRIDGES:
    e = 3; u = (x0, y0-e, x1, y1+e) if how == 'x' else (x0-e, y0, x1+e, y1)
    for y in range(int(u[1]), int(u[3])): q = box(cap, u[0], y, u[2], y+1); q[:] = np.minimum(q, (za if how == 'x' else ramp(y, y0, za, y1, zb))-9)
    box(under, x0, y0, x1, y1)[:] = True
for c, r_, z, *w in EXITS:
    w = w[0] if w else 0                                                    # how much wider than a tile, on both sides
    for y in range(int(Y(r_))+1, int(Y(r_))+92): q = box(cap, X(c)-3-w, y, X(c)+19+w, y+1); q[:] = np.minimum(q, z-6-.72*(y-Y(r_)))
    box(under, X(c)-3-w, Y(r_)+1, X(c)+19+w, Y(r_)+92)[:] = True
for q in OPEN: box(under, *q)[:] = True; w = box(cap, *q); w[:] = np.minimum(w, -9)
land &= ~under

# ---- which level belongs where
area = np.zeros((GROUNDS,)+shape, bool)
for (c, r_), (k, z) in kinds.items():
    if isinstance(k, int): box(area[k], X(c), Y(r_), X(c)+16, Y(r_)+16)[:] = True
[box(area[k], *q).fill(True) for *q, k in HINTS+NOOK]
one = np.vectorize(lambda k, x, y: ground(int(k), x, y), otypes=[np.float32]); gx, gy = np.arange(-PAD, W+PAD, 4), np.arange(-PAD, H+PAD, 4); zs = np.stack([cv2.resize(one(k, *np.meshgrid(gx, gy)), shape[::-1], interpolation=cv2.INTER_LINEAR) for k in range(GROUNDS)]); mend(zs, xx, yy)
d = np.stack([dist(area[k]) for k in range(GROUNDS)]); pick = np.argmin(d, 0); zg = np.take_along_axis(zs, pick[None], 0)[0]
for (c, r_), (k, z) in kinds.items():                                       # nothing may stand higher than somebody's feet in front of them
    for y in range(r_*16, r_*16+16 if (c, r_) not in HIDDEN else 0): q = box(need, X(c)-4, y, X(c)+20, y+1); q[:] = np.minimum(q, z(y))
for c, r_ in CHESTS: q = box(need, X(c)-2, Y(r_)+4, X(c)+18, Y(r_)+16); q[:] = np.minimum(q, zs[region(c, r_)][int(Y(r_))+PAD, int(X(c))+PAD]+2)
for x0, y0, x1, y1, k in SEEN: q = box(need, x0, y0, x1, y1); q[:] = np.minimum(q, box(zs[k], x0, y0, x1, y1))
room = need.copy()
for y in range(1, shape[0]): room[y] = np.minimum(room[y], room[y-1]+np.float32(.74))
seen = need < 900; far = dist(seen) if not FRONT else np.minimum(dist(seen), dist(np.roll(seen, FRONT, 0)))      # FRONT: so much farther the rock reaches towards us, because its end would be in the picture

# ---- the rock: walls in broken courses, low in front of people, falling away into the deep
deep = np.zeros(shape, np.uint8); [cv2.fillPoly(deep, [np.array([(X(a)+PAD, Y(b_)+PAD) for a, b_ in q], np.int32)], 1) for q in DEEP]; deep = cv2.GaussianBlur(deep.astype(np.float32), (0, 0), 5)+.7*(fbm(.05, 40)-.5) > .5
rock = ~land; L = land.astype(np.float32); blur = lambda s: (cv2.GaussianBlur(zg*L, (0, 0), s), cv2.GaussianBlur(L, (0, 0), s)); a1, b1 = blur(9); a2, b2 = blur(55); mix = np.where(b1+b2 > 1e-6, (a1+a2*.015)/(b1+b2*.015+1e-9), zg); dl = dist(land); dk = np.stack([dist(land & (pick == k)) for k in range(GROUNDS)])
lump, rough = fbm(.022, 70), fbm(.06, 78); step = 12.5
rise = np.minimum(3.5*np.maximum(dl-1.2-3.5*(rough-.5), 0), np.minimum(34+34*lump+.45*dl, 78)); wall = mix+np.where(rise > 0, .8*step*np.floor(rise/step+.7*(rough-.3))+.2*rise, 0)
T = wall
for k in range(GROUNDS): T = np.maximum(T, zs[k]-1.5-1.1*np.maximum(dk[k]-2, 0))
for k in range(GROUNDS): T = np.minimum(T, zs[k]+13+6*(lump-.5)+4.2*np.maximum(dk[k]-3, 0))
fall = np.full(shape, -999, np.float32); steps = 17+7*(fbm(.03, 90)-.5)
for k in range(GROUNDS): q = np.maximum(dk[k]-2.2-7*(rough-.35), 0)*8.; q = np.where(q < 6, 0, .72*steps*np.floor(q/steps+.35)+.28*q); fall = np.maximum(fall, zs[k]-1.6-q)
T = np.where(deep, np.maximum(np.minimum(fall, T), BOTTOM+26*(lump-.5)), T); T = np.minimum(np.minimum(T, room-2.5), cap)
S = np.where(rock, T, zg).astype(np.float32); K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1)); low = np.maximum(cv2.erode(S, K(9)), BOTTOM-25); lip = land & (zg-cv2.erode(S, K(4)) > 6)
_, nl = cv2.distanceTransformWithLabels(rock.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); of = np.zeros(nl.max()+1, np.float32); of[nl[~rock]] = zg[~rock]; base = cv2.GaussianBlur(of[nl], (0, 0), 7)
is_, js = np.nonzero(~rock); row = np.zeros(nl.max()+1, np.float32); row[nl[is_, js]] = is_-PAD; front = np.clip((yy-row[nl])/np.maximum(dl, 1), 0, 1)      # 1 = straight in front of the floor: there we look down on the tops, so they may be seen a little longer
for x0, y0, x1, y1, z in LIGHTER: q = np.zeros(shape, np.float32); box(q, x0, y0, x1, y1)[:] = 1; q = cv2.GaussianBlur(q, (0, 0), 6); base = base+q*np.maximum(z-base, 0)
base = base+cv2.GaussianBlur(front*np.clip(T-base-18, 0, 46)*np.clip(1.5-dl/85, 0, 1)*~deep, (0, 0), 3)
np.savez(out+'/masks.npz', pad=PAD, mid=(W//2, H//2), land=land, under=under, deep=deep)
gy, gx = np.gradient(cv2.GaussianBlur(land.astype(np.float32), (0, 0), 5)); gl = np.hypot(gx, gy)+1e-6
np.savez(out+'/fields.npz', offx=(-gx/gl).astype(np.float32), offy=(-gy/gl).astype(np.float32), surface=S, ground=np.where(land, zg, of[nl]).astype(np.float32), low=low, lip=lip, room=np.minimum(room, 999), far=far, inrock=dl, allways=way, cap=np.minimum(cap, 999), base=base-.55*np.maximum(dl-46, 0), offdeep=dist(deep), offrock=dist(rock), offunder=dist(under), edge=lip & (dist(rock) < 1.7))
json.dump([(c, r_, str(kinds[c, r_][0]), float(kinds[c, r_][1](Y(r_))), float(kinds[c, r_][1](Y(r_)+16))) for c, r_ in walk], open(out+'/lanes.json', 'w'))
for f in ('terra_up', 'terra_front', 'locke_up', 'locke_front'):            # the game's own drawings, only for test pictures on this computer
    if os.path.exists(f'{src}/narshe/{f}.png'): shutil.copy(f'{src}/narshe/{f}.png', out)
v = cv2.applyColorMap((np.clip((S+60)/210, 0, 1)*255).astype(np.uint8), cv2.COLORMAP_VIRIDIS); v[rock] = (v[rock]*.75).astype(np.uint8); v[lip] = (0, 0, 255); v[under] = (200, 200, 200)
for c, r_ in walk: cv2.rectangle(v, (int(X(c))+PAD+1, r_*16+PAD+1), (int(X(c))+PAD+14, r_*16+PAD+14), (255, 255, 255), 1)
cv2.imwrite(out+'/heights.png', v); print('walkable', len(walk), 'floor', int(land.sum()), 'deep', round(float(deep.mean()), 3), 'rock from', round(float(T.min())), 'to', round(float(T[(dl < 90) & rock].max())))
bad = [q for q in walk if isinstance(kinds[q][0], int) and not box(land, X(q[0])+3, Y(q[1])+3, X(q[0])+13, Y(q[1])+13).all()]; print('tiles without a full floor:', bad or 'none')
