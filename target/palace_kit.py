"""The kit for the rooms inside Figaro Castle: walls of great cut stones with a pale frieze, columns of stone drums, balustrades, stairs that run along a wall, carpets, tapestries, torches, doors of steel, and the machines below.
Used by figaro_scene.py inside Blender, on top of the kits for the houses.  15 units are one metre.  Beside the plan's STYLE the renderer gives some materials the castle's own colours, see ROYAL in world.hlsl."""
from furniture import *
WALL, PALE, GATE, BLUE, SLAB, CLAY, GOLD = STONE, COBBLE, SNOW, SLATE, PAVING, BRICK, PAINT
TOP = 74.                                                                                                            # how high the walls are: 5 m

# ---- walls
def left_of(u0, u1, holes, v):                                                                                       # what is left of a course beside doors at height v
    out_ = [(u0, u1)]
    for a, b, c, d in holes:
        if c < v < d: out_ = [q for p in out_ for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1]-q[0] > .8]
    return out_
def band(f, v0, v1, w0, w1, kind=PALE, size=12., holes=(), u0=0., u1=None, bevel=.45, tone=None, gap=.12):          # one course of long stones
    for a, b in left_of(u0, f.len if u1 is None else u1, holes, (v0+v1)/2): n = max(1, round((b-a)/size)); [f.box(a+(b-a)*i/n+gap, a+(b-a)*(i+1)/n-gap, v0, v1, w0+R.uniform(-.1, .1), w1+R.uniform(-.12, .12), kind, bevel, R.uniform(.35, .85) if tone is None else tone) for i in range(n)]
def frieze(f, H, holes=(), u0=0., u1=None):                                                                          # what crowns every wall here: a string course, a row of blocks with the dark between them, a coping
    u1 = f.len if u1 is None else u1; band(f, H-13, H-10.4, -1, 1.7, PALE, 17, holes, u0, u1); f.box(u0, u1, H-10.4, H-4.4, -3, .2, IRON, .05, .05); n = max(1, round((u1-u0)/5.6))
    [f.box(u0+(u1-u0)*(i+.5)/n-1.6, u0+(u1-u0)*(i+.5)/n+1.6, H-10.4, H-4.4, -1, 2.9, PALE, .45, R.uniform(.35, .8)) for i in range(n)]; band(f, H-4.4, H, -5, 4.2, PALE, 12, (), u0, u1, .6)
def blocks_(f, v0, v1, holes=(), span=None, thick=7.): courses(f, v0, v1, h=7.2, wide=(10, 17), kind=WALL, holes=holes, span=span, thick=thick, bevel=.75, spread=.42)
def walls(pts, z, H=TOP, holes={}, crown_=True, corner=True):                                                         # an unbroken row of walls, from left to right as we look at it
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f = Face(P(*a, z), P(*b, z)); q = holes.get(i, []); blocks_(f, 5, H-13 if crown_ else H, q, thick=7. if f.len > 20 else 3.); band(f, 0, 3.6, -1, 2.6, PALE, 14, q); band(f, 3.6, 5.4, -1, 1.6, PALE, 19, q)
        if crown_: frieze(f, H, q)
    if corner: [slim(*p, z, H-10) for p in pts[1:-1]]
def slim(x, y, z, H, r=1.7): lathe(P(x, y, z), [(0, 0), (r*1.5, 0), (r*1.5, 3.4), (r*1.15, 4.4), (r, 5.4), (r, H*.5-1.4), (r*1.3, H*.5-.8), (r*1.3, H*.5+.8), (r, H*.5+1.4), (r, H-4), (r*1.5, H-2.4), (r*1.5, H), (0, H)], PALE, 12, tone=.7)      # the slim column in every corner
def flank(a, b, z, H=TOP, low=7., full=.22, end=.94, deep=8.):                                                        # a side wall that slopes down towards us under a coping; the end nearer to us is the lower one
    f = Face(P(*a, z), P(*b, z)); L = f.len; south = b[1] > a[1]; far = lambda v: 1. if v <= low else full+(end-full)*max(0, 1-(v-low)/(H-low)); span = lambda v: (0, L*far(v+3.4)) if south else (L*(1-far(v+3.4)), L); blocks_(f, 5, H-1, span=span, thick=deep)
    band(f, 0, 3.6, -1, 2.6, PALE, 14); band(f, 3.6, 5.4, -1, 1.6, PALE, 19); q = lambda t, v: f.p(t*L if south else L-t*L, v, -deep/2+.4)
    for (t0, v0), (t1, v1) in (((0, H-1.6), (full, H-1.6)), ((full, H-1.6), (end, low+.6)), ((end, low+.6), (1., low+.6))):
        n = max(1, round(math.hypot((t1-t0)*L, v1-v0)/12)); [beam(q(t0+(t1-t0)*i/n, v0+(v1-v0)*i/n), q(t0+(t1-t0)*(i+1)/n, v0+(v1-v0)*(i+1)/n), deep+2.4, 3.4, PALE, tone=R.uniform(.45, .8), bevel=.5) for i in range(n)]
def kerb(pts, z, h=3.4, deep=5.):                                                                                     # where the wall towards us is cut away: one course of pale stones
    for a, b in zip(pts, pts[1:]):
        f = Face(P(*b, z), P(*a, z)); n = max(1, round(f.len/12)); boxes(np.array([f.p(f.len*(i+.5)/n, h/2-3.2, -deep/2) for i in range(n)]), f.ax, (f.len/n/2-.1, h/2+3.2, deep/2), PALE, .6, None, .25)
