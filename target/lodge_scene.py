"""The cabin in the woods (map 36).  blender -b --factory-startup --python lodge_scene.py -- <work folder> house|yard|green      See lodge_build.sh
A small house of field stones between pale timber with a steep roof of clay tiles, in a clearing among tall firs.  Somebody lives here who trains: three posts wrapped with rope, firewood split by hand, a well, a bed with turnips and cabbages.
Where everything stands is in lodge_levels.py; grass, timber, roofs and plants are those of South Figaro (port_kit.py, port_green.py), so the country around that town is all of one piece."""
import os, sys, time
started = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from port_green import *; import lodge_levels as L, port_kit as K
what = sys.argv[sys.argv.index('--')+2]; ALL = np.load(out+'/walk.npz'); AX, AY = [int(v) for v in ALL['at']]; X0, X1, YB, YF, MID, H = L.X0, L.X1, L.YB, L.YF, L.MID, L.EAVES
look = lambda m, x, y: m[np.clip((np.asarray(y)-AY).astype(int), 0, m.shape[0]-1), np.clip((np.asarray(x)-AX).astype(int), 0, m.shape[1]-1)]
CREAM = .955                                                                                       # this number makes new wood painted wood, see polish.py

# ---- the house
def painted(): G.s[-1] = np.column_stack([G.s[-1][:, 0], G.s[-1][:, 1], np.full(len(G.s[-1]), CREAM)])
def post(f, a, b, v0, v1, w0=-.6, w1=1.6, tone=None): f.box(a, b, v0, v1, w0, w1, NEW, .32, R.uniform(.35, .75) if tone is None else tone); painted()
def stones(f, a, b, v0, v1, w=0., size=4.4):                                                        # field stones in clay: uneven courses, some of two stones one above the other, ochre with a few brown ones
    f.box(a, b, v0, v1, -3, -1.3, DARK, .05, .4); v = v0+.1; C, D, K_ = [], [], []
    while v < v1-.6:
        h = min(R.uniform(2.9, 3.9), v1-.1-v); h = v1-.1-v if v1-v-h < 1.7 else h; u = a+.1
        while u < b-.4:
            l = min(R.uniform(3.4, 7.2)*size/4.4, b-.1-u); l = b-.1-u if b-u-l < 1.8 else l
            if h > 3 and l > 4 and R.random() < .22: c = h*R.uniform(.42, .58); [(C.append((u+l/2, v+p+q/2, w+R.uniform(-.35, .35))), D.append((l/2-.16, q/2-.14, 1.2)), K_.append(R.random())) for p, q in ((0, c), (c, h-c))]
            else: C.append((u+l/2, v+h/2, w+R.uniform(-.45, .45))); D.append((l/2-.16, h/2-.14, 1.2)); K_.append(R.random())
            u += l
        v += h
    C, D, K_ = map(np.array, (C, D, K_))
    for kind, on in ((TRIM, K_ < .66), (BRICK, K_ >= .66)): on.any() and boxes(f.o+np.outer(C[on, 0], f.u)+np.outer(C[on, 1], f.z)+np.outer(C[on, 2]-.9, f.n), f.ax, D[on], kind, .55, None, .5)
def timbered(f, v0, v1, posts, rail=None):                                                          # upright posts of pale timber with field stones between them
    f.box(-.5, f.len+.5, v0, v0+2.6, -.6, 1.7, NEW, .3, .5), painted(); f.box(-.5, f.len+.5, v1-2.6, v1, -.6, 1.9, NEW, .3, .6), painted()
    for u in posts: post(f, u-1.5, u+1.5, v0+2.3, v1-2.3)
    for a, b in zip(posts, posts[1:]):
        if b-a > 4: stones(f, a+1.5, b-1.5, v0+2.6, v1-2.6)
        if rail and b-a > 4: f.box(a+1.3, b-1.3, rail-1., rail+1., -.5, 1.3, NEW, .25, .5), painted()
