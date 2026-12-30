"""What several caves of Narshe share: ways into the rock with timber, steps cut into the stone and the way down and out of a cave, fire baskets, ladders."""
from mine_kit import *; from mine_place import *
def glow(bright): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), .05), np.full(len(G.s[-1]), 1.)])                       # what was built last burns
log = lambda a, b, r, tone=.5: (lambda a, b: lathe(a, [(0, 0), (r, 0), (r*.9, np.linalg.norm(b-a)), (0, np.linalg.norm(b-a))], WOOD, 10, b-a, tone))(np.asarray(a, float), np.asarray(b, float))

# ---- ways into the rock, see MOUTHS in the levels
class Way:
    def __init__(s, m): s.m = m; _, _, _, s.w, s.h, s.deep = MOUTHS[m]; s.w /= 2; s.r = unit(s.q(1, 0, 0)-s.q(0, 0, 0))*(1, 1, 0); s.o = np.cross(s.r, (0, 0, 1)); s.ax = np.stack([s.r, -s.o, (0, 0, 1.)])
    def q(s, u, v, z): x, y = mouth_xy(s.m, 0, v); return P(*mouth_xy(s.m, u, v), z+mouth_z(s.m, y))
    def frame(s, v, thick, tone, first):                                                                             # two posts, a cap over them, and at the front braces, bolts and stones under the feet
        for sd in (-1, 1):
            beam(s.q(sd*(s.w+2.4), v, -2), s.q(sd*(s.w+1.3), v, s.h-.4), thick, thick, up=s.o, tone=tone+R.uniform(-.06, .06)); beam(s.q(sd*(s.w+.6), v, s.h-(10 if first else 7)), s.q(sd*(s.w-(7 if first else 5)), v, s.h-.4), 2.1, 2.4, up=s.o, tone=tone-.12)
            if first: boxes(s.q(sd*(s.w+2.5), v, .5), s.ax, (3.2, 3.2, 1.5), COBBLE, .4); [boxes(s.q(sd*(s.w+1.4)+a, v+thick/2+.4, s.h+1.8+b), s.ax, (.45, .3, .45), IRON, .1, .8) for a, b in ((-1, -1), (1, 1))]
        e = 6.6 if first else 1.6; beam(s.q(-s.w-e, v, s.h+1.8), s.q(s.w+e, v, s.h+1.8+R.uniform(-.4, .4)), thick+.4, 4.6 if first else 3.4, tone=tone+.06)
    def lining(s, vs):                                                                                               # boards behind the posts and over the caps
        for a, b in zip(vs, vs[1:]):
            for sd in (-1, 1):
                for z in np.arange(2.6, s.h+1, 5.1): beam(s.q(sd*(s.w+4.9), a+R.uniform(.2, 1.2), z), s.q(sd*(s.w+4.8), b-R.uniform(.2, 1.2), z+R.uniform(-.4, .4)), 1.1, 4.7, tone=R.uniform(.15, .55))
        n = max(4, round((2*s.w+7)/5.2)); d = (2*s.w+7)/n
        for u in np.linspace(-s.w-3.5+d/2, s.w+3.5-d/2, n):
            for a, b in zip(vs, vs[1:]): beam(s.q(u, (3.6 if a == vs[0] else a)+R.uniform(-1, .8), s.h+5), s.q(u+R.uniform(-.4, .4), b, s.h+5.1), d*R.uniform(.88, .98), 1.4, tone=R.uniform(.3, .75))
    def lamp(s, u, v, z, power, chain=3.): hang(s.q(u, v, z), power, chain)
    def lay(s, us, vs, z, r0, r1, fam):                                                                                # a layer of stones over its timber
        for u in np.arange(us[0], us[1], r0*1.05):
            for v in np.arange(vs[0], vs[1], r0*1.05): BIG.put(fam[R.integers(0, len(fam))], s.q(u+R.uniform(-1.6, 1.6), v+R.uniform(-1.4, 1.4), z+R.uniform(0, 1.2)), R.uniform(r0, r1), .09)
    def cover(s, fams, low, deep):                                                                                   # four layers, each a little further back: rock above the opening, in one piece with the rock beside it
        tall = [q for f in fams[:2] for q in f[1]]
        for k, (z, back) in enumerate(((6.3, 3), (13, -3), (21, -10), (29, -18))): s.lay((-s.w-14-k*3, s.w+15+k*3), (-deep, back), s.h+z, 7, 9.5, low if k < 2 else tall)
def in_mouths(x, y, z, through=()):                                                                                  # the space inside all of them, where no rock may be
    b = np.zeros(len(x), bool)
    for m, (_, _, _, w, h, deep) in MOUTHS.items(): u, v = mouth_uv(m, x, y); g = np.array([mouth_z(m, q) for q in y]); b |= (np.abs(u) < w/2+5.6) & (v < 5) & (v > -deep-(5 if m in through else 0)) & (z > g-.8) & (z < g+h+6)
    return b

