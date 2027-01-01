"""What Figaro Castle is made of: courses of cut stone, round towers with a fan in the top, battlements on corbels, floors of broken slabs, steel gates, bronze pipes, treads.  Used by castle_scene.py inside Blender.
x and y are pixels of the original map, z is up, 15 units are one metre.  Every stone is a box of its own."""
from town_kit import *
WALL, TRIM, SAND, SLAB, PALE, BRONZE, COBBLES, CLOTH, DARK, RED, GREEN = 0, 1, 5, 6, 7, 8, 9, 10, 12, 13, 15                              # the renderer has colours of its own for a desert, see DUNE in world.hlsl.  2 wood, 3 iron, 4 glass and 11 steel are as everywhere
I = np.eye(3)
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
def side(x0, y0, x1, y1): return Face(P(x0, y0), P(x1, y1))                                                          # a wall seen from outside, from its left end to its right one
def spans(u0, u1, a, b, holes):                                                                                       # what is left of a course beside doors and windows
    q = [(u0, u1)]
    for h0, h1, l, h in holes:
        if b > l+.3 and a < h-.3: q = [r for s, e in q for r in ((s, min(e, h0)), (max(s, h1), e)) if r[1]-r[0] > .8]
    return q
def wall(f, u0, u1, v0, v1, holes=(), h=5.3, big=0, kind=WALL, rough=.45):                                           # courses of cut stone; big: how many of the lowest courses are of great blocks
    C, H, v, j = [], [], v0, 0
    while v < v1-.5:
        k = h*(1.55 if j < big else 1); e = v1 if v1-(v+k) < 2.4 else v+k; out_ = 1.5 if j < big else 0
        for s0, s1 in spans(u0, u1, v, e, holes):
            x = s0-R.uniform(0, 6)
            while x < s1-.4:
                w = R.uniform(7, 13)*(1.4 if j < big else 1); y = s1 if s1-(x+w) < 3 else x+w; l = max(x, s0); C.append(((l+y)/2, (v+e)/2, out_+R.uniform(-rough, rough))); H.append(((y-l)/2-.17, (e-v)/2-.17, 1.7)); x = y
        for h0, h1, l, t in holes:                                                                                    # a course that a door cuts through only in part goes on above and below it
            for a, b in ((v, min(e, l)), (max(v, t), e)):
                if e > l+.3 and v < t-.3 and b-a > .7:
                    q = np.linspace(h0, h1, max(2, int((h1-h0)/11)+2)); [(C.append(((x+y)/2, (a+b)/2, out_+R.uniform(-rough, rough))), H.append(((y-x)/2-.17, (b-a)/2-.12, 1.7))) for x, y in zip(q, q[1:])]
        v = e; j += 1
    if not C: return
    C = np.array(C); boxes(f.o+np.outer(C[:, 0], f.u)+np.outer(C[:, 1], f.z)+np.outer(C[:, 2]-1.7, f.n), f.ax, np.array(H), kind, .42, None, .46)
    for s0, s1 in [(u0, u1)]:                                                                                         # the dark behind the joints
        todo = [(s0, s1, v0, v1)]
        for q in holes: todo = [r for a in todo for r in rest(a, q)]
        for a in todo: f.box(*a, -4, -1.5, DARK, .01, .4)
def rest(r, h):
    a0, a1, b0, b1 = r; c0, c1, d0, d1 = h
    if c0 >= a1 or c1 <= a0 or d0 >= b1 or d1 <= b0: return [r]
    return [q for q in ((a0, max(a0, c0), b0, b1), (min(a1, c1), a1, b0, b1), (max(a0, c0), min(a1, c1), b0, max(b0, d0)), (max(a0, c0), min(a1, c1), min(b1, d1), b1)) if q[1]-q[0] > .05 and q[3]-q[2] > .05]
def row(f, u0, u1, v0, v1, w0, w1, kind=TRIM, size=11., bevel=.45, gap=.14):                                         # one course of long stones: string courses, copings
    n = max(1, round((u1-u0)/size)); e = u0+(u1-u0)*(np.arange(n+1)+np.r_[0, R.uniform(-.16, .16, max(n-1, 0)), 0][:n+1])/n; c = (e[1:]+e[:-1])/2; boxes(f.o+np.outer(c, f.u)+f.z*(v0+v1)/2+f.n*(w0+w1)/2, f.ax, np.column_stack([np.diff(e)/2-gap, np.full(n, (v1-v0)/2-.05), np.full(n, (w1-w0)/2)]), kind, bevel, None, .4)
