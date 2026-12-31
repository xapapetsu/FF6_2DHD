"""The building kit for Narshe town: worn boxes, turned things, broken stones, timber-framed walls, snowy roofs, windows, boilers.  Sizes are real, 15 units are one metre.  Used by town_scene.py inside Blender."""
import bmesh, json, math, os, struct, sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); PLACE = os.environ.get('PLACE', 'town'); exec(f'from {PLACE}_levels import *')                       # which part of Narshe: town_levels.py or upper_levels.py
out = sys.argv[sys.argv.index('--')+1]
R = np.random.default_rng(11); PITCH, FOV, TALL = 42, 24, 240; M = np.load(out+'/masks.npz'); PAD = int(M['pad']); OX, OY = [int(v) for v in M['mid']] if 'mid' in M.files else (512, 512); mask = {k: M[k] for k in M.files if k not in ('pad', 'mid')}; M = np.load(out+'/fields.npz'); mask.update({k: M[k] for k in M.files})
STONE, COBBLE, WOOD, IRON, GLASS, SNOW, SLATE, PLASTER, BRASS, PAVING, PAINT, STEEL = range(12)
def at(k, x, y): m = mask[k]; return m[np.clip((np.asarray(y)+PAD).astype(int), 0, m.shape[0]-1), np.clip((np.asarray(x)+PAD).astype(int), 0, m.shape[1]-1)]
P = lambda x, y, z=0.: np.array((x-OX, OY-y, z), float); unit = lambda v: np.asarray(v, float)/np.linalg.norm(v)
def value(x, y, seed):
    xi, yi = np.floor(x), np.floor(y); f, g = x-xi, y-yi; u, v = f*f*(3-2*f), g*g*(3-2*g); h = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def fbm(x, y, seed, n=3): return sum(value(x*2**i, y*2**i, seed+i)*.5**i for i in range(n))/sum(.5**i for i in range(n))
smooth = lambda t: (lambda q: q*q*(3-2*q))(np.clip(t, 0, 1))

# ---- everything ends up as triangles with a material, three shades and the name of the thing they belong to
class Store:
    def __init__(s): s.t, s.k, s.s, s.g, s.names, s.up, s.part = [], [], [], [], [], 0., 0; s.name('ground')                                                 # up: everything is built at 0 and lifted by this
    def name(s, n): s.names += [n]*(n not in s.names); s.now = s.names.index(n)
    def add(s, tri, kind, shade): n = len(tri); s.t.append((np.asarray(tri, float)+(0, 0, s.up)).astype(np.float32)); s.k.append(np.broadcast_to(np.asarray(kind, np.uint8)+np.uint8(16*s.part), n)); s.s.append(np.array(np.broadcast_to(np.asarray(shade, np.float32), (n, 3)))); s.g.append(np.full(n, s.now, np.int32))
    def all(s): s.t or s.add(np.zeros((0, 3, 3)), 0, .5); return np.concatenate(s.t), np.concatenate(s.k), np.concatenate(s.s), np.concatenate(s.g)
G = Store()
# a box with worn edges, thousands at a time
SIGN = np.array([(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], float); _t, _w, _p = [], [], []
def _quad(a, b, c, d, worn): _t.extend([(a, b, c), (a, c, d)]); _w.extend([worn]*2); _p.extend([(_p[-1] if _p else -1)+1]*2)
_v = lambda c, i: c*3+i; _c = lambda s: int((s[0]+1)*2+(s[1]+1)+(s[2]+1)/2)
for i in range(3):
    j, k = [q for q in range(3) if q != i]
    for sg in (-1, 1): q = []; [q.append(_v(_c([sg if e == i else (sj if e == j else sk) for e in range(3)]), i)) for sj, sk in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; _quad(*q, 0)
for k in range(3):
    i, j = [q for q in range(3) if q != k]
    for si in (-1, 1):
        for sj in (-1, 1): c0, c1 = [_c([si if e == i else sj if e == j else sk for e in range(3)]) for sk in (-1, 1)]; _quad(_v(c0, i), _v(c1, i), _v(c1, j), _v(c0, j), 1)
for c in range(8): _t.append((_v(c, 0), _v(c, 1), _v(c, 2))); _w.append(1); _p.append(_p[-1]+1)
BT, BW, BP = np.array(_t), np.array(_w, float), np.array(_p); _q = np.array([SIGN[c]*(1-.1*(1-np.eye(3)[i])) for c in range(8) for i in range(3)])[BT]; _f = (np.cross(_q[:, 1]-_q[:, 0], _q[:, 2]-_q[:, 0])*_q.mean(1)).sum(1) < 0; BT[_f] = BT[_f][:, ::-1]
def boxes(c, ax, half, kind, bevel=.18, tone=None, spread=.35):
    c, half = np.atleast_2d(np.asarray(c, float)), np.atleast_2d(np.asarray(half, float)); n = len(c); half = np.broadcast_to(half, (n, 3)); ax = np.broadcast_to(np.asarray(ax, float), (n, 3, 3)); ax = np.where((np.linalg.det(ax) < 0)[:, None, None]*np.array([1, 0, 0])[None, :, None] > 0, -ax, ax); bv = np.minimum(np.broadcast_to(np.asarray(bevel, float), n), half.min(1)*.6)
    loc = SIGN[None, :, None, :]*(half[:, None, None, :]-bv[:, None, None, None]*(1-np.eye(3))[None, None]); w = (loc.reshape(n, 24, 3) @ ax)+c[:, None]; t = np.broadcast_to(R.random(n)*spread*2+.5-spread if tone is None else np.asarray(tone, float), n)
    sh = np.stack([np.repeat(t[:, None], len(BT), 1), np.repeat(BW[None], n, 0), R.random((n, 26))[:, BP]], 2); G.add(w[:, BT].reshape(-1, 3, 3), kind, sh.reshape(-1, 3))
def beam(a, b, w, h, kind=WOOD, up=(0, 0, 1), tone=None, bevel=.22):                                                                           # w across, h along `up`
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; z = unit(d); x = np.cross(up, z); x = np.array((1., 0, 0)) if np.linalg.norm(x) < 1e-3 else unit(x); y = np.cross(z, x); boxes((a+b)/2, np.stack([x, y, z]), (w/2, h/2, np.linalg.norm(d)/2), kind, bevel, tone)
def lathe(c, prof, kind, seg=18, axis=(0, 0, 1), tone=.5, squash=1.):                                                                            # something turned: barrels, pipes, the boiler
    z = unit(axis); x = unit(np.cross((0, 1, 0) if abs(z[1]) < .9 else (1, 0, 0), z)); y = np.cross(z, x); an = np.arange(seg)*2*math.pi/seg; ring = np.array([np.asarray(c)+z*h+(np.outer(np.cos(an), x)+np.outer(np.sin(an), y)*squash)*r for r, h in prof]); a, b = ring[:-1], ring[1:]
    q = np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], 2).reshape(-1, 4, 3); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); t = t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-5]
    G.add(t, kind, np.column_stack([np.full(len(t), tone), np.zeros(len(t)), np.full(len(t), .5)]))
