"""What stands in the rail mine (map 323): the track with its turn plates, three timbered ways into the rock, the gate that the armour breaks down, fire baskets, the boards at the way in.  mine_scene.py loads this."""
from mine_kit import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
def glow(bright): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), .05), np.full(len(G.s[-1]), 1.)])                       # what was built last burns
log = lambda a, b, r, tone=.5: (lambda a, b: lathe(a, [(0, 0), (r, 0), (r*.9, np.linalg.norm(b-a)), (0, np.linalg.norm(b-a))], WOOD, 10, b-a, tone))(np.asarray(a, float), np.asarray(b, float))

# ---- ways into the rock
class Way:
    def __init__(s, m): s.m = m; _, _, _, s.w, s.h, s.deep = MOUTHS[m]; s.w /= 2; s.r = unit(s.q(1, 0, 0)-s.q(0, 0, 0))*(1, 1, 0); s.o = np.cross(s.r, (0, 0, 1)); s.ax = np.stack([s.r, -s.o, (0, 0, 1.)])
    def q(s, u, v, z): x, y = mouth_xy(s.m, 0, v); return P(*mouth_xy(s.m, u, v), z+(climb(y) if s.m != 'side' else Z_MID))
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
def tunnel():                                                                                                        # through the ridge between the two rooms: short, so nobody is out of sight for long
    w = Way('tunnel'); w.frame(0, 4.6, .6, True); w.frame(-11.5, 3.4, .45, False); w.frame(-23, 4., .5, True); w.lining([1.4, -11.5, -23.5]); w.lamp(-w.w+5.5, -6.2, w.h-4.6, 1.9e4, 2.6)
def side():                                                                                                          # the rails turn off into the rock here, towards the storerooms
    w = Way('side'); [w.frame(v, 4.4 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -14, -29, -45, -62))]; w.lining([1.4, -14, -29, -45, -64]); w.lamp(6, -24, w.h-5.5, 3.6e4); beam(w.q(-w.w-4, .4, w.h+1.8), w.q(-w.w-12.4, 2.8, w.h+1.5), 1.8, 1.9, tone=.5); w.lamp(-w.w-10.6, 2.4, w.h-7.4, 2.4e4, 5.6)
def north():                                                                                                         # behind the gate: cold light and frost from the cave with the frozen esper
    w = Way('north'); [w.frame(v, 4.8 if not v else 3.6, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -16, -33, -51, -70))]; w.lining([1.4, -16, -33, -51, -72])
    G.name('frost')
    for u, v, r, h in ((-19, -9, 6, .8), (-14, -20, 8, 1.), (15, -14, 7, .9), (20, -5, 4, .7), (3, -30, 12, .9), (-7, -44, 14, 1.2), (12, -47, 12, 1.2), (-20.5, -1, 2.6, .5), (0, -62, 20, 1.6), (18, -31, 7, .9)): pad(w.q(u, v, -.1), r, r*.62, h, .16)
    for u in np.r_[R.uniform(-24, -9, 7), R.uniform(10, 24, 6)]: l = R.uniform(1.6, 6.5); lathe(w.q(u, 2.3+R.uniform(-.4, .3), w.h-.3), [(.62, 0), (.40, -l*.45), (.05, -l)][::-1], SNOW, 7, tone=.8)       # icicles under the cap
def cold():                                                                                                          # must be the last lamps
    w = Way('north'); lamps.append((w.q(4, -34, 27), 1.7e4)); lamps.append((w.q(-6, -62, 20), 1.5e4)); return 2

