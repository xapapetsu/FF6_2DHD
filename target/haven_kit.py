"""The kit for the rooms of South Figaro: walls of oak and cream plaster on a foot of sandstone, like the houses outside; brown bricks in the cellars, old grey stone in the prison; floors of oak boards, stairs that run along a wall, windows that let in the day.
Used by haven_scene.py inside Blender, on top of the kits for the houses.  15 units are one metre.  Beside the plan's STYLE the renderer gives some materials the colours of this town, see HAVEN in world.hlsl."""
from furniture import *
SAND, STRAW, MUD, LIME, SLAB = COBBLE, SNOW, SLATE, PLASTER, PAVING         # sandstone, straw, the brown bricks of the cellars, plaster, flagstones
TOP = 62.; plan_ = None
def poly(f, pts, w, kind, tone=.5): p = [f.p(u, v, w) for u, v in pts]; G.add(np.array([(p[0], p[i], p[i+1]) for i in range(1, len(p)-1)]), kind, (tone, 0, R.random()))
def bent(f, a, b, sag, wd=2.6, w0=-.3, w1=1.3, tone=None):                                                            # a curved brace
    a, b = np.array(a, float), np.array(b, float); d = b-a; n = np.array((-d[1], d[0]))/np.linalg.norm(d); t = np.linspace(0, 1, 6); p = a+np.outer(t, d)+np.outer(np.sin(np.pi*t)*sag, n); tone = R.uniform(.25, .6) if tone is None else tone
    for q, r in zip(p, p[1:]): e = unit(r-q); x = f.u*e[0]+f.z*e[1]; boxes(f.p((q[0]+r[0])/2, (q[1]+r[1])/2, (w0+w1)/2), np.stack([x, np.cross(f.n, x), f.n]), (np.linalg.norm(r-q)/2+.25, wd/2, (w1-w0)/2), WOOD, .25, tone)
def band(f, v0, v1, w0, w1, kind=SAND, size=11., holes=(), u0=0., u1=None, bevel=.45, tone=None, gap=.12):           # one course of long stones, or one beam in pieces; it ends at the holes
    S = [(u0, f.len if u1 is None else u1)]
    for a, b, c, d in holes:
        if c < (v0+v1)/2 < d: S = [q for p in S for q in ((p[0], min(p[1], a)), (max(p[0], b), p[1])) if q[1]-q[0] > .8]
    for a, b in S: n = max(1, round((b-a)/size)); [f.box(a+(b-a)*i/n+gap, a+(b-a)*(i+1)/n-gap, v0, v1, w0+R.uniform(-.1, .1), w1+R.uniform(-.12, .12), kind, bevel, R.uniform(.35, .85) if tone is None else tone) for i in range(n)]

# ---- walls of oak and plaster
def wainscot(f, spans, v=3.2, h=9.6):                                                                                # the panelling of the houses in Narshe, on a plinth of stone: upright boards, a rail with iron studs, a narrow shelf
    for a, b in spans:
        if b-a < 3: continue
        n = max(1, round((b-a)/4.4)); f.box(a, b, v, v+1.5, -.6, 1.5, WOOD, .25, .3); f.box(a, b, v+h-3.2, v+h-.9, -.6, 1.6, WOOD, .25, .5); f.box(a-.1, b+.1, v+h-.9, v+h, -.6, 2., WOOD, .25, .85)
        for i in range(n): p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; f.box(p+.07, q-.07, v+1.3, v+h-3., -.6, 1.1, WOOD, .18, R.uniform(.1, .5)); f.box((p+q)/2-.45, (p+q)/2+.45, v+h-2.5, v+h-1.6, 1.4, 1.95, STEEL, .2, .5)
def framed_wall(f, H=TOP, holes=(), foot=12.8, step=17., rail=.50, braces=(1, 1), posts=True, top=True, field=None):      # holes: (from, to, bottom, top) of doors and windows
    L = f.len; cut = [q for q in holes if q[2] < foot+3]; lo, hi = foot, H-6.; mid = lo+(hi-lo)*rail
    clear = [(0., L)]
    for a, b, _, _ in cut: clear = [p for s in clear for p in ((s[0], min(s[1], a)), (max(s[0], b), s[1])) if p[1]-p[0] > .6]
    band(f, 0, 3.2, -3, 2., SAND, 10, cut); wainscot(f, clear); f.box(-.3, L+.3, hi, H-1.2, -4, 2.3, WOOD, .35, .45)
    if top:
        f.box(-.3, L+.3, H-1.2, H+.4, -4, 3.2, WOOD, .3, .7); n = max(1, round(L/12)); [f.box(L*(i+.5)/n-1.6, L*(i+.5)/n+1.6, H+.4, H+3.8, -4, 6.2+R.uniform(-.3, .3), WOOD, .35, R.uniform(.45, .8)) for i in range(n)]; f.box(-.3, L+.3, H+3.8, H+5., -4, 4.6, WOOD, .3, .4)
    us = [u for u in np.linspace(1.5, L-1.5, max(1, round((L-3)/step))+1)] if posts else []
    us = [u for u in us if not any(a-3.4 < u < b+3.4 for a, b, _, _ in holes)]+[q for a, b, _, _ in holes for q in (a-1.5, b+1.5) if 1.4 < q < L-1.4]; us = sorted(us)
    for u in us: f.box(u-1.5, u+1.5, foot if not any(abs(u-q) < 2 for a, b, c, d in cut for q in (a-1.5, b+1.5)) else 0, hi, -1., 1.6, WOOD, .3, R.uniform(.15, .65))
    E = [0.]+us+[L]; n = len(E)-1
    for i, (a, b) in enumerate(zip(E, E[1:])):
        if b-a < 3.2: continue
        q = [h for h in holes if h[0] < (a+b)/2 < h[1]]; spans = [(lo, hi)]
        for h in q:
            spans = [p for s in spans for p in ((s[0], min(s[1], h[2])), (max(s[0], h[3]), s[1])) if p[1]-p[0] > .6]; f.box(a+1, b-1, h[3], h[3]+2.6, -3, 1.9, WOOD, .3, .5)
            if h[2] > foot+3: f.box(a+1, b-1, h[2]-2.4, h[2], -3, 1.5, WOOD, .3, .4)
        for s0, s1 in spans: boxes(f.p((a+b)/2, (s0+s1)/2, -1.2), f.ax, ((b-a)/2-.9, (s1-s0)/2+.3, 1.2), LIME, .1, R.uniform(.3, .75)) if field is None else courses(f, s0-.2, s1+.2, span=lambda v: (a+.6, b-.6), thick=2.4, w=.6, kind=field, h=4.3, wide=(5.5, 9.5), bevel=.4, spread=.5)      # field: stones between the timber instead of plaster
        if q or b-a < 6: continue
        if rail: f.box(a+1.3, b-1.3, mid-1.2, mid+1.2, -.8, 1.3, WOOD, .28, R.uniform(.2, .6))
        end = -1 if i <= 1 and braces[0] and us and a < step else 1 if i >= n-2 and braces[1] and us and b > L-step else 0
        if end and b-a > 8: p, r = ((a+1.6, mid+1.4), (b-1.6, hi-.6)) if end < 0 else ((b-1.6, mid+1.4), (a+1.6, hi-.6)); bent(f, p, r, -1.8*end)
def framed(pts, z, H=TOP, holes={}, **k):                                                                            # an unbroken row of walls, from left to right as we look at it
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f = Face(P(*a, z), P(*b, z)); short = f.len < 13; framed_wall(f, H, holes.get(i, []), **dict(k, **(dict(posts=False, rail=0) if short else {})))
    for p in pts[1:-1]: boxes(P(*p, z+H/2-1), turned(math.pi/4), (2.1, 2.1, H/2-1), WOOD, .4, .4)
