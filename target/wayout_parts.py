"""What stands in the way out of the mines (map 322): steps cut into the stone, the hoist beside the long stair, the miners' store on its platform, the switch, ropes along the drop, fire baskets and both ways out.  mine_scene.py loads this."""
from mine_ways import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
bolts = lambda x, y, z, us, vs: [boxes(P(x+u, y, z+v), I3, (.45, .3, .45), IRON, .1, .8) for u in us for v in vs]

# ---- timber
def hoist():                                                                                                         # stands before the cliff beside the long stair: carries the landing next to its head, holds the roof and lifts loads up from the path
    z0, z1, h = here(344, 266), Z_TOP, 42; y = 226.5
    for x, lean in ((329., .7), (374.5, -.7)):
        beam(P(x-lean, y+.8, z0-3), P(x+lean*.4, y, z1+h), 4.8, 4.8, up=(0, 1, 0), tone=R.uniform(.45, .6)); boxes(P(x-lean, y+.8, z0+.6), I3, (3.7, 3.4, 1.7), COBBLE, .4); s = 1 if x < 350 else -1
        beam(P(x+s*.6, y, z1+h-11), P(x+s*9.6, y, z1+h-.4), 2.2, 2.6, up=(0, 1, 0), tone=.42); bolts(x, y+2.7, z1+h+2., (-1.1, 1.1), (-1., 1.))
    beam(P(319, y, z1+h+2.2), P(384.5, y, z1+h+2.), 4.8, 4.8, tone=.62)
    beam(P(358.4, y+.4, z0-3), P(358.2, y, z1-4.4), 4., 4., up=(0, 1, 0), tone=.5); boxes(P(358.4, y+.4, z0+.6), I3, (3.2, 3.1, 1.6), COBBLE, .4)
    beam(P(356., y, z1-2.6), P(383, y, z1-2.4), 4., 3.8, tone=.55); beam(P(360.4, y+1.8, z0+5), P(372.2, y+1.8, z1-7), 1.9, 2.5, tone=.4); beam(P(360.4, y-1.6, z1-8), P(372.2, y-1.6, z0+6), 1.7, 2.4, tone=.32)
    x, u = 366., 243.; t = z1+h+6.6; beam(P(x, 212, t), P(x, u+3.4, t+.3), 3.2, 3.8, tone=.5); [boxes(P(x+sd*2., u, t-3.8), I3, (.35, 1.3, 3.2), IRON, .1, .6) for sd in (-1, 1)]
    lathe(P(x-.75, u, t-6.), [(0, 0), (3.1, 0), (2.5, .45), (2.5, 1.05), (3.1, 1.5), (0, 1.5)], IRON, 18, (1, 0, 0), .7); G.name('load'); f = z0+22.; beam(P(x, u+2.7, f+15), P(x, u+2.7, t-6.4), .75, .75, PLASTER, up=(0, 1, 0), tone=.45); rope(P(x, u-2.7, t-6.4), P(x+7.4, y+3.2, z1+11), .9, .7)
    crate_at(x, u+2.7, f, 11, 9, 7.4, .3); ax = flat_ax(.3); [rope(P(x, u+2.7, f+15), P(x, u+2.7, f+7.2)+ax[0]*a*4.9+ax[1]*b*3.9, .1, .55, 3) for a in (-1, 1) for b in (-1, 1)]; [boxes(P(x+7.7+R.uniform(-.3, .3), y+3.2, z1+9.5+k*1.1), I3, (1.6, .7, .5), PLASTER, .2, .4) for k in range(3)]
    G.name('landing')
    for k in range(6): b = 355.9+k*3.7; boxes(P(b+1.95, 219.6+R.uniform(-.6, .3), z1-.1+R.uniform(-.1, .08)), I3, (1.68, 6.8, .55), WOOD, .22, R.uniform(.5, .95))
    for a, b in (((357.4, 225.6), (371.4, 225.6)),):
        for q in np.linspace(0, 1, 2): x = a[0]+(b[0]-a[0])*q; beam(P(x, a[1], z1-1), P(x, a[1], z1+14.6), 1.7, 1.7, up=(0, 1, 0), tone=.5)
        for h_ in (7, 13.2): beam(P(a[0]-1.1, a[1], z1+h_), P(b[0]+1.6, b[1], z1+h_+R.uniform(-.3, .3)), 1.2, 1.7, tone=.65)