def pantiles(e0, e1, r0, r1, eave=3.2, sag=.9, across=3.5, rows=5.):                                  # one side of a roof of curved clay tiles, from the eaves e0 e1 up to the ridge r0 r1, seen from outside: every tile laps over the one below it
    e0, e1, r0, r1 = [np.asarray(q, float) for q in (e0, e1, r0, r1)]; U = unit(e1-e0); up = r0-e0; S = unit(up); N = np.cross(U, S); D = np.linalg.norm(up)+eave; l = np.linalg.norm(e1-e0); o = e0-S*eave; n = max(1, round(l/across)); w = l/n; m = max(1, round(D/rows)); h = D/m; t = np.linspace(0, 1, 8); arc = 1.25*np.sin(np.pi*t)**.75
    dip = lambda u, v: -sag*min(1, l/90)*np.sin(np.pi*np.clip(u/l, 0, 1))**1.4*np.sin(np.pi*np.clip(v/D, 0, 1)); T = lambda u, v, a: o+np.multiply.outer(u, U)+np.multiply.outer(v, S)+np.multiply.outer(a+dip(u, v), N); boxes(o+U*l/2+S*(D/2)-N*1.9, np.stack([U, S, N]), (l/2-.2, D/2-.3, .5), WOOD, .1, .2)
    for j in range(m):
        for i in range(n):
            a = (i+t)*w+R.uniform(-.10, .10); v0, v1 = j*h+R.uniform(-.28, .28), min((j+1)*h+.9, D); k = R.uniform(-.08, .12); low, high = T(a, np.full(8, v0), arc+.75+k), T(a, np.full(8, v1), arc*.94-.05); tone = R.uniform(.25, .85) if R.random() < .84 else R.uniform(0, 1)
            sheet(np.stack([low, high]), SLATE, tone=tone); G.s[-1][:, 2] = R.random(); sheet(np.stack([T(a, np.full(8, v0), arc*.35-.35), low]), SLATE, tone=tone*.7); G.s[-1][:, 2] = .2
    for u in np.arange(3, l-2, 8.4): beam(T(u, .4, -2.3), T(u, eave+2, -2.3), 1.5, 1.7, WOOD, N, .25)
def small_window(f, u, v, w=9., h=10.): window(f, u, v, w, h, panes=(2, 2), box=True, shutters=False)
def house_():
    f, e, w = Face(P(X0, YF), P(X1, YF)), Face(P(X1, YF), P(X1, YB)), Face(P(X0, YB), P(X0, YF)); M_ = f.len/2; reseed(5100); G.name('painted timber'); town_kit.HOLES.extend([K.way_through(f, M_)])
    for q in (f, e, w): row(q, 0, q.len, 0, 3.4, -2, 2.2, SLAB, 9.), row(q, 0, q.len, 3.4, 6.5, -2, 1.9, SLAB, 7.5)
    timbered(f, 6.5, H, [1.4, M_-10.2, M_+10.2, f.len-1.4]); town_kit.HOLES.clear()
    for q in (e, w): timbered(q, 6.5, H, list(np.linspace(1.4, q.len-1.4, 5)))
    top, rise, g = H+.2, L.RISE, Face(P(X0, YF+1.3), P(X1, YF+1.3)); m = g.len/2; k = lambda v: m*(1-(v-top)/rise); c = top+19.                                    # the gable: dark boards between pale posts, a barred window under the ridge
    G.add(np.array([g.p(0, top, -2.4), g.p(g.len, top, -2.4), g.p(m, top+rise, -2.4)])[None], DARK, (.3, 0, .5)); n = 21
    for i in range(n):
        a, b = g.len*i/n, g.len*(i+1)/n; lo = min(m-abs(a-m), m-abs(b-m)); hi = top+rise*max(lo, 0)/m-.3
        for p, q in ((top, hi),) if abs((a+b)/2-m) > 7.4 else ((top, c-7.2), (c+6.6, hi)): q-p > .8 and g.box(a+.07, b-.07, p, q, -2., -.5+R.uniform(-.15, .15), WOOD, .18, R.uniform(.25, .7))
    g.box(-.6, g.len+.6, top-.6, top+2.4, -2.2, 2.2, NEW, .3, .55), painted()
    for s in (-1, 1):
        post(g, m+s*8.4-1.3, m+s*8.4+1.3, top+2.2, c+10.5, -.8, 1.3); post(g, m+s*20.5-1.2, m+s*20.5+1.2, top+2.2, top+rise*(1-20.5/m)-.8, -.8, 1.1); K.bent(g, (m+s*19, top+2.6), (m+s*10, c-2), -1.4*s, 2.1)
    g.box(m-k(c+7.6)+1.4, m+k(c+7.6)-1.4, c+6.4, c+8.8, -.8, 1.5, NEW, .3, .5), painted(); g.box(m-9.4, m+9.4, c-9., c-6.8, -.8, 1.9, NEW, .3, .5), painted()
    g.box(m-7, m+7, c-6.8, c+6.4, -3.6, -3., GLASS, .05, .2); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .04), np.full(len(G.s[-1]), .5), np.full(len(G.s[-1]), .3)])
    for a, b, d, e_ in ((m-7.2, m-5.9, c-6.8, c+6.4), (m+5.9, m+7.2, c-6.8, c+6.4), (m-7, m+7, c+5.2, c+6.5), (m-7, m+7, c-7, c-5.8)): g.box(a, b, d, e_, -3.2, 0, WOOD, .15, .3)
    for u in np.linspace(-4.2, 4.2, 5): lathe(g.p(m+u, c-6.4, -1.4), [(.5, 0), (.5, 12.6)], IRON, 8, tone=.5)
    small_window(f, 15.2, 15.5, 8.4, 11), small_window(f, f.len-15.2, 15.5, 8.4, 11)
    G.name('roof'); reseed(5200); z = H+1.9; top_ = z+rise; pantiles(P(X0, YB, z), P(X0, YF+7.5, z), P(MID, YB, top_), P(MID, YF+7.5, top_)); pantiles(P(X1, YF+7.5, z), P(X1, YB, z), P(MID, YF+7.5, top_), P(MID, YB, top_)); ridge(P(MID, YF+8.4, top_+1.1), P(MID, YB, top_+1.1), (1, 0))
    G.name('painted timber')
    for s, x in ((-1, X0), (1, X1)):                                                               # pale barge boards along the gable, crossed at the top
        a, b = P(x+s*2.6, YF+7.3, H-2.6), P(MID-s*2.2, YF+7.3, H+rise+5.2); beam(a, b, 1.3, 3.4, NEW, (0, -1, 0), .55), painted()
    G.name('chimney'); reseed(5300); x, y, z = L.CHIMNEY; chimney(x, y, H+14, z-8.6, 9.)
    G.name('door'); reseed(5400); hall(f, M_, 5401); door(f, M_, tone=.5); lamps.append((f.p(M_+5.4, 24, -10), 5200.))                                     # the lantern in the hall: seen when the door opens
    G.name('canopy'); reseed(5500); a, b, z = X0+M_-13, X0+M_+13, H+2.6                                 # a little roof over the door, on two curved brackets
    pantiles(P(a, YF+10.5, z), P(b, YF+10.5, z), P(a, YF+1.4, z+7.4), P(b, YF+1.4, z+7.4), eave=1.4, sag=0., rows=3.6)
    G.name('painted timber')
    for u in (M_-10.2, M_+10.2): bx = P(X0+u, YF+1.2, z-9.5), P(X0+u, YF+10.2, z-1.6); q = [bx[0]+(bx[1]-bx[0])*t+(0, 0, -2.2*math.sin(math.pi*t)) for t in np.linspace(0, 1, 5)]; [beam(i, j, 1.7, 1.7, NEW, (1, 0, 0), .5) or painted() for i, j in zip(q, q[1:])]; beam(P(X0+u, YF+1, z-1.2), P(X0+u, YF+11, z-1.2), 1.7, 1.7, NEW, tone=.5), painted()
    done('flower boxes')