def _slope(H, low, full, end): return lambda t: H if t <= full else low if t >= end else H+(low-H)*(t-full)/(end-full)
def flank(a, b, z, H=TOP, low=7.5, full=.20, end=.92, foot=6., kind=None, deep=7., cap=True, dark=True):                                  # a side wall: its top runs down towards us under a beam.  The end nearer to us is the lower one
    f = Face(P(*a, z), P(*b, z)); L = f.len; south = b[1] > a[1]; h = _slope(H, low, full, end); u_ = lambda t: t*L if south else L-t*L; near = L*(1-full) > 30
    if kind is not None:
        q = lambda v: 1. if v <= low or full >= 1 else full+(end-full)*max(0, 1-(v-low)/(H-low)); courses(f, 0, H-1, span=lambda v: (0, L*q(v+3)) if south else (L*(1-q(v+3)), L), thick=deep, kind=kind, **BOND[kind])
    else:
        band(f, 0, foot*.55, -3, 2., SAND, 10); band(f, foot*.55, foot, -3, 1.6, SAND, 8); n = max(2, round(L/15)); ts = sorted({0., 1., full, end}|{i/n for i in range(n+1)}); dark and f.box(0, L, 0, low-1.5, -deep, -2.5, IRON, .05, .1)
        for t0, t1 in zip(ts, ts[1:]):
            x0, x1 = u_(t0), u_(t1); m0, m1 = h(t0)-1.5, h(t1)-1.5
            if max(m0, m1) > foot+.5: p = [(x0, foot), (x1, foot), (x1, max(m1, foot)), (x0, max(m0, foot))]; poly(f, p if south else p[::-1], 0., LIME, R.uniform(.35, .7)); dark and poly(f, p[::-1] if south else p, -deep, IRON, .1)
        for i in range(n+1):
            t = i/n; v = h(t)-2.
            if v > foot+2.5: u = u_(min(max(t, 1.5/L), 1-1.5/L)); f.box(u-1.5, u+1.5, foot, v, -1., 1.5, WOOD, .3, R.uniform(.2, .6))
        f.box(*sorted((u_(0), u_(end*.97))), foot, foot+2.4, -1, 1.7, WOOD, .3, .35); far = next((t for t in np.linspace(1, 0, 101) if h(t)-2 > 14), 0); wainscot(f, [tuple(sorted((u_(0), u_(far))))])
        mid = foot+(H-foot)*.46; e = next((t for t in np.linspace(1, 0, 101) if h(t)-2 > mid), 0); f.box(*sorted((u_(0), u_(e))), mid-1.2, mid+1.2, -.8, 1.3, WOOD, .28, .4)
    q = lambda t, v: f.p(u_(t), v, -deep/2+.5); top = STONE if kind == STONE else WOOD
    if not cap: return
    for (t0, v0), (t1, v1) in (((0, H-1), (full, H-1)), ((full, H-1), (end, low-.4)), ((end, low-.4), (1., low-.4)))[:1 if full >= 1 else 3]:
        n = max(1, round(math.hypot((t1-t0)*L, v1-v0)/(12 if top == STONE else 40))); [beam(q(t0+(t1-t0)*i/n, v0+(v1-v0)*i/n), q(t0+(t1-t0)*(i+1)/n, v0+(v1-v0)*(i+1)/n), deep+2.2, 3.2, top, tone=R.uniform(.4, .8), bevel=.5) for i in range(n)]

def partition(x, y0, y1, z, H=TOP, deep=6., **k): flank((x-deep/2, y0), (x-deep/2, y1), z, H, deep=deep, dark=False, **k); flank((x+deep/2, y1), (x+deep/2, y0), z, H, deep=deep, cap=False, dark=False, **k)      # a wall between two rooms, from y0 at the back to y1

# ---- walls of brick and of old stone
BOND = {MUD: dict(h=3.3, wide=(6., 9.), bevel=.3, spread=.42), STONE: dict(h=7.0, wide=(10, 17), bevel=.75, spread=.42), SAND: dict(h=5.4, wide=(8, 13), bevel=.4, spread=.4)}
def laid(pts, z, H=TOP, kind=MUD, holes={}, step=46., posts=True, top=True):                                          # brick in the cellars, great blocks in the prison: a foot of sandstone, oak posts, a beam along the top
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f = Face(P(*a, z), P(*b, z)); L = f.len; q = holes.get(i, []); foot = SAND if kind == MUD else kind; courses(f, 5, H-4, holes=q, thick=6. if L > 20 else 3., kind=kind, **BOND[kind]); band(f, 0, 5, -2, 2., foot, 10, q)
        if top: band(f, H-4.4, H, -4, 2.8, WOOD if kind == MUD else kind, 70 if kind == MUD else 13, [(p[0], p[1], p[2], p[3]) for p in q if p[3] > H-4], bevel=.4)
        if posts and kind == MUD and L > 26:
            n = max(1, round(L/step)); [(f.box(u-1.9, u+1.9, 0, H-4.4, -1, 2.6, WOOD, .35, R.uniform(.3, .6)), [f.bar((u+s*7, H-4.6), (u+s*1.6, H-12.5), 1.9, .4, 2., WOOD) for s in (-1, 1) if 7 < u+s*7 < L-7 or 7 < u < L-7]) for u in np.linspace(2.4, L-2.4, n+1) if not any(c-4.5 < u < d+4.5 for c, d, _, _ in q)]
    for p in pts[1:-1]: boxes(P(*p, z+H/2-1), turned(math.pi/4), (1.9, 1.9, H/2-1), SAND if kind == MUD else kind, .4, .6)

