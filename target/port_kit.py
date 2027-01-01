"""What South Figaro is made of: half-timbered houses on stone footings, blue slates, railings with stone balls, quays of rough blocks, vaults over the canals.  Used by port_scene.py inside Blender.
x and y are pixels of the original map, z is up, 15 units are one metre."""
from castle_kit import *
import town_kit
BRICK, TRIM, WOOD, IRON, GLASS, TURF, SLATE, PLASTER, BRASS, SLAB, COBBLES, QUAY, DARK, NEW, WATER, LEAF = range(16)                          # see TOWN in world.hlsl
LEAVES, UP_, DOWN_, TURNING = 1, 2, 3, 4                                                                            # the parts that move: the leaves of the doors, the buckets that rise and those that sink, the wheels in the pumps
tan = lambda a: math.tan(math.radians(a))
def tri(f, pts, kind, tone=.5): G.add(np.array([f.p(*p) for p in pts])[None], kind, (tone, 0, .5))
def poly(f, pts, w, kind, tone=.5): p = [f.p(u, v, w) for u, v in pts]; G.add(np.array([(p[0], p[i], p[i+1]) for i in range(1, len(p)-1)]), kind, (tone, 0, R.random()))

# ---- roofs
def slates(e0, e1, r0, r1, eave=3.4, verge=2.6, left=True, right=True, sag=.9, worn=.06):                           # one side of a roof, from the eaves e0 e1 up to the ridge r0 r1, seen from outside: overlapping slates on boards, a little sunk in the middle
    e0, e1, r0, r1 = [np.asarray(q, float) for q in (e0, e1, r0, r1)]; U = unit(e1-e0); up = r0-e0; up = up-U*(up@U); S = unit(up); N = np.cross(U, S); o = e0-S*eave-(U*verge if left else 0); L = np.linalg.norm(e1-e0)+verge*(left+right); D = np.linalg.norm(up)+eave; ax = np.stack([U, S, N])
    dip = lambda u, v: -sag*min(1, L/90)*np.sin(np.pi*np.clip(u/L, 0, 1))**1.4*np.sin(np.pi*np.clip((v+2)/(D+6), 0, 1)); T = lambda u, v, n=0.: o+np.multiply.outer(u, U)+np.multiply.outer(v, S)+np.multiply.outer(n+dip(np.asarray(u, float), np.asarray(v, float)), N)
    boxes(T(L/2, D/2-1.6, -2.), ax, (L/2-.3, D/2-1.6, .5), WOOD, .1, .2); E = 5.; a = math.atan(.80/E); tilt = np.stack([U, S*math.cos(a)-N*math.sin(a), N*math.cos(a)+S*math.sin(a)]); C, H, V, Q = [], [], [], []
    for j in range(int(math.ceil(D/E))):
        x = -(2.9 if j % 2 else 0)-R.uniform(0, .6)
        while x < L-.3:
            e = x+R.uniform(5.2, 6.6); l, q = max(x, 0), min(e, L)
            if q-l > .8: ln = min(E*1.45, D-j*E+.8); slip = R.random() < worn; C.append(((l+q)/2, j*E+ln/2+R.uniform(-.3, .2)-(1.2 if slip else 0), .38+R.uniform(0, .16))); H.append(((q-l)/2-.10, ln/2, .40)); V.append(R.uniform(.30, .70) if R.random() < .86 else R.uniform(.08, .92))
            x = e
    C = np.array(C); boxes(o+np.outer(C[:, 0], U)+np.outer(C[:, 1], S)+np.outer(C[:, 2]+dip(C[:, 0], C[:, 1]), N), tilt, np.array(H), SLATE, .14, np.array(V))
    for u, on in ((-.2, left), (L+.2, right)):                                                                          # barge boards along the gables
        if on: [beam(T(u, D*i/4-.4*(i == 0), -1.95), T(u, D*(i+1)/4+.4*(i == 3), -1.95), 1.1, 3.6, WOOD, N, .45, .3) for i in range(4)]
    for u in np.arange(3, L-2, 8.4): beam(T(u, -.2, -2.4), T(u, eave+2, -2.4), 1.5, 1.7, WOOD, N, .25)
    beam(T(.6, .2, -1.6), T(L/2, .2, -1.6), 1.0, 2.2, WOOD, N, .4), beam(T(L/2, .2, -1.6), T(L-.6, .2, -1.6), 1.0, 2.2, WOOD, N, .4)
def ridge(a, b, ends=(1, 1), sag=.9):                                                                                # half round tiles along the top, with a knob at the ends
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b-a); L = np.linalg.norm(b-a); n = max(2, int(L/5.4)); s = np.cross((0, 0, 1), d); h = lambda u: -sag*min(1, L/90)*np.sin(np.pi*np.clip(u/L, 0, 1))**1.4*.3
    for i in range(n): u = (i+.5)*L/n; lathe(a+d*(u-L/n/2)+(0, 0, h(u)-.5), [(1.75, 0), (1.95, .25), (1.8, L/n+.2)], SLATE, 9, d, R.uniform(.45, 1.))
    for on, p in zip(ends, (a, b)):
        if on: lathe(p+(0, 0, .9), [(1.5, 0), (1.5, 1.), (.7, 1.6), (1.35, 2.7), (1.35, 3.5), (.5, 4.6), (0, 4.9)], SLATE, 10, tone=.9)
def gable_roof(x0, x1, yb, yf, z, rise, over=3.6, verge=2.6, back=False):                                           # ridge from north to south, its gable looks at us
    m, H = (x0+x1)/2, z+rise; slates(P(x0, yb, z), P(x0, yf+over, z), P(m, yb, H), P(m, yf+over, H), left=back, right=True, verge=.2); slates(P(x1, yf+over, z), P(x1, yb, z), P(m, yf+over, H), P(m, yb, H), left=True, right=back, verge=.2); ridge(P(m, yf+over+.4, H+.9), P(m, yb, H+.9), (1, back))
    for u, sd in ((x0, 1), (x1, -1)): beam(P(m, yf+over-1, H-4.2), P(u, yf+over-1, z-4.2), 1.5, 3.2, WOOD, (0, -1, 0), .25) if 0 else None
