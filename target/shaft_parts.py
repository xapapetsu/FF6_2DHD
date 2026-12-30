"""What stands in the shaft (map 321): the headframe with its wheel, winch and ore bucket, the bridge, the brace across the shaft, the old staging with its ladders, steps cut into the stone, fire baskets, the resting place and both ways out.  mine_scene.py loads this."""
from mine_ways import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

# ---- the headframe: ore comes up from the deep here
HEAD = (231.5, 296., 274.)                                                    # both posts and how far back they stand
def headframe():
    xa, xb, y = HEAD; z0, t = Z_HALL, Z_HALL+54.
    for x, s in ((xa, 1), (xb, -1)):
        beam(P(x-s*.6, y+.6, z0-3), P(x, y, t-2.4), 5., 5., up=(0, 1, 0), tone=R.uniform(.45, .6)); boxes(P(x-s*.6, y+.6, z0+.6), I3, (3.9, 3.7, 1.7), COBBLE, .4); beam(P(x+s*.6, y, t-14), P(x+s*12, y, t-2.6), 2.4, 2.8, up=(0, 1, 0), tone=.4)
        [boxes(P(x+u, y+2.9, t+v), I3, (.45, .3, .45), IRON, .1, .8) for u in (-1.2, 1.2) for v in (-1.1, 1.1)]; beam(P(x, y-1.5, t-7), P(x, y-19, t-5), 2.8, 3.2, tone=.35)
    beam(P(xa-8, y, t), P(xb+8, y, t+.3), 5.2, 5.2, tone=.62)
    c = P(249., y+5.6, t-1.); G.name('wheel'); r = 9.6                                                               # a wheel with a groove and six spokes, on an axle that goes through the beam
    lathe(c, [(r-1.6, -1.2), (r+.6, -1.2), (r-.3, -.35), (r-.3, .35), (r+.6, 1.2), (r-1.6, 1.2), (r-1.6, -1.2)], IRON, 30, (0, 1, 0), .85); lathe(c, [(0, -1.8), (2., -1.8), (2., 1.8), (0, 1.8)], IRON, 14, (0, 1, 0), .9)
    for k in range(6): d = np.array((math.cos(k*math.pi/3+.3), 0, math.sin(k*math.pi/3+.3))); beam(c+d*1.5, c+d*(r-1.2), 1.2, 1., IRON, up=(0, 1, 0), tone=.85)
    beam(P(249, y+1.5, t-1.), P(249, y+8.6, t-1.), 1.5, 1.5, IRON, tone=.6); [boxes(P(249+q, y+2.9, t-1.), I3, (.9, .4, 2.9), IRON, .15, .8) for q in (-3.2, 3.2)]
    G.name('winch'); w = P(xa+.4, y+5.6, z0+19)                                                                      # bolted to the post: a drum with a crank
    lathe(w, [(0, -2.7), (4.1, -2.7), (4.1, -2.1), (2.6, -2.1), (2.6, 2.1), (4.1, 2.1), (4.1, 2.7), (0, 2.7)], WOOD, 16, (0, 1, 0), .5); [lathe(w+(0, 0, 0), [(2.6, q-.42), (3.05, q), (2.6, q+.42)], PLASTER, 14, (0, 1, 0), .4) for q in np.arange(-1.6, 1.7, .8)]
    beam(P(xa+.4, y+2, z0+19), P(xa+.4, y+9.4, z0+19), 1., 1., IRON, tone=.6); beam(P(xa+.4, y+9., z0+19), P(xa+4.4, y+9., z0+14.2), 1., .8, IRON, tone=.7); beam(P(xa+4.2, y+8.6, z0+14.4), P(xa+4.2, y+12.2, z0+14.4), 1.2, 1.2, tone=.8)
    G.name('load'); x, q = 249+r, y+5.6; f = z0-3.; rope(P(249-r+.3, q, t-2.), P(xa+3.2, y+5.6, z0+20.4), .4, .7); rope(P(x-.2, q, t-1.), P(x-.2, q, f+25.6), 0., .75, 3)
    b = P(x-.2, q, f); lathe(b, [(0, 0), (5.6, 0), (6.3, .8), (7.8, 8), (7.1, 15.6), (6.5, 15.6), (7.1, 8), (0, 6)], IRON, 22, tone=.45); [lathe(b+(0, 0, h), [(rr-.2, 0), (rr+.4, .1), (rr+.4, 1.3), (rr-.2, 1.4)], IRON, 22, tone=.85) for h, rr in ((1.4, 6.35), (7.3, 7.75), (13.8, 7.3))]
    e = [b+(math.cos(a)*7.4, 0, 14.4+math.sin(a)*10.6) for a in np.linspace(0, math.pi, 11)]; [beam(u, v, .8, .8, IRON, tone=.7) for u, v in zip(e, e[1:])]
    for _ in range(46): a, d = R.uniform(0, 6.3), 6.*R.random()**.6; COAL.put(BARE[R.integers(0, len(BARE))], b+(math.cos(a)*d, math.sin(a)*d, 14.2+2.8*(1-(d/6.4)**2)+R.uniform(-.5, .4)), R.uniform(1.2, 2.3), .7, IRON)
    G.name('headframe'); beam(P(268, y-6, t+3.6), P(268, y+15.5, t+3.9), 2.4, 2.6, tone=.5); hang(P(268., y+13.4, t-14.), 3.8e4, 9.4)