def battlement(f, z, u0=0., u1=None, corbels=True, pitch=16., first=None):                                            # what crowns a wall: corbels, a walk that stands out, merlons with a cap; inside three ribs on each of them, as in the original
    u1 = f.len if u1 is None else u1; L = u1-u0; at_ = lambda u, v, w: f.o+np.multiply.outer(u, f.u)+f.z*v+f.n*w
    if corbels:
        row(f, u0, u1, z-19.5, z-16.8, -1, 1.7, TRIM, 14); n = max(1, round(L/8)); c = u0+(np.arange(n)+.5)*L/n
        for a, b, w in ((-15.2, -11.6, 1.5), (-11.7, -8.1, 3.0), (-8.2, -4.6, 4.6)): boxes(at_(c, z+(a+b)/2, w/2-.8), f.ax, (1.55, (b-a)/2, w/2+.8), TRIM, .3, None, .3)
        f.box(u0, u1, z-15.4, z-4.4, -1.2, .1, DARK, .01, .5)
    row(f, u0, u1, z-4.7, z+1.6, -4.6, 5.2 if corbels else 2., TRIM, 12.); w1 = 4.5 if corbels else 1.4; n = max(1, int(round(L/pitch))); c = u0+(np.arange(n)+.5)*L/n; k = len(c)
    m = (w1-3.9)/2; hw = (w1+3.9)/2; boxes(at_(c, z+6.4, m), f.ax, (4.7, 4.9, hw), WALL, .55, None, .3); boxes(at_(c, z+11.9, m), f.ax, (5.6, .95, hw+.8), TRIM, .4, None, .3); boxes(at_(c, z+2.3, m), f.ax, (5.3, .8, hw+.5), TRIM, .3, None, .3)
    for d in (-3, 0, 3): boxes(at_(c+d, z+6.9, -4.3), f.ax, (.62, 4.0, .75), PALE, .22, None, .2); boxes(at_(c+d, z+6.9, w1+.1), f.ax, (.55, 3.2, .25), TRIM, .12, None, .2)
    q = u0+np.arange(1, n)*L/n; len(q) and boxes(at_(q, z+2.9, m), f.ax, (2.9, 1.5, hw-1.1), WALL, .4, None, .3)

def cells(x0, y0, x1, y1, s, jitter, seed, skip=None):                                                                # broken slabs that fit together: every stone is what lies nearer to its middle than to any other
    q = np.random.default_rng(seed); nx, ny = int((x1-x0)/s)+4, int((y1-y0)/s)+4; g = np.array([[(x0+(i-1.5+(j % 2)*.5+q.uniform(-jitter, jitter))*s, y0+(j-1.5+q.uniform(-jitter, jitter))*s) for i in range(nx)] for j in range(ny)]); r = []
    for j in range(1, ny-1):
        for i in range(1, nx-1):
            c = g[j, i]; p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            if skip is not None and skip(*c): continue
            for b in range(max(j-2, 0), min(j+3, ny)):
                for a in range(max(i-2, 0), min(i+3, nx)):
                    if (a, b) == (i, j) or not p: continue
                    d = g[b, a]-c; m = (g[b, a]+c)/2; o = []; e = [(u-m[0])*d[0]+(v-m[1])*d[1] for u, v in p]
                    for (u, v), k, (u2, v2), k2 in zip(p, e, p[1:]+p[:1], e[1:]+e[:1]):
                        if k <= 0: o.append((u, v))
                        if (k < 0 < k2) or (k2 < 0 < k): t = k/(k-k2); o.append((u+(u2-u)*t, v+(v2-v)*t))
                    p = o
            if len(p) > 2: r.append(np.array(p))
    return r
