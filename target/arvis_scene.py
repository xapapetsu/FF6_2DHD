"""Builds the inside of Arvis's house.  blender -b --factory-startup --python arvis_scene.py -- <work folder>   See house_build.sh"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from room_kit import *; import arvis_plan as plan
ZB = plan.Z_BED; HALL, BIG, BED_ = 64., 62., 62.; reseed(17); north = lambda x0, x1, y, z=0.: Face(P(x0, y, z), P(x1, y, z))

# ---- floors, steps and the dark between the rooms
G.name('floor'); flags(74, 168, 182, 256, 0); flags(110, 256, 130, 273, 0); flags(158, 256, 326, 336, 0); flags(189, 336, 291, 352, 0); flags(186, 136, 324, 208, ZB); flags(324, 136, 342, 192, ZB)
G.name('steps'); x0, x1, ya, yb = plan.STAIR; n = 8
for j in range(n):                                                                                                   # eight steps of stone behind the door
    y = yb-(yb-ya)*(j+.5)/n; z = ZB*(j+1)/n; m = x0+R.uniform(5, 11)
    for a, b in ((x0-1.8, m), (m, x1+1.8)): boxes(P((a+b)/2, y-.2, z-2.2-1.1), I3, ((b-a)/2-.1, (yb-ya)/n/2+.5, 2.2), COBBLE, .4, R.uniform(.35, .75))
for s, a, b in ((1, (x0-3.6, 247), (x0-3.6, ya)), (-1, (x1+3.6, ya), (x1+3.6, 247))): courses(Face(P(*a, 0), P(*b, 0)), 0, 44, thick=2.5, span=lambda v, s=s: ((0, 39) if v < 25 else (0, max(39-(v-25)*2, 1))) if s > 0 else ((0, 39) if v < 25 else (min((v-25)*2, 38), 39)))
slope = lambda y: ZB+(y-200)*.88-3
for a, b in ((181, x0-2), (x1+2, 345)): black([P(a, 211, ZB+1.5), P(b, 211, ZB+1.5), P(b, 247, slope(247)), P(a, 247, slope(247))])
black([P(x0-3, 226, 36), P(x1+3, 226, 36), P(x1+3, 247, slope(247)), P(x0-3, 247, slope(247))]); black([P(182, 128, 60), P(187, 128, 60), P(187, 250, 58), P(182, 250, 58)])

# ---- walls.  Hall: an alcove between two piers.  Bedroom: one pier.  Big room: two piers and the fireplace
G.name('walls')
run([(75.2, 183), (90, 183), (92.5, 186), (104, 186), (108, 170), (148, 170), (152.5, 186), (163.5, 186), (166, 183), (181, 183)], 0, HALL, holes={4: [(23, 35, 26, 46)]}, plain=(1, 2, 6, 7), bare={4: [(3.5, 18)]})
side((75.2, 257), (75.2, 183), 0, HALL); f = Face(P(181, 183, 0), P(181, 254, 0)); courses(f, 0, 60, thick=3.5); panels(f, 27, 70)
run([(187, 137.5), (271, 137.5), (273.5, 149.5), (282.5, 149.5), (285.5, 137.5), (341, 137.5)], ZB, BED_, holes={0: [(46, 62, 24, 44)], 4: [(18.7, 34.7, 0, 33)]}, plain=(1, 2, 3), bare={0: [(18.5, 40), (69.4, 84)]})
side((187, 209), (187, 137.5), ZB, BED_); side((341, 137.5), (341, 193), ZB, BED_)
run([(181, 254), (187.5, 254), (190, 263.5), (201, 263.5), (204, 254), (270, 254), (273.4, 262.5), (284, 262.5), (286.6, 254), (305.8, 254), (325, 254)], 0, BIG, holes={8: [(1.6, 17.6, 0, 33)]}, plain=(0, 1, 2, 3, 5, 6, 7, 9), bare={4: [(0, 66)]})
side((325, 254), (325, 337), 0, BIG, full=.3)
G.name('sills'); sill([(76, 256), (108, 256)], 0); sill([(132, 256), (157, 256), (157, 336), (189, 336), (189, 352), (291, 352), (291, 336), (325, 336)], 0); sill([(188, 208), (285, 208)], ZB, 2.4, 3.4); sill([(307, 208), (324, 208), (324, 192), (341, 192)], ZB, 2.4, 3.4)
for x in (109, 131): boxes(P(x, 257.5, 2), I3, (1.8, 2., 3.), WOOD, .4, .4); beam(P(x, 258, 1), P(x, 273, 1), 2.2, 3.2, COBBLE, tone=.6)
boxes(P(120, 274.4, -.6), I3, (10.4, 1.8, 1.2), COBBLE, .4, .75)
G.name('newels')
for x in (x0-2.4, x1+2.4): lathe(P(x, 209.6, ZB), [(0, 0), (1.3, 0), (1.3, 1), (.9, 1.5), (.9, 5), (1.3, 5.6), (1.1, 6.6), (0, 7.2)], WOOD, 10, tone=.7)

# ---- doors.  Each is there twice, shut and open; the mod shows the right one
G.name('doors')
f = north(286.6, 305.8, 254); frame(f, 1.6, 17.6, 33); f = north(285.5, 341, 137.5, ZB); frame(f, 18.7, 34.7, 33)
for x, y, z, (_, _, _, shut, open_) in ((288.3, 255, 0, plan.DOORS[0]), (304.3, 138.5, ZB, plan.DOORS[1])): G.part = shut; leaf((x, y), 0., 15.8, 32.8, z); G.part = open_; leaf((x-.1, y-.6), math.radians(90), 15.8, 32.8, z, (-1,)); G.part = 0
G.name('outside')                                                                                                    # behind the back door: snow in the blue night
x, y = np.meshgrid(np.linspace(299, 325.4, 24), np.linspace(92, 132, 26)); sheet(np.stack([x-OX, OY-y, ZB-.5+1.8*np.clip(fbm(x*.1, y*.1, 12)-.2, 0, 1)*np.clip((np.abs(x-312.2)-5)/7, 0, 1)], 2)[::-1], SNOW); rekind(GLASS); glow(.0, .5, .3)

# ---- the fireplace: brick, almost three metres wide, a chimney breast that gets narrower
FY = 267; G.name('fireplace'); f = north(211, 253, FY); ARCH = (21, 5.5, 8.2); br = dict(h=2.7, wide=(4.6, 7.4), kind=BRICK, bevel=.28, spread=.38); courses(f, 0, 19, arch=ARCH, thick=2.4, back=False, **br); voussoirs(f, ARCH)
for a, b in (((211, 254), (211, FY)), ((253, FY), (253, 254))): courses(Face(P(*a, 0), P(*b, 0)), 0, 19, thick=2, back=False, **br)
courses(north(222, 242, FY-10), 0, 16, thick=.5, back=False, h=2.7, wide=(4.6, 7.4), kind=BRICK, spread=.12); G.s[-1][:, 0] *= .3
for a, b in (((223.2, FY-1.5), (223.2, FY-10)), ((240.8, FY-10), (240.8, FY-1.5))): courses(Face(P(*a, 0), P(*b, 0)), 0, 13, thick=.5, back=False, h=2.7, wide=(4., 7.), kind=BRICK, spread=.15); G.s[-1][:, 0] *= .4
boxes(P(232, FY-6, 16.6), I3, (20.6, 4.6, 2.2), BRICK, .2, .0)
for i in range(9): f.box(-1.4+44.8*i/9+.1, -1.4+44.8*(i+1)/9-.1, 19.1, 22.3, -12, 2.4, BRICK, .4, R.uniform(.7, 1.))
f.box(-2.4, 44.4, 22.3, 23.9, -12.6, 3.3, WOOD, .45, .8)
for a, b, v0, v1, y in ((213.5, 250.5, 23.9, 32, FY-5.5), (217.5, 246.5, 32, 38, FY-6.2), (221.5, 242.5, 38, BIG+4, FY-7)):
    q = north(a, b, y); courses(q, v0, v1, thick=5.2, back=False, **br); [courses(Face(P(*s, 0), P(*e, 0)), v0, v1, thick=2, back=False, **br) for s, e in (((a, 254.5), (a, y)), ((b, y), (b, 254.5)))]; m = 6 if v1 < 60 else 0
    for i in range(m): L = q.len; q.box(L*i/m+.08, L*(i+1)/m-.08, v1-1.2, v1+.5, -5.6, .9, BRICK, .35, R.uniform(.7, .95))
for i in range(5): f.box(5+6.4*i+.1, 11.4+6.4*i-.1, -.4, .5, 1., 7.+R.uniform(-.3, .3), COBBLE, .3, R.uniform(.2, .6))
G.name('fire'); c = P(232, FY-5, 0)
for y in (-2.2, 2.2): beam(c+(-7, y, 2.2), c+(7, y, 2.2), .8, .8, IRON, tone=.7); [beam(c+(s*6.4, y, 0), c+(s*6.4, y, 5.4 if y < 0 else 2.4), .9, .9, IRON, tone=.7) for s in (-1, 1)]
for a, b, r in (((-7, 1.6, 3.6), (6.6, .4, 3.8), 1.45), ((-6.2, -1.4, 3.5), (7, -1.1, 3.4), 1.3), ((-5, -.4, 5.7), (5.4, 1.1, 6.1), 1.2)): limb(c+np.array(a), c+np.array(b), r, r*.9, WOOD, 10, .0)
boxes(np.array([c+(R.uniform(-6.6, 6.6), R.uniform(-3, 3), R.uniform(.5, 1.6)) for _ in range(60)]), turned(.4), (.75, .7, .55), GLASS, .2); glow(.25, .05, 1.)
for u, v, h, w in ((-4.4, .2, 6, 1.5), (-1.9, -.7, 9., 1.8), (.6, .6, 10.8, 2.), (2.9, -.6, 7.6, 1.6), (5., .4, 5, 1.2), (-.6, -1.6, 5.4, 1.3), (1.9, -1.8, 4.6, 1.)): lathe(c+(u, v, 3.4), [(.1, 0), (w*.8, h*.12), (w, h*.28), (w*.72, h*.52), (w*.34, h*.78), (.04, h)], GLASS, 9, squash=.55); glow(1., .05, 1.)
lamps.append((P(232, FY+5.5, 13), -5.6e4))

# ---- hall
G.name('clock'); grandfather_clock(118.7, 177.4, 0); G.name('armour'); suit_of_armour(171.2, 200, 0)
G.name('windows'); f = north(108, 148, 170); night_window(f, 29, 36, 6, 10); w = north(187, 271, 137.5, ZB); night_window(w, 54, 34, 8, 10)
beam(w.p(40.4, 47, 3.4), w.p(67.6, 47, 3.4), .8, .8, BRASS); [ball(w.p(54+s*13.9, 47, 3.4), .95, BRASS, .9) for s in (-1, 1)]; curtain(w, 41., 47.4, 21, 47, RED, 3.4, -1); curtain(w, 60.6, 67., 21, 47, RED, 3.4, 1)
G.name('cloaks'); cloak(north(76, 90, 183), 7.2, 36, GREEN, 20.5)
G.name('rugs')
def big(u, v, W, H):                                                                                                 # gold and green on brown: a border of bands, a field of lozenges with a star in each
    e = np.minimum(W/2-np.abs(u), H/2-np.abs(v)); a = np.abs((u/12.4+.5) % 1-.5)*2; b = np.abs((v/11.6+.5) % 1-.5)*2; d = a+b; k = np.full(u.shape, WOOD); t = np.full(u.shape, .6); s = lambda m, kk, tt: (k.__setitem__(m, kk), t.__setitem__(m, tt))
    s(np.abs(d-1) < .16, BRASS, .16); s(np.abs(d-1) < .05, GREEN, .8); s(d < .56, GREEN, .7); s(d < .34, BRASS, .32); s(d < .15, RED, .9); s(d > 1.60, RED, .75); s(d > 1.82, BRASS, .5)
    s(e < 9.4, WOOD, .45); s((e > 7.4) & (e < 8.4), BRASS, .40); z = np.where(H/2-np.abs(v) < W/2-np.abs(u), u, v); q = np.abs((z/6+.5) % 1-.5)*6; m = (e < 7) & (e > 2.6); s(m & (q < 2.4-np.abs(e-4.8)), GREEN, .75); s(m & (q < 1.2-np.abs(e-4.8)), BRASS, .55); s(e < 2.4, BRASS, .15); s(e < 1.2, GREEN, .55); return k, t
def small(u, v, W, H):                                                                                               # brown and ochre, bands around slanting strokes
    e = np.minimum(W/2-np.abs(u), H/2-np.abs(v)); k = np.full(u.shape, WOOD); t = np.full(u.shape, .8); s = lambda m, kk, tt: (k.__setitem__(m, kk), t.__setitem__(m, tt)); s((e % 4.6) < 1.6, BRASS, .3); s(((e+1.4) % 9.2) < .9, RED, .75); m = e > 11; s(m, WOOD, .65); s(m & (((u+v*.8) % 7) < 2.2) & (np.abs(v % 6-3) < 2.1), BRASS, .5); return k, t
rug(193, 275.6, 271, 321, 0, big, .75, 2.2); rug(289.5, 146, 335.5, 188.5, ZB, small, .75); rug(114, 258.4, 126, 268.4, 0, lambda u, v, W, H: (np.where((np.abs(v) % 3) < 1.4, WOOD, PLASTER), np.where(np.minimum(W/2-np.abs(u), H/2-np.abs(v)) < 1, .1, .45)), .7)

# ---- bedroom
G.name('bed'); bed(*plan.BED, ZB, plan.ASLEEP[3]); G.name('drawers'); f = north(257.6, 269.8, 139.7, ZB); drawers(f, .8, 11.6); books(f, 7.6, 11.2, 14.2, 2, 6.4, (3.4, 4.8))
G.name('lights'); oil_lamp(f.p(3.8, 14.4, 5.4), 2.5e4)
G.name('shelf'); f = north(187, 271, 138.4, ZB); f.box(4.5, 15.5, 31, 32.1, .4, 4.6, WOOD, .25, .8); [f.bar((u, 27.8), (u, 31), 1., .6, 3.4, WOOD) for u in (6, 14)]; books(f, 5.4, 11.4, 32.1, 1.2, 4.2, (4, 5.6)); jar(f.p(13.6, 32.1, 2.6), 1.3, 4.2, BRICK, .8)

# ---- big room
G.name('mantel'); f = north(211, 253, FY); z = 24.; [candle(f.p(u, z, -1.5), h) for u, h in ((3, 6.), (6.4, 4.2), (39, 5.4))]; jar(f.p(34.4, z, -1.8), 1.9, 5.4, PAVING, 1.); boxes(f.p(12, z+.9, -1.6), turned(.2), (2.6, 1.8, .8), GREEN, .2, .7); boxes(f.p(12.2, z+2.4, -1.6), turned(-.1), (2.3, 1.6, .7), RED, .2, .7)
G.name('picks'); pickaxes(north(221.5, 242.5, FY-6.2), 10.5, 49, .84)
G.name('wood'); woodpile(255.6, 269.4, 263.6, 0, 12); G.name('tools'); q = P(207.4, 261.5, 0); lathe(q, [(0, 0), (2.2, 0), (2.2, .6), (.5, 1.), (.5, 14), (1.6, 14.4), (1.6, 15), (0, 15.4)], IRON, 12, tone=.7); [beam(q+(s*1.4, -1., 2.), q+(s*1.4, -.6, 13.6), .5, .5, IRON, tone=.9) for s in (-1, 0, 1)]; boxes(q+(-1.4, -1., 3), I3, (1.1, .25, 1.6), IRON, .2, .9); boxes(q+(1.4, -1., 2.8), I3, (.9, .6, 1.2), WOOD, .3, .8)
G.name('bookcase'); bookcase(north(308.8, 321.4, 255.6), 0, 12.6, 36, 7.4, 5); G.name('jar'); jar(P(184, 261, 0), 3.7, 11, BRICK, .55)
for k in range(7): t = R.uniform(0, 6.3); a = P(184, 261, 9); b = a+(math.cos(t)*2.6, math.sin(t)*1.2, 11+R.uniform(-2, 3)); beam(a, b, .35, .35, WOOD, tone=.4); [beam(a+(b-a)*q, a+(b-a)*q+(R.uniform(-1.6, 1.6), R.uniform(-.8, .8), 2.4), .25, .25, WOOD, tone=.5) for q in (.55, .75, .9)]
G.name('lights'); sconce(north(273.4, 284, 262.5), 5.3, 35, 3.0e4); sconce(north(92.5, 104, 186), 5.75, 35, 3.4e4)
G.name('bed'); tucked(*plan.BED, ZB, plan.ASLEEP[4])
finish(plan, ((.20, .58, .76), 1.2), [(137, 165.8, 36, 5.9, 9.9), (241, 133.3, ZB+34, 7.9, 9.9)], [('terra_front', 12, 18, 0), ('locke_front', 16, 19, 0), ('terra_up', 14, 21, 0), ('locke_up', 18, 17, 0), ('terra_front', 8, 13, 0), ('locke_front', 10, 15, 0), ('terra_front', 15, 11, 0), ('locke_front', 18, 11, 0)])