def porch():
    x, y, r = L.PORCH; G.name('porch'); reseed(5600); ring = lambda a, b: (math.hypot(a-x, (b-y)*1.1)); base(x-r*.72, y-r*.60, x+r*.72, y+r*.60, 1.1)
    floor(x-r, YF+.6, x+r, y+r, 1.0, 4.7, SLAB, .26, 5601, lambda a, b: ring(a, b) > r-3.4, 1.2, .14, .26)
    n = 17                                                                                          # a kerb of longer stones around it
    for i in range(n):
        t = math.pi*(i+.5)/n*1.16-math.pi*.08; c = (x+math.cos(t)*(r-2.2), y+math.sin(t)*(r-2.2)/1.1)
        if c[1] > YF+3: d = np.array((math.cos(t), -math.sin(t), 0)); s = np.array((-d[1], d[0], 0)); boxes(P(*c, .45+R.uniform(-.1, .12)), np.stack([s, d, (0, 0, 1.)]), (math.pi*(r-2)*1.16/n/2-.18, 2.1, .95), SLAB, .4, R.uniform(.35, .8))

# ---- the yard
def well():
    x, y, r = L.WELL; G.name('well'); reseed(6100); c = P(x, y); n = 13
    for j in range(4):
        h = 3.; z = .2+j*h
        for i in range(n): t = 2*math.pi*(i+(j % 2)*.5+R.uniform(-.1, .1))/n; d = np.array((math.cos(t), math.sin(t), 0)); s = np.array((-d[1], d[0], 0)); boxes(c+d*(r-1.9+R.uniform(-.25, .25))+(0, 0, z+h/2), np.stack([s, d, (0, 0, 1.)]), (math.pi*r/n*.93, 1.9, h/2-.14), QUAY, .5, None, .5)
    for i in range(11): t = 2*math.pi*i/11; d = np.array((math.cos(t), math.sin(t), 0)); s = np.array((-d[1], d[0], 0)); boxes(c+d*(r-1.7)+(0, 0, 13.1), np.stack([s, d, (0, 0, 1.)]), (math.pi*r/11*.95, 2.5, .95), TRIM, .5, R.uniform(.3, .7))
    lathe(c, [(r-3.6, -.5), (r-3.6, 12.6)], DARK, 20, tone=.2); lathe(c+(0, 0, 5.2), [(r-3.5, 0), (0, 0)], IRON, 20, tone=.35)
    G.name('well frame'); k = r+.2
    for s in (-1, 1):
        beam(c+(s*k, 0, -1), c+(s*k, 0, 31), 2.3, 2.3, WOOD, (0, 1, 0), .5); bt = [c+(s*k, 0, 19), c+(s*(k-3.4), 0, 24.6), c+(s*(k-7.5), 0, 29.4)]; [beam(a, b, 1.6, 1.6, WOOD, (0, 1, 0), .45) for a, b in zip(bt, bt[1:])]
    q = [c+(u*(k+2.6), 0, 30.2+1.7*(1-u*u)) for u in np.linspace(-1, 1, 7)]; [beam(a, b, 4.6, 2.3, WOOD, tone=.6) for a, b in zip(q, q[1:])]; [lathe(c+(s*k, 0, 31.6), [(1.9, 0), (1.9, 1.), (.5, 1.3), (0, 1.3)], IRON, 10, tone=.9) for s in (-1, 1)]
    w = 20.5; lathe(c+(-k+1, 0, w), [(1.7, 0), (1.7, 2*k-2)], WOOD, 10, (1, 0, 0), .55); [lathe(c+(-4.6+i*.95, 0, w), [(2.1, 0), (2.25, .4), (2.1, .8)], K.PLASTER, 10, (1, 0, 0), .4) for i in range(9)]                        # the drum with the rope, and its crank on the side away from the house
    q = [c+(-k-.5, 0, w), c+(-k-3, 0, w), c+(-k-3, -3.6, w-3.2), c+(-k-6.4, -3.6, w-3.2)]; [beam(a, b, .8, .8, IRON, tone=.7) for a, b in zip(q, q[1:])]
    G.part = 5; lathe(c+(.4, -2.1, 13.6), [(.32, 0), (.32, w-13.4)], K.PLASTER, 7, tone=.45); wilds.wooden_bucket(x+.4, y+2.1, 8.4, .5, 0.); G.part = 0
    G.name('trough'); tx, ty = 150.6, 160.6; boxes(np.array([P(tx, ty-3.1, 2.6), P(tx, ty+3.1, 2.6), P(tx-5.2, ty, 2.6), P(tx+5.2, ty, 2.6), P(tx, ty, .6)]), I, np.array([(6., .9, 2.7), (6., .9, 2.7), (.9, 3., 2.7), (.9, 3., 2.7), (5.4, 3., .6)]), QUAY, .5, None, .5); boxes(P(tx, ty, 3.9), I, (4.6, 2.5, .1), IRON, .02, .35); wilds.wooden_bucket(181.5, 172.5, 0, .5); G.name('moss'); m = 260; t, z = R.uniform(0, 6.3, m), R.uniform(0, 1, m)**1.7*9; on = fbm(np.cos(t)*3+9, np.sin(t)*3+z*.2, 61, 2) > .5; d = np.column_stack([np.cos(t), np.sin(t), 0*t])[on]; leaves(c+d*(r+.25)+np.column_stack([0*z, 0*z, z])[on], d+(0, 0, .5), np.full(on.sum(), 1.3), R.uniform(.1, .6, on.sum()), .15); done()
