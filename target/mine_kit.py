"""What the miners of Narshe use, shared by the mine and its battlefields: lanterns, posts, timber, rails, a tub of coal, crates and tools.  Sizes are real, 15 units are one metre."""
from town_kit import *
here = lambda x, y: float(at('ground', x, y)); flat_ax = lambda t: np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)]); I3 = np.eye(3); BIG, COAL = Pile(), Pile()
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state

def hang(p, power, chain=3.): lantern(p, power, chain); G.t.pop(), G.k.pop(), G.s.pop(), G.g.pop()        # the kit's lantern without its cap of snow
def post(x, y, side, power, h=36):                                                                                 # a post with an arm and a lantern
    z = here(x, y); beam(P(x, y, z-2), P(x, y, z+h), 2.6, 2.6, tone=.45); beam(P(x-side*2.4, y+.1, z+h-3), P(x+side*9.4, y+.1, z+h-2.4), 1.7, 1.9, tone=.55); beam(P(x, y, z+h-10.5), P(x+side*6.6, y, z+h-3.6), 1.3, 1.3, tone=.35); hang(P(x+side*7.6, y, z+h-10.1), power, 3.4)
    for k in range(3): t = R.uniform(0, 6.3); BIG.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(t)*2.7, y+math.sin(t)*2.2, z-.6), R.uniform(1.3, 2.1), .4)
def timber_set(x, y, w, h):                                                                                        # two posts, a cap, braces, wedges and boards above: holds the roof
    z = here(x, y)
    for sd in (-1, 1):
        a, b = P(x+sd*(w/2+2.9), y, z-2), P(x+sd*(w/2+1.4), y, z+h); beam(a, b, 4., 4., up=(0, 1, 0), tone=R.uniform(.4, .6)); beam(P(x+sd*(w/2+1.2), y, z+h-10), P(x+sd*(w/2-7), y, z+h-.4), 2.1, 2.4, up=(0, 1, 0), tone=.4)
        boxes(P(x+sd*(w/2+1.3), y, z+h+5.3), I3, (2.2, 1.7, .7), WOOD, .2, .8); boxes(P(x+sd*(w/2+2.9), y, z+.5), I3, (3.2, 3.1, 1.4), COBBLE, .4); [boxes(P(x+sd*(w/2+1.4)+q, y+2.25, z+h+1.6+r), I3, (.45, .3, .45), IRON, .1, .8) for q, r in ((-1, -1), (1, 1))]
    beam(P(x-w/2-6.6, y, z+h+2.1+R.uniform(-.5, .5)), P(x+w/2+6.6, y, z+h+2.1+R.uniform(-.5, .5)), 4.2, 4.6, tone=.6)
def rope(a, b, sag, r=.62, n=7):
    q = [np.asarray(a)+(np.asarray(b)-a)*t-(0, 0, sag*4*t*(1-t)) for t in np.linspace(0, 1, n)]; [beam(u, v, r, r, PLASTER, tone=.42) for u, v in zip(q, q[1:])]
