"""What stands in the hall of trial (map 320): the door on top, steps cut into the stone, worn stepping stones along the ways through the maze, crystals on the rocks between them, lanterns, what the miners left behind and the way down.  mine_scene.py loads this."""
from mine_ways import *; from mine_place import *; from mine_ice import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

# ---- the door: boards with gaps between them and three rails, light falls through.  Part 1 is shut, part 2 stands open in the tunnel
W, TALL_, BACK = 23.4, 35.5, -7.                                              # width and height of the leaf, how far behind the front timbers it hangs
def leaf(turn, y):                                                            # turn 0: shut
    w = Way('door'); h = w.q(-W/2, y, 0); d = np.array((math.cos(turn), math.sin(turn), 0.)); n = np.array((d[1], -d[0], 0.)); ax = np.stack([d, n, (0, 0, 1.)]); q = lambda u, v, z: h+d*u+n*v+(0, 0, z); k = 7; b = W/k
    for i in range(k): boxes(q((i+.5)*b, 0, TALL_/2+1+TONES[i]*.8-.4), ax, (b/2-.34, .75, TALL_/2-.6), WOOD, .22, .25+.45*TONES[i])
    for z in (6.4, 18.4, 30.2): boxes(q(W/2, 1.45, z), ax, (W/2-.3, .75, 1.75), WOOD, .25, .72); [boxes(q((i+.5)*b, 2.3, z+s), ax, (.36, .2, .36), IRON, .08, .8) for i in range(k) for s in (-.8, .8)]
    beam(q(1.8, 1.4, 8.2), q(W-2., 1.4, 16.6), 2.2, 1.1, up=n, tone=.6); beam(q(1.8, 1.4, 20.2), q(W-2., 1.4, 28.4), 2.2, 1.1, up=n, tone=.55)
    for z in (6.4, 30.2): boxes(q(3.2, 2.45, z), ax, (3.4, .3, .85), IRON, .1, .7); lathe(q(-.1, .8, z-2), [(0, 0), (1.05, 0), (1.05, 4), (0, 4)], IRON, 10, tone=.7)
    boxes(q(W-2.6, 1.3, 19.6), ax, (1.3, .7, 2.9), IRON, .15, .6); e = [q(W-2.6+math.cos(t)*1.9, 2.9+.1*math.sin(t), 18.3+math.sin(t)*1.9) for t in np.linspace(0, 2*math.pi, 13)]; [beam(a, b_, .6, .6, STEEL, tone=.4) for a, b_ in zip(e, e[1:])]          # the lock and a ring to pull
TONES = (.35, .8, .1, .55, .9, .25, .65)
def doorway():
    w = Way('door'); [w.frame(v, 4.8 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -13, -27, -41, -55))]; w.lining([1.4, -13, -27, -41, -57]); boxes(w.q(0, -3.2, .1), w.ax, (12.6, 4.2, .9), COBBLE, .35, .6)
    storm_lantern(w.q(9.6, -31, 0)); lamps.append((w.q(4, -26, 17), 3.0e4))
    G.name('door'); G.part = 1; leaf(0., BACK); G.name('open door'); G.part = 2; leaf(math.radians(86), BACK); G.part = 0

# ---- the ways through the maze: big flat stones, worn by many feet
def path_stones():
    WIDE_ = [slab(q) for q in (.14, .17, .20) for _ in range(8)]; p = Pile(); done = []
    for c, r in sorted(SET):
        k = lane(c, r)[0]
        if not isinstance(k, int) or (c, r) in SHUT or r < 9: continue
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            if (c+dx, r+dy) not in SET or lane(c+dx, r+dy)[0] != k: continue
            x, y = X(c)+8+dx*8+R.uniform(-1.6, 1.6), Y(r)+8+dy*8+R.uniform(-1.4, 1.4); s = R.uniform(4.2, 5.6) if dx or dy else R.uniform(5.2, 6.8)
            if any(math.hypot(x-a, y-b) < (s+t)*.78 for a, b, t in done) or min(at('offunder', np.array([x]), np.array([y]))) < s*1.05: continue
            done.append((x, y, s)); t_, k_, s_ = WIDE_[R.integers(0, len(WIDE_))]; p.put((t_, k_, s_), P(x, y, here(x, y)+.75+R.uniform(-.12, .12)-s*.17), s, .03, PAVING); q = p.t[-1]; q[..., 2] = np.minimum(q[..., 2], here(x, y)+1.); p.s[-1][:, 0] = R.uniform(.3, .8)
    [G.add(t, k, s) for t, k, s in zip(p.t, p.k, p.s)]

