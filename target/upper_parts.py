"""What only stands at the upper end of Narshe: the timbered gate of the mine, the railway on its trestle, the bridge between the shelves, the hoist of the winch house, tool boards.  town_scene.py loads this when PLACE=upper."""
from town_kit import *
from mine_kit import COAL, BIG, I3, bucket, hang, rope, rope_coil, tub
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__})                                                                # everything town_scene.py can do

def cave(xm, y0, deep, w, h, z, seed, light=3):                                                                                                      # a rough tunnel into the rock, black further in
    across = np.concatenate([np.full(6, -1.), -np.cos(np.linspace(0, math.pi, 12)[1:-1]), np.full(6, 1.)]); up = np.concatenate([np.linspace(-.04, .82, 7)[:-1], arch_top(across[6:-6]), np.linspace(.82, -.04, 7)[1:]]); rows = []; n = 10
    for i in range(n): d = deep*i/(n-1); rough = (fbm(np.full(len(across), d*.16)+up*2, across*2+up*3, seed)-.5)*3; k = 1.08 if i == 0 else 1.; rows.append(np.stack([xm+(across*w*k+rough*np.sign(across)*.6)-OX, np.full(len(across), OY-(y0-d)), z+up*h*k+rough*(up > .4)], 1))
    q = np.stack(rows)[:, ::-1]; sheet(q[:light+1], STONE, tone=.3); sheet(q[light:], IRON, tone=0); e = q[-1]; c = np.array((xm-OX, OY-(y0-deep), z+h*.4)); G.add(np.stack([np.repeat(c[None], len(e)-1, 0), e[:-1], e[1:]], 1), IRON, (0, 0, 0))
    g, d = np.meshgrid(np.linspace(-1.05, 1.05, 13), np.linspace(-4, deep, 21)); f = np.stack([xm+g*w-OX, OY-(y0-d), z-.9+1.1*fbm(g*3, d*.2, seed+9)], 2); cut = 2+light*2; sheet(f[:cut+1], STONE, tone=.2); sheet(f[cut:], IRON, tone=0)