# ---- floors, and where the wall towards us is cut away
def planks(x0, y0, x1, y1, z, wide=4.8, tone=(.35, .85)):                                                            # oak boards, in one line with those of the floor beside them
    C, H, T, N = [], [], [], []
    for j in range(int(y0//wide), int(math.ceil(y1/wide))):
        a, b = max(j*wide, y0), min((j+1)*wide, y1)
        if b-a < .3: continue
        g = np.random.default_rng(j*77+5); x = -g.uniform(0, 60)
        while x < x1:
            e = x+g.uniform(44, 92); t = g.uniform(*tone); p, q = max(x, x0), min(e, x1)
            if q-p > .4: C.append(P((p+q)/2, (a+b)/2, z-1.+g.uniform(-.08, .05))); H.append(((q-p)/2-.09, (b-a)/2-.10, 1.)); T.append(t)
            N += [P(u, y, z) for u in (x+1.3, e-1.3) for y in (j*wide+1.2, j*wide+wide-1.2) if x0+.5 < u < x1-.5 and y0+.5 < y < y1-.5]; x = e
    boxes(np.array(C), I3, np.array(H), WOOD, .2, np.array(T)); q = [P(x0, y0, z-.5), P(x1, y0, z-.5), P(x1, y1, z-.5), P(x0, y1, z-.5)]; G.add(np.array([[q[0], q[2], q[1]], [q[0], q[3], q[2]]]), IRON, (0, 0, .5))
    if N: boxes(np.array(N), I3, (.26, .26, .05), IRON, .02, .5)
STONES = {'slab': ((SLAB, .72), (SAND, .18), (STONE, .10)), 'dark': ((SLAB, .84), (STONE, .16)), 'cellar': ((SLAB, .62), (STONE, .30), (SAND, .08)), 'prison': ((STONE, .66), (SLAB, .34)), 'yard': ((SAND, .55), (SLAB, .45))}
def paved(rects, z, kind='oak'): G.name('floor'); [planks(*q, z) if kind == 'oak' else flags(*q, z, STONES[kind]) for q in rects]
def front(pts, z, low=3.2, deep=5., plank=True): (sill(pts, z, low, deep) if plank else [band(Face(P(*b, z), P(*a, z)), -2.4, low, -deep, 0, STONE, 12) for a, b in zip(pts, pts[1:])])
def floors(rects, z=0., gaps=(), kind='oak', low=3.2, deep=5., plank=True, skip=()):                                 # gaps: from x to x, for ways out and stairs.  skip: (from x, to x) whose front edge is left open
    paved(rects, z, kind); G.name('sills'); xs = sorted({v for q in rects for v in (q[0], q[2])}); S = []
    for a, b in zip(xs, xs[1:]):
        y = [q[3] for q in rects if q[0] <= a and q[2] >= b]
        if y: S.append([a, b, max(y)]) if not S or S[-1][2] != max(y) or S[-1][1] != a else S[-1].__setitem__(1, b)
    for i, (a, b, y) in enumerate(S):
        x = a-2 if not i or S[i-1][1] != a else a
        for g0, g1 in sorted(g for g in gaps if g[1] > a and g[0] < b)+[(b+(2 if i == len(S)-1 or S[i+1][0] != b else 0),)*2]: front([(x, y), (g0, y)], z, low, deep, plank) if g0-x > 1 else None; x = max(x, g1)
        if i+1 < len(S) and S[i+1][0] == b and not any(p <= b <= q for p, q in skip): front([(b, y), (b, S[i+1][2])], z, low, deep, plank)
def gap(c, c1=None): return (c*16-4, (c if c1 is None else c1)*16+20)
def way_out(c, r, z=0., c1=None, kind='slab', mat=True, L=17):                                                        # to the street: two posts, a threshold of sandstone, a mat
    x0, x1, y = c*16-2, (c if c1 is None else c1)*16+18, r*16; G.name('floor'); paved([(x0, y, x1, y+L)], z, kind); G.name('sills')
    for q in (x0-1, x1+1): boxes(P(q, y+1.5, z+3.4), I3, (1.9, 2.1, 5.), WOOD, .4, .4); boxes(P(q, y+1.5, z+9), I3, (2.4, 2.6, .8), WOOD, .3, .7); beam(P(q, y+2, z+1), P(q, y+L, z+1), 2.4, 3.6, SAND, tone=.6)
    boxes(P((x0+x1)/2, y+L+1.4, z-.6), I3, ((x1-x0)/2+.4, 1.8, 1.2), SAND, .4, .75)
    if mat: G.name('rugs'); doormat((x0+x1)/2, y+7.6) if not z else None

# ---- doors, and ways through a wall
def doorway(f, u0, u1, h, v0=0., deep=5., kind=WOOD):                                                                  # an oak frame around an opening, a worn stone to step on
    for a, b in ((u0-2.4, u0), (u1, u1+2.4)): f.box(a, b, v0, v0+h+.4, -deep, 2.4, kind, .35, R.uniform(.3, .5))
    f.box(u0-3.6, u1+3.6, v0+h+.4, v0+h+4, -deep, 3., kind, .4, .55); f.box(u0-.2, u1+.2, v0-.7, v0+.3, -deep, 2.4, SAND, .25, .7)
def beyond(x0, x1, y, z, h=33., L=24., kind='oak', wall=LIME, glow_=0., up_=0., n=6):                                  # what one sees through such an opening: a short way.  up_: it climbs, in n steps
    G.name('floor')
    if up_:
        G.name('steps'); [boxes(P((x0+x1)/2, y-1.4-(L-1.4)*(i+.5)/n, z+up_*(i+1)/n-2.4), I3, ((x1-x0)/2+1., (L-1.4)/n/2+.5, 2.4), WOOD if kind == 'oak' else SAND, .3, R.uniform(.4, .8)) for i in range(n)]
    else: paved([(x0-1, y-L, x1+1, y-.3)], z, kind)
    if not up_: black([P(x0-2, y-L, z-1), P(x1+2, y-L, z-1), P(x1+2, y-L, z+h-.9*L+6), P(x0-2, y-L, z+h-.9*L+6)])
    G.name('hall')
    for west in (1, 0):
        p, q = ((x0-1, y-5), (x0-1, y-L)) if west else ((x1+1, y-L), (x1+1, y-5)); f = Face(P(*p, z), P(*q, z)); M = f.len; near, far = h+1, max(h+1-.9*(L-5), up_+5)
        if wall == LIME: poly(f, [(0, 0), (M, 0), (M, far), (0, near)] if west else [(0, 0), (M, 0), (M, near), (0, far)], 0, LIME, .4)
        else: reach = lambda v: M*min(1, max(.03, (near-v)/max(near-far, .1))); courses(f, 0, near, thick=2, kind=wall, span=lambda v: (0, reach(v)) if west else (M-reach(v), M), **BOND[wall])
    if glow_: lamps.append((P((x0+x1)/2, y-L*.5, z+h*.66+up_*.5), glow_))
def door_at(k, y, real=False, **q):                                                                                               # door number k of the plan, in the wall whose face is at y; the game's own door opens it
    x, yt, z, w, n = plan_.H['doors'][k]; x0 = x-w/2; G.name('doors'); doorway(north(x0-.2, x0+w+.2, y, z), 0, w+.4, 32.8); G.part = plan_.LEFT; leaf((x0+.1, yt-3.4), 0., w-.2, 32.4, z); G.part = 0; real or beyond(x0-.2, x0+w+.2, y, z, **q)      # real: the steps behind it are built, nothing has to be pretended
def hole(k, left): x, _, _, w, _ = plan_.H['doors'][k]; return (x-w/2-.3-left, x+w/2+.3-left, 0, 33.2)                 # the opening it needs in a wall that begins at x = left
def portal(f, c, w, h=32., v0=0., **q): G.name('doors'); doorway(f, c-w/2, c+w/2, h, v0); a, b = f.p(c-w/2, v0), f.p(c+w/2, v0); beyond(a[0]+OX, b[0]+OX, OY-a[1], a[2], h, **q)      # an open way through a wall, v0 above its foot

# ---- stairs
def stairs(xa, xb, y, za, zb, w=15., under=None, rail=True, kind=WOOD, posts=(1, 1), back=False, rise=3.2, closed=True):            # along a wall: from xa (height za) to xb (zb); y = the middle.  under: down to which height they are closed below; closed=False: only a string board carries them
    n = max(2, round(abs(zb-za)/rise)); dx = (xb-xa)/n; u = zb > za; lo = min(za, zb) if under is None else under; F = y+w/2; stone = kind != WOOD; G.name('stairs')
    for i in range(n):
        z = za+(zb-za)*((i+1)/n if u else i/n); x = xa+dx*(i+.5); s = np.sign(dx)*(-1 if u else 1); parts = ((y-w/2, y+R.uniform(-3, 3), F) if stone else (y-w/2, F))
        for a, b in zip(parts, parts[1:]): boxes(P(x+(0 if stone else s*.3), (a+b)/2, z-(1.6 if stone else .6)), I3, (abs(dx)/2+.55, (b-a)/2-.08, 1.6 if stone else .6), kind, .3, R.uniform(.45, .9))
        boxes(P(x-s*(abs(dx)/2-.4), y, z-1.2-abs(zb-za)/n/2), I3, (.45 if not stone else abs(dx)/2, w/2-.6, abs(zb-za)/n/2+.8), kind, .12, .25)
    x0, x1 = min(xa, xb), max(xa, xb); f = north(x0, x1, F-.9, lo); top = lambda t: za+(zb-za)*(t if xb > xa else 1-t)-lo-2.6; H = max(za, zb)-lo-1.5
    def span(v): t = [q for q in np.linspace(0, 1, 61) if top(q) >= v]; return (min(t)*f.len, max(t)*f.len) if t else (0, 0)
    if H > 3 and closed:
        if stone: courses(f, 0, H, span=span, thick=2.2, kind=kind if kind != SAND else MUD, **BOND[MUD if kind == SAND else kind])
        else:
            m = max(1, round(f.len/4.6))
            for i in range(m): t = (i+.5)/m; v = top(t); v > .6 and f.box(f.len*i/m+.06, f.len*(i+1)/m-.06, 0, v, -1.1, .1, WOOD, .16, R.uniform(.15, .5))
    if not stone: beam(P(xa, F-.5, za-2.2), P(xb, F-.5, zb-2.2), 1.6, 4.6, WOOD, tone=.4)
    G.name('newels'); rail and railing([P(xa, F-1.2, za), P(xb, F-1.2, zb)], h=12.5, ends=posts, step=4.4); back and railing([P(xa, y-w/2+1.2, za), P(xb, y-w/2+1.2, zb)], h=12.5, ends=posts, step=4.4)
def climb(x0, x1, y0, y1, z0, z1, n=8, kind=WOOD, top=TOP, wall=LIME, sides=True):                                    # from a door at y1 up to the room behind it at y0; the walls beside the steps get lower towards us no further than the wall with the door
    G.name('steps')
    for j in range(n): y = y1-(y1-y0)*(j+.5)/n; z = z0+(z1-z0)*(j+1)/n; boxes(P((x0+x1)/2, y-.2, z-2.3), I3, ((x1-x0)/2+1.4, (y1-y0)/n/2+.5, 2.3), kind, .3, R.uniform(.4, .8))
    if sides:
        G.name('hall'); L = y1-y0
        for s, x in ((1, x0-1.6), (-1, x1+1.6)): a, b = ((x, y1-3), (x, y0)) if s > 0 else ((x, y0), (x, y1-3)); f = Face(P(*a, z0), P(*b, z0)); M = f.len; v0, v1 = z1-z0+8, z1-z0+4; h0 = min(top-9, 52); p = [(0, 0), (M, 0), (M, v1), (0, h0)] if s > 0 else [(0, 0), (M, 0), (M, h0), (0, v1)]; poly(f, p, 0, wall, .4)
    black([P(x0-3, y0+18, z1+12), P(x1+3, y0+18, z1+12), P(x1+3, y1-7, z0+top), P(x0-3, y1-7, z0+top)])
def steps_down(x0, x1, y0, y1, z0, z1, n=4, kind=SAND, kerb=True):                                                      # towards us, from y0 (z0) down to y1 (z1)
    G.name('steps'); d = (y1-y0)/n
    for j in range(n):
        z = z0+(z1-z0)*(j+.5)/n; m = (x0+x1)/2+R.uniform(-3, 3)
        for a, b in ((x0, m), (m, x1)): boxes(P((a+b)/2, y0+d*(j+.5), z-3), I3, ((b-a)/2-.08, d/2+.3, 3.), kind, .4, R.uniform(.4, .85))
    if kerb: G.name('sills'); [beam(P(x, y0, z0+1.2), P(x, y1, z1+1.2), 2.6, 4.4, kind if kind != WOOD else SAND, tone=.55) for x in (x0-1.6, x1+1.6)]
def landing(x0, x1, y0, y1, z, rails=(), kind='oak', fascia=True):                                                      # a floor in the air, with a beam along its front edge; rails: lists of points (x, y)
    paved([(x0, y0, x1, y1)], z, kind); G.name('landing')
    if fascia: beam(P(x0-.4, y1-1.2, z-3.2), P(x1+.4, y1-1.2, z-3.2), 3., 3.8, WOOD, tone=.5)
    G.name('newels'); [railing([P(*p, z) for p in q], h=12.5, ends=e) for q, e in rails]
def beneath(x0, x1, y, z, deep, kind=MUD, holes=()):                                                                  # the wall below the edge of a floor, seen from a lower one
    f = north(x0, x1, y, z-deep); G.name('under'); courses(f, 0, deep-3.4, holes=holes, thick=3., kind=kind, **BOND[kind]) if kind != LIME else framed_wall(f, deep-2, holes, top=False, rail=0); f.box(-.2, f.len+.2, deep-3.6, deep-1., -4, 1.6, WOOD, .35, .5)

def well(x0, x1, y0, z, zb, y, foot, w=15., kind=MUD, glow_=1.5e4, covered=True):                                  # a closed stairwell that hangs below the floor at z: brick on three sides, the boarded side of the stairs in front (nothing in front of that: a strip of floor there would belong to no room), and at the foot of the stairs (foot: -1 on the left, 1 on the right) the way on, with a light in it.  covered: that way runs below another floor; otherwise it is only as deep as the wall
    y1 = y+w/2+.3; D = z-zb; L = 18. if covered else 4.; beneath(x0, x1, y0, z, D, kind); h = min(31., D-6)
    for west in (1, 0):
        x = x0 if west else x1; f = Face(P(x, y1, zb), P(x, y0, zb)) if west else Face(P(x, y0, zb), P(x, y1, zb)); out = -1 if west else 1; holes = []
        if out == foot:
            a, b = sorted((y1-y-w/2+1., y1-y+w/2-1.) if west else (y-w/2+1.-y0, y+w/2-1.-y0)); a = max(a, .6); holes = [(a-2.2, b+2.2, 0, h+3.8)]; G.name('under')
            for p, q in ((a-2.2, a), (b, b+2.2)): f.box(p, q, 0, h+.2, -4, 1.2, WOOD, .3, .4)
            f.box(a-2.6, b+2.6, h+.2, h+3.8, -4, 1.7, WOOD, .35, .55); ya, yb = sorted((y1-a, y1-b) if west else (y0+a, y0+b)); G.name('landing')
            boxes(P(x+out*L/2, (ya+yb)/2, zb-1.5), I3, (L/2, (yb-ya)/2+1, 1.4), SAND, .2, .4); G.name('under'); covered and ([boxes(P(x+out*10, q, zb+h/2), I3, (7., 1.4, h/2), kind, .2, .4) for q in (ya-1.2, yb+1.2)], boxes(P(x+out*10.5, (ya+yb)/2, zb+h+1.4), I3, (7.5, (yb-ya)/2+2.4, 1.4), WOOD, .2, .3)); boxes(P(x+out*L, (ya+yb)/2, zb+h/2), I3, (1.2, (yb-ya)/2+2.4, h/2), kind if covered else WOOD, .2, .3)
            lamps.append((P(x+out*(8 if covered else 1.5), (ya+yb)/2, zb+h*.72), glow_ if covered else glow_*.6))
        G.name('under'); courses(f, 0, D-1., holes=holes, thick=3., kind=kind, **BOND[kind])
    G.name('under'); [boxes(P(x, y1-1.8, (z+zb)/2-.9), I3, (2.3, 2.2, D/2-.9), WOOD, .4, .4) for x in (x0-1.7, x1+1.7)]; beam(P(x0-4.4, y1-1.6, zb-1.9), P(x1+4.4, y1-1.6, zb-1.9), 5., 3.8, WOOD, tone=.5); G.name('landing'); paved([(x0, y0, x1, y1-3.6)], zb, 'cellar')      # its frame: a post at the end of each wall and a beam below
def down(xw, xa, xm, xe, y, z, zm, ze, w=15., posts=(1, 0)):                                                            # stairs in such a well, as far as people go (xm, zm) and on to its floor.  xw: the wall of the well beside their head; the boards below them go on as far as that
    stairs(xa, xm, y, z, zm, w, under=ze, posts=posts); stairs(xm, xe, y, zm, ze, w, under=ze, posts=(0, 0)); G.name('stairs'); a, b = sorted((xa, xw)); F = y+w/2; n = max(1, round((b-a)/4.6)); f = north(a, b, F-.9, ze)
    boxes(P((a+b)/2, y, z-.75), I3, ((b-a)/2+.5, w/2, .7), WOOD, .25, .6); beam(P(a-.3, F-.5, z-2.6), P(b+.3, F-.5, z-2.6), 1.6, 3.8, WOOD, tone=.4); [f.box((b-a)*i/n+.06, (b-a)*(i+1)/n-.06, 0, z-ze-2., -1.1, .1, WOOD, .16, R.uniform(.15, .5)) for i in range(n)]

# ---- windows and light
def day_window(f, c, v, w, h, cloth=None, shelf_=True, bars=False, shut=False):                                                   # leaded panes, deep in the wall; the day shines through it if end() is told so.  Leave a hole of that size in the wall: pane_hole
    f.box(c-w, c+w, v-h, v+h, -4.6, -4.2, GLASS, .02, .5); glow(.30, .5, .3)
    for q in ((c-w-1.6, c-w, v-h, v+h), (c+w, c+w+1.6, v-h, v+h), (c-w-2.6, c+w+2.6, v+h, v+h+2.4), (c-w-.1, c+w+.1, v-h-.9, v-h)): f.box(*q, -4.6, 2.2, WOOD, .28, .45)
    shelf_ and f.box(c-w-3.2, c+w+3.2, v-h-2.3, v-h-.8, -4.4, 4.6, SAND, .35, .8); f.box(c-.5, c+.5, v-h, v+h, -4.3, -3.1, WOOD if not bars else IRON, .1, .35); [f.box(c-w, c+w, v+s*h/3-.35, v+s*h/3+.35, -4.3, -3.4, WOOD if not bars else IRON, .1, .35) for s in (-1, 1)]; [f.box(c+s*w/2-.22, c+s*w/2+.22, v-h, v+h, -4.3, -3.7, IRON, .05, .4) for s in (-1, 1)]
    if cloth is not None: was = G.names[G.now]; G.name('curtains'); beam(f.p(c-w-5.4, v+h+4.2, 3.), f.p(c+w+5.4, v+h+4.2, 3.), .8, .8, BRASS); [ball(f.p(c+s*(w+5.8), v+h+4.2, 3.), .9, BRASS, .9) for s in (-1, 1)]; [curtain(f, a, b, v-h-6, v+h+4, cloth, 3.6, 0 if shut else t) for a, b, t in (((c-w-5., c+.6, -1), (c-.2, c+w+5., 1)) if shut else ((c-w-5., c-w+2.2, -1), (c+w-2.2, c+w+5., 1)))]; G.name(was)
pane_hole = lambda c, v, w, h: (c-w-.3, c+w+.3, v-h-.3, v+h+.3)
def pane(f, c, v, w, h): q = f.p(c, v, -4.2); return (q[0]+OX, OY-q[1], q[2], w-.1, h-.1)                              # where the daylight comes in, for end(panes=)
def torch(f, u, v, power=2.2e4):                                                                                       # in an iron ring on the wall
    f.box(u-1.3, u+1.3, v-6, v-1, .3, 1.3, IRON, .3, .6); beam(f.p(u, v-3.6, 1), f.p(u, v-3., 3.6), .9, .9, IRON, tone=.6); a, b = f.p(u, v-8.5, 2.2), f.p(u, v+3.4, 4.4); limb(a, b, .6, 1.05, WOOD, 9, .4); lathe(f.p(u, v-2.6, 3.3), [(1.3, 0), (1.7, .1), (1.7, .8), (1.3, .9)], IRON, 12, b-a, .6); lathe(b, [(0, -1.2), (1.5, -1.), (1.7, .2), (1.2, .9), (0, 1.)], IRON, 12, b-a, .1)
    for x, y, h, r in ((0, 0, 7.4, 1.5), (-.8, -.3, 5., 1.), (.8, .2, 5.6, 1.05), (.1, -.8, 4.2, .9)): lathe(b+np.array((x, y, .4)), [(.1, 0), (r*.8, h*.12), (r, h*.28), (r*.72, h*.52), (r*.34, h*.78), (.04, h)], GLASS, 9); glow(.5, .3, 1.)
    lamps.append((f.p(u, v+9, 13), -power))
def standing_lamp(x, y, z, power, s=.85): oil_lamp(P(x, y, z), power, s, 5.)                                           # on a table, a crate, a counter
def glow_from(x, y, z, power): lamps.append((P(x, y, z), power))

# ---- things that stand about
def crates(*q): G.name('crates'); [crate_at(*v) for v in q]
def pail(x, y, z=0., r=3.5, h=6., water=True):                                                                         # a wooden bucket with iron hoops
    c = P(x, y, z); n = 11
    for j in range(n): a0, a1 = [2*math.pi*(j+q)/n for q in (.04, .96)]; sheet(np.array([[c+(math.cos(a)*(r*.8+r*.2*t)*k, math.sin(a)*(r*.8+r*.2*t)*k, t*h) for a, k in ((a0, .95), (a0+.03, 1), (a1-.03, 1), (a1, .95))] for t in (0, .5, 1)]), WOOD, tone=R.uniform(.45, .85))
    lathe(c, [(r*.8, 0), (r, h), (r*.86, h), (r*.72, 1.2 if not water else h-1.2), (0, 1.2 if not water else h-1.2)], WOOD, 18, tone=.3 if not water else .05); [lathe(c+(0, 0, v), [(r*(.8+.2*v/h), 0), (r*(.8+.2*v/h)+.22, .1), (r*(.8+.2*v/h)+.25, .9), (r*(.8+.2*v/h), 1.)], IRON, 18, tone=.6) for v in (.9, h-1.9)]
    t = np.linspace(.15, math.pi-.15, 10); p = [c+(math.cos(a)*r*1.02, -.6*math.sin(a), h-.4+math.sin(a)*r*.95) for a in t]; [beam(a, b, .45, .45, IRON, tone=.6) for a, b in zip(p, p[1:])]
def sack(x, y, z=0., r=4.6, turn=None):                                                                                 # of coarse cloth, tied with string, its mouth flops over
    a = At(x, y, z, R.uniform(-.5, .5) if turn is None else turn); t, v = np.meshgrid(np.linspace(0, 2*math.pi, 29), np.linspace(0, 1, 12)); rr = r*np.interp(v, [0, .08, .30, .60, .80, .88, 1.], [.90, 1.02, 1.06, .86, .50, .27, .50])*(1+.05*np.cos(4*t)+.07*np.sin(t*9+v*3)*np.interp(v, [0, .5, .88, 1], [.2, .5, 1.3, 1.6])); h = r*1.9*v; lean = np.interp(v, [0, .5, .88, 1.], [0, .03, .14, .42])*r
    sheet(a.c[None, None]+(rr*np.cos(t)*1.12+lean)[..., None]*a.ax[0]+(rr*np.sin(t)*.9)[..., None]*a.ax[1]+h[..., None]*np.array((0, 0, 1.)), STRAW, tone=.18); lathe(a.p(r*.14, 0, r*1.9*.84), [(r*.28, 0), (r*.36, .1), (r*.36, .8), (r*.28, .9)], WOOD, 14, (.25, 0, 1), .8)
def jug(x, y, z=0., s=1., kind=BRICK, tone=.5): lathe(P(x, y, z), [(0, 0), (3.*s, 0), (3.3*s, .5*s), (4.7*s, 3.2*s), (4.9*s, 5.4*s), (3.9*s, 8.2*s), (2.3*s, 9.6*s), (2.2*s, 10.6*s), (3.*s, 11.2*s), (3.*s, 11.9*s), (2.3*s, 11.9*s), (1.9*s, 10.*s), (0, 9.6*s)], kind, 22, tone=tone); lathe(P(x, y, z+5.2*s), [(4.85*s, 0), (5.15*s, .2*s), (5.15*s, .9*s), (4.8*s, 1.1*s)], kind, 22, tone=tone+.25)      # of clay
def stool(x, y, z=0., h=7., r=3.4): lathe(P(x, y, z+h-1.1), [(0, 0), (r, 0), (r+.15, .3), (r, 1.1), (0, 1.1)], WOOD, 16, tone=.75); [beam(P(x+math.cos(a)*r*.95, y+math.sin(a)*r*.95, z), P(x+math.cos(a)*r*.5, y+math.sin(a)*r*.5, z+h-1), .9, .9, WOOD, tone=.4) for a in (.5, 2.6, 4.7)]
def highback(x, y, z=0., turn=0.):                                                                                      # a guard's chair: turned posts with knobs, higher than the head of whoever nods off in it, a thick green cushion
    a = At(x, y, z, turn); [a.turn(s*4., 3.7, 0, [(0, 0), (.95, 0), (.95, 5.6), (1.2, 6.2), (1.2, 7.8), (.8, 8.6), (.95, 12.), (.7, 15.6), (1.15, 16.4), (.7, 17.2), (.85, 23.), (.6, 23.8), (1.15, 24.9), (.7, 26.), (0, 26.3)], WOOD, 12, .8) for s in (-1, 1)]; [a.box(s*4.-.8, s*4.+.8, -4.2, -2.6, 0, 6.2, WOOD, .3, .7) for s in (-1, 1)]
    a.box(-4.9, 4.9, -4.5, 4.4, 5.6, 7.1, WOOD, .35, .85); [a.box(s*4.-.45, s*4.+.45, -2.8, 3.2, 2.4, 3.4, WOOD, .2, .6) for s in (-1, 1)]; a.box(-3.4, 3.4, -3.9, -3., 4., 5.6, WOOD, .25, .6); a.box(-3.6, 3.6, 3.2, 4.2, 20.2, 22.8, WOOD, .35, .95); a.box(-3.6, 3.6, 3.2, 4.2, 9.6, 11.2, WOOD, .3, .8); [a.box(u-.75, u+.75, 3.4, 4., 11.2, 20.2, WOOD, .2, .75) for u in (-2.2, 0, 2.2)]; cushion(a.p(0, -.5, 7.), 3.9, 3.5, 1.7, GREEN, .8, a.ax)
def bare_table(x, y, z=0., w=17., d=11., h=11.2, turn=0.):                                                               # of thick boards
    a = At(x, y, z, turn); n = max(2, round(d/3.6)); [a.box(-w/2, w/2, -d/2+d*i/n+.06, -d/2+d*(i+1)/n-.06, h-1.3, h, WOOD, .25, R.uniform(.5, .9)) for i in range(n)]; [a.box(s*(w/2-1.8)-.9, s*(w/2-1.8)+.9, t*(d/2-1.6)-.9, t*(d/2-1.6)+.9, 0, h-1.3, WOOD, .25, .4) for s in (-1, 1) for t in (-1, 1)]; [a.box(-w/2+1.8, w/2-1.8, t*(d/2-1.6)-.4, t*(d/2-1.6)+.4, h-3.4, h-1.3, WOOD, .2, .3) for t in (-1, 1)]; a.box(-w/2+1.8, w/2-1.8, -.5, .5, 2.4, 3.6, WOOD, .2, .35); return z+h
def workbench(x0, x1, y, z=0., d=10.5, h=12.):                                                                            # with a vice, and what is being worked on
    top = bare_table((x0+x1)/2, y, z, x1-x0, d, h); a = At(x0+4, y-d/2, z+h); a.box(-1.6, 1.6, -2., -.8, -2.8, .6, STEEL, .2, .5); a.bar((0, -2.6, -1.2), (0, .8, -1.2), .7, .7, IRON, .6); a.bar((-2., -2.7, -1.2), (2., -2.7, -1.2), .5, .5, IRON, .8); return top
def heap_straw(x0, y0, x1, y1, z, h=2.4, n=700, ragged=3.5, name='rugs'):                                                 # loose straw, thin towards its rim
    G.name(name); X_, Y_ = np.meshgrid(np.linspace(x0, x1, int((x1-x0)/2.2)+2), np.linspace(y0, y1, int((y1-y0)/2.2)+2)); e = np.minimum(np.minimum(X_-x0, x1-X_), np.minimum(Y_-y0, y1-Y_))-ragged*fbm(X_*.11, Y_*.11, 41); H_ = np.where(e > 0, h*(.45+.8*fbm(X_*.09+4, Y_*.09, 42))*np.sqrt(np.clip(e/5, 0, 1)), -.4); sheet(np.stack([X_-OX, OY-Y_, z+H_], 2), STRAW, H_[:-1, :-1] > -.3, tone=.45)
    a = np.column_stack([R.uniform(x0, x1, n), R.uniform(y0, y1, n)]); k = np.minimum(np.minimum(a[:, 0]-x0, x1-a[:, 0]), np.minimum(a[:, 1]-y0, y1-a[:, 1])) > ragged*.3; a = a[k]; hh = np.array([np.interp(x, X_[0], H_[min(int((y-y0)/(y1-y0)*(len(H_)-1)), len(H_)-1)]) for x, y in a]); t = R.uniform(0, math.pi, len(a)); up = R.uniform(-.18, .25, len(a)); d = np.column_stack([np.cos(t)*np.cos(up), np.sin(t)*np.cos(up), np.sin(up)]); s = np.cross((0, 0, 1.), d); s /= np.linalg.norm(s, axis=1)[:, None]
    boxes(np.column_stack([a[:, 0]-OX, OY-a[:, 1], z+np.maximum(hh, 0)+.35]), np.stack([d, s, np.cross(d, s)], 1), np.column_stack([R.uniform(1.6, 4., len(a)), np.full(len(a), .22), np.full(len(a), .14)]), STRAW, .03, R.uniform(.3, 1., len(a)))
def bale(x, y, z=0., w=13., d=9., h=8., turn=0.):                                                                          # a bale of straw, tied twice
    a = At(x, y, z, turn); a.box(-w/2, w/2, -d/2, d/2, 0, h, STRAW, .7, .5); n = 90; u = R.uniform(-w/2, w/2, n); v = R.uniform(0, h, n); t = R.uniform(-.5, .5, n); boxes(np.array([a.p(p, -d/2-.05, q) for p, q in zip(u, v)]), np.stack([np.stack([a.ax[0]*math.cos(k)+np.array((0, 0, math.sin(k))), a.ax[1], np.cross(a.ax[0]*math.cos(k)+np.array((0, 0, math.sin(k))), a.ax[1])]) for k in t]), (1.6, .22, .2), STRAW, .03, R.uniform(.25, 1., n)); [a.box(s*w*.24-.3, s*w*.24+.3, -d/2-.3, d/2+.3, -.05, h+.3, WOOD, .1, .7) for s in (-1, 1)]
def wattle(x0, x1, y, z=0., h=11., deep=0.):                                                                               # a low woven fence of willow
    n = max(2, round((x1-x0)/5.5)); xs = np.linspace(x0+.8, x1-.8, n+1); [limb(P(x, y, z), P(x+R.uniform(-.3, .3), y, z+h+R.uniform(.4, 2.2)), .75, .6, WOOD, 8, R.uniform(.3, .6)) for x in xs]; k = round(h/1.25)
    for j in range(k): t = np.linspace(x0, x1, (n+1)*5); q = [P(x, y+1.05*math.cos((x-xs[0])/(xs[1]-xs[0])*math.pi+(math.pi if j % 2 else 0)), z+.8+j*1.25) for x in t]; tone = R.uniform(.35, .9); [beam(a, b, .62, 1.05, WOOD, tone=tone, bevel=.15) for a, b in zip(q, q[1:])]
def workclock(x, y, z=0., s=.62):                                                                                            # a table clock with its works laid open
    a = At(x, y, z); a.box(-4.2*s, 4.2*s, -2.6*s, 2.6*s, 0, 1.8*s, WOOD, .3, .6); a.box(-3.4*s, 3.4*s, -1.9*s, 1.9*s, 1.8*s, 11*s, WOOD, .3, .45); lathe(a.p(0, -1.9*s, 7.4*s), [(2.6*s, 0), (3.2*s, 0), (3.2*s, .7*s), (2.6*s, .8*s)], BRASS, 20, (0, -1, 0), .8); lathe(a.p(0, -1.9*s, 7.4*s), [(2.6*s, .4*s), (0, .4*s)], LINEN, 20, (0, -1, 0), .8); a.bar((0, -2.5*s, 7.4*s), (0, -2.5*s, 9.5*s), .3, .2, IRON); a.bar((0, -2.5*s, 7.4*s), (1.4*s, -2.5*s, 6.6*s), .3, .2, IRON); [a.bar((-3.6*s+i*.9*s, 0, 11*s+(3-abs(i-4))*.6*s), (-3.6*s+(i+1)*.9*s, 0, 11*s+(3-abs(i-3))*.6*s), 4.2*s, .8*s, WOOD, .7) for i in range(8)]
def musicbox(x, y, z=0.):                                                                                                     # the golden one: a drum with pins behind glass, a crank, a horn
    a = At(x, y, z); a.box(-8.6, 8.6, -4.2, 4.2, 0, 2., WOOD, .35, .5); a.box(-8., 8., -3.7, 3.7, 2., 12.6, BRASS, .4, .6); a.box(-6.4, 6.4, -4.1, -3.6, 4., 11., IRON, .1, .1); lathe(a.p(-5.8, -3.6, 7.4), [(0, 0), (2.3, 0), (2.3, 11.6), (0, 11.6)], BRASS, 20, (1, 0, 0), .9); boxes(np.array([a.p(R.uniform(-5.4, 5.4), -3.6-2.35*math.cos(t), 7.4+2.35*math.sin(t)) for t in R.uniform(-1., 1.3, 60)]), I3, (.16, .2, .16), STEEL, .03, 1.)
    [a.box(u-.5, u+.5, -4.5, -3.6, 3.4, 11.6, BRASS, .2, .95) for u in (-6.6, 0, 6.6)]; [a.box(-7, 7, -4.5, -3.6, v-.5, v+.5, BRASS, .2, .95) for v in (3.5, 11.5)]; a.box(-8.8, 8.8, -4.4, 4.4, 12.6, 14.2, BRASS, .4, .85); q = [(math.cos(t)*7.4, math.sin(t)*6.) for t in np.linspace(0, math.pi, 11)]; [a.bar((p[0], 0, 14.+p[1]), (r[0], 0, 14.+r[1]), 2.2, 6.4, BRASS, .6) for p, r in zip(q, q[1:])]; a.box(-6.6, 6.6, -2.2, 2.2, 14, 16.4, BRASS, .3, .4); lathe(a.p(0, -3., 16.9), [(0, 0), (2.2, 0), (2.2, .7), (1.5, 1.), (0, 1.1)], RED, 18, (0, -1, 0), .9); a.bar((8.6, 0, 8), (10.4, 0, 8), .7, .7, IRON); a.bar((10.3, 0, 8), (10.3, 0, 4.6), .7, .7, IRON); ball(a.p(10.9, 0, 4.4), .9, WOOD, .8); [lathe(a.p(s*7.6, -3.2, 14.2), [(0, 0), (.9, 0), (.6, 1.), (1.1, 2.1), (0, 3.2)], BRASS, 10, tone=.95) for s in (-1, 1)]
def sea_chart(f, u, v, w=30., h=20., cell=.42):                                                                                  # a framed chart of the coast: land, sea, a compass, the dotted line of a ship
    f = proud(f, .9); nx, ny = int(w/cell), int(h/cell); X_, Y_ = np.meshgrid((np.arange(nx)+.5)/nx, (np.arange(ny)+.5)/ny); k = np.full(X_.shape, STEEL, np.uint8); t = .02+.10*fbm(X_*9, Y_*6, 3); a = w/h
    land = np.maximum.reduce([1-np.hypot((X_-cx)*a/rx, (Y_-cy)/ry) for cx, cy, rx, ry in ((.16, .66, .50, .42), (.34, .84, .44, .24), (.86, .30, .36, .44), (.74, .12, .36, .22), (.56, .52, .10, .09))])+.75*(fbm(X_*7.5*a, Y_*7.5, 19, 4)-.5); on = land > .10
    S = lambda m, kk, tt: (k.__setitem__(m, kk), t.__setitem__(m, tt)); S((land > -.10) & ~on, STEEL, .42); S(on, GREEN, .95); S(land > .42, PAINT, .25); S((land > .05) & (land < .13), WOOD, .05)
    for (x0, y0), (x1, y1), b in (((.37, .60), (.68, .36), .07),): q = np.linspace(0, 1, 9); [S(np.hypot((X_-(x0+(x1-x0)*e))*a, Y_-(y0+(y1-y0)*e-b*math.sin(e*math.pi))) < .020, RED, .9) for e in q]; S(np.hypot((X_-x0+.03)*a, Y_-y0-.02) < .035, RED, .9); S(np.hypot((X_-x1-.03)*a, Y_-y1+.02) < .035, RED, .9)
    cx, cy = .58, .84; dx, dy = np.abs(X_-cx)*a, np.abs(Y_-cy); S((dx*3.4+dy < .13) | (dx+dy*3.4 < .13), LINEN, .9); S((dx*3.4+dy < .13) & (Y_ > cy), RED, .8)
    e = np.minimum(np.minimum(X_, 1-X_)*w, np.minimum(Y_, 1-Y_)*h); S(e < 1.7, LINEN, .35); S((e > .9) & (e < 1.3), WOOD, .2)
    U, V = np.meshgrid(np.linspace(-w/2, w/2, nx+1), np.linspace(-h/2, h/2, ny+1)); q = f.o+(u+U)[..., None]*f.u+(v+V)[..., None]*f.z+np.full(U.shape, .9)[..., None]*f.n; A, B, C_, D_ = (r.reshape(-1, 3) for r in (q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1])); kk = k.ravel(); sh = np.column_stack([np.clip(t, 0, 1).ravel(), np.zeros(kk.size), np.full(kk.size, .5)]); G.add(np.concatenate([np.stack([A, B, C_], 1), np.stack([A, C_, D_], 1)]), np.r_[kk, kk], np.r_[sh, sh])
    [f.box(*q, .3, 1.9, WOOD, .3, .75) for q in ((u-w/2-1.4, u+w/2+1.4, v+h/2, v+h/2+1.5), (u-w/2-1.4, u+w/2+1.4, v-h/2-1.5, v-h/2), (u-w/2-1.5, u-w/2, v-h/2, v+h/2), (u+w/2, u+w/2+1.5, v-h/2, v+h/2))]
# ---- what Sabin loved: his tea, his dishes, his flowers
def teacup(c, kind=LINEN, tone=.85): lathe(c, [(0, 0), (1.9, 0), (2.1, .3), (1.2, .35), (.7, .5), (1.2, 1.2), (1.35, 2.2), (1.15, 2.2), (.9, 1.3), (0, 1.1)], kind, 16, tone=tone)
def woodtub(x, y, z=0., r=5.2, h=8.2):                                                                                        # firewood in a tub with hoops of steel, beside the stove
    pail(x, y, z, r, h, False); c = P(x, y, z); [lathe(c+(0, 0, v), [(r*(.8+.2*v/h)+.1, 0), (r*(.8+.2*v/h)+.5, .1), (r*(.8+.2*v/h)+.5, 1.), (r*(.8+.2*v/h)+.1, 1.1)], STEEL, 20, tone=.6) for v in (1.6, h-1.2)]
    for i in range(9): t = i*2.4; d = np.array((math.cos(t), math.sin(t), 0))*r*(.16+.16*(i % 3)); n = unit(np.array((d[0]*.10+R.uniform(-.05, .05), d[1]*.10, 1.))); L = R.uniform(7.5, 11.); u = unit(np.cross(n, (math.cos(t*3), math.sin(t*3), 0))); boxes(c+d+(0, 0, 1.4)+n*L/2, np.stack([u, np.cross(n, u), n]), (R.uniform(.7, 1.1), R.uniform(.6, .9), L/2), WOOD, .2, R.uniform(.35, 1.))
def tins(f, u0, u1, v, w=2.5):                                                                                               # tea in tins and little jars
    u = u0+1.6; i = 0
    while u < u1-1.2: k = (RED, GREEN, BRASS, PAINT, GREEN)[i % 5]; r = R.uniform(1.15, 1.5); h = R.uniform(2.8, 4.2); lathe(f.p(u, v, w), [(0, 0), (r, 0), (r, h), (r*.9, h+.1), (r*.9, h+.7), (0, h+.8)], k, 14, tone=.7); lathe(f.p(u, v+h*.25, w), [(r+.03, 0), (r+.06, .05), (r+.06, h*.4), (r+.03, h*.45)], LINEN, 14, tone=.5); u += 2*r+R.uniform(.5, 1.1); i += 1
def cups_on_hooks(f, u0, u1, v, w=2.6): [(f.box(u-.14, u+.14, v-.9, v, w-.15, w+.15, BRASS, .05, .8), lathe(f.p(u, v-3.1, w), [(0, 0), (.8, 0), (1.15, .8), (1.2, 2.1), (1., 2.1), (.8, .7), (0, .5)], (LINEN, PAINT)[i % 2], 14, tone=.85)) for i, u in enumerate(np.linspace(u0, u1, max(2, round((u1-u0)/3.6)+1)))]
BLUE = MUD                                                                                                                   # in the cabin nothing is made of brick: that number has the blue of its flowers there, see BLOOM in world.hlsl
def daisies(c, rx, ry, h, n, s=1., high=5.):                                                                                 # blue ones with a yellow eye, so many of them that one hardly sees the leaves; c: the earth they grow in
    c = np.asarray(c, float); k = np.arange(n)+.5; r = np.sqrt(k/n); t = k*2.39996; X_, Y_ = np.cos(t)*r, np.sin(t)*r
    for x, y, q in zip(X_, Y_, r):
        e = unit(np.array((x*.9, y*.75-.38, 1.15-.35*q))); d = c+(x*rx, y*ry, h+high*(1-q*q)**.5+R.uniform(-.5, .5)); beam(c+(x*rx*.45, y*ry*.45, 0), d, .28, .28, GREEN, tone=.5); u = unit(np.cross(e, (.2, 1., .1))); v = np.cross(e, u); a0 = R.uniform(0, 1.); w = s*R.uniform(.9, 1.12); m = 7; tone = R.uniform(.35, 1.); T, K = [], []
        for i in range(m):
            a = a0+i*2*math.pi/m; g, o = u*math.cos(a)+v*math.sin(a), -u*math.sin(a)+v*math.cos(a); p = [d+g*.35*w, d+g*1.25*w+o*.62*w+e*.14*w, d+g*1.95*w+o*.34*w-e*.05*w, d+g*1.95*w-o*.34*w-e*.05*w, d+g*1.25*w-o*.62*w+e*.14*w]; T += [(p[0], p[4], p[1]), (p[1], p[4], p[3]), (p[1], p[3], p[2])]; K += [R.uniform(-.25, .25)]*3
        q_ = np.array(T); n_ = np.cross(q_[:, 1]-q_[:, 0], q_[:, 2]-q_[:, 0])@e < 0; q_[n_] = q_[n_][:, ::-1]; G.add(np.concatenate([q_, q_[:, ::-1]]), BLUE, np.column_stack([np.clip(np.r_[K, K]+tone, 0, 1), np.r_[np.ones(len(K)), np.zeros(len(K))], np.full(2*len(K), tone)])); lathe(d, [(.72*w, 0), (.6*w, .34*w), (0, .5*w)], BRASS, 8, e, .95)
    for i in range(int(n*1.5)):                                                                                              # leaves around the rim and between them
        t = i*2.39996; r = math.sqrt(R.uniform(.25, 1.1)); e = np.array((math.cos(t), math.sin(t))); b = c+(e[0]*rx*r*.6, e[1]*ry*r*.6, h*.35); L = R.uniform(2.2, 3.8)*s; d = unit(np.array((e[0], e[1], R.uniform(-.1, .8)))); o = np.array((-e[1], e[0], 0))*.8*s; g = np.array([(b, b+d*L*.5-o, b+d*L), (b, b+d*L, b+d*L*.5+o)]); G.add(np.concatenate([g, g[:, ::-1]]), GREEN, (R.uniform(.3, 1.), 0, R.random()))
def open_crate(x, y, z=0., w=14., d=11., h=8.4, turn=0., full=None):                                                         # boards with gaps between them, strips of tin on the corners
    a = At(x, y, z, turn); a.box(-w/2+.3, w/2-.3, -d/2+.3, d/2-.3, .2, .9, WOOD, .15, .3); k = 3
    for i in range(k): p, q = .3+i*h/k+.15, .3+(i+1)*h/k-.15; [a.box(-w/2, w/2, s*d/2-.45, s*d/2+.45, p, q, WOOD, .2, R.uniform(.35, .85)) for s in (-1, 1)]; [a.box(s*w/2-.45, s*w/2+.45, -d/2+.45, d/2-.45, p, q, WOOD, .2, R.uniform(.35, .85)) for s in (-1, 1)]
    [a.box(s*w/2-.9 if s > 0 else -w/2-.6, w/2+.6 if s > 0 else -w/2+.9, t*d/2-.9 if t > 0 else -d/2-.6, d/2+.6 if t > 0 else -d/2+.9, 0, h+.7, STEEL, .2, .3) for s in (-1, 1) for t in (-1, 1)]
    if full is None: return
    a.box(-w/2+.5, w/2-.5, -d/2+.5, d/2-.5, h-3.4, h-2.6, WOOD, .1, .1); nx, ny = int((w-2)/3.4), int((d-2)/3.2)
    for i in range(nx):
        for j in range(ny):
            c = a.p((i+.5-nx/2)*3.5+R.uniform(-.25, .25), (j+.5-ny/2)*3.2+R.uniform(-.25, .25), h-1.3+R.uniform(-.2, .5))
            if full == 'greens': lathe(c, [(0, -1.5), (1.3, -1.1), (1.8, 0), (1.4, 1.), (.5, 1.5), (0, 1.4)], GREEN, 11, tone=R.uniform(.7, 1.)); [G.add(np.array([(c+o*1.5, c+o*2.3+p*.9+(0, 0, .6), c+o*2.2-p*.9+(0, 0, .7))]*1), GREEN, (R.uniform(.5, .9), 1, .5)) for o, p in ((np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))) for t in np.arange(5)*1.26+R.random())]
            else: ball(c, 1.45, (RED, RED, GREEN)[(i+j) % 3], R.uniform(.75, 1.), .9, 10)