# x, y, size, how many, leaning which way, how milky
CRYSTALS = [(280, 252, 30, 7, .1, .25, .2), (292, 262, 17, 4, .35, .2, .35), (176, 236, 21, 6, -.15, .2, .25), (218, 204, 15, 5, .2, .15, .35), (125, 262, 22, 6, .25, .25, .25), (336, 214, 27, 7, -.3, .25, .2), (369, 270, 21, 6, -.3, .3, .3), (240, 306, 14, 4, -.1, .2, .35)]
def things():
    for i, (c0, c1, a, b, zt, zb, n) in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); q = ((X(c0)+X(c1))/2+8, a, b, zt, zb); stone_steps(*q, n, 8.4); kerbs(*q, 8.4)
    G.name('way out'); way_down(); [boxes(P(OUT_X+u, OUT_Y-2.4, -2.3), I3, (w, 3.1, 2.5), COBBLE, .45, t) for u, w, t in ((-9.9, 5., .4), (.6, 5.3, .65), (10.6, 4.5, .5))]; G.name('doorway'); doorway()
    G.name('stepping stones'); path_stones()
    G.name('crystals')
    for x, y, size, n, lx, ly, m in CRYSTALS: cluster(x, y, float(at('surface', x, y)) if at('inrock', x, y) > 3 else here(x, y), size, n, (lx, ly), m)
    basket(198.5, 347, -4.2e4)
    G.name('barrel'); on_barrel(254, 153, 2.4e4, -4, 8)
    G.name('west bay'); z = here(119, 226); crate(118.4, 224, 12, 10, 9.4, .1); storm_lantern(P(118.4, 224, z+9.5)); lamps.append((P(123, 231, z+20), 2.0e4)); pickaxe(P(126.6, 218.6, z), P(125, 213.6, z+15)); rope_coil(117, 236.4)
    G.name('north bay'); crate(330, 146.6, 13, 11, 10, -.12); crate(330.6, 146.4, 9, 8, 6.8, .2, 10.2); bucket(327, 157.4); shovel(P(318, 144.6, here(318, 146)), P(316.8, 139.4, here(318, 146)+16.6))
    G.name('east bay'); bench(347, 262, 17, .05); bucket(359, 268)
    lamps.append((P(270, 236, 62), 1.5e4)); lamps.append((P(315, 227, 54), 1.5e4)); lamps.append((P(139, 271, 47), 1.1e4)); lamps.append((P(351, 283, 28), 8.e3))      # what the crystals give: must be the last lamps, see COLD
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(193, 341.5, 204, 352.5), (248, 147, 260, 159), (110, 214, 128, 242), (312, 139, 338, 161), (337, 257, 363, 272)]
TRACK = np.array([(-900., -900.)])
def blocked(x, y, z): return in_mouths(x, y, z) | in_way_down(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; w = Way('door'); w.cover(FAMS, low, 58); cover_way_down(low)
    for _ in range(95): v = R.uniform(-40, -1); BIG.put(FAMS[R.integers(0, 2)][1][R.integers(0, 14)] if R.random() < .4 else low[R.integers(0, 30)], w.q(R.uniform(-44, 44), v, w.h+9-v*.82+R.uniform(-3, 4)), R.uniform(5.5, 11), .12)      # so that they do not lie in rows
    for x, y, z, r in ((280, 296.5, 0, 5.3), (280.5, 305.5, 0, 5.6), (289, 311.5, 0, 5.8), (299, 312, 0, 5.4), (280, 300, 10, 5.2), (284, 309, 9.5, 5.2), (294.5, 312, 9, 4.6), (281, 304, 19, 4.4)): BIG.put(FAMS[2][1][R.integers(0, 14)], P(x, y, z-1.5), r, .1)      # a slim rock between two ways, the map leaves only one tile for it
EASY = {'crystals', 'stepping stones'}
MATES = [{a, b} for a, b in (('footing', 'rocks'), ('fire', 'fire baskets'), ('way out', 'rocks'), ('doorway', 'rocks'), ('door', 'doorway'), ('open door', 'doorway'), ('door', 'open door'), ('crystals', 'rocks'), ('crystals', 'footing'), ('stepping stones', 'rocks'), ('stepping stones', 'way out'))]      # these belong together
MOVES = {'door', 'open door'}
CAST = [('terra_front', 111, 9, 0), ('locke_front', 109, 11, 0), ('locke_front', 116, 10, 0), ('terra_front', 106, 13, 0), ('locke_front', 112, 14, 0), ('terra_front', 114, 13, 0), ('locke_front', 109, 16, 0), ('terra_front', 116, 17, 0), ('locke_front', 107, 20, 0), ('terra_front', 111, 21, 0), ('locke_front', 111, 24, 0)]
SHAFT, COLD, CLEAR, RIME = (*P(304, 214, 330), 7.e4, *P(278, 250, 30), math.radians(9)), 4, .45, 0      # a pale beam falls through a gap in the roof onto the crystals in the middle; no rime here