def log(a, b, r, tone=.5): a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; l = np.linalg.norm(d); d = d/l; lathe(a, [(r*.97, 0), (r, .25), (r*.98, l-.25), (r*.95, l)], WOOD, 9, d, tone, R.uniform(.9, 1)); [lathe(p-e*.02, [(0, 0), (r*.90, 0)] if s > 0 else [(r*.90, 0), (0, 0)], NEW, 9, e, R.uniform(.35, .8)) for p, e, s in ((a, d, -1), (b+d*.05, d, 1))]
def split(p, l, r, turn, tone=.5):                                                                  # a split log, lying from north to south: bark below, the fresh wood above and in front
    p = np.asarray(p, float); a = np.linspace(0, math.pi, 6)+turn; q = np.column_stack([np.cos(a), 0*a, np.sin(a)])*r; A, B = p+q+(0, l/2, 0), p+q-(0, l/2, 0); sheet(np.stack([A, B]), WOOD, tone=tone); mid0, mid1 = p+(0, l/2, 0), p-(0, l/2, 0)
    turned(G, p+np.array((math.cos(turn+1.57), 0, math.sin(turn+1.57)))*r*.4); q = [(A[0], B[-1], B[0]), (A[0], A[-1], B[-1])]; G.add(q, NEW, (R.uniform(.3, .8), 0, R.uniform(.1, .8))); turned(G, p+np.array((math.cos(turn+1.57), 0, math.sin(turn+1.57)))*r*.4)
    G.add([(mid1, B[i], B[i+1]) for i in range(5)], NEW, (R.uniform(.5, 1), 0, R.uniform(.1, .8)))