# ---- the gate
def plank(x, z0, z1, w, y, tone, thick=1.5): boxes(P(x, y, (z0+z1)/2), I3, (w/2, thick/2, (z1-z0)/2), WOOD, .22, tone)
def shoulders():                                                                                                     # what the gate hangs between, and what is left when it is gone
    y, z = GATE_Y, Z_HALL
    for sd in (-1, 1):
        for x, h, t in ((328+sd*27.4, 50, 5.4), (328+sd*37.6, 43, 4.2)): beam(P(x, y, z-2), P(x-sd*.6, y, z+h), t, t, up=(0, 1, 0), tone=R.uniform(.45, .6)); boxes(P(x, y, z+.4), I3, (t*.75, t*.75, 1.5), COBBLE, .4)
        for h in (15, 34): beam(P(328+sd*24.2, y+3.6, z+h), P(328+sd*41, y+3.4, z+h+R.uniform(-.7, .7)), 1.9, 3., tone=.5); [boxes(P(328+sd*u, y+4.8, z+h+.1), I3, (.6, .35, .6), IRON, .1, .8) for u in (27.4, 37.6)]
        beam(P(328+sd*29.5, y+3.1, z+17), P(328+sd*36.4, y+3.1, z+32), 1.6, 2., tone=.38); [lathe(P(328+sd*27.2, y, z+h), [(2.9, 0), (3.6, .1), (3.6, 1.7), (2.9, 1.8)], IRON, 14, tone=.7) for h in (9.6, 30.4, 47.4)]
def gate():
    y, z = GATE_Y, Z_HALL; G.name('gate'); G.part = 1
    for k in range(3):                                                                                               # three leaves of rough boards, light falls through the gaps
        x = 312.4+k*15.6
        for sd in (-1, 1): h = 42+R.uniform(-1, 1.4); beam(P(x+sd*6.4, y, z+.3), P(x+sd*6.4, y, z+h), 2.3, 2.6, up=(0, 1, 0), tone=R.uniform(.5, .7)); lathe(P(x+sd*6.4, y, z+h-.2), [(1.25, 0), (.1, 2.2)], WOOD, 4, tone=.6)
        for i in range(3): plank(x-3.45+i*3.45, z+1.2+R.uniform(0, .8), z+37.5+R.uniform(-2.4, 1.8), 2.95, y-.5, R.uniform(.2, .55))
    for h in (11.5, 29.5):                                                                                           # two strong bars across everything, held by iron
        beam(P(304.9, y+2.3, z+h), P(351.1, y+2.3, z+h+.3), 2., 3.7, tone=.66)
        for k in range(3):
            for sd in (-1, 1): x = 312.4+k*15.6+sd*6.4; boxes(P(x, y+3.5, z+h), I3, (1.2, .3, 2.3), IRON, .1, .6); [boxes(P(x, y+3.9, z+h+q), I3, (.42, .25, .42), STEEL, .1, .4) for q in (-1.3, 1.3)]
    for k in range(3): x = 312.4+k*15.6; beam(P(x-4.6, y+1.6, z+13.8), P(x+4.6, y+1.6, z+27.4), 1.3, 2.1, tone=.42)
    for j in range(15): t = (j+.5)/15; boxes(P(320.2+15.6*t-0, y+4.4, z+22.4-math.sin(math.pi*t)*3.2), I3, (.62, .26, .42) if j % 2 else (.62, .42, .26), IRON, .1, .9)     # a chain with a lock
    boxes(P(328, y+4.8, z+17.3), I3, (1.7, .8, 1.9), BRASS, .25, .5); [beam(P(328+sd*1.1, y+4.8, z+19), P(328+sd*1.1, y+4.8, z+21), .5, .5, STEEL) for sd in (-1, 1)]
    G.name('broken gate'); G.part = 2                                                                                # what the armour leaves: splintered stumps, boards on the floor
    for x, h, lean in ((306., 13, -1.4), (308.6, 7, -.6), (350.2, 16, 1.2), (347.8, 6, .5)): beam(P(x, y, z-.5), P(x+lean, y, z+h), 2.3, 2.6, up=(0, 1, 0), tone=.6); lathe(P(x+lean, y, z+h-.6), [(1.2, 0), (.65, 2.2), (.05, 4.6)], WOOD, 5, tone=.85)
    for a, b, w, t in (((306, 181.5), (322, 187), 3., .4), ((331, 184), (349, 181), 3., .55), ((309, 162), (325, 158.4), 3.1, .35), ((335, 163), (351, 165.6), 2.9, .6), ((318, 193), (327, 201), 2.8, .45), ((338, 195), (352, 191), 3.6, .65)): beam(P(*a, z+.55), P(*b, z+.6), w, .9, tone=t)
    for _ in range(46): u, v = 328+R.normal(0, 14), y+R.normal(8, 12); l, t = R.uniform(1., 3.4), R.uniform(0, 3.1); beam(P(u, v, z+.5), P(u+math.cos(t)*l, v+math.sin(t)*l, z+.55), .55, .5, tone=R.uniform(.5, 1.))
    G.part = 0