def sheet(q, kind, keep=None, tone=.5):                                                                                                          # q: rows x columns x 3
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; k = np.ones(a.shape[:2], bool) if keep is None else keep; t = np.concatenate([np.stack([a, b, c], 2)[k], np.stack([a, c, d], 2)[k]]); t = t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-6]
    G.add(t, kind, (tone, 0, .5))
def pad(c, rx, ry, h, rough=.12, ax=None):                                                                                                        # a cushion of snow
    an = np.arange(18)*2*math.pi/18; e = 1+rough*(R.random(18)-.5)*2; cx, sy = np.cos(an), np.sin(an); sq = lambda v: np.sign(v)*np.abs(v)**.72; rings = [np.column_stack([sq(cx)*rx*r*e, sq(sy)*ry*r*e, np.full(18, h*(1-r**3.2)-.35*(r > .99))]) for r in (1, .96, .85, .6, .3, .001)]; q = np.stack(rings); q = q @ (np.eye(3) if ax is None else np.asarray(ax, float))+np.asarray(c, float); q = np.concatenate([q, q[:, :1]], 1); sheet(q, SNOW, tone=R.uniform(.4, .65))

def cover(x0, y0, x1, y1, z, h, drop=()):                                                                                                         # snow lying on something flat: level in the middle, rounded at the rim
    x, y = np.meshgrid(np.linspace(x0, x1, int(x1-x0)+2), np.linspace(y0, y1, int(y1-y0)+2)); e = np.minimum(np.minimum(x-x0, x1-x), np.minimum(y-y0, y1-y))+.9*(fbm(x*.2, y*.2, 90, 2)-.5)*(np.minimum(x-x0, x1-x) > .5); sheet(np.stack([x-OX, OY-y, z+np.where(e > .02, h*(.75+.5*fbm(x*.09, y*.09, 91))*np.sqrt(np.clip(e/2.6, 0, 1)), -.3)], 2), SNOW)

# ---- broken stones for the crags, some with snow lying on top
def stone(ratio, cap):
    bm = bmesh.new(); k = R.integers(4, 7); a0 = R.random()*6; sq = R.uniform(.72, 1)
    for z, r in ((0, 1), (.5, 1.0), (.90, .93), (1, .80)):
        tilt = R.uniform(-.13, .13, 2) if z == 1 else (0, 0)
        for j in range(k): an = a0+(j+R.uniform(-.28, .28))*2*math.pi/k; q = r*R.uniform(.84, 1.1); x, y = math.cos(an)*q, math.sin(an)*q*sq; bm.verts.new((x, y, (z+x*tilt[0]+y*tilt[1])*ratio))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.16, verts=bm.verts[:], edges=bm.edges[:])
    top = max(bm.faces, key=lambda f: f.normal.z*f.calc_area() if f.normal.z > .8 else 0); rim = np.array([v.co[:] for v in top.verts]); e = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.055, segments=1, affect='EDGES', clamp_overlap=True); worn = set(e['faces']); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); T, K, S = [], [], []
    for f in bm.faces:
        v = [np.array(q.co[:]) for q in f.verts]; r = R.random()
        for i in range(len(v)-2): T.append((v[0], v[i+1], v[i+2])); K.append(STONE); S.append((0, float(f in worn), r))
    bm.free()
    if cap:                                                                                                                                      # follows the shape of the top, so it sits on the stone and does not float
        mid = rim.mean(0); an = np.arange(14)*2*math.pi/14; o = np.argsort(np.arctan2(*(rim-mid)[:, [1, 0]].T)); edge = np.interp(an, *(lambda a, d: (np.r_[a-2*math.pi, a, a+2*math.pi], np.r_[d, d, d]))(np.arctan2(*(rim-mid)[o][:, [1, 0]].T) % (2*math.pi), np.linalg.norm((rim-mid)[o][:, :2], axis=1))) if len(rim) > 2 else np.full(14, .6)
        n = unit(np.cross(rim[1]-rim[0], rim[2]-rim[0])); n = n*np.sign(n[2]); lift = lambda x, y: mid[2]-(n[0]*x+n[1]*y)/n[2]; rings = []
        for r, h in ((1.06, -.05), (1.04, .10), (.9, .19), (.6, .24), (.25, .26), (.001, .26)): x, y = np.cos(an)*edge*r, np.sin(an)*edge*r; rings.append(np.column_stack([x+mid[0], y+mid[1], lift(x, y)+h]))
        q = np.stack(rings); q = np.concatenate([q, q[:, :1]], 1); a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]
        for t in np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]): T.append(t); K.append(SNOW); S.append((.5, 0, .5))
    return np.array(T, np.float32), np.array(K, np.uint8), np.array(S, np.float32)