def post_foot(x, y, z, r=3.4): boxes(P(x, y, z+.5), I3, (r, r, 1.6), COBBLE, .4); pad(P(x+R.uniform(-2, 2), y+r*.7, z), r*1.1, r*.7, 1.5, .2)
def mine_gate():                                                                                                                                     # a porch of heavy timber before the gate, and a wall of posts and boards above it that holds back the mountain
    G.name('mine gate'); z, xm, y0 = UPPER, GATE_X, GATE_Y; xs = (xm-31.6, xm+31.6); H = 38
    for k, y in enumerate((y0+2.5, y0+16)):
        t = (.35, .6)[k]
        for sd, x in zip((-1, 1), xs): beam(P(x, y, z-2), P(x-sd*.6, y, z+H), 5, 5, up=(0, 1, 0), tone=t+R.uniform(-.06, .06)); post_foot(x, y, z); beam(P(x-sd*2, y, z+H-9.2), P(x-sd*11, y, z+H-.4), 2.6, 2.8, up=(0, 1, 0), tone=t-.1); [boxes(P(x-sd*.6+a, y+2.75, z+H+2.6+b), I3, (.55, .35, .55), IRON, .1, .8) for a, b in ((-1.3, -1.3), (1.3, 1.3))]
        beam(P(xs[0]-8, y, z+H+2.6), P(xs[1]+8, y, z+H+2.6+R.uniform(-.4, .4)), 5.2, 5.2, tone=t+.05)
    for u in np.arange(xs[0]-7, xs[1]+7.5, 4.55): beam(P(u+R.uniform(-.3, .3), y0+20.5+R.uniform(-1.3, 1), z+H+6.6), P(u+R.uniform(-.4, .4), y0-3, z+H+7.2), 4.3*R.uniform(.9, 1.02), 2.5, tone=R.uniform(.3, .75))
    cover(xs[0]-6, y0+6.6, xs[1]+6.5, y0+19.6, z+H+8, 3.2); planks(473, y0-8, 535, y0+21, z+.6, 'x')
    f = Face(P(xm-11, y0+21.4), P(xm+11, y0+21.4)); f.box(0, 22, z+H-3.4, z+H+9.8, -.6, .5, WOOD, .3, .3); tool_sign(f, 11, z+H+3.2)
    G.name('mine gate wall'); xs2 = np.linspace(xm-53, xm+53, 8); tops = [z+R.uniform(92, 97) for _ in xs2]; base = z+H+7
    for k, h in enumerate(np.arange(base+1, z+93, 5.4)): u = xm-56+R.uniform(0, 3); [(lambda a, l: beam(P(a, y0-1.4+R.uniform(-.5, .5), h+R.uniform(-.4, .4)), P(a+l-.5, y0-1.4+R.uniform(-.5, .5), h+R.uniform(-.4, .4)), 1.3, 4.9, tone=R.uniform(.12, .5)))(a, l) for a, l in ((u, 38), (u+38, 34), (u+72, 37))]                          # the boards behind
    for j, (x, t) in enumerate(zip(xs2, tops)):
        foot = base-1 if abs(x-xm) < 38 else min(base-1, surf(x, y0+6)-3)
        beam(P(x, y0+3, foot), P(x+R.uniform(-.5, .5), y0+1.6, t), 3.8, 3.8, up=(0, 1, 0), tone=R.uniform(.4, .65)); pad(P(x, y0+1.6, t), 2.4, 2.4, 1.7, .15)
    for h in (base+13, base+29, base+45): beam(P(xm-57, y0+5.6, h+R.uniform(-.5, .5)), P(xm+57, y0+5.6, h+R.uniform(-.5, .5)), 2.4, 3.2, tone=.5); snow_line(P(xm-56, y0+5.6, h+1.6), P(xm+56, y0+5.6, h+1.6), 1., 1.1, .6)
    for j in range(7):
        a, b = xs2[j]+1.5, xs2[j+1]-1.5; h = base+13+16*(j % 2); beam(P(a, y0+4.6, h+1), P(b, y0+4.6, h+15), 1.7, 1.9, up=(0, 1, 0), tone=.35)
        if j in (0, 2, 4, 6): beam(P(b, y0+5, h+1), P(a, y0+5, h+15), 1.7, 1.9, up=(0, 1, 0), tone=.4)
    for x in (xs2[2]+4, xs2[5]-4): beam(P(x, y0+17.5, base+1.5), P(x, y0+6.6, base+31), 3, 3, up=(1, 0, 0), tone=.55); boxes(P(x, y0+18, base+1.5), I3, (2.6, 2.4, 1.4), WOOD, .3, .7)                                                      # raking struts from the porch to the wall
    G.name('mine gate lantern'); x, y = xs[0], y0+16; beam(P(x-1, y+.6, z+H-4.5), P(x-13.5, y+.6, z+H-3.8), 1.9, 2.1, tone=.55); beam(P(x-2, y+.6, z+H-13), P(x-9.5, y+.6, z+H-5), 1.4, 1.4, up=(0, 1, 0), tone=.4); lantern(P(x-11.4, y+.6, z+H-11.2), 3.0e4, 2.4)
    G.name('mine tunnel'); cave(xm, y0+1, 74, 28.4, 43, z, 310, 1)
    for y, t in ((y0-13, .14), (y0-30, .05)): [beam(P(xm+sd*27, y, z-1), P(xm+sd*26, y, z+37), 4.4, 4.4, up=(0, 1, 0), tone=t) for sd in (-1, 1)]; beam(P(xm-30, y, z+39), P(xm+30, y, z+39), 4.6, 4.6, tone=t)
    G.name('mine rails')
    for sd in (-1, 1):                                                                                                                               # the rails run out of the mine and disappear under the snow
        e = [P(xm+sd*4.7+.5*math.sin(y*.05), y, z+(.7 if y < y0+20 else .7-.008*(y-y0-20))) for y in np.arange(y0-20, y0+66, 6.)]; [beam(a, b+unit(b-a)*.1, .8, .9, IRON, tone=.75) for a, b in zip(e, e[1:])]
    for y in np.arange(y0+25, y0+44, 7.8): boxes(P(xm+R.uniform(-.5, .5), y, z+.3), I3, (7.6, 1.5, .6), WOOD, .25, R.uniform(.15, .5))

