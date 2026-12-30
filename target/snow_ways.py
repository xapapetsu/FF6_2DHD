"""How high the ways lie on an open snowy mountainside where the original only draws a flat maze (used by cliffs_levels.py and summit_levels.py).
Tiles side by side always lie equally high, so the climbing happens where a way runs north and south: town_prep.py asks for the heights once, writes them down, and every later step reads them again."""
import json, numpy as np
from concurrent.futures import ThreadPoolExecutor
def runs(walk):                                                              # the pieces of every row that hang together: (row, first column, last column)
    res = []
    for x, y in sorted(walk, key=lambda q: (q[1], q[0])):
        if res and res[-1][0] == y and res[-1][2] == x-1: res[-1][2] = x
        else: res.append([y, x, x])
    return [tuple(q) for q in res]
def solve(walk, drop, pins, start=None):
    """drop(row, first, last): how much a piece should fall from its north edge to its south edge, and how much that matters.  pins: {(column, row): height of the north edge}.  Returns for every tile the heights of its north and south edge and how steep the ground is there."""
    R_ = runs(walk); at = {(x, y): i for i, (y, a, b) in enumerate(R_) for x in range(a, b+1)}; up = list(range(2*len(R_)))
    def root(i):
        while up[i] != i: i = up[i]
        return i
    for (x, y), i in at.items():                                              # the south edge of one piece is the north edge of the next
        if (x, y+1) in at: up[root(2*i+1)] = root(2*at[x, y+1])
    names = sorted({root(i) for i in range(len(up))}); no = {n: k for k, n in enumerate(names)}; N = [no[root(i)] for i in range(len(up))]; A, B = [], []
    def rule(cs, v, w):
        a = np.zeros(len(names)); [a.__setitem__(k, a[k]+c) for k, c in cs]; A.append(a*w); B.append(v*w)
    for i, (y, a, b) in enumerate(R_): d, w = drop(y, a, b); rule([(N[2*i], 1), (N[2*i+1], -1)], d, w)
    for (x, y), v in pins.items(): rule([(N[2*at[x, y]], 1)], v, 60)
    z = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)[0]; lean = np.zeros(len(names)); n = np.zeros(len(names))
    for i in range(len(R_)):                                                  # a way never has a sharp bend: at every edge it is as steep as the pieces on both sides on average
        for e in (0, 1): lean[N[2*i+e]] += (z[N[2*i+1]]-z[N[2*i]])/16; n[N[2*i+e]] += 1
    lean /= n; return {(x, y): (float(z[N[2*i]]), float(z[N[2*i+1]]), float(lean[N[2*i]]), float(lean[N[2*i+1]])) for (x, y), i in at.items()}
def height(q, y, py):                                                         # the height at py on the tile in row y: a soft curve from edge to edge
    a, b, s, t = q; u = min(max((py-y*16)/16, 0), 1); d = b-a; s, t = [v*16 if v*d > 0 else 0. for v in (s, t)]; m = 3*abs(d); s, t = max(-m, min(m, s)), max(-m, min(m, t))
    return a+u*s+u*u*(3*d-2*s-t)+u*u*u*(s+t-2*d)
def save(H, file): json.dump([[*k, *v] for k, v in H.items()], open(file, 'w'))
def load(file): return {(int(q[0]), int(q[1])): tuple(q[2:]) for q in json.load(open(file))}
def beside(on, v):                                                             # how far away the nearest marked place is, and how high the land is there.  Where two places are equally near the height would jump, and low sunlight shows even a small step: so the further away, the more it is blended.  Needs cv2 too
    import cv2
    d, lab = cv2.distanceTransformWithLabels((~on).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); of = np.zeros(lab.max()+1, np.float32); of[lab[on]] = v[on]; s = of[lab]
    for r in (.7, 1.5, 3., 6.): t = np.clip(d/(2*r)-.2, 0, 1); s = s*(1-t)+cv2.GaussianBlur(s, (0, 0), r)*t
    return d, s