FAM = [(t, [stone(t, False) for i in range(16)]) for t in (.9, 1.3, 1.8)]; BARE = [stone(q, False) for q in (.6, .8, 1.) for _ in range(8)]
class Pile:                                                                                                                                      # stones that can still be moved
    def __init__(p): p.t, p.k, p.s = [], [], []
    def put(p, st, pos, r, tilt=.08, kind=None):
        t, k, s = st; m = Matrix.Rotation(R.uniform(-tilt, tilt), 3, 'X') @ Matrix.Rotation(R.uniform(-tilt, tilt), 3, 'Y') @ Matrix.Rotation(R.random()*6.3, 3, 'Z'); s = s.copy(); s[k == STONE, 0] = R.random(); p.t.append((t*r @ np.array(m).T+np.asarray(pos)+(0, 0, G.up)).astype(np.float32)); p.k.append(k if kind is None else np.full_like(k, kind)); p.s.append(s)

# ---- walls are described in their own flat space: u along, v up, w outward
class Face:
    def __init__(f, a, b, back=0): f.o = np.asarray(a, float); f.u = unit(np.asarray(b, float)-f.o); f.z = np.array((0., 0, 1)); f.n = np.cross(f.u, f.z); f.o = f.o-f.n*back; f.len = float(np.linalg.norm(np.asarray(b, float)-np.asarray(a, float))); f.ax = np.stack([f.u, f.z, f.n])
    def p(f, u, v, w=0.): return f.o+f.u*u+f.z*v+f.n*w
    def box(f, u0, u1, v0, v1, w0, w1, kind, bevel=.2, tone=None): boxes(f.p((u0+u1)/2, (v0+v1)/2, (w0+w1)/2), f.ax, ((u1-u0)/2, (v1-v0)/2, (w1-w0)/2), kind, bevel, tone)
    def bar(f, a, b, wd, w0, w1, kind=WOOD): d = unit(np.array(b, float)-a); x = f.u*d[0]+f.z*d[1]; y = np.cross(f.n, x); boxes(f.p((a[0]+b[0])/2, (a[1]+b[1])/2, (w0+w1)/2), np.stack([x, y, f.n]), (math.dist(a, b)/2, wd/2, (w1-w0)/2), kind)
class Lamps(list):
    def append(s, l): list.append(s, (np.asarray(l[0], float)+(0, 0, G.up), l[1]))