def ground(rects, z=0., gaps=(), kinds=((SLAB, .80), (CLAY, .12), (WALL, .08)), low=3.4, deep=5., edge=True, side=()):  # slabs, and a kerb along their front edge.  gaps: from x to x, for ways out and stairs; side: (x, y from, y to) where stairs leave sideways
    G.name('floor'); [flags(*q, z, kinds) for q in rects]; G.name('kerbs'); xs = sorted({v for q in rects for v in (q[0], q[2])}); S = []
    if not edge: return
    for a, b in zip(xs, xs[1:]):
        y = [q[3] for q in rects if q[0] <= a and q[2] >= b]
        if y: S.append([a, b, max(y)]) if not S or S[-1][2] != max(y) or S[-1][1] != a else S[-1].__setitem__(1, b)
    for i, (a, b, y) in enumerate(S):
        x = a-2 if not i or S[i-1][1] != a else a
        for g0, g1 in sorted(g for g in gaps if g[1] > a and g[0] < b)+[(b+(2 if i == len(S)-1 else 0),)*2]: kerb([(x, y), (g0, y)], z, low, deep) if g0-x > 1 else None; x = max(x, g1)
        if i+1 < len(S) and S[i+1][0] == b:
            e = S[i+1][2]; v = [q for q in side if q[0] == b]; [kerb([(b, p), (b, q)], z, low, deep) for p, q in (((y, max(v[0][2], e)), (min(v[0][1], y), e)) if v and y > e else ((y, min(v[0][1], e)), (max(v[0][2], y), e)) if v else ((y, e),)) if (q-p)*(e-y) > 2]
def wayout(x, y, z=0., w=10.5, L=17, light=0.):                                                                       # out of the room towards us: a strip of floor between two low walls, a worn threshold
    G.name('floor'); flags(x-w, y, x+w, y+L, z, ((SLAB, .8), (CLAY, .2))); G.name('kerbs')
    for q in (x-w-2, x+w+2): boxes(np.array([P(q, y+L*(i+.5)/2, z-.2) for i in range(2)]), I3, (2., L/4-.1, 3.2), PALE, .6, None, .25); boxes(P(q, y+1.2, z+3.6), I3, (2.7, 2.7, 4.4), PALE, .7, .8); boxes(P(q, y+1.2, z+8.6), I3, (3.1, 3.1, .8), PALE, .4, .9)
    boxes(P(x, y+L+1.4, z-1.), I3, (w+2, 1.6, 1.3), PALE, .5, .8)

# ---- steps and stairs
def steps(x0, x1, y0, y1, z0, z1, n=2, kind=PALE, nose=5.):                                                           # from y0 in the north (z0) down to y1 (z1), towards us
    s = (y1-y0-5)/max(n-1, 1); G.name('steps')
    for k in range(n):                                                                                               # k = 0 is the edge of the upper floor
        z = z0-(z0-z1)*k/n; a = y0-nose if k == 0 else y0+3+(k-1)*s; b = y0+3+k*s; m = max(1, round((x1-x0)/15)); off = R.uniform(-3, 3) if m > 1 else 0; e = [x0]+[x0+(x1-x0)*i/m+off for i in range(1, m)]+[x1]
        for p, q in zip(e, e[1:]): boxes(P((p+q)/2, (a-.6+b)/2, z-(z0-z1)/2-1.), I3, ((q-p)/2-.1, (b-a+.6)/2, (z0-z1)/2+1.), kind, .55, R.uniform(.45, .85))
def steps_side(x0, x1, y0, y1, z0, z1, n=2, kind=PALE):                                                               # sideways: z0 at x0, z1 at x1.  The stones of the higher side stand a little over the lower floor
    hi, lo = max(z0, z1), min(z0, z1); d = 1 if z1 > z0 else -1; x0 += 2.4*d; x1 += 2.4*d; G.name('steps'); m = max(1, round((y1-y0)/15))
    for k in range(n):
        z = hi-(hi-lo)*k/n; a, b = (x1, x0+(x1-x0)*k/n) if d > 0 else (x0, x1-(x1-x0)*k/n); a, b = min(a, b), max(a, b)
        for i in range(m): boxes(P((a+b)/2, y0+(y1-y0)*(i+.5)/m, (z+lo)/2-1), I3, ((b-a)/2, (y1-y0)/m/2-.1, (z-lo)/2+1), kind, .5, R.uniform(.45, .85))
