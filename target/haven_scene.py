"""Builds one of the rooms behind the doors of South Figaro; HOUSE in the environment says which (haven_stable, haven_inn ...).  blender -b --factory-startup --python haven_scene.py -- <work folder>   See house_build.sh
Every room: the row of walls at the back from left to right, side walls that run down towards us, the floors with a low sill along their front edge, then what stands inside.  X and Y are map units of the original map.
The day comes in through real windows, two at most in a room; every lamp has somebody who lit it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from haven_kit import *; import haven_kit, haven_plan as plan
haven_kit.plan_ = plan; UP = plan.UP; reseed(300+plan.H['n'])
def back(pts, z, H, side_l, side_r, holes={}, sl={}, sr={}, **k):                                                    # the walls at the back and both side walls; side_l, side_r: how far they come towards us
    G.name('walls'); framed(pts, z, H, holes, **k)
    if side_l: flank((pts[0][0], side_l), pts[0], z, H, **sl)
    if side_r: flank(pts[-1], (pts[-1][0], side_r), z, H, **sr)
def cellar(pts, z, H, side_l, side_r, holes={}, kind=MUD, sl={}, sr={}, **k):                                        # the same of bricks or of old stone
    G.name('walls'); laid(pts, z, H, kind, holes, **k)
    if side_l: flank((pts[0][0], side_l), pts[0], z, H, kind=kind, **sl)
    if side_r: flank(pts[-1], (pts[-1][0], side_r), z, H, kind=kind, **sr)
def bed_for(i, c, r, z): q = (c*16-1.2, r*16-20.2, c*16+17.2, r*16+15.6, z); G.name('bed %d' % i); bed(*q, 2*i+1); tucked(*q, 2*i+2)      # empty, and with a guest in it
def put(name, what, *q, **k): G.name(name); return what(*q, **k)

# ---- the stable beside the gate: bricks, straw, and the one who hires out the birds
def stable():
    H = 66; w = north(59, 181, 122); cellar([(59, 122), (181, 122)], 0, H, 287, 287, {0: [pane_hole(61, 43, 11, 9)]}); G.name('windows'); day_window(w, 61, 43, 11, 9, bars=True)
    floors([(61, 118, 179, 288)], 0, [gap(6, 8)], 'yard'); way_out(6, 18, 0, 8, 'yard', False); heap_straw(62, 124, 178, 206, .1, 2.6, 1500)
    G.name('pail'); pail(136, 135); pail(147.6, 134.4, 0, 3.5, 6.); G.name('fence'); wattle(61, 95, 200.6); G.name('fence 2'); wattle(145, 179, 200.6); G.name('bales'); bale(167, 129., 0, 15, 7., 8.4); bale(167.4, 129., 8.5, 13, 6.6, 7.6, .06)
    G.name('boards'); peg_rail(w, 84, 112, 34); [beam(w.p(u, 33, 2.6), w.p(u+2.4, 20, 2.2), .5, .5, BRICK, tone=.3) for u in (88, 96)]; [lathe(w.p(u, 22.6, 2.2), [(3., 0), (3.7, 0), (3.7, .8), (3., .8)], BRICK, 18, w.n, t) for u, t in ((92, .2), (104, .4))]
    G.name('counter'); top = counter([(61, 232), (88, 232), (88, 286)]); G.name('ontop'); book(P(87.6, 262, top), .2); G.name('lamp'); oil_lamp(P(69, 232, top), 2.6e4, .9, 6.); G.name('jug'); jug(168, 232, 0, 1.1, BRASS, .6); G.name('sacks'); sack(75, 280, 0, 4.2)
    end([('terra_front', 7, 15, 0), ('locke_front', 4, 16, 0), ('locke_up', 9, 10, 0)], [pane(w, 61, 43, 11, 9)])

# ---- the shop for relics, below the inn: its stairs run along the wall in two flights, and she sells from under them
def relics():
    H = 78; L = 59; w = north(L, 213, 140.6); u = lambda x: x-L; back([(L, 140.6), (213, 140.6)], 0, H, 271, 271, {0: [(u(61.6), u(79.4), 36, 69.4), pane_hole(u(186), 46, 10, 11)]}, sl=dict(full=.26), sr=dict(full=.16)); G.name('windows'); day_window(w, u(186), 46, 10, 11, RED)
    floors([(61, 139, 211, 272)], 0, [gap(8)]); way_out(8, 17); portal(w, u(70.5), 17.2, 32.8, 36, L=20)
    stairs(168, 142, 151, 0, 18, 17, under=0, posts=(1, 0)); landing(104, 142, 141, 159.4, 18); stairs(104, 78, 151, 18, 36, 17, under=0, posts=(0, 0)); landing(61, 78.5, 141, 159.4, 36); G.name('newels'); railing([P(141, 158.3, 18), P(104, 158.3, 18)], h=12.5); railing([P(78, 158.3, 36), P(62, 158.3, 36)], h=12.5, ends=(1, 0))
    G.name('under'); f = north(104, 141, 158.2); framed_wall(f, 15.4, (), 3., 18, 0, (0, 0), 0, top=False); f = north(61, 78, 158.2); framed_wall(f, 33.4, (), 5., 17, .5, (0, 0), 0, top=False); G.name('signs'); sign(north(104, 141, 156.4), 18.6, 8.2, 'ring', 12, 10)
    G.name('counter'); top = counter([(62, 198), (136, 198), (136, 168)]); G.name('roses'); roses(P(83, 197.6, top)); G.name('wares')
    for x, y, k in ((100, 198.5, RED), (109, 197.6, GREEN), (118, 198.5, PAVING)): cushion(P(x, y, top), 2.4, 1.9, 1.3, k, .8); lathe(P(x, y, top+1.5), [(.95, 0), (1.35, .1), (1.35, .6), (.95, .7)], BRASS, 14, tone=.95); ball(P(x, y+1.3, top+2.3), .5, (GREEN, RED, PAVING)[int(x) % 3], 1., seg=6)
    till(136, 181, top, math.pi/2); G.name('lights'); sconce(w, u(120), 56, 3.4e4); G.name('shelves'); shelf(w, u(147), u(168), 47); potions(w, u(148), u(167), 47, 2.6, .85)
    put('plant', fern, 203, 163, 0, .8); rugs((80, 208, 148, 262, 0, runner), (154, 196, 204, 240, 0, ochre, .8, 1.8))
    end([('terra_front', 9, 14, 0), ('locke_front', 7, 11, 0), ('locke_up', 7, 7, 0), ('terra_up', 11, 11, 0), ('locke_front', 5, 6, 0)], [pane(w, u(186), 46, 10, 11)])

# ---- the inn above it: six beds, a fire, the counter in the hall
def inn():
    H = 62; G.name('walls'); framed([(203, 122), (408, 122), (517, 122)], UP, H, {0: [pane_hole(109, 38, 10, 10), pane_hole(173, 38, 10, 10)], 1: [pane_hole(56, 38, 11, 10)]}); flank((203, 255), (203, 122), UP, H); partition(408, 122, 255, UP, H); flank((517, 122), (517, 255), UP, H)
    d, e = north(203, 408, 122, UP), north(408, 517, 122, UP); G.name('windows'); day_window(d, 109, 38, 10, 10, RED); day_window(d, 173, 38, 10, 10, RED, shut=True); day_window(e, 56, 38, 11, 10, GREEN)
    floors([(205, 118, 405, 256)], UP, [(268, 292)], low=2.4, deep=3.4); floors([(411, 118, 515, 256)], UP, [(428, 452)], low=2.4, deep=3.4)
    for i, (c, r) in enumerate(((19, 9), (23, 9), (19, 13), (23, 13))): bed_for(i, c, r, UP)
    put('bed 9', bed, 449, 125.6, 479, 159.6, UP); fireplace(264, 140, UP, H, 18, 41, power=-4.6e4); G.name('mantel'); f = north(243.5, 284.5, 140, UP); [candle(f.p(x, 24, -3), h) for x, h in ((5, 5.), (36, 3.6))]; jar(f.p(10, 24, -3), 1.8, 5, PAVING, .9)
    put('pail', pail, 231.6, 135, UP); put('clock', grandfather_clock, 344, 126., UP); put('table', table, 248, 186, UP, 5.6, laid=2); put('chair', chair, 232.4, 186, UP, math.pi/2); put('chair 2', chair, 263.6, 186, UP, -math.pi/2); put('chair 3', chair, 248, 199.6, UP, math.pi)
    G.name('stand'); f = north(412.6, 427, 125., UP); drawers(f, .8, 13.4, 12, 9); G.name('roses'); roses(f.p(7, 13.3, 4.8)); put('table 2', table, 472, 218, UP, 5.6, laid=1); put('chair 4', chair, 456.6, 218, UP, math.pi/2); put('chair 5', chair, 487.4, 218, UP, -math.pi/2)
    rugs((288.5, 132, 401, 240, UP, ochre, .9, 1.8), (434, 132, 494, 176, UP, scarlet, .8, 1.8), (441, 196, 503, 240, UP, ochre, .8, 1.8))
    # where the stairs come up from the shop
    G.name('walls'); framed([(91, 188), (107, 172), (181, 172)], 0, H); flank((91, 366), (91, 188), 0, H, full=.30, end=.62); flank((181, 172), (181, 194), 0, H, full=.3, end=.95, low=12); well(132, 181, 172, 0, -39, 183, 1, 17, covered=False); w = north(107, 181, 172); down(132, 136, 162, 178, 183, 0, -24, -39, 17); G.name('lights'); sconce(w, 17, 38, 3.0e4); G.name('boards'); picture(w, 46, 34, 15, 11)
    paved([(93, 170, 133, 300)], 0); paved([(133, 176.4, 136, 192)], 0); G.name('sills'); front([(133.4, 192), (133.4, 299)], 0); front([(133, 192.6), (136.4, 192.6)], 0)
    # the hall
    P0 = [(133, 300), (177, 300), (183, 314.6), (217, 314.6), (223, 300), (501, 300), (517, 316)]; G.name('walls'); framed(P0, 0, H, {4: [hole(0, 223), hole(1, 223)]}); flank((517, 316), (517, 367), 0, H, full=.25); m = north(223, 501, 300); q = north(183, 217, 314.6)
    floors([(93, 300, 515, 368), (286, 368, 402, 384)], 0, [gap(27)]); way_out(27, 23, 0, mat=False); [door_at(k, 300, real=True) for k in (0, 1)]; [climb(a, b, 256, 300, 0, UP) for a, b in ((272, 288), (432, 448))]; [fill(a, b, 256, 300, UP) for a, b in ((204, 269), (291, 429), (451, 516))]
    G.name('signs'); sign(q, 17, 41, 'bed'); G.name('lights'); sconce(q, 4.5, 42, 2.8e4); G.name('counter'); top = counter([(312, 303), (312, 328), (376, 328), (376, 303)]); G.name('roses'); roses(P(368, 328, top)); G.name('wares'); till(328, 328, top, 0.); book(P(344, 327.5, top), -.1); ink(P(351, 326, top)); G.name('lamp'); oil_lamp(P(312.4, 312, top), 3.2e4, .9, 6.)
    G.name('boards'); keys(m, 344-223, 31, 6); G.name('shelves'); shelf(m, 318-223, 336-223, 43); books(m, 320-223, 334-223, 43, 1.4, 4.2, (4, 6)); G.name('boards 2'); sea_chart(m, 405-223, 35.5, 30, 20); picture(north(133, 177, 300), 22, 34, 15, 11); put('plant', fern, 200, 359, 0, .95)
    rugs((256, 312, 304, 350, 0, ochre, .8, 1.8), (416, 312, 464, 350, 0, ochre, .8, 1.8)); end([('terra_front', 17, 20, 0), ('locke_front', 21, 19, 0), ('terra_front', 21, 12, 0), ('locke_front', 29, 11, 0), ('locke_up', 7, 14, 0), ('terra_up', 27, 17, 0), ('locke_front', 9, 12, 0)], [pane(d, 109, 38, 10, 10), pane(e, 56, 38, 11, 10)], .5)

# ---- the pub: one floor above the quay, so its front door is down a flight of stairs; another goes down to the vintner's cellar
def pub():
    H = 66; D = -34; pts = [(75, 154), (90, 138), (164, 138), (171, 124), (197, 124), (204, 138), (341, 138), (357, 154)]; back(pts, 0, H, 271, 271, {3: [hole(0, 171)], 5: [pane_hole(28, 42, 9, 11)]}, sl=dict(full=.30), sr=dict(full=.30)); a, m = north(90, 164, 138), north(204, 341, 138); G.name('windows'); day_window(m, 28, 42, 9, 11, GREEN)
    floors([(77, 120, 355, 224)], 0, kind='slab', gaps=[(77, 355)]); paved([(77, 224, 104, 240), (77, 240, 98, 272), (200, 224, 249, 241), (296, 224, 355, 240), (304, 240, 355, 272)], 0, 'slab'); G.name('sills'); front([(75, 272), (98, 272)], 0); front([(304, 272), (357, 272)], 0); front([(200, 241.6), (249, 241.6)], 0, deep=3.)
    door_at(0, 124, L=20.); G.name('signs'); sign(north(171, 197, 124), 13, 45, 'bed', 12, 10); sign(a, 46, 43, 'drink'); sign(m, 110, 43, 'drink'); G.name('cabinet'); hutch(proud(a, 2.), 3, 29, 38, 9.)
    fireplace(264, 148, 0, H, 10, 42); G.name('mantel'); f = north(243, 285, 148); [bottle(f.p(u, 24, -1.5), .9, k) for u, k in ((4, GREEN), (7.4, RED))]; candle(f.p(37, 24, -1.5), 4.6); put('music', musicbox, 303.6, 147.4); put('armchair', armchair, 232, 148)
    for i, (x, y, l) in enumerate(((136, 167, 1), (168, 199, 1), (216, 166, 1), (264, 199, 1), (232, 232.6, 1))): put('table %d' % i, table, x, y, 0, 5.2, laid=l)
    for i, (x, y, t) in enumerate(((151, 167.6, -1), (183.4, 199.6, -1), (216, 181.6, 2), (279.4, 199.6, -1), (248.4, 199.6, 1), (217, 233, 1))): put('chair %d' % i, chair, x, y, 0, t*math.pi/2, (GREEN, RED, LINEN)[i % 3])
    G.name('counter'); top = counter([(328, 144), (328, 198), (353.6, 198)]); G.name('wares'); [mug(P(x, y, top), k) for x, y, k in ((329, 160, BRASS), (326.6, 166, PAINT), (329, 186, BRASS))]; [bottle(P(x, y, top), .9, k) for x, y, k in ((327, 152, GREEN), (343, 198, RED), (347, 199, GREEN))]; G.name('lamp'); oil_lamp(P(328, 176, top), 3.0e4, .9, 6.); G.name('shelves'); shelf(m, 118, 135, 26); [bottle(m.p(u, 26, 2.6), .9, k) for u, k in ((121, GREEN), (124.4, RED), (128, GREEN), (131.6, PAINT))]
    # the two stairwells
    G.name('newels'); railing([P(110, 224.6, 0), P(198.6, 224.6, 0), P(198.6, 240, 0)]); railing([P(250.4, 240, 0), P(250.4, 224.6, 0), P(290, 224.6, 0)]); stairs(104, 146, 232.6, 0, D, under=D); down(304, 296, 264, 251, 232.6, 0, -29, -41)
    beneath(98, 200, 221.4, 0, 34); well(250.4, 304, 221.4, 0, -41, 232.6, -1, covered=False); G.name('under'); f = Face(P(98, 271, D), P(98, 240.6, D)); courses(f, 0, 30.6, thick=3, kind=MUD, **BOND[MUD]); G.name('walls'); flank((107.4, 319), (107.4, 241), D, 32, kind=MUD, deep=5.); flank((197, 224), (197, 319), D, 32, kind=MUD, deep=5., full=.18)
    floors([(109, 240, 195, 320)], D, [gap(9)], 'slab'); paved([(146, 220, 195, 240)], D, 'slab'); way_out(9, 20, D, mat=False); G.name('lights'); sconce(north(98, 200, 221.4, D), 78, 28, 3.0e4); put('cask', cask, 119, 250, D)
    rugs((92, 152, 142, 186, 0, ochre, .8, 1.8), (118, 270, 186, 312, D, russet)); end([('terra_front', 11, 11, 0), ('locke_front', 21, 11, 0), ('locke_up', 8, 15, 0), ('terra_front', 10, 20, 0), ('locke_front', 15, 10, 0), ('terra_up', 17, 15, 0)], [pane(m, 28, 42, 9, 11)])

# ---- the vintner: where he sleeps, and below it where the wine is made
def vintner():
    H = 62; pts = [(59, 138), (76, 138), (80, 122), (176, 122), (180, 138), (197, 138)]; G.name('walls'); framed(pts, UP, H, {2: [pane_hole(72, 45, 8, 8)]}); flank((59, 239), (59, 138), UP, H); flank((197, 138), (197, 239), UP, H); w = north(80, 176, 122, UP); G.name('windows'); day_window(w, 72, 45, 8, 8, RED)
    floors([(61, 118, 195, 240)], UP, [gap(5)], low=2.4, deep=3.4); G.name('bookcase'); bookcase(north(80, 176, 123.8, UP), 16.6, 47.4, 40, 8., 4); bed_for(0, 9, 9, UP); put('jug', jug, 185, 151, UP, .9, BRASS, .6); put('pail', pail, 185, 168, UP)
    put('table', table, 104, 181.4, UP, 5.6, laid=0); G.name('ontop'); G.part = 9; bottle(P(102, 180, UP+11.3), 1.1, GREEN, .9); G.part = 0; plate(P(106.4, 183, UP+11.3)); mug(P(101.4, 184.4, UP+11.3)); candle(P(105.4, 178, UP+11.3), 3.2, .5, True); lamps.append((P(105, 183.4, UP+21), 1.3e4)); put('chair', stool, 104.6, 189.6, UP, 6.4, 2.8)
    crates((152, 213, UP, 13, 11, 10, .05), (168, 214, UP, 13, 11, 9, -.06), (153.4, 212.4, UP+10.1, 10, 9, 8, -.12)); put('armchair', armchair, 185, 214, UP)
    rugs((84.6, 156, 127, 206, UP, scarlet, .75, 1.8), (131, 146, 178, 198, UP, ochre, .8, 1.8))
    # the cellar
    C = 60; G.name('walls'); laid([(59, 284), (152, 284)], 0, C, MUD, {0: [hole(0, 59)]}); laid([(152, 284), (197, 284)], 0, 78, MUD, {0: [(10.6, 27.4, 30, 67.4)]}, posts=False); flank((59, 399), (59, 284), 0, C, kind=MUD); flank((197, 284), (197, 399), 0, 78, kind=MUD, full=.14, end=.80)
    door_at(0, 284, real=True); climb(80, 96, 240, 284, 0, UP, 8, WOOD, 60, MUD); fill(60, 77, 240, 284, UP, 60); fill(99, 158, 240, 284, UP, 60); portal(north(152, 197, 284), 19, 16.4, 33, 34, L=18, wall=MUD)
    floors([(61, 280, 195, 400), (80, 400, 176, 416)], 0, kind='cellar'); stairs(120, 162, 296, 0, 34, 15.4, under=0, posts=(1, 0)); landing(162, 181, 288, 303.4, 34); G.name('newels'); railing([P(162, 302.4, 34), P(180, 302.4, 34)], h=12.5); G.name('under'); courses(north(162, 181, 302.6), 0, 30, thick=3, kind=MUD, **BOND[MUD]); G.name('stairs'); beam(P(181, 289, 32), P(181, 303, 32), 2, 3.6, WOOD)
    G.name('casks')
    for x in (126, 139, 152): cask(x, 312.6, 0, 'water' if x == 139 else None)
    G.name('walls'); laid([(163, 338), (197, 338)], 0, 48, MUD, posts=False); courses(Face(P(163, 304, 0), P(163, 338, 0)), 0, 47, thick=2.5, kind=MUD, **BOND[MUD]); fill(164, 196, 303, 338, 0, 47); G.name('stove'); stove(176.6, 350, 0, 12, 1, -9e3); put('jug 2', jug, 72, 328, 0, 1.1, BRICK, .5); crates((88, 360, 0, 13, 11, 10, .05), (136, 392, 0, 13, 11, 10, -.06))
    G.name('bench'); top = workbench(114, 158, 347); G.name('wares'); [bottle(P(x, y, top), g, k) for x, y, g, k in ((127, 345, 1.1, GREEN), (131, 348, 1., GREEN), (134.4, 344.6, 1.1, GREEN), (151, 346, .9, RED))]; lathe(P(141, 346, top), [(0, 0), (1.8, 0), (2.6, 1.6), (2.6, 4.4), (2.2, 4.4), (2.1, 1.8), (0, .9)], BRASS, 16, tone=.7); G.name('lamp'); oil_lamp(P(146, 349, top), 3.2e4, .9, 6.)
    end([('terra_front', 7, 11, 0), ('locke_up', 9, 23, 0), ('locke_front', 9, 16, 0), ('terra_front', 6, 21, 0)], [pane(w, 72, 45, 8, 8)], .5)

# ---- the house of the richest man in town: a hall two floors high
from palace_kit import carpet
def mansion():
    H = 88; pts = [(59, 157), (159, 157), (166, 138), (266, 138), (273, 154), (325, 154), (341, 170)]; l, m, r = north(59, 159, 157), north(166, 266, 138), north(273, 325, 154)
    back(pts, 0, H, 177, 239, {0: [(10.5, 28.5, 48, 80.6), pane_hole(66, 70, 9, 9)], 4: [pane_hole(23, 53, 10, 14)]}, sl=dict(full=.9, end=1.1), sr=dict(full=.2)); G.name('windows'); day_window(l, 66, 70, 9, 9); day_window(r, 23, 53, 10, 14, RED); portal(l, 19.5, 17.4, 32, 48, L=20)
    stairs(152, 94, 168.6, 0, 48, 16, under=0, posts=(1, 0)); landing(61, 94.4, 158, 177, 48); G.name('newels'); railing([P(94, 175.6, 48), P(62, 175.6, 48)], h=12.5, ends=(1, 0)); G.name('under'); framed_wall(north(61, 94, 175.4), 45, (), 5, 17, .5, (0, 0), 0, top=False)
    floors([(144, 134, 339, 240), (61, 230, 144, 288), (144, 240, 160, 272), (192, 240, 240, 352), (176, 336, 256, 352), (272, 240, 339, 272)], 0, [gap(6), gap(18)], skip=[(174, 178), (238, 242), (254, 258)]); way_out(6, 18); way_out(18, 17)
    h = 52; G.name('hall walls'); q = [(59, 243), (68, 234), (91, 234), (94, 212), (114, 212), (117, 234), (144, 234)]; framed(q, 0, h, braces=(0, 0)); flank((59, 287), (59, 243), 0, h); f = Face(P(144, 234, 0), P(144, 180, 0)); poly(f, [(0, 0), (54, 0), (54, 3), (0, h-3)], 0, LIME); beam(P(141, 234, h-1), P(141, 180, 2.6), 6, 3., WOOD, tone=.5); fill(60, 142, 177, 236, 0, h); w = north(117, 144, 234)
    flank((188.6, 335), (188.6, 246), 0, 40, full=.10, end=.9); flank((243.4, 246), (243.4, 335), 0, 40, full=.10, end=.9)
    fireplace(216, 154, 0, 74, 16, 44, power=-5.0e4); G.name('mantel'); f = north(194, 238, 154); [candle(f.p(u, 24, -2), c) for u, c in ((4, 6.), (8, 4.), (39.6, 5.))]; jar(f.p(33, 24, -2), 2., 5.6, BRASS, .7); G.name('arms'); shield(north(196, 236, 144.4), 20, 55, 6.6); put('armour', suit_of_armour, 184, 150.4, 0); put('armour 2', suit_of_armour, 248, 150.4, 0)
    G.name('table'); lathe(P(304, 167.6, 0), [(0, 0), (4.4, 0), (4.4, .9), (1.7, 1.9), (1.4, 5), (2., 8), (1.5, 10.8), (0, 10.8)], WOOD, 18, tone=.55); lathe(P(304, 167.6, 10.8), [(0, 0), (9.6, 0), (10.2, .5), (10.2, 1.4), (0, 1.4)], WOOD, 30, tone=.8); G.name('roses'); roses(P(304, 167.6, 12.2), 1.1); G.name('niche'); drawers(north(96.6, 111.4, 213.4), 1., 13.8, 12, 8.4); G.name('roses 2'); roses(P(104, 218, 13.2), .9)
    G.name('lights'); sconce(w, 13, 36, 2.0e4); G.name('boards'); picture(north(273, 325, 154), 44, 52, 11, 13); carpet([(176, 160, 256, 208), (192, 200, 240, 236)], 0, figure=True); rugs((193, 161, 239, 190, .6, ochre, .8, 1.8), (77, 244, 131, 284, 0, ochre, .8, 1.8), (277, 232, 325, 268, 0, ochre, .8, 1.8))
    end([('terra_front', 13, 13, 0), ('locke_front', 7, 8, 0), ('locke_up', 13, 18, 0), ('terra_front', 6, 15, 0), ('locke_front', 18, 13, 0)], [pane(l, 66, 70, 9, 9), pane(r, 23, 53, 10, 14)])
def gallery():
    H = 72; h = 62; p1 = [(59, 154), (75, 138), (165, 138)]; G.name('walls'); framed(p1, 0, H, {1: [pane_hole(37, 46, 11, 12)]}); w = north(75, 165, 138); flank((59, 223), (59, 154), 0, H, full=.24); flank((165, 138), (165, 186), 0, H, full=1.)
    p2 = [(165, 186), (215, 186), (219, 172), (245, 172), (249, 186), (311, 186), (315, 172), (341, 172), (345, 186), (389, 186)]; framed(p2, 0, h, {2: [hole(0, 219)], 4: [pane_hole(31, 41, 12, 11)], 6: [hole(1, 315)]}); flank((389, 186), (389, 239), 0, h, full=.24); m = north(249, 311, 186); G.name('windows'); day_window(w, 37, 46, 11, 12, RED); day_window(m, 31, 41, 12, 11, RED); [door_at(k, 172, L=20.) for k in (0, 1)]
    paved([(61, 134, 163, 176), (61, 176, 80, 224), (80, 176, 88, 192), (139.4, 176, 163, 186), (139.4, 182, 387, 240), (217, 168, 247, 182), (313, 168, 343, 182), (208, 240, 256, 256), (304, 240, 352, 256)], 0); G.name('sills'); [front(q, 0) for q in ([(59, 224), (80, 224)], [(80, 224), (80, 193)], [(139, 193), (139, 240)], [(139, 240), (208, 240)], [(208, 240), (208, 256)], [(208, 256), (256, 256)], [(256, 256), (256, 240)], [(256, 240), (304, 240)], [(304, 240), (304, 256)], [(304, 256), (352, 256)], [(352, 256), (352, 240)], [(352, 240), (389, 240)])]
    well(80, 139, 174.4, 0, -39, 184.6, 1); down(80, 88, 114, 132, 184.6, 0, -24, -39); G.name('newels'); railing([P(90, 174.6, 0), P(142.6, 174.6, 0), P(142.6, 192, 0)])
    G.name('table'); lathe(P(152, 153, 0), [(0, 0), (4., 0), (4., .9), (1.5, 1.9), (1.3, 5), (1.9, 8), (1.4, 10.8), (0, 10.8)], WOOD, 18, tone=.55); lathe(P(152, 153, 10.8), [(0, 0), (7.4, 0), (8., .5), (8., 1.4), (0, 1.4)], WOOD, 28, tone=.8); G.name('roses'); roses(P(152, 153, 12.2), 1.1); G.name('lights'); sconce(north(165, 215, 186), 25, 38, 2.4e4); sconce(north(345, 389, 186), 22, 38, 2.0e4); G.name('boards'); picture(w, 68, 46, 15, 12)
    carpet([(147, 192, 386, 237), (222, 177, 242, 200), (318, 177, 338, 200), (212, 230, 252, 254), (308, 230, 348, 254)], 0, figure=True)
    end([('terra_front', 14, 13, 0), ('locke_front', 6, 12, 0), ('locke_up', 20, 11, 0), ('terra_up', 7, 9, 0)], [pane(w, 37, 46, 11, 12), pane(m, 31, 41, 12, 11)])
def bedroom():                                                                                                       # behind the bookcase somebody has made a way down
    H = 66; pts = [(75, 154), (180, 154), (187, 138), (245, 138), (252, 154), (293, 154), (309, 170)]; w, r = north(75, 180, 154), north(252, 293, 154); G.name('walls'); framed(pts, 0, H, {0: [pane_hole(69, 46, 13, 10)]}); flank((309, 170), (309, 303), 0, H, full=.16); framed_wall(Face(P(75, 159, 0), P(75, 154, 0)), H, posts=False, rail=0); flank((75, 239), (75, 178), 0, H, full=.28); framed_wall(north(56, 75, 181), H-2, posts=False); G.name('windows'); day_window(w, 69, 46, 13, 10, RED)
    floors([(77, 150, 191, 240), (191, 134, 224, 224), (224, 134, 307, 304)], 0, [gap(16)]); way_out(16, 19); paved([(77, 224, 192, 240), (208, 224, 224, 240)], 0); G.name('sills'); front([(208, 240), (224, 240)], 0)
    paved([(68, 158, 78, 178)], 0, 'cellar'); stairs(84, 70, 168, 0, -13, 18, rail=False, posts=(0, 0)); stairs(70, 58, 168, -13, -24, 18, rail=False, posts=(0, 0)); G.name('hall'); courses(north(56, 74, 157, -26), 0, 70, thick=2, kind=MUD, **BOND[MUD])
    G.name('bookcase'); bookcase(north(77.4, 113, 181.4), 1, 34.6, 44, 8.4, 5); put('bed', bed, 129, 156.4, 159, 191.6, 0); fireplace(216, 154, 0, H, 16, 42, power=-5.0e4); G.name('mantel'); f = north(195, 237, 154); candle(f.p(5, 24, -2), 5.); jar(f.p(36, 24, -2), 1.9, 5.4, PAVING, .9); picture(north(206, 226, 147), 10, 51, 13, 9)
    G.name('cabinet'); hutch(proud(r, 1.8), 4, 34, 38, 9.6); put('table', table, 233, 198, 0, 5.6, laid=2); put('chair', chair, 249, 198.6, 0, -math.pi/2); put('pail', pail, 297, 184); crates((103.6, 216, 0, 12, 11, 10, .06)); G.name('lights'); sconce(w, 95, 35, 1.7e4)
    rugs((118, 158, 174, 207, 0, scarlet, .8, 1.8), (196, 162, 284, 216, 0, ochre, .8, 1.8), (241, 240, 287, 296, 0, scarlet, .8, 1.8)); end([('terra_front', 12, 11, 0), ('locke_up', 6, 10, 0), ('locke_front', 11, 13, 0), ('terra_up', 16, 16, 0)], [pane(w, 69, 46, 13, 10)], .5)

# ---- behind the bookcase: bricks, one lamp, and down
def stairwell():
    H = 66; w = north(59, 149, 108); cellar([(59, 108), (149, 108)], 0, H, 223, 199, {0: [(68.4, 86.2, 20, 57)]}, sl=dict(full=.24), sr=dict(full=.30), step=60); floors([(61, 104, 147, 176), (61, 176, 104, 192), (61, 192, 96, 224)], 0, [(96, 150)], 'cellar'); G.name('sills'); front([(96, 224), (96, 193)], 0)
    stairs(104, 130, 119.6, 0, 24, 16, under=0, posts=(1, 0)); landing(130, 147.4, 110, 127.4, 24); G.name('newels'); railing([P(130, 126.2, 24), P(147, 126.2, 24)], h=12.5, ends=(1, 0)); G.name('under'); courses(north(130, 147.4, 126.4), 0, 20, thick=2, kind=MUD, **BOND[MUD]); portal(w, 77.3, 17.2, 32.4, 24, L=18, wall=MUD)
    well(98, 149, 174.4, 0, -40, 184.6, 1, covered=False); down(98, 104, 130, 147, 184.6, 0, -24, -40); G.name('newels'); railing([P(104, 174.8, 0), P(147, 174.8, 0)], ends=(1, 0)); G.name('lights'); sconce(w, 13, 40, 3.0e4); put('cask', cask, 138, 137)
    end([('terra_front', 5, 9, 0), ('locke_up', 7, 6, 0), ('locke_front', 7, 12, 0)])
def archive():                                                                                                       # a long passage below the houses; the soldiers use three of its rooms
    H = 76; h = 62; G.name('walls'); w = north(59, 277, 124); laid([(59, 124), (277, 124)], 0, H, MUD, {0: [(2.8, 20, 30, 67)]}); flank((59, 145), (59, 124), 0, H, kind=MUD, full=.6, end=1.); flank((277, 124), (277, 230), 0, H, kind=MUD, full=.10, end=.5, low=20); portal(w, 11.4, 16.6, 32.4, 34, L=18, wall=MUD)
    stairs(120, 78, 136, 0, 34, 15.4, under=0, posts=(1, 0)); landing(61, 78.4, 126, 143.4, 34); G.name('newels'); railing([P(78, 142.4, 34), P(62, 142.4, 34)], h=12.5, ends=(1, 0)); G.name('under'); courses(north(61, 78.4, 142.6), 0, 30, thick=3, kind=MUD, **BOND[MUD]); floors([(61, 120, 275, 160), (256, 160, 272, 236)], 0, kind='cellar', skip=[(256, 272)])
    G.name('walls'); flank((254.4, 233), (254.4, 165), 0, 15, kind=MUD, full=1., low=15); q = [(123, 236), (127, 226), (226, 226), (230, 236), (252, 236)]; laid(q, 0, h, MUD); laid([(252, 236), (276, 236)], 0, 38, MUD, {0: [(3.4, 20.6, 0, 33.4)]}, posts=False); q2 = [(276, 236), (461, 236), (464, 226), (496, 226), (499, 236), (549, 236)]; laid(q2, 0, h, MUD, {0: [hole(0, 276), hole(1, 276)], 4: [hole(2, 499)]}); m = north(276, 461, 236)
    G.name('doors'); doorway(north(252, 276, 236), 3.4, 20.6, 33); [door_at(k, 236, L=20., wall=MUD, kind='cellar') for k in range(3)]; fill(60, 251, 166, 236, 0, h); flank((123, 271), (123, 236), 0, h, kind=MUD, full=.24) ; flank((549, 236), (549, 271), 0, h, kind=MUD, full=.24)
    floors([(125, 225, 547, 272)], 0, [(252, 276)], 'cellar'); steps_down(256, 272, 272, 304, 0, -12); steps_down(256, 272, 304, 320, -12, -18, 2)
    G.name('bookcase'); [bookcase(north(127, 226, 227.6), 1.4+i*32.8, 32+i*32.8, 42, 8.4, 5) for i in range(3)]; G.name('bookcase 2'); bookcase(north(464, 496, 227.6), 1, 31, 42, 8.4, 5); G.name('lights'); sconce(w, 65, 40, 3.2e4); sconce(north(230, 252, 236), 11, 38, 3.0e4); sconce(m, 106, 38, 3.2e4)
    end([('terra_front', 16, 15, 0), ('locke_front', 23, 15, 0), ('locke_up', 16, 11, 0), ('terra_front', 10, 8, 0), ('locke_front', 6, 7, 0), ('terra_up', 11, 15, 0), ('locke_front', 31, 15, 0)])

# ---- the room where she is kept: a chair, a pail, and as much of the day as comes through the bars
def cell():
    H = 64; pts = [(59, 138), (75, 138), (79, 122), (129, 122), (133, 138), (149, 138)]; w = north(79, 129, 122); cellar(pts, 0, H, 223, 223, {2: [pane_hole(25, 47, 9, 7)]}, posts=False); G.name('windows'); day_window(w, 25, 47, 9, 7, bars=True); floors([(61, 118, 147, 224), (80, 224, 128, 240)], 0, [gap(6)], 'cellar'); way_out(6, 15, 0, mat=False, kind='cellar')
    G.name('pail'); pail(88, 152); G.name('chair'); highback(137.4, 184.6, 0, -math.pi/2); G.name('chains')
    for u in (15, 35):
        lathe(w.p(u, 28, .9), [(1.2, 0), (1.9, .1), (1.9, .9), (1.2, 1.)], IRON, 14, w.n, .6); c = w.p(u, 27, 2.4)
        for j in range(7): boxes(c+np.array((0, -.15*j, -1.5*j)), turned(0) if j % 2 else turned(math.pi/2), (.55, .16, .95), IRON, .12, .7)
    G.name('lights'); sconce(north(59, 75, 138), 7, 36, 1.5e4); heap_straw(112, 140, 146, 172, 0, 1.4, 260, 5.)
    end([('terra_front', 6, 11, 0), ('locke_front', 7, 9, 0)], [pane(w, 25, 47, 9, 7)], .55)
def hideout():
    H = 62; pts = [(59, 138), (75, 138), (79, 122), (129, 122), (133, 138), (149, 138)]; w = north(79, 129, 122); cellar(pts, 0, H, 191, 191, posts=False); floors([(61, 118, 147, 192)], 0, [gap(6)], 'cellar'); way_out(6, 12, 0, mat=False, kind='cellar'); G.name('shelves'); shelf(w, 14, 36, 35); books(w, 16, 26, 35, 1.4, 4.2, (4, 6)); jar(w.p(31, 35, 2.8), 1.7, 5, BRASS, .7); G.name('lights'); sconce(north(133, 149, 138), 8, 37, 2.2e4)
    end([('terra_front', 6, 10, 0), ('locke_front', 4, 10, 0)])

# ---- two back doors with nothing behind them but the way down
def way_down(rows, y):                                                                                                # a door, a little floor of stone, and stairs that go down along the wall on the left
    H = 62; S = rows*16; G.name('walls'); laid([(59, y-13), (108, y-13), (108, 124), (165, 124)] if y > 140 else [(59, 124), (165, 124)], 0, H, MUD, {2: [hole(0, 108)]} if y > 140 else {0: [hole(0, 59)]}); flank((59, y+22), (59, y-13), 0, H, kind=MUD, full=.2); flank((165, 124), (165, S-1), 0, H, kind=MUD, full=.2)
    door_at(0, 124, L=20., wall=MUD); paved([(109, 120, 163, S)], 0, 'cellar'); G.name('sills'); front([(109, y+9), (109, S)], 0); front([(107, S), (165, S)], 0)
    well(59, 107, y-11.8, 0, -39, y, -1, covered=False); down(109.4, 104, 78, 62, y, 0, -24, -39); G.name('lights'); sconce(north(108, 165, 124), 46, 39, 2.8e4)
def quaystairs():
    way_down(13, 152.6); G.name('boards'); peg_rail(north(108, 165, 124), 2, 14, 32); end([('terra_front', 8, 11, 0), ('locke_front', 6, 9, 0), ('locke_up', 9, 9, 0)])
def kitchenstairs(): way_down(11, 136.6); end([('terra_front', 8, 9, 0), ('locke_front', 6, 8, 0)])

# ---- where the children live
def parlour():
    H = 62; pts = [(59, 154), (74, 154), (78, 130), (114, 130), (118, 154), (197, 154)]; back(pts, 0, H, 255, 255, {4: [pane_hole(12.6, 46, 6.4, 9)]}); w = north(118, 197, 154); G.name('windows'); day_window(w, 12.6, 46, 6.4, 9, RED)
    floors([(61, 126, 195, 256)], 0, [gap(6)]); way_out(6, 16); G.name('cabinet'); hutch(proud(north(78, 114, 130), 1.8), 2, 34, 38, 9.6); G.name('bookcase'); bookcase(north(118, 197, 155.6), 43, 75, 42, 8.4, 5); put('pot', pot, 72, 168); G.name('stove'); stove(138, 167.4, 0, 11.8, 1, -1.6e4)
    put('table', table, 136, 215, 0, 6.4, laid=2); put('chair', chair, 119.6, 215, 0, math.pi/2); put('chair 2', chair, 152.4, 215, 0, -math.pi/2); crates((168, 232, 0, 13, 11, 10, .08)); G.name('ontop'); ball(P(166, 231, 11.8), 1.9, RED, .9); boxes(P(171, 233, 11.2), turned(.5), (1.1, 1.1, 1.1), GREEN, .15, .9)      # a ball and a brick: somebody plays here
    rugs((96, 188, 176, 240, 0, ochre, .8, 1.8)); end([('terra_front', 6, 12, 0), ('locke_front', 10, 12, 0), ('locke_up', 5, 15, 0)], [pane(w, 12.6, 46, 6.4, 9)])

# ---- the storeroom under a back door: everything the town would like to keep
def storeroom():
    H = 80; Z = 34; w = north(59, 181, 154.4); G.name('walls'); laid([(59, 154.4), (181, 154.4)], 0, H, MUD, {0: [(84.8, 101.2, 30, 67.3)]}); flank((59, 271), (59, 154.4), 0, H, kind=MUD, full=.1, end=.7); flank((181, 154.4), (181, 239), 0, H, kind=MUD, full=.2)
    door_at(0, 154.4, L=20., wall=MUD); floors([(61, 152, 179, 240), (61, 240, 163, 272), (93, 272, 147, 288)], 0, [(108, 132)], 'cellar'); stairs(88, 130, 167.6, 0, Z, 15.4, under=0, posts=(1, 1)); landing(130, 179, 156.4, 175.4, Z, [([(130, 174.2), (178, 174.2)], (0, 0))])
    G.name('under'); courses(north(146, 181, 174.6), 0, 30, thick=3, kind=MUD, **BOND[MUD]); courses(north(130, 146, 166), 0, 30, thick=2, kind=MUD, **BOND[MUD]); courses(Face(P(146, 166, 0), P(146, 174.6, 0)), 0, 30, thick=2, kind=MUD, **BOND[MUD]); crates((138, 171, 0, 12, 7.6, 9.4, 0)); G.name('ontop'); workclock(138, 170.6, 9.4, 1.); G.name('bookcase'); bookcase(north(146, 181, 176), 1.5, 33, 30, 8.4, 3)
    put('pot', pot, 104, 200); put('pot 2', pot, 88, 216, 0, .9); G.name('stove'); stove(128, 232, 0, 65, 1, -2.0e4, up=25.4); put('pail', pail, 152, 263); crates((88, 184, 0, 13, 12, 11, .04), (103, 184, 0, 13, 12, 11, -.05), (118.6, 185, 0, 12, 12, 10, .1), (96, 184, 11.1, 12, 11, 10, .12), (119, 214, 0, 11, 11, 10, .1), (152, 233, 0, 13, 12, 11, 0), (104, 264, 0, 13, 11, 10, .05), (136, 264, 0, 13, 11, 10, -.07), (71, 222, 0, 13, 12, 11, .05), (71, 238, 0, 13, 12, 11, -.04)); G.name('sacks'); sack(70, 252.6, 0, 4.8); sack(73, 262, 0, 4.2)
    G.name('lights'); sconce(w, 50, 60, 3.0e4); end([('terra_front', 5, 11, 0), ('locke_front', 9, 7, 0), ('locke_up', 7, 15, 0), ('terra_front', 7, 8, 0)])

# ---- weapons on the left, armour on the right, one fire for both
def arms():
    H = 62; pts = [(59, 154), (197, 154), (197, 186), (267, 186), (267, 122), (325, 122)]; G.name('walls'); framed(pts, 0, H, {0: [pane_hole(54, 44, 11, 10)], 4: [(3, 16, 24, 54), pane_hole(41, 44, 10, 11)]}); flank((59, 303), (59, 154), 0, H, full=.16); flank((325, 122), (325, 303), 0, H, full=.14); w, m, r = north(59, 197, 154), north(197, 267, 186), north(267, 325, 122)
    G.name('windows'); day_window(w, 54, 44, 11, 10, GREEN); day_window(r, 41, 44, 10, 11, RED); floors([(61, 150, 195, 256), (195, 182, 265, 256), (265, 118, 323, 256), (61, 256, 149, 304), (235, 256, 323, 304)], 0, [gap(6), gap(17)], 'slab'); way_out(6, 19); way_out(17, 19)
    portal(r, 9.5, 12.6, 29.6, 24, L=18); stairs(302, 284, 135.6, 0, 24, 15, under=0, posts=(1, 1)); landing(269, 284.4, 125, 142.6, 24, [([(284, 141.6), (270, 141.6)], (0, 0))]); G.name('under'); framed_wall(north(269, 284.4, 141.8), 21.6, (), 4., 18, 0, (0, 0), 0, top=False)
    G.name('counter'); top = counter([(62, 200), (136, 200), (136, 172)]); counter([(234, 190), (234, 216), (323.6, 216)]); G.name('wares'); till(84, 200, top); [shield(Face(P(104+i*11-5, 201, top+.2), P(104+i*11+5, 201, top+.2)), 5, 4.6, 4.2, k, .2) for i, k in enumerate((RED, GREEN))]; [cushion(P(x, 216, top), 3.6, 2.4, 1.4, k, .8) for x, k in ((252, RED), (268, PAVING))]; [lathe(P(x, 216, top+1.3), [(2.3, 0), (2.5, .5), (2.4, 2.), (1.7, 3.4), (.5, 4.1), (.3, 5.), (0, 5.1)], k, 18, tone=.8) for x, k in ((252, STEEL), (268, BRASS))]
    G.name('lamp'); oil_lamp(P(136, 184, top), 2.8e4, .9, 6.); G.name('roses'); roses(P(296, 216, top)); G.name('signs'); sign(w, 22, 43, 'sword'); sign(m, 42, 43, 'shield')
    G.name('arms'); [sword(w, 74+i*5.6, 46, 19, -90, 1.2) for i in range(3)]; w.box(70.6, 88.4, 48.4, 50, .3, 1.6, WOOD, .25, .7); shield(w, 18, 27, 5.2, GREEN); shield(w, 32, 27, 5.2, RED); fireplace(168, 170, 0, H, 16, 42, power=-4.4e4); put('pail', pail, 184, 184.4); put('armour', suit_of_armour, 216, 197, 0); crates((72, 167, 0, 13, 12, 11, .05)); G.name('chest'); open_chest(120, 168); G.name('lights'); sconce(m, 57, 37, 1.7e4)
    rugs((78, 222, 130, 290, 0, runner), (254, 236, 306, 290, 0, runner)); end([('terra_front', 6, 15, 0), ('locke_up', 17, 16, 0), ('locke_front', 6, 11, 0), ('terra_front', 17, 12, 0), ('locke_front', 11, 14, 0)], [pane(w, 54, 44, 11, 10), pane(r, 41, 44, 10, 11)])

# ---- the widow's house: whoever knows the word is shown another way out
def widow():
    H = 72; pts = [(59, 186), (75, 186), (75, 138), (89, 138), (93, 124), (115, 124), (119, 138), (133, 138), (133, 186), (309, 186)]; back(pts, 0, H, 271, 287, {4: [hole(0, 93)], 8: [(64.6, 81.4, 30.6, 65), pane_hole(28, 54, 9, 9), pane_hole(158, 50, 10, 11)]}, sl=dict(full=.3), sr=dict(full=.3)); w = north(133, 309, 186); G.name('windows'); day_window(w, 28, 54, 9, 9); day_window(w, 158, 50, 10, 11, GREEN); door_at(0, 124, L=20.)
    floors([(61, 182, 307, 272), (77, 134, 131, 182), (94, 120, 114, 134), (235, 272, 307, 288)], 0, [gap(6)], 'slab'); G.name('sills'); G.part = 9; front([(92, 272), (116, 272)], 0); G.part = 10; way_out(6, 17); G.part = 0
    stairs(152, 194, 198.6, 0, 34, 16, under=0, posts=(1, 0)); landing(194, 214, 188, 207, 34); portal(w, 73, 16, 31, 34, L=20); h = 44; G.name('hall walls'); framed([(181, 211), (181, 234), (235, 234), (235, 190)], 0, h, braces=(0, 0)); fill(182, 234, 207, 236, 0, h); G.name('boards'); picture(north(181, 235, 234), 27, 27, 11.6, 9)
    G.name('cabinet'); hutch(proud(w, 1.8), 107, 138, 38, 9.6); put('pail', pail, 280, 198); G.name('bench'); top = workbench(273, 304.6, 215); G.name('wares'); potions(north(273, 304.6, 215, top), 3, 13, 0, 0., 1.); put('pot', pot, 248, 216); G.name('lights'); sconce(north(119, 133, 138), 7, 38, 1.8e4); rugs((80, 172, 128, 206, 0, scarlet, .8, 1.8))
    end([('terra_front', 6, 12, 0), ('locke_front', 10, 11, 0), ('locke_up', 16, 14, 0), ('terra_front', 13, 15, 0)], [pane(w, 28, 54, 9, 9), pane(w, 158, 50, 10, 11)])

# ---- above it, at the back: a merchant's rooms, his study and his own front door
def merchant():
    H = 62; pts = [(59, 138), (71, 122), (137, 122), (149, 138), (149, 154), (261, 154)]; back(pts, UP, H, 290, 239, {4: [pane_hole(40, 43, 12, 11)]}, sl=dict(full=.1, end=.8), sr=dict(full=.2)); w = north(149, 261, 154, UP); G.name('windows'); day_window(w, 40, 43, 12, 11, RED)
    paved([(61, 118, 147, 240), (61, 240, 112, 252), (61, 252, 94, 288), (147, 150, 259, 190), (205, 190, 259, 240)], UP); G.name('sills'); [front(q, UP, 2.4, 3.4) for q in ([(112, 253), (112, 240)], [(112, 240), (147, 240)], [(147, 240), (147, 192)], [(205, 192), (205, 240)], [(205, 240), (220, 240)], [(244, 240), (261, 240)])]
    fireplace(104, 138, UP, H, 16, 42, power=-4.8e4); G.name('mantel'); f = north(83.5, 124.5, 138, UP); candle(f.p(5, 24, -2), 5.); jar(f.p(36, 24, -2), 1.9, 5.2, BRASS, .7); put('table', table, 104, 184, UP, 6.4, laid=2); put('chair', chair, 87.4, 184, UP, math.pi/2, RED); put('chair 2', chair, 120.6, 184, UP, -math.pi/2, RED); put('bench', bench, 96, 112, 199.6, UP)
    put('armour', suit_of_armour, 232, 165, UP); G.name('table 2'); c = P(249, 172, UP); lathe(c, [(0, 0), (4., 0), (4., .9), (1.5, 1.9), (1.3, 5), (1.9, 8), (1.4, 10.8), (0, 10.8)], WOOD, 18, tone=.55); lathe(c+(0, 0, 10.8), [(0, 0), (7.4, 0), (8., .5), (8., 1.4), (0, 1.4)], WOOD, 28, tone=.8); G.name('roses'); roses(c+(0, 0, 12.2), 1.1)
    G.name('newels'); railing([P(149.4, 238, UP), P(149.4, 189, UP), P(205, 189, UP)]); well(148, 205, 190.6, UP, -15, 201, -1); down(205, 200, 168, 152, 201, UP, 0, -15)
    climb(96, 112, 252, 292, 0, UP); steps_down(223, 241, 240, 316, UP, 0, 9, WOOD, False); G.name('newels'); [railing([P(x, 242, UP), P(x, 316, 1)]) for x in (222.6, 241.4)]
    # the study
    s = north(59, 149, 292); G.name('walls'); framed([(59, 292), (149, 292)], 0, H, {0: [(36.8, 53.2, 0, 34), pane_hole(73, 45, 9, 10)]}); flank((59, 399), (59, 292), 0, H); flank((149, 292), (149, 399), 0, H); G.name('doors'); doorway(s, 36.8, 53.2, 34); G.name('windows'); day_window(s, 73, 45, 9, 10, GREEN)
    floors([(61, 288, 147, 400)], 0); G.name('floor'); G.name('bookcase'); bookcase(north(59, 149, 293.6), 2.4, 32.6, 42, 8.4, 5); crates((136, 310, 0, 13, 12, 11, .05), (136.4, 309.6, 11.1, 11, 10, 9, -.1)); G.name('desk'); top = bare_table(104, 328, 0, 44, 12, 11.6); G.name('ontop'); book(P(103, 328, top), .1); ink(P(112, 326, top)); oil_lamp(P(121, 327, top), 2.8e4, .9, 6.); put('chair', chair, 104, 317.8, 0, 0, RED); rugs((80, 310, 144, 372, 0, ochre, .8, 1.8))
    # his front door
    G.name('walls'); framed([(203, 332), (261, 332)], 0, H, {0: [hole(0, 203)]}); flank((203, 415), (203, 332), 0, H); flank((261, 332), (261, 415), 0, H); door_at(0, 332, real=True); paved([(222, 314, 242, 332)], 0); floors([(205, 328, 259, 416)], 0, [gap(14)]); way_out(14, 26); G.name('lights'); sconce(north(203, 261, 332), 9, 38, 1.9e4); G.name('boards'); picture(north(203, 261, 332), 48, 40, 11, 13)
    rugs((80, 144, 128, 234, UP, scarlet, .8, 1.8)); end([('terra_front', 8, 12, 0), ('locke_front', 12, 10, 0), ('locke_front', 11, 13, 0), ('terra_up', 5, 22, 0), ('locke_up', 14, 23, 0), ('terra_front', 14, 13, 0)], [pane(w, 40, 43, 12, 11), pane(s, 73, 45, 9, 10)])

# ---- the shop for everything else
def items():
    H = 64; pts = [(59, 170), (75, 170), (75, 122), (165, 122)]; back(pts, 0, H, 239, 239, {2: [pane_hole(68, 48, 11, 8)]}); w = north(75, 165, 122); G.name('windows'); day_window(w, 68, 48, 11, 8, GREEN); floors([(61, 166, 163, 240), (77, 118, 163, 166)], 0, [gap(6)]); way_out(6, 15)
    put('clock', grandfather_clock, 104, 132, 0); G.name('signs'); sign(w, 29, 50, 'potion'); G.name('counter'); top = counter([(120, 126), (120, 168), (163.6, 168)]); G.name('roses'); roses(P(120, 134, top)); G.name('wares'); till(138, 168, top); potions(north(146, 160, 168, top), 0, 14, 0, 0., 1.); G.name('lamp'); oil_lamp(P(120, 156, top), 3.0e4, .9, 6.)
    G.name('shelves'); shelf(w, 54, 86, 29.4); potions(w, 55, 85, 29.4, 2.6, .9); shelf(w, 54, 86, 19.6); potions(w, 55, 85, 19.6, 2.6, .85); rugs((92, 184, 158, 236, 0, ochre, .8, 1.8)); end([('terra_front', 6, 12, 0), ('locke_front', 8, 9, 0), ('locke_up', 9, 13, 0)], [pane(w, 68, 48, 11, 8)])

# ---- the cabin in the woods: here Sabin lived.  Three lights, and each one lies on something of his: the stove on the tea, the window on the dishes, the lamp on the flowers
def cabin():
    H = 60; pts = [(1150, 466), (1186, 424), (1246, 424), (1252, 440), (1378, 440)]; d, a, w = north(0, 1, 0), north(1186, 1246, 424), north(1252, 1378, 440); d = Face(P(*pts[0], 0), P(*pts[1], 0))
    back(pts, 0, H, 0, 0, {3: [pane_hole(76, 44, 12, 10)]}, field=SAND); flank((1150, 592), pts[0], 0, H, kind=SAND, full=.16); flank(pts[-1], (1378, 592), 0, H, kind=SAND, full=.16); G.name('windows'); day_window(w, 76, 44, 12, 10, GREEN)
    floors([(1152, 420, 1376, 592), (1184, 592, 1248, 608)], 0, [gap(80)], 'dark'); way_out(80, 37, kind='dark')
    # the tea
    G.name('stove'); stove(1206.5, 437, 0, 13, 1, -2.6e4); G.name('tub'); woodtub(1190.6, 438.5); put('stool', stool, 1236, 436); G.name('shelves'); shelf(a, 3, 17, 40); tins(a, 3, 17, 40); cups_on_hooks(a, 4.6, 15.4, 38.9)
    # the dishes
    G.name('cabinet'); hutch(proud(w, 1.8), 2, 26.5, 38, 9.6)
    # the beds of the master, of his son and of the one who came from the castle
    for i, (c, r) in enumerate(((73, 31), (81, 29), (84, 29))): put('bed %d' % i, bed, c*16-1.2, r*16-20.2, c*16+17.2, r*16+15.6, 0)
    G.name('boards'); peg_rail(d, 12, 38, 42, [(4, LINEN), (11, RED), (20, LINEN)]); picture(w, 115, 45, 12, 10)
    put('table', table, 1240, 506, 0, 6.4, laid=0); G.name('ontop'); [teacup(P(1240+u, 506+v, 12.1), k) for u, v, k in ((-3.6, .6, LINEN), (3.5, -.4, PAINT), (.4, 3.6, LINEN))]; put('chair', chair, 1224.6, 506, 0, math.pi/2); put('chair 2', chair, 1255.4, 506, 0, -math.pi/2); put('chair 3', chair, 1240, 492.8)
    # the flowers, on the corner of the kitchen table
    G.name('counter'); top = counter([(1375, 537), (1319, 537), (1319, 589)]); G.name('bloom'); lathe(P(1319, 571, top), [(0, 0), (3.4, 0), (4.4, 1.2), (5.2, 3.4), (5.6, 4.6), (4.9, 4.6), (4.6, 3.8), (0, 3.6)], BRICK, 24, tone=.7); daisies(P(1319, 571, top+3.6), 6.4, 5.8, 3.2, 30, 1.18, 5.2); lathe(w.p(76, 32.2, 2.6), [(0, 0), (1.2, 0), (1.7, 1.2), (1.5, 2.4), (1.1, 3.), (0, 2.8)], PAINT, 14, tone=.6); daisies(w.p(76, 35.2, 2.6), 1.9, 1.5, 1.4, 6, .62, 1.6)
    G.name('lamp'); oil_lamp(P(1322.6, 584.6, top), 2.4e4, .9, 6.); G.name('wares'); jug(1362, 537, top, .62, PAVING, .7); teacup(P(1351, 536, top)); teacup(P(1345.6, 538.6, top), PAINT); plate(P(1336, 537, top)); G.name('cask'); cask(1338.5, 556, 0, 'apples'); G.name('sacks'); sack(1366, 557, 0, 4.8); sack(1363, 568, 0, 4.2, .4); G.name('crates'); open_crate(1224.6, 583, 0, 13.4, 11, full='greens'); open_crate(1239.4, 583, 0, 13.4, 11, full='apples'); open_crate(1342, 579, 0, 15, 11, turn=.08, full='greens')
    rugs((1154, 466, 1214, 528, 0, russet, .8, 1.8), (1280, 448, 1375, 496, 0, ochre, .8, 1.8), (1266, 520, 1309, 590, 0, russet, .8, 1.8)); G.name('rugs'); rug(1160, 540, 1206, 572, 0, straw_mat, .8)
    end([('terra_up', 75, 28, 0), ('locke_front', 78, 32, 0), ('terra_front', 80, 35, 0), ('locke_up', 74, 33, 0)], [pane(w, 76, 44, 12, 10)])

# ---- the house of the master who teaches with his fists; his wife waits at the table
def quayhouse():
    H = 62; pts = [(59, 154), (135, 154), (139, 130), (213, 130), (213, 170), (277, 170)]; back(pts, 0, H, 223, 255, {0: [pane_hole(40, 43, 13, 10)], 4: [pane_hole(20, 45, 10, 9)]}); l, m, r = north(59, 135, 154), north(139, 213, 130), north(213, 277, 170); G.name('windows'); day_window(l, 40, 43, 13, 10, GREEN); day_window(r, 20, 45, 10, 9, GREEN)
    paved([(61, 126, 275, 224), (254, 224, 275, 256)], 0); G.name('sills'); [front(q, 0) for q in ([(59, 224), (76, 224)], [(100, 224), (205, 224)], [(256, 226), (256, 256)], [(254, 256), (277, 256)])]; way_out(5, 14)
    G.name('cabinet'); hutch(proud(m, 1.8), 4, 35, 38, 9.6); G.name('bookcase'); bookcase(north(139, 213, 131.6), 39.6, 72, 42, 8.4, 5); put('armchair', armchair, 200, 152); put('table', table, 168, 184, 0, 6.4, laid=2); put('chair', stool, 168, 193.4); G.name('stove'); stove(256, 183, 0, 13, 1, -1.6e4)
    well(205, 254, 222.4, 0, -39, 233, -1, covered=False); down(254, 250, 224, 208, 233, 0, -24, -39); G.name('newels'); railing([P(205, 222, 0), P(250, 222, 0)]); G.name('boards'); peg_rail(l, 4, 22, 33, [(6, RED), (12, None), (18, GREEN)])
    rugs((138, 160, 198, 214, 0, ochre, .8, 1.8)); end([('terra_front', 7, 11, 0), ('locke_front', 10, 10, 0), ('locke_up', 13, 12, 0), ('terra_front', 14, 15, 0)], [pane(l, 40, 43, 13, 10), pane(r, 20, 45, 10, 9)])
def quaycellar():
    H = 62; w = north(59, 165, 122); cellar([(59, 122), (165, 122)], 0, H, 175, 148, {0: [(88, 103, 20.4, 56)]}); floors([(61, 118, 163, 146), (61, 146, 117, 176)], 0, kind='cellar'); stairs(120, 146, 135, 0, 24, 15, under=0, posts=(1, 0)); landing(146, 163, 124.4, 142.4, 24); G.name('newels'); railing([P(146, 141.4, 24), P(162, 141.4, 24)], ends=(1, 0)); G.name('under'); courses(north(146, 163, 141.6), 0, 20, thick=2, kind=MUD, **BOND[MUD]); portal(w, 95.5, 14.4, 31.4, 24, L=18, wall=MUD)
    G.name('shelves'); shelf(w, 22, 50, 36); [jar(w.p(u, 36, 2.8), 1.7, h, k, .7) for u, h, k in ((26, 5, BRASS), (31.5, 4.2, BRICK), (37, 5.4, PAVING), (45, 4.6, BRICK))]; G.name('lights'); sconce(w, 10, 38, 2.4e4); end([('terra_front', 5, 9, 0), ('locke_front', 8, 7, 0)])

# ---- the prison the soldiers use: older than the town, two cells, the guards' two torches
def prison():
    H = 66; Y = 874; x1, x2, x3, x4 = 1755, 1829, 1867, 1941; pts = [(1673, Y), (x1, Y), (x1, 778), (x2, 778), (x2, Y), (x3, Y), (x3, 778), (x4, 778), (x4, Y), (1957, Y)]; G.name('walls'); laid(pts, 0, H, STONE, {0: [(6, 23, 20, 56)]}); flank((1673, 895), (1673, Y), 0, H, kind=STONE, full=.3); flank((1957, Y), (1957, 911), 0, H, kind=STONE, full=.2)
    floors([(1675, 870, 1725, 896), (1725, 870, 1955, 912)], 0, kind='prison', plank=False); paved([(x1+2, 774, x2-2, 870), (x3+2, 774, x4-2, 870)], 0, 'prison')
    stairs(1722, 1696, 887.4, 0, 24, 15, under=0, kind=STONE, posts=(1, 0)); landing(1675, 1696.4, 876, 895, 24, kind='prison', fascia=False); G.name('newels'); railing([P(1696, 893.6, 24), P(1676, 893.6, 24)], ends=(1, 0)); G.name('under'); courses(north(1675, 1696.4, 894.4), 0, 23, thick=2, kind=STONE, **BOND[STONE]); portal(north(1673, x1, Y), 14.5, 16, 31.4, 24, L=18, wall=STONE)
    for a, b, d in ((x1, x2, 1776), (x3, x4, 1888)):
        f = north(a, b, Y-3); grille(f, .6, d-1.4-a, 46); grille(f, d+17.4-a, b-a-.6, 46); f.box(d-1.4-a, d+17.4-a, 42, 46, -1.2, 1.2, IRON, .3, .6); grille(Face(P(d-1., Y-4, 0), P(d-1., Y-19, 0)), .4, 15, 41.4, 1.)      # the door stands open
        w = north(a, b, 778); G.name('chains')
        for u in (29, 46):
            lathe(w.p(u, 30, .9), [(1.2, 0), (1.9, .1), (1.9, .9), (1.2, 1.)], IRON, 14, w.n, .6); c = w.p(u, 29, 2.4)
            for j in range(8): boxes(c+np.array((0, -.15*j, -1.5*j)), turned(0) if j % 2 else turned(math.pi/2), (.55, .16, .95), IRON, .12, .7)
    chest_of(0); chest_of(1); heap_straw(1796, 783, 1822, 806, 0, 1.6, 300, 5.); heap_straw(1876, 783, 1904, 808, 0, 1.6, 300, 5.); [pier(x, Y-1, 0, H) for x in (1736, 1848)]; G.name('lights'); [torch(Face(P(x-10, Y+6.4, 0), P(x+10, Y+6.4, 0)), 10, 36, 2.6e4) for x in (1736, 1848)]
    end([('terra_front', 114, 55, 0), ('locke_front', 111, 52, 0), ('locke_up', 118, 54, 0), ('locke_front', 106, 54, 0), ('terra_front', 120, 51, 0)])

# ---- somebody's hiding place: clocks, crates, and a cupboard that is not one
def clocks():
    H = 64; pts = [(59, 170), (165, 170), (165, 204), (267, 204), (267, 122), (325, 122), (325, 234), (357, 234)]; G.name('walls'); laid(pts, 0, H, MUD, {2: [hole(0, 165)]}); flank((59, 255), (59, 170), 0, H, kind=MUD, full=.2); flank((357, 234), (357, 303), 0, H, kind=MUD, full=.2); m = north(165, 267, 204); door_at(0, 204, L=20., wall=MUD, kind='cellar')
    floors([(61, 166, 163, 256), (93, 256, 144, 272), (109, 272, 144, 288), (144, 200, 269, 288), (253, 232, 355, 304), (269, 118, 323, 232)], 0, [gap(7)], 'cellar'); way_out(7, 18, 0, mat=False, kind='cellar')
    G.name('cabinet'); G.part = 1; hutch(proud(m, .8), 43.4, 74.6, 38, 8.8); G.part = 0; put('clock', grandfather_clock, 184, 211, 0); put('music', musicbox, 254.6, 212.6); put('clock 2', grandfather_clock, 280, 129.6, 0); put('armchair', armchair, 311, 133); put('pot', pot, 296, 133, 0, .95); put('table', table, 312, 168, 0, 5.6, laid=1); G.name('ontop'); oil_lamp(P(313, 166, 11.2), 2.4e4, .85, 5.)
    G.name('bookcase'); f = north(112, 144, 212); f.box(0, 32, 0, 42, -.6, .3, WOOD, .2, .3); bookcase(f, .4, 31.6, 42, 8.4, 5)
    put('pots', pot, 280, 184); pot(280, 200, 0, 1.05); pot(296, 216, 0, .95); put('pail', pail, 264, 232); pail(104, 216, 0, 3.5, 6.)
    crates((88, 216, 0, 13, 12, 11, .05), (136, 232, 0, 12, 12, 11, -.08), (152, 248, 0, 13, 12, 11, .04), (152, 247.6, 11.1, 11, 10, 9, .2), (136, 263.6, 0, 13, 12, 11, .1), (200, 272, 0, 13, 13, 11, 0), (217, 271, 0, 13, 12, 10, .08), (248, 279, 0, 13, 12, 11, .05), (264, 264, 0, 13, 12, 11, -.06), (264, 263.6, 11.1, 11, 10, 9, .1), (280, 231, 0, 13, 12, 11, .1), (312, 248, 0, 13, 12, 11, 0), (328, 247.4, 0, 13, 12, 11, .06), (319, 247.6, 11.1, 12, 10, 9, -.1))
    G.name('bench'); top = workbench(66, 111, 248); G.name('wares'); workclock(84, 248.6, top, .8); [lathe(P(x, y, top), [(0, 0), (r, 0), (r, .6), (r*.3, .7), (r*.3, 1.1), (0, 1.1)], BRASS, 16, tone=.9) for x, y, r in ((94, 246, 1.6), (97.6, 249, 1.1), (92.4, 250.4, .9))]; G.name('lamp'); oil_lamp(P(104, 247, top), 3.0e4, .9, 6.); [chest_of(i) for i in range(4)]
    G.name('lights'); sconce(m, 20, 39, 2.0e4); rugs((275, 140, 319, 160, 0, russet)); end([('terra_front', 9, 14, 0), ('locke_front', 18, 11, 0), ('locke_up', 14, 15, 0), ('terra_front', 18, 17, 0), ('locke_up', 7, 16, 0)])

# ---- the passages under the town: narrow, dark, and not all of them meant to be found
def _ways(*away): t = set().union(*(q[0] for q in plan.SLANTS)) if plan.SLANTS else set(); return (plan.SET | set(plan.CHESTS) | plan.FURNITURE)-t-set(away)
def maze():
    H = 60; warren(_ways((5, 16)), 0, H, gaps=[(5, 15)], skip=[(21, 31, 'W'), (21, 32, 'W'), (39, 32, 'E')]); way_out(5, 16, 0, mat=False, kind='cellar'); [chest_of(i) for i in range(4)]; G.name('chest old'); open_chest(552, 248)
    G.name('walls'); laid([(283, 490), (331, 490)], 0, H); flank((283, 514), (283, 490), 0, H, kind=MUD, full=.2); well(283, 334, 491.4, 0, -39, 504.6, -1, 15, covered=False); G.name('sills'); front([(334, 513), (334, 528)], 0); down(334, 328, 302, 286, 504.6, 0, -24, -39)
    G.name('walls'); laid([(645, 506), (697, 506)], 0, H, MUD, {0: [(31.6, 47.4, 20, 56)]}); flank((697, 506), (697, 527), 0, H, kind=MUD, full=.2); paved([(643, 500, 695, 528)], 0, 'cellar'); G.name('sills'); front([(661, 528), (699, 528)], 0); stairs(648, 674, 519, 0, 24, 15, under=0, posts=(1, 0)); landing(674, 695, 508, 526.6, 24); G.name('newels'); railing([P(674, 525.4, 24), P(694, 525.4, 24)], ends=(1, 0)); G.name('under'); courses(north(674, 695, 525.8), 0, 20, thick=2, kind=MUD, **BOND[MUD]); portal(north(645, 697, 506), 39.5, 15, 31.4, 24, L=18, wall=MUD)
    [lamp_at(c, r, p, u=u) for c, r, p, u in ((8, 12, 2.4e4, 8), (25, 16, 2.4e4, 2), (35, 8, 2.2e4, 8), (22, 31, 2.4e4, 2), (37, 32, 2.4e4, 2), (30, 35, 2.4e4, 2))]
    end([('terra_front', 7, 13, 0), ('locke_front', 18, 20, 0), ('terra_front', 25, 17, 0), ('locke_up', 34, 16, 0), ('terra_front', 23, 30, 0), ('locke_front', 31, 35, 0), ('terra_front', 41, 31, 0), ('locke_front', 22, 39, 0), ('locke_front', 16, 16, 0)])
def oldway():                                                                                                        # what is left of the walls under the old town; it comes out far from the soldiers
    H = 64; x0 = 1483; warren(_ways((94, 57)), 0, H, STONE, 'prison', gaps=[(94, 56)], skip=[(93, 43, 'N'), (95, 44, 'N'), (95, 44, 'E'), (93, 52, 'N'), (95, 52, 'N')], over={(93, 52): 42, (95, 52): 42, (92, 53): 42, (96, 53): 42, (93, 43): 44}, plank=False)
    G.name('walls'); laid([(x0, 682), (1525, 682)], 0, 46, STONE, {0: [(16, 42, 0, 36)]}); laid([(1525, 682), (1575, 682)], 0, H, STONE, {0: [(29.6, 45.4, 20, 56)]}); flank((1575, 682), (1575, 703), 0, H, kind=STONE, full=.2); laid([(x0, 826), (1541, 826)], 0, 42, STONE, {0: [(16, 42, 0, 34)]})
    paved([(1517, 674, 1573, 704)], 0, 'prison'); G.name('sills'); front([(1541, 704), (1577, 704)], 0, plank=False); stairs(1528, 1554, 695, 0, 24, 15, under=0, kind=STONE, posts=(1, 0)); landing(1554, 1573, 684, 702.6, 24, kind='prison', fascia=False); G.name('newels'); railing([P(1554, 701.4, 24), P(1572, 701.4, 24)], ends=(1, 0)); G.name('under'); courses(north(1554, 1573, 702.), 0, 23, thick=2, kind=STONE, **BOND[STONE]); portal(north(1525, 1575, 682), 37.5, 15, 31.4, 24, L=18, wall=STONE)
    for y, h in ((682, 36), (826, 34)): f = north(x0, 1541, y-3); grille(f, 16.4, 41.6, h+1, h-8.)                        # a gate of bars, drawn up
    [pier(x, 553, 0, H) for x in (1528, 1560, 1592)]; G.name('lights'); torch(Face(P(1518, 560.4, 0), P(1538, 560.4, 0)), 10, 36, 2.8e4); torch(north(x0, 1525, 682), 8, 28, 2.0e4); [chest_of(i) for i in range(3)]
    G.name('basin'); lathe(P(1528, 856, 0), [(0, 0), (4.2, 0), (4.6, .8), (3.2, 2.), (3.4, 5.), (6.2, 8.), (6.4, 9.6), (5.4, 9.6), (4.8, 8.4), (0, 8.2)], STONE, 20, tone=.6); lathe(P(1528, 856, 8.4), [(4.9, 0), (0, .05)], STEEL, 20, tone=.05)
    way_out(94, 57, 0, mat=False, kind='prison'); end([('terra_front', 97, 37, 0), ('locke_front', 100, 41, 0), ('locke_front', 94, 44, 0), ('terra_front', 96, 42, 0), ('locke_front', 94, 54, 0), ('terra_front', 94, 50, 0)])

globals()[plan.NAME]()