def eaves_roof(x0, x1, yb, yf, z, rise, verge=2.8, ends=(1, 1), part=.5):                                           # ridge from west to east, its eaves look at us
    ry, H = yf+(yb-yf)*part, z+rise; slates(P(x0, yf, z), P(x1, yf, z), P(x0, ry, H), P(x1, ry, H), verge=verge, left=bool(ends[0]), right=bool(ends[1])); q = [P(x1+verge, yb-2, z-1.5), P(x0-verge, yb-2, z-1.5), P(x0-verge, ry, H), P(x1+verge, ry, H)]; G.add([(q[0], q[1], q[2]), (q[0], q[2], q[3])], SLATE, (.3, 0, .5)); ridge(P(x0-verge*.8, ry, H+.9), P(x1+verge*.8, ry, H+.9), ends)
def lean_roof(x0, x1, yb, yf, z, rise, left=True, right=True): slates(P(x0, yf, z), P(x1, yf, z), P(x0, yb, z+rise), P(x1, yb, z+rise), left=left, right=right)

# ---- walls
def footing(f, h=6., w=1.5, u0=0., u1=None): wall(f, u0, f.len if u1 is None else u1, 0, h, h=3.1, big=0, kind=TRIM, rough=.5) if w > 9 else row(f, u0, f.len if u1 is None else u1, 0, h*.52, -2, w, TRIM, 9.) or row(f, u0, f.len if u1 is None else u1, h*.52, h, -2, w-.25, TRIM, 8.)
def bent(f, a, b, sag, wd=2., w0=-.3, w1=.9, tone=None):                                                            # a curved brace
    a, b = np.array(a, float), np.array(b, float); d = b-a; n = np.array((-d[1], d[0]))/np.linalg.norm(d); t = np.linspace(0, 1, 5); p = a+np.outer(t, d)+np.outer(np.sin(np.pi*t)*sag, n); tone = R.uniform(.25, .6) if tone is None else tone
    for q, r in zip(p, p[1:]): e = unit(r-q); x = f.u*e[0]+f.z*e[1]; boxes(f.p((q[0]+r[0])/2, (q[1]+r[1])/2, (w0+w1)/2), np.stack([x, np.cross(f.n, x), f.n]), (np.linalg.norm(r-q)/2+.25, wd/2, (w1-w0)/2), WOOD, .25, tone)
def plastered(f, pts, tone=.5): poly(f, pts, -.15, PLASTER, tone)
def timber(f, v0, v1, holes=(), step=15., rail=.5, braces='ends', solid=True):                                       # posts, rails and curved braces with limewashed clay between; holes: (middle, half width) of doors and windows
    L = f.len; solid and f.box(0, L, v0, v1, -3, -1.2, DARK, .05, .4); f.box(-.4, L+.4, v0, v0+2.8, -.6, 1.5, WOOD, .3, R.uniform(.2, .5)); f.box(-.4, L+.4, v1-2.8, v1, -.6, 1.5, WOOD, .3, R.uniform(.2, .5)); n = max(1, round(L/step))
    us = [u for u in np.linspace(1.4, L-1.4, n+1) if not any(abs(u-c) < h+1.8 for c, h in holes)]
    for c, h in holes: us += [q for q in (c-h-1.5, c+h+1.5) if 2 < q < L-2 and min((abs(q-u) for u in us), default=9) > 3.2]
    us = sorted(us); mid = v0+(v1-v0)*rail
    for u in us: f.box(u-1.45, u+1.45, v0+2.4, v1-2.4, -.6, 1.15, WOOD, .3, R.uniform(.15, .65))
    for i, (a, b) in enumerate(zip([0]+us, us+[L])):
        if b-a < 3.2: continue
        clear = not any(a < c < b for c, h in holes); boxes(f.p((a+b)/2, (v0+v1)/2, -.35), f.ax, ((b-a)/2-.8, (v1-v0)/2-1.8, .45), PLASTER, .1, R.uniform(.25, .8))
        if clear and rail and b-a < 24: f.box(a+1.2, b-1.2, mid-1.1, mid+1.1, -.5, .95, WOOD, .25, R.uniform(.2, .6))
        end = i <= 1 or i >= len(us)-1
        if clear and b-a > 7 and (braces == 'all' or (braces == 'ends' and end)): s = -1 if i <= len(us)//2 else 1; lo, hi = (v0+2.6, mid-1.) if rail else (v0+2.6, v1-2.6); p, q = (a+1.5, b-1.5) if s < 0 else (b-1.5, a+1.5); bent(f, (p, lo+.5), (q, hi), 1.6*s)
def timber_gable(f, v0, rise, hole=None, cross=True):                                                               # the triangle under a roof: a collar beam, a king post, curved braces to both sides
    L = f.len; m = L/2; G.add(np.array([f.p(0, v0, -3), f.p(L, v0, -3), f.p(m, v0+rise, -3)])[None], DARK, (.3, 0, .5)); plastered(f, [(0, v0), (L, v0), (m, v0+rise)], R.uniform(.35, .7)); k = .46; w = lambda v: m*(1-(v-v0)/rise)
    f.bar((0, v0+.6), (m, v0+rise-.5), 2.8, -.5, 1.4); f.bar((L, v0+.6), (m, v0+rise-.5), 2.8, -.5, 1.4); c = v0+rise*k; f.box(m-w(c)+1.5, m+w(c)-1.5, c-1.3, c+1.3, -.5, 1.25, WOOD, .3, .35)
    if hole is None: f.box(m-1.4, m+1.4, v0+.4, v0+rise-2.4, -.5, 1.1, WOOD, .3, .4)
    else: f.box(m-1.3, m+1.3, c+1, v0+rise-2.4, -.5, 1.1, WOOD, .3, .4); [f.box(m+s*hole-1.2, m+s*hole+1.2, v0+.4, c-1, -.5, 1.1, WOOD, .3, .4) for s in (-1, 1)]
    e = (hole or 0)+2
    for s in (-1, 1):
        if m-e > 9: bent(f, (m+s*(m*.80), v0+1), (m+s*(e+.6), c-1.4), 2.2*s, 2.); m-e > 20 and f.box(m+s*(e+(m-e)*.45)-1.1, m+s*(e+(m-e)*.45)+1.1, v0+.5, v0+rise*.28, -.5, .9, WOOD, .25, .4)
        bent(f, (m+s*w(c)*.55, c+1), (m+s*1., c+(rise*(1-k))*.52), 1.2*s, 1.7)