def stairs(xa, xb, y, za, zb, w=16., under=None, rail=True, back_rail=False):                                         # along a wall: from xa (height za) to xb (zb), y = the middle.  under: down to which height there is wall below it
    n = max(2, round(abs(zb-za)/3.4)); dx = (xb-xa)/n; s = np.sign(xb-xa); u = zb > za; G.name('stairs'); lo = min(za, zb) if under is None else under; F = y+w/2
    for i in range(n):
        z = za+(zb-za)*((i+1)/n if u else i/n); x = xa+dx*(i+.5); m = y+R.uniform(-3, 3)
        for a, b in ((y-w/2, m), (m, F)): boxes(P(x, (a+b)/2, z-1.7), I3, (abs(dx)/2+.5, (b-a)/2-.08, 1.7), PALE, .45, R.uniform(.4, .85))
        boxes(P(x+(0 if u else -s*.2), y, z-5.2), I3, (abs(dx)/2, w/2-.9, 3.6), WALL, .2, .35)
    x0, x1 = min(xa, xb), max(xa, xb); f = north(x0, x1, F-1.2, lo); rises = (zb > za) == (xb > xa); top = lambda t: za+(zb-za)*(t if xb > xa else 1-t)-lo-4.
    def span(v):                                                                                                     # the masonry under the steps ends where they begin
        t = [q for q in np.linspace(0, 1, 41) if top(q) >= v]; return (min(t)*f.len, max(t)*f.len) if t else (0, 0)
    H = max(za, zb)-lo-2
    if H > 4: courses(f, 0, H, h=5.4, wide=(8, 13), kind=WALL, span=span, thick=2.4, bevel=.6, spread=.4)
    for yy, on in ((F-.9, rail), (y-w/2+.9, back_rail)):
        if on: balustrade([P(xa, yy, za), P(xb, yy, zb)], h=11.5, ends=(0, 0), step=4.4)
def newel(x, y, z, h=15., s=3.3, ball_=True):                                                                         # a square post of pale stone with a sunk field and a cap
    boxes(P(x, y, z+1.4), I3, (s+.9, s+.9, 1.6), PALE, .5, .7); boxes(P(x, y, z+h/2+.4), I3, (s, s, h/2-1), PALE, .55, .6); [boxes(P(x, y, z+h/2+.4)+np.array(d)*s, turned(0) if d[1] else turned(math.pi/2), (s-1.3, .18, h/2-3.4), WALL, .1, .2) for d in ((0, -1, 0), (-1, 0, 0), (1, 0, 0))]
    boxes(P(x, y, z+h), I3, (s+1., s+1., .9), PALE, .4, .85); boxes(P(x, y, z+h+2.2), I3, (s-.2, s-.2, 1.5), PALE, .6, .9); (ball(P(x, y, z+h+5.2), 2., PALE, .95) if ball_ else None)
def balustrade(pts, h=12.5, ends=(1, 1), step=4.7, posts=True, s=3.3):                                                       # pts in space.  ends: 1 = a post there
    p = [np.asarray(q, float) for q in pts]
    for i, q in enumerate(p):
        if posts and (0 < i < len(p)-1 or (i == 0 and ends[0]) or (i == len(p)-1 and ends[1])): newel(q[0]+OX, OY-q[1], q[2], h+2., s)
    for a, b in zip(p, p[1:]):
        L = np.linalg.norm((b-a)[:2]); n = max(1, round(L/step)); m = max(1, round(L/16)); [beam(a+(b-a)*i/m+(0, 0, v), a+(b-a)*(i+1)/m+(0, 0, v), wd, hh, PALE, tone=t, bevel=.4) for i in range(m) for v, wd, hh, t in ((h-.9, 4., 1.9, .92), (.7, 3.6, 1.6, .55))]
        for j in range(n): lathe(a+(b-a)*(j+.5)/n+(0, 0, 1.3), [(1.1, 0), (1.1, .5), (.55, 1.1), (1.3, 3.), (1.1, 4.4), (.5, 6.4), (.5, h-4.9), (1., h-4.1), (1., h-3.)], PALE, 9, tone=R.uniform(.5, .8))

# ---- columns
def drums(x, y, z, H, r=7.2, tone=.6):                                                                                # a column of round stones, every one with a belly
    lathe(P(x, y, z), [(0, 0), (r+2., 0), (r+2., 2.), (r+.9, 3.), (r+.9, 4.4), (0, 4.4)], PALE, 22, tone=.6); n = max(2, round((H-12)/6.4)); h = (H-12)/n
    for i in range(n): lathe(P(x, y, z+4.4+i*h), [(r*.90, 0), (r*.985, h*.2), (r, h*.5), (r*.985, h*.8), (r*.90, h)], WALL, 22, tone=min(1, max(0, tone+R.uniform(-.25, .25)))); G.s[-1][:, 1] = .25
    lathe(P(x, y, z+H-7.6), [(r*.9, 0), (r+.6, .5), (r+.6, 1.6), (r*.95, 2.1), (r+1.2, 4.2), (r+1.8, 5.), (r+1.8, 7.6), (0, 7.6)], PALE, 22, tone=.75)
def fluted(x, y, z, H, r=5.4):                                                                                        # a fluted column on a square foot, a square stone on its head
    for s, h0, h1 in ((r+2.6, 0, 3.2), (r+1.7, 3.2, 5.)): boxes(P(x, y, z+(h0+h1)/2), I3, (s, s, (h1-h0)/2), PALE, .5, .6)
    lathe(P(x, y, z+5), [(0, 0), (r+1.2, 0), (r+1.5, .8), (r+1.1, 1.7), (r+.3, 2.2), (0, 2.2)], PALE, 24, tone=.75); a = np.linspace(0, 2*math.pi, 16*6+1); rr = r*(1-.13*np.abs(np.cos(a*8))**.6); v = np.linspace(0, 1, 7); h = H-7.2-9; t = 1-.12*v**1.4
    q = np.stack([x-OX+np.outer(t, rr*np.cos(a)), OY-y+np.outer(t, rr*np.sin(a)), z+7.2+np.repeat(v[:, None]*h, a.size, 1)], 2); sheet(q, PALE, tone=.62); k = r*.88
    lathe(P(x, y, z+H-9), [(k, 0), (k+.9, .4), (k+.9, 1.2), (k+.1, 1.6), (k+.4, 3.), (k+2., 4.4), (0, 4.4)], PALE, 24, tone=.8); boxes(P(x, y, z+H-2.9), I3, (r+2., r+2., 1.7), PALE, .5, .85); boxes(P(x, y, z+H-.6), I3, (r+2.7, r+2.7, .8), PALE, .4, .95); None
