"""Narshe's street as a place to fight in (the game's battle picture 09), built from the parts of the town.  Used by battle_scene.py.  x to the right, b away from us, z up; the town lies on a mountainside, so behind the railing the ground falls away and the next roofs stand lower."""
from mine_kit import *
W = lambda x, b, z=0.: np.array((x, b, z), float); tn = lambda a: math.tan(math.radians(a)); FLAT = lambda f: np.stack([f.u, f.n, f.z]); street_lamps = []
def lamp(p, power, chain): hang(p, power, chain); street_lamps.append(lamps.pop())
def shine(f, c, v, power): street_lamps.append((f.p(c, v, 9), power))
def lit_window(f, c, v, w, h, power=0, shutters=True, panes=(2, 3)):
    n = len(lamps); window(f, c, v, w, h, True, shutters, panes); del lamps[n:]
    if power: shine(f, c, v+h*.45, power)

# ---- the street
def edge(poly, x, y):                                                                                                 # how far inside a shape a place is; negative = outside
    p = np.array(poly, float); d = np.full(np.shape(x), 1e9); in_ = np.zeros(np.shape(x), bool)
    for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, 0)):
        t = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2), 0, 1); d = np.minimum(d, np.hypot(x-ax-t*(bx-ax), y-ay-t*(by-ay))); in_ ^= ((ay > y) != (by > y)) & (x < (bx-ax)*(y-ay)/(by-ay+1e-9)+ax)
    return np.where(in_, d, -d)
DRIFTS = [([(-700, 175), (-262, 172), (-226, 166), (-190, 128), (-160, 78), (-186, 44), (-214, 14), (-206, -28), (-180, -58), (-150, -92), (-112, -128), (-70, -170), (-60, -300), (-700, -300)], 15.),
          ([(700, -4), (262, -22), (206, -48), (168, -74), (128, -100), (70, -132), (52, -176), (50, -300), (700, -300)], 14.),
          ([(-74, 330), (-70, 262), (-52, 196), (-34, 150), (-8, 112), (26, 96), (58, 104), (84, 128), (106, 150), (112, 168), (60, 176), (0, 176), (-40, 290), (-52, 340)], 8.),
          ([(-262, 214), (-262, 176), (-210, 179), (-150, 183), (-88, 181), (-82, 194), (-262, 196)], 3.5), ([(262, 220), (246, 170), (258, 146), (300, 130), (700, 140), (700, 220)], 8.)]
und = lambda x, b: 1.5*(fbm(np.asarray(x)*.014+3, np.asarray(b)*.014, 41)-.5)
GRATES = [(172, 34+i*31, 196, 62+i*31) for i in range(4)]                                                            # the iron grating over the steam pipes, as in the town
def paving():
    G.name('floor'); C, H, T, A = [], [], [], []; b = -246.
    while b < 346:
        d = R.uniform(7.2, 9.6); half = (b+455)*.62+30; x = -half+R.uniform(0, 8)
        while x < half:
            w = R.uniform(8.5, 19); m = b+d/2+1.6*math.sin(x*.017+b*.01)
            if not (x < -96 and b > 188) and not (x+w > -58+(330-b)*.36 and b > 172 and x < 106): C.append(W(x+w/2, m, float(und(x, b))-1.6+R.uniform(-.22, .24))); H.append((w/2-.24, d/2-.25, 2.)); T.append(np.clip(.66+R.normal(0, .2), .1, 1)); r = R.normal(0, .014, 2); A.append(np.array([(1, 0, r[0]), (0, 1, r[1]), (-r[0], -r[1], 1)]))
            x += w
        b += d
    C, A, H, T = map(np.array, (C, A, H, T)); k = ~np.any([(C[:, 0] > a-1) & (C[:, 0] < c+1) & (C[:, 1] > b_-1) & (C[:, 1] < d_+1) for a, b_, c, d_ in GRATES], 0); boxes(C[k], A[k], H[k], PAVING, .62, T[k]); x, y = np.meshgrid(np.arange(-640, 641, 16.), np.arange(-262, 350, 16.)); sheet(np.stack([x, y, und(x, y)-1.5], 2), PAVING, ~((x < -92) & (y > 178))[:-1, :-1] & ~((x > 40) & (y > 316))[:-1, :-1], 0.)
    G.name('grates'); [grate(a, -d_, c, -b_) for a, b_, c, d_ in GRATES]