def turned(g, c): t = g.t[-1]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); w = ((t.mean(1)-np.asarray(c, np.float32))*n).sum(1) < 0; t[w] = t[w][:, [0, 2, 1]]                          # every face of something round looks away from its middle
def firewood():
    G.name('firewood'); reseed(6200); x0, x1, y = MID+12.6, MID+25.6, YF+6.5                                # stacked against the front wall, between two stakes
    for j in range(5):
        u = x0+1.5+(1.4 if j % 2 else 0)
        while u < x1-1.: r = R.uniform(1.25, 1.75); split(P(u+r, y+R.uniform(-.5, .5), .9+j*2.35+R.uniform(-.1, .1)), R.uniform(8.6, 9.8), r, R.uniform(0, 6.3), R.uniform(.2, .7)) if R.random() < .72 else log(P(u+r, y-4.6, 1.2+j*2.35), P(u+r, y+4.6, 1.2+j*2.35), r*.82, R.uniform(.3, .7)); u += 2*r+.15
    for u in (x0-.4, x1+.9): beam(P(u, y+2.6, -1), P(u, y+2.6, 14.5), 1.3, 1.3, WOOD, (0, 1, 0), .5); beam(P(u, y-2.8, -1), P(u, y-2.8, 14.2), 1.3, 1.3, WOOD, (0, 1, 0), .5)
    G.name('chopping block'); bx, by = 248.4, 170.5; lathe(P(bx, by, -1), [(4.9, 0), (4.5, 1.), (4.2, 7.4), (4., 7.8)], WOOD, 13, tone=.45); lathe(P(bx, by, 6.8), [(4., 0), (0, .02)], NEW, 13, tone=.6)
    a, b = P(bx-.6, by+.4, 8.3), P(bx+5.4, by-4.4, 15.8); beam(a, b, .9, 1.3, NEW, tone=.45); d = unit(b-a); n = unit(np.cross(d, (0, 1., 0))); h = np.array([a+d*.2+n*v+d*u for u, v in ((-1.3, -2.9), (1.1, -2.7), (.9, .3), (.9, 1.5), (-1., 1.5), (-.9, .2))]); s = unit(np.cross(d, n)); up, dn = h+s*.55, h-s*.55; G.add([(up[0], up[i], up[i+1]) for i in range(1, 5)]+[(dn[0], dn[i+1], dn[i]) for i in range(1, 5)]+[t for i in range(6) for t in ((up[i], dn[i], dn[(i+1) % 6]), (up[i], dn[(i+1) % 6], up[(i+1) % 6]))], IRON, (.75, 0, .5))
    for i in range(7): t = R.uniform(0, 6.3); r = R.uniform(7, 11); split(P(bx+math.cos(t)*r*.7, by+abs(math.sin(t))*3+1, .5), R.uniform(4, 6.5), R.uniform(1, 1.4), R.uniform(-.3, .3), .5) if i < 3 else pad_chip(bx+math.cos(t)*r*.7, by+math.sin(t)*6)
def pad_chip(x, y): t = R.uniform(0, 3.1); boxes(P(x, y, .2), np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)]), (R.uniform(.7, 1.3), .5, .18), NEW, .08, R.uniform(.4, .9))
def bench():
    G.name('bench'); reseed(6300); x0, x1, y = X0+3, X0+21, YF+6
    for i in range(2): boxes(P((x0+x1)/2, y-1.9+i*3.6, 6.6), I, ((x1-x0)/2, 1.7, .6), WOOD, .25, R.uniform(.45, .75))
    for x in (x0+2.4, x1-2.4): boxes(P(x, y, 3.), I, (.8, 2.9, 3.1), WOOD, .25, .4); beam(P(x, y, 2.2), P((x0+x1)/2, y, 2.2), 1., 1., WOOD, tone=.4)
    for px, hue, s in ((x0+4.2, .9, 1.), (x0+12.6, .8, .85)):                                         # two pots of flowers
        c = P(px, y-.6, 7.2); lathe(c, [(1.5*s, 0), (2.3*s, 3.6*s), (2.6*s, 3.7*s), (2.6*s, 4.5*s), (2.1*s, 4.5*s), (1.9*s, 3.9*s), (0, 3.9*s)], BRICK, 13, tone=.75); m = 46; d = np.column_stack([R.normal(0, .6, m), R.normal(0, .6, m), R.uniform(.2, 1, m)]); leaves(c+(0, 0, 4.4*s)+d*2.6*s, d, np.full(m, 1.7*s), R.uniform(.2, .8, m), .2); flowers(c+(0, 0, 5.6*s)+np.column_stack([R.normal(0, 1.5*s, 11), R.normal(0, 1.5*s, 11), R.uniform(1., 3.2, 11)]), hue, .95*s)