STREET_GAP = (394, 456)                                                                                                                              # nothing hangs down where the street passes below the trestle
def trestle():                                                                                                                                       # the railway from the western mines to the eastern ones: boards and rails on bents of timber
    z, x0, x1, ya, yb = RAIL, 274, AREA[2]-4, 738.5, 754.5; G.name('trestle')
    planks(x0, ya, x1, yb, z, 'y')
    for y in (ya+2.6, yb-2.6): beam(P(x0-3, y, z-3.4), P(x1, y, z-3.4), 2.8, 3.8, tone=.25)
    for sd in (-1, 1):
        q = [P(x, (ya+yb)/2+sd*4.6, z+.55) for x in np.arange(x0-34, x1+1, 14)]; [(beam(a, b, .8, 1.1, IRON, tone=.75), beam(a+(0, 0, .48), b+(0, 0, .48), .5, .16, STEEL, tone=.35, bevel=.04)) for a, b in zip(q, q[1:])]
    snow_line(P(x0, yb-1, z-.05), P(x1, yb-1, z-.05), 1.1, 1.2, .72, 4, 15); snow_line(P(x0, ya+1.1, z-.05), P(x1, ya+1.1, z-.05), 1.2, 1.4, .8, 5, 18)
    for u in np.arange(x0+8, x1, 23): pad(P(u+R.uniform(-8, 8), (ya+yb)/2+R.uniform(-1.5, 1.5), z-.1), R.uniform(3, 8), R.uniform(1.2, 2.6), R.uniform(.5, 1.), .25)
    bents = [276, 304, 332, 360, 388, 463]+list(np.arange(494, AREA[2]-4, 31.)); up_ = 15.5
    for x in np.arange(x0+2, x1, 31.):                                                                                                               # hand rail on the far side, so that it never stands before the track
        beam(P(x, ya-1.4, z-6), P(x, ya-1.4, z+up_), 2.1, 2.1, tone=R.uniform(.35, .6)); beam(P(x, ya-8, z-7), P(x, ya-2.4, z+8), 1.4, 1.4, up=(1, 0, 0), tone=.4); beam(P(x, ya-9, z-6.6), P(x, ya+3, z-6), 1.8, 2., tone=.3); pad(P(x, ya-1.4, z+up_), 1.6, 1.6, 1.3)
    for h, t in ((up_-1.8, .6), (8, .45)): beam(P(x0, ya-1.4, z+h), P(x1, ya-1.4, z+h), 1.3, 1.9, tone=t); snow_line(P(x0, ya-1.4, z+h+.9), P(x1, ya-1.4, z+h+.9), .8, .9, .62)
    for a, b in zip(bents, bents[1:]):
        if a >= STREET_GAP[0]-8 and b <= STREET_GAP[1]+10: [beam(P(a+(x-a), y, z-17), P(x+sd*15, y, z-5), 2.4, 2.6, up=(0, 1, 0), tone=.4) for y in (ya+2.6, yb-2.6) for x, sd in ((a, 1), (b, -1))]; continue
        beam(P(a, yb-2.4, z-19), P(b, yb-2.4, z-19), 1.8, 2.2, tone=.3); n = 1+(a//31) % 2; beam(P(a, yb-1.6, z-18.6), P(b, yb-1.6, z-5.4), 1.6, 1.7, up=(0, 1, 0), tone=.5); beam(P(b, yb-1.2, z-18.6), P(a, yb-1.2, z-5.4), 1.6, 1.7, up=(0, 1, 0), tone=.42) if n == 2 else None
    for x in bents:
        g = [float(at('low', x, y))-2 for y in (ya+2.6, yb-2.6)]; beam(P(x, ya-1, z-6.6), P(x, yb+1, z-6.6), 3, 3, tone=.35)
        for y, k in zip((ya+2.6, yb-2.6), g):
            if z-8-k > 3: beam(P(x, y, k), P(x, y, z-8), 3, 3, tone=R.uniform(.35, .55)); post_foot(x, y, surf(x, y)-.4, 2.9) if surf(x, y) < z-14 else None
        if z-8-max(g) > 16: beam(P(x, ya+2.6, max(g)+6), P(x, yb-2.6, z-10), 1.7, 1.7, up=(1, 0, 0), tone=.35)
        for t in np.arange(z-36, max(g)+8, -17.): beam(P(x-.1, ya+1, t), P(x-.1, yb-1, t), 1.8, 2, tone=.35)
    G.name('ore cart'); y = (ya+yb)/2; G.up = z-float(at('ground', 588, y)); tub(588, y); G.up = 0.
def king_bridge():                                                                                                                                   # loose boards between the two shelves, carried by two frames of tall poles
    z, x0, x1, ya, yb = SHELF_, 400, 577, 433, 447; G.name('bridge'); planks(x0, ya, x1, yb, z, 'y')
    for y in (ya+1.4, yb-1.4): beam(P(x0-4, y, z-3), P(x1+4, y, z-3), 2.4, 3.2, tone=.25)
    for sd, y, xa, xb in ((-1, ya-3.9, x0-3, 556), (1, yb+3.9, x0+3, x1-4)):                                                                        # the ropes end where people step off the bridge
        for xm in (424, 540):
            top = z+44 if sd < 0 else z+15; apex = P(xm, y, top)
            if sd < 0:
                for d in (-1, 1): beam(P(xm+d*5.5, y, z-15), P(xm-d*1.5, y, top+3), 2.4, 2.4, up=(0, 1, 0), tone=.5); beam(P(xm+(16 if d*(xm-480) > 0 else 31)*d, y, z-2), P(xm+d*1.5, y, top-7), 1.8, 1.9, up=(0, 1, 0), tone=.4)
                for h, w in ((z+13, 8), (z+27, 6)): beam(P(xm-w, y-.2, h), P(xm+w, y-.2, h), 1.8, 2, tone=.45); pad(P(xm, y, h+.9), w*.6, 1., .9)
                pad(apex+(0, 0, 2.6), 1.9, 1.7, 1.5)
            else: beam(P(xm, y, z-15), P(xm, y, top), 2.4, 2.4, tone=.5); pad(apex, 1.7, 1.7, 1.4)
            beam(P(xm, ya-5.2, z-6), P(xm, yb+5.2, z-6), 2.6, 2.8, tone=.3)
        for h in ((8, 14.6) if sd < 0 else (13.6,)): rope(P(xa, y, z+h), P(424, y, z+h), 1.2); rope(P(424, y, z+h), P(540, y, z+h), 2.8, n=13); rope(P(540, y, z+h), P(xb, y, z+h), 1.)
        for x in np.r_[xa, np.linspace(443, 521, 4), xb]: beam(P(x, y, z-5), P(x, y, z+(13.8 if sd < 0 else 12.4)), 1.5, 1.5, tone=.5); pad(P(x, y, z+(13.8 if sd < 0 else 12.4)), 1.1, 1.1, .9)
    snow_line(P(x0+4, ya+.8, z-.05), P(x1-4, ya+.8, z-.05), .8, .8, .55); snow_line(P(x0+4, yb-.8, z-.05), P(x1-4, yb-.8, z-.05), .7, .7, .45)
    for xm, sd in ((x0, 1), (x1, -1)):                                                                                                               # struts from the rock on both sides
        for y in (ya+1.4, yb-1.4): a = P(xm-sd*1, y, z-34); beam(a, P(xm+sd*34, y, z-5), 2.6, 2.8, up=(0, 1, 0), tone=.4); beam(P(xm-sd*1, y, z-20), P(xm+sd*17, y, z-19.6), 1.7, 1.8, tone=.35)
def gate(): mine_gate(); trestle(); king_bridge()

def rack(x, y, z):                                                                                                                                   # a board with the miners' tools on two posts, with a little roof
    [beam(P(x+sd*6.2, y, z-2), P(x+sd*6.2, y, z+24), 1.9, 1.9, tone=.45) for sd in (-1, 1)]; f = Face(P(x-6.2, y+.2, z), P(x+6.2, y+.2, z)); tool_sign(f, 6.2, 16.4)
    for sd in (-1, 1): boxes(P(x, y+sd*2.2, z+24.6), np.array([(1, 0, 0), (0, math.cos(.45), sd*math.sin(.45)), (0, -sd*math.sin(.45), math.cos(.45))]), (8.2, 2.9, .5), WOOD, .2, .5)
    pad(P(x, y+.2, z+25.2), 8.2, 3.4, 2., .1)
def hoist():                                                                                                                                         # the big wheel beside the winch house, with a bucket of ore over the street
    z, x0, x1, ya, yb = 44, 403, 434, 556, 590; G.name('hoist'); planks(x0, ya, x1, yb, z, 'x'); [beam(P(x0, y, z-3), P(x1+1, y, z-3), 2.2, 3.2, tone=.3) for y in (ya+2, yb-2)]; xm = 418
    for x, y in ((x0+2, yb-2), (x1-2, yb-2), (x1-2, ya+2)):
        g = float(at('low', x, y))-2; beam(P(x, y, g), P(x, y, z-4.6), 2.8, 2.8, tone=.45); beam(P(x, y, z-17), P(x+(9 if x < xm else -9), y, z-4.8), 1.7, 1.7, up=(0, 1, 0), tone=.4)
    for y in (ya+8, yb-9):
        for sd in (-1, 1): beam(P(xm+sd*12.5, y, z-.2), P(xm+sd*1.2, y, z+21), 2.3, 2.5, up=(0, 1, 0), tone=.5)
        beam(P(xm-9, y, z+6), P(xm+9, y, z+6), 1.7, 1.9, tone=.4)
    ym = (ya+yb)/2-.5; lathe(P(xm, ya+6, z+20), [(1.4, 0), (1.4, yb-ya-12)], IRON, 12, (0, -1, 0), .7); lathe(P(xm, ya+10, z+20), [(0, 0), (4.6, 0), (4.6, 1), (3.4, 1.2), (3.4, 11), (4.6, 11.2), (4.6, 12.2), (0, 12.2)], WOOD, 18, (0, -1, 0), .5)
    G.part = GEAR['turns']; wheel(Face(P(x0, yb-8, z), P(x1, yb-8, z)), xm-x0, 20, 14.5, .6); G.part = 0
    a, b = P(xm-2, ym, z+30), P(441, ym, z+34.5); beam(P(x1-3, ya+5, z), P(x1-3, ym, z+33), 2.2, 2.2, up=(1, 0, 0), tone=.45); beam(P(x1-3, yb-12, z), P(x1-3, ym, z+33), 2.2, 2.2, up=(1, 0, 0), tone=.45); beam(P(x1-16, ym, z+32), b, 2.2, 2.6, tone=.55); pad(P(x1-1, ym, z+35), 5, 1.2, 1., .2)
    beam(P(xm+3, ym, z+22), P(439, ym, z+33), .6, .6, PLASTER, tone=.4); lathe(P(439, ym+1, z+33), [(0, 0), (1.9, 0), (1.5, 1), (1.9, 2), (0, 2)], IRON, 12, (0, 1, 0), .8); beam(P(440.2, ym, z+33), P(440.2, ym, z-1.5), .6, .6, PLASTER, tone=.4)
    G.up = z-8.5-float(at('ground', 440, ym)); bucket(440.2, ym); G.up = 0.; G.name('hoist'); snow_line(P(x0+1, yb-.8, z), P(x1-1, yb-.8, z), .8, .9, .6); pad(P(x0+4, ya+4, z), 3, 3, 1.6, .2)
def braced(h, rows=(604,)):                                                                                                                          # crosses of timber between the posts of a house
    p = sorted(h['posts'])
    for (xa, ya), (xb, yb) in zip(p, p[1:]):
        t = h['z']-6; b = max(float(at('surface', xa, ya)), float(at('surface', xb, yb)))+4
        if t-b > 9: beam(P(xa, ya+1.2, b), P(xb, yb+1.2, t), 1.7, 1.8, up=(0, 1, 0), tone=.45); beam(P(xa, ya+1.7, t), P(xb, yb+1.7, b), 1.7, 1.8, up=(0, 1, 0), tone=.38); beam(P(xa-2, ya+1, b), P(xb+2, yb+1, b), 1.8, 2, tone=.4); snow_line(P(xa, ya+1.2, b+1), P(xb, yb+1.2, b+1), .8, .8, .6)
def things():
    G.name('grates'); [grate(c*16+.2, r*16+.2, c*16+15.8, r*16+15.8) for c, r in GRATES]
    for k, (c, a, b, zt, zb) in enumerate(STAIRS): G.name('stairs %d' % c); reseed(500+c); stairs(c, a, b, zt, zb)
    for d in DECKS: G.name('deck %d %d' % d[:2]); reseed(600+d[0]*64+d[1]); deck(*d)
    d = LOOSE_DECKS[0]; G.name('deck %d %d' % d[:2]); deck(*d)
    G.name('broken bridge'); reseed(640); z = HIGH                                                                                                  # the middle of this bridge has fallen down long ago
    for x, sd in ((433, 1), (447, -1)):
        for y in (194.6, 205.2): beam(P(x-sd*3, y, z-3), P(x+sd*R.uniform(2.5, 4.5), y, z-3.6), 1.9, 2.8, tone=.25)
        for y in np.arange(193.8, 207.5, 3.7): l = R.uniform(.6, 4.4); beam(P(x-sd*1.5, y, z-.8), P(x+sd*l, y+R.uniform(-.5, .5), z-1-.32*l), 3.3, 1.2, tone=R.uniform(.4, .8))
    reseed(650); ends = ((284, 209, -1), (641, 178, 1), (369, 824, -1))
    for n, ((x, y, z), e) in enumerate(zip(BOILERS, ends)): G.name('boiler %d' % (n+1)); G.up = z; boiler(x, y, e); G.up = 0.
    for k, m in enumerate(MOUTHS): reseed(820+k); minedoor(m)
    reseed(660); G.name('barrels'); [(setattr(G, 'up', z), barrel(x, y)) for x, y, z in ((327.4, 346, SHELF_), (327.2, 359.6, SHELF_))]; G.up = 0.
    G.name('coal'); [(setattr(G, 'up', z), heap(x, y, r, IRON)) for x, y, z, r in ((600, 203.5, HIGH, 3.6), (392, 843, LOW, 4.4))]; G.up = 0.
    G.name('racks'); [rack(*q) for q in RACKS]
    G.name('pipes'); z = surf(355, 690); valve_pipe(341, 370, 690, z-.5, True, False)
    y, z = 393, SHELF_+13; pipe(P(704, y, z), P(AREA[2]-6, y, z), 1.7); [(beam(P(x, y, float(at('low', x, y))-2), P(x, y, z-1.6), 1.8, 1.8, IRON), boxes(P(x, y, z-1.9), I3, (2.4, 2, .6), IRON)) for x in range(726, AREA[2]-10, 47)]; pipe(P(713, y, z), P(713, y, z+9), 1.4); snow_line(P(706, y, z+1.5), P(AREA[2]-10, y, z+1.5), .9, .8, .55, 4, 14)
    hoist(); G.name('house timber'); [braced(h) for h in HOUSES if h.get('ledge') is not None and h['name'] != 'hut']
    G.name('air shaft'); z = surf(440, 98); chimney(440, 98, z-6, z+15, 10)
    G.name('hole'); cave(568.5, 271, 20, 9.4, 21, 84, 330, 1)
    for t, name in ((COAL, 'ore cart'), (BIG, 'rocks')): G.name(name); [G.add(a, b, c) for a, b, c in zip(t.t, t.k, t.s)]; t.t.clear(), t.k.clear(), t.s.clear()