def floor(x0, y0, x1, y1, z, size, kind, jitter=.33, seed=0, skip=None, thick=1.1, uneven=.22, joint=.42):            # z: a height, or a function of the middle of a stone
    T, S = [], []; zz = z if callable(z) else (lambda x, y: z)
    for p in cells(x0, y0, x1, y1, size, jitter, seed, skip):
        c = p.mean(0); d = np.linalg.norm(p-c, axis=1); r = d.mean()
        if r < 1.1: continue
        lift = zz(*c)+R.uniform(-uneven, uneven); f = lambda k: c+(p-c)*np.maximum(1-k/np.maximum(d, .5), .1)[:, None]; a, b = f(joint), f(joint+.85); n = len(p); tone, own = R.uniform(.08, .92), R.random(); tilt = R.uniform(-.012, .012, 2)
        up = lambda q, h: np.array([P(u, v, h+(u-c[0])*tilt[0]+(v-c[1])*tilt[1]) for u, v in q]); lo, hi = up(a, lift-thick), up(b, lift); mid = P(*c, lift)
        for i in range(n): k = (i+1) % n; T += [(mid, hi[k], hi[i]), (hi[i], hi[k], lo[k]), (hi[i], lo[k], lo[i])]; S += [(tone, 0, own), (tone, 1, own), (tone, 1, own)]
    if not T: return
    t = np.array(T); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); t[n[:, 2] < 0] = t[n[:, 2] < 0][:, ::-1]; G.add(t, kind, np.array(S))
def base(x0, y0, x1, y1, z): boxes(P((x0+x1)/2, (y0+y1)/2, z-2.2), I, ((x1-x0)/2, (y1-y0)/2, 1.1), DARK, .01, .5)
def drift(x0, y0, x1, y1, z, seed, most=1.7, need=.56, toward=None):                                                  # sand that the wind has left on a floor.  toward: function that is larger where more of it lies
    x, y = np.meshgrid(np.linspace(x0, x1, int((x1-x0)/1.6)+2), np.linspace(y0, y1, int((y1-y0)/1.6)+2)); n = fbm(x*.030, y*.045, seed, 3)+.16*(fbm(x*.2, y*.2, seed+5, 2)-.5)+(0 if toward is None else toward(x, y)); h = np.clip((n-need)/.16, -.6, 1)*most; h = h-2.5*(np.minimum(np.minimum(x-x0, x1-x), np.minimum(y-y0, y1-y)) < .8); k = np.maximum(np.maximum(h[:-1, :-1], h[1:, 1:]), np.maximum(h[:-1, 1:], h[1:, :-1])) > 0
    was = G.part; sheet(np.stack([x-OX, OY-y, (z(x, y) if callable(z) else z)+h+.05], 2)[::-1], SAND, k[::-1], .5); G.part = was
def steps(x0, x1, y0, y1, z0, z1, n, cheeks=5., kind=TRIM):                                                           # from y0 (height z0) down to y1 (z1), towards us; two stones deep, worn in the middle
    d = (y1-y0)/n; h = (z0-z1)/n
    for i in range(n):                                                                                                 # every step: a riser that stands back, and over it a slab whose worn edge throws a shadow on it
        y = y0+d*(i+1); z = z0-h*i; g = Face(P(x0, y, 0), P(x1, y, 0)); t = min(1.5, h*.45); row(g, 0, x1-x0, z-t, z, -d-1.6, .9, kind, 13., .42, .12); row(g, 0, x1-x0, z-h-.6, z-t, -d, -.55, WALL, 9., .2, .1); g.box(0, x1-x0, z-h*2-4, z-t-.1, -d-1, -1.2, DARK, .01, .4)
def box_(x0, y0, x1, y1, z0, z1, kind, bevel=.3, tone=None): boxes(P((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), I, (abs(x1-x0)/2, abs(y1-y0)/2, (z1-z0)/2), kind, bevel, tone)

FANS = []
def fan(x, y, z, r, turn):                                                                                             # eight blades around a hub.  They are turned by the renderer, so nothing here may belong to another thing
    was = G.names[G.now]; i = len(FANS); FANS.append((x, y, z, turn)); G.name(f'fan {i}'); c = P(x, y, z); T, S = [], []
    for k in range(8):
        a = k*math.pi/4; e, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); up = np.array((0, 0, 1.)); q = []
        for rr, w, t in ((2.4, 1.5, .95), (r*.55, 3.0, .62), (r-1.0, 3.9, .40)): d = s*math.cos(t)+up*math.sin(t); q.append((c+e*rr-d*w, c+e*rr+d*w))
        for (a0, a1), (b0, b1) in zip(q, q[1:]):
            n = unit(np.cross(b0-a0, a1-a0)); n = n if n[2] > 0 else -n
            for g, w in ((.32, 0), (-.32, 1)): T += [(a0+n*g, b0+n*g, b1+n*g), (a0+n*g, b1+n*g, a1+n*g)]; S += [(.35+.3*(k % 2), 0, .5)]*2
            for u, v in ((a0, b0), (a1, b1)): T += [(u+n*.32, v+n*.32, v-n*.32), (u+n*.32, v-n*.32, u-n*.32)]; S += [(.9, 1, .5)]*2
    t = np.array(T); G.add(t, STEEL, np.array(S)); lathe(c, [(3.4, -2.4), (3.4, .8), (2.8, 1.9), (1.2, 2.5), (0, 2.6)], IRON, 14, tone=.7); [boxes(c+np.array((math.cos(a)*2.3, math.sin(a)*2.3, 1.6)), I, (.4, .4, .4), STEEL, .1, .8) for a in np.arange(4)*math.pi/2+.4]; G.name(was)