lamps = Lamps()
def masonry(f, u0, u1, v0, v1, arch=None, w=.9, h=5.2):                                                                                            # courses of cut stone; arch = (middle, spring height, radius)
    k = max(1, round((v1-v0)/h)); h = (v1-v0)/k; C, H = [], []
    for j in range(k):
        a, b = v0+j*h, v0+(j+1)*h; spans = [(u0, u1)]
        if arch and a < arch[1]+arch[2]+5.5: q = arch[2]+5.2; hw = q if a <= arch[1] else math.sqrt(max(q*q-(a-arch[1])**2, 0)); spans = [(u0, arch[0]-hw), (arch[0]+hw, u1)] if hw > 0 else spans
        for s0, s1 in spans:
            x = s0-(R.uniform(2, 6) if j % 2 else 0)
            while x < s1-.5:
                e = x+R.uniform(7, 13); e = s1 if e > s1-3 else e; l = max(x, s0); C.append(f.p((l+e)/2, (a+b)/2, w/2-1.4+R.uniform(-.25, .25))); H.append(((e-l)/2-.14, h/2-.14, 1.4+w/2)); x = e
    boxes(np.array(C), f.ax, np.array(H), COBBLE, .35, None, .42)
    if arch:
        n = 13; sp = arch[1]; r = arch[2]
        for j in range(n): t = (j+.5)*math.pi/n; d = np.array((math.cos(t), math.sin(t))); c = np.array((arch[0], sp))+d*(r+2.7); x = f.u*d[0]+f.z*d[1]; boxes(f.p(c[0], c[1], .4), np.stack([x, np.cross(f.n, x), f.n]), (2.6+(.9 if j == n//2 else 0), (r+2.7)*math.pi/n/2-.12, 2.3), COBBLE, .35, R.uniform(.45, .85))
        for sd in (-1, 1):
            for j in range(4): boxes(f.p(arch[0]+sd*(r+2.7), sp*(j+.5)/4, .4), f.ax, (2.6+(.7 if j % 2 else 0), sp/8-.12, 2.3), COBBLE, .35, R.uniform(.4, .8))
def window(f, c, v, w, h, lit, shutters=True, panes=(2, 3)):
    f.box(c-w/2, c+w/2, v, v+h, -.4, .25, GLASS if lit else IRON, .05, (R.uniform(.16, .26) if lit else .2)); G.s[-1] = np.column_stack([G.s[-1][:, 0], np.full(len(G.s[-1]), R.uniform(.3, 1)), np.ones(len(G.s[-1]))]) if lit else G.s[-1]
    for a, b, c_, d in ((c-w/2-1.5, c-w/2, v-.2, v+h+.2), (c+w/2, c+w/2+1.5, v-.2, v+h+.2)): f.box(a, b, c_, d, -.4, 1.5, WOOD, tone=.25)
    f.box(c-w/2-2.2, c+w/2+2.2, v+h, v+h+1.7, -.4, 1.9, WOOD, tone=.3); f.box(c-w/2-2.4, c+w/2+2.4, v-1.7, v, -.4, 2.6, WOOD, tone=.45)
    for i in range(1, panes[0]): x = c-w/2+w*i/panes[0]; f.box(x-.3, x+.3, v, v+h, .1, .8, WOOD, .08, .2)
    for i in range(1, panes[1]): y = v+h*i/panes[1]; f.box(c-w/2, c+w/2, y-.25, y+.25, .1, .7, WOOD, .08, .2)
    ax = np.stack([f.u, f.n, np.cross(f.u, f.n)*-1]); ax[2] = f.z; pad(f.p(c, v-.05, 1.5), w/2+2, 1.05, .95, .1, ax); pad(f.p(c, v+h+1.6, .9), w/2+1.9, .95, 1.1, .1, ax)
    if shutters:
        for sd in (-1, 1):
            x0 = c+sd*(w/2+1.7); x1 = x0+sd*w*.46; a, b = min(x0, x1), max(x0, x1)
            for i in range(3): f.box(a+(b-a)*i/3+.06, a+(b-a)*(i+1)/3-.06, v-.4, v+h+.3, .75, 1.35, WOOD, .1, R.uniform(.3, .6))
            for y in (v+h*.2, v+h*.8): f.box(a, b, y-.4, y+.4, 1.3, 1.65, WOOD, .08, .15)
    if lit: lamps.append((f.p(c, v+h*.5, 6), 2600.))
def door(f, c, w=13.5, h=30, lit=False):
    for i in range(5): f.box(c-w/2+w*i/5+.05, c-w/2+w*(i+1)/5-.05, .8, h, -.4, .45, WOOD, .12, R.uniform(.55, .9))
    for y in (6, 14.5): f.box(c-w/2, c+w/2-2, y-.7, y+.7, .3, .85, IRON, .1, 1.)
    f.box(c-3.6, c+3.6, 18, 25.5, .2, .6, GLASS if lit else IRON, .05, .2)
    for a, b, d, e in ((c-4.4, c-3.6, 17.2, 26.3), (c+3.6, c+4.4, 17.2, 26.3), (c-4.4, c+4.4, 25.5, 26.4), (c-4.4, c+4.4, 17.1, 18), (c-.35, c+.35, 18, 25.5), (c-3.6, c+3.6, 21.5, 22.1)): f.box(a, b, d, e, .3, 1.05, WOOD, .08, .3)
    f.box(c-w/2-2.4, c-w/2, 0, h+.4, -.4, 1.8, WOOD, tone=.25); f.box(c+w/2, c+w/2+2.4, 0, h+.4, -.4, 1.8, WOOD, tone=.25); f.box(c-w/2-3.4, c+w/2+3.4, h+.4, h+3, -.4, 2.3, WOOD, tone=.35); lathe(f.p(c+w/2-2.2, 14, .5), [(0, 0), (.75, .1), (.75, .7), (0, .9)], BRASS, 10, f.n, .8)
def tool_sign(f, u, v):                                                                                                                              # the miners' sign: a pickaxe and a shovel crossed on a board
    for i in range(3): f.box(u-5.1, u+5.1, v-4.9+i*3.3+.05, v-4.9+(i+1)*3.3-.05, 1., 1.7, PAINT, .15, R.uniform(.35, .65))
    for y0, y1 in ((v-5.6, v-4.8), (v+4.9, v+5.7)): f.box(u-5.5, u+5.5, y0, y1, .8, 2.2, WOOD, .15, .3)
    for sd in (-1, 1): f.box(u+sd*5.2-.4, u+sd*5.2+.4, v-5.6, v+5.7, .8, 2.2, WOOD, .15, .3)
    q = lambda x, y: (u+x, v+y); f.bar(q(-3.7, -3.6), q(3.1, 3.3), .75, 1.7, 2.4, WOOD); f.bar(q(3.6, -3.4), q(-3.3, 3.1), .75, 2.1, 2.8, WOOD)                 # handles
    arc = [q(3.1+math.cos(t)*4.4-3.1, 3.3+math.sin(t)*4.4-3.1) for t in np.linspace(math.radians(45-52), math.radians(45+52), 8)]                               # the curved head of the pick
    for i, (a, b) in enumerate(zip(arc, arc[1:])): f.bar(a, b, (.55, .85, 1.1, 1.25, 1.1, .85, .55)[i], 1.8, 2.9, STEEL); G.s[-1][:, 0] = .6
    c = q(-3.5, 3.3); d = math.pi*.75; ax = np.stack([f.u*math.cos(d)+f.z*math.sin(d), np.cross(f.n, f.u*math.cos(d)+f.z*math.sin(d)), f.n]); boxes(f.p(c[0], c[1], 2.5), ax, (1.9, 1.45, .35), STEEL, .3, .6); f.bar(q(2.9, -4.1), q(4.3, -2.7), .7, 2.1, 2.8, WOOD)      # blade and grip of the shovel
    pad(f.p(u, v+5.6, 1.5), 5.4, 1., 1.)
def braces(f, u0, u1, v0, v1, flip): a, b = ((u0, v0), (u1, v1)) if not flip else ((u1, v0), (u0, v1)); f.bar(a, b, 1.9, -.3, .75)
def framed(f, v0, v1, holes=(), step=11, rail=True, first=2.6):                                                                                    # timber frame with plaster between; holes = (middle, half width) of doors and windows
    L = f.len; f.box(0, L, v0, v1, -3, -.15, PLASTER, .1, .4); f.box(-.3, L+.3, v0, v0+2.4, -.5, 1.25, WOOD, tone=.3); f.box(-.3, L+.3, v1-2.4, v1, -.5, 1.25, WOOD, tone=.3); n = max(1, round(L/step)); us = [u for u in np.linspace(first/2, L-first/2, n+1) if not any(abs(u-c) < h+1.4 for c, h in holes)]
    for c, h in holes: us += [q for q in (c-h-1.4, c+h+1.4) if 2 < q < L-2 and min((abs(q-u) for u in us), default=9) > 2.6]
    us = sorted(us); mid = (v0+v1)/2
    for u in us: f.box(u-1.2, u+1.2, v0+2, v1-2, -.5, 1., WOOD, tone=R.uniform(.2, .5))
    for i, (a, b) in enumerate(zip(us, us[1:])):
        clear = not any(a < c < b for c, h in holes); f.box(a+1, b-1, v0+2, v1-2, -.4, R.uniform(-.02, .12), PLASTER, .1, R.uniform(.25, .75))
        if clear and rail: f.box(a+1, b-1, mid-.9, mid+.9, -.5, .8, WOOD, tone=R.uniform(.2, .5))
        if clear and (i in (0, len(us)-2)): braces(f, a+1.1, b-1.1, mid+.8, v1-2.2, i == 0); braces(f, a+1.1, b-1.1, v0+2.2, mid-.8, i != 0)
def gable(f, v0, rise):                                                                                                                            # the triangle under a roof
    L = f.len; m = L/2; tri = np.array([f.p(0, v0, -.15), f.p(L, v0, -.15), f.p(m, v0+rise, -.15)]); G.add(tri[None], PLASTER, (.45, 0, .5)); G.add(np.array([f.p(0, v0, -3), f.p(L, v0, -3), f.p(m, v0+rise, -3)])[None], PLASTER, (.3, 0, .5))
    f.bar((0, v0+.6), (m, v0+rise-.4), 2.4, -.4, 1.2); f.bar((L, v0+.6), (m, v0+rise-.4), 2.4, -.4, 1.2); f.box(m-1.1, m+1.1, v0+.5, v0+rise-2, -.4, 1., WOOD, tone=.3); k = .42; f.box(L*k/2+1, L-L*k/2-1, v0+rise*k-1, v0+rise*k+1, -.4, 1.05, WOOD, tone=.35); f.bar((m*.52, v0+.8), (m-.8, v0+rise*k-1), 1.6, -.4, .8); f.bar((L-m*.52, v0+.8), (m+.8, v0+rise*k-1), 1.6, -.4, .8)
ROOF = 1.15                                                                                                                                       # how finely the snow on a roof is made
def slope(e0, e1, r0, r1, eave=3.2, verge=2.4, snow=.62, seed=0, icicles=True, left=True, right=True):                                             # one side of a roof: overlapping slates, then snow that has partly slid off
    e0, e1, r0, r1 = [np.asarray(q, float) for q in (e0, e1, r0, r1)]; U = unit(e1-e0); up = r0-e0; up = up-U*(up@U); S = unit(up); N = np.cross(U, S); o = e0-S*eave-(U*verge if left else 0); L = np.linalg.norm(e1-e0)+verge*(left+right); D = np.linalg.norm(up)+eave; T = lambda u, v, n=0.: o+np.multiply.outer(u, U)+np.multiply.outer(v, S)+np.multiply.outer(n, N); ax = np.stack([U, S, N])
    boxes(T(L/2, D/2, -.8), ax, (L/2-.3, D/2, .55), WOOD, .1, .2); E = 4.1; a = math.atan(.62/E); tilt = np.stack([U, S*math.cos(a)-N*math.sin(a), N*math.cos(a)+S*math.sin(a)]); C, H = [], []
    for j in range(int(math.ceil(D/E))):
        x = -R.uniform(0, 4)
        while x < L-.4:
            e = x+R.uniform(3.4, 6.2); l, q = max(x, 0), min(e, L)
            if q-l > .8: ln = min(E*1.5, D-j*E+.8); C.append(T((l+q)/2, j*E+ln/2+R.uniform(-.35, .2), .35+R.uniform(0, .12))); H.append(((q-l)/2-.09, ln/2, .33))
            x = e
    boxes(np.array(C), tilt, np.array(H), SLATE, .12, None, .5)
    for u, on in ((.35, left), (L-.35, right)):
        if on: beam(T(u, -.4, -1.3), T(u, D+.3, -1.3), .9, 3., WOOD, N, .3)
    for u in np.arange(3, L-2, 7.6): beam(T(u, -.3, -1.9), T(u, eave+2, -1.9), 1.3, 1.5, WOOD, N, .25)
    g = ROOF; u, v = np.meshgrid(np.linspace(-.7, L+.7, int(L/g)+2), np.linspace(-1.1, D, int(D/g)+2)); c = fbm(u*.045+seed, v*.075, seed, 3)+.16*(v/D-.45)+(snow-.5)*.62; edge = np.minimum(v+1.1, np.where(u < L/2, u+.7 if left else 9, L+.7-u if right else 9)); h = np.clip((c-.47)*15, -1.6, 1)*(1.9+.8*fbm(u*.12, v*.12, seed+5)); h = np.where(h > 0, h*np.sqrt(np.clip(edge/1.8, 0, 1)), h)+.55-1.1*(edge < .05)
    q = T(u, v, h); low = np.maximum.reduce([h[:-1, :-1], h[1:, :-1], h[:-1, 1:], h[1:, 1:]]) > .3; sheet(q, SNOW, low, .55)
    if icicles:
        x = 1.
        while x < L-1:
            if value(np.array(x*.16), np.array(seed*3.1), 9) > .42: ln = R.uniform(1.2, 5.2)*(1 if R.random() < .7 else 1.5); lathe(T(x, -.75, .1), [(.05, -ln), (.24, -ln*.45), (.46, 0), (.1, .35)], SNOW, 6, (0, 0, 1), .30)
            x += R.uniform(.8, 2.6)
def ridge(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b-a); L = np.linalg.norm(b-a); x = np.arange(2.5, L-4, 4.); s = np.cross((0, 0, 1), d); boxes(a+np.outer(x+2, d)+(0, 0, .8), np.stack([d, s, (0, 0, 1)]), (1.95, 1.5, .6), SLATE, .2)
    u, t = np.meshgrid(np.linspace(-.4, L+.4, int(L/1.2)+2), np.linspace(-1, 1, 9)); h = (1.9+1.1*fbm(u*.09, u*0, 3))*np.sqrt(np.clip(1-t*t, 0, 1))*np.sqrt(np.clip(np.minimum(u+.4, L+.4-u)/2, 0, 1)); q = a+u[..., None]*d+t[..., None]*3.3*s; q[..., 2] += h-.9*np.abs(t)-1.9*np.abs(t)**6+.3; sheet(q, SNOW)                                       # its rims go down into the snow of both sides
def chimney(x, y, z0, z1, w=7):
    c = P(x, y); k = max(2, round((z1-z0)/3.2))
    for j in range(k):
        z = z0+(z1-z0)*(j+.5)/k
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m = R.uniform(-.8, .8); boxes(c+(a*w/4+(m if j % 2 else 0)*.4, b*w/4, z), np.eye(3), (w/4-.1, w/4-.1, (z1-z0)/k/2-.1), COBBLE, .3, None, .4)
    boxes(c+(0, 0, z1+.7), np.eye(3), (w/2+1, w/2+1, .8), COBBLE, .3, .6); lathe(c+(0, 0, z1+1.4), [(2.3, 0), (1.9, 5), (2.2, 5.2), (2.2, 6), (1.5, 6), (1.4, 3)], STONE, 12, tone=.8)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pad(c+(sx*w*.36, sy*w*.36, z1+1.4), 2., 2., 1.5)
# ---- things that stand about, all measured in real life (15 units are one metre)
I3 = np.eye(3); flat_ax = lambda t: np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)])
def crate_at(x, y, z, w, d, h, turn):
    ax = flat_ax(turn); c = P(x, y, z); q = lambda u, v, t: c+u*ax[0]+v*ax[1]+(0, 0, t); n = max(2, round(h/3.4))
    boxes(q(0, 0, h/2), ax, (w/2-.7, d/2-.7, h/2-.4), WOOD, .1, .1)
    for i in range(n):
        t = (i+.5)*h/n
        for sd in (-1, 1): boxes(q(0, sd*(d/2-.5), t), ax, (w/2-.2, .4, h/n/2-.12), WOOD, .14, R.uniform(.35, .85)); boxes(q(sd*(w/2-.5), 0, t), ax, (.4, d/2-.2, h/n/2-.12), WOOD, .14, R.uniform(.35, .85))
    k = max(3, round(d/3.2)); [boxes(q(0, -d/2+(i+.5)*d/k, h-.35), ax, (w/2-.1, d/k/2-.12, .4), WOOD, .14, R.uniform(.4, .9)) for i in range(k)]
    for su in (-1, 1):
        for sv in (-1, 1): boxes(q(su*(w/2-.9), sv*(d/2+.05), h/2), ax, (.9, .42, h/2), WOOD, .16, .3)