def straw_mat(u, v, W, H): e = np.minimum(W/2-np.abs(u), H/2-np.abs(v)); k = np.full(u.shape, PAINT); t = .10+.20*((np.floor(u/1.6)+np.floor(v/1.6)) % 2)+.25*fbm(u*.12+9, v*.12, 5)-.16*np.exp(-((u/9)**2+(v/7)**2)); k[e < 2.2] = GREEN; t[e < 2.2] = .3; return k, t      # worn in the middle, where his feet stood
# ---- passages and the prison
def grille(f, a, b, h, v0=0., step=3.7):                                                                                  # iron bars between u = a and b
    G.name('bars'); [f.box(a, b, q0, q1, -1., 1., IRON, .25, .6) for q0, q1 in ((v0+.4, v0+2.), (v0+(h-v0)*.52-.8, v0+(h-v0)*.52+.8), (h-1.8, h))]; n = max(1, round((b-a)/step)); [lathe(f.p(u, v0, 0), [(0, 0), (.68, 0), (.68, h-v0-1), (0, h-v0-1)], IRON, 9, tone=R.uniform(.4, .7)) for u in np.linspace(a+.9, b-.9, n+1)]
def pier(x, y, z, H, r=6.4):                                                                                              # a round pillar of old stones, half in the wall
    G.name('columns'); c = P(x, y, z); lathe(c, [(0, 0), (r+2.4, 0), (r+2.4, 3.4), (r+.9, 5.2), (0, 5.2)], STONE, 20, tone=.7); n = max(2, round((H-12)/8.4)); d = (H-12)/n
    [lathe(c+(R.uniform(-.25, .25), 0, 5.2+i*d+.12), [(r-.7, 0), (r, .7), (r+.25, d/2), (r, d-.9), (r-.7, d-.24)], STONE, 20, tone=R.uniform(.3, .8)) for i in range(n)]; lathe(c+(0, 0, H-6.8), [(0, 0), (r+.3, 0), (r+2.2, 3.), (r+2.2, 6.), (0, 6.)], STONE, 20, tone=.75)