def tower(x, y, r, z1, z0=0., spin=0, windows=(), louvre=False, seed=None, inner=None, foot=True, crown=True, deep=60.):    # a round tower from z0 to z1.  windows: (direction in degrees, 270 = towards us, height of the sill, lit)
    c = P(x, y, 0); lathe(P(x, y, z0-deep), [(r-1.6, 0), (r-1.6, z1-z0+deep-3)], DARK, 24, tone=.4); H, C, A = [], [], []; v = z0-deep+(deep % 5.2); j = 0; full = 2*math.pi
    while v < z1-16:
        low = foot and v < z0+9; h = 5.2; rr = r+(1.3 if low else 0)+.9*max(0, 1-(v-z0)/90 if foot else 0); m = v+h/2; gaps = [(math.radians(d), 5.6/rr) for d, s, lit in windows if s-1.5 < m < s+16.6]+([(math.radians(270), 7.6/rr)] if louvre and z0+3 < m < z0+22 else [])
        if gaps: arcs = [(d+w, (gaps[i+1][0] if i+1 < len(gaps) else gaps[0][0]+full)-gaps[(i+1) % len(gaps)][1]) for i, (d, w) in enumerate(gaps)]
        else: a = (j % 2)*.5*8.2/rr+R.uniform(-.02, .02); arcs = [(a, a+full)]
        for a0, a1 in arcs:                                                                                            # stones from one opening to the next, those beside it long and short in turn
            n = max(2, round((a1-a0)*rr/8.2)); q = a0+(a1-a0)*np.arange(n+1)/n; q[1:-1] += (.22 if j % 2 else -.22)*(a1-a0)/n*(1 if gaps else 0)+R.uniform(-.06, .06, n-1)*(a1-a0)/n
            for a, b in zip(q, q[1:]): e = np.array((math.cos((a+b)/2), math.sin((a+b)/2), 0)); C.append(c+e*(rr-1.7+R.uniform(-.5, .4))+(0, 0, v+h/2)); H.append(((b-a)*rr/2-.12, 1.75, h/2-.16)); A.append(np.stack([np.array((-e[1], e[0], 0)), e, np.array((0, 0, 1.))]))
        v += h; j += 1
    boxes(np.array(C), np.array(A), np.array(H), WALL, .5, None, .46)
    ring_ = lambda n, rr, za, zb, hr, w, kind, off=0., tone=None, bevel=.4: boxes(np.array([c+(math.cos(a)*rr, math.sin(a)*rr, (za+zb)/2) for a in (np.arange(n)+off)*full/n]), np.array([[(-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0), (0, 0, 1)] for a in (np.arange(n)+off)*full/n]), (w, hr, (zb-za)/2), kind, bevel, tone, .32)
    for d, s, lit in windows:                                                                                          # a narrow window with a round top
        a = math.radians(d); e = np.array((math.cos(a), math.sin(a), 0)); u = np.array((-e[1], e[0], 0)); f = Face(c+e*(r-.4)-u*8*(1 if np.cross(u, (0, 0, 1))@e > 0 else -1), c+e*(r-.4)+u*8*(1 if np.cross(u, (0, 0, 1))@e > 0 else -1)); G.name('windows'); f.box(4.6, 11.4, s, s+14, -3.4, -2.8, GLASS if lit else DARK, .02, .5)
        if lit: G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .22), np.full(len(G.s[-1]), .8), np.ones(len(G.s[-1]))])
        for q in (8-4.4, 8+4.4): [f.box(q-1.25, q+1.25, s+k*3.7, s+k*3.7+3.5, -3.2, 1.0, TRIM, .3) for k in range(3)]
        for k in range(7): t = (k+.5)*math.pi/7; g = np.array((math.cos(t), math.sin(t))); p = f.p(8+g[0]*4.4, s+11.1+g[1]*4.4, -1.1); ux = f.u*g[0]+f.z*g[1]; boxes(p, np.stack([ux, np.cross(f.n, ux), f.n]), (1.35, 1.12, 2.1), TRIM, .3)
        f.box(1.6, 14.4, s-2.4, s-.1, -3.2, 1.9, TRIM, .4); f.box(7.6, 8.4, s, s+14, -2.8, -2.2, IRON, .1, .4); f.box(4.6, 11.4, s+6.2, s+7, -2.8, -2.2, IRON, .1, .4); G.name('towers')
    if louvre:                                                                                                         # where the engine below breathes in: a lintel and slats
        f = Face(P(x-8, y+r+.6), P(x+8, y+r+.6)); f.box(1.4, 14.6, z0+3, z0+20, -5, -2.6, DARK, .01, .3); f.box(-.4, 16.4, z0+20, z0+24, -4, 2.2, TRIM, .5); f.box(-.4, 16.4, z0+1.5, z0+4.6, -4, 1.8, TRIM, .5); [f.box(a, a+2.2, z0+4.5, z0+20, -4, 1., TRIM, .35) for a in (.2, 13.6)]; q = np.arange(z0+6, z0+19.5, 2.5); boxes(np.stack([f.p(8, v, -1.4) for v in q]), np.stack([f.u, unit(f.z*.75-f.n*.66), unit(f.n*.75+f.z*.66)]), (5.7, 1.25, .28), IRON, .08, None, .3)
    if not crown: return
    ring_(16, r+.5, z1-20.5, z1-17.8, 2., full*(r+1)/32-.12, TRIM); ring_(14, r+.6, z1-17, z1-12.5, 1.5, 1.6, TRIM); ring_(14, r+1.3, z1-12.6, z1-8.4, 2.2, 1.7, TRIM); lathe(P(x, y, z1-18), [(r-.6, 0), (r-.2, 12)], DARK, 24, tone=.5)
    ring_(15, r+1.0, z1-8.5, z1-3.6, 3., full*(r+3.4)/30-.12, TRIM); ring_(16, r+1.4, z1-3.7, z1+1.2, 2.6, full*(r+3.4)/32-.1, WALL, .5); ring_(8, r+1.4, z1+1.1, z1+9.4, 2.3, 4.6, WALL, .5, None, .6); ring_(8, r+1.4, z1+9.3, z1+11.2, 3.1, 5.4, TRIM, .5, None, .5); ring_(8, r+1.4, z1+1.0, z1+2.6, 2.1, 2.9, TRIM, 0., None, .4)
    zi = z1-7 if inner is None else inner; q = np.arange(24)*full/24
    if spin:                                                                                                           # an open shaft with a fan in it
        lathe(P(x, y, zi-26), [(0, 0), (r-1.7, 0), (r-1.7, 25)], DARK, 24, tone=.3); t = G.t[-1]; G.t[-1] = t[:, ::-1]; lathe(P(x, y, zi+3.4), [(r-1.4, 0), (r-1.2, 2.2), (r+.4, 2.6)], STEEL, 24, tone=.4); [boxes(P(x, y, zi-5), flat_ax(a), (r-1.5, .8, 1.), IRON, .2, .5) for a in (.5, .5+math.pi/2)]; lathe(P(x, y, zi-8), [(2.2, 0), (2.2, 8)], IRON, 10, tone=.5); fan(x, y, zi+1.4, r-1.6, spin)
    else: floor(x-r+1, y-r+1, x+r-1, y+r-1, zi+3, 7.5, SLAB, seed=int(x+y), skip=lambda a, b: math.hypot(a-x, b-y) > r-1.); lathe(P(x, y, zi), [(0, .5), (r, .5)], DARK, 20, tone=.5)