def pilaster(f, u, H, w=5.): f.box(u-w/2-.8, u+w/2+.8, 0, 4.4, -1, 3.8, PALE, .5, .7); [f.box(u-w/2+R.uniform(-.1, .1), u+w/2+R.uniform(-.1, .1), 4.4+(H-9)*i/8+.08, 4.4+(H-9)*(i+1)/8-.08, -1, 2.9, PALE, .5, R.uniform(.45, .8)) for i in range(8)]; f.box(u-w/2-.8, u+w/2+.8, H-4.6, H-1.4, -1, 3.9, PALE, .5, .85)

# ---- doors and ways through a wall
def doorway_(f, u0, u1, h, v0=0., deep=5., key=True):                                                                  # a frame of pale stone around an opening in a wall
    n = max(2, round(h/8))
    for a, b, s in ((u0-3.4, u0, -1), (u1, u1+3.4, 1)): [f.box(a-(.8 if i % 2 and s < 0 else 0), b+(.8 if i % 2 and s > 0 else 0), v0+h*i/n+.08, v0+h*(i+1)/n-.08, -deep, 2.6, PALE, .5, R.uniform(.5, .85)) for i in range(n)]
    f.box(u0-4.6, u1+4.6, v0+h, v0+h+4.6, -deep, 3.1, PALE, .55, .75); f.box(u0-5.4, u1+5.4, v0+h+4.6, v0+h+6.4, -deep, 4., PALE, .45, .9)
    if key: f.box((u0+u1)/2-2.2, (u0+u1)/2+2.2, v0+h-.9, v0+h+5.6, -deep+.4, 4.3, PALE, .6, .95)
def passage(x0, x1, y, z, h=36., L=26., glow_=0., up_=0.):                                                            # what one sees through such an opening: a short way with a light in it.  up_: it climbs
    G.name('floor'); n = 4
    if up_: [boxes(P((x0+x1)/2, y-2-L*(i+.5)/n, z+up_*(i+.5)/n-3), I3, ((x1-x0)/2+1, L/n/2+.4, 3.), PALE, .4, R.uniform(.4, .7)) for i in range(n)]
    else: flags(x0-1, y-L, x1+1, y-.4, z, ((SLAB, .8), (CLAY, .2)))
    G.name('outside'); [courses(Face(P(*p, z), P(*q, z)), 0, h, h=6., wide=(7, 12), kind=WALL, thick=2, spread=.3) for p, q in (((x0-1, y-5), (x0-1, y-L)), ((x1+1, y-L), (x1+1, y-5)))]
    if glow_: lamps.append((P((x0+x1)/2, y-L*.55, z+h*.62), glow_))
def leaf_(hx, y, z, w, h, side_, part, kind=GATE, inlay=BRASS, n=3):                                                    # one leaf of a steel door, hung at hx; side_ 1: it reaches to the right of its hinge.  The mod turns it
    G.part = part; a = P(hx, y, z) if side_ > 0 else P(hx-w, y, z); f = Face(a, a+np.array((w, 0, 0))); f.box(.1, w-.1, .4, h, -.9, .9, kind, .25, .5)
    for v0, v1 in ((.4, 2.6), (h*.48-1, h*.48+1.2), (h-2.4, h)): f.box(.1, w-.1, v0, v1, -1.5, 1.5, kind, .3, .85)
    for u0, u1 in ((.1, 1.9), (w-1.9, w-.1)): f.box(u0, u1, .4, h, -1.5, 1.5, kind, .3, .75)
    for v0, v1 in ((4, h*.48-2.4), (h*.48+2.6, h-3.8)):                                                                # two sunk fields, a frame of brass within a frame, a stud in the middle
        for m, t in ((0, .7), (2.3, .5)): a_, b_, c_, d_ = 3+m, w-3-m, v0+m, v1-m; [f.box(p, q, r_, s_, -1.25, 1.25, inlay, .15, t) for p, q, r_, s_ in ((a_, b_, c_, c_+.8), (a_, b_, d_-.8, d_), (a_, a_+.8, c_, d_), (b_-.8, b_, c_, d_))]
        [lathe(f.p(w/2, (v0+v1)/2, s_*1.0), [(0, 0), (1.3, 0), (1.1, .5), (0, .8)], RED, 12, f.n*s_, .7) for s_ in (-1, 1)]
    for u in (1., w-1.): [lathe(f.p(u, v, s*1.5), [(0, 0), (.55, 0), (.45, .4), (0, .5)], STEEL, 7, f.n*s, .9) for v in np.linspace(3.4, h-3.4, 6) for s in (-1, 1)]
    u = w-3.2 if side_ > 0 else 3.2; [lathe(f.p(u, h*.48+.1, s*1.4), [(0, 0), (1.3, 0), (1.2, .7), (0, 1.)], BRASS, 12, f.n*s, .8) for s in (-1, 1)]; ring(f, u, h*.48-1.8, 1.25, 1.75, 1.7, 2.3, BRASS, .9, 18); G.part = 0