def leaves_at(c, d, size, tone, tip, hue=.5): LEAFY.append((np.asarray(c, float), np.asarray(d, float), size, tone, tip, hue))
LEAFY = []
def window(f, c, v, w=9., h=13., lit=False, shutters=True, box=False, panes=(2, 3), frame=WOOD):                      # small leaded panes in a deep frame, a sill, painted shutters, perhaps a box of flowers
    f.box(c-w/2, c+w/2, v, v+h, -.5, .26, GLASS, .05, .5); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), R.uniform(.16, .26) if lit else R.uniform(.02, .2)), np.full(len(G.s[-1]), R.uniform(.3, 1)), np.full(len(G.s[-1]), 1. if lit else .3)])
    for a, b, d, e in ((c-w/2-1.7, c-w/2, v-.2, v+h+.2), (c+w/2, c+w/2+1.7, v-.2, v+h+.2)): f.box(a, b, d, e, -1.2, 1.7, frame, .25, .3)
    f.box(c-w/2-2.5, c+w/2+2.5, v+h, v+h+2, -1.2, 2.3, frame, .3, .35); f.box(c-w/2-2.9, c+w/2+2.9, v-2, v, -1.2, 3.1, frame, .3, .5)
    for i in range(1, panes[0]): x = c-w/2+w*i/panes[0]; f.box(x-.38, x+.38, v, v+h, 0, .95, frame, .1, .3)
    for i in range(1, panes[1]): y = v+h*i/panes[1]; f.box(c-w/2, c+w/2, y-.3, y+.3, 0, .8, frame, .1, .3)
    if shutters:
        for sd in (-1, 1):
            x0 = c+sd*(w/2+2); x1 = x0+sd*w*.5; a, b = min(x0, x1), max(x0, x1)
            for i in range(3): f.box(a+(b-a)*i/3+.07, a+(b-a)*(i+1)/3-.07, v-.6, v+h+.5, .9, 1.6, NEW, .14, R.uniform(.0, .35))
            for y in (v+h*.18, v+h*.82): f.box(a+.2, b-.2, y-.55, y+.55, 1.5, 2., WOOD, .12, .25)
    if box: flower_box(f, c, v-2, w+4)
    if lit: lamps.append((f.p(c, v+h*.5, 6), 2600.))
def flower_box(f, c, v, w):
    f.box(c-w/2, c+w/2, v-4.2, v-.2, 1.2, 5.2, NEW, .25, .2); f.box(c-w/2+.5, c+w/2-.5, v-.9, v-.3, 1.7, 4.7, DARK, .05, .4); [f.box(c+s*(w/2-1.5)-.5, c+s*(w/2-1.5)+.5, v-6.4, v-4, -.2, 3.4, WOOD, .15, .3) for s in (-1, 1)]
    n = int(w*9); q = np.column_stack([R.uniform(-w/2, w/2, n), R.uniform(-.6, 3.6, n)-1.2*(R.random(n) < .3), R.uniform(1.4, 5.8, n)]); c_ = f.p(c, v)+np.outer(q[:, 0], f.u)+np.outer(q[:, 1], f.z)+np.outer(q[:, 2], f.n); d = np.outer(R.normal(0, .5, n), f.u)+np.outer(np.full(n, .7), f.n)+np.outer(R.uniform(.2, 1, n), f.z); leaves_at(c_, d, np.full(n, 1.6), R.uniform(.2, .8, n), .18)
    m = int(w*1.7); hue = R.choice((.9, .8, .7)); q = f.p(c, v)+np.outer(R.uniform(-w/2, w/2, m), f.u)+np.outer(R.uniform(1.2, 4.6, m), f.z)+np.outer(R.uniform(2, 6.2, m), f.n); flowers(q, hue, .95)
def flowers(p, hue, r=1.):                                                                                          # blossoms of five petals each, without stalks
    m = len(p)
    if not m: return
    t0 = R.uniform(0, 6.3, m); rr = r*R.uniform(.8, 1.25, m); o = np.repeat(p, 5, 0); t = np.repeat(t0, 5)+np.tile(np.arange(5)*2*math.pi/5, m); q = np.repeat(rr, 5); e = lambda u, k: o+np.column_stack([np.cos(u)*q*k, np.sin(u)*q*k*.75-.15*q, .45*q+.35*np.sin(u)*q]); PETALS.append((np.stack([e(t-.55, .8), e(t+.55, .8), o+(0, 0, .1)], 1), hue))
PETALS = []
def door(f, c, w=13.5, h=30., tone=.55):                                                                             # a door of five boards with iron bands and a small window, in a frame; it opens (see src/Parts.cs)
    for a, b in ((c-w/2-2.9, c-w/2), (c+w/2, c+w/2+2.9)): f.box(a, b, 0, h+.6, -3.2, 2.1, WOOD, .35, .35)
    f.box(c-w/2-4, c+w/2+4, h+.6, h+3.8, -3.2, 2.8, WOOD, .4, .4); G.part = LEAVES
    for i in range(5): f.box(c-w/2+w*i/5+.06, c-w/2+w*(i+1)/5-.06, .9, h, -2.2, -1.2, NEW, .16, tone+R.uniform(-.2, .2))
    for y in (5.5, 14.5): f.box(c-w/2, c+w/2-1.6, y-.8, y+.8, -1.3, -.7, IRON, .12, 1.)
    f.box(c-3.6, c+3.6, 18, 25.5, -1.6, -1., GLASS, .05, .2); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .08), np.full(len(G.s[-1]), .6), np.full(len(G.s[-1]), .3)])
    for a, b, d, e in ((c-4.5, c-3.6, 17.1, 26.4), (c+3.6, c+4.5, 17.1, 26.4), (c-4.5, c+4.5, 25.5, 26.5), (c-4.5, c+4.5, 17., 18), (c-.4, c+.4, 18, 25.5), (c-3.6, c+3.6, 21.4, 22.1)): f.box(a, b, d, e, -1.3, -.4, WOOD, .1, .4)
    lathe(f.p(c+w/2-2.2, 14, -1.1), [(0, 0), (.8, .1), (.8, .8), (0, 1.)], BRASS, 10, f.n, .8); G.part = 0
