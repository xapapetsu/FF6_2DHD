"""The kit for rooms inside houses: stone walls with timber, piers, crowns of beams, floors of flagstones, woven rugs, doors that open, furniture, and the checks and the export.  Used by arvis_scene.py inside Blender.
A room is open towards us: walls that would hide somebody are cut down to a low sill, side walls step down, and what lies between two rooms is black.  Sizes are real, 15 units are one metre."""
from town_kit import *
BRICK, RED, LINEN, GREEN = 12, 13, 14, 15; I3 = np.eye(3); LOWER = math.tan(math.radians(42))
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
turned = lambda t: np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)])
def glow(bright, yellow=.5, kind=0.): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), yellow), np.full(len(G.s[-1]), kind)])      # what was built last shines: kind 0 a flame, .3 the blue night, 1 with yellow below .1 the bed of a fire
def rekind(kind, tone=None):                                                                                        # what was built last is made of something else
    G.k[-1] = np.full(len(G.k[-1]), kind+16*G.part, np.uint8)
    if tone is not None: G.s[-1][:, 0] = tone
SEATS, TABLES = [], []                                                                                                          # where somebody can sit, and at what: finish() sees to it that every chair looks at its table
def cushion(c, rx, ry, h, kind=LINEN, tone=.6, ax=None): pad(c, rx, ry, h, .04, ax); rekind(kind, tone)
def limb(a, b, r0, r1, kind, seg=12, tone=.55, squash=1.): a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b-a); lathe(a, [(0, 0), (r0, 0), (r1, L), (0, L)], kind, seg, b-a, tone, squash)
def ball(c, r, kind, tone=.55, flat=1., seg=14): lathe(c, [(math.sin(t)*r, -math.cos(t)*r*flat) for t in np.linspace(0, math.pi, 8)], kind, seg, tone=tone)

# ---- walls.  holes = (u0, u1, v0, v1) on the wall; span(v) = from where to where the wall reaches at that height
def courses(f, v0, v1, h=5.2, wide=(7, 13), kind=COBBLE, holes=(), span=None, w=.9, thick=9., spread=.42, arch=None, bevel=.35, back=True):
    cuts = sorted({v0, v1}|{v for q in holes for v in q[2:] if v0 < v < v1}); rows = [(a+(b-a)*i/n, a+(b-a)*(i+1)/n) for a, b in zip(cuts, cuts[1:]) for n in (max(1, round((b-a)/h)),) for i in range(n)]; C, H, BC, BH = [], [], [], []
    for j, (a, b) in enumerate(rows):
        m = (a+b)/2; l, r = span(m) if span else (0, f.len); gone = [(q[0], q[1]) for q in holes if q[2] < m < q[3]]
        if arch and m < arch[1]+arch[2]: hw = arch[2] if m <= arch[1] else math.sqrt(max(arch[2]**2-(m-arch[1])**2, 0)); gone.append((arch[0]-hw, arch[0]+hw))
        for g0, g1 in sorted(gone)+[(r, r)]:
            if g0-l > .6:
                x = l-(R.uniform(wide[0]*.3, wide[0]*.8) if j % 2 else 0); BC.append(f.p((l+g0)/2, m, -thick/2-1.)); BH.append(((g0-l)/2, (b-a)/2+.02, thick/2-.1))
                while x < g0-.5: e = x+R.uniform(*wide); e = g0 if e > g0-wide[0]*.4 else e; s = max(x, l); C.append(f.p((s+e)/2, m, w/2-.7+R.uniform(-.25, .25))); H.append(((e-s)/2-.13, (b-a)/2-.13, .7+w/2)); x = e
            l = max(l, g1)
    if C: boxes(np.array(C), f.ax, np.array(H), kind, bevel, None, spread)
    if BC and back: was = G.names[G.now]; G.name('dark'); boxes(np.array(BC), f.ax, np.array(BH), IRON, .01, 0); G.name(was)
def voussoirs(f, arch, kind=BRICK, n=11, deep=3., out_=1.6, tone=(.55, .95)):
    c, sp, r = arch
    for j in range(n): t = (j+.5)*math.pi/n; d = (math.cos(t), math.sin(t)); x = f.u*d[0]+f.z*d[1]; boxes(f.p(c+d[0]*(r+deep/2), sp+d[1]*(r+deep/2), out_/2), np.stack([x, np.cross(f.n, x), f.n]), (deep/2+.2, (r+deep/2)*math.pi/n/2-.1, out_/2+.6), kind, .3, R.uniform(*tone))
def panels(f, u0, u1, v=0., h=14.5):                                                                                # wainscot: a skirting board, upright boards, a rail with iron studs and a narrow shelf
    if u1-u0 < 3: return
    n = max(1, round((u1-u0)/4.4)); f.box(u0, u1, v, v+2.2, .3, 2., WOOD, .25, .3); f.box(u0, u1, v+h-3.4, v+h-.9, .3, 2.1, WOOD, .25, .5); f.box(u0-.2, u1+.2, v+h-.9, v+h, .2, 3., WOOD, .25, .85)
    for i in range(n): a, b = u0+(u1-u0)*i/n, u0+(u1-u0)*(i+1)/n; f.box(a+.07, b-.07, v+2, v+h-3.2, .3, 1.35, WOOD, .18, R.uniform(.1, .5)); f.box((a+b)/2-.45, (a+b)/2+.45, v+h-2.7, v+h-1.8, 1.9, 2.5, STEEL, .2, .5)