def rope_wrap(c, r, z0, z1): n = int((z1-z0)/.85); [lathe(c+(0, 0, z0+i*.85), [(r, 0), (r+.55, .42), (r, .85)], K.PLASTER, 12, (R.normal(0, .03), R.normal(0, .03), 1), R.uniform(.15, .5)) for i in range(n)]
def training():
    G.name('training posts'); reseed(6400); x, y = L.POST
    for dx, dy, h, r in ((0, 0, 27, 2.5), (-9.5, -5.5, 19, 2.2), (10, -4.5, 22.5, 2.2)):
        c = P(x+dx, y+dy); lean = np.array((R.normal(0, .02), R.normal(0, .02), 1.)); lathe(c-(0, 0, 2), [(r, 0), (r*.96, h), (r*.72, h+1.7), (0, h+1.9)], WOOD, 12, lean, .5); rope_wrap(c, r*.99, h*.48, h*.78)
    c = P(x, y); [beam(c+(0, 0, z), c+unit(np.array((math.cos(t), math.sin(t), .05)))*9.5+(0, 0, z), 1.5, 1.5, WOOD, tone=.6) for z, t in ((23.2, -2.2), (20.2, -.75), (10.5, -1.5))]     # its arms, to practise blocks
def crops():
    x0, x1, ya, yb = L.CROPS; G.name('crops'); reseed(6500)
    def cabbage(x, y, r):
        c = P(x, y, .5); n = 60; a, e = R.uniform(0, 6.3, n), np.arcsin(R.uniform(.1, 1, n)); d = np.column_stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); leaves(c+(0, 0, r*.5)+d*r*.62, d, np.full(n, r*.60), R.uniform(.55, 1, n), .78)
        for k, (m, q, up, tip) in enumerate(((7, .95, .75, .62), (8, 1.35, .38, .34))):
            for i in range(m):
                t = (i+.5*k)*2*math.pi/m+R.uniform(-.15, .15); d = np.array((math.cos(t), math.sin(t), 0)); s = np.array((-d[1], d[0], 0)); g = np.linspace(0, 1, 5); w = np.array([.18, .62, .84, .74, .30])*r*.95; ridge_ = c+np.outer(g*r*q+r*.18, d)+np.outer(np.sin(g*1.75)*r*up, (0, 0, 1)); l, h = ridge_-s*w[:, None]+np.outer(w*.38, (0, 0, 1)), ridge_+s*w[:, None]+np.outer(w*.38, (0, 0, 1))
                for A, B in ((l, ridge_), (ridge_, h)): t_ = np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]); grow(t_, R.uniform(.45, .95), tip+R.uniform(-.06, .08)), grow(t_[:, ::-1], .4, tip*.8)
    def turnip(x, y, r):
        c = P(x, y, .1); K.PETALS.append((ball(c, r, -.1, .62), .9)), K.PETALS.append((ball(c, r, .60, 1.), .7))
        for i in range(9): t = R.uniform(0, 6.3); l = R.uniform(4.2, 6.4); d = np.array((math.cos(t), math.sin(t), 0)); q = [c+(0, 0, r*1.7)+d*l*.55*u**1.4+np.array((0, 0, l*(1.25*u-.42*u*u))) for u in np.linspace(0, 1, 6)]; leaves(np.array(q[2:]), np.array([d*.4+(0, 0, 1.)]*4)+R.normal(0, .25, (4, 3)), np.array([1.5, 2.1, 2.1, 1.7]), R.uniform(.35, .9, 4), .45); beam(q[0], q[3], .45, .45, TURF, tone=.5)
    def ball(c, r, a, b): an = np.arange(13)*2*math.pi/12; v = np.linspace(a, b, 5)*math.pi/2; q = np.array([[c+np.array((math.cos(t)*math.cos(e)*r, math.sin(t)*math.cos(e)*r, r*.75+math.sin(e)*r)) for t in an] for e in v]); A, B, C, D = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; return np.concatenate([np.stack([A, B, C], 2), np.stack([A, C, D], 2)]).reshape(-1, 3, 3)
    for y, k in ((ya-2.3, 0), (ya+2.1, 1)): [turnip(x0+1.6+(i+.5*k)*3.9+R.uniform(-.4, .4), y+R.uniform(-.4, .4), R.uniform(1.05, 1.4)) for i in range(7-k)]
    [cabbage(x0+3.3+i*6.3+R.uniform(-.3, .3), yb+.4+R.uniform(-.4, .4), R.uniform(2.6, 3.)) for i in range(4)]
    done(); G.name('earth')                                                                         # the earth is raised a little in rows
    for y in (ya, yb):
        xs = np.linspace(x0-3, x1+3, 23); q = np.array([[P(x, y+v*5., max(-.4, h*min(1, (x-x0+3)/3, (x1+3-x)/3)+.35*(fbm(np.array(x*.5), np.array((y+v)*.5), 65, 2)-.5)-.2)) for x in xs] for v, h in ((1, 0), (.55, .9), (0, 1.25), (-.55, .9), (-1, 0))]); sheet(q, TURF, tone=.5); G.s[-1][:, 1] = 1