def way_through(f, c, w=13.5, h=30.): return (f, c-w/2-1., c+w/2+1., -1, h+.6)
def doorstep(f, c, w=17.): f.box(c-w/2, c+w/2, -1.5, .5, 1., 8.5, TRIM, .5, .6)
def hall(f, c, seed): town_kit.entry(f, c, seed)                                                                      # boards, a bench, coats on pegs, a lantern

# ---- a house: footprint, where the front stands, floors, holes, roof.  Everything one sees from the south and the sides
def house(name, x0, x1, yb, yf, floors, roof, rise, holes=(), z=0., chim=(), east=True, west=True, jut=1.3, foot=6., braces='all', step=15., ends=(1, 1), dorm=(), part=.5, verge=2.8, over=3.6, back=False, low=0., ground=True):
    G.name(name); G.up = z; W, D, top = x1-x0, yf-yb, floors[-1]; lift = top+1.7; f, e, w = Face(P(x0, yf), P(x1, yf)), Face(P(x1, yf), P(x1, yb)), Face(P(x0, yb), P(x0, yf)); sides = [q for q, on in ((e, east), (w, west)) if on]
    doors = [h for h in holes if h[0] == 'door']; town_kit.HOLES.extend([way_through(f, h[1]) for h in doors]); town_kit.HOLES.extend([(f, h[1]-h[3]/2, h[1]+h[3]/2, h[2], h[2]+h[4]) for h in holes if h[0] == 'gap'])
    if foot and ground: [footing(q, foot) for q in [f]+sides]
    wide = {'door': 9.6, 'win': 6.6, 'box': 6.6, 'small': 5.4, 'bay': 9., 'gap': 0, 'big': 9}; tall = {'door': (0, 34), 'win': (0, 15), 'box': (0, 15), 'small': (0, 10), 'bay': (-13, 25), 'gap': (0, 30), 'big': (0, 17)}; a = foot if ground else low
    for n, b in enumerate(floors):
        o = jut*n if jut else 0.; g = Face(P(x0, yf+o), P(x1, yf+o)); timber(g, a, b, [(h[1], wide[h[0]] if h[0] != 'gap' else h[3]/2) for h in holes if h[0] in wide and h[2]+tall[h[0]][0] < b-2 and h[2]+tall[h[0]][1] > a+2], step=step, braces=braces); [timber(q, a, b, step=14, braces='ends') for q in sides]
        if n+1 < len(floors) and jut: [g.box(u-1.1, u+1.1, b-3.4, b-.2, .5, 1.2+jut*1.6, WOOD, .3, .35) for u in np.linspace(3, W-3, max(2, int(W/11)))]
        a = b
    town_kit.HOLES.clear(); o = jut*(len(floors)-1) if jut else 0.; F = Face(P(x0, yf+o), P(x1, yf+o))
    for h in holes:
        k, u, v = h[:3]; lvl = sum(v > b-1 for b in floors[:-1]); g = Face(P(x0, yf+(jut or 0)*min(lvl, len(floors)-1)), P(x1, yf+(jut or 0)*min(lvl, len(floors)-1)))
        if k == 'door': hall(f, u, int(x0+yf)); door(f, u, tone=h[3] if len(h) > 3 else .55); doorstep(f, u)
        elif k in ('win', 'box'): window(g, u, v, lit=len(h) > 3 and h[3], box=k == 'box')
        elif k == 'big': window(g, u, v, 14, 15, shutters=False, panes=(4, 3), lit=len(h) > 3 and h[3])
        elif k == 'small': window(g, u, v, 7, 8.4, shutters=False, panes=(2, 2))
        elif k == 'bay': bay(g, u, v)
        elif k == 'sign': sign(g, u, v, h[3])
    if roof == 'gable': H = top+rise; timber_gable(F, top, rise, next((h[2]/2+2 for h in holes if h[0] == 'loft'), None)); [window(F, W/2, top+3, h[2], h[3], shutters=False, panes=(2, 2)) for h in holes if h[0] == 'loft']; gable_roof(x0, x1, yb, yf+o, lift, rise, over, back=back)
    elif roof == 'eaves':
        for q, a_, b_ in ((e, 0, D), (w, D, 0)):
            if (q is e and east) or (q is w and west): m = D*part if q is e else D*(1-part); poly(q, [(0, top), (D, top), (m, top+rise)], -.15, PLASTER); q.bar((0, top+.6), (m, top+rise-.5), 2.6, -.5, 1.3); q.bar((D, top+.6), (m, top+rise-.5), 2.6, -.5, 1.3); q.box(m-1.3, m+1.3, top, top+rise-2, -.5, 1.1, WOOD, .3, .4)
        eaves_roof(x0, x1, yb, yf+o, lift, rise, verge, ends, part); [dormer(x, yf+o, lift, rise/(D*part+o*part), bx) for x, bx in dorm]
    elif roof == 'lean':
        for q, lo, hi in ((e, 0, D), (w, D, 0)):
            if (q is e and east) or (q is w and west): poly(q, [(0, top), (D, top), (hi, top+rise)], -.15, PLASTER); q.bar((lo, top+.6), (hi, top+rise-.4), 2.4, -.5, 1.2)
        lean_roof(x0, x1, yb, yf+o, lift, rise, left=west, right=east)
    for c in chim: chimney(*c)
    G.up = 0.