def strongbox(x, y, z, shut, open_):                                                                                       # a miner's strongbox of wood and blue steel. The lid is there twice, shut and open; the mod shows the right one
    q = lambda u, v, h: P(x+u, y-v, z+h); W2, D2, H2 = 6.9, 4.5, 6.2
    for sd in (-1, 1):
        for i in range(2): boxes(q(0, sd*(D2-.5), 1.6+i*2.9), I3, (W2-.3, .5, 1.4), WOOD, .16, R.uniform(.75, 1.)); boxes(q(sd*(W2-.5), 0, 1.6+i*2.9), I3, (.5, D2-.3, 1.4), WOOD, .16, R.uniform(.7, 1.))
    boxes(q(0, 0, .5), I3, (W2-.3, D2-.3, .4), WOOD, .1, .3); boxes(q(0, 0, 1.15), I3, (W2-.9, D2-.9, .25), IRON, .05, .1)
    for su in (-1, 1):
        for sv in (-1, 1): boxes(q(su*(W2-.35), sv*(D2-.35), H2/2), I3, (.95, .95, H2/2+.25), BRASS, .28, .05)
    for sv in (-1, 1): boxes(q(0, sv*(D2-.1), .8), I3, (W2-.9, .55, .7), IRON, .2, .8); boxes(q(0, sv*(D2-.1), H2-.5), I3, (W2-.9, .5, .55), IRON, .2, .9); [boxes(q(u, sv*(D2+.42), h), I3, (.3, .22, .3), BRASS, .1, .4) for u in (-W2+.4, W2-.4) for h in (1.3, H2-1.)]
    for su in (-1, 1): boxes(q(su*(W2-.1), 0, .8), I3, (.55, D2-.9, .7), IRON, .2, .8); boxes(q(su*(W2-.1), 0, H2-.5), I3, (.5, D2-.9, .55), IRON, .2, .9)
    def lid(turn):                                                                                                  # built shut around the hinge at the back edge, then turned
        c_, s_ = math.cos(turn), math.sin(turn); M = np.array([(1, 0, 0), (0, c_, -s_), (0, s_, c_)]); hinge = q(0, D2-.2, H2+.1); B = lambda c, half, kind, tone, a=0., bevel=.16: boxes(hinge+np.asarray(c, float) @ M.T, np.stack([(1., 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))]) @ M.T, half, kind, bevel, tone)
        n = 6; arc = lambda t, k=1.: (-(D2-.2)+math.cos(t)*D2*k, .4+math.sin(t)*3.4*k)
        for i in range(n):
            (ya, za), (yb, zb) = arc(math.pi*i/n), arc(math.pi*(i+1)/n); a = math.atan2(zb-za, yb-ya); l = math.hypot(yb-ya, zb-za)/2; mid = (0, (ya+yb)/2, (za+zb)/2); B(mid, (W2-.4, l+.05, .42), WOOD, R.uniform(.75, 1.), a); f = np.array([0, (ya+yb)/2+D2-.2, (za+zb)/2-.4]); f = f/np.linalg.norm(f)*.52      # the straps lie on the outside only
            for u in (-W2+.5, W2-.5): B(np.array((u, *mid[1:]))+f, (1., l+.16, .3), IRON, 1., a, .14)
            B(np.array(mid)+f, (.95, l+.16, .3), IRON, .9, a, .14)
        for sd in (-1, 1):
            for i in range(3): h = .5+i*1.1; hw = D2*math.sqrt(max(1-((h-.1)/3.4)**2, 0))-.2; B((sd*(W2-.7), -(D2-.2), h+.25), (.4, hw, .55), WOOD, .5)
        for v in (-2*D2+.35, 0): B((0, v+(.1 if v else -.1), .35), (W2-.2, .5, .5), IRON, .9)
        B((0, -2*D2+.1, -.5), (1.35, .55, 1.5), BRASS, .7); B((0, -2*D2-.35, -.7), (.32, .3, .5), IRON, .1)
    for p, turn in ((shut, 0.), (open_, -math.radians(102))): G.part = p; lid(turn); G.part = 0