WALKS = [(-300, -70, -120, -150), (300, -40, 120, -170), (-290, 60, -170, 110), (40, 140, 20, 60)]                    # where somebody has walked through the snow
def tracks(z, x, y, x0, b0, x1, b1):
    d = unit((x1-x0, b1-b0)); L = math.hypot(x1-x0, b1-b0)
    for i, t in enumerate(np.arange(0, L, 9.)):
        c = np.array((x0, b0))+d*t+np.array((-d[1], d[0]))*(2.1 if i % 2 else -2.1)+R.normal(0, .5, 2); u, v = (x-c[0])*d[0]+(y-c[1])*d[1], -(x-c[0])*d[1]+(y-c[1])*d[0]; q = (u/2.9)**2+(v/1.5)**2; z = z-1.5*np.exp(-q**2)+.35*np.exp(-(q-2.2)**2*1.5)
    return z
def snow():
    G.name('snow'); x, y = np.meshgrid(np.arange(-470, 471, 1.3), np.arange(-250, 345, 1.3)); z = np.full(x.shape, -9.); rag = 15*(fbm(x*.05, y*.05, 61, 4)-.5)+7*(fbm(x*.21, y*.21, 62, 2)-.5)
    for poly, high in DRIFTS: e = edge(poly, x, y)+rag; z = np.maximum(z, und(x, y)+np.where(e > 0, .1+1.5*np.sqrt(np.clip(e/7, 0, 1))+high*smooth(e/54)*(.25+1.6*fbm(x*.024+.6*fbm(x*.01, y*.01, 70), y*.034, 63)), .1+e*.34))
    z = np.maximum(z, und(x, y)-1.05+.75*smooth((fbm(x*.011, y*.011, 68, 2)-.40)/.3)+1.25*smooth((fbm(x*.021, y*.028, 66, 4)-.585)/.13)+.8*(fbm(x*.3, y*.3, 67, 2)-.5))+.5*(fbm(x*.13, y*.13, 64)-.5)
    warm = np.min([np.hypot(np.maximum(np.maximum(a-x, x-c), 0), np.maximum(np.maximum(b_-y, y-d_), 0)) for a, b_, c, d_ in GRATES], 0)+9*(fbm(x*.09, y*.09, 69)-.5); z = z-3*smooth(1-(warm-4)/11)-4*((x > 108) & (x < 258) & (y > 172+6*(fbm(x*.08, y*0, 72)-.5)))                      # steam keeps the stones bare around the grating
    for x0, b0, x1, b1 in WALKS: z = tracks(z, x, y, x0, b0, x1, b1)
    keep = (np.maximum.reduce([z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]])-und(x, y)[:-1, :-1]) > -1.3; keep &= (np.abs(x) < (y+455)*.60+30)[:-1, :-1] & ~((x < -96) & (y > 196))[:-1, :-1]; sheet(np.stack([x, y, z], 2), SNOW, keep, .55)

# ---- what stands along it
def boards(f, u0, u1, v0, v1, holes=(), w0=-.4, tone=(.25, .7)):                                                      # upright planks; holes = (middle, half width, from, to)
    u = u0
    while u < u1-.3:
        q = min(u+R.uniform(3.6, 5.4), u1); parts = [(v0, v1)]
        for c, h, a, b in holes:
            if u < c+h and q > c-h: parts = [p for l, r in parts for p in ((l, min(r, a)), (max(l, b), r)) if p[1]-p[0] > .5]
        for a, b in parts: f.box(u+.05, q-.05, a, b, -1.2, w0+R.uniform(-.1, .18), WOOD, .16, R.uniform(*tone))
        u = q
def wheel_at(c):                                                                                                      # the hand wheel of a valve, facing us
    lathe(c+(0, 5.4, 0), [(1.4, 0), (1.4, 5.4), (.9, 6.4), (0, 6.6)], BRASS, 12, (0, -1, 0), .7); an = np.arange(16)*math.pi/8; q = lambda t, r: c+(math.cos(t)*r, 0, math.sin(t)*r)
    [beam(q(t, 6), q(t+math.pi/8, 6), 1.3, 1.3, BRASS, (0, 1, 0), .9) for t in an]; [beam(q(t, 0), q(t, 5.8), .9, .9, BRASS, (0, 1, 0), .8) for t in an[::4]+.4]
def awning(f, u0, u1, v, deep_=9, rise=7):                                                                            # a little roof over a window
    a, b = f.p(u0, v, deep_), f.p(u1, v, deep_); slope(a, b, f.p(u0, v+rise, 0), f.p(u1, v+rise, 0), 1.4, 1.2, .74, R.uniform(0, 90))
    for u in (u0+1.4, u1-1.4): f.bar((u, v-6), (u, v+.5), 1.5, 0, 1.4); beam(f.p(u, v-6, .8), f.p(u, v-.8, deep_-1), 1.4, 1.4, WOOD, f.u, .35)