def crown(f, H, u0=0., u1=None, step=11.5):                                                                         # the wall plate, the ends of the joists above it and stone corbels under them
    u1 = f.len if u1 is None else u1; L = u1-u0; f.box(u0-.6, u1+.6, H-4.6, H-.4, -1.5, 3.4, WOOD, .35, .55); f.box(u0-.4, u1+.4, H-6., H-4.6, -1., 2.2, WOOD, .3, .3); n = max(1, round(L/step))
    for i in range(n):
        c = u0+L*(i+.5)/n; f.box(c-1.7, c+1.7, H-.4, H+3.2, -4, 6.4+R.uniform(-.3, .3), WOOD, .35, R.uniform(.45, .8)); f.box(c-1.5, c+1.5, H-9.4, H-6., -.4, 2.9, COBBLE, .4, .75); f.box(c-1.2, c+1.2, H-11.6, H-9.4, -.4, 1.8, COBBLE, .4, .6)
    f.box(u0-.6, u1+.6, H+3.2, H+4.6, -4, 4.6, WOOD, .3, .4)
def run(pts, z, H, holes={}, plain=(), bare={}, shelf=True, top=True):                                              # an unbroken row of walls, from left to right as we look at it.  holes, bare (no wainscot there): number of the wall -> list
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        f = Face(P(*a, z), P(*b, z)); q = holes.get(i, []); courses(f, 0, H, holes=q, thick=7. if f.len > 20 else 3.)
        if shelf and i not in plain:
            u = 0.
            for g0, g1 in sorted([(g[0]-2.2, g[1]+2.2) for g in q if g[2] < 14]+list(bare.get(i, [])))+[(f.len, f.len)]: panels(f, u+.3, g0-.3); u = max(u, g1)
        if top: crown(f, H, step=11.5 if f.len > 18 else 8.)
    for p in pts[1:-1]: lathe(P(*p, z), [(0, 0), (2., 0), (2., 1.6), (1.35, 2.4), (1.2, 4), (1.2, H-12), (1.9, H-10.4), (1.9, H-7), (0, H-7)], COBBLE, 10, tone=.85)
def side(a, b, z, H, low=3.4, full=.35, deep=8.):                                                                   # a side wall that steps down towards us.  The end nearer to us is the lower one
    f = Face(P(*a, z), P(*b, z)); south = b[1] > a[1]; k = lambda v: full+(1-full)*(1-(v-low)/(H-low)) if v > low else 1.; span = lambda v: (0, f.len*k(v)) if south else (f.len*(1-k(v)), f.len); courses(f, 0, H, span=span, thick=deep)
    u = f.len*(full+.12); panels(f, *((.3, u) if south else (f.len-u, f.len-.3)))
def sill(pts, z, h=3.2, deep=5.):                                                                                   # where the wall towards us is cut away: a stone sill with a plank on it
    for a, b in zip(pts, pts[1:]):
        f = Face(P(*b, z), P(*a, z)); n = max(1, round(f.len/9)); boxes(np.array([f.p(f.len*(i+.5)/n, h/2-1.4, -deep/2) for i in range(n)]), f.ax, (f.len/n/2-.12, h/2+.6, deep/2), COBBLE, .35, None, .3); f.box(-.7, f.len+.7, h-.9, h+.5, -deep-.4, .5, WOOD, .3, R.uniform(.5, .75))
def black(q): was = G.names[G.now]; G.name('dark'); q = np.asarray(q, float); G.add(np.array([q[[0, 1, 2]], q[[0, 2, 3]]]), IRON, (0, 0, .5)); G.name(was)      # between two rooms

# ---- floors
def flags(x0, y0, x1, y1, z, kinds=((PAVING, .66), (COBBLE, .24), (STONE, .10))):                     # flagstones, worn smooth, no two alike
    C, H, K = [], [], []; y = y0
    while y < y1-.5:
        d = R.uniform(6, 9.5); d = y1-y if y1-y-d < 4 else d; x = x0
        while x < x1-.5:
            w = R.uniform(6, 14); w = x1-x if x1-x-w < 4 else w; two = d > 7.6 and w > 9 and R.random() < .25
            for i in range(1+two): dd = d/(1+two); C.append(P(x+w/2, y+dd*(i+.5), z-1.+R.uniform(-.14, .06))); H.append((w/2-.15, dd/2-.15, 1.)); K.append(R.choice([k for k, _ in kinds], p=[p for _, p in kinds]))
            x += w
        y += d
    C, H, K = np.array(C), np.array(H), np.array(K); [boxes(C[K == k], I3, H[K == k], k, .3, None, .33) for k in set(K.tolist())]; q = [P(x0, y0, z-.45), P(x1, y0, z-.45), P(x1, y1, z-.45), P(x0, y1, z-.45)]; G.add(np.array([[q[0], q[2], q[1]], [q[0], q[3], q[2]]]), IRON, (0, 0, .5))
def rug(x0, y0, x1, y1, z, weave, cell=.8, fringe=0):                                                               # weave(u, v, W, H) -> kind and tone for every knot; u, v from the middle
    W, H = x1-x0, y1-y0; nx, ny = int(W/cell), int(H/cell); gx, gy = np.linspace(x0, x1, nx+1), np.linspace(y0, y1, ny+1); X_, Y_ = np.meshgrid(gx, gy); e = np.minimum(np.minimum(X_-x0, x1-X_), np.minimum(Y_-y0, y1-Y_)); h = z+.45*np.sqrt(np.clip(e/1.2, 0, 1))+.35*(fbm(X_*.06+3, Y_*.06, 71)-.4)*np.clip(e/4, 0, 1)
    q = np.stack([X_-OX, OY-Y_, h], 2); a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; t = np.concatenate([np.stack([a, c, b], 2).reshape(-1, 3, 3), np.stack([a, d, c], 2).reshape(-1, 3, 3)]); u, v = np.meshgrid((gx[:-1]+gx[1:])/2-(x0+x1)/2, (gy[:-1]+gy[1:])/2-(y0+y1)/2); k, tone = weave(u, v, W, H); k = np.asarray(k, np.uint8).ravel(); s = np.column_stack([(tone+R.uniform(-.12, .12, tone.shape)).ravel(), np.zeros(k.size), R.random(k.size)]); G.add(t, np.r_[k, k], np.r_[s, s])
    if fringe:
        for y, sg in ((y0, -1), (y1, 1)): n = int(W/1.1); boxes(np.array([P(x0+(i+.5)*W/n+R.uniform(-.15, .15), y+sg*fringe/2, z+.12) for i in range(n)]), I3, (.28, fringe/2, .14), PAINT, .08, None, .3)
        for x, sg in ((x0, -1), (x1, 1)): boxes(P(x, (y0+y1)/2, z+.2), I3, (.35, H/2, .25), WOOD, .1, .4)

