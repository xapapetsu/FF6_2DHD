"""Builds one of the seven cellar rooms of Figaro Castle, behind the engine room; HOUSE in the environment says which.  blender -b --factory-startup --python cellar_scene.py -- <work folder>   See house_build.sh
Uses the same kit and the same plan as the rooms above (figaro_scene.py, figaro_plan.py).  X and Y are map units of the original map."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from figaro_scene import *; import figaro_plan as plan
reseed(900+plan.H['n']); F = plan.FLIGHT

# ---- the doors down here are older than the castle above: blue steel with the winding pattern of the first kings
def key_leaf(hx, y, z, w, h, side_, part):
    G.part = part; f = Face(*((P(hx, y, z), P(hx+w, y, z)) if side_ > 0 else (P(hx-w, y, z), P(hx, y, z)))); f.box(.06, w-.06, .4, h, -.9, .9, GATE, .25, .30); n = 3; s = (h-2.2)/n; a, b = 1.25, w-1.25
    for w0, w1 in ((.85, 1.55), (-1.55, -.85)):
        for i in range(n):                                                                                           # a path that winds into the middle of each field, every second one the other way round
            v0, v1 = 1.3+i*s+.55, 1.3+(i+1)*s-.55; m = (side_ > 0) != (i % 2 == 1); q = [(a+(b-a)*(t if m else 1-t), v0+(v1-v0)*r) for t, r in ((0, 0), (0, 1), (1, 1), (1, .24), (.36, .24), (.36, .68), (.68, .68))]
            [f.box(min(c[0], d[0])-.42, max(c[0], d[0])+.42, min(c[1], d[1])-.42, max(c[1], d[1])+.42, w0, w1, BRASS, .1, .62+.1*(k % 2)) for k, (c, d) in enumerate(zip(q, q[1:]))]
    for v0, v1 in ((.4, 1.4), (h-1., h)): f.box(.06, w-.06, v0, v1, -1.6, 1.6, GATE, .3, .8)
    u = w-1.1 if side_ > 0 else 1.1; [lathe(f.p(u, h*.47, s_*1.5), [(0, 0), (.9, 0), (.8, .6), (0, .9)], BRASS, 10, f.n*s_, .95) for s_ in (-1, 1)]; G.part = 0
def keydoor(k, y, L=26., glow_=1.1e4, h=34.):
    x, yt, z, w, n = plan.H['doors'][k]; f = north(x-w, x+w, y, z); G.name('doors'); doorway_(f, -.4, f.len+.4, h+.6); key_leaf(x-w, yt-4.8, z, w-.04, h, 1, plan.LEFT); key_leaf(x+w, yt-4.8, z, w-.04, h, -1, plan.RIGHT); passage(x-w, x+w, y, z, h, L, glow_)

# ---- small things
def pipebay(x0, x1, y, z=0., h=TOP-14):                                                                                  # a recess full of pipes: what the engines need comes down here from above
    m = x1-x0; G.name('pipes'); q = lambda u, v, d: P(x0+u, y+d, z+v); tube([q(4.6, 0, 4.2), q(4.6, h*.5, 4.2), q(4.6, h, 4.2)], 2.5, BRASS, .55, rings=(.12, .5, .88)); [lathe(q(4.6, v, 4.2), [(2.5, 0), (3.7, .1), (3.7, 1.5), (2.5, 1.6)], STEEL, 14, tone=.7) for v in (1, h*.34, h*.68)]
    tube([q(11.4, 0, 3.6), q(11.4, 22, 3.6), q(11.4, 31, 3.8), q(m-4.5, 35, 3.8), q(m-4.5, 46, 3.6), q(m-4.5, h, 3.6)], 1.7, BRASS, .7, rings=(.1, .9)); tube([q(0, 17, 2.4), q(m*.5, 17, 2.4), q(m, 17, 2.4)], 1.1, IRON, .6); tube([q(0, 50, 2.2), q(m*.5, 50, 2.2), q(m, 50, 2.2)], 1.3, BRASS, .45)
    v = q(11.4, 12, 5.); beam(v, v+(0, -2.6, 0), .9, .9, BRASS); an = np.arange(16)*2*math.pi/16; c = v+(0, -2.8, 0); [beam(c+(math.cos(t)*2.9, 0, math.sin(t)*2.9), c+(math.cos(t+math.pi/8)*2.9, 0, math.sin(t+math.pi/8)*2.9), .8, .8, RED, tone=.7) for t in an]; [beam(c, c+(math.cos(t)*2.8, 0, math.sin(t)*2.8), .5, .5, RED, (0, 1, 0), tone=.7) for t in an[::4]]
def coffer(x, y, z): strongbox(x, y, z, None, 0)                                                                      # one of the king's boxes: open, and nothing left in it
def coins(x, y, z, n, r=5.):                                                                                             # what somebody dropped
    G.name('floor')
    for _ in range(n): a, d = R.random()*6.3, r*R.random()**.6; lathe(P(x+math.cos(a)*d, y+math.sin(a)*d*.7, z+.04), [(.62, 0), (.62, .2), (0, .22)], BRASS, 9, (R.uniform(-.12, .12), R.uniform(-.12, .12), 1), R.uniform(.75, 1.))
def hatch(x, y, z, s=7.4):                                                                                            # an iron lid in the floor
    G.name('floor'); boxes(P(x, y, z+.1), I3, (s, s, .45), IRON, .1, .35); [boxes(P(x+a*(s-.5), y+b*(s-.5), z+.2), I3, (.6 if a else s, .6 if b else s, .6), IRON, .15, .7) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    [beam(P(x-e*(s-1.2), y-(s-1.2), z+.42), P(x+e*(s-1.2), y+(s-1.2), z+.42), 1., .5, IRON, tone=.65) for e in (-1, 1)]; [lathe(P(x+a*(s-1.5), y+b*(s-1.5), z+.5), [(.75, 0), (.6, .35), (0, .5)], STEEL, 7, tone=.8) for a in (-1, 1) for b in (-1, 1)]
def heap_of(x, y, z, r, h, hole=0.):                                                                                     # sand that came in; hole: with a burrow in the middle of it
    n, m = 9, 30; a, t = np.meshgrid(np.linspace(0, 2*math.pi, m+1), np.linspace(0, 1, n)); w = 1+.14*np.sin(a*3+x)+.08*np.sin(a*5+y); rr = (hole*.55+(r-hole*.55)*t)*w; k = np.clip((t-.0)/.30, 0, 1); v = h*np.where(t < .30, k**.7, ((1-t)/.70)**1.3)*(1+.16*np.sin(a*4+y)) if hole else h*(1-t)**1.25*(1+.10*np.sin(a*3+y))
    q = np.stack([x-OX+np.cos(a)*rr, OY-y+np.sin(a)*rr*.86, z+np.where(t > .97, -.4, v)], 2); sheet(q, PLASTER, tone=.3)
    if hole: lathe(P(x, y, z+.25), [(hole*.62, 0), (0, .02)], IRON, 18, tone=0.); [boxes(P(x+math.cos(b)*r*.86, y+math.sin(b)*r*.76, z+1.), np.linalg.qr(R.normal(size=(3, 3)))[0], (R.uniform(1., 2.2), R.uniform(.9, 1.6), R.uniform(.5, .9)), SLAB, .3, R.uniform(.3, .7)) for b in R.uniform(0, 6.3, 5)]

# ---- the long hall: two galleries, and the deep way between them to the door of the engines
def gallery():
    D = plan.DEEP; G.name('walls'); walls([(78, 188), (95, 188), (95, 170), (141, 170), (141, 125), (164, 125), (164, 170), (204, 170), (204, 125), (291, 125)], 0, H, {2: [hole(0, 95)]}); flank((78, 226), (78, 188), -F, H+F); flank((291, 125), (291, 146), -F, H+F); walls([(168, 170), (200, 170)], -D, D, {0: [hole(1, 168)]}, crown_=False, corner=False)
    ground([(79, 182, 96, 205), (95, 164, 142, 205), (136, 205, 166, 227), (141, 119, 166, 337)], 0, [(76, 136)], side=[(136, 204, 228)]); ground([(202, 119, 226, 354), (226, 288, 277, 354)], 0); G.name('floor'); flags(226, 119, 232.6, 147, 0); G.name('kerbs'); kerb([(226, 147), (233, 147)], 0); kerb([(226, 264), (226, 149)], 0)
    G.name('under'); [(blocks_(f, 0, D-3.2, thick=4.), band(f, D-3.2, D, -5, 1., PALE, 11)) for f in (Face(P(169, 338, -D), P(169, 170, -D)), Face(P(199, 170, -D), P(199, 355, -D)))]; [(blocks_(f, 0, D-3.2, thick=4.), band(f, D-3.2, D, -5, 1.2, PALE, 11), band(f, 0, 3.6, -1, 2., PALE, 14)) for f in (north(139, 169, 339, -D), north(199, 279, 356, -D))]
    G.name('floor'); flags(170, 164, 198, 354, -D, ((SLAB, .62), (WALL, .30), (CLAY, .08))); G.name('kerbs'); kerb([(169, 341), (169, 354)], -D); wayout(184, 354, -D); lamps.append((P(184, 366, 26-D), 1.0e4))
    G.name('newels'); [balustrade([P(x, 176.4, 0), P(x, 333.4, 0)]) for x in (165.6, 202.4)]; keydoor(0, 170); keydoor(1, 170)
    flight_down(136, -1, 216, 0, 78, 88); G.name('newels'); newel(139.4, 229.4, 0, 13)
    # down to the office, along the wall
    stairs(232, 258, 134.5, 0, -F, 19, under=-F-6, rail=False); G.name('floor'); flags(258, 125, 290, 145, -F); G.name('under'); blocks_(north(232, 291, 125, -F), 0, F, thick=3.); G.name('kerbs'); kerb([(257, 145), (266.5, 145)], -F); wayout(280, 145, -F, 11, 18); lamps.append((P(277, 142, 27-F), .8e4)); G.name('newels'); newel(229.4, 149.4, 0, 13)
    # and up to the engine room
    G.name('walls'); walls([(226, 266), (278, 266)], 0, H, {0: [hole_up(232, 1, 226)]}, corner=False); slim(227.4, 268.2, 0, H-10); flank((278, 266), (278, 350), 0, H); flight_up(232, 1, 266, 288, 0, 277)
    G.name('lights'); torch(north(164, 204, 170, 0), 20, 34, 3.6e4); G.name('wares'); cask(268.6, 296., 0); crate_at(254, 295.6, 0, 11, 10, 9.4, .05)
    finish_(plan, [('terra_front', 11, 14, 0), ('locke_front', 9, 11, 0), ('locke_up', 13, 13, 0), ('terra_front', 15, 20, 0), ('locke_front', 7, 11, 0)])

# ---- whoever wants to get at the treasure has to pass this desk
def office():
    G.name('walls'); walls([(847, 154), (889, 154), (889, 118), (913, 118)], 0, H, {0: [hole_up(888, -1, 847)]}); flank((847, 288), (847, 154), 0, H); flank((913, 118), (913, 288), 0, H); pipebay(889, 913, 118)
    ground([(848, 148, 890, 289), (889, 112, 912, 289)], 0, [(893.5, 914.5)]); wayout(904, 288); flight_up(888, -1, 154, 176, 0, 848)
    G.name('desk'); f = north(849, 895, 228.6, 0); drawers(f, .8, 22.6, 12.6, 11., 3); drawers(f, 23.4, 45.2, 12.6, 11., 3); G.name('ontop'); book(f.p(23, 14.1, 5.4), .06); ink(f.p(30, 13.8, 4.4)); oil_lamp(f.p(35.5, 13.8, 3.6), 2.2e4, .9, 5.)
    [boxes(f.p(7+R.uniform(-.4, .4), 14.4+k*1.5, 5.4), turned(R.uniform(-.3, .3)), (3.3, 2.5, .7), (RED, GREEN, BLUE, RED)[k], .2, .5) for k in range(4)]; [lathe(f.p(u, 13.8, w_), [(.95, 0), (.95, h_), (0, h_)], BRASS, 12, tone=.9) for u, w_, h_ in ((14, 5, 2.4), (16.2, 5.8, 1.5), (14.9, 7.2, .9))]
    G.name('chair'); armchair(872, 213.4, 0, 0); G.name('keys'); keys(Face(P(847.6, 212, 0), P(847.6, 190, 0)), 11, 31, 4); carpet([(852, 182, 886, 224)], 0, GREEN, .45)
    finish_(plan, [('terra_front', 55, 16, 0), ('locke_front', 53, 12, 0), ('locke_up', 54, 9, 0), ('terra_front', 56, 14, 0)])

# ---- the small hall with three doors, and below it, down a flight of steps each, the two rooms with the treasure
def vaults():
    V = plan.VAULT; G.name('walls'); walls([(1277, 154), (1326, 154), (1326, 122), (1378, 122), (1378, 154), (1427, 154)], 0, H, {0: [hole(1, 1277)], 2: [hole(0, 1326)], 4: [hole(2, 1378)]}); flank((1277, 207), (1277, 154), 0, H, full=.4); flank((1427, 154), (1427, 207), 0, H, full=.4); [keydoor(k, y) for k, y in ((0, 122), (1, 154), (2, 154))]
    ground([(1278, 148, 1426, 209), (1326, 116, 1378, 150)], 0, edge=False); under(1277, 1427, 209, 0, V)
    for s, x in ((-1, 1304), (1, 1400)):
        a, b = (x-27, x+28) if s < 0 else (x-28, x+27); steps(x-8, x+8, 208, 256, 0, -V, 8); ground([(a+1, 209, b-1, 337)], -V); G.name('walls'); flank((a, 335), (a, 209), -V, V+7, low=6, full=.06); flank((b, 209), (b, 335), -V, V+7, low=6, full=.06)
        G.name('newels'); [balustrade([P(x+e*10.2, 211, 0), P(x+e*10.2, 252, -V+2.6)], h=10., ends=(1, 0), s=2.) for e in (-1, 1)]
    for a, b in ((1279, 1291), (1317, 1387), (1413, 1425)): balustrade([P(a, 207.4, 0), P(b, 207.4, 0)], h=10., ends=(0, 0))
    for i, (x, y) in enumerate((c*16+8, 278.6) for c in (80, 82, 86, 88)): G.name('chest %d' % i); strongbox(x, y, -V, 2*i+1, 2*i+2)
    for i, x in enumerate((1288, 1320, 1384, 1416)): G.name('armour %d' % i); suit_of_armour(x, 167, 0)
    w = north(1326, 1378, 122, 0); G.name('lights'); torch(w, 7.4, 44, 2.6e4); torch(w, 44.6, 44, 2.6e4)
    G.name('wares'); m = lambda e, d: 1352+e*d                                                                         # what stands beside the steps, the same on both sides of the hall but for the arms
    for e in (-1, 1):
        crate_at(m(e, 65.8), 217, -V, 10.6, 11, 10.4, .03*e); crate_at(m(e, 66.), 217, 10.9-V, 9., 9.4, 8.6, -.1*e); crate_at(m(e, 65.8), 233, -V, 10.6, 12, 9.4, -.02*e); q = P(m(e, 65.6), 232.4, 9.9-V); storm_lantern(q); lamps.append((q+(-e*6., -14., 11.), 1.9e4))      # whoever goes down here needs a light, and leaves it on the box by the steps
    cask(1323, 217, -V); cask(1323, 230, -V); G.name('arms'); arms_barrel(1381, 217, -V); G.name('barrel'); arms_barrel(1381, 230.6, -V)
    finish_(plan, [('terra_front', 84, 10, 0), ('locke_front', 81, 14, 0), ('locke_up', 81, 18, 0), ('terra_front', 87, 17, 0), ('locke_front', 87, 11, 0)])

# ---- the way back up: spare parts for the engines lie at the foot of the stairs
def backstairs():
    G.name('walls'); walls([(702, 118), (721, 118), (721, 154), (771, 154)], 0, H, {2: [hole_up(728, 1, 721)]}); flank((702, 240), (702, 118), 0, H); flank((771, 154), (771, 239), 0, H); pipebay(702, 721, 118); ground([(703, 112, 722, 241), (721, 148, 770, 241)], 0, [(700, 722.5)]); wayout(712, 240); flight_up(728, 1, 154, 176, 0, 770)
    G.name('spare pipes'); [(tube([P(u, 187.-k % 2*1.6, .6), P(u+d/2, 182.6-k % 2, h_/2), P(u+d, 178.4, h_)], r, BRASS, t), lathe(P(u+d, 178.4, h_), [(r, -1.2), (r+.9, -1.1), (r+.9, .2), (r*.7, .2), (r*.7, -1.)], BRASS, 12, (d, 4.2, h_/2), .9), lathe(P(u, 187.-k % 2*1.6, .6), [(r, .2), (r+.9, .2), (r+.9, 1.4), (r, 1.5)], BRASS, 12, (d, 4.2, h_/2), .85)) for k, (u, d, h_, r, t) in enumerate(((735.4, .6, 23, 1.4, .6), (739.2, -.5, 27, 1.1, .45), (742.6, 1.6, 21, 1.7, .7), (746.6, .2, 25, 1.2, .5)))]      # leaning against the wall of the stairs
    G.name('box'); x, y = 759.4, 214.; [boxes(P(x+a*6.6, y+b*5.6, 4.1), I3, (.6 if a else 7.2, .6 if b else 6.2, 4.), WOOD, .25, .6+.2*a) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; boxes(P(x, y, .6), I3, (6.8, 5.8, .5), WOOD, .1, .3); [boxes(P(x+a*6.7, y+b*5.7, 4.3), I3, (.9, .9, 4.4), IRON, .2, .6) for a in (-1, 1) for b in (-1, 1)]
    G.name('fittings'); boxes(P(x, y, 4.), I3, (5.8, 4.8, 1.6), GOLD, .5, .5)                                                # straw, and polished brass in it
    for _ in range(90): a = P(x+R.uniform(-5, 5), y+R.uniform(-4, 4), 5.8+R.uniform(0, 1.1)); beam(a, a+(R.uniform(-2, 2), R.uniform(-1.4, 1.4), R.uniform(-.3, .8)), .3, .2, GOLD, tone=R.uniform(.4, .9))
    for u, v, r, n in ((-2.8, .6, 2.9, 10), (2.9, -1.3, 2.3, 8)): c = P(x+u, y+v, 7.2); lathe(c, [(r*.35, 0), (r, 0), (r, 1.1), (r*.35, 1.1)], BRASS, 20, tone=.9); boxes(c+np.array([(math.cos(t)*(r+.3), math.sin(t)*(r+.3), .55) for t in np.arange(n)*2*math.pi/n]), np.array([turned(t) for t in np.arange(n)*2*math.pi/n]), (.55, .42, .5), BRASS, .15, .85)
    lathe(P(x+.6, y+2.6, 7.), [(1.3, 0), (1.3, 3.4), (.7, 3.4), (.7, 0)], BRASS, 14, (.5, .2, .5), .8); G.name('wares'); crate_at(760.6, 231.4, 0, 12.6, 11, 10.4, .04)
    G.name('cog'); r = 8.; c = P(758.6, 189.6, r-.2); ax = (0, -1, .28); lathe(c, [(r*.66, 0), (r, 0), (r, 1.7), (r*.66, 1.7), (r*.66, 0)], IRON, 30, ax, .8); z_ = unit(np.array(ax)); e1 = np.array((1., 0, 0)); e2 = np.cross(z_, e1); t = np.arange(16)*2*math.pi/16; boxes(c+z_*.85+np.outer(np.cos(t)*(r+.5), e1)+np.outer(np.sin(t)*(r+.5), e2), np.array([np.stack([e1*math.cos(k)+e2*math.sin(k), -e1*math.sin(k)+e2*math.cos(k), z_]) for k in t]), (.95, .7, .8), IRON, .2, .9); [beam(c+z_*.85-(e1*math.cos(k)+e2*math.sin(k))*r*.8, c+z_*.85+(e1*math.cos(k)+e2*math.sin(k))*r*.8, 1.3, 1., IRON, tuple(z_), .7) for k in (.3, .3+math.pi/3, .3+2*math.pi/3)]; lathe(c-z_*.2, [(0, 0), (1.9, 0), (1.9, 2.2), (0, 2.2)], BRASS, 14, ax, .8)
    lamps.append((P(712, 250, 26), .8e4)); finish_(plan, [('terra_front', 45, 13, 0), ('locke_front', 44, 10, 0), ('locke_up', 46, 9, 0)])

# ---- one single box, and a fire that burns only for it
def strongroom():
    back([(78, 811), (130, 811)], 7, 896, 896, sz=0); w = north(78, 130, 811, 7); ground([(79, 805, 96, 833), (112, 805, 129, 833), (95, 805, 113, 817)], 7, edge=False); steps(95.6, 112.4, 816, 832, 7, 0); steps(79, 95.4, 832, 848, 7, 0); steps(112.6, 129, 832, 848, 7, 0); steps_side(92.6, 96.6, 822, 844, 7, 0); steps_side(111.4, 115.4, 822, 844, 0, 7)
    ground([(79, 830, 129, 897)], 0, [(93.5, 114.5)]); wayout(104, 896); G.name('chest'); strongbox(104, 854.6, 0, 1, 2); G.name('cloth'); [(tapestry(w, a, b, 18, 56), valance(w, a-1, b+1, 62.5, 7)) for a, b in ((4, 16.4), (35.6, 48))]; carpet([(95, 866, 113, 894)], 0, open_=[(95, 894, 113, 912)]); G.name('lights'); torch(w, 26, 44, 2.9e4); lamps.append((P(104, 838, 40), 1.3e4))      # its light falls as far as the box
    finish_(plan, [('terra_front', 6, 55, 0), ('locke_front', 5, 52, 0), ('locke_up', 7, 54, 0)])

# ---- the hall of the great engines
def wheel_(part, x, y, z, r, w, kind=BRASS, spokes=6, rim=.16):                                                           # a fly wheel that faces us
    f = Face(P(x-1, y, z), P(x+1, y, z)); f.o = P(x, y, z); G.part = part; ring(f, 0, 0, r*(1-rim), r, 0, w, kind, .6, 40); ring(f, 0, 0, r*(1-rim)+.5, r-.5, -.3, w+.3, kind, .85, 40)
    for i in range(spokes): a = i*2*math.pi/spokes+.2; f.bar((math.cos(a)*r*.14, math.sin(a)*r*.14), (math.cos(a)*r*(1-rim*.7), math.sin(a)*r*(1-rim*.7)), r*.07+.5, w*.25, w*.75, kind)
    lathe(f.p(0, 0, -1), [(0, 0), (r*.17+.5, 0), (r*.17+.5, w+1.6), (r*.10+.4, w+2.4), (0, w+2.8)], STEEL, 18, f.n, .8); [lathe(f.p(math.cos(a)*(r*(1-rim/2)), math.sin(a)*(r*(1-rim/2)), w+.2), [(0, 0), (.5, 0), (.4, .4), (0, .5)], STEEL, 6, f.n, .9) for a in np.arange(12)*math.pi/6]; G.part = 0
def machine(x, yb, yf, top, m, fire):                                                                                  # one engine.  x: its middle, yb to yf: how deep it is, m: 1 or -1, mirrored.  The wheels and the piston are in the plan
    z = -plan.PIT; q = lambda u, y, v: P(x+m*u, y, z+v); mid = (yb+yf)/2; deep = yf-yb; fr = lambda u0, u1, y, v=0.: north(*sorted((x+m*u0, x+m*u1)), y, z+v)
    boxes(q(0, mid, 1.7), I3, (33, deep/2, 1.9), IRON, .4, .45); [boxes(q(0, y, 3.4), I3, (33.2, .9, .7), BRASS, .25, .6) for y in (yb+.6, yf-.6)]; [lathe(q(u, yf-2.6, 3.5), [(0, 0), (1., 0), (1., .9), (0, 1.1)], STEEL, 6, tone=.8) for u in (-31, -12, 10, 31)]
    # the tall housing, and in the slit in front of it the piston
    h0, h1, b0, b1 = -4.5, 11.5, yb+1.2, yb+12.; c = (h0+h1)/2; f = fr(h0, h1, b1)
    for s in (-1, 1): boxes(q(c+s*5.9, (b0+b1)/2, 3.6+(top-3.6)/2), I3, (2.1, (b1-b0)/2, (top-3.6)/2), BRASS, .5, .45); [lathe(q(c+s*5.9, b1, v), [(0, 0), (.6, 0), (.5, .5), (0, .6)], BRASS, 7, (0, -1, 0), .95) for v in np.arange(8, top-3, 4.6)]
    boxes(q(c, b0+2., 3.6+(top-3.6)/2), I3, (4., 1.6, (top-3.6)/2), IRON, .2, .15); boxes(q(c, (b0+b1)/2, top+.9), I3, (9.4, (b1-b0)/2+1.1, 1.2), BRASS, .5, .75); boxes(q(c, (b0+b1)/2, top+2.9), I3, (6.8, (b1-b0)/2-1.2, 1.), BRASS, .4, .5); [f.box(a, b, v, v+1.1, -4, -2.4, IRON, .1, .7) for a, b in ((4.2, 11.8),) for v in np.arange(24, top-3, 3.1)]
    lathe(q(c, b1-4.4, 3.6), [(0, 0), (4.6, 0), (4.6, 1.6), (3.7, 2.2), (3.7, 15.4), (4.5, 16.), (4.5, 17.6), (1.7, 18.2), (1.7, 19.6), (0, 19.6)], STEEL, 22, tone=.75); [lathe(q(c, b1-4.4, v), [(3.7, 0), (4.3, .15), (4.3, 1.05), (3.7, 1.2)], BRASS, 22, tone=.85) for v in (8.4, 13.2)]
    # a hose in ribs, from the housing down to the pulley
    p0 = [np.array(v, float) for v in ((h0+1, top-5), (h0-6., top-6.5), (h0-10.6, top*.62), (h0-10., top*.34), (h0-8.6, 5))]; way = np.array([catmull(p0, t) for t in np.linspace(0, len(p0)-1, 60)]); tube([q(u, b0+4.4, v) for u, v in p0], 2.5, IRON, .4); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]
    for s in np.arange(1.2, L[-1]-1, 2.15): i = min(int(np.searchsorted(L, s)), 58); d = way[i+1]-way[i]; lathe(q(way[i][0], b0+4.4, way[i][1]), [(2.4, -.75), (3.25, -.5), (3.5, 0), (3.25, .5), (2.4, .75)], BRASS, 16, (m*d[0], 0, d[1]), R.uniform(.6, .9))
    # steam chests at the outer side, and the fire under them
    for u, y, r, hh in ((-28, yb+5., 4.1, top*.66), (-19.6, yb+4.6, 3.3, top*.50)): lathe(q(u, y, 3.6), [(0, 0), (r+.7, 0), (r+.7, 1.4), (r, 1.9), (r, hh*.72), (r*.92, hh*.84), (r*.55, hh*.95), (r*.3, hh), (r*.3, hh+2), (r*.6, hh+2.2), (r*.6, hh+3), (0, hh+3.2)], BRASS, 22, tone=.6); [lathe(q(u, y, 3.6+v), [(r, 0), (r+.55, .15), (r+.55, 1.15), (r, 1.3)], STEEL, 22, tone=.75) for v in (hh*.30, hh*.66)]
    tube([q(-28, yb+5., 5+top*.66), q(-26, yb+5., top*.86), q(-20, yb+5, top*.92), q(-10, yb+4.4, top*.90), q(h0+1, yb+5., top*.90)], 1.15, BRASS, .8)
    if fire: bx = x+m*-24.; drum_boiler(bx, yf-1.4, z+13.6, 8.4, deep-13); [boxes(P(bx+s*5.4, yf-6, z+4.4), I3, (1.2, 3., 2.4), IRON, .3, .5) for s in (-1, 1)]; lamps.append((P(bx, yf+9, z+15), -2.7e4))
    else: f = fr(-31, -16, yf-3, 0); gz = [(r, v) for r, v in ((4.6, 11.), (2.9, 20.))]; [(lathe(q(-23.5+s, yf-5, v), [(0, 0), (r, 0), (r, 3.4), (r*.8, 3.9), (0, 4.)], BRASS, 22, (0, -1, 0), .6), ring(north(x+m*(-23.5+s)-5, x+m*(-23.5+s)+5, yf-8.9, z+v), 5, 0, r*.55, r*.82, 0, .7, STEEL, .85, 20)) for (r, v), s in zip(gz, (-3, 4))]
    # a bent pipe down the other side
    tube([q(h1-1, yb+5, top-9), q(20, yb+5, top-8.6), q(27, yb+5.4, top-11.5), q(29.5, yb+6.2, top*.52), q(29.5, yb+6.4, 14), q(29.5, yb+6.4, 3.6)], 2.1, BRASS, .7); [lathe(q(29.5, yb+6.4, v), [(2.1, 0), (3.2, .1), (3.2, 1.4), (2.1, 1.5)], BRASS, 16, tone=.9) for v in (4, 13)]; tube([q(h1-1, yb+4, top*.5), q(20, yb+4, top*.5), q(25, yb+4.4, top*.42), q(25.4, yb+4.4, 3.6)], 1.2, IRON, .7)
def wheels_of():
    for p, x, y, z, r, w in plan.FLY: wheel_(p, x, y, z, r, 2.8); beam(P(x, y-2, z), P(x, y-11, z), 2.6, 2.6, STEEL); boxes(P(x, y-8, (z-plan.PIT)/2-1), I3, (3., 2.2, (z+plan.PIT)/2), IRON, .5, .55); boxes(P(x, y-8, z), I3, (4., 2.6, 3.2), IRON, .6, .75)
    for (p, x, y, z, r, w), (_, x2, y2, z2, r2, _) in zip(plan.PULLEY, plan.FLY):
        wheel_(p, x, y, z, r, 2.4, BRASS, 4, .3); beam(P(x, y-2, z), P(x, y-9, z), 2., 2., STEEL); boxes(P(x, y-6.4, (z-plan.PIT)/2), I3, (2., 1.6, (z+plan.PIT)/2), IRON, .4, .5); d = np.array((x2-x, z2-z)); L = np.linalg.norm(d); d /= L; n = np.array((-d[1], d[0])); R2, yy = r2*.5, y-.6      # the belt runs on a drum behind the wheel
        lathe(P(x2, yy-2.4, z2), [(0, 0), (R2, 0), (R2, 2.6), (0, 2.6)], IRON, 24, (0, -1, 0), .5); lathe(P(x, yy-2.4, z), [(0, 0), (r*.8, 0), (r*.8, 2.6), (0, 2.6)], IRON, 20, (0, -1, 0), .5)
        for s in (-1, 1): a, b = np.array((x, z))+n*s*r*.8, np.array((x2, z2))+n*s*R2; beam(P(a[0], yy-1.2, a[1]), P(b[0], yy-1.2, b[1]), 2., .5, WOOD, tuple(np.array((n[0], 0, n[1]))), .25)
    for p, x, y, z, up_, sec, ph in plan.PISTON: G.part = p; lathe(P(x, y, z), [(0, 0), (1.25, 0), (1.25, 13), (0, 13)], STEEL, 14, tone=.95); boxes(P(x, y, z+13), I3, (3.5, 1.9, 1.7), BRASS, .4, .9); lathe(P(x, y+1.9, z+13), [(0, 0), (1.1, 0), (1., .8), (0, 1.)], STEEL, 12, (0, -1, 0), .9); G.part = 0
def bay(x0, x1, y, z, part):                                                                                          # behind the engines: where they are switched on
    m = x1-x0; f = north(x0, x1, y, z); G.name('pipes'); q = lambda u, v, d: P(x0+u, y+d, z+v); [tube([q(u, 0, 4), q(u, 34, 4), q(u, 62, 4)], 2.2, BRASS, .5) for u in (5, m-5)]; [lathe(q(u, v, 4), [(2.2, 0), (3.2, .1), (3.2, 1.4), (2.2, 1.5)], STEEL, 14, tone=.7) for u in (5, m-5) for v in (1, 20, 41)]; tube([q(5, 48, 4), q(m/2, 49, 4.2), q(m-5, 48, 4)], 1.6, BRASS, .65)
    for s in (-1, 1): tube([q(m/2+s*8.4, 14, 5), q(m/2+s*13.4, 13.4, 5), q(m/2+s*14.6, 20, 4.6), q(m/2+s*14.4, 31, 4), q(m/2+s*14.4, 48, 4)], 1.25, IRON, .7)
    f.box(m/2-8.6, m/2+8.6, 3, 33, .4, 6.4, IRON, .5, .35); f.box(m/2-9.4, m/2+9.4, 33, 34.6, .2, 7.2, BRASS, .4, .8); f.box(m/2-9.4, m/2+9.4, 1.4, 3, .2, 7.2, BRASS, .4, .6); [f.box(m/2+s*9.-.5, m/2+s*9.+.5, 3, 33, .2, 6.9, BRASS, .2, .7) for s in (-1, 1)]; g = north(x0, x1, y+6.4, z); gauge(g, m/2, 26.6, 3.4, part)
    g.box(m/2-1.1, m/2+1.1, 8, 19, 0, .6, GLASS, .1, .05); beam(g.p(m/2, 9.4, .4), g.p(m/2, 12.6, 5.6), 1., 1., STEEL, tone=.9); ball(g.p(m/2, 13., 6.1), 1.3, RED, .9); [lathe(g.p(m/2+s*5, 13.4, 0), [(0, 0), (1.1, 0), (.9, 1.), (0, 1.3)], k, 12, g.n, .9) for s, k in ((-1, GREEN), (1, RED))]
def machines():
    Z = -plan.PIT; G.name('walls'); walls([(384, 156), (399, 156), (399, 130), (449, 130), (449, 154), (495, 154), (495, 130), (545, 130), (545, 156), (560, 156)], 7, H, {4: [hole(0, 449)]}); flank((384, 350), (384, 156), Z, H-Z+7, full=.3); flank((560, 156), (560, 350), Z, H-Z+7, full=.3); keydoor(0, 154)
    ground([(385, 124, 432, 161), (432, 124, 512, 177), (512, 124, 559, 161), (459, 177, 485, 289)], 7, [(459, 485)]); under(384, 432, 161, 7, 7-Z); under(432, 459, 177, 7, 7-Z); under(485, 512, 177, 7, 7-Z); under(512, 560, 161, 7, 7-Z); G.name('under'); [blocks_(f, 0, 7-Z-3.2, thick=4.) for f in (Face(P(459, 177, Z), P(459, 290, Z)), Face(P(485, 290, Z), P(485, 177, Z)))]
    G.name('floor'); [flags(a, 161, b, 294, Z, ((WALL, .62), (CLAY, .22), (SLAB, .16))) for a, b in ((385, 459), (485, 559))]
    steps(460, 484, 288, 304, 7, 0); ground([(385, 292, 559, 353), (366, 352, 578, 369), (446, 369, 498, 385)], 0, [(460.5, 483.5)]); wayout(472, 384); G.name('newels'); [balustrade([P(a, 298.6, 0), P(b, 298.6, 0)], h=10.5, ends=e) for a, b, e in ((388, 454.6, (0, 1)), (489.4, 556, (1, 0)))]; [newel(x, 283, 7, 11., 2.1) for x in (456.4, 487.6)]
    G.name('machines'); [machine(*q) for q in plan.ENGINES]; wheels_of(); [hatch(*q) for q in ((472, 200, 7), (472, 264, 7), (424, 313, 0), (520, 313, 0))]; bay(399, 449, 130, 7, 4); bay(495, 545, 130, 7, 4)
    G.name('sand'); [heap_of(x, y, Z, 9.4 if b else 7.6, 2.6, 5. if b else 4.) for x, y, b in plan.BURROWS]; w = north(449, 495, 154, 7); G.name('lights'); torch(w, 4.4, 42, 2.4e4); torch(w, 41.6, 42, 2.4e4); lamps.append((P(472, 396, 26), .8e4))
    finish_(plan, [('terra_front', 29, 19, 0), ('locke_front', 29, 13, 0), ('locke_up', 27, 20, 0), ('terra_front', 26, 9, 0), ('locke_front', 33, 22, 0)])

# ---- the treasury: robbers have been here.  What they left is the old armour, and the sword in its hands
def treasury():
    G.name('walls'); walls([(1038, 127), (1066, 127), (1066, 110), (1126, 110), (1126, 127), (1154, 127)], 7, H); flank((1038, 319), (1038, 127), 0, H+7); flank((1154, 127), (1154, 319), 0, H+7); G.name('columns'); [drums(x, y, 7, 64, 6.2) for x, y in ((1047.6, 133), (1079, 117), (1113, 117), (1144.4, 133))]
    ground([(1039, 104, 1153, 193), (1039, 192, 1072, 225), (1120, 192, 1153, 225)], 7, edge=False); steps(1072.2, 1119.8, 192, 208, 7, 0); steps(1039, 1071.6, 224, 240, 7, 0); steps(1120.4, 1153, 224, 240, 7, 0); steps_side(1068.6, 1072.6, 198, 236, 7, 0); steps_side(1119.4, 1123.4, 198, 236, 0, 7); ground([(1039, 204, 1153, 321)], 0, [(1085.5, 1106.5)]); wayout(1096, 320)
    for i, (c, r, z) in enumerate(((68, 9, 7), (66, 10, 7), (70, 10, 7), (65, 13, 7), (71, 13, 7), (66, 16, 0), (70, 16, 0), (68, 17, 0))): G.name('coffer %d' % i); coffer(c*16+8, r*16+(3.4 if r == 13 else 6.6), z)
    G.name('armour'); suit_of_armour(1096, 215, 0); G.name('vase'); vase(1047, 311, 0, flowers=0); G.name('vase 2'); vase(1145, 311, 0, flowers=0); [coins(*q) for q in ((1060, 185, 7, 7), (1135, 250, 0, 9), (1100, 297, 0, 12), (1112, 318, 0, 5), (1078, 262, 0, 6))]
    carpet([(1084, 226, 1108, 318)], 0, open_=[(1084, 318, 1108, 340)]); G.name('lights'); torch(north(1066, 1126, 110, 7), 30, 46, 3.0e4); G.name('lantern'); q = P(1064, 270.6, 1.6); storm_lantern(q); lamps.append((q+(0, -5., 11.), 1.5e4))      # somebody forgot it in the empty box
    finish_(plan, [('terra_front', 68, 15, 0), ('locke_front', 66, 12, 0), ('locke_up', 70, 9, 0), ('terra_front', 67, 18, 0)])

globals()[plan.NAME]()