def firewood():                                                                                                      # stacked for the fire beside it, the cut ends towards us
    z = here(218, 474); [beam(P(200.8, y, z+.5), P(233.6, y, z+.5), 1.5, 1.1, tone=.3) for y in (467.5, 475.5)]; [beam(P(x+sd*.4, 478.2, z-3), P(x-sd*.3, 477.8, z+18.5), 1.6, 1.6, up=(0, 1, 0), tone=.4) for x, sd in ((199.9, -1), (234.4, 1))]
    for k in range(5):
        x = 201.9+(k % 2)*2.2+(4.5 if k == 4 else 0)
        while x < 231.8-(k % 2)*2.-(9 if k == 4 else 0):
            r = R.uniform(1.75, 2.35); L = R.uniform(13, 15.5); y = 479+R.uniform(-.9, .8); c = P(x+r, y, z+1.1+r+k*3.72+R.uniform(-.15, .15)); t = R.uniform(-.03, .03); ax = (t, math.cos(t), 0)
            lathe(c, [(0, 0), (r*.93, 0), (r, .3), (r*.97, L*.5), (r, L), (0, L)], WOOD, 9, ax, R.uniform(.12, .5)); lathe(c-np.array(ax)*.12, [(0, 0), (r*.80, 0), (r*.84, .1)], PLASTER, 9, ax, R.uniform(.38, .55)); lathe(c-np.array(ax)*.17, [(0, 0), (r*.30, 0), (r*.32, .1)], WOOD, 8, ax, R.uniform(.7, .9)); x += r*2+.12
def ropes():                                                                                                         # posts with two ropes where the ground falls away
    q = [(p[0], p[1], here(*p)) for p in ROPE]
    for x, y, z in q: a = R.uniform(-.6, .6); beam(P(x-a, y, z-5), P(x+a, y, z+15), 1.9, 1.9, up=(0, 1, 0), tone=R.uniform(.4, .6)); [boxes(P(x+a*k, y, z+h), I3, (1.25, 1.25, .5), PLASTER, .2, .35) for h, k in ((13., .8), (7., .3))]
    for a, b in zip(q, q[1:]):
        for h, r in ((13., .62), (7., .52)): rope(P(a[0], a[1], a[2]+h), P(b[0], b[1], b[2]+h), 1.1+R.uniform(0, .8), r)

# ---- the store above the path, the switch
def store():
    zf = here(266, 406); z = zf+27.; y0, y1 = 376., 403.; G.name('store')
    for x in (253.5, 278.5):
        for y in (y1-2.4, y0+3): beam(P(x+(.8 if x < 260 else -.8), y, zf-2), P(x, y, z-3.2), 3.3, 3.3, up=(0, 1, 0), tone=R.uniform(.4, .6)); boxes(P(x, y, zf+.5), I3, (2.7, 2.6, 1.3), COBBLE, .4)
        beam(P(x, y0, z-2.2), P(x, y1+1.6, z-2.2), 2.6, 3., tone=.45)
    for sd in (-1, 1): beam(P(266+sd*12, y1-2.4, z-10.5), P(266+sd*5.5, y1-2.4, z-1.6), 1.7, 2., up=(0, 1, 0), tone=.4)
    x = 249.6
    while x < 282: b = min(R.uniform(3.7, 5.1), 283.2-x); boxes(P(x+b/2, (y0+y1)/2+R.uniform(-.5, .8), z-.05+R.uniform(-.1, .1)), I3, (b/2-.17, (y1-y0)/2+.6, .6), WOOD, .22, R.uniform(.4, .95)); x += b+.02
    crate_at(259.8, 386.5, z+.6, 14, 11, 11, .05)
    for u in (-4.2, 4.2): boxes(P(259.8+u, 386.5+5.9, z+6.2), flat_ax(.05), (.75, .3, 5.6), IRON, .1, .7); boxes(P(259.8+u, 386.5, z+11.9), flat_ax(.05), (.75, 6., .3), IRON, .1, .7)
    crate_at(273.6, 384., z+.6, 9, 8.5, 7.6, -.22); [beam(P(253+R.uniform(-1, 1), 397.4+k*2.2, z+1.2+.0*k), P(270+R.uniform(-1, 1), 396.6+k*2.2, z+1.3), 2., 1.1, tone=R.uniform(.5, .9)) for k in range(2)]
    for k in range(3): c = P(274.6, 395.6, z+1.1+k*1.05); r = 3.2; q = [c+(math.cos(t)*r, math.sin(t)*r, 0) for t in np.linspace(0, 2*math.pi, 17)]; [beam(a, b, 1.1, 1.1, PLASTER, tone=.4) for a, b in zip(q, q[1:])]
    x, y = 281.2, y1-1.6; beam(P(x, y, z-6), P(x, y, z+29), 2.3, 2.3, up=(0, 1, 0), tone=.5); beam(P(x-2, y, z+26.6), P(x+11.6, y, z+27.2), 1.7, 1.9, tone=.55); beam(P(x, y, z+19), P(x+6.6, y, z+26), 1.3, 1.3, tone=.35); hang(P(x+9.6, y, z+19.4), 2.6e4, 3.4)
    G.name('ladder'); ladder(266.4, 411.6, y1+2.6, zf, z+11, 6.6)
    G.name('under the store'); G.up = zf; barrel(260.4, 390.5, False); G.up = 0.; shovel(P(271, 391, zf), P(274.4, 385.4, zf+17)); pickaxe(P(268.6, 389.6, zf), P(267., 383.6, zf+16))