def door(k, y, lights=0., h=34., L=26., glow_=1.6e4):                                                                  # door number k of the plan in the wall at y, with the way behind it
    x, yt, z, w, n = plan_.H['doors'][k]; x0, x1 = (x-w, x+w) if n > 1 else (x-w/2, x+w/2); f = north(x0, x1, y, z); G.name('doors'); doorway_(f, -.4, f.len+.4, h+.6)
    hy = yt-4.8; [leaf_(x0, hy, z, w-.1, h, 1, plan_.LEFT)]; (leaf_(x1, hy, z, w-.1, h, -1, plan_.RIGHT) if n > 1 else None); passage(x0, x1, y, z, h, L, glow_)
def hole(k, left): x, _, z, w, n = plan_.H['doors'][k]; W = w if n > 1 else w/2; return (x-W-.4-left, x+W+.4-left, 0, 34.6)      # the opening it needs in a wall that begins at x = left
def portal(f, c, w, h, v0=0., L=24., glow_=1.4e4, up_=0.):                                                              # an open way through a wall, v0 above its foot
    G.name('doors'); doorway_(f, c-w/2, c+w/2, h, v0); a = f.p(c-w/2, v0), f.p(c+w/2, v0); passage(a[0][0]+OX, a[1][0]+OX, OY-a[0][1], a[0][2], h, L, glow_, up_)

def flight_up(xa, s, wall, front, z, xend, h=31., light=1.8e4):                                                          # from xa to the right (s = 1) or left, between the wall and the line `front`, up to a landing with a way through the wall
    D, x1 = plan_.FLIGHT, xa+s*plan_.RUN; y, w = (wall+front)/2, front-wall; stairs(xa, x1, y, z, z+D, w, under=z); p, q = sorted((x1, xend)); G.name('floor'); flags(p, wall, q, front-1, z+D); G.name('stairs'); f = north(p, q, front, z); blocks_(f, 0, D-3.2, thick=w-2); band(f, D-3.2, D, -4, 1.2, PALE, 11)
    balustrade([P(x1, front-.9, z+D), P(xend-s*3, front-.9, z+D)], h=11.5, ends=(0, 1)); G.name('newels'); newel(xa+s*2., front+.8, z, 13.5); portal(north(xa+s*31-10, xa+s*31+10, wall, z+D), 10, 14., h, 0, 26, light, 15)
def hole_up(xa, s, x0, dz=0., h=31.): c, v = xa+s*31-x0, plan_.FLIGHT+dz; return (c-7.3, c+7.3, v, v+h+.3)                # the opening flight_up needs in a wall that begins at x0; dz: how much higher its foot is than that of the wall
def flight_down(xa, s, y, z, xend, xo, L=18, w=8.6):                                                                      # down along the face of the floor to the north (it ends at y-11, so that nobody's head touches it), and out towards us at xo
    D, x1, z1 = plan_.FLIGHT, xa+s*plan_.RUN, z-plan_.FLIGHT; stairs(xa, x1, y-1.5, z, z1, 19, under=z1-6, rail=False); p, q = sorted((x1, xend)); G.name('floor'); flags(p, y-11, q, y+9, z1); f = north(min(xa, xend), max(xa, xend), y-11, z1); G.name('under'); blocks_(f, 0, D-3.2, thick=3); band(f, D-3.2, D, -5, 1.4, PALE, 13)
    e = (P(xend, y+10, z1), P(xend, y-11, z1)) if s < 0 else (P(xend, y-11, z1), P(xend, y+10, z1)); g = Face(*e); blocks_(g, 0, D-3.2, thick=4); band(g, D-3.2, D, -5, 1.2, PALE, 9); G.name('kerbs')
    w += 2.6; xo -= s*2.6                                                                                            # wider on the side of the stairs: one steps off them at an angle
    for a, b in ((p, xo-w-2), (xo+w+2, q)): kerb([(a, y+9), (b, y+9)], z1) if b-a > 1.5 else None
    wayout(xo, y+9, z1, w, L); lamps.append((P(xo, y+6, z1+27), .8e4)); G.name('newels'); a, b = sorted((xa+s*12, xend-s*2)); balustrade([P(a, y-11.8, z), P(b, y-11.8, z)], ends=(s > 0, s < 0), s=2.)

def high_window(f, c, v, w, h):                                                                                           # barred, in a frame of pale stone; the day shines through it (finish_(panes=)).  Leave a hole of that size in the wall: window_hole
    f.box(c-w, c+w, v-h, v+h, -4.6, -4.2, GLASS, .02, .5); glow(.30, .5, .3); [f.box(*q, -5, 2.4, PALE, .5, .75) for q in ((c-w-2.6, c-w, v-h, v+h), (c+w, c+w+2.6, v-h, v+h), (c-w-3.4, c+w+3.4, v+h, v+h+2.6), (c-w-3.4, c+w+3.4, v-h-2.4, v-h))]
    f.box(c-.45, c+.45, v-h, v+h, -4.3, -3.2, IRON, .1, .6); [f.box(c-w, c+w, v+s*h/3-.35, v+s*h/3+.35, -4.3, -3.4, IRON, .1, .6) for s in (-1, 1)]