# ---- steps, and the way out towards us.  OUT_X, OUT_Y: middle, and where it begins; SLOPE_OUT: how steep; OUT_WIDE: how much wider than one person
def stone_steps(x, y0, y1, zt, zb, n, half=8.):                              # treads of cut stone, worn in the middle
    d = (y1-y0)/n; h = (zt-zb)/n
    for j in range(n):
        y = y1-(j+.5)*d; z = zb+(j+.5)*h; e = -half
        while e < half-.5: f = e+R.uniform(5, 9); f = half if f > half-3.5 else f; boxes(P(x+(e+f)/2, y+R.uniform(-.12, .12), z-2.9+R.uniform(-.12, .08)), I3, ((f-e)/2-.08, d/2+.45, 3.), COBBLE, .5, R.uniform(.25, .75)); e = f
if 'OUT_Y' in globals(): FRAME, WIDE = OUT_Y+65, globals().get('OUT_WIDE', 0)                                         # where the first timbers of the way out stand
def way_down():                                                                                                      # out of the cave: steps down into the rock, towards us. Rock closes over them behind the first timbers
    x, n, d = OUT_X, 16, 8.6; h = SLOPE_OUT*d; zz = lambda y: -SLOPE_OUT*(y-OUT_Y); stone_steps(x, OUT_Y, OUT_Y+n*d, 0, -n*h, n, 10.5+WIDE)
    for k, y in enumerate((FRAME, FRAME+22, FRAME+46)):
        z = zz(y); th = (5., 3.6, 3.4)[k]
        for sd in (-1, 1): beam(P(x+sd*(14.4+WIDE), y, z-4), P(x+sd*(13.6+WIDE), y, z+34), th, th, up=(0, 1, 0), tone=.55-.1*k); beam(P(x+sd*(13+WIDE), y, z+25), P(x+sd*(6+WIDE), y, z+33.6), 2., 2.2, up=(0, 1, 0), tone=.4)
        e = (21 if not k else 15)+WIDE; beam(P(x-e, y, z+36), P(x+e, y, z+36.3), th+.4, 4.6, tone=.6-.1*k)
    for u in np.linspace(-15-WIDE, 15+WIDE, 7+round(WIDE*.4)): beam(P(x+u, FRAME-2+R.uniform(-1, 1), zz(FRAME)+39.4), P(x+u+R.uniform(-.4, .4), FRAME+54, zz(FRAME+52)+38.4), 4.3, 1.4, tone=R.uniform(.3, .75))
    for sd in (-1, 1):
        for q in np.arange(3, 33, 5.1): beam(P(x+sd*(17+WIDE), FRAME-1, zz(FRAME-1)+q), P(x+sd*(17+WIDE), FRAME+56, zz(FRAME+56)+q), 1.1, 4.7, tone=R.uniform(.15, .55))
    storm_lantern(P(x-9.5-WIDE, FRAME, zz(FRAME)+40.4)); lamps.append((P(x-5-WIDE, FRAME-9, zz(FRAME)+49), 2.8e4))        # its lantern stands on the timber over the steps
def in_way_down(x, y, z):                                                                                            # the tunnel itself, and all that would hide its first steps from us
    f = -SLOPE_OUT*(y-OUT_Y); a = np.abs(x-OUT_X)-WIDE; return (a < 11.4+6.4*(y > FRAME-4)) & (y > OUT_Y-2) & (y < FRAME+60) & (z > f-1) & (z < f+np.where(y > FRAME-4, 40, 46)) | (a < 14) & (y > OUT_Y-2) & (y < FRAME+143) & (z > np.maximum(f, (.669*(y-FRAME+4))/.743))
def cover_way_down(low):                                                                                             # rock over its timbers, joined to the rock on both sides
    for sd in (-1, 1):                                                                                               # beside the steps, from where they begin
        for y in np.arange(OUT_Y-3, FRAME+8, 6.2):
            for q in range(5):
                z = -SLOPE_OUT*(y-OUT_Y)*.35-3+q*9.5; r = R.uniform(5.4, 7.4)
                if z < min(6+.45*(y-OUT_Y+3), 30): BIG.put(low[R.integers(0, 30)], P(OUT_X+sd*(WIDE+19.5+q*2.2+R.uniform(0, 2)), y+R.uniform(-1.2, 1.2)+q, z), r, .1)
                if q < 4 and y > OUT_Y+8: BIG.put(low[R.integers(0, 30)], P(OUT_X+sd*(WIDE+18.6+R.uniform(0, 1.2)), y, -SLOPE_OUT*(y-OUT_Y)-3+q*8.5), r*.9, .1)
    for k in range(11):
        for y in np.arange(FRAME+11+k*6, FRAME+103, 7.5):
            for u in np.arange(-34-WIDE, 35+WIDE, 7.5):
                z = -SLOPE_OUT*(y-OUT_Y)+41+k*7
                if z > 22 or z < -80: continue
                r = R.uniform(5.2, 7.6); BIG.put(low[R.integers(0, 30)], P(OUT_X+u+R.uniform(-1.6, 1.6), y+R.uniform(-1.6, 1.6), z), r, .1)