def stones_about():                                                                                  # mossy boulders at the edge of the wood, and a log that fell long ago
    G.name('boulders'); reseed(6600); p = Pile()
    for x, y, r in ((127, 196, 5.2), (133, 199, 3.4), (316, 178, 4.6), (150, 82, 4.), (306, 96, 5.), (313, 99, 3.2), (186, 52, 3.6), (121, 232, 4.4), (322, 236, 5.), (128, 283, 5.2), (134, 288, 3.2), (305, 300, 4.4)): st = BARE[R.integers(0, 24)]; p.put(st, P(x, y, float(look(ALL['land'], x, y))-r*.18), r, .2)
    [G.add(a, QUAY, c) for a, b, c in zip(p.t, p.k, p.s)]; G.name('stumps')
    for x, y, r, h in ((158, 283, 6.2, 5.), (279, 276, 5.4, 6.2), (256, 318, 6.8, 4.4), (180, 330, 5.6, 5.2), (316, 274, 4.6, 5.)):      # trees that were felled for the house and for the stove
        c = P(x, y, float(look(ALL['land'], x, y))-1.); lathe(c, [(r*1.35, 0), (r*1.1, 1.8), (r, h*.6), (r*.97, h)], WOOD, 13, (R.normal(0, .02), R.normal(0, .02), 1), .35, .93); lathe(c, [(r*.96, h-.1), (0, h)], NEW, 13, tone=.45); [beam(c+np.array((math.cos(t), math.sin(t), 0))*r*.8+(0, 0, 1.9), c+np.array((math.cos(t), math.sin(t), 0))*r*1.95+(0, 0, .4), 2., 1.7, WOOD, tone=.3) for t in np.arange(5)*1.26+R.uniform(0, 1)]
    G.name('old log'); a, b = P(112, 212, 3.), P(133, 222, 2.4); log(a, b, 3.1, .35); m = 90; t = R.uniform(0, 1, m); d = np.column_stack([R.normal(0, .5, m), R.normal(0, .5, m), np.full(m, 1.)]); leaves(a+np.outer(t, b-a)+d*2.9, d, np.full(m, 1.3), R.uniform(.1, .6, m), .14); done()

# ---- the woods
def fern(x, y, z, r):
    for i in range(7):
        t = i*.9+R.uniform(-.3, .3); d = np.array((math.cos(t), math.sin(t), 0)); s = np.array((-d[1], d[0], 0)); g = np.linspace(.08, 1, 7); q = P(x, y, z)+np.outer(g*r, d)+np.outer(r*(1.15*g-.95*g*g), (0, 0, 1)); w = r*.30*(1-g)**.6*g**.25+.15
        for sd in (-1, 1): e = q+s*(sd*w)[:, None]-np.outer(w*.35, (0, 0, 1)); A, B = (e, q) if sd < 0 else (q, e); t_ = np.concatenate([np.stack([A[:-1], B[:-1], B[1:]], 1), np.stack([A[:-1], B[1:], A[1:]], 1)]); u = R.uniform(.3, .8); grow(t_, u, .34), grow(t_[:, ::-1], u, .2)