# ---- doors, windows, lights
def leaf(hinge, turn, w, h, z, knobs=(-1, 1)):                                                                                     # one door of thick boards with iron bands, hung at `hinge`, turned by `turn` from lying in the wall
    a = P(*hinge, z); b = a+np.array((math.cos(turn), math.sin(turn), 0.))*w; f = Face(a, b); n = 4
    for i in range(n): f.box(w*i/n+.06, w*(i+1)/n-.06, .5, h, -.75, .75, WOOD, .22, R.uniform(.6, .95))
    for v in (h*.16, h*.5, h*.84): f.box(0, w-1.6, v-.9, v+.9, -1.1, 1.1, PAVING, .2, 1.); [f.box(u-.35, u+.35, v-.35, v+.35, -1.35, 1.35, STEEL, .15, .2) for u in (2., w*.45, w-3)]
    for s in knobs: lathe(f.p(w-2.3, h*.43, .75*s), [(0, 0), (.9, 0), (.9, .4), (.4, .6), (.4, .9), (.9, 1.1), (.9, 1.6), (0, 1.8)], BRASS, 10, f.n*s, .8)
def frame(f, u0, u1, h, deep=5.):                                                                                   # posts and a lintel around a doorway, a worn stone to step on
    for a, b in ((u0-2.2, u0), (u1, u1+2.2)): f.box(a, b, 0, h+.4, -deep, 2.2, WOOD, .3, R.uniform(.25, .45))
    f.box(u0-3.4, u1+3.4, h+.4, h+4, -deep, 2.7, WOOD, .35, .5); f.box(u0-.2, u1+.2, -.6, .35, -deep, 2.4, COBBLE, .25, .7)
def night_window(f, c, v, w, h):                                                                                    # seen from inside: deep in the stone, the night behind it
    f.box(c-w, c+w, v-h, v+h, -4.6, -4.2, GLASS, .02, .5); glow(.18, .5, .3)
    for a, b, d, e in ((c-w-1.5, c-w, v-h, v+h), (c+w, c+w+1.5, v-h, v+h), (c-w-2.3, c+w+2.3, v+h, v+h+2.2), (c-w-.1, c+w+.1, v-h-.9, v-h)): f.box(a, b, d, e, -4.4, 1.9, WOOD, .25, .4)
    f.box(c-w-3, c+w+3, v-h-2., v-h-.6, -4.4, 4.2, WOOD, .3, .8); f.box(c-.45, c+.45, v-h, v+h, -4.3, -3.2, WOOD, .1, .3); [f.box(c-w, c+w, v+s*h/3-.4, v+s*h/3+.4, -4.3, -3.4, WOOD, .1, .3) for s in (-1, 1)]
def curtain(f, u0, u1, v0, v1, kind=RED, w=2.6, ties=0):                                                            # cloth in folds.  ties: -1 or 1 = gathered towards that side
    u, v = np.meshgrid(np.linspace(0, 1, 30), np.linspace(0, 1, 16)); k = 1-(.55*np.exp(-((v-.36)/.16)**2)+.25*(v < .36)*(1-np.exp(-((v-.36)/.16)**2))) if ties else np.ones_like(v); uu = (1-(1-u)*k if ties > 0 else u*k) if ties else u; W = u1-u0; q = f.o+(u0+uu*W)[..., None]*f.u+(v0+v*(v1-v0))[..., None]*f.z+(w+.75*np.sin(u*2*math.pi*max(2, round(W/2.6)))*(.5+.5*(1-v)))[..., None]*f.n; sheet(q, kind, tone=.5)
def sconce(f, u, v, power):                                                                                         # an oil lamp on an iron arm
    f.box(u-1.5, u+1.5, v-4, v+1.5, .5, 1.5, IRON, .3, .7); beam(f.p(u, v-2.5, 1), f.p(u, v-2.2, 5.6), .8, .8, IRON); c = f.p(u, v-2., 5.6); oil_lamp(c, power, .8)
def oil_lamp(c, power, s=1., reach=3.2):
    c = np.asarray(c, float); lathe(c, [(0, 0), (1.9*s, 0), (2.1*s, .4*s), (.9*s, 1.1*s), (.8*s, 1.8*s), (2.2*s, 2.8*s), (2.3*s, 3.6*s), (1.3*s, 4.6*s), (1.2*s, 5.*s)], BRASS, 14, tone=.75)
    for lo, hi, b in (((1.2, 5.), (1.7, 5.9), .12), ((1.7, 5.9), (1.75, 7.), .85), ((1.75, 7.), (1.35, 8.1), .4), ((1.35, 8.1), (1.05, 10.), .05)): lathe(c, [(lo[0]*s, lo[1]*s), (hi[0]*s, hi[1]*s)], GLASS, 12); glow(b, .6)
    lamps.append((c+(0, -reach, 7*s+1.5), power))
def candle(c, h=5., r=.62, lit=False): lathe(c, [(0, 0), (1.7, 0), (1.8, .5), (.7, .7), (.7, 1.4), (r+.15, 1.5), (r+.15, 2), (0, 2)], BRASS, 12, tone=.8); lathe(np.asarray(c)+(0, 0, 2), [(r, 0), (r, h), (r*.5, h+.15), (0, h+.1)], LINEN, 10, tone=.8); (lathe(np.asarray(c)+(0, 0, 2.2+h), [(.05, 0), (.5, .6), (.42, 1.2), (.05, 2.4)], GLASS, 8), glow(1., .9)) if lit else beam(np.asarray(c)+(0, 0, 2+h), np.asarray(c)+(0, 0, 2.8+h), .15, .15, IRON)