def dormer(x, yf, z, k, box=True):                                                                                   # a small gabled window on a roof with the pitch k (rise over run)
    w, back = 7.2, 5.5; b = z+back*k; h = b+12.5; L = (h-b)/k+1; f = Face(P(x-w, yf-back), P(x+w, yf-back)); f.box(0, 2*w, b-3, h, -L, -.2, DARK, .1, .4); boxes(f.p(w, (b+h)/2, -.3), f.ax, (w-.6, (h-b)/2, .4), PLASTER, .1, .6); window(f, w, b+2.6, 7.4, 8.4, shutters=False, panes=(2, 2), box=box); rise = w*tan(50)
    for u in (.9, 2*w-.9): f.box(u-1, u+1, b-1.5, h, -.5, .9, WOOD, .25, .3)
    for s, q in ((0, Face(P(x-w, yf-back-L), P(x-w, yf-back))), (1, Face(P(x+w, yf-back), P(x+w, yf-back-L)))): poly(q, [(0, h-.1), (0, b) if not s else (0, h-.1), (L, b) if not s else (L, h-.1)][::1] if 0 else ([(0, h), (L, b), (L, h)] if not s else [(0, b), (L, h), (0, h)]), 0, PLASTER, .4)
    f.box(-.3, 2*w+.3, h-1.6, h+.2, -.5, 1.1, WOOD, .25, .3); G.add(np.array([f.p(0, h, -.15), f.p(2*w, h, -.15), f.p(w, h+rise, -.15)])[None], PLASTER, (.5, 0, .5)); [f.bar((u, h+.4), (w, h+rise-.4), 1.9, -.4, 1.1) for u in (0, 2*w)]; y0 = yf-back-(h+rise-b)/k-1; y1 = yf-back+2.2
    slates(P(x-w, y0, h), P(x-w, y1, h), P(x, y0, h+rise), P(x, y1, h+rise), 1.5, .2, left=False, sag=0); slates(P(x+w, y1, h), P(x+w, y0, h), P(x, y1, h+rise), P(x, y0, h+rise), 1.5, .2, right=False, sag=0); ridge(P(x, y1+.4, h+rise+.7), P(x, y0+2, h+rise+.7), (1, 0), 0)
def chimney(x, y, z0, z1, w=10.):                                                                                    # brick, wider at the top, with a pot
    c = P(x, y); n = max(2, round((z1-z0)/3.3))
    for j in range(n):
        z = z0+(z1-z0)*(j+.5)/n; t = w/2+(.9 if j >= n-2 else 0)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m = R.uniform(-.25, .25)+(.9 if j % 2 else -.9); boxes(c+(a*t/2+(m if 1 else 0), b*t/2, z), I, (t/2-.12+abs(m)*.1, t/2-.1, (z1-z0)/n/2-.14), BRICK, .35, None, .4)
    boxes(c+(0, 0, (z0+z1)/2), I, (w/2-.9, w/2-.9, (z1-z0)/2), DARK, .1, .4); boxes(c+(0, 0, z1+.9), I, (w/2+1.9, w/2+1.9, 1.), TRIM, .4, .5); lathe(c+(0, 0, z1+1.8), [(2.9, 0), (2.4, 5.4), (2.8, 5.6), (2.8, 6.8), (2., 6.8), (1.8, 3.)], BRICK, 12, tone=.85)
def bay(f, u, v):                                                                                                    # a round lookout of dark wood with a slated cap
    c = f.p(u, v, 0); lathe(c, [(1.2, -13), (3.4, -9), (7.6, -2.5), (8.9, -1.2), (8.9, .8), (8.2, .9), (8.2, 13.6), (9.4, 14), (9.4, 15.6), (0, 15.6)], WOOD, 10, tone=.35)
    for j, (r0, r1, h0, h1) in enumerate(((11.6, 9.0, 14.6, 17.8), (9.3, 6.6, 17.2, 20.6), (6.9, 4.0, 20.0, 23.6), (4.3, .6, 23.0, 27.2))):                                      # four rings of slates
        n = max(6, int(r0*1.15))
        for k in range(n):
            t = math.pi*(k+.5+(j % 2)*.5)/n*1.0
            if t > math.pi: continue
            d = f.u*math.cos(t)+f.n*math.sin(t); s = np.cross((0, 0, 1), d); up = unit(d*(r1-r0)+f.z*(h1-h0)); boxes(c+d*(r0+r1)/2+(0, 0, (h0+h1)/2), np.stack([s, up, np.cross(s, up)]), (r0*math.pi/n/2-.1, math.hypot(r1-r0, h1-h0)/2, .45), SLATE, .15, R.uniform(.2, .8))
    lathe(c+(0, 0, 26.6), [(1.5, 0), (.6, 1.4), (1.2, 2.6), (.4, 3.8), (0, 4.)], SLATE, 9, tone=.9)
    for k in range(10): t = (k+.5)*math.pi/5; d = f.u*math.cos(t)+f.n*math.sin(t); beam(c+d*8.7+(0, 0, .5), c+d*8.7+(0, 0, 14), 1.5, 1.2, WOOD, d, .3) if math.sin(t) > -.1 else None
    for t in (math.pi*.5, math.pi*.2, math.pi*.8):
        d = f.u*math.cos(t)+f.n*math.sin(t); s = np.cross(d, (0, 0, 1))*-1; q = Face(c+d*8.05-s*4, c+d*8.05+s*4); q = q if q.n@d > 0 else Face(c+d*8.05+s*4, c+d*8.05-s*4); q.box(1.4, 6.6, 3, 12, -.8, .5, GLASS, .05, .1); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .1), np.full(len(G.s[-1]), .6), np.full(len(G.s[-1]), .3)])
        for a, b, g, e in ((.8, 1.6, 2.6, 12.4), (6.4, 7.2, 2.6, 12.4), (.8, 7.2, 11.8, 12.8), (.8, 7.2, 2.2, 3.1), (3.7, 4.3, 3, 12), (1.2, 6.8, 7.2, 7.8)): q.box(a, b, g, e, .2, 1.1, WOOD, .08, .5)