# ---- fire, tools, stores
def basket(x, y, power, h=14.):                                                                                      # an iron fire basket on three legs, as high as a hip
    c = P(x, y, here(x, y)); G.name('fire baskets')
    for k in range(3): t = k*2.094+.5; a = np.array((math.cos(t), math.sin(t), 0)); beam(c+a*5.4, c+a*2.2+(0, 0, h-1), 1., 1., IRON, tone=.5); beam(c+a*2.2+(0, 0, h-1), c+a*4.+(0, 0, h+4.6), .9, .9, IRON, tone=.5); boxes(c+a*5.4+(0, 0, .3), I3, (.9, .9, .35), IRON, .1, .6)
    for z, r in ((h*.42, 3.95), (h-1.2, 2.6), (h+1.6, 3.5), (h+4.4, 4.3)): lathe(c, [(r-.35, z), (r+.35, z), (r+.35, z+.75), (r-.35, z+.75), (r-.35, z)], IRON, 20, tone=.6)
    lathe(c, [(0, h-1.4), (2.6, h-1.4), (2.6, h-.8), (0, h-.8)], IRON, 14, tone=.3)
    for k in range(12): t = k*math.pi/6; a = np.array((math.cos(t), math.sin(t), 0)); beam(c+a*2.5+(0, 0, h-1), c+a*4.2+(0, 0, h+4.8), .5, .42, IRON, tone=.7)
    G.name('fire'); boxes(np.array([c+(math.cos(t)*r, math.sin(t)*r, h+R.uniform(-.3, 1.7)) for t, r in zip(R.uniform(0, 6.3, 46), R.uniform(0, 2.7, 46))]), I3, (.7, .65, .55), GLASS, .2); glow(.25)
    for a, b in (((-3.4, .6, 1.4), (3., -.8, 3.6)), ((2.9, 1.7, 1.2), (-1.8, -1.9, 4.2)), ((-1.2, -2.8, 1.6), (1., 2.7, 3.4))): log(c+np.array(a)+(0, 0, h), c+np.array(b)+(0, 0, h), .85, .05)
    for u, v, l, r in ((0, .2, 13., 2.1), (-1.9, -.5, 9.4, 1.6), (1.9, -.3, 10.4, 1.7), (.9, 1.3, 8., 1.5), (-1., 1.4, 7., 1.4), (.2, -2., 7.2, 1.5), (-2.9, .6, 5.4, 1.1), (3., .9, 6., 1.1)): lathe(c+(u, v, h+.8), [(.1, 0), (r*.8, l*.12), (r, l*.28), (r*.72, l*.52), (r*.34, l*.78), (.04, l)], GLASS, 9, squash=.8); glow(1.)
    lamps.append((c+(0, 1.5 if False else 0, h+10.5), power))
