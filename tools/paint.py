"""Hand-made style textures for the landscapes: every texel is coloured from its real 3D position, so nothing stretches.
Positions are x (east), y (south), z (up), in original pixels."""
import numpy as np
from concurrent.futures import ThreadPoolExecutor
SUN = np.array([-0.70, -0.22, 0.68], np.float32); SUN /= np.linalg.norm(SUN)           # x east, y north, z up
BEVEL = np.array([-0.50, 0.25, 0.83], np.float32)                                      # edges facing this way catch the light
TAB = np.random.default_rng(6).random((65536, 8)).astype(np.float32)
hexes = lambda s: np.array([[int(c[i:i+2], 16) for i in (0, 2, 4)] for c in s.split()], np.float32)
COOL = hexes('0a1019 131e2a 1f2d3c 304050 465768 607181 7f8e9a a4afb7 ced5d9')
WARM = hexes('0e0e18 1b1b28 2c2b39 413f4c 595661 74707a 928d93 b3adae d6d1ce')
BARK = hexes('17131b 2a232a 40363a 5a4d4b 776860 978779 b5a797')
SNOW = hexes('2b3f73 3d5690 526fac 6c8ac2 8aa6d6 a9c1e6 c6d8f1 e0ebf9 f6fafd')

def hashed(ix, iy, iz): return TAB[((ix*73856093) ^ (iy*19349663) ^ (iz*83492791)) & 65535]
def step(a, lo, hi): t = np.clip((a-lo)/(hi-lo), 0, 1); return t*t*(3-2*t)
def shades(ramp, t, n): t = np.round(np.clip(t, 0, 1)*n)/n*(len(ramp)-1); i = np.minimum(t.astype(int), len(ramp)-2); f = (t-i)[:, None]; return ramp[i]*(1-f)+ramp[i+1]*f