# ---- down in the shaft
def brace():                                                                                                         # a tree trunk that keeps the walls apart, with two lanterns
    a, b = P(158, 381, -5), P(270, 377, -3); log(a, b, 3.1, .45); [lathe(a+(b-a)*t, [(3., 0), (3.5, .1), (3.4, 1.5), (2.9, 1.6)], IRON, 14, b-a, .7) for t in (.2, .8)]
    for t, power, chain in ((.30, 3.0e4, 4.), (.76, 2.2e4, 8.)): hang(a+(b-a)*t-(0, 0, 7.2+chain), power, chain)
def staging():                                                                                                       # boards on beams that stick in the wall under the room, a ladder up to it and one that goes on into the dark
    x0, x1, z = 180., 224., -27.
    for x in (185., 202, 219.): beam(P(x, 344, z-2.2), P(x, 372, z-2.2), 3., 3.4, tone=.35); beam(P(x, 369, z-4), P(x, 350, z-24), 2.4, 2.6, tone=.3)
    y = 351.
    while y < 370: b = R.uniform(3.8, 5.2); boxes(P((x0+x1)/2+R.uniform(-1.6, 1.6), y+b/2, z+R.uniform(-.1, .12)), I3, ((x1-x0)/2+R.uniform(-1.5, 1.), b/2-.2, .65), WOOD, .22, R.uniform(.35, .85)); y += b+.05
    for x in (182., 222.): beam(P(x, 370.4, z-3), P(x, 370.4, z+14), 1.8, 1.8, up=(0, 1, 0), tone=.5)
    rope(P(182, 370.4, z+12.4), P(222, 370.4, z+12.4), 1.6, .6, 9)
    G.name('ladder'); ladder(200, 365.6, 358.4, z+.8, Z_HALL+11, 6.8); ladder(214, 377, 373.4, z-58, z+7, 6.8)
    G.name('on the staging'); crate_at(188.4, 364.4, z+.7, 9.5, 8., 7.8, .1); q = [P(214.6+math.cos(t)*3.1, 363+math.sin(t)*2.7, z+1.3) for t in np.linspace(0, 2*math.pi, 17)]; [beam(u+(0, 0, k), v+(0, 0, k), 1.1, 1.1, PLASTER, tone=.4) for k in (0, 1.05) for u, v in zip(q, q[1:])]
def wheelbarrow(x, y, turn):                                                                                         # with a load of ore, its legs on the ground
    c = P(x, y, here(x, y)); ax = flat_ax(turn); q = lambda u, v, z: c+ax[0]*u+ax[1]*v+(0, 0, z)
    for sd in (-1, 1):
        beam(q(-13.6, sd*4.4, 8.6), q(9.8, sd*1.9, 3.7), 1.3, 1.4, tone=.7); beam(q(-3.6, sd*3.6, 6.4), q(-4.6, sd*4., 0), 1.2, 1.3, up=ax[1], tone=.45)
        for k in range(2): beam(q(-6.6-k*.9, sd*(3.5+k*1.2), 7.9+k*2.6), q(5.2+k*1.3, sd*(3.1+k*1.2), 6.4+k*2.6), .8, 2.5, up=(0, 0, 1), tone=.45+.3*k)
    for k in range(2): beam(q(5.6+k*1.3, -3.4-k*1.1, 6.6+k*2.6), q(5.6+k*1.3, 3.4+k*1.1, 6.6+k*2.6), .8, 2.5, up=(0, 0, 1), tone=.6-.2*k); beam(q(-7.-k*.9, -3.7-k*1.1, 8.1+k*2.6), q(-7.-k*.9, 3.7+k*1.1, 8.1+k*2.6), .8, 2.5, up=(0, 0, 1), tone=.4+.2*k)
    for v in (-2.4, 0, 2.4): beam(q(-6.4, v, 6.9), q(5.4, v, 5.4), 2.2, .8, tone=.3)
    lathe(q(10., 0, 3.7), [(0, -1.1), (1., -1.1), (1.1, -.5), (2.9, -.5), (2.9, -.75), (3.75, -.75), (3.75, .75), (2.9, .75), (2.9, .5), (1.1, .5), (1., 1.1), (0, 1.1)], WOOD, 22, ax[1], .3); lathe(q(10., 0, 3.7), [(3.7, -.85), (4., -.85), (4., .85), (3.7, .85)], IRON, 22, ax[1], .8)
    for _ in range(58): u, v = R.uniform(-5.8, 5.2), R.uniform(-3.5, 3.5); COAL.put(BARE[R.integers(0, len(BARE))], q(u, v, 9.2-u*.12+3.4*(1-(u/6.6)**2)*(1-(v/4.4)**2)+R.uniform(-.5, .4)), R.uniform(1.1, 2.1), .8, IRON)
