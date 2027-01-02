"""The clearing with the cabin: where people walk, where the grass is worn away and where trees may stand.  Written for lodge_scene.py and port_write.py.      lodge_prep.py <work folder>"""
import cv2, numpy as np, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, here+'/../tools']; import mapdata, lodge_levels as L
from snow_ways import octaves
work = sys.argv[1]; os.makedirs(work, exist_ok=True); X0, Y0, X1, Y1 = L.AREA; x, y = np.meshgrid(np.arange(X0, X1)+.5, np.arange(Y0, Y1)+.5); c, r = np.floor(x/16).astype(int), np.floor(y/16).astype(int); noise = lambda k, s, n=3: octaves(x*k, y*k, s, n); away = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5); smooth = lambda t: (lambda q: q*q*(3-2*q))(np.clip(t, 0, 1))
g = np.array(mapdata.Map(L.MAP).col['UpperCollision']).reshape(L.ROWS, L.COLS); ok, todo = np.zeros(g.shape, bool), list(L.START)
while todo:
    a, b = todo.pop()
    if 0 <= a < L.COLS and 0 <= b < L.ROWS and not ok[b, a] and g[b, a] == 0: ok[b, a] = True; todo += [(a+1, b), (a-1, b), (a, b+1), (a, b-1)]
walk = np.zeros(x.shape, bool); inside = (c >= 0) & (c < L.COLS) & (r >= 0) & (r < L.ROWS); walk[inside] = ok[r[inside], c[inside]]; way, oval = np.full(x.shape, 1e9), lambda q, e=0.: ((x-q[0])/(q[2]+e))**2+((y-q[1])/(q[3]+e))**2
for pts, w in L.TRAILS:
    for (a, b), (d, e) in zip(pts, pts[1:]): t = np.clip(((x-a)*(d-a)+(y-b)*(e-b))/((d-a)**2+(e-b)**2), 0, 1); way = np.minimum(way, np.hypot(x-a-t*(d-a), y-b-t*(e-b))-w)
wob = noise(.05, 5)-.5; fine = noise(.19, 9)-.5; worn = way+13*wob+7*fine < 0
for q in L.WORN: worn |= oval(q)+1.3*wob+.9*fine < 1
bed = oval(L.BED)+.30*wob+.28*fine < 1; house = (x >= L.X0) & (x < L.X1) & (y >= L.YB) & (y < L.YF); porch = np.hypot(x-L.PORCH[0], (y-L.PORCH[1])*1.1) < L.PORCH[2]-1; well = np.hypot(x-L.WELL[0], y-L.WELL[1]) < L.WELL[2]+1
free = np.any([oval(q) < 1 for q in L.BARE], 0); far = away(walk | house | well | free); land = smooth((away(walk)-40)/150)*(4+26*noise(.009, 21)); turf = ~(worn | bed | house | porch | well)
np.savez(work+'/walk.npz', at=(X0, Y0), walk=walk, far=far.astype(np.float32), street=np.zeros(x.shape, bool), turf=turf, land=land.astype(np.float32), garden=np.zeros(x.shape, bool), bed=bed); np.savez(work+'/masks.npz', pad=0, mid=(512, 512), ground=np.zeros((1, 1), np.float32)); np.savez(work+'/fields.npz', none=np.zeros((2, 2)))
print('walk', int(ok.sum()), 'tiles, grass', round(float(turf.mean()), 2)); v = np.zeros((*x.shape, 3), np.uint8); v[turf] = (40, 110, 50); v[worn] = (60, 100, 150); v[bed] = (30, 50, 90); v[house] = (150, 150, 150); v[porch] = (110, 110, 110); v[well] = (200, 150, 60); v[walk] = v[walk]*.7+np.array((70, 70, 0)); cv2.imwrite(work+'/prep.png', v)