def railing(p, q, step=5.4, high=17., posts=62.):
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q-p); d = unit(q-p); ax = np.stack([d, np.cross((0, 0, 1), d), (0, 0, 1)]); up = np.array((0, 0, 1.)); at_ = lambda t, h: p+d*t+up*h
    beam(at_(0, high-2), at_(L, high-2), 2.2, 1.7, WOOD, tone=.4); beam(at_(0, 3.4), at_(L, 3.4), 1.8, 1.5, WOOD, tone=.3); n = max(1, round(L/posts))
    for t in np.arange(step/2, L, step): beam(at_(t, 3), at_(t, high-2.6), 1.15, 1.15, WOOD, d, R.uniform(.25, .6))
    for t in np.linspace(0, L, n+1): boxes(at_(t, high/2+.6), ax, (1.9, 1.9, high/2+1.2), WOOD, .3, R.uniform(.25, .45)); boxes(at_(t, high+2.2), ax, (2.5, 2.5, .6), WOOD, .25, .5); pad(at_(t, high+2.7), 2.5, 2.4, 2.6, .1, ax)
    t = 0
    while t < L-4: w = R.uniform(9, 26); w = min(w, L-t-1); (pad(at_(t+w/2, high-1.25), w/2, 1.2, R.uniform(1., 1.7), .1, ax) if R.random() < .82 else None); t += w+R.uniform(.5, 4)
def cottage(x0, x1, b, D, z, walls, roof='eaves', windows=(), ang=42, chim=()):                                       # a house of the town seen from a distance
    f, e, w = Face(W(x0, b, z), W(x1, b, z)), Face(W(x1, b, z), W(x1, b+D, z)), Face(W(x0, b+D, z), W(x0, b, z)); a = 0; top = z+walls[-1]
    for v in walls:
        framed(f, a, v, [(u, 7) for u, y, l in windows if a < y+8 < v], step=14); [framed(q, a, v, step=16) for q in (e, w)]; a = v
    for u, y, l in windows: lit_window(f, u, y, 9.5, 14, 0) if l else window(f, u, y, 9.5, 14, False)
    s = R.uniform(0, 200); k = tn(ang)
    if roof == 'eaves': m, H = b+D/2, top+D/2*k; gable(e, walls[-1], D/2*k); gable(w, walls[-1], D/2*k); slope(W(x0, b-.5, top), W(x1, b-.5, top), W(x0, m, H), W(x1, m, H), seed=s, snow=.72); ridge(W(x0, m, H), W(x1, m, H))
    else: m, H = (x0+x1)/2, top+(x1-x0)/2*k; gable(f, walls[-1], (x1-x0)/2*k); slope(W(x0, b+D, top), W(x0, b-1, top), W(m, b+D, H), W(m, b-1, H), seed=s, snow=.74, icicles=False); slope(W(x1, b-1, top), W(x1, b+D, top), W(m, b-1, H), W(m, b+D, H), seed=s+1, snow=.70, icicles=False); ridge(W(m, b-3, H), W(m, b+D, H))
    for x, y in chim: chimney(x, -y, top+2, H+8)