# ---- furniture
def books(f, u0, u1, v, w0, w1, tall=(4.2, 6.4)):                                                                   # a row of old books, one of them leaning
    u = u0
    while u < u1-1.2: d = R.uniform(.9, 1.9); h = R.uniform(*tall); k = R.choice([RED, GREEN, WOOD, PLASTER, BRICK, PAVING]); t = R.uniform(.35, .9); f.box(u+.05, u+d-.05, v, v+h, w0, w1+R.uniform(-.5, 0), k, .15, t); [f.box(u+.02, u+d-.02, v+h*q-.2, v+h*q+.2, w1-.4, w1+.06, BRASS, .04, .6) for q in (.2, .8) if d > 1.3]; u += d+(R.uniform(0, 1.4) if R.random() < .12 else .02)
def jar(c, r, h, kind=BRICK, tone=.5): lathe(c, [(0, 0), (r*.62, 0), (r*.95, h*.3), (r, h*.52), (r*.7, h*.82), (r*.5, h*.88), (r*.62, h), (r*.45, h), (r*.4, h*.85), (0, h*.8)], kind, 16, tone=tone)
def bookcase(f, u0, u1, h, d=8., rows=4):
    f.box(u0, u1, 0, h, .2, 1., WOOD, .1, .1); [f.box(a, b, 0, h, .2, d, WOOD, .25, .4) for a, b in ((u0, u0+1.2), (u1-1.2, u1))]; f.box(u0-.8, u1+.8, h, h+1.5, 0, d+.8, WOOD, .3, .7); f.box(u0, u1, 0, 1.8, .2, d-.4, WOOD, .2, .3); step = (h-1.8)/rows
    for i in range(rows):
        v = 1.8+i*step; f.box(u0+.4, u1-.4, v-.9, v, .4, d-.3, WOOD, .15, .6); full = u1-1.5 if i % 2 else u1-4.6; books(f, u0+1.5, full, v, 2, d-1.4, (step*.55, step*.8))
        if not i % 2: jar(f.p(u1-3.2, v, d*.5), 1.5, step*.6, (BRASS, BRICK)[i//2 % 2], .7)
def grandfather_clock(x, y, z):                                                                                     # as tall as a tall man
    f = Face(P(x-5.5, y, z), P(x+5.5, y, z)); W = 11.
    f.box(0, W, 0, 5.5, -3.6, 3.6, WOOD, .35, .55); f.box(-.6, W+.6, 5.5, 6.7, -3.9, 4.1, WOOD, .3, .8); f.box(1.2, W-1.2, 6.7, 21.5, -3., 2.4, WOOD, .2, .2); f.box(.6, W-.6, 20.8, 22.2, -3.4, 3.6, WOOD, .3, .8)
    for a, b in ((1.2, 3.), (W-3., W-1.2)): f.box(a, b, 6.7, 21., 2., 3.2, WOOD, .2, .6)
    f.box(3., W-3., 7.6, 8.6, 2., 3., WOOD, .2, .5); f.box(3., W-3., 19.6, 20.8, 2., 3., WOOD, .2, .5); beam(f.p(W/2, 19.5, 2.7), f.p(W/2+.7, 12, 2.7), .35, .35, BRASS); lathe(f.p(W/2+.75, 11.4, 2.5), [(0, 0), (1.5, 0), (1.5, .4), (0, .6)], BRASS, 14, f.n, .9); [lathe(f.p(W/2+s*1.9, 13.5, 2.8), [(0, 0), (.45, 0), (.45, 3.4), (0, 3.4)], BRASS, 8, tone=.8) for s in (-1, 1)]
    f.box(-.6, W+.6, 22.2, 32.2, -3.4, 3.4, WOOD, .35, .5); lathe(f.p(W/2, 27.3, 3.3), [(3.7, 0), (4.5, 0), (4.5, .9), (3.7, 1.1), (3.65, .6)], BRASS, 26, f.n, .6); lathe(f.p(W/2, 27.3, 3.3), [(3.55, .62), (0, .62)], LINEN, 26, f.n, .75)
    for i in range(12): t = i*math.pi/6; f.bar((W/2+math.sin(t)*2.7, 27.3+math.cos(t)*2.7), (W/2+math.sin(t)*3.25, 27.3+math.cos(t)*3.25), .35, 3.8, 4.1, IRON)
    f.bar((W/2, 27.3), (W/2+.1, 30.), .4, 4., 4.3, IRON); f.bar((W/2, 27.3), (W/2+1.4, 25.8), .5, 4., 4.3, IRON); lathe(f.p(W/2, 27.3, 4.), [(0, 0), (.5, 0), (.4, .5), (0, .6)], BRASS, 10, f.n, .8)
    for s in (0, 1): lathe(f.p(-.1 if not s else W+.1, 22.4, 3.4), [(.5, 0), (.7, .4), (.42, 1), (.42, 8.4), (.7, 9), (.5, 9.6)], WOOD, 10, tone=.85)
    f.box(-1.3, W+1.3, 32.2, 33.6, -3.9, 4.4, WOOD, .35, .85); arc = [(W/2+math.cos(t)*6.2, 33.4+math.sin(t)*3.6) for t in np.linspace(0, math.pi, 10)]; [f.bar(a, b, 1.6, -3., 3.6, WOOD) for a, b in zip(arc, arc[1:])]; f.box(1, W-1, 33.4, 35.4, -2.6, 2.8, WOOD, .3, .4); ball(f.p(W/2, 38.4, .6), 1.1, BRASS, .9); f.box(-.3, W+.3, 0, 1.3, -3.9, 4., WOOD, .3, .3)
def suit_of_armour(x, y, z):                                                                                        # golden, both hands on the grip of its sword, on a step covered with red cloth
    boxes(P(x, y, z+1.3), I3, (7.2, 6.4, 1.3), WOOD, .4, .3); boxes(P(x, y, z+1.5), I3, (7.5, 6.7, 1.25), RED, .5, .75); [boxes(P(x, y+s*6.8, z+.8), I3, (7.5, .2, .4), BRASS, .1, .7) for s in (1,)]; c = P(x, y-.8, z+2.8); q = lambda u, v, h: c+(u, v, h); g = lambda: R.uniform(.45, .75)
    for s in (-1, 1):
        cushion(q(s*2.5, -1.3, 0), 1.25, 2.3, 1.5, BRASS, .7); limb(q(s*2.4, 0, .6), q(s*2.2, 0, 6.6), .95, 1.45, BRASS, tone=g()); limb(q(s*2.2, -.1, 6.9), q(s*1.7, 0, 13.2), 1.35, 1.85, BRASS, tone=g()); ball(q(s*2.2, -.6, 6.9), 1.55, BRASS, .9, .8); lathe(q(s*2.4, 0, 1.4), [(1.05, 0), (1.35, .2), (1.35, .6), (1.1, .8)], BRASS, 12, tone=.9)
        for k in range(3): boxes(q(s*(2.3+k*.12), -1.3-.25*k, 13.3-k*1.35), turned(s*.18), (1.7, .55, .85), BRASS, .3, .5+.18*k)                       # tassets
        ball(q(s*4.6, 0, 21.), 2.15, BRASS, .85, .82); lathe(q(s*4.7, 0, 19.3), [(1.9, 0), (2.3, .3), (2.3, .8), (1.9, 1.)], BRASS, 14, tone=.55); el, ha = q(s*5.2, -.9, 16.2), q(s*.75, -4.1, 14.6); limb(q(s*4.8, 0, 20.), el, 1.25, 1.1, BRASS, tone=g()); ball(el, 1.45, BRASS, .9); limb(el, ha, 1.05, 1.35, BRASS, tone=g()); ball(ha, 1.35, BRASS, .6, .9)
        hn = [q(s*(1.5+1.9*math.sin(t)), -.1, 26.4+3.3*(1-math.cos(t))) for t in np.linspace(0, 1.75, 6)]; [limb(a, b, .62-.1*i, .52-.1*i, LINEN, 8, .7) for i, (a, b) in enumerate(zip(hn, hn[1:]))]
    lathe(q(0, 0, 12.6), [(0, 0), (3.1, 0), (2.7, 1.6), (2.5, 2.6), (3.3, 5.4), (3.6, 7.4), (3., 9.2), (1.4, 10), (1.3, 10.6), (0, 10.6)], BRASS, 20, tone=.55, squash=.72); lathe(q(0, 0, 14.6), [(2.55, 0), (2.85, .1), (2.85, .9), (2.55, 1)], RED, 20, tone=.8, squash=.76); boxes(q(0, -2.55, 19.2), I3, (.35, .35, 2.4), BRASS, .15, 1.); ball(q(0, -2.85, 21.1), .55, RED, 1.)
    lathe(q(0, 0, 23.), [(0, 0), (1.5, 0), (1.95, .8), (2.05, 2.4), (1.75, 3.7), (1., 4.6), (0, 4.9)], BRASS, 18, tone=.7, squash=1.1); boxes(q(0, -2.02, 25.1), I3, (1.35, .3, .28), IRON, .05, 0); [boxes(q(0, -2.02+.02, 24.3-k*.55), I3, (.8, .3, .1), IRON, .03, 0) for k in range(2)]; boxes(q(0, .2, 28.1), I3, (.28, 1.9, .8), BRASS, .2, 1.)
    boxes(q(0, -4.6, 7.2), I3, (.72, .22, 5.9), STEEL, .2, .75); boxes(q(0, -4.6, 13.3), I3, (2.7, .5, .45), BRASS, .25, .95); limb(q(0, -4.6, 13.5), q(0, -4.6, 16.6), .42, .42, GREEN, 8, .7); ball(q(0, -4.6, 17.2), .8, BRASS, 1.)
def bed(x0, y0, x1, y1, z, part=0):                                                                                         # head at y0.  Posts, a board with bars at the head, a roundel of green enamel at the foot
    for x in (x0+1, x1-1):
        for y, h in ((y0+1, 21.), (y1-1, 13.5)): lathe(P(x, y, z), [(0, 0), (1.05, 0), (1.05, 6), (.75, 6.8), (1.1, 7.6), (.8, 8.6), (.8, h-3.4), (1.1, h-2.6), (.7, h-1.8), (1.15, h-.7), (.8, h), (0, h+.2)], WOOD, 12, tone=.8)
    f = Face(P(x0+1.6, y0+1, z), P(x1-1.6, y0+1, z)); L = f.len; f.box(0, L, 5, 7.5, -.6, .6, WOOD, .3, .5); arc = [(L/2+math.cos(t)*(L/2-.2), 15.2+math.sin(t)*3.6) for t in np.linspace(0, math.pi, 12)]; [f.bar(a, b, 1.7, -.6, .7, WOOD) for a, b in zip(arc, arc[1:])]; [f.box(u-.42, u+.42, 7.3, 15.2+3.4*math.sqrt(max(1-((u-L/2)/(L/2))**2, 0)), -.35, .35, WOOD, .15, .6) for u in np.linspace(2, L-2, 7)]
    f = Face(P(x0+1.6, y1-1, z), P(x1-1.6, y1-1, z)); f.box(0, L, 2.6, 9.4, -.55, .55, WOOD, .3, .4); f.box(-.2, L+.2, 9.4, 10.9, -.9, .9, WOOD, .35, .85); lathe(f.p(L/2, 6., .55), [(2.6, .1), (3.2, .1), (3.2, .5), (2.6, .7), (2.5, .4)], LINEN, 22, f.n, .8); lathe(f.p(L/2, 6., .55), [(2.55, .56), (0, .56)], GREEN, 22, f.n, .9); [f.bar((L/2-math.cos(t)*1.7, 6-math.sin(t)*1.7), (L/2+math.cos(t)*1.7, 6+math.sin(t)*1.7), .55, 1., 1.3, LINEN) for t in (math.pi/2, math.radians(30), math.radians(150))]
    for s, x in ((-1, x0+1), (1, x1-1)): beam(P(x, y0+1.5, z+4.6), P(x, y1-1.5, z+4.6), 1.1, 3.2, tone=.55)
    boxes(P((x0+x1)/2, (y0+y1)/2, z+6.4), I3, ((x1-x0)/2-1.7, (y1-y0)/2-2.1, 1.5), LINEN, .7, .35); G.part = part; cushion(P((x0+x1)/2, y0+6.3, z+7.7), (x1-x0)/2-3.6, 3.6, 2.7, LINEN, .85)
    w = (x1-x0)/2-.6
    def lay(v0, v1, n, lift, kind, tone):                                                                            # a cloth over the bed that hangs down on both sides
        u, v = np.meshgrid(np.linspace(-1, 1, 54), np.linspace(v0, v1, n)); e = np.clip((np.abs(u)-.86)/.14, 0, 1); x = np.sign(u)*(np.minimum(np.abs(u), .86)/.86*(w-.5)+(.55+lift*.7)*np.sin(e*math.pi/2)); y = y0+10.8+v*(y1-y0-13.4); h = 8.5+lift+1.1*(fbm(u*2.4+5, v*3.2, 33)-.35)*(1-e)+.5*np.sin(v*9+u*2)*(1-e)*(v > .1)-e**1.2*(4.6+.6*np.sin(v*26)); h[[0, -1]] -= lift; sheet(np.stack([x+(x0+x1)/2-OX, OY-y, z+h], 2)[::-1], kind, tone=tone)
    lay(0, 1, 48, 0., LINEN, .5); lay(.56, .93, 20, .55, GREEN, .62); [lay(a, b, 5, .75, LINEN, .8) for a, b in ((.60, .635), (.855, .89))]; lay(.655, .665, 3, .72, RED, .8); lay(.825, .835, 3, .72, RED, .8)      # a woollen blanket over the foot of the bed
    boxes(P((x0+x1)/2, y0+12.2, z+9.3), I3, (w-.4, 1.9, .55), LINEN, .45, .95); [boxes(P((x0+x1)/2, y0+y_, z+9.45), I3, (w-.2, .35, .5), GREEN, .2, .8) for y_ in (14.4,)]; G.part = 0
def tucked(x0, y0, x1, y1, z, part):                                                                                # the same bed with somebody in it: two pillows, one leaning on the other, and the blanket drawn up over a body.  The person is the game's own drawing, laid down by the mod
    G.part = part; cx, w, top, end = (x0+x1)/2, (x1-x0)/2-.6, y0+16.8, y1-2.6; cushion(P(cx, y0+4.9, z+8.4), w-2.6, 3.3, 4.3, LINEN, .9); cushion(P(cx, y0+9.3, z+7.7), w-2.2, 3.9, 2.9, LINEN, .8)
    def high(u, v):
        e = np.clip((np.abs(u)-.88)/.12, 0, 1); half = .84-.26*v; body = np.clip(1-np.abs(u/half)**3, 0, 1)**.55*np.interp(v, [0, .12, .45, .72, .88, .97, 1], [2.7, 3.0, 2.3, 2.0, 2.7, .7, .2])
        return 9.1-.5*v+body*(1+.10*np.sin(u*5+v*7))+.55*(fbm(u*2.4+5, v*3.2, 33)-.35)*(1-e)+.30*np.sin(v*10+u*2.4)*(1-e)*(v > .16)-e**1.2*(5.2+.5*np.sin(v*22))
    def cloth(v0, v1, n, lift, kind, tone):
        u, v = np.meshgrid(np.linspace(-1, 1, 44), np.linspace(v0, v1, n)); h = high(u, v)+lift; h[0] -= 1.6; h[-1] -= .5+lift; e = np.clip((np.abs(u)-.88)/.12, 0, 1); x = np.sign(u)*(np.minimum(np.abs(u), .88)/.88*(w-.4)+(.6+lift*.5)*np.sin(e*math.pi/2))
        sheet(np.stack([x+cx-OX, OY-(top+v*(end-top)), z+h], 2)[::-1], kind, tone=tone)
    cloth(0, 1, 44, 0., LINEN, .55); cloth(-.02, .155, 9, .55, LINEN, .95); cloth(.185, .225, 5, .28, GREEN, .8); cloth(.56, .93, 20, .55, GREEN, .62); [cloth(a, b, 5, .75, LINEN, .8) for a, b in ((.60, .635), (.855, .89))]; [cloth(a, b, 3, .72, RED, .8) for a, b in ((.655, .665), (.825, .835))]; G.part = 0
def drawers(f, u0, u1, h=13., d=9., rows=3):
    f.box(u0, u1, 1.4, h, .3, d-.8, WOOD, .25, .3); f.box(u0-.7, u1+.7, h, h+1.2, .1, d, WOOD, .3, .85); [f.box(a, b, 0, 1.6, .4, d-.8, WOOD, .2, .3) for a, b in ((u0, u0+1.6), (u1-1.6, u1))]; s = (h-2)/rows
    for i in range(rows): f.box(u0+.7, u1-.7, 1.8+i*s+.2, 1.8+(i+1)*s-.2, d-1.2, d-.3, WOOD, .25, R.uniform(.55, .8)); [lathe(f.p(u, 1.8+(i+.5)*s, d-.3), [(0, 0), (.35, 0), (.35, .3), (.65, .6), (.5, 1.), (0, 1.1)], BRASS, 8, f.n, .8) for u in (u0+(u1-u0)*.28, u0+(u1-u0)*.72)]
def log(c, r, L, axis=(0, -1, 0)): lathe(c, [(r*.98, 0), (r, L*.1), (r*.97, L*.5), (r, L)], WOOD, 11, axis, R.uniform(.1, .45)); lathe(np.asarray(c)+unit(axis)*L, [(r, 0), (r*.8, .06), (0, .08)], PAINT, 11, axis, R.uniform(.0, .3))
def woodpile(x0, x1, y, z, h, deep=7.5):                                                                            # split logs in an iron rack, ends towards us
    for x in (x0, x1): beam(P(x, y-1, z), P(x, y-1, z+h+2), .9, .9, IRON, tone=.6); beam(P(x, y-deep+1, z), P(x, y-deep+1, z+h+2), .9, .9, IRON, tone=.6)
    for q in (1, deep-1): beam(P(x0, y-q, z+1), P(x1, y-q, z+1), .8, .8, IRON, tone=.6)
    k, r, j = 1.5, 1.5, 0
    while k+r*.6 < h:
        x = x0+r+.6+(r if j % 2 else 0)
        while x < x1-r-.4: log(P(x+R.uniform(-.1, .1), y-deep, z+k+r*.6), r*R.uniform(.86, .98), deep+R.uniform(-.7, .5)); x += 2*r
        k += r*1.74; j += 1
def pickaxes(f, u, v, s=1.):                                                                                        # two old picks crossed on the wall
    q = lambda x, y: (u+x*s, v+y*s)
    for m, w in ((1, 1.), (-1, 1.9)):
        f.bar(q(-7.6*m, -6.2), q(7.*m, 5.7), 1.15*s, w, w+.8, PLASTER); c, r = np.array((7.*m, 5.7))-np.array((.775*m, .632))*9., 9.; mid = math.atan2(.632, .775*m)          # the head stands across the end of the handle
        arc = [q(c[0]+math.cos(t)*r, c[1]+math.sin(t)*r) for t in np.linspace(mid-.56, mid+.56, 8)]; [f.bar(a, b, (.6, 1., 1.4, 1.9, 1.4, 1., .6)[i]*s, w-.1, w+1.1, STEEL) for i, (a, b) in enumerate(zip(arc, arc[1:]))]
def cloak(f, u, v, kind, h=20., w=4.4):                                                                             # hangs from a peg
    lathe(f.p(u, v, 1.3), [(0, 0), (.45, 0), (.45, 2.6), (.7, 2.8), (0, 3.2)], WOOD, 8, f.n, .7); a, b = np.meshgrid(np.linspace(-1, 1, 26), np.linspace(0, 1, 18)); wd = w*(.30+.42*smooth(b/.10)+.28*smooth((b-.12)/.8)); q = f.o+(u+a*wd)[..., None]*f.u+(v+1.-b*h-1.5*a*a*(1-b)-.7*np.cos(a*10+1)*(b > .95))[..., None]*f.z+(1.6+(1.6+.7*np.cos(a*10+b*1.5)*smooth((b-.1)/.4))*np.sqrt(np.clip(1-a*a, 0, 1))*(.6+.4*b))[..., None]*f.n; sheet(q[::-1], kind, tone=.12)

# ---- checks and export.  A plan says: SET (tiles somebody can stand on), lane(c, r) -> kind, height at any y and, if the place lies further to the north than in the original, how far; floor(x, y) -> height of the floor
SLOPE = math.tan(math.radians(16)); BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]; Dc = TALL/2/math.tan(math.radians(FOV/2)); rp = math.radians(PITCH); OFF = np.array((0, -Dc*math.cos(rp), Dc*math.sin(rp)))
STEAMS = []                                                                                                          # where a kettle steams; the renderer shows one in a room
def bvh(t): return BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t)*3).reshape(-1, 3).tolist())
def north_of(plan, c, r): return (plan.lane(c, r)+(lambda y: 0.,))[2]
def spaces(plan, wide=9., slim=6.):                                                                                          # where people walk, as leaning boxes from their ankles to their hats
    L, W_ = [], []
    aside = {q for q in plan.SET if plan.lane(*q)[0] == 'steps' and len(plan.lane(*q)) > 2}
    for c, r in sorted(plan.SET):
        a = plan.lane(c, r)[1]; na = north_of(plan, c, r)
        if (c, r) in aside:                                                                                          # stairs that run sideways: one tile south is one tile west, and the next step rises beside the feet
            d = getattr(plan, 'SOUTH', {}).get((c, r), -1)                                                            # SOUTH: 1 where one tile south is one tile east
            for y0 in range(r*16, r*16+16, 2):
                if hasattr(plan, 'SOUTH') and ((y0 < r*16+8 and (c-d, r-1) not in plan.SET) or (y0 >= r*16+8 and (c+d, r+1) not in plan.SET)): continue      # nobody gets further than the middle of the last tile
                L.append([P(c*16+8+d*(y-r*16-8)+x, y-na(y)-z*SLOPE, a(y)+z) for x in (-3, 3) for y in (y0, y0+2) for z in (getattr(plan, 'TREAD', 2.6), 28.)]); W_.append((c, r))
            continue
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            if (c+dx, r+dy) not in plan.SET or (c+dx, r+dy) in aside or (c, r) in plan.LIES or (c+dx, r+dy) in plan.LIES: continue
            b = plan.lane(c+dx, r+dy)[1]; nb = north_of(plan, c+dx, r+dy); z_ = lambda y: a(y) if y < r*16+16 else b(y); n_ = lambda y: na(y) if y < r*16+16 else nb(y); n = 5 if dy else 1; ys = np.linspace(r*16+7, (r+dy)*16+9, n+1); half = slim if {(c, r), (c+dx, r+dy)} & plan.NARROW else wide
            if abs(z_(r*16+8)-(b(r*16+8) if dx else z_(r*16+8))) > 3: continue
            for y0, y1 in zip(ys, ys[1:]): m = 1.2+.55*abs(z_(y1)-z_(y0)); L.append([P(x, y-n_(y)-z*SLOPE, zz+z) for x in (c*16+8-half, (c+dx)*16+8+half) for y, zz in ((y0, z_(y0)), (y1, z_(y1))) for z in (m, 28.)]); W_.append((c, r))
    spaces.where = W_; L = np.array(L); return BVHTree.FromPolygons([Vector(v) for b in L for v in b], [tuple(k*8+j for j in f) for k in range(len(L)) for f in BOX])