def ropes():                                                                                                         # posts with two ropes where the ground falls away
    for way in ROPES:
        q = [(p[0], p[1], here(*p)) for p in way]
        for x, y, z in q: a = R.uniform(-.6, .6); beam(P(x-a, y, z-5), P(x+a, y, z+15), 1.9, 1.9, up=(0, 1, 0), tone=R.uniform(.4, .6)); [boxes(P(x+a*k, y, z+h), I3, (1.25, 1.25, .5), PLASTER, .2, .35) for h, k in ((13., .8), (7., .3))]
        for a, b in zip(q, q[1:]):
            for h, r in ((13., .62), (7., .52)): rope(P(a[0], a[1], a[2]+h), P(b[0], b[1], b[2]+h), 1.1+R.uniform(0, .8), r)
def stays():                                                                                                         # tall posts at the ends of the bridge, braced down to it as in the original
    x0, y0, x1, y1, _, z, _ = BRIDGES[0]
    for y in (y0-4.6, y1+4.6):
        for x, s in ((x0+5., 1), (x1-5., -1)): beam(P(x, y, z-7), P(x, y, z+23), 2.9, 2.9, up=(0, 1, 0), tone=.5); beam(P(x+s*.6, y, z+20.6), P(x+s*15, y, z-2.6), 1.7, 2., up=(0, 1, 0), tone=.38); boxes(P(x, y, z+23.4), I3, (1.9, 1.9, .55), IRON, .2, .7)

# ---- both ways out
def upper():                                                                                                         # to the next part of the mine: a lantern stands inside
    w = Way('upper'); [w.frame(v, 4.6 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -14, -29, -45, -60))]; w.lining([1.4, -14, -29, -45, -62])
    storm_lantern(w.q(13.8, -21, 0)); lamps.append((w.q(9.5, -17, 15), 2.4e4))
def things():
    for i, (c0, c1, a, b, zt, zb, n) in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); q = ((X(c0)+X(c1))/2+8, a, b, zt, zb); stone_steps(*q, n, (c1-c0+1)*8+.4); kerbs(*q, (c1-c0+1)*8+.4)
    G.name('headframe'); headframe(); G.name('bridge 1'); bridge(*BRIDGES[0]); G.name('stays'); stays(); G.name('brace'); brace(); G.name('staging'); staging(); G.name('ropes'); ropes()
    G.name('way out'); way_down(); [boxes(P(OUT_X+u, OUT_Y-2.4, -2.3), I3, (w, 3.1, 2.5), COBBLE, .45, t) for u, w, t in ((-9.9, 5., .4), (.6, 5.3, .65), (10.6, 4.5, .5))]; G.name('upper way'); upper()
    for x, y, power in FIRES: basket(x, y, power)
    G.name('landing'); z = here(112, 166); crate(111, 164.5, 12, 10, 9.5, .14); pickaxe(P(119.6, 168, z), P(118, 160.5, z+16)); bucket(201, 165)
    G.name('barrel'); on_barrel(168, 237, 2.2e4, 4, 8)
    G.name('crates'); crate(171, 292, 12.5, 11, 10, .1); crate(183.6, 294.4, 9, 8.6, 7.4, -.25); crate(170.6, 292.4, 9, 8, 6.6, -.12, 10.2); rope_coil(183.4, 294.6, 7.8)
    G.name('wheelbarrow'); wheelbarrow(298.6, 289, -math.pi/2+.1); shovel(P(306.4, 296, here(299, 290)), P(307.6, 290.4, here(299, 290)+17.4))
    G.name('lantern post'); post(296, 398, -1, 2.6e4, 41)
    G.name('resting place'); bench(179, 431, 18, .06); z = here(178, 445); crate(178, 445.4, 12, 9.5, 8.2, -.08); storm_lantern(P(175.4, 445, z+8.8)); lamps.append((P(181, 449, z+21), 1.7e4)); lathe(P(181.4, 446.4, z+8.8), [(0, 0), (1.1, 0), (1.25, 2.3), (1.05, 2.3), (.9, .5), (0, .5)], STEEL, 14, tone=.3); G.up = z; barrel(168.4, 456, False); G.up = 0.
    lamps.append((P(OUT_X, FRAME+16, -SLOPE_OUT*(FRAME+16-OUT_Y)+17), 1.6e4))                                       # the pale night at the end of the steps: must be the last lamp, see COLD