def street():
    paving(); snow()
    # the stone tower on the left, with a steam pipe
    G.name('tower'); a, c = Face(W(-470, 150), W(-262, 150)), Face(W(-262, 150), W(-262, 232)); boxes(W(-366, 191, 62), np.eye(3), (103, 40, 64), COBBLE, .2, .15); masonry(a, 60, a.len, 0, 128, w=1.2, h=6.2); masonry(c, 0, c.len, 0, 128, w=1.2, h=6.2)
    for v in (0, 44, 88): a.box(60, a.len+1.4, v, v+3.4, -1, 2.4, COBBLE, .5, .7); c.box(-1.2, c.len, v, v+3.4, -1, 2.4, COBBLE, .5, .7)
    for u, v in ((168, 52),): lit_window(a, u, v, 13, 19, 1.1e4, False)
    G.name('pipe'); n0 = len(G.s); pipe(W(-262, 178, 46), W(-222, 178, 46), 3.); pipe(W(-222, 178, 48.5), W(-222, 178, 0), 3.); lathe(W(-222, 178, 43), [(0, 0), (4.4, 0), (4.4, 6), (3.2, 7.6), (0, 8.2)], BRASS, 18, tone=.8); lathe(W(-222, 178, 0), [(5.6, 0), (5.6, 1.4), (4, 2.4), (3, 2.4)], BRASS, 18, tone=.7); wheel_at(W(-222, 172.6, 24)); pad(W(-243, 178, 48.6), 14, 2.2, 1.9); pad(W(-222, 178, 51), 3, 3, 1.8)
    G.name('tower lamp'); lamp(W(-246, 160, 52), 2.6e4, 5); beam(W(-264, 160, 61), W(-243, 160, 61), 1.9, 2.1, tone=.5); beam(W(-263, 160, 50), W(-250, 160, 60), 1.4, 1.5, tone=.35)
    G.name('railing'); railing(W(-258, 190), W(-92, 190)); railing(W(-92, 190), W(-100, 338)); railing(W(-100, 338), W(-52, 338), posts=48)
    # the big house: boards in front, timber and plaster along the side street
    G.name('house'); f = Face(W(0, 165), W(106, 165)); s = Face(W(-60, 330), W(0, 165)); boxes(W(53, 200, 62), np.eye(3), (52, 32, 63), WOOD, .1, .1); WIN = [(28, 13, 1), (78, 13, 0), (28, 55, 0), (78, 55, 1)]
    masonry(f, 0, f.len, 0, 7, w=1.6, h=7); boards(f, 0, f.len, 7, 126, [(u, 8.6, v-1.6, v+20.6) for u, v, _ in WIN])
    for u, v, l in WIN: (lit_window(f, u, v, 15, 19, (1.5e4, 1.2e4)[v > 40]) if l else window(f, u, v, 15, 19, False)); awning(f, u-13, u+13, v+24.5)
    for v in (44, 86): f.box(-1.4, f.len+.8, v, v+3.2, -.5, 2.2, WOOD, .3, .3)
    for u in (0, 53, f.len): f.box(u-1.9, u+1.9, 6, 126, -.6, 1.9, WOOD, .3, .35)
    masonry(s, 0, s.len, 0, 6, w=1.4, h=6); HS = [(34, 16, 1), (112, 16, 0), (34, 57, 0), (74, 57, 1), (112, 57, 0), (150, 57, 0)]
    for v0, v1 in ((6, 45), (45, 86), (86, 126)): framed(s, v0, v1, [(u, 7) for u, v, _ in HS if v0 < v < v1]+[(148, 9)]*(v0 < 10), step=13)
    for u, v, l in HS: lit_window(s, u, v, 10, 15, 7e3) if l else window(s, u, v, 10, 15, False)
    door(s, 148); boxes(s.p(148, .5, 4.4), s.ax[[0, 2, 1]], (9, 4.4, 1.1), COBBLE, .4, .8); s.box(-1, s.len+1, 44, 47.4, -.5, 2.2, WOOD, .3, .25); pad(s.p(s.len/2, 47.2, 1.2), s.len/2, 1.1, .9, .06, FLAT(s)); awning(s, 137, 159, 36.5, 8, 6)
    # the covered way under the next house, with the sun of Narshe over it
    G.name('covered way'); x0, x1, b0, b1, A = 106, 262, 165, 306, 58; mid = (x0+x1)/2; l, r = Face(W(x0, b0), W(x0, b1)), Face(W(x1, b1), W(x1, b0)); o = Face(W(x0, b0), W(x1, b0))
    for q in (l, r):
        boards(q, 0, q.len, 5, A); masonry(q, 0, q.len, 0, 6, w=1.2, h=6); q.box(0, q.len, 36, 38.6, -.4, 1.4, WOOD, .25, .3)
        for u in np.linspace(2, q.len-2, 5): q.box(u-1.8, u+1.8, 0, A, -.4, 2.4, WOOD, .3, .3)
    for x in np.linspace(x0+2, x1-2, 34): beam(W(x, b0+1, A+1.6), W(x, b1, A+1.6), 4.5, 1.4, tone=R.uniform(.2, .55))
    for b in np.linspace(b0+3, b1-3, 6): beam(W(x0, b, A-1.4), W(x1, b, A-1.4), 4., 4.4, tone=.3); [beam(W(x, b, A-17), W(x+sd*16, b, A-2.6), 2.4, 2.6, WOOD, (0, 1, 0), .35) for x, sd in ((x0+1.6, 1), (x1-1.6, -1))]
    boards(o, 0, o.len, A+3.6, 126, w0=.2); o.box(-1, o.len+1, A-1, A+4, -.8, 2.8, WOOD, .4, .4); G.name('sun'); sun_sign(o, 80, A+14.5, A+4.4, A+25); G.name('covered way'); pad(o.p(o.len/2, A+3.8, 1.8), o.len/2, 1.2, 1.1, .06, FLAT(o))
    boxes(W(330, 200, 62), np.eye(3), (68, 34, 64), WOOD, .1, .1); q = Face(W(x1, 165), W(420, 165)); masonry(q, 0, q.len, 0, 7, w=1.6, h=7); boards(q, 0, q.len, 7, 126); q.box(-1.9, 1.9, 0, 126, -.6, 2.2, WOOD, .3, .35)
    lamp(W(mid+25, b0-10, A-10.5), 5.6e4, 6); beam(W(mid+25, b0+2, A-1.6), W(mid+25, b0-10.6, A-1.6), .7, .9, IRON, tone=.4); lamp(W(mid-14, b0+92, A-13.5), 3.2e4, 6.5); railing(W(x0+2, 312), W(x1-2, 312), posts=52)
    G.name('things'); crate(121, -181, 14, 11, 10, .12); crate(135, -186, 10, 9, 8, -.3); crate(122, -181, 9, 8, 7, .5, 10.2); barrel(116, -199, False); barrel(247, -178); barrel(236, -186); shovel(W(-6, 158, .6), W(3, 163.6, 19)); barrel(-250, -170); crate(-228, -168, 11, 10, 8, .3)
    crate(-232, -26, 15, 12, 11, .35); crate(-217, -14, 9, 9, 8, -.2); barrel(-250, -18); barrel(236, 34); barrel(249, 28); crate(262, 46, 14, 11, 10, -.3); heap(150, -186, 8, STONE, 34); bucket(100, -170)
    # roofs further down the mountain, each row lower and mistier
    G.name('town')
    cottage(-330, -250, 410, 60, -46, (34, 70), 'gable', [(24, 9, 0), (56, 9, 1), (24, 45, 0), (56, 45, 0)], 44, ((-306, 445),)); cottage(-242, -148, 440, 62, -46, (34, 66), 'eaves', [(18, 9, 0), (47, 9, 0), (76, 9, 1), (18, 42, 1), (47, 42, 0), (76, 42, 0)], 42, ((-170, 480),)); cottage(-155, -66, 470, 60, -52, (36, 66), 'gable', [(20, 10, 1), (54, 10, 0), (37, 44, 1)], 46)
    cottage(-64, 30, 520, 60, -50, (34, 70), 'eaves', [(20, 44, 0), (48, 44, 0)], 42); cottage(70, 158, 430, 60, -44, (36, 74), 'eaves', [(18, 10, 1), (46, 10, 0), (74, 10, 0), (18, 48, 0), (46, 48, 1), (74, 48, 0)]); cottage(164, 236, 446, 60, -46, (36, 72), 'gable', [(20, 10, 0), (52, 10, 1), (20, 47, 0), (52, 47, 0)], 44); cottage(242, 330, 420, 60, -46, (36, 74), 'eaves', [(22, 10, 0), (60, 10, 0)])
    for x0, x1, b, z, kind in ((-430, -350, 560, -70, 'eaves'), (-330, -262, 610, -84, 'gable'), (-250, -160, 640, -92, 'eaves'), (-150, -84, 600, -84, 'gable'), (-70, 20, 660, -96, 'eaves'), (40, 110, 640, -86, 'gable'), (120, 220, 660, -90, 'eaves'), (240, 310, 620, -84, 'gable')): cottage(x0, x1, b, 64, z, (66,), kind, [((x1-x0)*.3, 38, 0), ((x1-x0)*.7, 38, R.random() < .5)], 42)
    G.name('mountains'); x, y = np.meshgrid(np.arange(-900, 901, 9.), np.arange(346, 1360, 9.)); ridge_ = lambda s: 1-np.abs(2*fbm(x*.0052+s, y*.0052, 71+s, 5)-1); z = -52-smooth((y-420)/420)*88+smooth((y-820)/300)*(28+190*ridge_(2)**2.2)+3*(fbm(x*.05, y*.05, 75)-.5); sheet(np.stack([x, y, z], 2), SNOW, tone=.45)
    return street_lamps, [], dict(keys=0, shaft=(W(0, 0, 900), 0, W(0, 0, 0), .57), around=1., lens=(210, 900, 150, 1050), haze=(.024, .040, .094), dark=900, sky=(*unit((-.46, -.64, .62)), .150, .096))