SWITCH = (152.6, 456.6)
def switch():                                                                                                        # an iron lever on a board, at the height of the hands, with a chain that goes up into the rock
    x, y = SWITCH; z = here(x, y); G.name('switch'); beam(P(x, y-2., z-2), P(x, y-2.4, z+37), 4.2, 3., up=(0, 1, 0), tone=.4); boxes(P(x, y, z+25), I3, (5.4, .8, 8.6), WOOD, .3, .75); [boxes(P(x, y+.95, z+25+q), I3, (5.6, .25, .8), IRON, .1, .6) for q in (-6.4, 6.4)]
    [boxes(P(x+sd*4.4, y+1.3, z+25+q), I3, (.5, .3, .5), STEEL, .1, .4) for sd in (-1, 1) for q in (-6.4, 6.4)]; boxes(P(x, y+1.2, z+25), I3, (2.7, .5, 5.2), IRON, .3, .75)
    t = np.linspace(-.9, .9, 9); q = [P(x, y+1.6+math.cos(a)*3.1, z+24.4+math.sin(a)*4.8) for a in t]; [beam(a+(sd*1.3, 0, 0), b+(sd*1.3, 0, 0), .6, .8, BRASS, tone=.4) for a, b in zip(q, q[1:]) for sd in (-1, 1)]
    lathe(P(x-2.4, y+2., z+23.4), [(0, 0), (1.3, 0), (1.3, 4.8), (0, 4.8)], STEEL, 12, (1, 0, 0), .4); beam(P(x, y+2., z+23.4), P(x+.4, y+6.2, z+32.6), 1.2, 1.2, STEEL, tone=.25); lathe(P(x+.4, y+6., z+32.), [(0, 0), (1.2, .4), (1.75, 1.7), (1.2, 3.), (0, 3.4)], BRASS, 14, tone=.7)
    for k in range(14): boxes(P(x-3.6, y+.4-(k*.16), z+34+k*1.55), I3, (.62, .24, .95) if k % 2 else (.24, .62, .95), IRON, .1, .85)
    lathe(P(x-4.4, y-1.6, z+55.6), [(0, 0), (2.7, 0), (2.2, .6), (2.2, 1.1), (2.7, 1.7), (0, 1.7)], IRON, 16, (1, 0, 0), .6)

# ---- both ways out
def upper():                                                                                                         # the secret way in from the town: it turns off into the rock, and a lantern stands inside
    w = Way('upper'); [w.frame(v, 4.6 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -14, -29, -45, -60))]; w.lining([1.4, -14, -29, -45, -62])
    storm_lantern(w.q(-13.5, -21, 0)); lamps.append((w.q(-9.5, -17, 15), 2.6e4)); beam(w.q(-w.w-4, .4, w.h+1.8), w.q(-w.w-12.4, 3., w.h+1.5), 1.8, 1.9, tone=.5); w.lamp(-w.w-10.6, 2.6, w.h-7.4, 2.2e4, 5.6)