def curve(pts, step=1.6):
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); q = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]): n = max(2, int(np.linalg.norm(c-b)/step)); t = np.arange(n)[:, None]/n; q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(q+[p[-2:-1]])
def track(way, stop=True):                                                                                                      # rails along the points of `way`
    q = curve(way); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at_ = lambda t: np.array([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]); L = s[-1]; zg = lambda p: here(*p)
    for t in np.arange(1, L, 7.6): p = at_(t); d = at_(t+1)-at_(t-1); a = -math.atan2(d[1], d[0])+R.uniform(-.06, .06); boxes(P(*p, zg(p)-.28), flat_ax(a), (1.5, 7.4+R.uniform(-.4, .5), .7), WOOD, .25, R.uniform(.15, .6))
    for sd in (-1, 1):
        e = []
        for t in np.arange(0, L+.1, 4.5): p = at_(t); d = unit(at_(min(t+1, L))-at_(max(t-1, 0))); e.append(P(p[0]-d[1]*sd*4.6, p[1]+d[0]*sd*4.6, zg(p)+.52))
        [(beam(a, b+unit(b-a)*.12, .75, 1., IRON, tone=.75), beam(a+(0, 0, .42), b+unit(b-a)*.12+(0, 0, .42), .5, .16, STEEL, tone=.35, bevel=.04)) for a, b in zip(e, e[1:])]
    if not stop: return
    p = at_(L); d = unit(at_(L)-at_(L-2)); z = zg(p); c = P(*(p+d*1.5), z); w_ = np.array((d[1], d[0], 0.)); [beam(c+w_*sd*5.4-(0, 0, 1.4), c+w_*sd*5.4+(0, 0, 7.5), 2.2, 2.2, tone=.4) for sd in (-1, 1)]; beam(c-w_*7.6+(0, 0, 6.4), c+w_*7.6+(0, 0, 6.4), 2.3, 3, tone=.6)      # a buffer of timber
def tub(x, y, turn=0.):                                                                                                      # a mine tub, heaped with coal
    z = here(x, y)+1.05; a0 = R.uniform(-.01, .01)+turn; ax = flat_ax(a0); q = lambda u, v, h: P(x, y, z+h)+u*ax[0]+v*ax[1]
    for u in (-5.6, 5.6):
        beam(q(u, -5.2, 2.5), q(u, 5.2, 2.5), 1., 1., IRON)
        for v in (-4.6, 4.6): lathe(q(u, v-.6*np.sign(v)-.45, 2.55), [(0, 0), (2.5, 0), (2.5, .9), (1.9, .9), (1.9, .6), (.8, .6), (.8, 1.1), (0, 1.1)], IRON, 16, (0, 1, 0) if not turn else ax[1], .8)
    for v in (-3.1, 3.1): boxes(q(0, v, 4.6), ax, (10.8, 1., .9), WOOD, .25, .3)
    boxes(q(0, 0, 5.8), ax, (9.4, 5, .5), WOOD, .2, .2); [boxes(q(sd*11.4, 0, 4.7), ax, (.9, 1.7, 1.), IRON, .3, .7) for sd in (-1, 1)]
    for k in range(3):                                                                                              # boards, a little wider towards the top
        h = 7.6+k*2.95; o = k*.5
        for sd in (-1, 1): boxes(q(0, sd*(5.4+o), h), ax, (10.1+o, .55, 1.4), WOOD, .2, R.uniform(.35, .75)); boxes(q(sd*(9.9+o), 0, h), ax, (.55, 5.3+o, 1.4), WOOD, .2, R.uniform(.35, .75))
    for su in (-1, 1):
        for sv in (-1, 1): beam(q(su*10.1, sv*5.9, 5.6), q(su*11.4, sv*7.1, 15.4), 1.5, 1.5, IRON, tone=.7)
    for u in (-3.6, 3.6): [beam(q(u, sv*6.1, 5.4), q(u, sv*7.1, 15.2), 1.2, .5, IRON, up=ax[1], tone=.8) for sv in (-1, 1)]
    for sd in (-1, 1): beam(q(-11.6, sd*7., 15.2), q(11.6, sd*7., 15.2), 1.1, 1., IRON, tone=.85); beam(q(sd*11.3, -7, 15.2), q(sd*11.3, 7, 15.2), 1.1, 1., IRON, tone=.85)
    boxes(q(0, 0, 12.4), ax, (10.2, 5.6, .5), IRON, .1, .1)
    for _ in range(120): u, v = R.uniform(-9.6, 9.6), R.uniform(-5.4, 5.4); COAL.put(BARE[R.integers(0, len(BARE))], q(u, v, 12.4+4.4*(1-(u/11)**2)*(1-(v/7)**2)-.8+R.uniform(-.5, .5)), R.uniform(1., 2.1), .8, IRON)