def plate(f, poly, w0, w1, kind, tone=.5):                                                                            # a flat piece of any outline (u, v)
    m = np.mean(poly, 0); n = len(poly); T = []
    for i in range(n): a, b = poly[i], poly[(i+1) % n]; T += [(f.p(*m, w1), f.p(*a, w1), f.p(*b, w1)), (f.p(*a, w1), f.p(*a, w0), f.p(*b, w0)), (f.p(*a, w1), f.p(*b, w0), f.p(*b, w1))]
    G.add(np.array(T), kind, (tone, 0, R.random()))
def along(f, pts, wd, w0, w1, kind, closed=False, tone=None):                                                        # a band that follows a line on a wall
    q = [np.array(p, float) for p in pts]; q = q+q[:1] if closed else q
    for a, b in zip(q, q[1:]): L = np.linalg.norm(b-a); d = (b-a)/L; ux = f.u*d[0]+f.z*d[1]; boxes(f.p(*((a+b)/2), (w0+w1)/2), np.stack([ux, np.cross(f.n, ux), f.n]), (L/2+wd*.3, wd/2, (w1-w0)/2), kind, min(wd, w1-w0)*.25, tone)
def bolts(f, pts, w, r=.55, kind=STEEL, tone=.7): p = np.array([f.p(u, v, w) for u, v in pts]); q = [p+f.u*a*r+f.z*b*r for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = p+f.n*r*.9; G.add(np.concatenate([np.stack([q[i], q[(i+1) % 4], top], 1) for i in range(4)]), kind, (tone, .6, .5))
def way_in(f, u, z, w, h, seed, deep=26., cloth=RED):                                                                             # the dark hall behind a door that can open: floor, side walls, a carpet that leads on
    reseed(seed); a, b = u-w/2-3, u+w/2+3; f.box(a, b, z-2, z, -deep, -.5, SLAB, .2, .4); [f.box(a, b, z-.1, z+.1, -deep*(k+1)/4, -deep*k/4-.3, SLAB, .1, R.uniform(.2, .8)) for k in range(4)]; f.box(a-2, a, z-2, z+h+4, -deep, -1, WALL, .1, .4); f.box(b, b+2, z-2, z+h+4, -deep, -1, WALL, .1, .4); f.box(a-2, b+2, z-2, z+h+5, -deep-2, -deep, DARK, .1, .3); f.box(a-2, b+2, z+h+3, z+h+5, -deep, -1, DARK, .1, .3); f.box(u-w*.3, u+w*.3, z+.1, z+.35, -deep, -.6, cloth, .05, .5)
def gate(f, u, z, w, h, parts, seed):                                                                                   # a double door of steel in a stone frame; each leaf turns on its own hinge
    was = G.part; way_in(f, u, z, w, h, seed); a, b = u-w/2, u+w/2
    for s in (-1, 1): [f.box(min(u+s*(w/2), u+s*(w/2+4.4)), max(u+s*(w/2), u+s*(w/2+4.4)), z+k*h/5+.1, z+(k+1)*h/5-.1, -5, 1.8+(k % 2)*.7, TRIM, .45) for k in range(5)]
    f.box(a-6.5, b+6.5, z+h, z+h+3.4, -5, 2.6, TRIM, .5); f.box(a-5, b+5, z+h+3.3, z+h+5.2, -4, 3.8, TRIM, .5)
    for s, p in zip((-1, 1), parts):
        G.part = p; e = u+s*w/2; i = u+s*.25; l, r = min(e, i), max(e, i); q = lambda x: i+s*x                          # q: counted from the middle of the gate
        f.box(l, r, z+.4, z+h-.2, -3.4, -2., STEEL, .15, .28)
        for c, d in ((0, 1.5), (w/2-2., w/2-.3)): f.box(min(q(c), q(d)), max(q(c), q(d)), z+.4, z+h-.2, -2.6, -1., PALE, .3, .5)
        for v in (z+.4, z+h*.46, z+h-2.2): f.box(l+.2, r-.2, v, v+1.9, -2.6, -1.1, PALE, .3, .45)
        for v0, v1 in ((z+3.6, z+h*.46-1.4), (z+h*.46+3.4, z+h-3.6)): m0, m1 = sorted((q(5.2), q(w/2-3.6))); f.box(m0, m1, v0, v1, -2.6, -1.7, IRON, .25, .7); along(f, [(m0+.8, v0+.8), (m1-.8, v0+.8), (m1-.8, v1-.8), (m0+.8, v1-.8)], .6, -1.8, -1.3, STEEL, True, .6); bolts(f, [(x, y) for x in (m0+1.9, m1-1.9) for y in (v0+1.9, v1-1.9)], -1.7, .5)
        f.box(min(q(1.6), q(3.6)), max(q(1.6), q(3.6)), z+h*.24, z+h*.80, -2.4, -.4, PALE, .4, .75); f.box(min(q(0), q(4.4)), max(q(0), q(4.4)), z+h*.47, z+h*.55, -2.2, 0, PALE, .35, .85); [f.box(min(q(w/2-.2), q(w/2-4.6)), max(q(w/2-.2), q(w/2-4.6)), v, v+1.5, -2.2, -.7, IRON, .25, .8) for v in (z+h*.2, z+h*.7)]
    G.part = was
def small_door(f, u, z, w, h, part, seed):                                                                             # an arched door of riveted steel with a porthole
    was = G.part; way_in(f, u, z, w, h, seed, 20, GREEN); r = w/2; arc = lambda k, n=9: [(u+math.cos(t)*k, z+h-r+math.sin(t)*k) for t in np.linspace(0, math.pi, n)]
    for s in (-1, 1): [f.box(min(u+s*r, u+s*(r+3.4)), max(u+s*r, u+s*(r+3.4)), z+k*(h-r)/4+.1, z+(k+1)*(h-r)/4-.1, -5, 1.4+(k % 2)*.6, TRIM, .4) for k in range(4)]
    for k in range(7): t = (k+.5)*math.pi/7; g = np.array((math.cos(t), math.sin(t))); ux = f.u*g[0]+f.z*g[1]; boxes(f.p(u+g[0]*(r+1.7), z+h-r+g[1]*(r+1.7), -1.7), np.stack([ux, np.cross(f.n, ux), f.n]), (1.8+(.7 if k == 3 else 0), (r+1.7)*math.pi/14-.1, 3.3), TRIM, .4)
    for s in (-1, 1): plate(f, [(u+s*(r+3.6), z+h-r), (u+s*(r+3.6), z+h+3.6), (u, z+h+3.6)]+[(u+s*math.cos(t)*(r+3.2), z+h-r+math.sin(t)*(r+3.2)) for t in np.linspace(math.pi/2, 0, 6)][::1], -3.4, -1.9, WALL)
    G.part = part; o = [(u-r+.3, z+.4), (u+r-.3, z+.4)]+arc(r-.3); plate(f, o, -3.6, -2.2, STEEL, .30); along(f, o, 1.2, -2.6, -1.5, PALE, True, .6); bolts(f, [(u+s*(r-2.6), z+3+k*3.1) for s in (-1, 1) for k in range(int((h-r)/3.1))]+arc(r-2.7, 7), -2.1, .5, PALE)
    f.box(u-r+1, u+r-1, z+h*.36, z+h*.36+1.6, -2.4, -1.5, PALE, .3, .5); c = f.p(u, z+h*.70, -2.3); lathe(c, [(3.3, 0), (3.3, 1.), (2.7, 1.3), (2.1, .6), (0, .5)], PALE, 16, f.n, .5); lathe(c, [(2., 1.), (0, 1.)], DARK, 12, f.n, .3); f.box(u+r-4.6, u+r-3.4, z+h*.44, z+h*.44+4, -2.2, -.7, IRON, .3, .8); G.part = was
def hatch(x, y, z, w=17., d=15.):                                                                                       # a way down through the roof: a pale rim, and steps that vanish in the dark
    for a, b, c, e in ((x-w/2-2.6, y-d/2-2.6, x+w/2+2.6, y-d/2), (x-w/2-2.6, y+d/2, x+w/2+2.6, y+d/2+2.6), (x-w/2-2.6, y-d/2, x-w/2, y+d/2), (x+w/2, y-d/2, x+w/2+2.6, y+d/2)): box_(a, b, c, e, z-2, z+2.4, PALE, .5)
    [box_(x-w/2+k*w/5, y-d/2, x-w/2+(k+1)*w/5+.2, y+d/2, z-22, z+.8-1.5-(4-k)*2.9, SLAB, .25, .75-.12*(4-k)) for k in range(5)]
def grating(x0, y0, x1, y1, z): box_(x0, y0, x1, y1, z-.6, z+.15, DARK, .02, .3); [box_(a-.45, y0, a+.45, y1, z, z+1., IRON, .15, .6) for a in np.arange(x0+1.5, x1, 2.6)]; [box_(x0, a-.35, x1, a+.35, z, z+.7, IRON, .1, .5) for a in np.arange(y0+3, y1, 5.)]; along_ = ((x0-1.4, y0-1.4, x1+1.4, y0), (x0-1.4, y1, x1+1.4, y1+1.4), (x0-1.4, y0, x0, y1), (x1, y0, x1+1.4, y1)); [box_(*q, z-1, z+1.5, STEEL, .3, .5) for q in along_]
def tube(pts, r, kind=BRONZE, seg=12, clamp=30., tone=.55):
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts, pts[1:]):
        L = np.linalg.norm(b-a); lathe(a, [(r, 0), (r, L)], kind, seg, b-a, tone); [lathe(a+unit(b-a)*(t-.9), [(r, 0), (r+.8, .15), (r+.8, 1.7), (r, 1.85)], kind, seg, b-a, .9) for t in np.arange(clamp*.5, L-1, clamp)]
    for p in pts[1:-1]: lathe(p, [(0, -r*1.25), (r*.9, -r*.88), (r*1.25, 0), (r*.9, r*.88), (0, r*1.25)], kind, seg, tone=.8)