# ---- signs: a pale board with a dark picture
_an = np.linspace(0, 2*math.pi, 17)[:-1]; _oval = lambda x, y, a, b: [(x+math.cos(t)*a, y+math.sin(t)*b) for t in _an]
PICTURES = {'pouch': [_oval(0, -.9, 3.4, 2.7), [(-1.6, 1.2), (1.6, 1.2), (.8, 2.4), (2., 3.7), (-2., 3.7), (-.8, 2.4)]], 'teapot': [_oval(0, -.6, 2.7, 2.2), [(-1.6, 1.3), (1.6, 1.3), (1.2, 2.2), (-1.2, 2.2)], _oval(0, 2.7, .6, .6), [(2.2, -1.2), (4.2, 1.6), (3.5, 1.9), (2.2, .6)], [(-2.3, -1.3), (-4.1, -.6), (-4.1, 1.1), (-2.3, .9), (-2.3, .2), (-3.4, .4), (-3.4, -.1), (-2.3, -.6)]],
            'shield': [[(-3, 3.2), (3, 3.2), (3, .2), (2.2, -2), (0, -3.7), (-2.2, -2), (-3, .2)]], 'sword': [[(-1.4, -.6), (3.4, -.6), (4.4, 0), (3.4, .6), (-1.4, .6)], [(-1.9, -2.1), (-1.3, -2.1), (-1.3, 2.1), (-1.9, 2.1)], [(-4.2, -.45), (-1.9, -.45), (-1.9, .45), (-4.2, .45)]], 'bed': [[(-4, -2.6), (-3.3, -2.6), (-3.3, -1.4), (3.3, -1.4), (3.3, -2.6), (4, -2.6), (4, .9), (-3.3, .9), (-3.3, 2.7), (-4, 2.7)], _oval(-1.9, 1.6, 1.2, .7)],
            'ring': [[(-2.6, -1), (-1.9, -2.6), (0, -3.3), (1.9, -2.6), (2.6, -1), (1.7, -1), (1.2, -2), (0, -2.4), (-1.2, -2), (-1.7, -1)], [(-2.6, -1), (-1.7, -1), (-1.2, .2), (0, .8), (1.2, .2), (1.7, -1), (2.6, -1), (1.9, .9), (0, 1.7), (-1.9, .9)], [(-1.6, 2.6), (-.8, 1.5), (.8, 1.5), (1.6, 2.6), (.8, 3.6), (-.8, 3.6)]],
            'mug': [[(-2.6, -3), (1.6, -3), (1.6, 1.6), (-2.6, 1.6)], [(1.6, -1.9), (3.8, -1.2), (3.8, .9), (1.6, 1.2), (1.6, .3), (2.9, 0), (2.9, -.6), (1.6, -1.)], _oval(-1.6, 2.2, 1.3, 1.), _oval(.3, 2.5, 1.5, 1.1)],
            'bird': [_oval(-.3, -1.0, 2.9, 1.9), [(1.2, -.4), (2.4, .6), (2.5, 2.3), (1.3, 2.6), (.9, .8)], _oval(2.1, 2.7, 1.2, 1.0), [(3.1, 3.2), (4.5, 2.5), (3.1, 2.1)], [(-2.6, -.2), (-4.4, 1.5), (-3.9, -.4), (-4.7, -.9), (-2.8, -1.6)], [(-.6, -2.7), (-.1, -2.7), (-.1, -4.2), (-.6, -4.2)], [(.8, -2.5), (1.3, -2.5), (1.3, -4.2), (.8, -4.2)]]}
def sign(f, u, v, kind, back=.9):
    for i in range(3): f.box(u-5.6, u+5.6, v-5.4+i*3.6+.05, v-5.4+(i+1)*3.6-.05, back, back+.8, PLASTER, .15, R.uniform(.7, 1.))
    for y0, y1 in ((v-6.2, v-5.2), (v+5.2, v+6.2)): f.box(u-6.2, u+6.2, y0, y1, back-.2, back+1.5, NEW, .2, .3)
    for sd in (-1, 1): f.box(u+sd*5.8-.5, u+sd*5.8+.5, v-6.2, v+6.2, back-.2, back+1.5, NEW, .2, .3)
    from mathutils.geometry import tessellate_polygon
    for q in PICTURES[kind]: q = np.array(q)*1.05; t = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in q]])); up = lambda w: np.array([f.p(u+a, v+b-.1, w) for a, b in q]); a, b = up(back+.7), up(back+1.35); G.add(b[t], IRON, (.1, 0, .5)); n = np.roll(np.arange(len(q)), -1); G.add(np.concatenate([np.stack([a, a[n], b[n]], 1), np.stack([a, b[n], b], 1)]), IRON, (.1, .4, .5))
def standing_sign(x, y, z, kind): G.up = z; f = Face(P(x-8, y), P(x+8, y)); [f.box(8+s*4.4-.9, 8+s*4.4+.9, -2, 24, -.9, .9, WOOD, .25, .4) for s in (-1, 1)]; sign(f, 8, 18., kind); G.up = 0.

# ---- the town wall
def flags(rects, z, without=(), size=11.5, thick=1.4, uneven=.16, kind=SLAB):                                       # squared stones in courses, without a gap wherever the rectangles touch
    C, H = [], []; ys = sorted({v for r in [*rects, *without] for v in (r[1], r[3])})
    for a, b in zip(ys, ys[1:]):
        m = (a+b)/2; on = sorted((r[0], r[2]) for r in rects if r[1] < m < r[3]); off = [(r[0], r[2]) for r in without if r[1] < m < r[3]]; spans_ = []
        for p, q in on:
            if spans_ and p <= spans_[-1][1]+.1: spans_[-1][1] = max(spans_[-1][1], q)
            else: spans_.append([p, q])
        for p, q in off: spans_ = [[s, e] for u, v in spans_ for s, e in ((u, min(v, p)), (max(u, q), v)) if e-s > .6]
        n = max(1, round((b-a)/size))
        for i in range(n):
            y0, y1 = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            for p, q in spans_:
                x = p; first = R.uniform(.45, 1.)
                while x < q-.3:
                    w = size*R.uniform(.85, 1.55)*(first if x == p else 1); e = q if q-(x+w) < size*.45 else x+w
                    for s, t in (((y0, (y0+y1)/2), ((y0+y1)/2, y1)) if e-x > size*1.3 and R.random() < .25 else ((y0, y1),)): C.append(((x+e)/2, (s+t)/2, z-thick/2+R.uniform(-uneven, uneven))); H.append(((e-x)/2-.20, (t-s)/2-.20, thick/2))
                    x = e
    boxes(np.array([P(*c) for c in C]), I, np.array(H), kind, .42, R.uniform(.12, .88, len(C)))
