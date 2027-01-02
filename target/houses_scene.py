"""Builds one of the shops and homes of Narshe; HOUSE in the environment says which.  blender -b --factory-startup --python houses_scene.py -- <work folder>   See house_build.sh
Every house: the row of walls at the back from left to right, side walls that step down, the floors with a sill along their front edge, then what stands inside.  X and Y are map units of the original map."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from furniture import *; import houses_plan as plan
Z, D = plan.UP, plan.DOWN; NIGHT = ((.20, .58, .76), 1.2); reseed(100+plan.H['n'])

# ---- what every house needs
def floors(rects, z=0., gaps=(), low=3.2, deep=5.):                                                                  # flagstones, and a sill where the wall towards us is cut away.  gaps: from x to x, for ways out and stairs
    G.name('floor'); [flags(*q, z) for q in rects]; G.name('sills'); xs = sorted({v for q in rects for v in (q[0], q[2])}); S = []
    for a, b in zip(xs, xs[1:]):
        y = [q[3] for q in rects if q[0] <= a and q[2] >= b]
        if y: S.append([a, b, max(y)]) if not S or S[-1][2] != max(y) or S[-1][1] != a else S[-1].__setitem__(1, b)
    for i, (a, b, y) in enumerate(S):
        x = a-2 if not i else a
        for g0, g1 in sorted(g for g in gaps if g[1] > a and g[0] < b)+[(b+(2 if i == len(S)-1 else 0),)*2]: sill([(x, y), (g0, y)], z, low, deep) if g0-x > 1 else None; x = g1
        if i+1 < len(S) and S[i+1][0] == b: sill([(b, y), (b, S[i+1][2])], z, low, deep)
def gap(c): return (c*16-4, c*16+20)
def way_out(c, r, z=0., mat=True):                                                                                   # to the street: two short posts, a worn threshold, a mat
    x, y = c*16+8, r*16; G.name('floor'); flags(x-10, y, x+10, y+17, z); G.name('sills')
    for q in (x-11, x+11): boxes(P(q, y+1.5, z+2), I3, (1.8, 2., 3.), WOOD, .4, .4); beam(P(q, y+2, z+1), P(q, y+17, z+1), 2.2, 3.2, COBBLE, tone=.6)
    boxes(P(x, y+18.4, z-.6), I3, (10.4, 1.8, 1.2), COBBLE, .4, .75)
    if mat: G.name('rugs'); doormat(x, y+7.4)
def back(pts, z, H, side_l, side_r, holes={}, **k):                                                                  # the walls at the back and both side walls; side_l, side_r: how far they come towards us
    G.name('walls'); run(pts, z, H, holes=holes, **k)
    if side_l: side((pts[0][0], side_l), pts[0], z, H)
    if side_r: side(pts[-1], (pts[-1][0], side_r), z, H)
def door_at(k, y, z=0.):                                                                                             # door number k of the plan in the wall at y: there twice, shut and open
    _, c, _, shut, open_ = plan.DOORS[k]; G.name('doors'); frame(north(c*16-1.6, c*16+17.6, y, z), 1.6, 17.6, 33); G.part = shut; leaf((c*16+.3, y+1), 0., 15.8, 32.8, z); G.part = open_; leaf((c*16+.2, y+.4), math.radians(90), 15.8, 32.8, z, (-1,)); G.part = 0
def passage(c, y, z=0.):                                                                                             # behind such a door: a short way into the dark
    a, b = c*16-2, c*16+18; G.name('floor'); flags(a, y-28, b, y, z); G.name('outside'); [courses(Face(P(*p, z), P(*q, z)), 0, 40, thick=2) for p, q in (((a, y-8.5), (a, y-28)), ((b, y-28), (b, y-8.5)))]
def steps(wall, left, right, top=62., n=8):                                                                          # from a door in the wall up to the room at the back; the dark on both sides
    x0, x1, ya, yb = plan.STAIRS[0]; G.name('steps')
    for j in range(n):
        y = yb-(yb-ya)*(j+.5)/n; z = Z*(j+1)/n; m = x0+R.uniform(5, 11)
        for a, b in ((x0-1.8, m), (m, x1+1.8)): boxes(P((a+b)/2, y-.2, z-3.3), I3, ((b-a)/2-.1, (yb-ya)/n/2+.5, 2.2), COBBLE, .4, R.uniform(.35, .75))
    e = wall-7; L = e-ya
    for s, a, b in ((1, (x0-3.6, e), (x0-3.6, ya)), (-1, (x1+3.6, ya), (x1+3.6, e))): courses(Face(P(*a, 0), P(*b, 0)), 0, 44, thick=2.5, span=lambda v, s=s: ((0, L) if v < 25 else (0, max(L-(v-25)*2, 1))) if s > 0 else ((0, L) if v < 25 else (min((v-25)*2, L-1), L)))
    fill(left, x0-2, ya, wall, Z, top); fill(x1+2, right, ya, wall, Z, top); black([P(x0-3, ya+18, 36), P(x1+3, ya+18, 36), P(x1+3, e, top), P(x0-3, e, top)])
    G.name('newels'); [lathe(P(x, ya+1.6, Z), [(0, 0), (1.3, 0), (1.3, 1), (.9, 1.5), (.9, 5), (1.3, 5.6), (1.1, 6.6), (0, 7.2)], WOOD, 10, tone=.7) for x in (x0-2.4, x1+2.4)]
def partition(x, y0, y1, H, h=5.2):                                                                                   # a wall between two seats that steps down towards us
    for j in range(round(H/h)):
        e = y0+(y1-y0)*(1-.72*j*h/H); y = y0-R.uniform(0, 5)
        while y < e-1: b = min(y+R.uniform(7, 11), e); b = e if e-b < 3 else b; boxes(P(x+R.uniform(-.2, .2), (y+b)/2, (j+.5)*h), I3, (3.6, (b-y)/2-.12, h/2-.12), COBBLE, .35, None, .4); y = b
    boxes(P(x, y1+1.2, 8), I3, (4.2, 1.3, 8.), WOOD, .35, .45)
def rugs(*q): G.name('rugs'); [rug(*v) for v in q]
def boxes_at(*q): G.name('crates'); [crate_at(*v) for v in q]
def lit(x, y, z, power): G.name('lantern'); storm_lantern(P(x, y, z)); lamps.append((P(x, y+8, z+9), power))
def end(cast, panes=()): finish(plan, NIGHT, list(panes), cast)

# ---- the house for beginners: the hall with its three doors, and the three rooms
def school():
    w = north(93, 387, 138); u = lambda x: x-93; back([(75, 154), (93, 138), (387, 138), (405, 154)], 0, 60, 225, 241, {1: [(u(c*16), u(c*16+16), 0, 33) for c in (7, 13, 22)]}); floors([(77, 140, 318, 224), (318, 140, 403, 240)], gaps=[gap(22)]); way_out(22, 15)
    for k, c in enumerate((22, 13, 7)): door_at(k, 138); passage(c, 138)
    G.name('lights'); lamps_on(w, u(168), 42, 4.6e4, True); lamps_on(w, u(264), 42, 4.6e4, True); lamps_on(w, u(337), 42, 4.2e4, True)
    G.name('boards'); blackboard(w, u(144), u(192), 17.6, 33); chart(w, u(241.5), 27, 15, 12); picture(w, u(291), 40, 13, 9)
    G.name('shelves'); shelf(w, u(272), u(304), 24); books(w, u(274), u(295), 24, 1.4, 4.2, (4, 6)); jar(w.p(u(300), 24, 2.8), 1.6, 5, BRASS, .7)
    G.name('counter'); top = counter([(264, 147), (264, 168), (312, 168), (312, 147)]); G.name('roses'); roses(P(312, 153, top)); G.name('wares'); book(P(286, 167.5, top), .15); ink(P(278, 166, top)); candle(P(299, 167, top), 3.6)
    G.name('cask'); cask(328, 152, full='water'); rugs((97, 146, 143, 190, 0, russet), (193, 146, 239, 190, 0, russet), (337, 146, 383, 190, 0, russet))
    end([('terra_front', 21, 11, 0), ('locke_front', 18, 9, 0), ('locke_up', 13, 10, 0), ('terra_up', 7, 12, 0)])
def lesson():
    k = plan.H['n']-2; w = north(75, 228, 138); back([(75, 138), (229, 138)], 0, 62, 257, 257, bare={0: [(83, 118)]}, holes={0: [(42, 60, 24, 44)]} if k == 1 else {}); G.name('timber'); corner_braces(w, 62); floors([(77, 134, 226, 256), (94, 256, 210, 272)], gaps=[gap(9)]); way_out(9, 17); panes = []
    G.name('chest'); strongbox(104, 151.5, 0, *plan.DOORS[0][3:]); G.name('desk'); top = desk(128.5, 151, 0, 29, 12); G.name('ontop'); book(P(128, 150, top), .05); ink(P(136.6, 153, top)); oil_lamp(P(118, 153, top), 2.6e4, .85, 4.5)
    G.name('bookcase'); bookcase(north(75, 229, 139.6), 84, 116, 46, 7.6, 5); G.name('chair'); armchair(200, 150); G.name('pot'); pot(216.4, 151.4); G.name('lights'); sconce(w, 77.5, 40, 3.2e4)
    if k == 0: G.name('boards'); blackboard(w, 27, 71, 19, 35)
    if k == 1: G.name('windows'); night_window(w, 51, 34, 9, 10); panes = [(126, 133.8, 34, 8.9, 9.9)]
    if k == 2: G.name('boards'); chart(w, 40, 31, 17, 13); picture(w, 62, 31, 13, 10)
    rugs((98, 160, 158, 208, 0, ochre, .75, 1.8)); end([('terra_front', 8, 11, 0), ('locke_front', 11, 12, 0), ('locke_up', 9, 15, 0)], panes)

# ---- the inn: the dormitory above, the way down behind the door, the counter and the seats by the stove
def inn():
    H = 62; up = [(75, 170), (108, 170), (111.5, 138), (159, 138), (162, 152), (174, 152), (177, 138), (224.5, 138), (228, 170), (293, 170)]; back(up, Z, H, 273, 257, plain=(1, 3, 5, 7), bare={2: [(13.5, 35.5)], 6: [(12.5, 33.5)], 8: [(12, 62)]}); floors([(77, 134, 226, 272), (226, 166, 290, 256)], Z, [(93, 115)], 2.4, 3.4)
    w = [north(a[0], b[0], a[1], Z) for a, b in zip(up, up[1:])]; G.name('timber'); corner_braces(w[2], H, 17, (1, 0)); corner_braces(w[6], H, 17, (0, 1)); corner_braces(w[0], H, 17, (1, 0)); corner_braces(w[8], H, 15, (0, 1))
    for i, (x, y) in enumerate(((136, 139.8), (200, 139.8), (136, 206.8), (200, 206.8))): G.name('bed %d' % i); q = (x-9.2, y, x+9.2, y+35.8, Z); bed(*q, 3+2*i); tucked(*q, 4+2*i)      # empty, and with a guest in it
    fireplace(265, 188, Z, H, 18, 41, power=-4.8e4); G.name('mantel'); f = north(244.5, 285.5, 188, Z); [candle(f.p(u, 24, -3), h) for u, h in ((4, 5.), (38, 3.6))]; jar(f.p(9, 24, -3), 1.8, 5, PAVING, .9)
    G.name('table'); table(248, 206.4, Z, 5.4, laid=2, small=True); G.name('chair'); chair(248, 218.1, Z, math.pi, LINEN); G.name('stand'); f = north(161.6, 174.4, 241, Z); drawers(f, .4, 12.4, 12, 8.4); jar(f.p(4, 13.2, 4.5), 1.8, 5.4, LINEN, .9); candle(f.p(9.4, 13.2, 4.5), 3)
    G.name('lights'); sconce(w[0], 20, 36, 2.6e4); lamps_on(w[4], 6, 38, 4.0e4, True); sconce(w[8], 8.5, 38, 2.4e4)
    rugs((146.5, 163, 189.5, 238, Z, ochre), (228.5, 197, 288, 228, Z, scarlet))
    lo = [(75, 346), (91, 346), (94, 318), (115, 318), (118, 312), (274, 312), (277, 346), (293, 346)]; back(lo, 0, H, 417, 417, {2: [(2, 18, 0, 33)]}, plain=(1, 3, 5)); floors([(77, 308, 291, 416), (126, 416, 210, 432), (142, 432, 194, 448)], gaps=[gap(10)]); way_out(10, 28); door_at(0, 318); steps(318, 93, 116); fill(116, 226, 272, 312, Z); fill(226, 277, 256, 312, Z); fill(76, 93, 272, 346, Z); fill(277, 292, 256, 346, Z)
    w = north(118, 274, 312); u = lambda x: x-118; G.name('walls'); partition(184.5, 312, 349, H)
    G.name('signs'); sign(w, u(166), 40, 'bed'); sign(w, u(203), 40, 'drink'); G.name('boards'); keys(w, u(146), 30); G.name('shelves'); shelf(w, u(156), u(178), 22); [mug(w.p(u(x), 22, 2.8), k) for x, k in ((159, BRASS), (163, PAINT), (167, BRASS))]; [bottle(w.p(u(x), 22, 2.8), .85, k) for x, k in ((171, GREEN), (175, RED))]
    G.name('lights'); sconce(w, u(126), 38, 3.4e4); sconce(w, u(247), 40, 3.0e4)
    G.name('counter'); top = counter([(120, 324), (120, 344), (178, 344)]); G.name('roses'); roses(P(120.5, 331, top)); G.name('wares'); till(149, 344, top, 0.); book(P(166, 343.5, top), -.1); ink(P(173, 342, top)); candle(P(136, 343, top), 3.4)
    G.name('stove'); stove(225, 328, 0, 15.8, 1, -1.5e4); G.name('chair'); armchair(200.5, 326); G.name('chair 2'); armchair(248, 326); G.name('plant'); fern(184, 377, 0, .95)
    rugs((127, 356, 177, 400, 0, ochre, .75, 1.8), (209, 341, 271, 366, 0, russet)); end([('terra_front', 10, 24, 0), ('locke_front', 10, 20, 0), ('locke_front', 14, 21, 0), ('terra_up', 6, 21, 0), ('terra_front', 10, 12, 0), ('locke_front', 16, 13, 0), ('locke_up', 6, 15, 0)])

# ---- the four shops
def weapons():
    H = 62; pts = [(75, 138), (141, 138), (146, 153), (190, 153), (195, 138), (245, 138)]; back(pts, 0, H, 241, 241, plain=(1, 3)); floors([(77, 134, 242, 240), (94, 240, 146, 256)], gaps=[gap(7), gap(13)]); way_out(7, 16); way_out(13, 15); a, m, b = north(75, 141, 138), north(146, 190, 153), north(195, 244, 138)
    G.name('stove'); stove(111, 149.4, 0, 11.4); G.name('stove 2'); stove(213, 149.4, 0, 11.4, -1); G.name('signs'); sign(a, 22, 39.5, 'sword'); G.name('arms'); shield(a, 55, 36, 6); sword(a, 55-7, 23, 17, 57, 1.2, .5); sword(a, 55+7, 23, 17, 123, 1.2, .7)
    [sword(m, 10+6*i, 23.5+(i % 2)*.8, 17.5+(i % 3)*2, 90, 1.3+.2*(i % 2)) for i in range(5)]; m.box(6, 38, 25.6, 26.8, .3, 1.2, WOOD, .25, .7); kite(b, 20, 35, 14); sword(b, 31, 28, 18, 90); kite(b, 42, 35, 14, RED)
    G.name('barrel'); arms_barrel(135, 149); G.name('barrel 2'); arms_barrel(184, 217); G.name('lights'); sconce(m, 3, 38, 3.4e4); sconce(m, 41, 38, 3.4e4)
    G.name('counter'); top = counter([(189, 184), (152, 184), (152, 238)]); G.name('wares'); helmet(P(181, 184, top)); till(167, 185, top, 0.); f = Face(P(151, 226, top+.1), P(151, 200, top+.1)); d = unit((.16, -1., 0)); c = P(152, 226, top+.5); beam(c, c+d*-0+unit((.1, 1., 0))*18, 1.3, .5, STEEL, tone=.8); beam(c+(-2.2, -.2, 0), c+(2.2, .2, 0), .9, .8, BRASS); beam(c, c+(-.35, -3.4, 0), .8, .8, RED)
    G.name('table'); table(104, 174.2, 0, 5.4, small=True); G.name('chair'); chair(104, 185.9, 0, math.pi, LINEN); G.name('chair 2'); armchair(86.6, 184, 0, math.pi/2)
    rugs((96, 210, 144, 238, 0, russet), (193, 162, 239, 208, 0, ochre)); end([('terra_front', 7, 13, 0), ('locke_front', 10, 12, 0), ('locke_up', 13, 13, 0), ('terra_front', 9, 10, 0)])
def smith():                                                                                                         # behind the weapon shop: an old man's room
    H = 62; pts = [(75, 153), (91, 153), (95, 138), (149.5, 138), (152.5, 153), (165, 153)]; back(pts, 0, H, 273, 273, {2: [(33, 49, 0, 33)]}, plain=(1, 3), bare={2: [(1, 31)]}); floors([(77, 134, 162, 272)]); door_at(0, 138); passage(8, 138); w = north(95, 149.5, 138)
    G.name('cabinet'); hutch(w, 2.6, 27.4, 36, 9.6); G.name('bed'); bed(110.8, 189.4, 129.2, 224.6, 0); G.name('barrel'); cask(152.4, 168); G.name('pot'); pot(152.6, 184); G.name('chair'); armchair(88, 191)
    G.name('lights'); sconce(north(152.5, 164, 153), 5.6, 37, 3.0e4); sconce(north(75, 91, 153), 7.4, 37, 2.6e4); G.name('arms'); sword(w, 42.6, 42, 13, 180, 1.)
    rugs((96, 164, 145, 238, 0, ochre, .75, 1.8)); end([('terra_front', 8, 10, 0), ('locke_up', 6, 15, 0), ('locke_front', 5, 12, 0)])
def relics():
    H = 62; pts = [(75, 158), (124, 158), (129, 138), (189, 138), (195, 152), (256.4, 152), (261, 170), (277, 170)]; back(pts, 0, H, 241, 241, plain=(1, 3), bare={0: [(16, 47)]}); a, m, b = north(75, 124, 158), north(129, 189, 138), north(195, 256.4, 152)
    floors([(77, 154, 162, 240), (162, 134, 190, 224), (190, 148, 274, 240), (206, 240, 258, 272)], gaps=[gap(8), gap(14)]); G.name('floor'); flags(129, 134, 162, 156, 0); G.name('sills'); [beam(P(x, 242, 1), P(x, 273, 1), 2.2, 3.2, COBBLE, tone=.6) for x in (125, 147)]; boxes(P(136, 274.4, -.6), I3, (10.4, 1.8, 1.2), COBBLE, .4, .75); G.name('floor'); flags(126, 240, 146, 273, 0); way_out(14, 17)
    G.name('cabinet'); hutch(a, 18.4, 45.6, 37, 9.8); G.name('plant'); fern(86, 169, 0, 1.); G.name('barrel'); cask(150, 150, full='apples'); G.name('stove'); stove(170.5, 149.4, 0, 11.4); G.name('lights'); sconce(north(129, 189, 138), 4.4, 40, 3.2e4); sconce(north(261, 277, 170), 7, 38, 3.4e4)
    G.name('table'); table(136, 190.2, 0, 5.4, small=True); G.name('chair'); chair(136, 201.9, 0, math.pi, LINEN); G.name('chair 2'); armchair(168.6, 199.4, 0, -math.pi/2)
    G.name('counter'); top = counter([(200, 159), (200, 184), (248, 184), (248, 159)]); G.name('signs'); sign(b, 30, 39.5, 'ring'); G.name('shelves'); shelf(b, 6, 21, 32); shelf(b, 39, 54, 32); potions(b, 7, 20, 32, 2.6, .85); jar(b.p(42.5, 32, 2.6), 1.7, 5, BRASS, .8); jar(b.p(50.5, 32, 2.6), 1.5, 4, PAVING, .9); ball(b.p(46.5, 33.6, 2.6), 1.5, RED, .95)
    G.name('wares')
    for x, y, k in ((213, 184, RED), (221, 185, GREEN), (229, 184, RED), (237, 185, PAVING)): cushion(P(x, y, top), 2.4, 1.9, 1.3, k, .8); lathe(P(x, y, top+1.5), [(.95, 0), (1.35, .1), (1.35, .6), (.95, .7)], BRASS, 14, tone=.95); ball(P(x, y+1.3, top+2.3), .5, (GREEN, RED, PAVING, RED)[int(x) % 4], 1., seg=6)
    till(200, 172, top, math.pi/2); candle(P(248, 170, top), 3.6)
    rugs((110, 180, 164, 226, 0, russet), (208, 226, 256, 254, 0, ochre)); end([('terra_front', 14, 13, 0), ('locke_front', 14, 10, 0), ('locke_up', 9, 13, 0), ('terra_front', 6, 12, 0)])
def items():
    H = 62; w = north(75, 164, 138); back([(75, 138), (165, 138)], 0, H, 257, 257); G.name('timber'); corner_braces(w, H, 17); floors([(77, 134, 162, 256)], gaps=[gap(7)]); way_out(7, 16)
    G.name('counter'); top = counter([(82, 184), (136, 184), (136, 147)]); G.name('roses'); roses(P(86.5, 184, top)); G.name('cask'); cask(87.6, 167.6, full='apples')
    G.name('signs'); sign(w, 44, 41, 'potion'); G.name('shelves'); shelf(w, 6, 33, 20); shelf(w, 20.5, 33, 31); shelf(w, 55, 78, 31); potions(w, 6.6, 32.4, 20); potions(w, 21, 32.6, 31, 2.6, .85); potions(w, 56, 77, 31, 2.6, 1.); potions(w, 37.5, 52, 14.6, 1.7, .8)
    G.name('wares'); f = north(100, 128, 184, top); [potions(f, 1+9*i, 7+9*i, 0, 0, .95) for i in range(2)]; till(136, 163, top, -math.pi/2)
    boxes_at((152.2, 150.4, 0, 13, 11, 10.4, .04), (152.6, 166, 0, 12, 10, 9.4, -.10), (152, 150, 10.5, 11, 9, 8, -.12)); G.name('lights'); sconce(w, 53.6, 37.5, 3.2e4); sconce(w, 14, 34.6, 2.8e4)
    rugs((97, 196, 143, 238, 0, russet)); end([('terra_front', 7, 13, 0), ('locke_front', 7, 10, 0), ('locke_up', 9, 12, 0)])
def armour():
    H = 62; pts = [(75, 138), (160.4, 138), (163, 160), (245, 160)]; back(pts, 0, H, 289, 241, plain=(1,), bare={2: [(0, 44)]}); a, b = north(75, 160.4, 138), north(163, 245, 160); floors([(77, 134, 162, 288), (162, 156, 242, 240)], gaps=[gap(7), gap(12)]); way_out(7, 18); way_out(12, 15)
    fireplace(184.4, 172.4, 0, H, 12.4, 40, power=-5.0e4); G.name('mantel'); f = north(164.4, 204.4, 172.4); helmet(f.p(6, 24, -1.6), .8); candle(f.p(34, 24, -1.6), 4.6); candle(f.p(37.4, 24, -1.6), 3.2); G.name('clock'); grandfather_clock(221, 167.6, 0); G.name('plant'); fern(235.4, 169.4, 0, .85)
    G.name('counter'); top = counter([(88, 147), (88, 184), (152, 184), (152, 147)]); G.name('roses'); roses(P(152, 154, top)); G.name('armour'); suit_of_armour(137.4, 149.6, 0); G.name('wares'); till(103, 184, top, 0.); helmet(P(121, 184, top)); f = north(130, 150, 184, top); shield(f, 9, 4.4, 4.2, PAVING, 1.); boxes(P(139, 181.6, top+2.2), turned(0), (.5, 1.4, 2.2), WOOD, .2, .5)
    G.name('signs'); sign(a, 44, 40, 'shield'); G.name('arms'); shield(a, 13, 33, 6.4); kite(a, 29, 33, 14, RED); kite(a, 72, 31, 14, PAVING); G.name('lights'); lamps_on(b, 42.6, 41, 5.0e4, True); sconce(a, 4.6, 40, 2.6e4); sconce(a, 57.6, 40, 2.6e4)
    rugs((97, 212, 143, 266, 0, russet), (177, 195, 224, 226, 0, russet)); end([('terra_front', 7, 13, 0), ('locke_front', 7, 10, 0), ('locke_up', 12, 13, 0), ('terra_front', 13, 11, 0), ('locke_front', 6, 16, 0)])

# ---- the elder's house: the great hall, and his library up the steps
def elder():
    H = 62; pts = [(75, 161), (124.4, 161), (129.4, 146), (229, 146)]; G.name('walls'); run(pts, 0, H, plain=(1,), bare={0: [(1, 49)], 2: [(13, 97)]}); side((75, 305), (75, 161), 0, H); f = Face(P(229, 146, 0), P(229, 251, 0)); courses(f, 0, 60, thick=3.5); panels(f, 14, 107); G.name('walls'); run([(229, 251), (293, 251)], 0, H, holes={0: [(27, 43, 0, 33)]}); side((293, 251), (293, 305), 0, H)
    floors([(77, 142, 226, 304), (226, 250, 291, 304), (158, 304, 242, 320), (174, 320, 226, 352)], gaps=[gap(12)]); way_out(12, 22); door_at(0, 251); steps(251, 235, 295); black([P(230, 136, 60), P(235, 136, 60), P(235, 245, 58), P(230, 245, 58)])
    lib = [(235, 146), (325, 146)]; back(lib, Z, H, 209, 209, bare={0: [(3, 37)]}, holes={0: [(50, 72, 25.6, 44.4)]}); floors([(238, 142, 322, 208)], Z, [(253, 275)], 2.4, 3.4); w = north(236, 324, 146, Z); G.name('bookcase'); bookcase(north(236, 324, 147.6, Z), 4, 36, 46, 7.6, 5); G.name('windows'); night_window(w, 60, 35, 11, 9.4); beam(w.p(44, 47.6, 3.4), w.p(76, 47.6, 3.4), .8, .8, BRASS); curtain(w, 44.6, 50, 20, 47.6, RED, 3.4, -1); curtain(w, 70, 75.4, 20, 47.6, RED, 3.4, 1)
    G.name('desk'); top = desk(296, 155.8, Z, 30, 12); G.name('ontop'); book(P(297, 155, top)); ink(P(304, 158, top)); oil_lamp(P(285.6, 157.8, top), 3.4e4, .85, 4.5)
    a, m = north(75, 124.4, 161), north(129.4, 229, 146); fireplace(184, 156, 0, H, 10, 42); G.name('mantel'); f = north(163, 205, 156); [candle(f.p(u, 24, -1.5), h) for u, h in ((3.4, 6.), (7, 4.), (38, 5.))]; jar(f.p(33, 24, -1.6), 2., 5.6, BRASS, .7); G.name('arms'); shield(north(173, 195, 149), 11, 51, 6.6); G.name('armour'); suit_of_armour(152, 153.8, 0); G.name('armour 2'); suit_of_armour(216, 153.8, 0)
    G.name('cabinet'); hutch(a, 4, 32, 38, 10); G.name('clock'); grandfather_clock(116.6, 169, 0); G.name('table'); table(104, 207.2, 0, 5.4, laid=2, small=True); G.name('chair'); chair(104, 221, 0, math.pi, None, 21); G.name('chair 2'); armchair(86.6, 217, 0, math.pi/2)
    G.name('lights'); sconce(m, 6.4, 40, 3.2e4); sconce(m, 92, 42, 2.8e4); sconce(north(229, 293, 251), 11, 37, 3.4e4)
    rugs((130, 178, 206, 256, 0, great, .75, 2.2), (241, 262, 288, 285, 0, russet), (246, 164, 314, 200, Z, scarlet)); end([('terra_front', 10, 13, 0), ('locke_front', 8, 16, 0), ('locke_up', 16, 16, 0), ('terra_front', 17, 11, 0), ('locke_front', 7, 12, 0), ('terra_up', 12, 19, 0)], [(296, 141.8, Z+35, 10.9, 9.3)])

# ---- the old man's house: the living room above, and down the stairs where he sleeps
def oldman():
    H = 60; pts = [(75, 170), (154, 170), (158, 146), (243, 146), (246, 170), (261, 170)]; back(pts, 0, H, 225, 258, plain=(1, 3), bare={2: [(0, 84)]}); a, w = north(75, 154, 170), north(158, 243, 146); G.name('timber'); corner_braces(a, H, 17, (1, 0)); floors([(77, 166, 154.6, 224)], gaps=[gap(7)]); way_out(7, 14)
    G.name('floor'); flags(154.6, 142, 259, 235.6, 0); flags(151, 224.4, 154.6, 235.6, 0); flags(222, 236, 259, 257, 0); fireplace(216, 156, 0, H, 10, 40, power=-5.0e4); G.name('mantel'); f = north(196, 236, 156); [candle(f.p(u, 24, -1.6), h) for u, h in ((4, 4.6), (35, 5.6))]; boxes(f.p(9.6, 24.8, -1.8), turned(.2), (2.4, 1.7, .8), GREEN, .2, .6); picture(north(206, 226, 149), 10, 49, 13, 9)
    G.name('clock'); grandfather_clock(167.4, 153.8, 0); G.name('armour'); suit_of_armour(184.4, 154, 0); G.name('table'); table(200, 191.6, 0, 5.4, laid=2, small=True); G.name('chair'); chair(200, 206, 0, math.pi, None, 20); G.name('chair 2'); armchair(216.4, 198, 0, -math.pi/2)
    G.name('lights'); sconce(a, 48, 38, 3.4e4); lamps_on(w, 36, 45, 3.6e4, True); rugs((92, 178, 148, 214, 0, ochre), (163, 166, 237, 226, 0, russet, .8, 1.8))
    # half a floor lower: the stairs come down along the wall, from the landing to the left; his books stand below the landing.  y is the real place here, 48 less than in the original
    G.name('walls'); f = Face(P(151, 237, D), P(224, 237, D)); courses(f, 0, 30.4, thick=3); panels(f, .3, 31); side((151, 368), (151, 237), D, 31, full=.3); side((261, 258), (261, 368), D, 31, full=.3); courses(Face(P(222, 258, D), P(261, 258, D)), 0, 30.4, thick=3)
    G.name('landing'); beam(P(150.6, 236.6, -1.8), P(222, 236.6, -1.8), 3., 3.4, tone=.6); beam(P(222, 257.4, -1.8), P(260, 257.4, -1.8), 3., 3.4, tone=.6)
    G.name('steps'); staircase((184.4, 248.4), (224, 248.4), D, 0, 15, 10)
    for i in range(12): t = (i+.5)/12; h = -D*t-1.2; boxes(P(184.4+39.6*t, 256.5, D+h/2), I3, (1.55, .5, max(h/2, .4)), WOOD, .2, R.uniform(.15, .45))
    G.name('newels'); railing([P(157, 234.4, 0), P(221, 234.4, 0)], ends=(1, 1)); railing([P(258.6, 256.2, 0), P(222.4, 256.2, 0)], ends=(0, 1)); railing([P(222.4, 256.4, 0), P(186, 256.4, D)], ends=(0, 1), step=4.4)
    floors([(153, 237, 260, 368)], D); G.name('bookcase'); bookcase(north(222, 261, 259.4, D), 4.4, 35, 29, 7.6, 4); G.name('chair 3'); armchair(250.4, 277, D); G.name('pile')
    for i, (k, t) in enumerate(((RED, .5), (GREEN, .6), (PAINT, .2), (RED, .3), (GREEN, .3))): boxes(P(232.6+R.uniform(-.5, .5), 275+R.uniform(-.4, .4), D+.9+1.7*i), turned(R.uniform(-.35, .35)), (3.6-.3*i, 2.7-.2*i, .8), k, .2, t)
    G.name('cask'); cask(214.4, 264.4, D); boxes_at((200.6, 264.2, D, 12, 9.4, 9, .06), (187.4, 264.4, D, 8.6, 8, 7, -.14)); G.name('bed'); bed(222.8, 302.4, 241.2, 337.6, D); G.name('table 2'); table(200, 344, D, 5.4, laid=1)
    G.name('ontop'); oil_lamp(P(203.4, 342, D+11.3), 2.6e4, .8, 5.); G.name('lamp'); oil_lamp(P(202.4, 264, D+9.2), 3.4e4, .85, 5.); rugs((207, 291, 256, 342, D, ochre, .75, 1.8))
    end([('terra_front', 11, 12, 0), ('locke_front', 7, 12, 0), ('locke_front', 12, 17, 0), ('locke_front', 10, 20, 0), ('terra_front', 12, 22, 0), ('terra_up', 15, 13, 0)])

# ---- the treasure house: locked, dark, one window
def treasure():
    H = 62; pts = [(75, 154), (107, 154), (111, 138), (161, 138), (165, 154), (197, 154)]; back(pts, 0, H, 273, 273, plain=(1, 3), bare={0: [(1, 30)], 4: [(1, 30)]}, holes={2: [(17, 33, 26, 46)]}); a, m, b = north(75, 107, 154), north(111, 161, 138), north(165, 196, 154); G.name('timber'); corner_braces(a, H, 15, (1, 0)); corner_braces(b, H, 15, (0, 1)); floors([(77, 134, 194, 272), (126, 272, 178, 288), (126, 288, 162, 304)], gaps=[gap(8)]); way_out(8, 19)
    for i, (w, c, r, s, o) in enumerate(plan.DOORS): G.name('chest %d' % i); strongbox(c*16+8, r*16+(8 if w == 'chest' else 16), 0, s, o)
    G.name('armour'); suit_of_armour(87.6, 163.6, 0); G.name('barrel'); cask(87.6, 183.6); G.name('pot'); pot(87.4, 216); G.name('clock'); grandfather_clock(167.6+4.6, 161.8, 0); G.name('windows'); night_window(m, 25, 36, 8, 10)
    boxes_at((187, 165, 0, 11, 11, 10, .03), (185.4, 181, 0, 12, 11, 10, -.05), (186.6, 165.6, 10.1, 9.6, 9, 8, .12), (119.6, 233, 0, 12, 11, 10, .05), (104, 247, 0, 11.6, 11, 9.4, -.04), (104, 263, 0, 11.6, 11, 10, .05), (119.4, 263.4, 0, 11.6, 10.6, 9.4, -.05), (104.4, 262.6, 10.1, 9, 8, 7, .3), (152.6, 248, 0, 11.6, 11, 10, .04), (167.8, 248, 0, 11.4, 11, 9, -.03), (152.6, 263.8, 0, 11.6, 10.6, 9, -.04), (167.6, 263.6, 0, 11.4, 10.6, 10, .06), (153, 247.6, 10.1, 9.4, 8.6, 7.4, -.2))
    lit(185.4, 181, 10.1, 3.6e4); lit(119.6, 233, 10.1, 3.4e4); end([('terra_front', 8, 12, 0), ('locke_front', 10, 11, 0), ('locke_up', 8, 16, 0)], [(136, 133.8, 36, 7.9, 9.9)])

G.name('floor'); {'lesson1': lesson, 'lesson2': lesson, 'lesson3': lesson}.get(plan.NAME, globals().get(plan.NAME))()