def kerbs(x, y0, y1, zt, zb, half):                                                                                  # cut stones along both sides of a flight
    n = max(2, round((y1-y0)/7.)); d = (y1-y0)/n; s = (zt-zb)/(y1-y0); t = unit(P(0, 0, s)-P(0, 1, 0)); ax = np.stack([(1., 0, 0), t, np.cross((1., 0, 0), t)])
    for sd in (-1, 1):
        for j in range(n): y = y0+(j+.5)*d; boxes(P(x+sd*(half+1.45), y, zt-(y-y0)*s-1.5+R.uniform(-.3, .2)), ax, (1.35, d*math.sqrt(1+s*s)/2-.12, 2.9), COBBLE, .4, R.uniform(.3, .75))
def things():
    for i, (c0, c1, a, b, zt, zb, n) in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); q = ((X(c0)+X(c1))/2+8, a, b, zt, zb); stone_steps(*q, n, (c1-c0+1)*8+.4); kerbs(*q, (c1-c0+1)*8+.4)
    G.name('hoist'); hoist(); G.name('firewood'); firewood(); G.name('ropes'); ropes(); store(); switch()
    G.name('way out'); way_down(); G.name('upper way'); upper()
    for x, y, power in FIRES: basket(x, y, power)
    G.name('corner'); G.up = here(113, 475); barrel(113.5, 474, False); G.up = 0.; crate(114.5, 488.5, 11, 10, 9, .16); bucket(121.4, 497.); rope_coil(114, 488, 9.4)
    G.name('tools'); z = here(326, 160); crate(324.5, 158, 11, 9.5, 9, -.12); pickaxe(P(333, 162, z), P(331.6, 155, z+16)); shovel(P(319, 168.5, z), P(317.6, 162, z+17))
    lamps.append((P(OUT_X, FRAME+16, -SLOPE_OUT*(FRAME+16-OUT_Y)+17), 1.6e4))                                       # the pale night at the end of the steps: must be the last lamp, see COLD
def pit(flat_): pass

# ---- where no rock may be
ROPE = [(357, 300), (357.5, 327), (357.4, 355.5), (343.5, 367), (341.5, 393), (326.5, 402), (324.5, 416), (309, 426), (307, 436), (293, 446), (278, 456), (277.5, 478)]
FIRES = [(185, 470, -4.6e4), (309.5, 262, -4.0e4), (379, 262, -4.0e4), (360, 137.5, -4.4e4)]
SOLID = [(x-5.5, y-5.5, x+5.5, y+5.5) for x, y, _ in FIRES]+[(x-1.5, y-1.5, x+1.5, y+1.5) for x, y in ROPE]+[(249, 375, 284, 406), (199, 463, 236, 482), (145, 454, 160, 464), (107, 467, 124, 500), (317, 151, 336, 172), (326, 222, 333, 231), (354, 214, 380, 250)]
TRACK = np.array([(-900., -900.)])
def blocked(x, y, z): return in_mouths(x, y, z) | in_way_down(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; Way('upper').cover(FAMS, low, 60); cover_way_down(low); shoulders(low)
def shoulders(low):                                                                                                  # rock on both sides of the hoist, as high as its beam: it stands in a narrow place, not in the open
    for x0, sd in ((324.4, -1), (379.8, 1)):
        for y in np.arange(200, 240, 6.5):
            for k in range(4):
                top = Z_TOP+44-9*k*(1 if sd < 0 else 1.1)-abs(y-222)*.5
                for z in np.arange(Z_TOP-26, top, 8.5): r = R.uniform(5.6, 8.2); BIG.put(low[R.integers(0, 30)], P(x0+sd*(r+k*7.5+R.uniform(0, 1.5)), y+R.uniform(-1.5, 1.5), z-r*.5), r, .12)
EASY = {'hoist'}
MATES = [{a, b} for a, b in (('footing', 'rocks'), ('fire', 'fire baskets'), ('way out', 'rocks'), ('snow', 'way out'), ('hoist', 'landing'), ('hoist', 'load'), ('hoist', 'rocks'), ('store', 'ladder'), ('upper way', 'rocks'))]      # these belong together
MOVES = set()
CAST = [('locke_front', 21, 11, 0), ('terra_front', 24, 9, 0), ('locke_front', 21, 15, 0), ('terra_up', 20, 20, 0), ('locke_front', 17, 26, 0), ('locke_up', 9, 29, 0), ('terra_front', 11, 31, 0), ('locke_front', 11, 33, 0)]
SHAFT, COLD, CLEAR = (*P(560, 290, 330), 9.e4, *P(356, 396, 10), math.radians(11)), 1, .45      # a pale beam that falls through a crack far above into the drop