def plate(x, y):                                                                                                     # a turn plate: the tub is pushed onto it and swung round by hand
    c = P(x, y, here(x, y)); lathe(c, [(PLATE_R+.6, -1.), (PLATE_R+.6, .42), (PLATE_R, .5), (PLATE_R, .2), (PLATE_R-.5, .2)], IRON, 36, tone=.35); lathe(c, [(PLATE_R-.5, .1), (PLATE_R-.5, .55), (0, .62)], IRON, 36, tone=.75)
    for a in (0, math.pi/2): ax = flat_ax(a); [boxes(c+ax[1]*sd*o+(0, 0, .78), ax, (PLATE_R-1.1 if o < 4 else PLATE_R-2.1, .26, .2), STEEL, .08, .3) for o in (3.7, 5.3) for sd in (-1, 1)]
    lathe(c, [(1.5, .6), (1.5, 1.), (0, 1.05)], STEEL, 14, tone=.4); [boxes(c+(math.cos(t)*7.4, math.sin(t)*7.4, .72), I3, (.4, .4, .16), STEEL, .08, .5) for t in np.arange(8)*math.pi/4+.39]
def boardwalk():                                                                                                     # from the last sleeper out into the snow
    y = 578.
    for x in (228., 244., 268., 284.): beam(P(x, 576, -3.2), P(x, 704, -4), 3., 3.4, tone=.25)
    while y < 700:
        b = R.uniform(3.6, 5.1); e = 223.5+R.uniform(-2.4, .8); stop = 288.5+R.uniform(-.8, 2.4)
        while e < stop-1:
            f = e+R.uniform(24, 44); f = stop if f > stop-9 else f; a = R.uniform(-.012, .012); boxes(P((e+f)/2, y+b/2+R.uniform(-.1, .1), -.72+R.uniform(-.12, .1)), flat_ax(a), ((f-e)/2-.18, b/2-.17, .7), WOOD, .22, R.uniform(.45, .95)); [boxes(P(u, y+b/2, .02), I3, (.28, .28, .1), IRON, .05, .8) for u in (228., 244., 268., 284.) if e+1 < u < f-1]; e = f
        y += b
    for x0, x1 in ((240.5, 254.4), (273.6, 287.5)): [boxes(P(x+R.uniform(-.15, .15), 569.5+R.uniform(-.5, .5), .1), I3, (1.62, 7.4+R.uniform(-.6, .3), .55), WOOD, .2, R.uniform(.5, .9)) for x in np.arange(x0+1.7, x1, 3.45)]       # planks beside the end of the track
    beam(P(256.6, 576.2, .15), P(271.4, 576.2, .15), 1.9, 1.5, tone=.7); beam(P(256.6, 225.2, here(264, 225)+.15), P(271.4, 225.2, here(264, 225)+.15), 1.9, 1.5, tone=.7)