def barrel(x, y, top=True):
    c = P(x, y, .2); H = 13.5; prof = lambda t: 4.3+1.*math.sin(math.pi*t); n = 14
    for j in range(n):                                                                                                                             # staves
        a0, a1 = [2*math.pi*(j+q)/n for q in (.03, .97)]; tone = R.uniform(.3, .8); zs = np.linspace(0, 1, 6); q = np.array([[c+(math.cos(a)*prof(t)*k, math.sin(a)*prof(t)*k, t*H) for a, k in ((a0, .96), (a0+.02, 1), (a1-.02, 1), (a1, .96))] for t in zs]); sheet(q, WOOD, tone=tone)
    for t in (.10, .30, .70, .90): lathe(c+(0, 0, t*H-.55), [(prof(t), 0), (prof(t)+.35, .05), (prof(t)+.35, 1.05), (prof(t), 1.1)], IRON, 22, tone=.6)
    lathe(c, [(prof(0), 0), (prof(1)-.1, H), (prof(1)-.9, H), (prof(1)-.9, H-1), (0, H-1)], WOOD, 18, tone=.35); pad(c+(0, 0, H-.35), 4.7, 4.7, 2.2) if top else None
def heap(x, y, r, kind, n=40):
    for _ in range(n): a, d = R.random()*6.3, R.random()**.6*r; z = max(0, (1-(d/r)**1.4)*r*.55); s = R.uniform(1.1, 2.1); ROCKS_SMALL.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(a)*d, y+math.sin(a)*d*.8, z-.3), s, .6, kind)