def banner(f, u, v, w, h):                                                                                              # the blue banner over the gate with its knot of silver thread
    o = [(u-w/2, v), (u-w/2, v-h*.62), (u, v-h), (u+w/2, v-h*.62), (u+w/2, v)][::1]; o = [(u-w/2, v-h*.62), (u, v-h), (u+w/2, v-h*.62), (u+w/2, v), (u-w/2, v)]; plate(f, o, -.2, .9, CLOTH, .45); along(f, o, 1.1, .5, 1.5, PALE, True, .55); f.box(u-w/2-2, u+w/2+2, v-.4, v+1.6, -.5, 2.4, BRONZE, .4, .6)
    m = (u, v-h*.42); c = lambda a, b, r, n=16: [(a+math.cos(t)*r, b+math.sin(t)*r) for t in np.linspace(0, 2*math.pi, n+1)[:-1]]
    for a, b, r in ((0, 0, w*.17), (0, 0, w*.30), (-w*.20, w*.20, w*.11), (w*.20, w*.20, w*.11), (-w*.20, -w*.17, w*.11), (w*.20, -w*.17, w*.11), (0, -w*.38, w*.09)): along(f, c(m[0]+a, m[1]+b, r), .5, .8, 1.25, PALE, True, .6)
    for a, b in (((-.36, .33), (.30, -.33)), ((.36, .33), (-.30, -.33)), ((0, .36), (0, -.52)), ((-.40, 0), (.40, 0))): along(f, [(m[0]+a[0]*w, m[1]+a[1]*w), (m[0]+b[0]*w, m[1]+b[1]*w)], .45, .8, 1.15, PALE, False, .5)