def bank(u, y): t = np.clip((u-36)/60, 0, 1); return 3+t*t*(3-2*t)*(34+8*(fbm(u*.05, y*.03, 21)-.5))+5*(fbm(u*.03, y*.05, 22)-.5)*np.clip((u-30)/30, 0, 1)                      # how the ground lies outside, at that distance from the middle of the way
def way_in():                                                                                                        # the last timber before the open air, and the snow that the wind drives in
    x0, w, h, y0 = 256., 34.5, 50., 682.
    for sd in (-1, 1):                                                                                               # boards hold the rock back on both sides of the way
        beam(P(x0+sd*(w+1.6), y0, -9), P(x0+sd*(w+.6), y0, h), 4.8, 4.8, up=(0, 1, 0), tone=.55); beam(P(x0+sd*w, y0, h-11), P(x0+sd*(w-9), y0, h-.4), 2.2, 2.5, up=(0, 1, 0), tone=.42)
        for y, z in ((656, 31), (630, 24)): beam(P(x0+sd*(w+1.6), y, -3), P(x0+sd*(w+1), y, z), 3.4, 3.4, up=(0, 1, 0), tone=.45)
        for k, z in enumerate(np.arange(2., 28, 5.)): beam(P(x0+sd*(w+4.6), 688, z), P(x0+sd*(w+4.4), (626 if k < 4 else 652)+R.uniform(-3, 3), z+R.uniform(-.4, .4)), 1.1, 4.6, tone=R.uniform(.2, .6))
        for a, b in ((-1, -1), (1, 1)): boxes(P(x0+sd*(w+.8)+a, y0+2.9, h+2+b), I3, (.45, .3, .45), IRON, .1, .8)
    beam(P(x0-w-7, y0, h+2), P(x0+w+7, y0, h+2.3), 5.2, 4.8, tone=.62); [pad(P(x0+u, y0, h+4.2), r, 2.5, q, .2) for u, r, q in ((-31, 9, 1.5), (-14, 7, 1.), (3, 12, 1.7), (27, 13, 1.8))]
    G.name('snow'); x, y = np.meshgrid(np.linspace(x0-280, x0+280, 281), np.linspace(622, 904, 142)); u = np.abs(x-x0)
    edge = 652-26*np.clip((u-8)/28, 0, 1)**1.5+22*(fbm(x*.045, y*.045, 7)-.5); lie = np.clip((y-edge)/40, 0, 1)
    z = -1.7+lie**.75*3.4+np.clip((y-edge)/110, 0, 1)*4+np.clip((u-15)/24, 0, 1)**1.6*np.clip((y-edge)/26, 0, 1)*7+1.5*(fbm(x*.07, y*.07, 8)-.5)*lie; k = (u < np.where(y > 664, 52, 42))[:-1, :-1] 
    sheet(np.stack([x-OX, OY-y, z], 2)[::-1], SNOW, k[::-1])
    q = [at('surface', x+a, np.minimum(y, 744)+b) for a in (-9, 0, 9) for b in (-9, 0, 9)]; far = np.clip((u-54)/14, 0, 1)*np.clip((y-672)/14, 0, 1)      # away from the way no stone may poke through
    top = np.mean(q, axis=0)+1.5+5*(fbm(x*.05, y*.05, 9)-.4); top += far*np.maximum(np.max(q, axis=0)+1-top, 0); t = np.clip((y-744)/46, 0, 1); t = t*t*(3-2*t)                       # one blanket over the rock, open where it is steep and further in
    w = np.where(u < 42, z, top*(1-t)+np.maximum(bank(u, y), z)*t); steep = np.hypot(*np.gradient(w))[:-1, :-1]/2; n = fbm(x*.035, y*.035, 11)[:-1, :-1]
    rim = 45+13*np.clip(fbm(y*.05, x*0+np.sign(x-x0)*7, 12)-.25, 0, 1)[:-1, :-1]; k = (y[:-1, :-1] >= 748) & (u[:-1, :-1] > 40) | (u[:-1, :-1] > rim) & ((steep < 1.05) | (far[:-1, :-1] > .5)) & (n+(y[:-1, :-1]-672)/62 > .5); sheet(np.stack([x-OX, OY-y, w], 2)[::-1], SNOW, k[::-1])
    for x, y, r, k in ((227, 607, 4.6, .8), (285, 612, 4.2, .8), (223.5, 590, 2.2, .5), (288.5, 597, 2., .5), (287, 583, 1.4, .4)): pad(P(x, y, -.1), r, r*.6, k, .14)
def ladder(x, y0, y1, z0, z1, w=6.4):
    for sd in (-1, 1): beam(P(x+sd*w/2, y0, z0), P(x+sd*w/2, y1, z1), 1.2, 1.4, up=(0, 1, 0), tone=.55)
    n = round((z1-z0)/4.4)
    for i in range(n): t = (i+.6)/n; beam(P(x-w/2-.5, y0+(y1-y0)*t+.3, z0+(z1-z0)*t), P(x+w/2+.5, y0+(y1-y0)*t+.3, z0+(z1-z0)*t+R.uniform(-.2, .2)), 1., 1., tone=R.uniform(.5, .8))