def finish(plan, moon, panes, cast):
    tri, kind, shade, own = G.all(); names = G.names; idx = names.index; where_ = lambda c: (round(float(c[0])+OX), round(OY-float(c[1])), round(float(c[2]))); th = [n for n in names if (own == idx(n)).any()]; solid = [n for n in th if n not in ('floor', 'dark', 'rugs')]
    core = spaces(plan, 5., 5.); room = spaces(plan); shut = (kind >> 4) % 2 == 1; opened = (kind >> 4 > 0) & ~shut
    for n in solid:                                                                                                  # 1. nothing stands where people walk (doors: the open leaf counts)
        t = tri[(own == idx(n)) & ~shut]; o_ = bvh(t).overlap(room) if len(t) else []; b = sorted({k for k, _ in o_})
        if b: c = t[b].mean(1); h_ = sorted({k for k, _ in bvh(t).overlap(core)}); print('  in the walkway:', n, len(b), 'DEEP %d %s' % (len(h_), [where_(q) for q in t[h_].mean(1)[::max(1, len(h_)//6)]]) if h_ else 'a little', [where_(q) for q in c[::max(1, len(c)//5)]], 'tiles', sorted({spaces.where[k//6] for _, k in o_})[:12])
    print('CHECK walkway done', len(solid), 'groups'); T_ = {n: tri[own == idx(n)] for n in solid}; lo = {n: t.reshape(-1, 3).min(0) for n, t in T_.items()}; hi = {n: t.reshape(-1, 3).max(0) for n, t in T_.items()}; bad = 0
    for i, a in enumerate(solid):                                                                                    # 2. no thing cuts through another
        for b in solid[:i]:
            l, h_ = np.maximum(lo[a], lo[b])-.05, np.minimum(hi[a], hi[b])+.05
            if (l > h_).any() or {a, b} in plan.TOGETHER: continue
            q = [t[((t.max(1) > l) & (t.min(1) < h_)).all(1)] for t in (T_[a], T_[b])]; m = bvh(q[0]).overlap(bvh(q[1])) if len(q[0]) and len(q[1]) else []
            if m: c = q[0][sorted({k for k, _ in m})].mean(1); bad += 1; print('  cut:', a, '/', b, len(m), [where_(v) for v in c[::max(1, len(c)//4)]])
    for x, y, t in SEATS:
        near = min(((math.dist((x, y), q), q) for q in TABLES), default=(99, 0))
        if near[0] < 24: d = unit(np.array((near[1][0]-x, y-near[1][1], 0.))); ok_ = d @ np.array((math.sin(t), -math.cos(t), 0)) > .5; ok_ or print('  WRONG WAY: the chair at', (x, y), 'turns its back on the table at', near[1])
    print('CHECK chairs', len(SEATS)); print('CHECK cutting through each other:', bad or 'none'); k = ~np.isin(own, [idx(n) for n in ('floor', 'rugs') if n in names]) & ~opened; T = bvh(tri[k]); o = own[k]; seen = {}
    for c, r in sorted(plan.SET):                                                                                    # 3. who can be seen
        f = plan.lane(c, r)[1](r*16+8); y_ = r*16+8-north_of(plan, c, r)(r*16+8); eye = Vector(P(c*16+8, y_, f)+OFF); g = [T.ray_cast(eye, (p-eye).normalized(), (p-eye).length-.5)[2] for p in [Vector(P(c*16+8+a, y_-z*SLOPE, f+z)) for a in (-8, -4, 0, 4, 8) for z in (1.4, 5, 10, 16, 23)]]; g = [names[o[q]] for q in g if q is not None]
        if g: seen[c, r] = (len(g), max(set(g), key=g.count))
    print('SIGHT tiles', len(plan.SET), 'fully seen', len(plan.SET)-len(seen), 'of 25 points hidden:', {q: v for q, v in seen.items()})
    n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; k = np.isin(own, [idx(q) for q in ('floor', 'rugs') if q in names]) & (n[:, 2] < -.5); n[k] *= -1
    c = tri.mean(1); base = np.array([plan.floor(x, y) for x, y in zip(c[:, 0]+OX, OY-c[:, 1])]); level = np.where(own == idx('dark'), 0, np.clip(np.round(base+120), 1, 254))      # 0 = black
    rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); rec['n'] = np.repeat(np.column_stack([n*127, kind.astype(np.int8)]).round().astype('i1'), 3, 0); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, level]).round().astype('u1'), 3, 0); assert 0 < len(lamps) <= 24
    with open(out+'/'+plan.MAP+'.world', 'wb') as f:
        f.write(b'F6W3'+struct.pack('<4i', len(rec), len(lamps), plan.COLS*16, plan.ROWS*16)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, 0, 0, 0)); [f.write(struct.pack('<4f', *p, w)) for p, w in lamps]
        f.write(struct.pack('<8f', 0, 0, 900, 0, *(STEAMS[0] if STEAMS else (0, 0, 0)), .01)+struct.pack('<4f', *unit(moon[0]), moon[1])); q = [(*P(x, y, z), w, h) for x, y, z, w, h in panes]+[(0, 0, 0, 0, 0)]*(2-len(panes)); f.write(struct.pack('<12f', *q[0][:4], *q[1][:4], q[0][4], q[1][4], getattr(plan, 'DAY', 0), getattr(plan, 'STYLE', 0))); f.write(rec.tobytes())
    json.dump([(n_, c_, r_-north_of(plan, c_, r_)(r_*16+8)/16, fl, round(float(plan.lane(c_, r_)[1](r_*16+8)), 2)) for n_, c_, r_, fl in cast], open(out+'/cast.json', 'w')); print('EXPORT triangles', len(tri), 'lamps', len(lamps), 'MB', round(len(rec)*20/1e6, 1), {q: int((own == i).sum()) for i, q in enumerate(names)})