def crate(x, y, w, d, h, turn, z=0.): crate_at(x, y, here(x, y)+z, w, d, h, turn)
def coal_heap(x, y, r, n):
    z = here(x, y)
    for _ in range(n): a, d = R.random()*6.3, R.random()**.6*r; COAL.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(a)*d, y+math.sin(a)*d*.62, z+max(0, (1-(d/r)**1.4)*r*.5)-.5), R.uniform(1., 2.2), .8, IRON)
def bucket(x, y):
    c = P(x, y, here(x, y)); lathe(c, [(0, .5), (2.6, .5), (2.5, 0), (3.4, 5.6), (3.65, 5.7), (3.65, 6.1), (3.2, 6.1), (2.5, 1.2), (0, 1.2)], STEEL, 18, tone=.15); [lathe(c+(0, 0, h), [(r, 0), (r+.25, .05), (r+.25, .6), (r, .65)], IRON, 18, tone=.7) for h, r in ((1.2, 2.72), (4.2, 3.2))]; q = [c+(math.cos(t)*3.7, .4+math.sin(t)*2.6, 5.8+math.sin(t)*1.1) for t in np.linspace(0, math.pi, 9)]; [beam(a, b, .35, .35, IRON) for a, b in zip(q, q[1:])]
def shovel(foot, top): f, t = np.asarray(foot, float), np.asarray(top, float); d = unit(t-f); s = unit(np.cross(d, (0, 1, 0))); ax = np.stack([s, d, np.cross(s, d)]); beam(f+d*4.6, t, .85, .85, tone=.7); boxes(f+d*2.6, ax, (2., 2.6, .28), STEEL, .25, .4); beam(t-s*1.5, t+s*1.5, .8, .8, tone=.6)
def pickaxe(foot, top):
    f, t = np.asarray(foot, float), np.asarray(top, float); d = unit(t-f); s = unit(np.cross(d, (0, 1, 0))); beam(f, t, .95, .95, tone=.65); c = t-d*1.; q = [c+s*(math.sin(a)*9.6)+d*(math.cos(a)*9.6-9.6) for a in np.linspace(-.72, .72, 8)]; [beam(a, b, g, 1., STEEL, up=(0, 1, 0), tone=.45) for a, b, g in zip(q, q[1:], (.5, .8, 1.1, 1.4, 1.1, .8, .5))]
def rope_coil(x, y, z=0.):
    for k in range(4): c = P(x, y, here(x, y)+z+.6+k*1.05); r = 3.4+R.uniform(-.25, .25); q = [c+(math.cos(t)*r, math.sin(t)*r, 0) for t in np.linspace(0, 2*math.pi, 17)]; [beam(a, b, 1.1, 1.1, PLASTER, tone=R.uniform(.3, .5)) for a, b in zip(q, q[1:])]
def slab(ratio, worn_=True):
    bm = bmesh.new(); k = R.integers(4, 7); a0 = R.random()*6; sq = R.uniform(.72, 1)
    for z, r in ((0, 1), (.75, 1), (1, .84)):
        for j in range(k): an = a0+(j+R.uniform(-.28, .28))*2*math.pi/k; q = r*R.uniform(.84, 1.1); bm.verts.new((math.cos(an)*q, math.sin(an)*q*sq, z*ratio))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.16, verts=bm.verts[:], edges=bm.edges[:]); worn = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.055, segments=1, affect='EDGES', clamp_overlap=True)['faces']) if worn_ else set(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); T, S = [], []
    for f in bm.faces:
        if f.normal.z < -.6: continue
        v = [np.array(q.co[:]) for q in f.verts]; r = R.random(); [(T.append((v[0], v[i+1], v[i+2])), S.append((0, float(f in worn), r))) for i in range(len(v)-2)]
    bm.free(); return np.array(T, np.float32), np.full(len(T), STONE, np.uint8), np.array(S, np.float32)