window_hole = lambda c, v, w, h: (c-w-.3, c+w+.3, v-h-.3, v+h+.3)
def up_north(x, w, y0, y1, z0, z1, top, n, warm=0., wall=None):                                                                     # stairs that go up to the north behind an opening (see doorway_) in the wall at y1, whose top is at the height `top`.  wall: where the wall is if the lowest step comes out of it.  Nothing may look over that wall: its side walls get lower the further away they are
    steps(x-w/2, x+w/2, y0, y1, z0, z1, n); G.name('outside'); wy = y1 if wall is None else wall; L = wy-y0-4
    for s in (-1, 1): e = x+s*(w/2+.6); a, b = (e, wy-4), (e, y0); span = lambda v, s=s: (0, min(L, max(2., (top-z1-v)/.92-8))) if s < 0 else (L-min(L, max(2., (top-z1-v)/.92-8)), L); courses(Face(P(*(a if s < 0 else b), z1), P(*(b if s < 0 else a), z1)), 0, top-z1-8, h=6., wide=(7, 12), kind=WALL, thick=2, spread=.3, span=span)
    if warm: lamps.append((P(x, (y0+y1)/2, z1+32), warm))

# ---- cloth
def _around(rects, cell, x0, y0, nx, ny):
    X_, Y_ = np.meshgrid(x0+(np.arange(nx)+.5)*cell, y0+(np.arange(ny)+.5)*cell); m = np.zeros((ny, nx), bool)
    for a, b, c, d in rects: m |= (X_ > a) & (X_ < c) & (Y_ > b) & (Y_ < d)
    e = np.zeros((ny, nx)); q = m.copy()
    for k in range(12):
        e[q] = (k+1)*cell-cell/2; w = np.pad(q, 1); q = q & w[:-2, 1:-1] & w[2:, 1:-1] & w[1:-1, :-2] & w[1:-1, 2:] & w[:-2, :-2] & w[2:, 2:] & w[:-2, 2:] & w[2:, :-2]
    return m, e, X_, Y_
def carpet(rects, z, kind=RED, tone=.5, cell=.8, open_=(), figure=False):                                                            # a carpet of any shape, with a golden border.  open_: rectangles that only say where the carpet goes on, so that there is no border (a step)
    x0, y0 = min(q[0] for q in rects), min(q[1] for q in rects); x1, y1 = max(q[2] for q in rects), max(q[3] for q in rects); nx, ny = int(round((x1-x0)/cell)), int(round((y1-y0)/cell)); nx, ny = -(-nx//8)*8, -(-ny//8)*8
    m, e, X_, Y_ = _around(list(rects)+list(open_), cell, x0, y0, nx, ny); m2 = _around(rects, cell, x0, y0, nx, ny)[0]; m = m2; along_ = np.where((np.roll(e, 1, 1) == e) & (np.roll(e, -1, 1) == e), X_, Y_); q = np.abs((along_/8.) % 1-.5)*8; g = min(1., min(min(r[2]-r[0], r[3]-r[1]) for r in rects)/34)      # g: a narrow carpet has a narrow border
    k = np.full(m.shape, kind, np.uint8); t = np.full(m.shape, tone); S = lambda c, kk, tt: (k.__setitem__(c, kk), t.__setitem__(c, tt)); S(e < 7.4*g+.4, kind, tone*.35); S((e > 1.*g) & (e < 1.*g+.9), GOLD, .35); S(q < 1.9*g+.3-np.abs(e-4.3*g), GOLD, .45); S((e > 6.6*g+.3) & (e < 6.6*g+1.2), GOLD, .30)
    if figure: o = np.abs(((X_-(x0+x1)/2)/12.+.5) % 1-.5)*2+np.abs(((Y_-(y0+y1)/2)/12.+.5) % 1-.5)*2; S((e > 8.7) & (np.abs(o-1) < .14), kind, tone*.3); S((e > 8.7) & (o < .30), GOLD, .40)      # woven all over: dark lozenges with a golden star in each
    calm = m & (e > 8.7) & (not figure); B = calm.reshape(ny//8, 8, nx//8, 8).all((1, 3)); fine = m & ~np.repeat(np.repeat(B, 8, 0), 8, 1); G.name('rugs'); h = z+.5; at_ = lambda i, j, lift=h: np.stack([x0+j*cell-OX, OY-(y0+i*cell), np.full(np.shape(i), lift, float)], -1)
    for who, st in ((np.argwhere(fine), 1), (np.argwhere(B)*8, 8)):
        if not len(who): continue
        i, j = who[:, 0], who[:, 1]; a, b, c, d = at_(i, j), at_(i, j+st), at_(i+st, j+st), at_(i+st, j); kk = k[i, j] if st == 1 else np.full(len(i), kind, np.uint8); tt = (t[i, j] if st == 1 else np.full(len(i), tone))+(R.uniform(-.05, .05, len(i)) if st == 1 else 0); s = np.column_stack([np.clip(tt, 0, 1), np.zeros(len(i)), R.random(len(i))]); G.add(np.concatenate([np.stack([a, c, b], 1), np.stack([a, d, c], 1)]), np.r_[kk, kk], np.r_[s, s])
    w = np.pad(m, 1)                                                                                                  # its edge, as thick as a finger
    for di, dj, (p, q_) in ((1, 0, ((1, 0), (1, 1))), (0, -1, ((0, 0), (1, 0))), (0, 1, ((1, 1), (0, 1)))):
        c = np.argwhere(m & ~w[1+di:w.shape[0]-1+di, 1+dj:w.shape[1]-1+dj]); i, j = c[:, 0], c[:, 1]
        if len(c): a, b = at_(i+p[0], j+p[1]), at_(i+q_[0], j+q_[1]); a2, b2 = a-(0, 0, .6), b-(0, 0, .6); G.add(np.concatenate([np.stack([a2, b2, b], 1), np.stack([a2, b, a], 1)]), kind, (.25, 0, .5))
def stair_carpet(x0, x1, y0, y1, z0, z1, n=2, kind=RED):                                                               # the same carpet over steps(x0.., n)
    s = (y1-y0-5)/max(n-1, 1); G.name('rugs')
    def cloth(c, h_): boxes(c, I3, h_, kind, .1, .5); [boxes(np.asarray(c)+(q*(h_[0]-1.7), 0, 0), I3, (.55, h_[1]+.06, h_[2]+.06), GOLD, .08, .45) for q in (-1, 1)]
    for k in range(n):
        z = z0-(z0-z1)*k/n; a = y0-6 if k == 0 else y0+3+(k-1)*s; b = y0+3+k*s; cloth(P((x0+x1)/2, (a+b)/2+.2, z+.25), ((x1-x0)/2, (b-a)/2+.25, .28)); cloth(P((x0+x1)/2, b+.3, z-(z0-z1)/n/2+.1), ((x1-x0)/2, .28, (z0-z1)/n/2+.1))
def woven(f, u0, u1, v0, v1, figure, w=1.7, cell=.75, wave=.5):                                                        # a picture in cloth that hangs on a wall.  figure(x, y) -> kind and tone, x and y from -1 to 1
    nx, ny = max(4, round((u1-u0)/cell)), max(4, round((v1-v0)/cell)); u, v = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); q = f.o+(u0+u*(u1-u0))[..., None]*f.u+(v0+v*(v1-v0))[..., None]*f.z+(w+wave*np.sin(u*math.pi*5)*(1-v*.8))[..., None]*f.n; x, y = np.meshgrid((np.arange(nx)+.5)/nx*2-1, (np.arange(ny)+.5)/ny*2-1); k, t = figure(x, y); k = np.asarray(k, np.uint8).ravel()
    a, b, c, d = (r.reshape(-1, 3) for r in (q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1])); s = np.column_stack([np.clip(t+R.uniform(-.1, .1, t.shape), 0, 1).ravel(), np.zeros(k.size), R.random(k.size)]); G.add(np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]), np.r_[k, k], np.r_[s, s])