def bench(x, y, w, turn): c = P(x, y, here(x, y)); ax = flat_ax(turn); [boxes(c+ax[1]*q+(0, 0, 6.2), ax, (w/2, 1.45, .55), WOOD, .2, R.uniform(.5, .8)) for q in (-1.6, 1.6)]; [boxes(c+ax[0]*sd*(w/2-2.4)+(0, 0, 2.8), ax, (1.5, 2.6, 2.9), WOOD, .3, .35) for sd in (-1, 1)]
def things():
    for q in ('tunnel', 'side', 'north'): G.name(q); {'tunnel': tunnel, 'side': side, 'north': north}[q]()
    G.name('shoulders'); shoulders(); gate()
    for i, q in enumerate(SETS):
        G.name('timber %d' % (i+1)); timber_set(*q); x, y, w, h = q; z = here(x, y)
        for u, power in ((-16.5, 4.0e4),) if i == 0 else ((-16.5, 1.7e4), (16.5, 1.7e4)) if i == 2 else (): hang(P(x+u, y+.2, z+h-9.6), power, 5.6)
    G.name('rails'); [track(q, k == 'to the tub') for k, q in RAILS.items()]; G.name('plates'); [plate(*q) for q in PLATES]; G.name('tub'); tub(*TUB, math.pi/2)
    G.name('boards'); boardwalk(); G.name('way in'); way_in()
    for x, y, power in FIRES: basket(x, y, power)
    G.name('tools'); z = here(240, 292); pickaxe(P(241, 296.5, z), P(236.8, 288.5, z+16)); shovel(P(246, 291.5, z), P(245, 285.8, z+17)); coal_heap(249, 296, 6., 46); bucket(241, 301)
    G.name('sleepers'); z = here(319, 391)
    for k, (y, h, l) in enumerate(((386.2, 0, 11.6), (389.4, 0, 11.8), (392.6, 0, 11.4), (387.8, 2.25, 11.5), (391.1, 2.25, 11.7))): boxes(P(319.4+R.uniform(-.6, .6), y, z+1.1+h), flat_ax(R.uniform(-.03, .03)), (l, 1.5, 1.05), WOOD, .25, R.uniform(.2, .65))
    G.name('stores'); crate(262.5, 189, 12, 11, 10, .1); crate(261, 200.5, 9, 9, 8, -.25); crate(262, 188.6, 8.5, 7.5, 6.5, -.3, 10.1); rope_coil(262, 188.4, 16.7); G.up = here(377, 196); barrel(376.5, 192, False); barrel(377.8, 204, False); G.up = 0.
    G.name('bench'); bench(158, 360, 17, .06); bucket(148.5, 362.5)
    assert cold() == COLD
def pit(flat_): pass

# ---- where no rock may be
FIRES = [(277.5, 169.5, -4.8e4), (378.5, 169.5, -4.8e4), (184.5, 353.5, -4.6e4), (318.5, 507.5, -4.2e4)]
SOLID = [(x-5.5, y-5.5, x+5.5, y+5.5) for x, y, _ in FIRES]+[(x+sd*(w/2+2.5)-3, y-3, x+sd*(w/2+2.5)+3, y+3) for x, y, w, h in SETS for sd in (-1, 1)]+[(TUB[0]-7.5, TUB[1]-13, TUB[0]+7.5, TUB[1]+13), (234, 284, 256, 304), (306, 383.5, 333, 395.5), (255, 182, 270, 206), (370, 185, 384, 211), (148, 354, 168, 366), (303, 167, 353, 176), (221, 576, 291, 900)]
SOLID += [(328+sd*u-3, GATE_Y-3, 328+sd*u+3, GATE_Y+3) for u in (27.4, 37.6) for sd in (-1, 1)]+[(256+sd*36-3, y-3, 256+sd*36+3, y+3) for y in (682, 656) for sd in (-1, 1)]
TRACK = np.vstack([curve(q) for q in RAILS.values()]+[np.array([(x+math.cos(t)*4, y+math.sin(t)*4) for x, y in PLATES for t in np.arange(8)*math.pi/4])])
def blocked(x, y, z):
    b = np.zeros(len(x), bool); f = np.array([climb(v) for v in y])
    for m, (_, _, _, w, h, deep) in MOUTHS.items(): u, v = mouth_uv(m, x, y); g = Z_MID if m == 'side' else f; b |= (np.abs(u) < w/2+5.6) & (v < 5) & (v > -deep-(5 if m == 'tunnel' else 0)) & (z > g-.8) & (z < g+h+6)
    return b | (np.abs(x-256) < 39) & (y > 580) & (z > -7) & (z < 56) | (y > 753) & (z > 48)      # the last: south of the rock nothing hangs above the snow