def rope(a, b, sag, n=9, r=.5):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n+1); q = a+(b-a)*t[:, None]; q[:, 2] -= sag*4*t*(1-t); [beam(u, v, r*2, r*2, NEW, tone=.6, bevel=.25) for u, v in zip(q, q[1:])]
def coping(f, z, u0=0., u1=None, inn=3.4, out_=2.4): row(f, u0, f.len if u1 is None else u1, z-3.2, z+.5, -inn, out_, TRIM, 12.)
def studs(f, z, u0, u1):                                                                                             # a course of small stones of ochre that juts out below the edge
    n = max(1, int((u1-u0)/9.)); c = u0+(np.arange(n)+.5)*(u1-u0)/n; boxes(f.o+np.outer(c, f.u)+f.z*(z-7.)+f.n*.9, f.ax, (2.3, 1.7, 1.9), BRASS, .5, None, .2); row(f, u0, u1, z-5.3, z-3.1, -2, 1.5, TRIM, 13.)
def ball_post(x, y, z, h=15.): c = P(x, y, z); boxes(c+(0, 0, 1.1), I, (2.9, 2.9, 1.3), TRIM, .4, .45); boxes(c+(0, 0, h/2+1), I, (2.2, 2.2, h/2), TRIM, .35, .55); boxes(c+(0, 0, h+1.7), I, (3., 3., .9), TRIM, .4, .7); lathe(c+(0, 0, h+2.4), [(1.3, 0), (1.3, .7), (2.5, 1.8), (3.0, 3.4), (2.6, 5.), (1.4, 6.), (0, 6.3)], TRIM, 14, tone=.65)
def railing(a, b, za, zb=None, posts=(1, 1), h=11.5):                                                               # a balustrade: sill, turned balusters, rail; posts with stone balls at the ends.  a, b: x, y
    zb = za if zb is None else zb; A, B = P(*a, za), P(*b, zb); L = float(np.linalg.norm((B-A)[:2]))
    if L < 3: return
    d = (B-A)/L; n = max(1, round(L/4.3)); u = (np.arange(n)+.5)*L/n; s = unit(np.cross(d, (0, 0, 1))); k = max(1, round(L/16)); [beam(A+d*(L*i/k)+(0, 0, .9), A+d*(L*(i+1)/k)+(0, 0, .9), 3.6, 1.8, TRIM, tone=R.uniform(.35, .65), bevel=.35) for i in range(k)]; [beam(A+d*(L*i/k)+(0, 0, h), A+d*(L*(i+1)/k)+(0, 0, h), 4.2, 2., TRIM, tone=R.uniform(.5, .85), bevel=.45) for i in range(k)]
    for q in u: lathe(A+d*q+(0, 0, 1.6), [(1.25, 0), (1.25, .9), (.65, 1.5), (1.25, 3.6), (1.05, 5.1), (.55, 6.6), (1.0, 7.5), (1.15, h-2.4)], TRIM, 7, tone=R.uniform(.3, .7))
    for on, p, z in zip(posts, (a, b), (za, zb)): on and ball_post(*p, z)