def grate(x0, y0, x1, y1):                                                                                                                          # iron grating, level with the street
    boxes(P((x0+x1)/2, (y0+y1)/2, -1.4), np.eye(3), ((x1-x0)/2, (y1-y0)/2, .3), IRON, .05, 0)
    for a, b, c, d in ((x0, y0, x1, y0+1.5), (x0, y1-1.5, x1, y1), (x0, y0, x0+1.5, y1), (x1-1.5, y0, x1, y1)): boxes(P((a+c)/2, (b+d)/2, -.1), np.eye(3), ((c-a)/2, (d-b)/2, .5), IRON, .12, .9)
    n = int((x1-x0-3)/2.05); xs = np.linspace(x0+1.5, x1-1.5, n+2)[1:-1]; boxes(np.array([P(x, (y0+y1)/2, -.2) for x in xs]), np.eye(3), (.42, (y1-y0)/2-1.2, .5), IRON, .1, .8); boxes(P((x0+x1)/2, (y0+y1)/2, -.45), np.eye(3), ((x1-x0)/2-1, .5, .5), IRON, .1, .6)
def lantern(p, power, chain=2.2):
    p = np.asarray(p, float)
    for z, w, h in ((2.6, 3.5, .7), (3.3, 2.2, .7), (-2.6, 3.1, .6)): boxes(p+(0, 0, z), np.eye(3), (w/2, w/2, h/2), IRON, .1)
    beam(p+(0, 0, 3.5), p+(0, 0, 3.5+chain), .4, .4, IRON); [beam(p+(a, b, -2.4), p+(a, b, 2.4), .34, .34, IRON) for a in (-1.25, 1.25) for b in (-1.25, 1.25)]; boxes(p, np.eye(3), (1.05, 1.05, 2.1), GLASS, .1, .85); G.s[-1] = np.column_stack([G.s[-1][:, 0], np.full(len(G.s[-1]), .3), np.zeros(len(G.s[-1]))]); pad(p+(0, 0, 3.6), 1.5, 1.5, .9); lamps.append((p, power))
def storm_lantern(c):                                                                                                                               # an iron storm lantern, a good half metre high, standing at c: the glass is bright only where the flame is
    lathe(c, [(0, 0), (2.8, 0), (2.8, .6), (2.3, 1), (2.3, 2), (1.5, 2.4)], IRON, 16, tone=.1)
    for lo, hi, bright in (((1.5, 2.3), (2.1, 3.1), .0), ((2.1, 3.1), (2.35, 3.9), .10), ((2.35, 3.9), (2.2, 5.1), .30), ((2.2, 5.1), (1.8, 5.9), .10), ((1.8, 5.9), (1.4, 6.5), .0)): lathe(c, [lo, hi], GLASS, 16, tone=.5); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), .5), np.zeros(len(G.s[-1]))])
    lathe(c, [(1.4, 6.4), (2.7, 6.5), (2.5, 7.1), (1.3, 7.9), (1.3, 8.6), (.6, 9.2), (0, 9.2)], IRON, 16, tone=.1)
    for k in range(4): t = k*math.pi/2+.4; q = [c+(math.cos(t)*a, math.sin(t)*a, b) for a, b in ((2.6, .5), (3, 3.2), (2.9, 5), (2.5, 6.7))]; [beam(a, b, .5, .5, IRON) for a, b in zip(q, q[1:])]
    h = [c+(math.cos(t)*3, .5, 5.4+math.sin(t)*6) for t in np.linspace(0, math.pi, 9)]; [beam(a, b, .36, .36, IRON) for a, b in zip(h, h[1:])]