def door_stones(FAMS):                                                                                               # rock over the timber of every way in and behind it, in one piece
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]
    def lay(w, us, vs, z, r0, r1, fam):
        for u in np.arange(us[0], us[1], r0*1.05):
            for v in np.arange(vs[0], vs[1], r0*1.05): BIG.put(fam[R.integers(0, len(fam))], w.q(u+R.uniform(-1.6, 1.6), v+R.uniform(-1.4, 1.4), z+R.uniform(0, 1.2)), R.uniform(r0, r1), .09)
    t = Way('tunnel'); lay(t, (-t.w-12, t.w+13), (-t.deep-1, 3), t.h+6.3, 5.4, 7.6, low); lay(t, (-t.w-14, -t.w*.35), (-9, 1), t.h+11, 5, 7, low); lay(t, (t.w*.5, t.w+14), (-9, 1), t.h+11, 5, 7, low)
    for sd in (-1, 1):                                                                                               # outside, south of what mine_scene.py fills with rock: a bank on both sides under the snow, broken rock along the way
        for y in np.arange(672, 905, 8.):
            for u in np.arange(47., 150, 9.):
                edge = u < 52 and y > 690
                if R.random() < (.95 if edge else 0): r = R.uniform(5.5, 9.5); z = max(float(at('surface', 256+sd*u, y)), 12)+(2 if edge else 7) if y < 745 else float(bank(u, y))+(5 if edge else 4); BIG.put(low[R.integers(0, 30)], P(256+sd*(u+R.uniform(-2, 3)), y+R.uniform(-3, 3), z-r*R.uniform(.35, .8)), r, .2)
    for m, deep in (('side', 64), ('north', 72)):
        w = Way(m); tall = [q for f in FAMS[:2] for q in f[1]]
        for k, (z, back) in enumerate(((6.3, 3), (13, -3), (21, -10), (29, -18))): lay(w, (-w.w-14-k*3, w.w+15+k*3), (-deep, back), w.h+z, 7, 9.5, low if k < 2 else tall)
MATES = ({'coal', 'tub'}, {'rails', 'tub'}, {'rails', 'side'}, {'rails', 'boards'}, {'footing', 'rocks'}, {'fire', 'fire baskets'}, {'gate', 'broken gate'}, {'gate', 'shoulders'}, {'broken gate', 'shoulders'}, {'snow', 'boards'}, {'snow', 'way in'}, {'boards', 'way in'}, {'frost', 'north'}, {'coal', 'tools'}, {'plates', 'rails'}, {'rocks', 'tunnel'})      # these belong together
MOVES = {'gate'}                                                             # it is gone when somebody walks there
CAST = [('armor_up', 16, 36, 0), ('armor_up', 16, 31, 0), ('armor_up', 16, 25, 0), ('terra_up', 17, 22, 0), ('locke_front', 11, 26, 0), ('terra_front', 20, 23, 0), ('armor_up', 16, 18, 0), ('armor_up', 20, 13, 0), ('armor_up', 18, 11, 0), ('terra_front', 12, 24, 0)]
SHAFT, COLD, CLEAR = (*P(232, 980, 300), 1.0e6, *P(257, 716, 0), math.radians(37)), 2, .78        # the pale night that falls in: from, how bright, to, how wide; and how many of the last lamps are cold; how much of the haze in the shaft is left out