def stones(p, size, tall):
    """Which stone is this point in? Returns the distance to its nearest edge, the direction across that edge, and the stone's own random numbers."""
    s = np.array([size, size, size*tall], np.float32); q = p/s; b = np.floor(q).astype(np.int64); n = len(p)
    d1 = np.full(n, 99., np.float32); d2 = d1.copy(); v1 = np.zeros((n, 3), np.float32); v2 = v1.copy(); r1 = np.zeros((n, 8), np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for k in (-1, 0, 1):
                r = hashed(b[:, 0]+i, b[:, 1]+j, b[:, 2]+k); v = (b+(i, j, k)+.08+.84*r[:, :3]-q).astype(np.float32); d = np.einsum('ij,ij->i', v, v)
                a = d < d1; c = ~a & (d < d2); m = a[:, None]
                v2 = np.where(m, v1, np.where(c[:, None], v, v2)); d2 = np.where(a, d1, np.where(c, d, d2)); v1 = np.where(m, v, v1); d1 = np.where(a, d, d1); r1 = np.where(m, r, r1)
    e = (v2-v1)*s; w = np.linalg.norm(v2-v1, axis=1)+1e-6; far = (d2-d1)/(2*w)*size; e /= np.linalg.norm(e, axis=1, keepdims=True)+1e-6
    return far, e, r1

class Painter:
    """maps: pictures at one pixel per unit. occ = height of everything, soft1/soft2 = blurred heights, roof = top of the shade, cap = height of snow-covered ledges near by,
    tone = 0..1 how pale the original rock is. drift = lighting of the open snow and rough = soft random numbers, both at two pixels per unit."""
    def __init__(s, **maps): s.m = maps
    def at(s, name, p, k=1):
        a = s.m[name]; return a[np.clip((p[:, 1]*k).astype(int), 0, a.shape[0]-1), np.clip((p[:, 0]*k).astype(int), 0, a.shape[1]-1)]
    def paint(s, p, n, rock_w, cap_w):
        out = np.empty((len(p), 3), np.float32); C = 60000
        def job(i): out[i:i+C] = s._paint(p[i:i+C], n[i:i+C], rock_w[i:i+C], cap_w[i:i+C])
        with ThreadPoolExecutor(10) as ex: list(ex.map(job, range(0, len(p), C)))
        return out
    def _paint(s, p, n, rock_w, cap_w):
        cell = np.floor(p*2+1e-3).astype(np.int64); p = ((cell+.5)/2).astype(np.float32)                # square pixels half a unit wide, on every slope
        z = p[:, 2]; rough = s.at('rough', p, 2); h1 = hashed(cell[:, 0], cell[:, 1], cell[:, 2]); h2 = hashed(cell[:, 0]//2, cell[:, 1]//2, cell[:, 2]//2+77)
        lit = np.clip((z-s.at('roof', p))/1.2+1, 0, 1); ao = np.clip(1-(s.at('soft1', p)-z)/15, .30, 1.1)*np.clip(1-(s.at('soft2', p)-z)/52, .45, 1.08)
        bank = 0.9+1.5*np.clip(rough+.35, 0, 1)                                         # wind-blown snow heaped against the foot of the rock
        cap = cap_w+.26*rough > .50; rock = (rock_w > .02) & (z > bank) & ~cap
        hang = s.at('cap', p)-z; col_ = np.floor(p[:, 0]+p[:, 1]).astype(np.int64); r = hashed(col_, col_*0+5, col_*0); drip = rock & (n[:, 2] < .75) & (hang > -.3) & (hang < .7+6.5*r[:, 0]**4)
        out = np.empty((len(p), 3), np.float32); k = ~rock | drip; foot = (rock_w > .02) & ~rock & ~cap; n = np.where(foot[:, None], n*.12+np.array([0, 0, 1.], np.float32), n); n = n/np.linalg.norm(n, axis=1, keepdims=True)
        # ---- snow
        q = p[k]; nn = n[k]; face = np.clip(nn @ SUN, 0, 1); open_ = nn[:, 2] > .9
        t = .11+.52*np.where(open_, face*s.at('drift', q, 2)**1.35, face*1.08)*(.16+.84*lit[k])+.20*ao[k]*(.45+.55*nn[:, 2])+.045*rough[k]+.05*(h2[k, 0]-.5)
        t += np.where(cap[k] & open_, .10, 0)-np.where(drip[k], .02+.10*np.clip(hang[k]/5, 0, 1), 0)
        c = shades(SNOW, t*1.01, 16); spark = open_ & (h1[k, 1] > .9965) & (lit[k] > .6); c[spark] = (255, 255, 255); out[k] = c
        # ---- rock
        k = rock & ~drip
        if k.any():
            q = p[k].copy(); w = rough[k]; q[:, 0] += w*2.4; q[:, 1] += w*1.8; q[:, 2] += s.at('rough', q[:, [1, 0, 2]], 1.3)*2.2; g = h1[k]; nn = n[k]
            f1, e1, r1 = stones(q, 12.5, 1.5); f2, e2, r2 = stones(q+r1[:, 3:4]*40, 5.2, 1.6)
            m = nn+(r1[:, 3:6]-.5)*.95+(r2[:, 3:6]-.5)*.60; m /= np.linalg.norm(m, axis=1, keepdims=True)
            v = .10+.50*np.clip(m @ SUN, 0, 1)*(.22+.78*lit[k])+.25*ao[k]*(.62+.38*m[:, 2])+.07*(r1[:, 6]-.5)+.06*(r2[:, 6]-.5)
            sun1, sun2 = e1 @ BEVEL, e2 @ BEVEL; light = .35+.65*lit[k]
            band = (q[:, 2]+q[:, 0]*.12+2.2*w+r1[:, 7]*7) % 7.5; v -= np.where((band < .5) & (r2[:, 7] > .55), .06, 0)                     # layers in the stone
            v += np.where((f2 < .55) & (sun2 > .10), .075*light, 0)-np.where((f2 < .42) & (sun2 < -.05), .095, 0)
            v += np.where((f1 < 1.15) & (f1 > .5) & (sun1 > .10), .10*light, 0)+np.where((f1 < .62) & (sun1 > .10), .17*light, 0); v = np.where((f1 < .62) & (sun1 < .02), v*np.clip(.40+.42*(nn[:, 2]-.45), .40, .66), v)
            v += np.where(g[:, 2] > .93, .055, 0)-np.where(g[:, 2] < .07, .055, 0)
            v *= np.clip(.80+(q[:, 2]-bank[k])/20, .80, 1.03); v += .11*(s.at('tone', q)-.35)
            warm = np.clip(1.15*s.at('tone', q)+.42*(r1[:, 2]-.5)-.05, 0, 1)[:, None]; c = shades(WARM, v, 14)*warm+shades(COOL, v, 14)*(1-warm)
            dust = (nn[:, 2] > .50) & (f1 < 1.5) & (sun1 > .25) & (w+.3*(h2[k, 3]-.5) > .30); c[dust] = shades(SNOW, .30+.42*lit[k][dust]+.12*ao[k][dust], 12)     # snow caught on rough stone
            out[k] = c
        return out