# ---- fire, ladders
def flames(c, h, power):                                                                                             # glowing coal, a few logs and the fire itself, at height h over c
    G.name('fire'); boxes(np.array([c+(math.cos(t)*r, math.sin(t)*r, h+R.uniform(-.3, 1.7)) for t, r in zip(R.uniform(0, 6.3, 46), R.uniform(0, 2.7, 46))]), I3, (.7, .65, .55), GLASS, .2); glow(.25)
    for a, b in (((-3.4, .6, 1.4), (3., -.8, 3.6)), ((2.9, 1.7, 1.2), (-1.8, -1.9, 4.2)), ((-1.2, -2.8, 1.6), (1., 2.7, 3.4))): log(c+np.array(a)+(0, 0, h), c+np.array(b)+(0, 0, h), .85, .05)
    for u, v, l, r in ((0, .2, 13., 2.1), (-1.9, -.5, 9.4, 1.6), (1.9, -.3, 10.4, 1.7), (.9, 1.3, 8., 1.5), (-1., 1.4, 7., 1.4), (.2, -2., 7.2, 1.5), (-2.9, .6, 5.4, 1.1), (3., .9, 6., 1.1)): lathe(c+(u, v, h+.8), [(.1, 0), (r*.8, l*.12), (r, l*.28), (r*.72, l*.52), (r*.34, l*.78), (.04, l)], GLASS, 9, squash=.8); glow(1.)
    lamps.append((c+(0, 0, h+10.5), power))
def basket(x, y, power, h=14.):                                                                                      # an iron fire basket on three legs, as high as a hip
    c = P(x, y, here(x, y)); G.name('fire baskets')
    for k in range(3): t = k*2.094+.5; a = np.array((math.cos(t), math.sin(t), 0)); beam(c+a*5.4, c+a*2.2+(0, 0, h-1), 1., 1., IRON, tone=.5); beam(c+a*2.2+(0, 0, h-1), c+a*4.+(0, 0, h+4.6), .9, .9, IRON, tone=.5); boxes(c+a*5.4+(0, 0, .3), I3, (.9, .9, .35), IRON, .1, .6)
    for z, r in ((h*.42, 3.95), (h-1.2, 2.6), (h+1.6, 3.5), (h+4.4, 4.3)): lathe(c, [(r-.35, z), (r+.35, z), (r+.35, z+.75), (r-.35, z+.75), (r-.35, z)], IRON, 20, tone=.6)
    lathe(c, [(0, h-1.4), (2.6, h-1.4), (2.6, h-.8), (0, h-.8)], IRON, 14, tone=.3)
    for k in range(12): t = k*math.pi/6; a = np.array((math.cos(t), math.sin(t), 0)); beam(c+a*2.5+(0, 0, h-1), c+a*4.2+(0, 0, h+4.8), .5, .42, IRON, tone=.7)
    flames(c, h, power)
def ladder(x, y0, y1, z0, z1, w=6.4):
    for sd in (-1, 1): beam(P(x+sd*w/2, y0, z0), P(x+sd*w/2, y1, z1), 1.2, 1.4, up=(0, 1, 0), tone=.55)
    n = round((z1-z0)/4.4)
    for i in range(n): t = (i+.6)/n; beam(P(x-w/2-.5, y0+(y1-y0)*t+.3, z0+(z1-z0)*t), P(x+w/2+.5, y0+(y1-y0)*t+.3, z0+(z1-z0)*t+R.uniform(-.2, .2)), 1., 1., tone=R.uniform(.5, .8))

# ---- steps with kerbs, a lantern on a barrel, a bench
def kerbs(x, y0, y1, zt, zb, half):                                                                                  # cut stones along both sides of a flight
    n = max(2, round((y1-y0)/7.)); d = (y1-y0)/n; s = (zt-zb)/(y1-y0); t = unit(P(0, 0, s)-P(0, 1, 0)); ax = np.stack([(1., 0, 0), t, np.cross((1., 0, 0), t)])
    for sd in (-1, 1):
        for j in range(n): y = y0+(j+.5)*d; boxes(P(x+sd*(half+1.45), y, zt-(y-y0)*s-1.5+R.uniform(-.3, .2)), ax, (1.35, d*math.sqrt(1+s*s)/2-.12, 2.9), COBBLE, .4, R.uniform(.3, .75))
def on_barrel(x, y, power, dx=0, dy=8): z = here(x, y); G.up = z; barrel(x, y, False); G.up = 0.; storm_lantern(P(x, y, z+13.7)); lamps.append((P(x+dx, y+dy, z+27), power))
def bench(x, y, w, turn): c = P(x, y, here(x, y)); ax = flat_ax(turn); [boxes(c+ax[1]*q+(0, 0, 6.2), ax, (w/2, 1.45, .55), WOOD, .2, R.uniform(.5, .8)) for q in (-1.6, 1.6)]; [boxes(c+ax[0]*sd*(w/2-2.4)+(0, 0, 2.8), ax, (1.5, 2.6, 2.9), WOOD, .3, .35) for sd in (-1, 1)]