def cross(x, y):                                                                                                       # four crimson leaves on blue around a golden star: the cloths of Figaro
    k = np.full(x.shape, BLUE, np.uint8); t = np.full(x.shape, .5); S = lambda c, kk, tt: (k.__setitem__(c, kk), t.__setitem__(c, tt)); r = np.hypot(x, y); p, q = (np.abs(x)+np.abs(y))/1.414, (np.abs(x)-np.abs(y))/1.414; a = np.minimum(np.abs(x), np.abs(y)); b = np.maximum(np.abs(x), np.abs(y))
    w = .235*np.clip(1-((p-.74)/.50)**2, 0, 1)**.8; S((np.abs(q) < w+.05) & (p > .22), GOLD, .5); S(np.abs(q) < w, RED, .42); S((np.abs(q) < .028) & (p > .36) & (p < 1.16), GOLD, .35); S((np.abs(np.abs(q)-(p-.45)*.30) < .020) & (np.abs(q) < w-.04) & (p > .5), GOLD, .25)
    S(((b-.66)/.20)**2+(a/.085)**2 < 1, GOLD, .45); S(((b-.66)/.13)**2+(a/.045)**2 < 1, BLUE, .9); S(r < .25, GOLD, .6); S(r < .19, RED, .8); S(r < .09, GOLD, .9); e = np.minimum(1-np.abs(x), 1-np.abs(y)); S(e < .13, RED, .3); S((e < .105) & (e > .05), GOLD, .6); return k, t
def tapestry(f, u0, u1, v0, v1, figure=cross):                                                                          # with its rod, and a fringe
    woven(f, u0, u1, v0, v1, figure); beam(f.p(u0-1.6, v1+.3, 2.2), f.p(u1+1.6, v1+.3, 2.2), 1., 1., BRASS, tone=.8); [ball(f.p(u, v1+.3, 2.2), 1.1, BRASS, .9) for u in (u0-2, u1+2)]; n = round((u1-u0)/1.3); [f.box(u0+(u1-u0)*(i+.5)/n-.36, u0+(u1-u0)*(i+.5)/n+.36, v0-2.1+R.uniform(-.2, .2), v0+.1, 1.4, 2.1, GOLD, .15, R.uniform(.3, .7)) for i in range(n)]