def tread(x0, x1, y, w=15., h=19., z=-5.):                                                                             # a crawler track that runs from west to east: links around wheels
    r = h/2; c = z+r; L = x1-x0-2*r; around = 2*L+2*math.pi*r; n = int(around/4.2); C, A = [], []
    for k in range(n):
        s = k*around/n
        if s < L: p, a = (x0+r+s, c+r), 0.
        elif s < L+math.pi*r: a = -(s-L)/r; p = (x1-r+math.cos(math.pi/2+a)*r, c+math.sin(math.pi/2+a)*r)
        elif s < 2*L+math.pi*r: p, a = (x1-r-(s-L-math.pi*r), c-r), math.pi
        else: a = math.pi-(s-2*L-math.pi*r)/r; p = (x0+r+math.cos(math.pi/2+a)*r, c+math.sin(math.pi/2+a)*r)
        C.append(P(p[0], y, p[1])); A.append([(math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))])
    C, A = np.array(C), np.array(A, float); boxes(C, A, (1.75, w/2, .9), IRON, .3, None, .3); boxes(C+A[:, 2]*1.2, A, (.55, w/2-.6, .7), STEEL, .25, None, .3)
    for q in np.linspace(x0+r, x1-r, max(2, int(L/15)+1)): lathe(P(q, y+w/2-3, c), [(0, 0), (r-1.6, 0), (r-1.6, 2.4), (r-3, 2.8), (2.4, 2.2), (2.4, 3.4), (0, 3.4)], IRON, 18, (0, -1, 0), .6)
    box_(x0+r, y-w/2+2, x1-r, y+w/2-3.4, c-3, c+3, DARK, .3, .4)
def truss(f, u0, u1, v0, v1, w0, w1, n):                                                                               # an iron lattice, as under the bridges
    f.box(u0, u1, v0, v0+2, w0, w1, IRON, .3, .6); f.box(u0, u1, v1-2, v1, w0, w1, IRON, .3, .6); d = (u1-u0)/n
    for k in range(n): a = u0+k*d; f.bar((a, v0+1.6), (a+d, v1-1.6), 1.2, w0+.6, w1-.4, STEEL); f.bar((a, v1-1.6), (a+d, v0+1.6), 1.2, w0+.2, w1-.9, STEEL); f.box(a-.8, a+.8, v0, v1, w0, w1+.2, IRON, .25, .7)
