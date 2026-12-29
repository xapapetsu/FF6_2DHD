"""Turn one flat FF6 map into a 3D landscape with new textures (paint.py) and 3D props. Check the result with preview.py.
Run with a Python that has numpy (Blender's works):
  python build_terrain.py Map_20030 624 752 <output folder>
The shape of the land comes from the player's own game files. Do not put the output in the repo."""
import collections, os, struct, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapdata as md
from paint import Painter, SUN, SNOW, BARK, hashed, shades
STEP, PAD, TX, S = 4, 64, 2, 2                 # units per rock-finding cell, border around the map, texels per unit, units per mesh cell
PROPS = {('map022', 133): 'bucket', ('map022', 87): 'branch'}         # tile sheet and tile number -> 3D object
RNG = np.random.default_rng(6)

# ---- small image helpers -------------------------------------------------------------------------
def blur(a, r):
    for ax in (0, 1):
        p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)], 'edge'); c = np.cumsum(p, ax, dtype=np.float64)
        n = a.shape[ax]; a = (np.take(c, np.arange(2*r+1, 2*r+1+n), ax) - np.take(c, np.arange(0, n), ax)) / (2*r+1)
    return a.astype(np.float32)

def shift(a, dy, dx, fill):
    b = np.full_like(a, fill); h, w = a.shape
    b[max(dy,0):h+min(dy,0), max(dx,0):w+min(dx,0)] = a[max(-dy,0):h+min(-dy,0), max(-dx,0):w+min(-dx,0)]
    return b

def sample(a, y, x):
    """Bilinear lookup of grid a along the row positions y and column positions x."""
    y = np.clip(y, 0, a.shape[0]-1.001); x = np.clip(x, 0, a.shape[1]-1.001); j, i = y.astype(int), x.astype(int); fy, fx = (y-j)[:, None], (x-i)[None]
    return (a[j][:, i]*(1-fy)*(1-fx) + a[j+1][:, i]*fy*(1-fx) + a[j][:, i+1]*(1-fy)*fx + a[j+1][:, i+1]*fy*fx).astype(np.float32)

def fbm(h, w, size, octaves=3):
    """Smooth random hills, about -1..1."""
    out = np.zeros((h, w), np.float32); amp = 1.0
    for o in range(octaves):
        g = RNG.random((int(h/size)+3, int(w/size)+3)).astype(np.float32)*2-1; y, x = np.arange(h)/size, np.arange(w)/size
        s = lambda t: np.floor(t) + (t % 1)**2*(3-2*(t % 1)); out += amp*sample(g, s(y), s(x)); amp *= .5; size /= 2
    return out / 1.75

# ---- shape of the land ---------------------------------------------------------------------------
def rock_mask(img):
    """Snow is pale blue. Everything else that is big and thick enough counts as rock."""
    r, g, b = [blur(img[..., i], 1) for i in range(3)]
    rock = ~((b > 105) & (b - r > 18) & (g > 85)); h, w = rock.shape[0]//STEP, rock.shape[1]//STEP
    m = rock[:h*STEP, :w*STEP].reshape(h, STEP, w, STEP).mean((1, 3)) > 0.5; n8 = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1)]
    er = np.logical_and.reduce([shift(m, y, x, True) for y, x in n8]); m = np.logical_or.reduce([shift(er, y, x, False) for y, x in n8]) & m
    seen = np.zeros_like(m)                                   # drop small islands: barrels, branches
    for y0, x0 in zip(*np.nonzero(m)):
        if seen[y0, x0]: continue
        q = collections.deque([(y0, x0)]); seen[y0, x0] = True; part = []
        while q:
            y, x = q.popleft(); part.append((y, x))
            for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                a, c = y+dy, x+dx
                if 0 <= a < h and 0 <= c < w and m[a, c] and not seen[a, c]: seen[a, c] = True; q.append((a, c))
        if len(part) < 45:
            for y, x in part: m[y, x] = False
    return m