def pit(flat_): pass

# ---- where no rock may be
ROPES = [[(163, 355), (178, 356), (192.4, 355.4)], [(207.6, 355), (219.6, 351.6), (226., 346.4)], [(267.2, 346.6), (267.6, 358), (254, 368), (252.4, 380), (236., 385.4), (235.2, 400), (221, 411.6), (205, 412)]]
FIRES = [(104, 138, -4.4e4), (168, 137, -4.4e4)]
SOLID = [(x-5.5, y-5.5, x+5.5, y+5.5) for x, y, _ in FIRES]+[(x-1.5, y-1.5, x+1.5, y+1.5) for w in ROPES for x, y in w]+[(103, 157, 122, 172), (196, 160, 206, 170), (162, 231, 174, 243), (160, 286, 189, 302), (291, 274, 309, 303), (227, 269, 237, 288), (291, 269, 301, 279), (292, 394, 300, 402), (168, 426, 190, 452), (162, 449, 175, 463), (178, 358.5, 226, 384)]
TRACK = np.array([(-900., -900.)])
def blocked(x, y, z): return in_mouths(x, y, z) | in_way_down(x, y, z)
def door_stones(FAMS): low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; w = Way('upper'); w.cover(FAMS, low, 60); cover_way_down(low); mixed(w, FAMS, low)
def mixed(w, FAMS, low):                                                                                             # more stones over the doorway, so that they do not lie in rows; and the wall behind the ladder
    for _ in range(95): v = R.uniform(-40, -1); BIG.put(FAMS[R.integers(0, 2)][1][R.integers(0, 14)] if R.random() < .4 else low[R.integers(0, 30)], w.q(R.uniform(-44, 44), v, w.h+9-v*.82+R.uniform(-3, 4)), R.uniform(5.5, 11), .12)
    for x in np.arange(181, 226, 6.2):
        for z in np.arange(-34, 6, 7.): BIG.put(low[R.integers(0, 30)], P(x+R.uniform(-1.4, 1.4), 350.6+(6-z)*.05+R.uniform(-.8, .8), z), R.uniform(4.6, 6.2), .1)
EASY = {'headframe', 'brace', 'staging', 'ladder'}
MATES = [{a, b} for a, b in (('footing', 'rocks'), ('fire', 'fire baskets'), ('way out', 'rocks'), ('headframe', 'wheel'), ('headframe', 'winch'), ('wheel', 'load'), ('winch', 'load'), ('headframe', 'rocks'), ('brace', 'rocks'), ('staging', 'rocks'), ('staging', 'ladder'), ('ladder', 'rocks'), ('staging', 'on the staging'), ('bridge 1', 'stays'), ('bridge 1', 'trestles'), ('stays', 'rocks'), ('upper way', 'rocks'), ('props', 'rocks'), ('coal', 'ore'), ('coal', 'load'), ('footing', 'lantern post'), ('footing', 'headframe'), ('winch', 'wheel'), ('coal', 'wheelbarrow'), ('way out', 'floor'))]      # these belong together
MOVES = set()
CAST = [('terra_front', 79, 9, 0), ('locke_front', 82, 11, 0), ('locke_front', 83, 13, 0), ('terra_front', 83, 16, 0), ('locke_front', 82, 20, 0), ('terra_front', 86, 20, 0), ('locke_front', 88, 22, 0), ('terra_front', 86, 26, 0), ('locke_front', 83, 28, 0), ('locke_front', 87, 29, 0)]
SHAFT, COLD, CLEAR = (*P(318, 236, 330), 7.e4, *P(246, 356, -20), math.radians(9)), 1, .45      # the shaft goes on up to the open air: a pale beam falls through it
