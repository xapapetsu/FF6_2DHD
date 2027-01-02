"""Builds one of the fourteen rooms inside Figaro Castle; HOUSE in the environment says which.  blender -b --factory-startup --python figaro_scene.py -- <work folder>   See house_build.sh
The walls at the back from left to right, side walls that slope down towards us, the floors with a kerb along their front edge, then what stands inside.  X and Y are map units of the original map."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from palace_kit import *; import figaro_plan as plan
use(plan); reseed(500+plan.H['n']); H = TOP; BROWN = ((SLAB, .80), (CLAY, .12), (WALL, .08))
def back(pts, z, side_l, side_r, holes={}, h=H, sz=None, **k):                                                        # the walls at the back and both side walls; side_l, side_r: how far they come towards us; sz: where their feet are, if that is lower
    G.name('walls'); walls(pts, z, h, holes, **k); sz = z if sz is None else sz
    if side_l: flank((pts[0][0], side_l), pts[0], sz, h+z-sz)
    if side_r: flank(pts[-1], (pts[-1][0], side_r), sz, h+z-sz)
def under(x0, x1, y, z, deep, holes=()): f = north(x0, x1, y, z-deep); G.name('under'); blocks_(f, 0, deep-3.2, holes, thick=3.); band(f, deep-3.2, deep, -5, 1.4, PALE, 13, holes)      # the wall below the edge of a floor, seen from a lower place
def rest(f, parts, *beds):                                                                                            # beds: empty, and with somebody in them
    for i, (x0, y0) in enumerate(beds): G.name('bed %d' % i); q = (x0, y0, x0+18.5, y0+36, f); bed(*q, parts+2*i); tucked(*q, parts+2*i+1)
def side_torch(x, y, z, right, v=46, power=2.3e4): torch(Face(P(x, y+10, z), P(x, y-10, z)) if right else Face(P(x, y-10, z), P(x, y+10, z)), 10, v, power)      # on a side wall; right: it looks to the right
def vase(x, y, z, kind=BRASS, flowers=1.):                                                                          # on a pedestal of pale stone
    boxes(P(x, y, z+1.2), I3, (4.6, 4.6, 1.2), PALE, .4, .6); boxes(P(x, y, z+6.5), I3, (3.5, 3.5, 4.4), PALE, .5, .6); boxes(P(x, y, z+11.5), I3, (4.4, 4.4, .8), PALE, .4, .85); c = P(x, y, z+12.3)
    if flowers: roses(c, flowers)
    else: lathe(c, [(0, 0), (1.9, 0), (1.5, 1), (3.4, 4), (3.6, 6.4), (2., 9), (1.7, 10.4), (2.6, 11.4), (2.2, 11.4), (0, 9)], kind, 18, tone=.7)

# ---- the hall behind the gate: up the steps to the courtyard, two stairs down to the cellars
def entrance():
    back([(139, 682), (261, 682)], 7, 750, 750, {0: [hole(0, 139), window_hole(61, 52, 13, 6.4)]}, sz=0); w = north(139, 261, 682, 7); G.name('windows'); high_window(w, 61, 52, 13, 6.4); ground([(140, 676, 260, 689), (140, 689, 190, 705), (210, 689, 260, 705)], 7, edge=False); ground([(140, 704, 260, 747)], 0, [(139, 261)])
    steps(140, 190, 704, 720, 7, 0); steps(210, 260, 704, 720, 7, 0); steps(190.2, 209.8, 688, 704, 7, 0); steps_side(187, 191, 694, 716, 7, 0); steps_side(209, 213, 694, 716, 0, 7)
    door(0, 682); G.name('cloth'); [(tapestry(w, a, b, 15, 56), valance(w, a-1, b+1, 63, 8)) for a, b in ((4, 34.5), (87.5, 118))]
    carpet([(190, 704, 210, 744), (178, 722, 222, 742)], 0, open_=[(190, 690, 210, 704), (184, 742, 216, 756)]); stair_carpet(190.4, 209.6, 688, 704, 7, 0); stair_carpet(185, 215, 736, 752, 0, -7); carpet([(190, 752, 210, 814)], -7, open_=[(190, 740, 210, 752)])
    steps(178, 222, 736, 752, 0, -7); G.name('floor'); flags(178, 751, 222, 769, -7); flags(188, 769, 212, 800, -7); wayout(200, 800, -7, 10.5, 14)
    for s in (-1, 1):                                                                                                # below the balustrade a flight of stairs on either side, each to a door of its own
        x = lambda *v: sorted(200+s*q for q in v); a, b = x(22, 60); c = 200+s*50; under(a, b, 747, 0, 31, [(c-7.-a, c+7.-a, 0, 24)]); portal(north(a, b, 747, -31), c-a, 14, 23.6, 0, 18, .9e4); stairs(200+s*16, 200+s*42, 757.6, -7, -31, 20.4, under=-38, rail=False)
        p, q = x(42, 60); G.name('floor'); flags(p, 747.4, q, 769, -31); G.name('kerbs'); kerb([(p, 768.6), (q, 768.6)], -31); e = 200+s*60.6; G.name('under'); blocks_(Face(P(e, 769, -31), P(e, 747.4, -31)) if s < 0 else Face(P(e, 747.4, -31), P(e, 769, -31)), 0, 30, thick=3.)
        p, q = x(60, 25); G.name('newels'); balustrade([P(p, 747.6, 0), P(q, 747.6, 0)], ends=(s > 0, s < 0), s=2.4); newel(200+s*17.6, 772.6, -7, 13); G.name('lights'); oil_lamp(P(200+s*25, 747.6, 17.4), 2.0e4, .9, 4.)
    finish_(plan, [('terra_front', 12, 46, 0), ('locke_front', 10, 45, 0), ('locke_up', 12, 44, 0), ('terra_front', 14, 43, 0), ('locke_front', 10, 48, 0)], panes=[(200, 682, 59, 13, 6.4)])

# ---- the engine room
def cog(part, x, y, z, n, phase, w=3.4, kind=BRASS, spokes=6):                                                           # a toothed wheel that faces us
    r = n*plan.COG; f = Face(P(x-1, y, z), P(x+1, y, z)); f.o = P(x, y, z); G.part = part; ring(f, 0, 0, r*.80, r-1., 0, w, kind, .55, max(24, n*2)); ring(f, 0, 0, r*.80-1.1, r*.80+.2, -.5, w+.5, kind, .8, max(24, n*2)); t = phase+np.arange(n)*2*math.pi/n; d, e = np.cos(t), np.sin(t)
    ax = np.stack([np.stack([f.u*a+f.z*b, -f.u*b+f.z*a, np.broadcast_to(f.n, 3)]) for a, b in zip(d, e)]); boxes(P(x, y, z)+np.outer(d*(r-.3), f.u)+np.outer(e*(r-.3), f.z)+f.n*w/2, ax, (1.25, .72, w/2), kind, .3, None, .3)
    for i in range(spokes): a = phase+i*2*math.pi/spokes; f.bar((math.cos(a)*r*.16, math.sin(a)*r*.16), (math.cos(a)*r*.80, math.sin(a)*r*.80), r*.085+.7, w*.2, w*.8, kind)
    lathe(f.p(0, 0, -1), [(0, 0), (r*.20, 0), (r*.20, w+1.4), (r*.13, w+2.4), (r*.09, w+4.), (0, w+4.)], STEEL, 20, f.n, .7); [lathe(f.p(math.cos(a)*r*.15, math.sin(a)*r*.15, w+.4), [(0, 0), (.6, 0), (.5, .6), (0, .7)], IRON, 6, f.n, .8) for a in np.arange(6)*math.pi/3]; G.part = 0
def gauge(f, u, v, r, part):
    lathe(f.p(u, v, 0), [(r+.8, 0), (r+.9, .9), (r+.2, 1.5), (r, 1.), (0, 1.)], BRASS, 22, f.n, .8); lathe(f.p(u, v, 1.02), [(r, 0), (0, .02)], LINEN, 22, f.n, .85); [f.bar((u+math.sin(a)*r*.72, v+math.cos(a)*r*.72), (u+math.sin(a)*r*.94, v+math.cos(a)*r*.94), .22, 1.05, 1.25, IRON if a < 1.4 else RED) for a in np.linspace(-2.1, 2.1, 9)]
    G.part = part; f.bar((u, v), (u+r*.28, v+r*.72), .32, 1.3, 1.55, RED); G.part = 0; lathe(f.p(u, v, 1.3), [(0, 0), (.45, 0), (.4, .4), (0, .5)], BRASS, 9, f.n, .9)
def drum_boiler(x, y, z, r, L):                                                                                           # lying, its fire door towards us
    c = P(x, y, z); lathe(c, [(0, 0), (r*.95, 0), (r, .8), (r, L), (0, L)], IRON, 30, (0, 1, 0), .55); [lathe(c+(0, v, 0), [(r, 0), (r+.7, .2), (r+.7, 1.6), (r, 1.8)], BRASS, 30, (0, 1, 0), .75) for v in (1.2, L*.5, L-3)]; f = Face(c-(1, 0, 0), c+(1, 0, 0)); f.o = c.copy()
    ring(f, 0, 0, r*.52, r*.66, 0, 1.3, BRASS, .8, 30); lathe(f.p(0, 0, .2), [(r*.52, 0), (0, .05)], GLASS, 24, f.n); glow(.5, .05, 1.); [f.bar((u, -r*.5), (u, r*.5), .7, .4, 1.1, IRON) for u in np.linspace(-r*.36, r*.36, 5)]; [lathe(f.p(math.cos(a)*r*.82, math.sin(a)*r*.82, 0), [(0, 0), (.7, 0), (.6, .6), (0, .8)], BRASS, 7, f.n, .9) for a in np.arange(14)*math.pi/7]
def engine():
    G.name('hall'); blocks_(north(92, 212, 404, -30), 0, 100, thick=5.); [pilaster(north(92, 212, 404, -30), u, 104, 7.) for u in (12, 60, 108)]; [blocks_(Face(P(*a, -30), P(*b, -30)), 0, 78, thick=5.) for a, b in (((92, 474), (92, 404)), ((212, 404), (212, 474)))]; G.name('floor'); flags(92, 404, 212, 474, -30, ((CLAY, .7), (WALL, .3)))
    G.name('machines'); ph = [0.]
    for (p, x, y, z, n, w), (p2, x2, y2, z2, n2, w2) in zip(plan.WHEELS, plan.WHEELS[1:]): th = math.atan2(z2-z, x2-x); ph.append(th+math.pi-2*math.pi/n2*(.5-(th-ph[-1])*n/(2*math.pi)))
    for (p, x, y, z, n, w), a, k, s in zip(plan.WHEELS, ph, (BRASS, STEEL, BRASS), (8, 5, 6)): cog(p, x, y, z, n, a, 3.6, k, s)
    for p, x, y, z, n, w in plan.WHEELS: beam(P(x, y-3, z), P(x, 405, z), 3.6, 3.6, STEEL); [beam(P(x+q*7, y-16, -30), P(x+q*2.4, y-16, z+1), 3., 3., IRON, tone=.6) for q in (-1, 1)]; boxes(P(x, y-16, z), I3, (4.6, 2.6, 3.4), IRON, .5, .7)
    for p, x, y, z, lift, sec, _ in plan.PUMPS:
        c = P(x, y, -30); lathe(c, [(0, 0), (6.2, 0), (6.2, 2), (4.6, 2.8), (4.6, 27), (5.6, 27.6), (5.6, 30.5), (2., 31.5), (1.5, 33.5), (1.1, 33.5)], BRASS, 22, tone=.6); [lathe(c+(0, 0, h), [(4.6, 0), (5.3, .2), (5.3, 1.6), (4.6, 1.8)], STEEL, 22, tone=.8) for h in (8, 17)]
        [beam(c+(s*4.9, 1.5, 30), c+(s*4.9, 1.5, 62), 1.1, 1.1, STEEL, tone=.7) for s in (-1, 1)]; beam(c+(-6.4, 1.5, 62.6), c+(6.4, 1.5, 62.6), 2., 2., BRASS, tone=.8); G.part = p; lathe(c+(0, 0, 20), [(0, 0), (1.05, 0), (1.05, 24), (0, 24)], STEEL, 12, tone=.95); boxes(c+(0, .4, 45), I3, (6.1, 1.7, 1.7), BRASS, .4, .8); lathe(c+(0, 0, 46), [(0, 0), (2.1, 0), (2.1, 2), (1., 3.2), (0, 3.4)], STEEL, 14, tone=.8); G.part = 0
    p, x, y, z, w = plan.GOVERNOR; lathe(P(x, y, -30), [(0, 0), (4.5, 0), (4.5, 3), (1.6, 5), (1.3, z+20), (0, z+20)], IRON, 16, tone=.7); G.part = p; lathe(P(x, y, z-9), [(0, 0), (2.2, 0), (2.2, 2), (1., 3), (1., 20), (2., 21), (1.2, 23), (0, 23.6)], BRASS, 16, tone=.8)
    for s in (-1, 1): a, b = P(x, y, z+12), P(x+s*7.6, y, z+2); beam(a, b, .9, .9, STEEL, tone=.9); beam(b, P(x, y, z-6.6), .8, .8, STEEL, tone=.8); ball(b, 2.5, BRASS, .95)
    G.part = 0; G.name('pipes'); drum_boiler(105, 440, -14, 12, 30); drum_boiler(200, 434, -16, 11, 26)
    for q in ([(105, 426, -3), (105, 426, 44), (117, 408, 52), (152, 408, 58), (188, 408, 58)], [(200, 424, -5), (200, 424, 40), (188, 409, 50), (188, 409, 70)], [(96, 430, -28), (96, 430, 60), (96, 409, 64)], [(208, 420, -28), (208, 420, 66)]): tube([P(*v) for v in q], 1.9, BRASS, .6)
    lamps.extend([(P(118, 462, -8), -4.2e4), (P(186, 462, -10), -3.6e4), (P(152, 462, 40), 4.0e4)])
    # the room in front of it: two columns, three bays, the console of the engineer.  The stairs to the hall on the right, those to the cellar on the left
    x0 = 188; G.name('under'); blocks_(north(108, 196, 474, -30), 0, 26, thick=4.); G.name('walls'); walls([(108, 555), (108, 474)], 0, H); walls([(196, 474), (196, 537)], 0, H); walls([(72, 555), (108, 555)], -24, H+24, {0: [(14.5, 31.5, 0, 31.3)]}, corner=False); walls([(196, 537), (244, 537)], 0, 84, {0: [hole_up(200, 1, 196)]}, corner=False); flank((244, 537), (244, 566), 0, 84)
    G.name('columns'); [drums(x, 519, 0, 66, 6.6) for x in (136, 168)]; [pilaster(north(108, 196, 474.4, 0), u, 66, 6.) for u in (4, 28, 60, 84)]
    floor_ = [(109, 474, 195, 544), (120, 560, 228, 576), (109, 576, 228, 624), (144, 624, 228, 640)]; holes_ = sorted((x-8, x+8) for _, x, y, z, w in plan.FANS_ if y < 560); xs = [109]+[v for q in holes_ for v in q]+[228]; floor_ += [(a, 544, b, 560) for a, b in zip(xs[::2], xs[1::2])]; low_ = sorted((x-8, x+8) for _, x, y, z, w in plan.FANS_ if y > 560); xs = [109]+[v for q in low_ for v in q]+[228]; floor_[2] = (109, 592, 228, 624); floor_ += [(a, 576, b, 592) for a, b in zip(xs[::2], xs[1::2])]
    RED_ = ((CLAY, .78), (SLAB, .12), (WALL, .10)); ground(floor_, 0, kinds=RED_, edge=False); G.name('kerbs'); kerb([(107, 624), (144, 624)], 0); kerb([(144, 624), (144, 640)], 0); kerb([(144, 640), (230, 640)], 0)
    flight_up(200, 1, 537, 560, 0, 243); D = plan.FLIGHT; stairs(120, 94, 565.5, 0, -D, 21., under=-D-6, rail=False); G.name('floor'); flags(73, 555, 94, 577, -D); G.name('kerbs'); kerb([(70, 576.6), (94, 576.6)], -D); portal(north(72, 108, 555, -D), 23, 15.4, 31, 0, 18, 1.2e4); G.name('newels'); newel(116, 580, 0, 13)
    f = north(108, 196, 476, 0); G.name('rails'); [beam(f.p(a, v, 0), f.p(b, v, 0), 1.3, 1.3, BRASS, tone=.8) for a, b in ((8, 24), (64, 80)) for v in (7, 13.6)]; [lathe(f.p(u, 0, 0), [(0, 0), (1.5, 0), (1.5, 1), (.8, 1.6), (.8, 13), (1.3, 13.4), (1.3, 14.6), (0, 15.4)], BRASS, 12, tone=.8) for u in (9, 23, 65, 79)]
    G.name('console'); c = north(141, 163, 477.4, 0); c.box(0, 22, 0, 11, -6, 2.6, GATE, .6, .5); c.box(-1, 23, 11, 12.4, -7, 3.4, BRASS, .4, .8); c.box(.6, 21.4, 12.4, 25.6, -6, -.3, GATE, .6, .6); c.box(0, 22, 25.6, 27, -6.6, .4, BRASS, .4, .85)
    for p, x, y, z, a, s in plan.GAUGES: gauge(north(141, 163, 477.7, 0), x-141, z, 2.4 if x != 152 else 3., p)
    [lathe(c.p(u, 12.6, 1.), [(0, 0), (.9, 0), (.8, 1.2), (0, 1.5)], k, 9, tone=.9) for u, k in ((2.6, RED), (5., GREEN), (17, RED), (19.4, BLUE))]; [c.box(a, b, 2, 9.4, 2.4, 3., IRON, .2, .4) for a, b in ((2, 8), (14, 20))]
    p, x, y, z = plan.LEVER; c.box(9.2, 12.8, 9.6, 14.4, 2.4, 3.6, IRON, .4, .7); G.part = p; q = P(x, y, z); beam(q, q+(0, 2., 7.4), 1., 1., STEEL, tone=.9); ball(q+(0, 2.2, 8.2), 1.4, RED, .9); G.part = 0
    for p, x, y, z, w in plan.FANS_:                                                                                 # gratings over the fans that bring air to the fires
        G.name('grates'); [(boxes(P(x+s*7.2, y, -.1), I3, (.8, 8., .6), BRASS, .2, .7), boxes(P(x, y+s*7.2, -.1), I3, (6.4, .8, .6), BRASS, .2, .7)) for s in (-1, 1)]; [beam(P(x-6.6, y+v, 0), P(x+6.6, y+v, 0), .45, .6, IRON, tone=.9) for v in np.linspace(-4.5, 4.5, 4)]; beam(P(x, y-6.6, -.2), P(x, y+6.6, -.2), .45, .5, IRON, tone=.8)
        G.part = p; lathe(P(x, y, z), [(0, 0), (1.6, 0), (1.6, 2), (0, 2.6)], IRON, 12, tone=.5)
        for i in range(5): a = i*2*math.pi/5; d = np.array((math.cos(a), math.sin(a), 0)); e = np.array((-math.sin(a), math.cos(a), 0)); u = unit(e+np.array((0, 0, .6))); boxes(P(x, y, z+1)+d*4., np.stack([d, u, np.cross(d, u)]), (2.9, 1.7, .22), IRON, .1, .45)
        G.part = 0; G.add(np.array([[P(x-7.6, y+7.6, -13), P(x+7.6, y+7.6, -13), P(x+7.6, y-7.6, -13)], [P(x-7.6, y+7.6, -13), P(x+7.6, y-7.6, -13), P(x-7.6, y-7.6, -13)]]), GLASS, (.3, .05, 1.)); glow(.55, .12, 1.); [boxes(P(x+a*8.2, y+b*8.2, -7.6), I3, (.5 if a else 8.4, .5 if b else 8.4, 6.9), IRON, .1, .2) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    G.name('lights'); lamps.extend([(P(144, 552, -4), -.9e4), (P(184, 584, -4), -.9e4)]); G.name('wares'); [cask(x, y) for x, y in ((220.6, 569.4),)]; crate_at(221, 600, 0, 11, 11, 10, .1); crate_at(221, 612.6, 0, 11, 10, 9, -.06)
    finish_(plan, [('terra_front', 12, 35, 0), ('locke_front', 9, 33, 0), ('locke_up', 9, 30, 0), ('terra_front', 11, 37, 0), ('locke_up', 13, 33, 0)])

# ---- the prison
def bars(hx, y, z, w, h, part=0):                                                                                       # a door of iron bars, hung on the left
    G.part = part; f = Face(P(hx, y, z), P(hx+w, y, z)); [f.box(a, b, .6, h, -.8, .8, IRON, .25, .7) for a, b in ((.1, 1.7), (w-1.7, w-.1))]; [f.box(.1, w-.1, a, b, -.9, .9, IRON, .25, .7) for a, b in ((.6, 2.4), (h*.5-.9, h*.5+.9), (h-1.8, h))]; [lathe(f.p(u, 1, 0), [(0, 0), (.62, 0), (.62, h-2), (0, h-2)], IRON, 9, tone=.6) for u in np.linspace(1.7, w-1.7, 6)[1:-1]]; f.box(w-5., w-1.2, h*.5-2.6, h*.5+2.2, .6, 1.7, BRASS, .3, .6); G.part = 0
def stout(x, y, z, turn):                                                                                               # the guard's chair: heavy, light wood, a back of planks, pushed away from the desk at an angle
    a = At(x, y, z, turn); [a.box(s*3.9-.8, s*3.9+.8, v-.8, v+.8, 0, t, WOOD, .3, .85) for s in (-1, 1) for v, t in ((-3.3, 6.6), (3.5, 17.))]; a.box(-5., 5., -4.3, 4.4, 6.3, 7.6, WOOD, .35, 1.); [a.box(s*3.9-.5, s*3.9+.5, -3.3, 3.5, 2.6, 3.7, WOOD, .2, .7) for s in (-1, 1)]; a.box(-3.9, 3.9, -3.8, -2.9, 4.4, 6.3, WOOD, .25, .8)
    [a.box(-3.1+i*2.1+.06, -3.1+(i+1)*2.1-.06, 3.1, 4., 8.6, 15.2, WOOD, .2, .8+.1*(i % 2)) for i in range(3)]; a.box(-5., 5., 2.9, 4.3, 14.9, 17.5, WOOD, .4, 1.); cushion(a.p(0, -.4, 7.5), 3.7, 3.3, 1.5, GREEN, .8, a.ax)
def broken(l, r, y, z, h, m):                                                                                         # a wall that somebody has dug through from behind: torn masonry, a burrow that turns away into the dark, sand and stones that came in with it.  m: the middle of the way
    f = north(l, r, y, z); L = r-l; c = m-l; rows = [(0, 3.6), (3.6, 5.4)]+[(5+(h-18)*i/5, 5+(h-18)*(i+1)/5) for i in range(5)]+[(h-13, h-10.4)]; wide = [(10.6, 11.4), (11.2, 10.8), (9.6, 12.2), (12.4, 10.2), (10., 11.6), (11.6, 8.8), (8.2, 10.4), (9.6, 7.)]
    holes = [(c-a, c+b, v0, v1) for (v0, v1), (a, b) in zip(rows, wide)]; G.name('walls'); blocks_(f, 5, h-13, holes, thick=3.); band(f, 0, 3.6, -1, 2.6, PALE, 14, holes); band(f, 3.6, 5.4, -1, 1.6, PALE, 19, holes); band(f, h-13, h-10.4, -1, 1.7, PALE, 9, holes); band(f, h-4.4, h, -5, 4.2, PALE, 12, bevel=.6)
    for a, b in ((0, c-8.4), (c+5.8, L)): f.box(a, b, h-10.4, h-4.4, -3, .2, IRON, .05, .05)
    for a, v, e in ((2.6, 0, 0), (c+9.4, 0, 0), (c-7.2, -1.3, .30)): boxes(f.p(a+1.6, h-7.4+v, .95), np.array([f.u*math.cos(e)+f.z*math.sin(e), f.z*math.cos(e)-f.u*math.sin(e), f.n]), (1.6, 3., 1.95), PALE, .45, .6)      # the row of blocks under the top: two have fallen out, one hangs loose
    def grid(p, kind, shade, inside):                                                                                # rows of points become a skin that looks at the line `inside`
        a, b, c_, d = p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]; t = np.concatenate([np.stack([a, b, c_], 2).reshape(-1, 3, 3), np.stack([a, c_, d], 2).reshape(-1, 3, 3)]); k = (np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])*(inside(t.mean(1))-t.mean(1))).sum(1) < 0; t[k] = t[k][:, ::-1]; G.add(t, kind, shade(t.mean(1)))
    TURN, STRAIGHT = 11., 12.; phi = lambda q: np.clip((q-STRAIGHT)/TURN, 0, math.pi/2); run_ = lambda q: np.maximum(q-STRAIGHT-TURN*math.pi/2, 0)                                  # the middle line of the burrow: straight into the rock, then a bend to the right
    way = lambda q: (m+.5+TURN*(1-np.cos(phi(q)))+run_(q), np.minimum(q, STRAIGHT)+TURN*np.sin(phi(q))); END = STRAIGHT+TURN*math.pi/2+(r+7-m-.5-TURN); G.name('burrow'); q, a = np.meshgrid(np.linspace(-1.5, END, 44), np.linspace(-.12, math.pi+.12, 64), indexing='ij')      # q: how far along it, a: once around from the right over the top to the left
    cx, cd = way(q); n_ = fbm(q*.10+40, a*2.1, 31, 4)-.5; u, sa = np.sign(np.cos(a))*np.abs(np.cos(a))**.72*13.6*(1+.34*n_), np.sin(a); x, d = cx+u*np.cos(phi(q)), cd-u*np.sin(phi(q)); v = np.minimum(np.sign(sa)*np.abs(sa)**.80*(h-9)*(1-.10*np.sin(q*.33))*(1+.22*n_), h-5.5-.62*d+2*n_)
    def middle(c): k = np.linspace(-1.5, END, 60); mx, md = way(k); e = ((c[:, None, 0]+OX-mx)**2+(y-(OY-c[:, None, 1])-md)**2).argmin(1); return np.column_stack([mx[e]-OX, OY-(y-md[e]), np.full(len(c), z+12.)])
    grid(np.stack([x-OX, OY-(y-d), z+v], 2), WALL, lambda c: np.column_stack([np.clip(.10+.5*(fbm(c[:, 0]*.16, c[:, 1]*.16+c[:, 2]*.2, 5)-.5)*2, 0, 1), np.zeros(len(c)), R.random(len(c))]), middle)
    G.name('dark'); G.add(np.array([[P(r+7, y+2, z-2), P(r+7, y-41, z-2), P(r+7, y-41, z+30)], [P(r+7, y+2, z-2), P(r+7, y-41, z+30), P(r+7, y+2, z+30)]]), IRON, (0, 0, .5))
    for x0, x1, y0, y1 in ((l+.4, r-.4, y, y+47), (m-17, r+7, y-40, y)):                                            # the sand: a path in the middle, heaped up at both sides
        yy, xx = np.meshgrid(np.linspace(y0, y1, round((y1-y0)/.9)), np.linspace(x0, x1, 40), indexing='ij'); s = yy-y; k = np.linspace(-1.5, END, 60); mx, md = way(k); off = np.abs(xx-m) if y0 >= y else np.sqrt(((xx[..., None]-mx)**2+(-s[..., None]-md)**2).min(2)); side_ = np.clip((off-6.6)/7.4, 0, 1)**1.3
        heap = 6.8*np.clip(1-np.maximum(s-2, 0)/30, 0, 1)**1.4*np.clip((s+40)/40, 0, 1); flat_ = np.where(s < 4, .75, .75-1.1*np.clip((s-4)/30, 0, 1)); g = fbm(xx*.13, yy*.13, 77, 3)-.5; hh = flat_+side_*heap*(1+.7*g)+g*(.5+1.5*side_)+.10*np.sin(yy*.9+xx*.25+4*g)*(1-side_); hh = np.where((off > 15.5) & (s < 0), -3, hh)
        G.name('floor'); grid(np.stack([xx-OX, OY-yy, z+hh], 2), PLASTER, lambda c: np.column_stack([np.clip(.20+.45*fbm(c[:, 0]*.1, c[:, 1]*.1, 9), 0, 1), np.zeros(len(c)), R.random(len(c))]), lambda c: c+(0, 0, 50.))
    def lump(x, y_, v, s_, name, kind=WALL): ax = np.linalg.qr(R.normal(size=(3, 3)))[0]; G.name(name); boxes(P(x, y_, z+v), ax, (s_*R.uniform(.8, 1.35), s_*R.uniform(.65, 1.), s_*R.uniform(.5, .85)), kind, s_*.16, R.uniform(.25, .75))
    for x, y_, v, s_ in ((l+3.2, y+7, 3.6, 3.3), (l+3.6, y+14, 2.4, 2.9), (l+2.8, y+10, 7.4, 2.4), (l+2.6, y+21, 1.4, 2.), (l+3.4, y+1.6, 5.4, 2.7), (r-2.8, y+22.5, 1.6, 2.1), (r-3.2, y+28, 1., 1.5), (r-3., y+2, 7., 2.4), (r-3.4, y+6.4, 3., 2.8)): lump(x, y_, v, s_, 'rubble')      # stones of the wall, and small ones that one walks over
    for i in range(46): x, v = m+R.normal()*6.5, abs(R.normal())*17-5; lump(float(np.clip(x, l+1.5, r-1.5)), y+v, .55 if abs(x-m) < 8 else 1.9, R.uniform(.28, .62), 'floor', WALL if i % 3 else PALE)
    G.name('lantern'); q = P(r-5.9, y+12.4, z+2.4); storm_lantern(q); lamps.append((q+(-2.4, 2.6, 9.), 1.35e4)); lamps.append((P(r+4, y-24, z+9), .52e4))                # whoever came through here has left it, and there is another one behind the bend: the way goes on there
def prison():
    back([(428, 522), (500, 522)], 14, 0, 0, {0: [hole_up(472, -1, 428)]}); G.name('walls'); D = plan.FLIGHT; flank((428, 548), (428, 522), 14, H); walls([(500, 522), (500, 668)], 7, 60, corner=False); walls([(444, 668), (444, 546)], 7, 60, corner=False); walls([(428, 546), (444, 546)], 14, 24, corner=False)
    ground([(445, 515, 499, 577)], 14, edge=False); steps(445, 499, 576, 592, 14, 7); ground([(445, 592, 499, 667), (349, 666, 611, 689), (349, 688, 384, 705), (576, 688, 611, 705)], 7, edge=False); steps(384, 576, 688, 704, 7, 0); steps(349, 384, 704, 720, 7, 0); steps(576, 611, 704, 720, 7, 0); steps_side(381, 387, 692, 719, 7, 0); steps_side(573, 579, 692, 719, 0, 7)
    ground([(384, 704, 576, 720), (349, 719, 432, 736), (349, 736, 400, 768), (512, 719, 611, 736), (544, 736, 611, 768)], 0); flight_up(472, -1, 522, 544, 14, 429)
    for c, l, r in ((23, 361, 391), (26, 409, 436), (32, 508, 535), (35, 553, 583)):                                     # the cells: bars in front, a fire on the wall, straw, a bucket, a chain
        m = c*16+8; G.name('floor'); flags(l-1, 580, r+1, 667, 7, ((WALL, .6), (CLAY, .4))); hole = c == plan.H.get('hole'); G.name('walls'); broken(l, r, 586, 7, 52, m) if hole else walls([(l, 586), (r, 586)], 7, 52, corner=False); G.name('walls'); flank((l, 660), (l, 586), 7, 52, full=.8); (flank((r, 586), (r, 660), 7, 52, full=.8))
        G.name('cell %d' % c); f = north(l, r, 663, 7); [lathe(f.p(u, 0, 0), [(0, 0), (.7, 0), (.7, 33), (0, 33)], IRON, 9, tone=.6) for u in np.arange(2.2, r-l-1, 2.9) if abs(l+u-m) > 9.4]; f.box(0, r-l, 32.4, 34.8, -1.2, 1.2, IRON, .3, .7); [f.box(0, m-8.6-l, v, v+1.6, -1., 1., IRON, .2, .6) for v in (1, 16)]; [f.box(m+8.6-l, r-l, v, v+1.6, -1., 1., IRON, .2, .6) for v in (1, 16)]; [f.box(m+s*8.9-l-.8, m+s*8.9-l+.8, 0, 33, -1.1, 1.1, IRON, .3, .7) for s in (-1, 1)]
        G.name('doors'); bars(m-7.8, 667.2, 7, 15.6, 31.5, plan.LEFT); G.name('straw'); [beam(P(l+3.4+R.uniform(-1.6, 1.6), 594+R.uniform(0, 26), 7.4+R.uniform(0, 1.4)), P(l+3.4+R.uniform(-1.6, 1.6), 594+R.uniform(0, 26), 7.5+R.uniform(0, 1.2)), .35, .2, GOLD, tone=R.uniform(.5, .9)) for _ in range(0 if hole else 70)]
        g = Face(P(r, 616, 7), P(r, 640, 7)); G.name('chains'); [(ring(g, 12, 24, 1, 1.7, 0, 1, IRON, .7, 12), [lathe(g.p(12+math.sin(i*.5)*.4, 22.4-i*1.9, .9), [(.55, 0), (.85, .5), (.85, 1.3), (.55, 1.8)], IRON, 8, tone=.9) for i in range(6)])]
    G.name('under'); [blocks_(north(a, b, 666, 7), 0, 36, thick=6) for a, b in ((348, 361), (391, 409), (436, 444), (500, 508), (535, 553), (583, 612))]; [band(north(a, b, 666, 7), 36, 39, -7, 1.6, PALE, 9) for a, b in ((348, 361), (391, 409), (436, 444), (500, 508), (535, 553), (583, 612))]; flank((348, 764), (348, 666), 0, 46, full=.12); flank((612, 666), (612, 764), 0, 46, full=.12)
    G.name('columns'); [drums(x, 664, 7, 62, 6.6) for x in (440, 504)]; G.name('lights'); [torch(north(x-8, x+8, 671.6, 7), 8, 42, 2.8e4) for x in (440, 504)]
    G.name('desk'); f = Face(P(448.8, 636, 7), P(448.8, 592, 7)); drawers(f, 1, 22, 12.6, 10.6, 3); drawers(f, 22.6, 43, 12.6, 10.6, 3); G.name('ontop'); q = f.p(22, 14, 5.4); c = Face(f.p(17, 14, 5.4)+(0, 0, 0), f.p(27, 14, 5.4)); c.box(0, 10, 0, 1.4, -3, 3.4, WOOD, .3, .7); c.box(1, 9, 1.4, 9.4, -2.2, 2.4, WOOD, .5, .5); lathe(c.p(5, 5.6, 2.4), [(3, 0), (3.5, 0), (3.5, .7), (2.9, .9), (2.9, .4), (0, .4)], BRASS, 24, c.n, .8); lathe(c.p(5, 5.6, 2.9), [(2.85, 0), (0, .03)], LINEN, 24, c.n, .8); c.bar((5, 5.6), (5, 8.), .35, 3, 3.3, IRON); c.bar((5, 5.6), (6.5, 5.), .4, 3, 3.3, IRON); ball(c.p(5, 10.4, 0), 1., BRASS, .9)
    book(f.p(34, 14, 6), math.pi/2); candle(f.p(8, 14, 6), 4.6, .65, True); lamps.append((f.p(8, 24, 12), 1.9e4)); G.name('keys'); keys(Face(P(444.6, 660, 7), P(444.6, 640, 7)), 10, 26, 4); G.name('chair'); stout(489, 632.5, 7, .62)
    G.name('pot'); pot(586.6, 682, 7, .8); G.name('wares'); [crate_at(*q) for q in ((358.4, 728, 0, 13, 13, 12, .03), (358.4, 744.5, 0, 13, 13, 11.6, -.05), (373.6, 744.8, 0, 12.6, 12.6, 11, .06), (358.6, 737, 11.9, 11, 11, 10, .14), (602.4, 728, 0, 12, 12, 11, .1))]; cask(603, 742, 0); cask(603.4, 755, 0)
    finish_(plan, [('terra_front', 29, 42, 0), ('locke_front', 26, 42, 0), ('locke_up', 30, 35, 0), ('terra_front', *((35, 35) if 'hole' in plan.H else (23, 39)), 0), ('locke_front', 34, 45, 0)])
breach = prison

# ---- where guests sleep: the room with four beds, and below it the small hall with the door
def guests():
    Z = 30; back([(700, 730), (814, 730), (814, 702), (868, 702)], Z, 838, 838); w = north(700, 814, 730, Z); ground([(701, 724, 813, 850), (813, 704, 867, 850)], Z, [(752, 768)]); G.name('dark'); black([P(700, 851, Z-5), P(752, 851, Z-5), P(752, 884, Z-5), P(700, 884, Z-5)]); black([P(768, 851, Z-5), P(868, 851, Z-5), P(868, 884, Z-5), P(768, 884, Z-5)]); steps(752.2, 767.8, 850, 884, Z, 0, 8)
    fireplace(840.6, 714, Z, H, 12, 42); rest(Z, 1, (719, 733.2), (783, 733.2), (719, 798), (783, 798)); carpet([(703, 733, 813, 846)], Z, GREEN, .45)
    G.name('table'); table(844, 777, Z, 6.4); G.name('ontop'); G.name('chair 1'); chair(828.4, 776, Z, math.pi/2); G.name('chair 2'); chair(859.8, 776, Z, -math.pi/2); G.name('chair 3'); chair(844, 793, Z, math.pi); G.name('wares'); crate_at(858.4, 808, Z, 12, 13, 12, .02); crate_at(858.4, 823, Z, 12, 13, 11, -.04)
    G.name('candle'); candle(P(842, 774.5, Z+11.6), 4.2, .6, True); lamps.append((P(842, 768, Z+22), .9e4)); G.name('cloth'); tapestry(w, 44, 76, 20, 58); valance(w, 42.5, 77.5, 63.5, 7)
    # the hall below
    h = 66; back([(700, 890), (820, 890)], 0, 966, 0, {0: [hole(0, 700)]}, h=h); G.name('walls'); flank((820, 890), (820, 934), 0, h); door(0, 890, L=5, glow_=0); f = north(700, 820, 890, 0); ground([(701, 884, 819, 925), (701, 925, 776, 976)], 0, [(750, 770), (776, 820)], side=[(776, 920, 946)]); wayout(760, 976)
    flight_down(776, 1, 936, 0, 819, 808); G.name('newels'); newel(772.6, 949, 0, 13); G.name('columns'); drums(728, 902, 0, h-4, 6.4); drums(794, 902, 0, h-4, 6.4); G.name('lights'); torch(f, 41, 46, 1.9e4); torch(f, 79, 46, 1.9e4); G.name('vase'); vase(709.6, 902, 0); G.name('vase 2'); vase(811, 902, 0)
    G.name('rugs'); carpet([(750, 896, 770, 976), (740, 906, 780, 924)], 0, GREEN, .45, open_=[(750, 880, 770, 896), (750, 976, 770, 990)]); finish_(plan, [('terra_front', 47, 49, 0), ('locke_front', 52, 46, 0), ('locke_up', 47, 57, 0), ('terra_front', 46, 59, 0), ('locke_front', 49, 59, 0)])

# ---- the two small halls with the stairs to the towers
def wing(x0, x1, wall, xa, s, xo):                                                                                       # x0, x1: where the side walls are; wall: the one at the back; the stairs begin at xa; xo: the way out
    strip, low = wall+38, wall+102; h = 78; back([(x0, wall), (x1, wall)], 7, low-8, low-8, {0: [hole_up(xa, s, x0)]}, h=h, sz=0); w = north(x0, x1, wall, 7); ground([(x0+1, wall-4, x1-1, strip+1)], 7, edge=False); steps(x0+1, x1-1, strip, strip+16, 7, 0); ground([(x0+1, strip+15, x1-1, low)], 0, [(xo-10.5, xo+10.5)]); wayout(xo, low)
    flight_up(xa, s, wall, wall+22, 7, x0+1 if s < 0 else x1-1); carpet([(x0+5, strip+19, x1-5, low-3), (xo-9, low-3, xo+9, low+16)], 0, GREEN, .45); q = lambda v: (xa-s*v)-x0                       # v: how far from the stairs on the free side
    G.name('lights'); torch(w, q(17), 48, 2.6e4); G.name('cloth'); a, b = sorted((q(-15.6), q(7.6))); tapestry(w, a, b, 37, 62); G.name('vase'); vase(xa+s*35, wall+28.2, 7, flowers=.8); G.name('fern'); fern(xa+s*19, wall+28.4, 7, .85)
def westwing(): wing(1020, 1108, 698, 1064, -1, 1064); finish_(plan, [('terra_front', 67, 45, 0), ('locke_front', 65, 47, 0), ('locke_up', 65, 43, 0), ('terra_front', 66, 49, 0)])
def southwing(): wing(1244, 1332, 186, 1288, 1, 1288); finish_(plan, [('terra_front', 79, 13, 0), ('locke_front', 81, 15, 0), ('locke_up', 81, 11, 0), ('terra_front', 80, 17, 0)])

# ---- the rooms of the king
def royal():
    G.name('walls'); walls([(908, 170), (964, 170)], 7, H, corner=False); flank((908, 322), (908, 170), 7, H, full=.5); flank((964, 170), (964, 322), 7, H, full=.5); a = north(908, 964, 170, 7); ground([(909, 164, 963, 321)], 7, edge=False); steps(912, 960, 320, 336, 7, 0)
    G.name('cloth'); drapes(a, 1, 55, 2, 52, 3.4, .30); valance(a, 0, 56, 58, 9, 3.6); f = north(912, 960, 327, 0); drapes(f, -2, 50, 7, 56, 0., .145); valance(f, -1, 49, 61, 10, .5); beam(f.p(-2, 62.6, .5), f.p(50, 62.6, .5), 2.2, 2.6, WOOD, tone=.5); G.name('lights'); wall_candles(a, 28, 36, 1.7e4); rest(7, 1, (926.7, 204))
    back([(892, 330), (912, 330)], 0, 424, 0); G.name('walls'); walls([(960, 330), (988, 330)], 0, H, corner=False); walls([(988, 330), (988, 234), (1060, 234), (1060, 302), (1092, 302)], 7, 78, {1: [hole_up(1016, 1, 988)]}); flank((1092, 302), (1092, 424), 0, H+7)
    G.name('columns'); [drums(x, 326, 0, 62, 6.8) for x in (904, 968)]; G.name('arms'); [crossed(north(x-8, x+8, 318.6, 0), 8, 44) for x in (904, 968)]; ground([(989, 228, 1009, 273), (1009, 228, 1091, 337)], 7, edge=False); steps(989, 1008, 272, 288, 7, 0); steps(1008, 1091, 336, 352, 7, 0); steps_side(1005, 1011, 276, 350, 0, 7)
    ground([(989, 288, 1008, 337), (893, 332, 1091, 381), (893, 381, 1032, 400), (893, 400, 1024, 432)], 0, [(1024, 1094)], side=[(1032, 370, 403)]); flight_up(1016, 1, 234, 256, 7, 1059); fireplace(1068, 314, 7, H, 12, 42); G.name('fire tools'); fire_tools(1042., 309, 7)
    flight_down(1032, 1, 392, 0, 1091, 1080, 20); G.name('newels'); newel(1029.4, 405, 0, 13); carpet([(897, 340, 1020, 428), (991, 292, 1005, 340), (1020, 355, 1088, 378)], 0, GREEN, .45)
    G.name('table'); table(936, 392, 0, 6.8); G.name('chair 1'); armchair(918.6, 391, 0, math.pi/2); G.name('chair 2'); armchair(953.4, 391, 0, -math.pi/2); G.name('candle'); candle(P(934.6, 390, 11.6), 4.4, .6, True); lamps.append((P(935, 384, 22), 1.5e4)); G.name('fern'); fern(1052, 265, 7, .85); G.name('vase'); vase(1028.6, 265.6, 7)
    finish_(plan, [('terra_front', 61, 22, 0), ('locke_front', 58, 21, 0), ('locke_up', 64, 18, 0), ('terra_front', 65, 22, 0), ('locke_front', 65, 25, 0)])

# ---- the library
def library():
    back([(1548, 186), (1566, 186), (1566, 170), (1746, 170), (1746, 186), (1764, 186)], 7, 376, 356, sz=0); w = north(1566, 1746, 170, 7); ground([(1549, 164, 1763, 257), (1549, 256, 1568, 305), (1584, 256, 1728, 289), (1744, 256, 1763, 305)], 7, edge=False)
    steps(1584, 1728, 288, 304, 7, 0); [steps(a, b, 256, 272, 7, 0) for a, b in ((1568, 1584), (1728, 1744))]; [steps(a, b, 304, 320, 7, 0) for a, b in ((1549, 1568), (1744, 1763))]; [steps_side(a, b, 272, 318, p, q) for a, b, p, q in ((1565, 1571, 7, 0), (1741, 1747, 0, 7))]; [steps_side(a, b, 272, 302, p, q) for a, b, p, q in ((1581, 1587, 0, 7), (1725, 1731, 7, 0))]
    ground([(1568, 272, 1744, 321), (1549, 320, 1763, 381), (1576, 381, 1763, 384), (1576, 384, 1604, 400)], 0, [(1530, 1576), (1644, 1668)], side=[(1576, 370, 403)]); G.name('columns'); drums(1656, 167.4, 7, H-8, 6.6)
    for x in (1584, 1616, 1664, 1696): f = north(x, x+32, 171.6, 7); G.name('bookcase %d' % x); bookcase(f, .9, 31.1, 46, 14.6, 5); f = north(x, x+32, 240.6, 7); G.name('low bookcase %d' % x); bookcase(f, .9, 31.1, 25, 13.4, 3)
    G.name('globe'); c = P(1600, 248, 7+26.5); lathe(c, [(0, 0), (2.4, 0), (2., 1), (.6, 1.6), (.6, 2.6), (0, 2.6)], BRASS, 14, tone=.7); ball(c+(0, 0, 5.6), 3.1, BLUE, .6); ring(Face(c+(-1, 0, 5.6), c+(1, 0, 5.6)), 1, 0, 3.3, 3.9, -.3, .3, BRASS, .9, 22); G.name('books'); [books(north(a, b, 242, 33.5), 0, b-a, 0, 2, 8, (4, 6)) for a, b in ((1626, 1640), (1704, 1722))]
    under(1576, 1648, 384, 0, 24); G.name('under'); flight_down(1576, -1, 392, 0, 1533, 1544); 
    steps(1648, 1664, 396, 432, 0, -24, 7); G.name('floor'); flags(1644, 383, 1668, 397, 0); flags(1630, 431, 1682, 480, -24); G.name('kerbs'); kerb([(1628, 480), (1645.5, 480)], -24); kerb([(1666.5, 480), (1684, 480)], -24); wayout(1656, 480, -24)
    G.name('under'); [blocks_(Face(P(a, 431, -24), P(a, 385, -24)) if s > 0 else Face(P(a, 385, -24), P(a, 431, -24)), 0, 20.6, thick=5) for a, s in ((1647, 1), (1665, -1))]; [blocks_(north(a, b, 428, -24), 0, 20.6, thick=2) for a, b in ((1629, 1647), (1665, 1683))]; [band(north(a, b, 428, -24), 20.6, 24, -42, 1.2, PALE, 9) for a, b in ((1629, 1646.6), (1665.4, 1683))]; G.name('columns'); [drums(x, 420, -24, 40, 6.2) for x in (1639.4, 1672.6)]
    for i, x in enumerate((1612, 1708)):
        G.name('desk %d' % i); desk(x, 328, 0, 39, 11.6, stool_=True); G.name('ontop'); book(P(x-3, 328, 11.6+.4), .1); [boxes(P(x+12+R.uniform(-.5, .5), 328, 12.6+k*1.5), turned(R.uniform(-.3, .3)), (2.6, 3.4, .7), (RED, GREEN, BLUE)[k], .2, .5) for k in range(3)]; ink(P(x+4.6, 327, 12)); oil_lamp(P(x-14, 327, 11.8), 2.9e4, .8, 5.) if i == 0 else candle(P(x-14, 327, 11.8), 2.4, .65)
    carpet([(1553, 324, 1742, 380), (1573, 308, 1739, 324), (1573, 275, 1580, 308), (1732, 275, 1739, 308)], 0, GREEN, .45); G.name('lights'); torch(w, 10, 46, 1.5e4); torch(w, 170, 46, 1.5e4); lamps.append((P(1656, 462, 8), .9e4))
    finish_(plan, [('terra_front', 103, 19, 0), ('locke_front', 98, 18, 0), ('locke_up', 103, 13, 0), ('terra_front', 101, 16, 0), ('locke_front', 103, 28, 0)])

# ---- a room for a guest of honour
def guest():
    back([(1260, 698), (1380, 698)], 7, 786, 806, {0: [hole_up(1336, 1, 1260)]}, h=78, sz=0); w = north(1260, 1380, 698, 7); ground([(1261, 692, 1379, 753)], 7, edge=False); steps(1261, 1379, 752, 768, 7, 0); ground([(1261, 767, 1379, 781), (1320, 781, 1379, 816)], 0, [(1258, 1320)], side=[(1320, 770, 802)]); G.name('floor'); flags(1306, 800, 1321, 816, 0); G.name('kerbs'); kerb([(1304, 816), (1320, 816)], 0)
    flight_up(1336, 1, 698, 720, 7, 1379); rest(7, 1, (1279, 701.2)); carpet([(1263.5, 703, 1312, 748)], 7, GREEN, .45); carpet([(1330, 771, 1376, 812)], 0, GREEN, .45); flight_down(1320, -1, 792, 0, 1261, 1272, 22); G.name('newels'); newel(1308, 805, 0, 13)
    G.name('desk'); desk(1362.6, 777, 0, 29, 11.6); G.name('ontop'); book(P(1358, 777, 12), -.1); ink(P(1366, 776, 12)); oil_lamp(P(1371, 776.4, 11.8), 2.6e4, .8, 5.); G.name('lights'); torch(w, 45, 46, 1.6e4); G.name('cloth'); tapestry(w, 8, 36, 27, 60); G.name('vase'); vase(1371, 727.6, 7, flowers=.8); G.name('fern'); fern(1355, 727, 7, .85)
    finish_(plan, [('terra_front', 82, 46, 0), ('locke_front', 83, 48, 0), ('locke_up', 84, 42, 0), ('terra_front', 83, 50, 0), ('locke_front', 81, 50, 0)])

# ---- the great hall before the throne room
def greathall():
    up_ = lambda a: (a-7.4, a+7.4, 0, 36); back([(348, 218), (394, 218), (394, 234), (486, 234), (486, 218), (532, 218)], 7, 300, 300, {0: [up_(28)], 2: [hole(0, 394)], 4: [up_(18)]}, sz=0); w = north(394, 486, 234, 7); door(0, 234)
    ground([(349, 212, 531, 257)], 7, edge=False); steps(349, 531, 256, 272, 7, 0); ground([(349, 271, 531, 304), (380, 304, 500, 368), (349, 362, 531, 464)], 0, [(430, 450)], edge=False); G.name('kerbs'); [kerb(q, 0) for q in ([(346, 464), (429, 464)], [(451, 464), (534, 464)])]; wayout(440, 464)
    for x in (376, 504):                                                                                             # two stairs up to the north
        G.name('doors'); doorway_(north(x-8, x+8, 218, 7), .6, 15.4, 36); up_north(x, 16, 152, 216, 19, 7, 83, 4, 1.1e4)
    for k, x, s in ((1, 360, 1), (2, 520, -1)):                                                                       # and two doors to the west and the east
        a, b = (348, 381) if s > 0 else (499, 532); G.name('walls'); f = north(a, b, 362, 0); q = [hole(k, a)]; blocks_(f, 5, 44, q, thick=6); band(f, 0, 3.6, -1, 2.6, PALE, 14, q); band(f, 3.6, 5.4, -1, 1.6, PALE, 19, q); band(f, 44, 48, -7, 2.4, PALE, 11); g = Face(P(381, 362, 0), P(381, 306, 0)) if s > 0 else Face(P(499, 306, 0), P(499, 362, 0)); blocks_(g, 5, 44, thick=6); band(g, 0, 3.6, -1, 2.6, PALE, 14); band(g, 3.6, 5.4, -1, 1.6, PALE, 19); band(g, 44, 48, -7, 2.4, PALE, 11); door(k, 362, L=22, glow_=.8e4)
    G.name('walls'); flank((348, 462), (348, 362), 0, 50, full=.1); flank((532, 362), (532, 462), 0, 50, full=.1); G.name('columns'); [drums(x, 232, 7, 62, 6.6) for x in (393, 487)]; [drums(x, 359.6, 0, 56, 6.4) for x in (377, 503)]
    for i, (x, y) in enumerate((x, y) for x in (408, 472) for y in (295, 343, 391)): G.name('armour %d' % i); suit_of_armour(x, y, 0)
    carpet([(417, 272, 463, 461)], 0, open_=[(417, 256, 463, 272), (424, 461, 456, 480)]); stair_carpet(420, 460, 256, 272, 7, 0); carpet([(420, 242, 460, 256)], 7, open_=[(420, 256, 460, 272), (424, 230, 456, 242)]); G.name('lights'); torch(w, 16, 46, 3.0e4); torch(w, 76, 46, 3.0e4); [torch(north(x-8, x+8, 367.6, 0), 8, 40, 1.7e4) for x in (377, 503)]
    finish_(plan, [('terra_front', 27, 20, 0), ('locke_front', 23, 25, 0), ('locke_up', 31, 11, 0), ('terra_front', 27, 26, 0), ('locke_front', 30, 15, 0)])

# ---- two small rooms with provisions
def store(x0, y=190):
    x1 = x0+56; back([(x0, y), (x1, y)], 0, 292, 292); ground([(x0+1, y-5, x1-1, 304)], 0, [(x0+17.5, x0+38.5)]); wayout(x0+28, 304); G.name('lights'); torch(north(x0, x1, y, 0), 30, 50, 2.8e4); return north(x0, x1, y, 0)
def shopwest():
    w = store(140, 186); G.name('chest'); strongbox(184, 198.6, 0, 1, 2); G.name('wares'); [crate_at(*q) for q in ((151.4, 199.4, 0, 13.4, 13, 12.4, .02), (167, 199.4, 0, 13.4, 13, 12, -.03), (152.4, 198.6, 12.8, 11.6, 11, 10, .12))]; G.name('arms'); crossed(w, 46.4, 50); kite(w, 10, 48, 13, BLUE); G.name('barrel'); arms_barrel(151, 232)
    finish_(plan, [('terra_front', 10, 14, 0), ('locke_front', 11, 16, 0), ('locke_up', 9, 17, 0)])
def shopeast():
    w = store(684, 186); G.name('chest 1'); strongbox(696, 198.6, 0, 1, 2); G.name('chest 2'); strongbox(712, 198.6, 0, 3, 4); G.name('wares'); crate_at(729.6, 199.4, 0, 13, 13, 12.2, .03); crate_at(729, 198.8, 12.6, 11, 11, 9.6, -.1); G.name('shelves'); shelf(w, 3, 24, 44); potions(w, 4, 23, 44); shelf(w, 3, 24, 32); [jar(w.p(u, 32, 2.6), 2, 6, k, .6) for u, k in ((6, BRICK), (11, GREEN), (16, LINEN), (21, BRICK))]; G.name('chair'); chair(730.6, 248, 0, math.pi/2)
    finish_(plan, [('terra_front', 44, 14, 0), ('locke_front', 43, 16, 0), ('locke_up', 45, 17, 0)])

# ---- the throne room
def throne_(x, y, z):                                                                                                     # carved stone with blue cushions, taller than whoever sits on it
    a = At(x, y, z); B = a.box; B(-7.4, 7.4, -5.6, 5.2, 0, 1.6, PALE, .4, .5); B(-6.4, 6.4, -4.4, 4.6, 1.6, 7.2, PALE, .5, .65); B(-5.2, 5.2, -4.8, 2.4, 7.2, 8.8, BLUE, .7, .5)
    B(-6., 6., 2.4, 4.8, 7.2, 30, PALE, .6, .6); B(-4.6, 4.6, 1.9, 2.6, 9.4, 26.4, BLUE, .4, .55)
    for s in (-1, 1): B(s*6.4-.9, s*6.4+.9, -4.6, 4.4, 7.2, 14.4, PALE, .5, .7); B(s*6.4-1.2, s*6.4+1.2, -5.2, 4., 14.4, 15.8, GOLD, .5, .6); lathe(P(x+s*6.6, y-3.8, z+26), [(0, 0), (1.3, 0), (1.3, 4), (1.9, 5), (1.5, 6.4), (.4, 8.8), (0, 9)], PALE, 12, tone=.85); ball(P(x+s*6.4, y+4.8, z+16.6), 1.5, BRASS, .9)
    f = north(x-6, x+6, y-2.2, z); ring(f, 6, 30.4, 0, 5., -1.2, 1.2, PALE, .8, 24, 0., math.pi); lathe(f.p(6, 31.6, 1.2), [(2.1, 0), (1.9, .7), (0, 1.2)], RED, 14, f.n, 1.); ring(f, 6, 31.6, 2., 2.7, 1., 1.9, GOLD, .8, 18); [f.box(a_-.4, a_+.4, 10, 26, .1, .9, GOLD, .2, .7) for a_ in (1.2, 10.8)]
def crossed(f, u, v):                                                                                                     # two swords behind a shield
    sword(f, u-6.4, v-7, 21, 52, 1.5, 1.); sword(f, u+6.4, v-7, 21, 128, 1.5, 1.8); shield(f, u, v+1, 5.6, BLUE, 2.6)
def throne():
    h = 96.; back([(1532, 634), (1748, 634)], 10, 852, 852, h=h-10, sz=0); w = north(1532, 1748, 634, 10); G.name('columns'); [drums(x, 727, 0, 84, 6.8) for x in (1544, 1592, 1688, 1736)]; [drums(x, 644, 10, 80, 6.4) for x in (1608, 1672)]; [pilaster(w, u, h-23, 6.) for u in (21, 195)]
    ground([(1533, 628, 1747, 689), (1533, 689, 1617, 705), (1663, 689, 1747, 705)], 10, edge=False); ground([(1533, 700, 1747, 864), (1552, 864, 1728, 880), (1568, 880, 1712, 896)], 0, [(1613, 1667)], ((SLAB, .84), (CLAY, .1), (WALL, .06)))
    steps(1616, 1664, 688, 704, 10, 0, 3); [steps(a, b, 704, 720, 10, 0, 3) for a, b in ((1600, 1616), (1664, 1680), (1533, 1584), (1696, 1747))]; steps_side(1611, 1617, 694, 718, 10, 0, 3); steps_side(1663, 1669, 694, 718, 0, 10, 3); G.name('steps'); [boxes(P(x, 712, 4.4), I3, (7.9, 8, 5.4), PALE, .5, .6) for x in (1592, 1688)]
    G.name('cloth'); [(tapestry(w, a, b, 20, 62), valance(w, a-1.5, b+1.5, 69, 7.5)) for a, b in ((81.5, 96.5), (119.5, 134.5), (29.5, 61), (155, 186.5))]; G.name('arms'); crossed(w, 108, 56)
    for a, b in ((1552, 1584), (1696, 1728)): f = north(a, b, 727, 0); G.name('cloth'); drapes(f, -1.4, 33.4, 1, 56, 0., .19); valance(f, -1, 33, 61, 10, .5); beam(f.p(-2, 62.6, .5), f.p(34, 62.6, .5), 2.2, 2.6, WOOD, tone=.5)
    G.name('columns'); [fluted(x, 808, 0, 66, 5.) for x in (1544, 1592, 1688, 1736)]; [fluted(x, 856, 0, 66, 5.) for x in (1544, 1592, 1688, 1736)]
    carpet([(1602, 704, 1678, 892), (1616, 892, 1664, 914)], 0, open_=[(1617, 690, 1663, 704), (1616, 914, 1664, 930)], tone=.5); stair_carpet(1620, 1660, 688, 704, 10, 0, 3); carpet([(1620, 668, 1660, 681)], 10, BLUE, .45, open_=[(1620, 681, 1660, 690)])
    wayout(1640, 896, 0, 25, 18); G.name('thrones'); throne_(1624, 660, 10); throne_(1656, 660, 10); G.name('lights'); wall_candles(w, 108, 31, 2.6e4); at_ = lambda x, y: north(x-8, x+8, y, 0)
    [torch(at_(x, 734.2), 8, 47, 3.4e4) for x in (1592, 1688)]; [torch(w, u, 46, 2.6e4) for u in (21, 195)]                            # few lights: the lower half of the hall stays dim
    finish_(plan, [('terra_front', 101, 46, 0), ('locke_front', 103, 45, 0), ('locke_up', 102, 50, 0), ('terra_front', 97, 47, 0), ('locke_front', 102, 42, 0)])

# ---- a landing below the roof
def landing():
    back([(1916, 170), (2036, 170)], 0, 232, 232, {0: [(52.4, 67.6, 0, 40)]}); w = north(1916, 2036, 170, 0); ground([(1917, 164, 2035, 212), (1936, 212, 2016, 240)], 0, edge=False); G.name('kerbs'); kerb([(1936, 240), (2016, 240)], 0); G.name('doors'); doorway_(w, 52.6, 67.4, 40); up_north(1976, 16, 132, 176, 22, 0, 74, 6, wall=170)
    for a, b, s in ((1920, 1936, 1), (2016, 2032, -1)):
        steps(a, b, 212, 252, 0, -30, 9); G.name('under'); e = 1936.6 if s > 0 else 2015.4; g = Face(P(e, 212, -30), P(e, 252, -30)) if s > 0 else Face(P(e, 252, -30), P(e, 212, -30)); blocks_(g, 0, 27, thick=3, span=lambda v: (0, 28) if s > 0 else (12, 40)); e = 1919 if s > 0 else 2033; g = Face(P(e, 252, -30), P(e, 212, -30)) if s > 0 else Face(P(e, 212, -30), P(e, 252, -30)); blocks_(g, 0, 27, thick=3); band(g, 27, 30, -4, 1, PALE, 10); wayout((a+b)/2, 252, -30, 7.6, 12)
    G.name('chest'); strongbox(1928, 184, 0, 1, 2); G.name('columns'); [drums(x, 182.6, 0, 66, 6.4) for x in (1945, 2007)]; lamps.extend([(P(1928, 262, 6), 1.2e4), (P(2024, 262, 6), 1.2e4)]); finish_(plan, [('terra_front', 123, 13, 0), ('locke_front', 121, 14, 0), ('locke_up', 123, 9, 0), ('terra_front', 126, 12, 0)], panes=[(1976, 170, 20, 7.4, 20)])

if plan.NAME in globals(): globals()[plan.NAME]()                                                                          # the rooms of the cellar are in cellar_scene.py