def warren(W, z=0., H=TOP, kind=MUD, pave='cellar', gaps=(), skip=(), over={}, low=7.5, plank=True, hide=8.):            # floors and walls of passages and small rooms straight from the tiles where somebody can walk (set W).  A wall gets no higher than what is left visible behind it allows.  gaps: tiles whose front edge is open; skip: (column, row, 'N', 'W' or 'E') without a wall; over: another height for the wall behind (column, row)
    rows = range(min(r for c, r in W), max(r for c, r in W)+2); I_ = lambda c, r: (c, r) in W; act = {}; tall = {}
    def runs(cs): cs = sorted(cs); return [(a, b) for a, b in zip([c for c in cs if c-1 not in cs], [c for c in cs if c+1 not in cs])]
    for r in rows:
        now = runs({c for c, q in W if q == r})
        for q in [q for q in act if q not in now]: paved([(q[0]*16-3, act.pop(q)*16, q[1]*16+19, r*16)], z, pave)
        for q in now: act.setdefault(q, r)
    for r in rows:
        north_ = {c for c, q in W if q == r and not I_(c, r-1)}
        for c in north_: b = max([q for p, q in W if p == c and q < r], default=None); tall[c, r] = over.get((c, r), H if b is None else max(10., min(H, (r*16-6-(b+1)*16+hide)/1.11)))
        todo = sorted(c for c in north_ if (c, r, 'N') not in skip)
        while todo:
            c0 = c1 = todo.pop(0); h = tall[c0, r]
            while todo and todo[0] == c1+1 and abs(tall[todo[0], r]-h) < 9: c1 = todo.pop(0); h = min(h, tall[c1, r])
            x0, x1 = c0*16+(5 if I_(c0-1, r) and c0-1 not in north_ else -5 if not I_(c0-1, r) else 0), c1*16+16+(-5 if I_(c1+1, r) and c1+1 not in north_ else 5 if not I_(c1+1, r) else 0); G.name('walls'); laid([(x0, r*16-6), (x1, r*16-6)], z, h, kind, posts=h > 34); paved([(x0+2, r*16-8, x1-2, r*16)], z, pave)
        G.name('sills')
        for c0, c1 in runs({c for c, q in W if q == r and not I_(c, r+1) and (c, r) not in gaps}): front([(c0*16+(5 if I_(c0-1, r) and I_(c0-1, r+1) else -5 if not I_(c0-1, r) else -2), r*16+16), (c1*16+16+(-5 if I_(c1+1, r) and I_(c1+1, r+1) else 5 if not I_(c1+1, r) else 2), r*16+16)], z, plank=plank)
    for s, d in (('W', -1), ('E', 1)):
        for c in sorted({c for c, r in W}):
            for r0, r1 in runs({r for p, r in W if p == c and not I_(c+d, r) and (c, r, s) not in skip}):
                x = c*16-5 if s == 'W' else c*16+21; h = tall.get((c, r0), low); y0 = r0*16-6 if (c, r0) in tall else r0*16+(4 if I_(c, r0-1) else 0); y1 = r1*16+16-(6 if I_(c, r1+1) else 0); L = y1-y0; e = tall.get((c+d, r1+1), 0) if I_(c, r1+1) else 0      # e: a wall that ends at this way; it is a good deal thicker than a board
                if e > low+4 and L > 9: D = min(15, L*.6); G.name('walls'); flank(*(((x, y1), (x, y1-D)) if s == 'W' else ((x, y1-D), (x, y1))), z, e, kind=kind, low=low, full=1.); y1 -= D; L -= D
                if L > 4: G.name('walls'); flank(*(((x, y1), (x, y0)) if s == 'W' else ((x, y0), (x, y1))), z, max(h, low+.5), kind=kind, low=low, **(dict(full=1.) if h < low+4 else dict(full=min(.3, 12/L), end=min(.92, 52/L))))
