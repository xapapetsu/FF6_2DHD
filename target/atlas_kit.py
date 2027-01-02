"""What all parts of the world map share (map 1, the World of Balance): its measures, noise that repeats round the globe, the places people have built, and how triangles are collected.
The map itself is never kept in this repository: atlas_land.py reads it from the installed game."""
import cv2, math, numpy as np, os; from concurrent.futures import ThreadPoolExecutor
T, TILES, SIZE = 16, 256, 4096; F, N = 2, 2048; OX = OY = SIZE//2; WATER = -6.5; PITCH, FOV, TALL = 36, 30, 330      # the whole world is 4096 units wide and high, and has a point of ground every 2 units
SUN, SUNPOWER, SKYPOWER = (-.58, -.46, .67), .86, .42; SLOPE = .74; BEYOND = (32, 32, 32, 16)                          # how steep the camera looks at whoever walks there; how many tiles are shown a second time past the west, north, east and south edge, because the world is round
TRIM, WOOD, IRON, GLASS, EARTH, SLATE, PLASTER, BRASS, SLAB, COBBLE, QUAY, DARK, PAINT, SEA, LEAF, BRICK = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0
# ways into the mountains: tile of the opening, and whether men have timbered it.  Somebody who takes them stands on the tile in front
MOUTHS = [(84, 32, 1), (73, 93, 1), (75, 102, 1), (102, 99, 0), (98, 91, 0), (104, 63, 1), (214, 148, 0)]
# level ground for what people have built: middle (tiles), how far it is level, how wide the slope around it is
PADS = [(86.5, 112.6, 30, 26), (90.8, 99.9, 10, 16), (157, 84, 40, 30), (121, 187, 42, 30), (46, 154.9, 24, 24), (165.3, 35.5, 10, 16), (221, 115.9, 16, 18), (118, 61.9, 24, 20), (27, 39.9, 20, 20), (33.4, 9.8, 10, 16), (27.5, 131, 34, 24), (22, 93, 34, 24), (139, 203.9, 24, 20), (120.3, 149.9, 20, 20), (66.6, 227, 30, 22), (165.4, 194.7, 10, 16), (250.5, 129, 20, 18), (65, 76.6, 40, 46), (31, 48.6, 40, 46)]
smooth = lambda t: (lambda q: q*q*(3-2*q))(np.clip(t, 0, 1)); unit = lambda v: np.asarray(v, float)/np.linalg.norm(v)
mid_x = lambda c: c*T+8.; foot_y = lambda r: r*T+15.                                                                      # the opening of a cave on that tile

class Noise:
    """Smooth noise whose pattern fits together at the edges of the world. f: how many bumps to a unit."""
    made = {}
    @classmethod
    def value(s, u, v, seed, nx, ny):
        k = (seed, nx, ny)
        if k not in s.made: s.made[k] = np.random.default_rng([seed, nx, ny]).random((ny, nx), np.float32)
        a = s.made[k]; i, j = np.floor(u), np.floor(v); f, g = (u-i).astype(np.float32), (v-j).astype(np.float32); f, g = f*f*(3-2*f), g*g*(3-2*g); i, j = i.astype(np.int32) % nx, j.astype(np.int32) % ny; i1, j1 = (i+1) % nx, (j+1) % ny
        p, q = a[j, i], a[j1, i]; p = p+(a[j, i1]-p)*f; q = q+(a[j1, i1]-q)*f; return p+(q-p)*g
    @classmethod
    def sum(s, x, y, fx, fy, seed, n, wx, wy, shape):
        nx, ny = max(2, round(fx*SIZE)), max(2, round(fy*SIZE))
        if np.size(x) > 1e6:                                                                                             # a field of the whole world: strips of it at the same time
            for i in range(n): s.value(np.zeros(1), np.zeros(1), seed+i*1009, nx*2**i, ny*2**i)
            cut = np.array_split(np.arange(len(x)), 24); part = lambda a, i: a[i[0]:i[-1]+1] if np.ndim(a) else a
            with ThreadPoolExecutor(8) as ex: return np.concatenate(list(ex.map(lambda i: s.sum(part(x, i), part(y, i), fx, fy, seed, n, part(wx, i), part(wy, i), shape), cut)))
        return sum(shape(s.value((x/SIZE*nx+wx)*2**i, (y/SIZE*ny+wy)*2**i, seed+i*1009, nx*2**i, ny*2**i))*.5**i for i in range(n))/sum(.5**i for i in range(n))
def fbm(x, y, fx, fy, seed, n=3, wx=0, wy=0): return Noise.sum(x, y, fx, fy, seed, n, wx, wy, lambda v: v)
def ridged(x, y, fx, fy, seed, n=4, wx=0, wy=0): return Noise.sum(x, y, fx, fy, seed, n, wx, wy, lambda v: (1-abs(2*v-1))**2)

def around(f, a, pad=128): b = f(cv2.copyMakeBorder(a, pad, pad, pad, pad, cv2.BORDER_WRAP)); return b[pad:-pad, pad:-pad]      # does f to a picture of the whole world, as if it went on past its edges
blur = lambda a, s: around(lambda q: cv2.GaussianBlur(q, (0, 0), s), a.astype(np.float32)); away = lambda m, pad=128: around(lambda q: cv2.distanceTransform(q, cv2.DIST_L2, 5), (~m).astype(np.uint8), pad)
def at(f, x, y):                                                                                                         # a field of the world at any place, between its points
    u, v = np.asarray(x, float)/F, np.asarray(y, float)/F; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j; i, j = i % N, j % N; k, l = (i+1) % N, (j+1) % N; return (f[j, i]*(1-a)+f[j, k]*a)*(1-b)+(f[l, i]*(1-a)+f[l, k]*a)*b

CORNER = np.dtype([('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)])
class Mesh:
    """Collects triangles. Places are given as on the original map, y grows to the south; directions as in the finished file, y grows to the north."""
    def __init__(s): s.parts = []
    def add(s, t, n, shade, kind):
        t = np.asarray(t, np.float32).reshape(-1, 3, 3); m = len(t); r = np.empty(m*3, CORNER); r['p'] = np.stack([t[..., 0]-OX, OY-t[..., 1], t[..., 2]], -1).reshape(-1, 3); r['n'][:, :3] = np.round(np.clip(np.broadcast_to(n, (m, 3, 3)).reshape(-1, 3), -1, 1)*127); r['n'][:, 3] = np.repeat(np.broadcast_to(np.asarray(kind, np.uint8), m), 3).view('i1')
        r['s'][:, :3] = np.round(np.clip(np.broadcast_to(shade, (m, 3, 3)).reshape(-1, 3), 0, 1)*255); r['s'][:, 3] = 255; s.parts.append(r)
    def flat(s, t, shade, kind): t = np.asarray(t, float).reshape(-1, 3, 3); v = t*(1, -1, 1); n = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-9; s.add(t, np.repeat(n[:, None], 3, 1), np.asarray(shade, float).reshape(-1, 1, 3) if np.ndim(shade) < 3 else shade, kind)
    def all(s): return np.concatenate(s.parts) if s.parts else np.empty(0, CORNER)
    def __len__(s): return sum(len(p) for p in s.parts)//3
def ball(n=1):
    t = (1+5**.5)/2; v = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)], float); f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; q = v[np.array(f)]
    for _ in range(n): a, b, c = q[:, 0], q[:, 1], q[:, 2]; ab, bc, ca = (a+b)/2, (b+c)/2, (c+a)/2; q = np.concatenate([np.stack(s, 1) for s in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])
    return q/np.linalg.norm(q, axis=2)[..., None]