def pipe(a, b, r=1.5):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); lathe(a, [(r, 0), (r, L)], BRASS, 14, d, .55)
    for t in np.arange(0, L+.1, max(L/max(1, round(L/17)), 1)): lathe(a+unit(d)*(min(t, L)-.7), [(r, 0), (r+.9, .05), (r+.9, 1.35), (r, 1.4)], BRASS, 14, d, .8)
def boiler(x, y, ends=None):                                                                                                                                  # the brass steam boiler: as tall as a tall man with its cap
    c = P(x, y); r = 8.6
    for a in (.7, 2.4, 3.9, 5.5): q = c+(math.cos(a)*6.6, math.sin(a)*6.6, 0); beam(q+(math.cos(a)*1.6, math.sin(a)*1.6, 0), q+(0, 0, 4), 1.7, 1.7, IRON)
    lathe(c, [(0, 2.6), (r-1.6, 2.6), (r-.2, 3.6), (r, 5), (r, 18), (r-.3, 19.6), (r-1.5, 22), (r-3.8, 24.2), (3.6, 25.2), (3.4, 26), (3.4, 29), (4.2, 29.3), (4.2, 30.2), (2.6, 31.2), (1.1, 32), (1.1, 33.4), (0, 33.8)], BRASS, 30, tone=.55)
    for z in (5.2, 17.6): lathe(c+(0, 0, z-.7), [(r, 0), (r+.55, .1), (r+.55, 1.3), (r, 1.4)], BRASS, 30, tone=.85); an = np.arange(20)*2*math.pi/20; boxes(np.array([c+(math.cos(a)*(r+.6), math.sin(a)*(r+.6), z) for a in an]), np.eye(3), (.32, .32, .32), BRASS, .15, .95)
    f = Face(c+(-4, -r+.4, 0), c+(4, -r+.4, 0)); f.box(-.4, 8.4, 4.4, 13.4, -1.5, 1., IRON, .3, .7); f.box(.9, 7.1, 5.6, 12.2, .6, 1.12, GLASS, .1, .13); G.s[-1] = np.column_stack([G.s[-1][:, 0], np.full(len(G.s[-1]), .05), np.ones(len(G.s[-1]))])
    for u in (2.1, 3.4, 4.7, 6.): f.box(u-.3, u+.3, 5.4, 12.4, 1., 1.7, IRON, .1, .5)
    f.box(-1.2, 9.2, 13.4, 14.4, -1, 1.6, IRON, .2, .6); f.box(.2, 7.8, 3.2, 4.4, -1, 2.6, IRON, .2, .5); g = c+(0, -r-.2, 17.2); lathe(g, [(0, 0), (1.9, 0), (1.9, .9), (1.4, .9), (1.4, .6), (0, .6)], BRASS, 14, (0, -1, 0), .9); lamps.append((c+(0, -r-7, 9), -2.0e4)); pad(c+(-1.5, 1.5, 21.6), 5.2, 4.6, 1.8)
    xe, yp, side = ends or (716, 878.6, 1); a = P(x+4*side, yp, 11.5); b = P(xe, yp, 11.5); pipe(a, b); pipe(b, b-(0, 0, 9.5)); valve(P(x+(xe-x)*.567, yp, 13))
    for q in (.367, .8) if abs(xe-x) > 30 else (): sx = x+(xe-x)*q; beam(P(sx, yp, 0), P(sx, yp, 10), 1.5, 1.5, IRON); boxes(P(sx, yp, 10), np.eye(3), (2.2, 1.6, .5), IRON)
def valve(v):                                                                                                                                      # the hand wheel on a pipe
    beam(v, v+(0, 0, 3), .9, .9, BRASS); an = np.arange(16)*2*math.pi/16
    [beam(v+(math.cos(t)*3.1, 0, 6+math.sin(t)*3.1), v+(math.cos(t+math.pi/8)*3.1, 0, 6+math.sin(t+math.pi/8)*3.1), .75, .75, BRASS, tone=.8) for t in an]; [beam(v+(0, 0, 6), v+(math.cos(t)*3, 0, 6+math.sin(t)*3), .5, .5, BRASS, (0, 1, 0)) for t in an[::4]]
def wheel(f, u, v, r=11.5, w=1.2):                                                                                                                  # the winch wheel that works the gate
    n = 20; q = lambda t, s: (u+math.cos(t)*s, v+math.sin(t)*s)
    for j in range(n): t0, t1 = 2*math.pi*j/n, 2*math.pi*(j+1)/n; f.bar(q(t0, r), q(t1, r), 1.7, w, w+2, BRASS); f.bar(q(t0, r*.62), q(t1, r*.62), 1.1, w+.3, w+1.5, BRASS); f.bar(q((t0+t1)/2, r+.6), q((t0+t1)/2, r+2.3), 1.5, w+.2, w+1.8, BRASS)
    for j in range(3): f.bar(q(j*math.pi/3+.3, -r), q(j*math.pi/3+.3, r), 1.6, w+.3, w+1.5, WOOD)
    lathe(f.p(u, v, 0), [(2.6, 0), (2.6, w+2.6), (1.4, w+3.4), (0, w+3.4)], IRON, 14, f.n, .8)
ROCKS, ROCKS_SMALL = Pile(), Pile()
def sun_sign(q, u, v, v0, v1):
    q.box(u-14, u+14, v0, v1, .6, 1.7, WOOD, .2, .35); c = (u, v)
    for j in range(12): t = j*math.pi/6; q.bar((c[0]+math.cos(t)*3.4, c[1]+math.sin(t)*3.4), (c[0]+math.cos(t)*(10.5 if j % 2 == 0 else 7.5)*(1 if abs(math.sin(t)) < .6 else .82), c[1]+math.sin(t)*(10.5 if j % 2 == 0 else 7.5)*.82), .9, 1.6, 2.4, BRASS)
    lathe(q.p(c[0], c[1], 1.6), [(0, 0), (3.2, 0), (3.2, 1), (2.2, 1.5), (0, 1.7)], BRASS, 18, q.n, .7)