def lamp_at(c, r, power, z=0., v=38., u=8.): G.name('lights'); sconce(north(c*16, c*16+16, r*16-6, z), u, v, power)
def chest_of(i): c, r = plan_.CHESTS[i]; G.name('chest %d' % i); strongbox(c*16+8, r*16+8, plan_.level(c, r, r*16+8), *plan_.DOORS[i][3:])
def open_chest(x, y, z=0.): strongbox(x, y, z, None, 0)                                                                       # somebody has been here before
def rugs(*q): G.name('rugs'); [rug(*v) for v in q]
from furniture import _weave                                                                                         # the carpets themselves are the same as in the houses of Narshe: ochre, scarlet, russet, great
def runner(u, v, W, H):                                                                                              # a long red carpet: dark lozenges with a golden star, a border of two golden lines
    e, k, t, s = _weave(u, v, W, H, RED, .45); a = np.abs((u/12.+.5) % 1-.5)*2; b = np.abs((v/12.+.5) % 1-.5)*2; d = a+b; s(np.abs(d-1) < .13, RED, .12); s(d < .30, BRASS, .4); s(e < 4.6, RED, .2); s((e > 3.6) & (e < 4.6), BRASS, .45); s((e > 1.2) & (e < 2.2), BRASS, .35); return k, t
def end(cast, panes=(), sun=.5): G.name('dark'); finish(plan_, ((.20, .58, .76), sun), list(panes), cast)