def green():
    walk, far, land, turf = ALL['walk'], ALL['far'], ALL['land'], ALL['turf']; rise = lambda x, y: look(land, x, y); a, b, c, d = L.AREA
    G.name('grass'); near = lambda x, y: (look(turf, x, y) > .5) & (look(far, x, y) < 46); lawn(40, -60, 420, 360, rise, 7100, 3.2, 2.9, near); lawn(170, 360, 270, 600, rise, 7101, 3.4, 4., near); done()
    G.name('firs'); reseed(7200); put, busy = [], {}
    for _ in range(16000):
        x, y = R.uniform(a+12, c-12), R.uniform(b+12, d-20); f = float(look(far, x, y)); gap = 15.5 if f < 60 else 20 if f < 130 else 27; i, j = int(x//27), int(y//27)
        if f < 15 or any(math.hypot(x-p, y-q) < gap for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for p, q in busy.get((i+a_, j+b_), ())): continue
        h = min(R.uniform(104, 158), f*6.2+8, 158-.42*max(y-130, 0) if y < 300 else 110)
        for q in L.LOW: h = min(h, R.uniform(.8, 1)*q[4]) if ((x-q[0])/q[2])**2+((y-q[1])/q[3])**2 < 1 else h
        for dy in range(6, 170, 6):                                                                 # a tree south of somebody may not hide them
            if look(walk, x, y-dy) or look(walk, x-h*.13, y-dy) or look(walk, x+h*.13, y-dy): h = min(h, dy/1.11+10); break
        if h < 30: continue
        put.append((x, y, h, f)); busy.setdefault((i, j), []).append((x, y))
    close = [q for q in put if q[3] < 52]
    for x, y, h, f in put: f < 52 or fir(P(x, y, float(rise(x, y))-1), h, f < 110, .14, 1.9)
    for x, y, h, f in close: wilds.fir(P(x, y, float(rise(x, y))-1), h, 0., .25 if h > 80 else .08, 1.7)
    t, s = np.concatenate(wilds.GREEN.t), np.concatenate(wilds.GREEN.s); s[:, 1] = np.clip(.30+.45*s[:, 0]+R.normal(0, .12, len(s)), .08, .9); s[:, 2] = .1; G.add(t, LEAF, s); wilds.GREEN.t.clear(), wilds.GREEN.s.clear(); done(); print('firs', len(put), 'of them close', len(close))
    G.name('bushes'); reseed(7300); n = 0
    for _ in range(6000):                                                                           # ferns and low bushes where the grass ends
        x, y = R.uniform(70, 380), R.uniform(-60, 420); f = float(look(far, x, y)); w = float(look(away_, x, y))
        if n > 210 or f < 4 or f > 40 or w < 7 or min((math.hypot(x-p, y-q) for p, q, *_ in put), default=99) < 5: continue
        k = R.random(); r = min(R.uniform(4, 7.5), w*.55); put.append((x, y, 0, f)); n += 1; z = float(rise(x, y)); fern(x, y, z, r*1.35) if k < .72 else bush(x, y, r*.8, r, z)
    done(); G.name('flowers'); reseed(7400)
    for k in range(40):
        for _ in range(80):
            x, y = R.uniform(90, 350), R.uniform(10, 300)
            if look(turf, x, y) and 2 < look(far, x, y) < 30 or (look(turf, x, y) and look(walk, x, y) and R.random() < .12): break
        m = R.integers(4, 10); q = np.array([(x+R.normal(0, 6), y+R.normal(0, 4.5)) for _ in range(m)]); q = np.array([v for v in q if look(turf, *v) and not X0-2 < v[0] < X1+2]); len(q) and flowers(np.array([P(a_, b_, float(rise(a_, b_))+R.uniform(2.4, 4.)) for a_, b_ in q]), (.9, .8, .9, .7)[k % 4], .9)
    done()
def away_from(m):                                                                                    # how far from the nearest tile people walk on, roughly
    from mathutils.kdtree import KDTree
    i, j = np.nonzero(m[::4, ::4]); t = KDTree(len(i)); [t.insert((x*4., y*4., 0), n) for n, (y, x) in enumerate(zip(i, j))]; t.balance(); q = np.full(m.shape, 999., np.float32); h, w = m.shape
    for y in range(0, h, 4):
        for x in range(0, w, 4): q[y:y+4, x:x+4] = t.find((x, y, 0))[2]
    return q
if what == 'house': house_(), porch()
elif what == 'yard': well(), firewood(), bench(), training(), crops(), stones_about()
elif what == 'green': away_ = away_from(ALL['walk']); green()
print('took', round(time.time()-started), 's'); t, k, s, o = G.all(); np.savez(f'{out}/part_{what}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART', what, len(t), 'triangles', {n: int((o == i).sum()) for i, n in enumerate(G.names) if (o == i).any()})