# ---- water's edge
def vault(f, u0, u1, z, top, bed, kind=QUAY, deep=30., ring=4.4):                                                  # where water comes out from under something: a flat arch of cut stones from u0 to u1, its springing at z, its crown at top; behind it the dark
    m, r, h = (u0+u1)/2, (u1-u0)/2, top-z; n = 11; arc = [(m+math.cos(t)*r, z+math.sin(t)*h) for t in np.linspace(0, math.pi, n+1)]
    for i in range(n):
        a, b = np.array(arc[i]), np.array(arc[i+1]); c = (a+b)/2; d = unit(b-a); o = np.array((d[1], -d[0])); o = o if o@(c-(m, z)) > 0 else -o; l = ring+(1.2 if i == n//2 else 0); x = f.u*o[0]+f.z*o[1]; boxes(f.p(*(c+o*l/2), .2), np.stack([x, np.cross(f.n, x), f.n]), (l/2, np.linalg.norm(b-a)/2+.25, 2.4), TRIM if kind != QUAY else QUAY, .4, R.uniform(.4, .9))
    for s, q in ((1, arc[:n//2+1]), (-1, arc[n//2:][::-1])): e = m+s*r; pts = [(e, z), (e, top+ring)]+[(m, top+ring)]+q[::-1]; c_ = (m+s*r*.9, top+ring*.4); [G.add(np.array([f.p(*c_, -1.2), f.p(*a, -1.2), f.p(*b, -1.2)])[None] if np.cross(np.subtract(a, c_), np.subtract(b, c_)) > 0 else np.array([f.p(*c_, -1.2), f.p(*b, -1.2), f.p(*a, -1.2)])[None], kind, (.5, 0, .5)) for a, b in zip(pts, pts[1:]+pts[:1])]
    f.box(u0-1, u1+1, bed, top+1, -deep-1, -deep, DARK, .05, 0.); f.box(u0-1.4, u0, bed, z+h*.3, -deep, -1, DARK, .05, .5); f.box(u1, u1+1.4, bed, z+h*.3, -deep, -1, DARK, .05, .5); q = [np.stack([f.p(a[0], a[1], -2), f.p(a[0], a[1], -deep)]) for a in arc]; sheet(np.array(q), DARK, tone=.4); sheet(np.array(q)[::-1], DARK, tone=.4)
def bollard(x, y, z=0.): c = P(x, y, z); lathe(c, [(3.3, -.4), (3.3, .9), (2.3, 1.5), (2.0, 5.4), (2.1, 7.2), (3.2, 8.3), (3.3, 9.5), (2.5, 10.6), (0, 11.)], IRON, 16, tone=.6)
def rope_ring(x, y, z=0., r=4.2):                                                                                   # a rope, coiled up on the ground
    for j in range(3): t = np.linspace(0, 2*math.pi, 19); q = P(x, y, z+.8+j*1.25)+np.column_stack([np.cos(t)*(r-j*.35), np.sin(t)*(r-j*.35), 0*t]); [beam(a, b, 1.3, 1.3, NEW, tone=.75, bevel=.35) for a, b in zip(q, q[1:])]
def crate(x, y, z, w, d, h, turn=0.): was = town_kit.WOOD; town_kit.WOOD = NEW; crate_at(x, y, z, w, d, h, turn); town_kit.WOOD = was
def cask(x, y, z=0.): G.up += z; barrel(x, y, False); G.up -= z
def sack(x, y, z=0., r=4.2): c = P(x, y, z); lathe(c, [(0, 0), (r*.95, .2), (r*1.06, r*.5), (r*.9, r*1.2), (r*.42, r*1.75), (r*.34, r*1.95), (r*.62, r*2.3), (0, r*2.2)], PLASTER, 12, (R.normal(0, .06), R.normal(0, .06), 1), .15, R.uniform(.8, 1.))

# ---- the machine that lifts water out of the canal: a chain of buckets over a wheel in a brass drum
def pump(x, y, foot, bed, seed):                                                                                     # x, y: its middle; foot: how high the drum sits.  The chains and the wheel are parts that the mod moves, see pumps() in port_write.py
    reseed(seed); G.name('pump'); f = Face(P(x-20, y), P(x+20, y)); r = 13.; z = foot+r+2; c = f.p(20, z, 0); N = f.n
    for w0, r0, r1, k, t in ((-5.5, 0, r+2.2, IRON, .2), ): lathe(c+N*w0, [(0, 0), (r1, 0), (r1, 1.2), (0, 1.2)], k, 28, N, t)                # its back plate
    for w0, w1, r0, r1, k, t in ((-4.4, 4.6, r, r+2.6, BRASS, .45), (4.2, 5.8, r-1.6, r+3.4, BRASS, .75), (-4.6, -3.4, r-1, r+3.4, BRASS, .6)):
        a = np.linspace(-math.pi*.06, math.pi*1.06, 25); e = [np.array([c+f.u*math.cos(t_)*q+f.z*math.sin(t_)*q+N*w for t_ in a]) for q, w in ((r1, w0), (r1, w1), (r0, w1), (r0, w0))]; [sheet(np.stack([p, q]), k, tone=t) for p, q in zip(e, e[1:]+e[:1])]; [sheet(np.stack([q, p]), k, tone=t) for p, q in zip(e, e[1:]+e[:1])]
    for t_ in np.linspace(.1, math.pi-.1, 9): d = f.u*math.cos(t_)+f.z*math.sin(t_); lathe(c+d*(r+.9)+N*5.6, [(.9, 0), (.9, .5), (.4, .9), (0, .9)], IRON, 8, N, .9)
    for s in (-1, 1): f.box(20+s*(r+1)-2.4, 20+s*(r+1)+2.4, foot-5, z+.5, -4.5, 4.8, BRASS, .5, .5); f.box(20+s*(r+1)-3.2, 20+s*(r+1)+3.2, foot-7, foot-4, -5.2, 5.6, IRON, .5, .5)
    f.box(20-r-4, 20+r+4, foot-3.4, foot-.6, -5.2, 5.2, IRON, .5, .4); f.box(20-r+2, 20+r-2, foot-.8, foot+1, -4, 4, BRASS, .3, .7)
    G.part = TURNING; lathe(c-N*2.2, [(0, 0), (3.2, 0), (3.2, 5), (2.2, 6), (0, 6.2)], BRASS, 14, N, .8)
    for k in range(10):
        t_ = k*math.pi/5; d = f.u*math.cos(t_)+f.z*math.sin(t_); s = np.cross(N, d); boxes(c+d*(r*.52), np.stack([d, unit(s*.8+N*.5), np.cross(d, unit(s*.8+N*.5))]), (r*.40, 1.5, .35), BRASS, .15, .35+.3*(k % 2))
    lathe(c-N*1.2, [(r-2.4, 0), (r-1.2, 0), (r-1.2, 2.2), (r-2.4, 2.2), (r-2.4, 0)], BRASS, 24, N, .5); G.part = 0
    for s, part in ((-1, UP_), (1, DOWN_)):
        u = 20+s*(r-.2); f.box(u-1.1, u+1.1, bed, z, -1.6, -.4, IRON, .2, .3); G.part = part; lo, n = bed, int((z+2-bed)/LINK)+1                        # a bucket every LINK units; the chain runs one link and begins again
        for k in range(n):
            q = f.p(u+s*1.2, lo+k*LINK, 1.2)
            if lo+k*LINK+9 > z+4: continue
            p = [(2.6, 0), (3.5, 6.8), (3.9, 6.8), (3.9, 7.6), (3.1, 7.6), (2.9, 6.2), (0, 5.8 if s < 0 else 1.)] if s < 0 else [(3.9, 0), (3.9, .9), (3.4, .9), (2.5, 7.4), (0, 7.6)]; lathe(q, p, WOOD, 12, tone=.45); lathe(q+(0, 0, 2.0 if s < 0 else 4.4), [(2.95, 0), (3.25, .1), (3.3, 1.), (3.0, 1.1)], BRASS, 12, tone=.8)
            for j in range(4): boxes(f.p(u, lo+k*LINK+j*LINK/4+2, -.2), I, (.9, .5, LINK/8-.2), IRON, .2, .9)
        G.part = 0
LINK = 16.
def pumps_place(x, y, foot): return x, y, foot+15.