def climb(m, top=66.0):
    """How high each rock cell may be. Steep where it faces the viewer and low beside paths behind it, so walkways stay visible."""
    h = np.where(m, 1e6, 0).astype(np.float32); s = STEP; south, north, side = 1.9*s, 0.5*s, 1.15*s
    cost = {(-1,0): south, (1,0): north, (0,1): side, (0,-1): side}
    for a in (-1, 1):
        for b in (-1, 1): cost[(a, b)] = np.hypot(cost[(a,0)], side)
    for _ in range(90):
        n = h
        for (dy, dx), c in cost.items(): n = np.minimum(n, shift(h, dy, dx, 1e6) + c)
        n = np.where(m, n, 0)
        if np.array_equal(n, h): break
        h = n
    return top*(1-np.exp(-np.minimum(h, 1e4)/top))

def blocks(x, y, size, seed):
    """Flat pattern of irregular blocks: each point's own block centre and random numbers."""
    bx, by = np.floor(x/size).astype(np.int64), np.floor(y/size).astype(np.int64); d1 = np.full(x.shape, 99., np.float32); cx, cy = np.zeros_like(d1), np.zeros_like(d1); r1 = np.zeros(x.shape+(8,), np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            r = hashed(bx+i, by+j, bx*0+seed); u, v = (bx+i+.1+.8*r[..., 0])*size, (by+j+.1+.8*r[..., 1])*size; d = np.maximum(abs(u-x), abs(v-y))*.6+np.hypot(u-x, v-y)*.4
            n = d < d1*size; d1 = np.where(n, d/size, d1); cx, cy = np.where(n, u, cx), np.where(n, v, cy); r1 = np.where(n[..., None], r, r1)
    return cx, cy, r1

def shape(mask, H, W):
    """Heights on a fine grid: crags built from broken blocks with flat, snow-covered tops. Returns height, rock 0/1 and snow cover 0..1 for each corner."""
    base4 = climb(mask); ny, nx = H//S+1, W//S+1; y, x = np.arange(ny)*S, np.arange(nx)*S; look = lambda a, yy, xx: a[np.clip((yy/STEP).astype(int), 0, a.shape[0]-1), np.clip((xx/STEP).astype(int), 0, a.shape[1]-1)]
    base = sample(blur(base4, 1), y/STEP-.5, x/STEP-.5); soft = sample(blur(mask.astype(np.float32), 1), y/STEP-.5, x/STEP-.5); rock = soft+.13*fbm(ny, nx, 5, 2) > .5
    for _ in range(3): rock = blur(rock.astype(np.float32), 1) > .5                     # no loose specks or hairs
    yy, xx = [q.astype(np.float32) for q in np.meshgrid(y, x, indexing='ij')]; wx, wy = xx+2.6*fbm(ny, nx, 7), yy+2.6*fbm(ny, nx, 7); smooth = blur(base4, 1); big = 5*fbm(ny, nx, 40, 2)
    out = np.zeros((ny, nx), np.float32)
    for size, seed, share, ledge in ((19, 3, .62, 9.), (9, 8, .38, 5.)):
        cx, cy, r = blocks(wx, wy, size, seed); hc = look(smooth, cy, cx); hc = hc*(.86+.34*r[..., 2]); q = ledge*np.round(hc/ledge+(r[..., 3]-.5)*.8)
        out += share*(.78*q+.22*hc+((wx-cx)*(r[..., 4]-.5)+(wy-cy)*(r[..., 5]-.35))*.30)
    h = np.minimum(out+big*np.clip(base/25, 0, 1), 2.0*base+3.5); h = np.where(rock, np.maximum(h, 3.6), 0); h = np.where(rock, .80*h+.20*blur(h, 1), 0)
    gy, gx = np.gradient(h, S); flat = np.maximum(abs(gy), abs(gx)); cover = (flat < .46) & (h > 6) & rock & (fbm(ny, nx, 15, 3) > -.06); n = cover.astype(np.float32)
    keep = blur(n, 1)*9 > 3.5; cover = cover & keep; cover = blur(cover.astype(np.float32), 1)*rock; h = h*(1-.6*cover)+blur(h, 1)*.6*cover+np.clip(cover*1.5, 0, 1)*(1.5+.7*fbm(ny, nx, 9, 1))
    # slide the corners along the foot of the rock onto a smooth line, so the edge has no saw teeth
    f = blur(rock.astype(np.float32), 2); fy, fx = np.gradient(blur(f, 1), S); g = fy*fy+fx*fx+1e-4; k = np.where(abs(f-.5) < .34, np.clip((.5-f)/g, -99, 99), 0); mx, my = np.clip(k*fx, -.92, .92), np.clip(k*fy, -.92, .92)
    return h.astype(np.float32), rock.astype(np.float32), cover.astype(np.float32), mx.astype(np.float32), my.astype(np.float32)

def shade_roof(occ):
    """Height below which each spot is in the shadow of something towards the sun."""
    roof = np.full_like(occ, -99.); flat = np.hypot(SUN[0], SUN[1])
    for t in np.arange(1., 110, 1.5): roof = np.maximum(roof, shift(occ, -int(round(-SUN[1]/flat*t)), -int(round(SUN[0]/flat*t)), -99.)-t*SUN[2]/flat)
    return roof

def open_snow(h, w):
    """Lighting of wind-shaped snow, two pixels per unit: broad drifts, sharp-edged ripples, small lumps."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)/2; warp = fbm(h, w, 90, 3)*13+fbm(h, w, 26, 2)*3.2; ph = ((x*.42+y*.91+warp)/8.2) % 1
    ridge = np.where(ph < .72, ph/.72, (1-ph)/.28); ridge = ridge*ridge*(3-2*ridge); some = np.clip(fbm(h, w, 74, 3)*1.6+.30, 0, 1); lump = blur(fbm(h, w, 9, 2), 1)
    z = 6.5*fbm(h, w, 120, 2)+1.0*ridge*some+.42*lump; gy, gx = np.gradient(z, .5); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return np.clip((n @ SUN)/SUN[2], .25, 1.5).astype(np.float32)

# ---- 3D props ------------------------------------------------------------------------------------
class Props:
    """Quads with their own small painted patch. Corners are top-left, top-right, bottom-left, bottom-right seen from outside, as x, y (south), height."""
    P = 6
    def __init__(s): s.q, s.c = [], []
    def quad(s, a, b, c, d, paintf):
        a, b, c, d = [np.array(p, np.float32) for p in (a, b, c, d)]; f = (np.arange(s.P)+.5)/s.P; v, u = np.meshgrid(f, f, indexing='ij')
        n = np.cross((c-a)*[1,-1,1], (b-a)*[1,-1,1]); n = n/(np.linalg.norm(n)+1e-6); s.q.append((a, b, c, d)); s.c.append(np.clip(paintf(u, v, n), 0, 255))

def light(n, up=0.0): return np.round((0.30 + 0.86*max(0., float(n @ SUN)) + 0.16*max(0., float(n[2])) + up)*9)/9
tint = lambda hx: np.array([int(hx[i:i+2], 16) for i in (0, 2, 4)], np.float32)

def snow_shade(n, up=0., lit=1.):
    """The same snow colour paint.py gives open ground, so props blend into it."""
    return shades(SNOW, np.array([.11+.52*max(0., float(n @ SUN))*(.16+.84*lit)+.20*(.45+.55*float(n[2]))+up]), 16)[0]

def mound(p, x, y, r0, wide, high, seed, shaded=False):
    """Snow heaped up around something: a low ring that falls away to the ground."""
    r = np.random.default_rng(seed); K = 14; ang = np.linspace(0, 2*np.pi, K+1); w = r.uniform(.65, 1.2, K); w = np.r_[w, w[0]]; k = r.uniform(.6, 1.15, K); k = np.r_[k, k[0]]
    rings = [[(x+(r0+wide*w[i]*t)*np.cos(ang[i]), y-(r0+wide*w[i]*t)*np.sin(ang[i]), high*k[i]*(1-t)**1.4-.05*(t == 1)) for i in range(K+1)] for t in (0, .45, 1)]
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(K):
            m = ang[i]+.2; dark = shaded and np.cos(m)*SUN[0]+np.sin(m)*SUN[1] < -.35; g = r.random((Props.P, Props.P))[..., None]
            p.quad(a[i], a[i+1], b[i], b[i+1], lambda u, v, n, dark=dark, g=g: np.where(g > .8, snow_shade(n, .05, 0. if dark else 1.), snow_shade(n, 0., 0. if dark else 1.)))

# Props are sized from real life, not from the tiles: pixel art draws small things far too big so that they can be read.
# A person is 24 units tall, about 1.6 m, so one metre is 15 units.
METRE = 15.
BUCKET = .32*METRE/9.6                           # a 32 cm bucket; the model below is 9.6 units tall
def bucket(p, x, y, seed=0):
    """Wooden bucket: narrow base, wide iron rim, and its handle hanging down across the front, as on the original tile."""
    first = len(p.q); r = np.random.default_rng(seed); K = 16; top = 9.6; rad = lambda z: 4.5+1.75*z/top; prof = [0, 2.4, 4.8, 7.2, top]; ang = np.linspace(0, 2*np.pi, K+1); at = lambda a, d, z: (x+d*np.cos(a), y-d*np.sin(a), z)
    woods = [tint(c) for c in ('866244', '76563d', '957153', '684c39', '7f5b40')]; wood = [woods[k] for k in r.integers(0, 5, K)]; pale, mid, dark = tint('a9b7bf'), tint('6c7c87'), tint('39444f')
    for i in range(K):
        a0, a1 = ang[i], ang[i+1]
        for z0, z1 in zip(prof[:-1], prof[1:]):
            grain = r.random(Props.P) > .74
            def f(u, v, n, i=i, z0=z0, z1=z1, grain=grain):
                z = z1+(z0-z1)*v; c = np.broadcast_to(wood[i], u.shape+(3,)).copy()*np.where(u < .17, .40, np.where(u < .34, 1.20, np.where(u > .84, .80, 1.)))[..., None]; c = c*np.where(grain[None] & (u > .3), .84, 1.)[..., None]
                k = z > top-1.7; c[k] = mid; c[z > top-.6] = pale; c[k & (z < top-1.3)] = dark; k = (z > .9) & (z < 2.1); c[k] = mid*.9; c[k & (z < 1.3)] = dark
                return c*light(n)*np.clip(.66+z/16, .66, 1.)[..., None]
            p.quad(at(a0, rad(z1), z1), at(a1, rad(z1), z1), at(a0, rad(z0), z0), at(a1, rad(z0), z0), f)
        dab = r.random(2) > .5 if 3 <= i <= 9 else (False, False)                      # a little snow left on the far side of the rim
        def lip(u, v, n, i=i, dab=dab): c = np.where((v < .35)[..., None], mid, pale*(1.12 if np.cos(ang[i]) < .2 else .95)); c[(u < .5) & dab[0]] = snow_shade(np.array([0, 0, 1.]), .06); c[(u >= .5) & dab[1]] = snow_shade(np.array([0, 0, 1.]), .06); return c
        p.quad(at(a1, 5.35, top), at(a0, 5.35, top), at(a1, rad(top), top), at(a0, rad(top), top), lip)
        inside = lambda u, v, n, i=i: np.where((v < .14)[..., None], dark, wood[i]*.60*((1.-.78*v)*np.where(u < .17, .5, 1.))[..., None])*(1.15 if np.cos(ang[i]) > .1 else .72)
        p.quad(at(a1, 5.35, top), at(a0, 5.35, top), at(a1, 4.1, 1.2), at(a0, 4.1, 1.2), inside); p.quad((x, y, 1.2), (x, y, 1.2), at(a0, 4.1, 1.2), at(a1, 4.1, 1.2), lambda u, v, n: np.broadcast_to(np.array([16, 12, 16.]), u.shape+(3,)))
    hang = [(t, 8.7-4.9*np.sin(t)) for t in np.linspace(0, np.pi, 13)]; tube(p, [(x-(rad(z)+.75)*np.cos(t), y+(rad(z)+.75)*np.sin(t), z) for t, z in hang], .48, .48, 5, iron=True)
    for e in (-1, 1): tube(p, [(x+e*(rad(top)-.2), y, 8.7), (x+e*(rad(top)+.8), y, 8.7), (x+e*(rad(top)+1.4), y, 8.7)], .95, .8, 6, iron=True)
    mound(p, x, y, rad(0)-.1, 4.2, 1.5, 7, shaded=True); c = np.array([x, y, 0], np.float32); p.q[first:] = [tuple(c+(k-c)*BUCKET for k in q) for q in p.q[first:]]

def tube(p, pts, r0, r1, seed, iron=False):
    """A bent rod: iron, or weathered wood with bark and snow lying along the top."""
    pts = np.array(pts, np.float32); K = 6; rg = np.random.default_rng(seed); rings = []
    for i, c in enumerate(pts):
        d = pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]; d /= np.linalg.norm(d); side = np.cross(d, [0, 0, 1.]); side /= np.linalg.norm(side)+1e-6; u = np.cross(side, d); rad = (r0+(r1-r0)*i/(len(pts)-1))*(1 if iron else rg.uniform(.88, 1.14))
        rings.append([c + rad*(np.cos(a)*side+np.sin(a)*u) for a in np.linspace(0, 2*np.pi, K+1)])
    mid = lambda i, k: (rings[i][k]+rings[i][k+1])/2 - pts[i]; lying = np.convolve(rg.random(len(pts)+2), [.5, .5, .5], 'valid') > .62
    for i in range(len(pts)-1):
        for k in range(K):
            g = rg.random((Props.P, Props.P)); g[:, 1::2] = g[:, ::2]
            def f(u, v, n, i=i, k=k, g=g):
                m = mid(i, k)*[1, -1, 1]; m = m/np.linalg.norm(m)
                if iron: return np.broadcast_to(tint('74858f')*light(m), u.shape+(3,)).copy()
                t = .16+.50*max(0., float(m @ SUN))+.16*max(0., float(m[2])); c = shades(BARK, (t+.16*(g-.5)-np.where(g > .86, .14, 0)).ravel(), 12).reshape(u.shape+(3,))
                if m[2] > .55 and lying[i]: c[(v > .12) | (g > .5)] = snow_shade(m, .06)
                return c
            a, b, c, d = rings[i][k], rings[i][k+1], rings[i+1][k], rings[i+1][k+1]; out = np.cross((np.array(c)-a)*[1,-1,1], (np.array(b)-a)*[1,-1,1])
            if out @ (mid(i, k)*[1, -1, 1]) < 0: a, b, c, d = b, a, d, c
            p.quad(a, b, c, d, f)

BRANCH = 0.78
MAIN = ((29, 15, -.8), (26, 13.2, .5), (23.4, 12.1, 1.2), (20.6, 10.0, 1.8), (18, 9.4, 1.5), (15.2, 7.6, 2.2), (12.4, 7.3, 2.9), (9.6, 5.5, 2.5), (7.2, 5.3, 3.3), (4.4, 3.3, 3.0), (2.2, 3.1, 3.7))
TWIGS = (((18, 9.4, 1.5), (16.6, 11.6, 1.3), (14.8, 13, 2.1), (13.4, 15, 1.4)), ((16.6, 11.6, 1.3), (17.4, 13.4, 2.2), (16.8, 15.0, 2.9)), ((12.4, 7.3, 2.9), (10.4, 8.9, 4.2), (7.6, 9.3, 5.2), (5.4, 10.9, 5.3)), ((7.6, 9.3, 5.2), (6.2, 8.2, 6.4)),
         ((20.6, 10, 1.8), (21.2, 7.2, 3.2), (20.0, 4.8, 4.5), (20.8, 2.8, 4.9)), ((9.6, 5.5, 2.5), (9.0, 3.0, 3.9), (7.0, 1.5, 4.6)))
def branch(p, x, y):
    """Dead branch half sunk in the snow, following the drawing on the original tiles. x, y is the top-left corner of its left tile."""
    P = lambda pts: [(x+15+(a-15)*BRANCH, y+8.5+(b-8.5)*BRANCH, c*BRANCH) for a, b, c in pts]
    tube(p, P(MAIN), .60, .19, 11)
    for i, t in enumerate(TWIGS): tube(p, P(t), .30, .13, 20+i)

# ---- preview and output --------------------------------------------------------------------------
def save(path, a):
    a = np.clip(a, 0, 255).astype(np.uint8); a = np.dstack([a[..., :3], np.full(a.shape[:2], 255, np.uint8)]); md.png(path, a.shape[1], a.shape[0], [r.tobytes() for r in a])

if __name__ == '__main__':
    t0 = time.time(); name, rw, rh, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    m = md.Map(name); full = np.array([np.frombuffer(bytes(r), np.uint8) for r in m.draw(['BottomLayer', 'GroundLayer', 'UpperLayer', 'CeilLayer'])]).reshape(m.h*16, m.w*16, 4).astype(np.float32)
    props, occ_add = Props(), []; sheet = m.sets[0]['name']; clean = full.copy(); found = collections.Counter()
    for layer in m.layers.values():
        for i, g in enumerate(layer):
            kind = PROPS.get((sheet, g & 0x1FFFFFFF)); cx, cy = i % m.w, i//m.w
            if not kind or cx*16 >= rw or cy*16 >= rh: continue
            found[kind] += 1; x, y = PAD+cx*16, PAD+cy*16; wide = 2 if kind == 'branch' else 1; clean[cy*16-1:cy*16+17, cx*16-1:(cx+wide)*16+1, :3] = 140     # take the flat drawing off the map
            if kind == 'bucket': bucket(props, x+8.5, y+10.5, i); occ_add.append((x+8.5, y+10.5, 5.6*BUCKET, 9.4*BUCKET))
            else: branch(props, x, y); occ_add += [(x+15+(a-15)*BRANCH, y+8.5+(b-8.5)*BRANCH, .75, .8+c*BRANCH) for q in (MAIN[1:],)+TWIGS[:4:2] for (a0, b0, c0), (a1, b1, c1) in zip(q[:-1], q[1:]) for a, b, c in ((a0, b0, c0), ((a0+a1)/2, (b0+b1)/2, (c0+c1)/2))]
    img = np.pad(full[:rh, :rw], ((PAD, PAD), (PAD, PAD), (0, 0)), 'symmetric'); mask = rock_mask(img); img = np.pad(clean[:rh, :rw], ((PAD, PAD), (PAD, PAD), (0, 0)), 'symmetric')
    H, W = img.shape[:2]; z, rock, cover, mx, my = shape(mask, H, W); near = blur(rock[::2, ::2], 1)[:H//4, :W//4]; occ = sample(z, np.arange(H)/S, np.arange(W)/S); Yg, Xg = np.ogrid[:H, :W]
    for x, y, r, tall in occ_add: occ = np.where((Xg-x)**2+(Yg-y)**2 < r*r, np.maximum(occ, tall), occ)
    capz = np.where(sample(cover, np.arange(H)/S, np.arange(W)/S) > .5, occ, -99.); capz = np.maximum.reduce([shift(capz, a, b, -99.) for a in range(-1, 4) for b in range(-2, 3)])
    lum = blur(img[..., :3].mean(2), 9); art = Painter(occ=occ, soft1=blur(occ, 3), soft2=blur(occ, 10), roof=shade_roof(occ), cap=capz, tone=np.clip((lum-45)/75, 0, 1), drift=open_snow(H*2, W*2), rough=fbm(H*2, W*2, 6, 3)); t1 = time.time()
    # patches: open snow in big squares, rock in small ones that get more texels the steeper they are
    gy, gx = np.gradient(z, S); nr = np.stack([-gx, gy, np.ones_like(z)], -1); nr /= np.linalg.norm(nr, axis=-1, keepdims=True)
    big = 16//S; any_ = np.maximum.reduce([rock[a:a+H//S, b:b+W//S] for a in (0, 1) for b in (0, 1)]) > 0; tiles = any_.reshape(H//16, big, W//16, big).any((1, 3)); fine = np.repeat(np.repeat(tiles, big, 0), big, 1)
    hold = np.pad(~fine, 1, 'edge'); hold = hold[:-1, :-1] | hold[1:, :-1] | hold[:-1, 1:] | hold[1:, 1:]; mx[hold] = 0; my[hold] = 0          # corners shared with a big square stay put, so no gaps open
    y0, x0 = np.nonzero(fine); Y0, X0 = np.nonzero(~tiles)
    win = [int(v) for v in os.environ.get('WINDOW', '').split(',') if v]                      # paint only part of the map while trying things out
    if win: inside = lambda y, x: (x > win[0]+PAD) & (x < win[2]+PAD) & (y > win[1]+PAD) & (y < win[3]+PAD); k = inside(y0*S, x0*S); y0, x0 = y0[k], x0[k]; k = inside(Y0*16, X0*16); Y0, X0 = Y0[k], X0[k]
    ya, xa, size = np.r_[y0, Y0*big], np.r_[x0, X0*big], np.r_[np.ones(len(y0), int), np.full(len(Y0), big)]; corner = [(ya, xa), (ya, xa+size), (ya+size, xa), (ya+size, xa+size)]
    pos = np.stack([np.stack([x*S+mx[y, x], y*S+my[y, x], z[y, x]], -1) for y, x in corner], 1).astype(np.float32); nrm = np.stack([nr[y, x] for y, x in corner], 1).astype(np.float32); rk = np.stack([rock[y, x] for y, x in corner], 1); cv = np.stack([cover[y, x] for y, x in corner], 1)
    e = lambda a, b: np.linalg.norm(pos[:, a]-pos[:, b], axis=1); lx, ly = np.maximum(e(0, 1), e(2, 3)), np.maximum(e(0, 2), e(1, 3)); up = lambda l: np.clip(np.ceil(l*TX/2-.05)*2, 4, 32).astype(int); pw, ph = up(lx), up(ly)
    gx_, gy_ = (pos[:, 1, 2]-pos[:, 0, 2]+pos[:, 3, 2]-pos[:, 2, 2])/2/(size*S), (pos[:, 2, 2]-pos[:, 0, 2]+pos[:, 3, 2]-pos[:, 1, 2])/2/(size*S); own = np.stack([-gx_, gy_, np.ones_like(gx_)], -1); own /= np.linalg.norm(own, axis=1, keepdims=True)
    AW, sheet_, uvs, top, cx, tall = 4096, np.zeros((8192, 4096, 3), np.uint8), np.zeros((len(ya), 4, 2), np.float32), 0, 0, 0
    fold = np.abs(pos[:, 0, 2]-pos[:, 3, 2]) < np.abs(pos[:, 1, 2]-pos[:, 2, 2])             # which diagonal lies flatter
    for w, h, f_ in sorted({(a, b, c) for a, b, c in zip(pw, ph, fold)}, key=lambda q: (-q[1], -q[0], q[2])):
        idx = np.nonzero((pw == w) & (ph == h) & (fold == f_))[0]; n = len(idx); fu, fv = (np.arange(w)+.5)/w, (np.arange(h)+.5)/h; v, u = np.meshgrid(fv, fu, indexing='ij')
        o = np.zeros_like(u); wt = np.where((v >= u)[..., None], np.stack([1-v, o, v-u, u], -1), np.stack([1-u, u-v, o, v], -1)) if f_ else np.where((u+v < 1)[..., None], np.stack([1-u-v, u, v, o], -1), np.stack([o, 1-v, 1-u, u+v-1], -1)); wt = wt.reshape(-1, 4).astype(np.float32); mix = lambda a: np.einsum('tc,nc...->nt...', wt, a[idx]); P3 = mix(pos).reshape(-1, 3); hard = .65*(1-cv[idx].mean(1))[:, None, None]; N3 = mix(nrm)*(1-hard)+own[idx][:, None]*hard; N3 = N3.reshape(-1, 3); N3 /= np.linalg.norm(N3, axis=1, keepdims=True)
        c = art.paint(P3, N3.astype(np.float32), mix(rk).ravel(), mix(cv).ravel()).reshape(n, h, w, 3); c = np.clip(c, 0, 255).astype(np.uint8); px, py, e_ = np.zeros(n), np.zeros(n), .03; k = 0
        if h != tall: top += tall; cx = 0; tall = h                                          # patches of one height share a shelf
        while k < n:
            m_ = min(n-k, (AW-cx)//w)
            if m_ == 0: top += h; cx = 0; continue
            sheet_[top:top+h, cx:cx+m_*w] = c[k:k+m_].transpose(1, 0, 2, 3).reshape(h, m_*w, 3); px[k:k+m_] = cx+np.arange(m_)*w; py[k:k+m_] = top; cx += m_*w; k += m_
        uvs[idx] = np.stack([np.stack(q, -1) for q in ((px+e_, py+e_), (px+w-e_, py+e_), (px+e_, py+h-e_), (px+w-e_, py+h-e_))], 1)
    top += tall
    # the props' patches go underneath
    P = Props.P; per = AW//P; strip = np.zeros((-(-len(props.q)//per)*P, AW, 3), np.uint8); pu = []
    for i, c in enumerate(props.c): x, y = i % per*P, i//per*P; strip[y:y+P, x:x+P] = c; y += top; pu.append([(x+.04, y+.04), (x+P-.04, y+.04), (x+.04, y+P-.04), (x+P-.04, y+P-.04)])
    V = np.r_[pos.reshape(-1, 3), np.array(props.q, np.float32).reshape(-1, 3)]; U = np.r_[uvs.reshape(-1, 2), np.array(pu, np.float32).reshape(-1, 2)]; T = (np.arange(len(V)//4)[:, None]*4+np.where(np.r_[fold, np.zeros(len(props.q), bool)][:, None], [[2, 0, 3, 0, 1, 3]], [[2, 0, 1, 2, 1, 3]])).ravel()
    tex = np.concatenate([sheet_[:top], strip]); tex = np.pad(tex, ((0, -len(tex) % 4), (0, 0), (0, 0))); th, tw = tex.shape[:2]; assert th <= 8192, 'texture too tall'
    world = np.stack([V[:, 0]-PAD-rw/2, rh/2-(V[:, 1]-PAD), -V[:, 2]], -1).astype('<f4'); uv = np.stack([U[:, 0]/tw, 1-U[:, 1]/th], -1).astype('<f4')
    snow = ((near < .12) & (occ[::4, ::4][:H//4, :W//4] < .5)).astype(np.uint8); os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name+'.terrain'), 'wb') as f:
        f.write(b'F6T2' + struct.pack('<10i', tw, th, len(world), len(T), rw, rh, PAD, STEP, snow.shape[1], snow.shape[0]) + world.tobytes() + uv.tobytes() + T.astype('<i4').tobytes() + snow.tobytes())
        f.write(np.dstack([tex, np.full((th, tw), 255, np.uint8)])[::-1].tobytes())
    print(name, 'texture', tw, th, 'points', len(world), 'props', dict(found), 'height max %.0f' % z.max(), 'shape %.1fs, all %.1fs' % (t1-t0, time.time()-t0))
