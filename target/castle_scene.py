"""Figaro Castle in the desert (map 21; map 587, where it dives, shows the same).  blender -b --factory-startup --python castle_scene.py -- <work folder> core|wings      See castle_build.sh
Where everything stands is in castle_levels.py, what it is made of in castle_kit.py.  Every section has a part number of its own, so that the renderer can move it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from castle_kit import *; import castle_levels as C
what = sys.argv[sys.argv.index('--')+2]; MID = C.MIDDLE

def rounds(section, mx=lambda x: x):
    G.name('towers')
    for i, (s, x, y, r, z, spin) in enumerate(C.ROUND):
        if s != section: continue
        X = mx(x); west = X < MID; reseed(700+i*7+(0 if mx(0) == 0 else 3)); turn = (1 if (i+west) % 2 else -1)*(2.1+.5*(i*.37 % 1))
        if s == 'wing': w = [(270, 66, 0)]*0+[(270, 92, 0)] if y > 400 else [(270, WR-2, 0)]; tower(X, y, r, z, 0, turn, w, y > 400)
        elif y > 640: tower(X, y, r, z, 0, turn, [(270, 58, 0)], True)
        elif 530 < y < 540: tower(X, y, r, z, 0, turn, [(270, 52, 0)], True)
        elif y > 540: tower(X, y, r, z, C.GATE_ROOF, turn, [], False, foot=False, deep=20.)
        elif y > 400: tower(X, y, r, z, C.YARD, 0, [(270, C.YARD+44, X in (336+160, 0))], False, deep=C.YARD+60. if abs(X-MID) > 100 else 30.)
        elif y > 240: tower(X, y, r, z, C.TERRACE, turn, [(270, C.TERRACE+58, X < MID)], False, deep=20.)
        elif y > 200: tower(X, y, r, z, C.TERRACE, turn, [(270, C.TERRACE+16, 0)], False, deep=C.TERRACE+60.)
        else: tower(X, y, r, z, C.KEEP_ROOF, turn, [], False, foot=False, deep=16. )
WR = C.WING_ROOF
def corners(x0, y0, x1, y1, z0, z1, on=(1, 1)):                                                                          # long and short stones up the corners that face us
    for x, s, k in ((x0, 1, on[0]), (x1, -1, on[1])):
        for i, z in enumerate(np.arange(z0, z1-3, 6.4)) if k else (): a, b = (9, 5) if i % 2 else (5, 9); box_(min(x-s*.9, x+s*a), y1-b, max(x-s*.9, x+s*a), y1+.9, z+.12, z+6.2, TRIM, .5)
def lintel(f, u, z, w): f.box(u-w/2, u+w/2, z, z+2.4, -2, 2.6, TRIM, .5), f.box(u-w/2-2, u+w/2+2, z+2.3, z+4, -2, 3.6, TRIM, .5)

def clear(x0, y0): return lambda x, y: -.6*np.exp(-(((x-x0)/15)**4+((y-y0)/14)**4))                                             # nobody lets a hatch fill up with sand
def core():
    G.part = C.CORE; Y, T, H, K, W = C.YARD, C.TERRACE, C.HALL_ROOF, C.KEEP_ROOF, C.GATE_ROOF; D = -C.DEEP
    # ---- the outer walls of the great block, from the sand up to the courtyard and the terrace
    reseed(21); G.name('walls')
    for x in (320, 592):
        west = x == 320; a, b, c = (224, 344, 526) if west else (526, 344, 224); f = side(x, 224, x, 526) if west else side(x, 526, x, 224); u = lambda y: y-224 if west else 526-y
        lo, hi = sorted((u(C.BRIDGE[1]-3), u(C.BRIDGE[3]+3))); wall(f, 0, 302, D, Y, [], big=0, h=6.2); l0, l1 = sorted((u(224), u(344))); wall(f, l0, l1, Y, T, [(lo, hi, C.GALLERY[0]-4, C.GALLERY[1]+16)]); battlement(f, T, *sorted((u(224), u(338)))); battlement(f, Y, *sorted((u(414), u(518))))
        m0, m1 = sorted((u(342), u(410))); wall(f, m0, m1, Y, H, [(lo, hi, C.GALLERY[0]-4, C.GALLERY[1]+16)])                # the side of a hall, with the mouth that takes in the bridge
        f.box(lo, hi, C.GALLERY[0]-4, C.GALLERY[1]+16, -70, -68, DARK, .01, .2); [f.box(a_, b_, c_, d_, -5, 2.6, TRIM, .6) for a_, b_, c_, d_ in ((lo-4, lo, C.GALLERY[0]-6, C.GALLERY[1]+18), (hi, hi+4, C.GALLERY[0]-6, C.GALLERY[1]+18), (lo-5, hi+5, C.GALLERY[1]+16, C.GALLERY[1]+21), (lo-5, hi+5, C.GALLERY[0]-9, C.GALLERY[0]-4))]
    f = side(592, 224, 528, 224); wall(f, 0, 64, D, T); battlement(f, T); f = side(384, 224, 320, 224); wall(f, 0, 64, D, T); battlement(f, T)
    for x, west in ((384, 1), (528, 0)): f = side(x, 168, x, 224) if west else side(x, 224, x, 168); wall(f, 0, 56, D, T); battlement(f, T)
    for a, b in ((400, 384), (528, 512)): f = side(a, 168, b, 168); wall(f, 0, 16, D, T); battlement(f, T)
    corners(320, 224, 592, 526, D, Y-20); corners(320, 224, 592, 344, Y-6, T-20)
    for x0, x1 in ((320, 392), (520, 592)):                                                                              # the front of the yard on both sides of the gatehouse, each with its small door
        f = side(x0, 526, x1, 526); d = (376 if x0 == 320 else 536)-x0; G.name('walls'); wall(f, 0, 72, D, Y, [(d-11.4, d+11.4, -4, C.SIDE_SILL+33.6)], big=0); battlement(f, Y); f.box(d-6, d+6, C.SIDE_SILL+35, C.SIDE_SILL+44, .2, 1.1, IRON, .2, .3); bolts(f, [(d+a, C.SIDE_SILL+b) for a in (-4.8, 4.8) for b in (36.2, 42.8)], 1.1); G.name('doors'); small_door(f, d, C.SIDE_SILL, 16, 30, C.SMALL, 90+x0); f.box(d-11, d+11, -4, C.SIDE_SILL, -8, -.3, TRIM, .4); G.name('walls')
        west = x0 == 320; f = side(392, 524, 392, 527) if west else side(520, 527, 520, 524); wall(f, 0, 3, D, Y); f = side(392, 530, 404, 530) if west else side(508, 530, 520, 530); wall(f, 0, 12, D, Y); battlement(f, Y)      # and the corner between it and the gatehouse
    # ---- the gatehouse
    reseed(22); f = side(400, 638, 512, 638); wall(f, 0, 112, D, W, [(56-23, 56+23, -6, C.GATE_SILL+39)]); battlement(f, W); lintel(f, 56, C.GATE_SILL+43, 50); G.name('doors'); gate(f, 56, C.GATE_SILL, 32, 34, (C.LEFT, C.RIGHT), 31); G.name('walls'); f.box(33, 79, -4, C.GATE_SILL, -8, -.3, TRIM, .5)
    for x, west in ((400, 1), (512, 0)): f = side(x, 530, x, 638) if west else side(x, 638, x, 530); wall(f, 0, 108, D, W, big=0); battlement(f, W)
    f = side(512, 530, 400, 530); wall(f, 0, 112, C.PASSAGE-6, W, [(56-17, 56+17, C.PASSAGE-6, C.PASSAGE+33)]); battlement(f, W, corbels=False); way_in(f, 56, C.PASSAGE, 30, 32, 32, 30)
    for s in (-1, 1): box_(MID+s*18 if s > 0 else MID-22, 527, MID+22 if s > 0 else MID-18, 532, C.PASSAGE, C.PASSAGE+33, TRIM, .5)
    box_(MID-24, 526, MID+24, 532, C.PASSAGE+32, C.PASSAGE+36, TRIM, .5)
    # ---- the two halls beside the stairs
    for x0, x1, k in ((320, 432, 0), (480, 592, 1)):
        reseed(40+k); f = side(x0, 410, x1, 410); m = (x0+x1)/2-x0; G.name('walls'); wall(f, 0, 112, Y-4, H, [(m-22, m+22, Y-4, Y+37)]); battlement(f, H); lintel(f, m, Y+40, 48); G.name('doors'); gate(f, m, Y, 32, 32, (C.LEFT, C.RIGHT), 41+k); G.name('walls'); base(x0+4, 400, x1-4, 412, Y)
        for x, west in ((x0, 1), (x1, 0)):
            f = side(x, 340, x, 410) if west else side(x, 410, x, 340); inner = (x == 432) or (x == 480)
            if inner: wall(f, 0, 70, Y-4, H)
            battlement(f, H, corbels=True)
        f = side(x1, 340, x0, 340); wall(f, 0, 112, T-4, H); battlement(f, H)
        G.name('floors'); cx = (x0+x1)/2; sky_ = lambda a, b: any(abs(a-cx-s*16) < 8 and abs(b-376) < 8 for s in (-1, 1)); base(x0, 340, x1, 410, H); floor(x0+4, 344, x1-4, 406, H, 11., SLAB, .38, 50+k, sky_); [grating(cx+s*16-7.4, 368.6, cx+s*16+7.4, 383.4, H) for s in (-1, 1)]; drift(x0+6, 346, x1-6, 404, H, 60+k, 1.3, .60)
    # ---- the keep
    reseed(23); G.name('walls'); f = side(400, 238, 512, 238); wall(f, 0, 112, T-4, K, [(56-22, 56+22, T-4, T+37)]); battlement(f, K); lintel(f, 56, T+40, 50); G.name('doors'); gate(f, 56, T, 32, 32, (C.LEFT, C.RIGHT), 33); G.name('banner'); banner(f, 56, T+77, 25, 29); G.name('walls')
    for x, west in ((400, 1), (512, 0)):
        f = side(x, 56, x, 238) if west else side(x, 238, x, 56); wall(f, 0, 182, D, K, big=0); battlement(f, K)
        for y in (110, 150, 190): u = y-56 if west else 238-y; f.box(u-5, u+5, D, K-26, -1, 6, WALL, .6, .5) if 0 else [f.box(u-5+.3*(k % 2), u+5-.3*(k % 2), z, min(z+7.8, K-24), -1, 6-max(0, (z-120)*.03), WALL, .6) for k, z in enumerate(np.arange(D, K-26, 8.))]; f.box(u-5.6, u+5.6, K-26, K-22, -1, 5, TRIM, .6)      # buttresses
    f = side(512, 56, 400, 56); wall(f, 0, 112, D, K); battlement(f, K); corners(400, 56, 512, 238, D, K-20, (0, 0))
    G.name('floors'); hx, hy = C.HATCHES[1][1:3]; base(400, 56, 512, 238, K); floor(404, 60, 508, 234, K, 12.5, SLAB, .40, 24, lambda a, b: abs(a-hx) < 11 and abs(b-hy) < 10); hatch(hx, hy, K); drift(406, 62, 506, 232, K, 25, 1.4, .60, clear(hx, hy)); [lathe(P(x, 196, K), [(3.2, -1), (3.2, 13), (4.2, 13.2), (4.2, 15), (2.4, 15), (2.4, 10), (0, 10)], BRONZE, 16, tone=.5) for x in (424, 488)]
    # ---- floors of the terrace, the courtyard and the gatehouse
    reseed(24); base(320, 224, 592, 344, T); base(384, 168, 528, 224, T); door_ = lambda a, b: 402 < a < 510 and b < 236; floor(324, 172, 588, 340, T, 8.2, COBBLES, .34, 26, lambda a, b: door_(a, b) or (b < 227 and not 386 < a < 526) or (432 < a < 480 and b > 336))
    base(320, 344, 592, 526, Y) if 0 else [base(*q, Y) for q in ((320, 392, 592, 490), (320, 490, 432, 526), (480, 490, 592, 526))]; floor(323, 392, 589, 527, Y, 8.2, COBBLES, .34, 27, lambda a, b: (432 < a < 480 and b > 491) or (396 < a < 516 and b > 529))
    steps(432, 480, 336, 392, T, Y, 8); steps(434, 478, 492, 524, Y, C.PASSAGE, 4); base(430, 520, 482, 531, C.PASSAGE); box_(432, 522, 480, 531, C.PASSAGE-2, C.PASSAGE, SLAB, .2)
    for x in (432, 480): s = 1 if x == 480 else -1; f = side(478, 524, 478, 490) if s > 0 else side(434, 490, 434, 524); f = side(x, 490, x, 526) if s > 0 else side(x, 526, x, 490); wall(f, 0, 36, C.PASSAGE-6, Y); box_(min(x-1.4, x+s*3.6), 489, max(x-1.4, x+s*3.6), 528, Y-.4, Y+2.6, TRIM, .5)
    mask_ = lambda x, y: .10*np.exp(-np.abs(x-456)/60.); drift(326, 230, 586, 338, T, 28, 1.6, .575); drift(326, 414, 586, 488, Y, 29, 1.8, .555); drift(326, 488, 430, 522, Y, 30, 1.6, .55); drift(482, 488, 586, 522, Y, 31, 1.6, .55); [drift(434, 392-56*(k+1)/8+.6, 478, 392-56*k/8-.8, Y+5*(k+1), 32+k, 1.1, .60) for k in range(8)]
    base(400, 530, 512, 638, W); floor(404, 534, 508, 634, W, 11.5, SLAB, .40, 34); drift(406, 536, 506, 632, W, 35, 1.5, .57); G.name('floors'); [grating(a-6, 580, a+6, 592, W) for a in (438, 474)]
    # ---- the ways up from the sand
    G.name('steps'); steps(434, 478, 638, 688, C.GATE_SILL, 0, 6, kind=TRIM); [steps(x-8, x+8, 526, 556, C.SIDE_SILL, 0, 4) for x in (376, 536)]
    for s in (-1, 1): X = MID+s*23.8; [box_(X-2.2, 640+k*9.4, X+2.2, 640+(k+1)*9.4-.2, -6, C.GATE_SILL+2.5-k*4.4, TRIM, .5) for k in range(5)]
    for s in (-1, 1):                                                                                                  # two braziers of iron in the yard, cold by day, and barrels of water against the wall
        c = P(MID+s*66, 470, Y); [beam(c+np.array((math.cos(a)*3.8, math.sin(a)*3.8, 0)), c+np.array((math.cos(a)*1.2, math.sin(a)*1.2, 9)), .8, .8, IRON) for a in (.5, 2.6, 4.7)]; lathe(c+(0, 0, 8.4), [(0, 0), (2.4, .2), (4.6, 2.6), (5.0, 4), (4.4, 4), (3.6, 2.4), (0, 2.)], IRON, 16, tone=.6)
    rounds('core')

def wing(east):
    G.part = C.WING_E if east else C.WING_W; m = C.MIRROR if east else (lambda x: x); lr = lambda a, b: tuple(sorted((m(a), m(b)))); D = -C.DEEP; F, B = C.WING_FRONT, C.WING_ROOF; x0, x1 = lr(144, 256); reseed(80+east); G.name('walls'); cx = m(200)
    f = side(x0, 446, x1, 446); wall(f, 0, 112, 0, F, [(56-11.4, 56+11.4, -4, C.WING_SILL+33.6)]); wall(f, 0, 112, D, 0, h=7); battlement(f, F); G.name('doors'); small_door(f, 56, C.WING_SILL, 16, 30, C.SMALL, 81+east); G.name('walls'); f.box(45, 67, -4, C.WING_SILL, -8, -.3, TRIM, .4)
    f.box(47, 65, C.WING_SILL+40, C.WING_SILL+58, .2, 1.2, IRON, .25, .3); bolts(f, [(a, C.WING_SILL+b) for a in (48.6, 56, 63.4) for b in (41.6, 56.4)], 1.2); G.name('pipes')
    for u in (30, 39, 73, 82): tube([f.p(u, -14, 3.6), f.p(u, F-23, 3.6), f.p(u, F-19, -1)], 2.5, BRONZE, 14, 27)
    G.name('walls'); f = side(x0, 356, x1, 356); wall(f, 0, 112, F-4, B); battlement(f, B)                               # the step between the two roofs
    for x, west in ((x0, 1), (x1, 0)):
        f = side(x, 280, x, 446) if west else side(x, 446, x, 280); u = lambda y: y-280 if west else 446-y; wall(f, 0, 166, D, F, big=0, h=6.); p, q = sorted((u(280), u(356))); wall(f, p, q, F, B); battlement(f, B, p, q); battlement(f, F, *sorted((u(358), u(446))))
        inside = (x == x1) != east
        if not inside: [f.box(a_-3, a_+3, 8, 84, 0, 2.2, IRON, .3, .4) for a_ in (u(330), u(400))]; [vent_(f, u(y), 40) for y in (365, 385)]
    f = side(x1, 280, x0, 280); wall(f, 0, 112, D, B); battlement(f, B)
    G.name('floors'); base(x0, 280, x1, 356, B); base(x0, 356, x1, 446, F); hx = cx; floor(x0+4, 284, x1-4, 352, B, 11.5, SLAB, .4, 84+east, lambda a, b: abs(a-hx) < 11 and abs(b-328) < 10); hatch(hx, 328, B); floor(x0+4, 360, x1-4, 442, F, 11.5, SLAB, .4, 86+east); drift(x0+6, 286, x1-6, 350, B, 88+east, 1.3, .625, clear(hx, 328)); drift(x0+6, 362, x1-6, 440, F, 90+east, 1.6, .55)
    engine(cx, 402, F)
    G.name('steps'); steps(cx-8, cx+8, 446, 484, C.WING_SILL, 0, 5); [box_(cx+s*10-1.8, 447+k*9, cx+s*10+1.8, 447+(k+1)*9-.2, -6, C.WING_SILL+2-k*5.4, TRIM, .45) for s in (-1, 1) for k in range(4)]
    # the bridge that slides into the core like a drawer
    G.name('bridge'); a, b = lr(C.BRIDGE[0], C.BRIDGE[2]); y0, y1 = C.BRIDGE[1], C.BRIDGE[3]; lo, hi = C.GALLERY; f = side(a, y1, b, y1); wall(f, 0, b-a, hi-9, hi, h=4.5); battlement(f, hi, corbels=False); row(f, 0, b-a, hi-11.5, hi-9, -1, 2.4, TRIM, 14); truss(f, 0, b-a, lo, hi-11, -2.4, .4, 7); f.box(0, b-a, lo+1, hi-11, -5, -3, DARK, .01, .4)
    g = side(b, y0, a, y0); wall(g, 0, b-a, hi-9, hi, h=4.5); battlement(g, hi, corbels=False); truss(g, 0, b-a, lo, hi-11, -2.4, .4, 7); boxes(P((a+b)/2, (y0+y1)/2, hi-6), I, ((b-a)/2, (y1-y0)/2-3, 3), DARK, .01, .4); boxes(P((a+b)/2, (y0+y1)/2, lo+.8), I, ((b-a)/2, (y1-y0)/2-1, .8), IRON, .2, .4); floor(a, y0+4, b, y1-4, hi, 9.5, SLAB, .38, 92+east); drift(a+1, y0+5, b-1, y1-5, hi, 94+east, 1.2, .57)
    G.name('treads'); t = lr(134, 178); w = lr(222, 266); [tread(*q, y) for q in (t, w) for y in (318, 420)]; rounds('wing', m)
def vent_(f, u, v): f.box(u-6, u+6, v, v+9, .2, 1.2, DARK, .1, .3); [f.box(*q, .2, 3., IRON, .3, .7) for q in ((u-7, u-5.8, v-1, v+10), (u+5.8, u+7, v-1, v+10), (u-7, u+7, v+9, v+10.4), (u-7, u+7, v-1.2, v))]; [f.box(u-5.8, u+5.8, v+a, v+a+.7, .8, 2.2, STEEL, .15, .5) for a in np.arange(1, 8.5, 2.)]
def engine(x, y, z):                                                                                                    # what drives the wing stands on its lower roof: a boiler with a flywheel under a plate, pipes that go down
    G.name('engines'); c = P(x-22, y, z); lathe(c+(0, 0, 9), [(0, 0), (6.4, .2), (7.8, 1.6), (7.8, 5), (8.5, 5.2), (8.5, 7), (7.8, 7.2), (7.8, 21), (8.5, 21.2), (8.5, 23), (7.8, 23.2), (7.8, 36), (8.5, 36.2), (8.5, 38), (7.8, 38.2), (7.8, 42.4), (6.4, 43.8), (0, 44)], BRONZE, 24, (1, 0, 0), .5); [box_(x-22+k-2.4, y-8, x-22+k+2.4, y+8, z, z+5.4, IRON, .4, .5) for k in (8, 36)]
    tube([P(x-14, y, z+16), P(x-14, y, z+23), P(x-14, y+24, z+23), P(x-14, y+24, z-3)], 1.6, BRONZE, 12, 12); tube([P(x+14, y, z+16), P(x+14, y, z+21), P(x+14, y-26, z+21), P(x+14, y-26, z-3)], 1.6, BRONZE, 12, 12); lathe(P(x, y, z+16.6), [(1.4, 0), (1.4, 3), (2.6, 3.2), (2.6, 5), (0, 5.6)], STEEL, 12, tone=.6)
    [grating(x+s*34-7, y-9, x+s*34+7, y+9, z) for s in (-1, 1)]
def posts():
    G.part = C.POSTS_; G.name('towers')
    for i, (x, y) in enumerate(C.POSTS): reseed(300+i); tower(x, y, 17, C.POST_TOP, 0, (1 if i % 2 else -1)*(2.3+.1*i), [], False)

if what == 'core': core()
else: posts(); wing(0); wing(1)
t, k, s, o = G.all(); lights = [(*P(MID-40, 246+16, C.TERRACE+66), 2.2e3), (*P(496, 412+16, C.YARD+52), 2.2e3)] if what == 'core' else []
np.savez(f'{out}/part_{what}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array(lights).reshape(-1, 4), fans=np.array(FANS).reshape(-1, 4)); print('PART', what, len(t), 'triangles', {n: int((o == i).sum()) for i, n in enumerate(G.names) if not n.startswith('fan')}, 'fans', len(FANS))