def field(H, xx, yy, far):                                                    # the height everywhere: beside a way as high as the way, further out a smooth land through all ways and the points in far (x, y, height).  Needs cv2, so only town_prep.py can ask
    import cv2
    h, w = xx.shape; x0, y0 = int(xx[0, 0]), int(yy[0, 0]); free = np.ones((h, w), np.uint8); own = np.zeros((h, w), np.float32)
    for (x, y), q in H.items():
        for j in range(16): own[y*16+j-y0, x*16-x0:x*16+16-x0] = height(q, y, y*16+j+.5)
        free[y*16-y0:y*16+16-y0, x*16-x0:x*16+16-x0] = 0
    d = cv2.distanceTransform(free, cv2.DIST_L2, 5); k = 1-free.astype(np.float32); v = own*k
    for x, y, z in far:
        i, j = min(max(int(y)-y0, 0), h-1), min(max(int(x)-x0, 0), w-1); q = (slice(max(i-8, 0), i+8), slice(max(j-8, 0), j+8)); k[q] = 1; v[q] = z
    def fill(v, k):                                                           # known places stay, gaps are filled from ever coarser pictures and then smoothed
        if min(k.shape) < 6 or k.all(): return v/np.maximum(k, 1e-6) if k.all() else np.full(k.shape, v.sum()/max(k.sum(), 1e-6), np.float32)
        small = (max(1, (k.shape[1]+1)//2), max(1, (k.shape[0]+1)//2)); k2 = cv2.resize(k, small, interpolation=cv2.INTER_AREA); v2 = cv2.resize(v, small, interpolation=cv2.INTER_AREA); on = k2 > 1e-6; z = cv2.resize(fill(np.where(on, v2/np.maximum(k2, 1e-6), 0).astype(np.float32), on.astype(np.float32)), k.shape[::-1], interpolation=cv2.INTER_LINEAR)
        for _ in range(24): z = np.where(k > 0, v, cv2.blur(z, (3, 3)))
        return z.astype(np.float32)
    z = fill(v, k); z = np.where(free == 0, own, z)
    side = beside(free == 0, own)[1]                                          # the land leaves a way level and bends away softly: a kink right at the edge would show as a ruler line in low sunlight
    t = np.clip((d-1)/20, 0, 1); t = t*t*(3-2*t); z = z+(side-z)*(1-t)*np.clip((14-np.abs(z-side))/7, 0, 1)
    t = np.clip((d-1)/12, 0, 1); t = t*t*(3-2*t); return (z*(1-t)+cv2.GaussianBlur(z, (0, 0), 5)*t).astype(np.float32)
def value(x, y, seed):                                                         # the numbers at the corners come from a small table: the same as working them out for every pixel, but much faster
    xi, yi = np.floor(x), np.floor(y); f, g = x-xi, y-yi; u, v = f*f*(3-2*f), g*g*(3-2*g); a, b = np.arange(xi.min(), xi.max()+2), np.arange(yi.min(), yi.max()+2); n = len(a)
    A, B = np.broadcast_arrays(a[None], b[:, None]); t = ((np.sin(A*127.1+B*311.7+seed*74.7)*43758.5453) % 1).ravel(); i = ((yi-b[0])*n+(xi-a[0])).astype(np.int64)
    return (t.take(i)*(1-u)+t.take(i+1)*u)*(1-v)+(t.take(i+n)*(1-u)+t.take(i+n+1)*u)*v
POOL = ThreadPoolExecutor(8)
def layers(x, y, seed, n): return sum(value(x*2**i, y*2**i, seed+i)*.5**i for i in range(n))/sum(.5**i for i in range(n))
def octaves(x, y, seed, n):                                                    # every point stands for itself, so a big map is worked out in strips that fit into the processor's own memory, eight at a time
    if x.ndim != 2 or len(x) < 96 or x.shape != y.shape: return layers(x, y, seed, n)
    out = np.empty(x.shape)
    def strip(i): out[i:i+48] = layers(x[i:i+48], y[i:i+48], seed, n)
    list(POOL.map(strip, range(0, len(x), 48))); return out
def fbm(x, y, seed, n=3): return octaves(np.asarray(x, np.float64), np.asarray(y, np.float64), seed, n)
def terraces(z, tiles, boxes, fbm, xx, yy):                                    # between a higher and a lower way the snow goes on level behind the higher one and breaks off in a rock wall above the lower one.  Returns the new land, where that wall is, and how high it stands
    import cv2
    if not boxes: return z, np.zeros(z.shape, bool), np.zeros(z.shape, bool), z
    h, w = z.shape; zu, dn, ds = np.zeros((h, w), np.float32), np.full((h, w), 999, np.float32), np.full((h, w), 999, np.float32); q = np.zeros((h, w), bool)
    for y in range(1, h): on = tiles[y-1]; zu[y] = np.where(on, z[y-1], zu[y-1]); dn[y] = np.where(on, 1, dn[y-1]+1)
    for y in range(h-2, -1, -1): ds[y] = np.where(tiles[y+1], 1, ds[y+1]+1)
    for x0, y0, x1, y1 in boxes: q |= (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    q &= ~tiles & (dn < 130) & (ds < 130); m = q.astype(np.float32); soft = cv2.GaussianBlur(zu*m, (0, 0), 7)/np.maximum(cv2.GaussianBlur(m, (0, 0), 7), 1e-4); t = np.clip(dn/14, 0, 1); top = zu*(1-t)+soft*t; t = np.clip(dn/4, 0, 1); top = top*(1-t)+t*cv2.GaussianBlur(top*m, (0, 0), 3.5)/np.maximum(cv2.GaussianBlur(m, (0, 0), 3.5), 1e-4)
    d, side = beside(tiles, z); t = np.clip(d/15, 0, 1); t = t*t*(3-2*t); top = np.where(np.abs(top-side) < 5.5, side*(1-t)+top*t, top)      # where a way beside it lies nearly as high, the snow runs down to it without a step
    deep = np.full((h, w), 999, np.float32); below = top.copy(); step = 3.
    for k in range(int(z[tiles].min()//step), int(top[q].max()//step)+1):      # how far away the nearest way is that lies clearly lower, and how low that one is
        a = q & (np.floor((top-4.5)/step) == k); lower = tiles & (z < k*step)
        if a.any() and lower.any(): d, side_ = beside(lower, z); deep[a] = d[a]; below[a] = side_[a]
    n = lambda k, s, a, b: np.clip((fbm(k, s)-a)/(b-a), 0, 1); tall = top-below; foot = 8*n(.055, 181, .48, .72)*(tall > 9); wide = foot+8.5+12*n(.032, 180, .3, .72); u = (deep-foot)/(wide-foot); wall = q & (u >= 0) & (u < 1); drift = q & (u < 0)      # the wall stands back from the way here and there, with drifted snow at its foot
    b1, b2 = .62*n(.05, 182, .34, .66), .25+.6*n(.044, 183, .3, .7); part = np.where((u < b1) & (tall > 13), .22+.30*fbm(.06, 185), np.where((u < b2) & (tall > 9), .55+.30*fbm(.05, 187), 1.)); lump = n(.075, 184, .5, .8); crop = q & (fbm(.05, 188) > .60) & (dn > 9) & (u > 1) & (deep < 60)       # and it goes up in broken courses
    high = below+tall*part+2.4*(fbm(.09, 186)-.3)+(9*lump*np.clip((dn-4)/10, 0, 1)+8*crop)*(part == 1); z = np.where(drift, below+.12*deep, z)
    return np.where(q & ~wall & ~drift, top, z).astype(np.float32), wall | crop, q, high.astype(np.float32)