def valance(f, u0, u1, v1, h, w=3.):                                                                                    # a short curtain in folds, with a scalloped golden hem
    n = max(2, round((u1-u0)/6.4)); u, v = np.meshgrid(np.linspace(0, 1, n*10+1), np.linspace(0, 1, 7)); hang = h*(1+.16*np.abs(np.sin(u*math.pi*n))); at_ = lambda vv, lift=0.: f.o+(u0+u*(u1-u0))[..., None]*f.u+(v1-(1-vv)*hang)[..., None]*f.z+(w+lift+.9*np.cos(u*2*math.pi*n)*(1.1-.7*vv))[..., None]*f.n; sheet(at_(v), RED, tone=.5); sheet(at_(v*.16-.02, .18), GOLD, tone=.55); sheet(at_(v*.05+.24, .14), GOLD, tone=.4); beam(f.p(u0-1, v1+.2, w), f.p(u1+1, v1+.2, w), 1.3, 1.3, BRASS, tone=.8)
def drapes(f, u0, u1, v0, v1, w=3., wide=.36):                                                                           # two curtains drawn aside and tied
    W = (u1-u0)*wide; curtain(f, u0, u0+W, v0, v1, RED, w, -1); curtain(f, u1-W, u1, v0, v1, RED, w, 1); t = v0+(v1-v0)*.36
    for a, b in ((u0-.2, u0+W*.50), (u1-W*.50, u1+.2)): f.box(a, b, t-.9, t+.9, w-1.3, w+1.3, GOLD, .4, .7); f.box((a+b)/2-.5, (a+b)/2+.5, t-5, t-.6, w+.9, w+1.6, GOLD, .2, .5)

# ---- light
def flame(c, s=1.):
    for u, v, h, r in ((0, 0, 7.4, 1.5), (-.8, -.3, 5., 1.), (.8, .2, 5.6, 1.05), (.1, -.8, 4.2, .9)): lathe(np.asarray(c, float)+np.array((u, v, 0))*s, [(.1*s, 0), (r*.8*s, h*.12*s), (r*s, h*.28*s), (r*.72*s, h*.52*s), (r*.34*s, h*.78*s), (.04*s, h*s)], GLASS, 9); glow(.34, .45, 1.)
def torch(f, u, v, power=2.6e4):                                                                                          # a bowl of fire on a plate of steel with a red stone
    f.box(u-1.9, u+1.9, v-7.5, v+1.2, .6, 1.8, GATE, .5, .8); lathe(f.p(u, v-3.4, 1.7), [(0, 0), (1.15, 0), (1., .7), (0, 1.)], RED, 12, f.n, 1.); f.box(u-.8, u+.8, v-9.6, v-7.2, .7, 1.6, GATE, .4, .6); beam(f.p(u, v-5.8, 1.6), f.p(u, v-4.2, 5.2), 1., 1., BRASS, tone=.7)
    c = f.p(u, v-5., 5.6); lathe(c, [(0, 0), (.7, .2), (.8, 1.6), (2.2, 3.6), (2.7, 5.), (2.2, 5.), (0, 4.4)], BRASS, 16, tone=.75); flame(c+(0, 0, 4.2)); lamps.append((f.p(u, v+5.5, 15.5), -power))
def sconces(f, u, v, power=3.0e4, two=True): lamps_on(f, u, v, power, two)
def wall_candles(f, u, v, power=2.4e4):                                                                                    # a plate of brass with five candles side by side, close to the wall
    f.box(u-2, u+2, v-4, v+4, .3, 1.2, BRASS, .4, .8); lathe(f.p(u, v, 1.), [(0, 0), (1.5, 0), (1.3, 1.), (0, 1.4)], RED, 14, f.n, .9)
    for i in range(-2, 3): a = [f.p(u, v-2, 1.8), f.p(u+i*1.8, v-3.4+abs(i)*.3, 3.2), f.p(u+i*3.6, v-1.6, 3.4), f.p(u+i*3.6, v+.8, 3.4)]; [beam(p, q, .7, .7, BRASS, tone=.8) for p, q in zip(a, a[1:])]; candle(f.p(u+i*3.6, v+.8, 3.4), 5.-abs(i)*.5, .6, True)
    lamps.append((f.p(u, v+11, 9), power))
def candelabrum(x, y, z, power=2.4e4, h=25.):                                                                              # as tall as a man, five candles
    c = P(x, y, z); lathe(c, [(0, 0), (4., 0), (4.2, .8), (2., 1.8), (.9, 3.), (.7, h*.4), (1.5, h*.43), (.7, h*.47), (.7, h*.9), (1.5, h*.94), (1., h), (0, h)], BRASS, 16, tone=.75)
    for a in (0, .5, 1, 1.5): d = np.array((math.cos(a*math.pi), math.sin(a*math.pi)*.8, 0)); p = [c+(0, 0, h*.84), c+d*2.6+(0, 0, h*.80), c+d*4.6+(0, 0, h*.86), c+d*5.+(0, 0, h*.95)]; [beam(q, r_, .7, .7, BRASS, tone=.8) for q, r_ in zip(p, p[1:])]; candle(c+d*5.+(0, 0, h*.95), 3.6, .6, True)
    candle(c+(0, 0, h), 4.4, .65, True); lamps.append((c+(0, -5., h+9), power))
def finish_(plan, cast, moon=((.20, .58, .76), 1.2), panes=()): finish(plan, moon, list(panes), cast)
plan_ = None
def use(plan):
    global plan_; plan_ = plan
