"""South Figaro, the harbour town (map 38).  blender -b --factory-startup --python port_scene.py -- <work folder> ground|wall|north|south|green      See port_build.sh
Where everything stands is in port_levels.py, what it is made of in port_kit.py.  Water, lawns and the earth between the stones are added by port_write.py."""
import os, sys, time
started = time.time()
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from port_kit import *; import port_levels as L, port_kit as K, port_boats as boats, wilds
what = sys.argv[sys.argv.index('--')+2]; ALL = np.load(out+'/walk.npz')
T = 16

# ---- streets, quays, canals
def street(x, y): i, j = int(y-ALL_AT[1]), int(x-ALL_AT[0]); return 0 <= i < STREETS.shape[0] and 0 <= j < STREETS.shape[1] and STREETS[i, j]
STREETS, ALL_AT = ALL['street'], ALL['at']
def free(x, y, m=0.): c, r = int(x//T), int(y//T); return not any(L.wet(int((x+a)//T), int((y+b)//T)) for a in (-m, m) for b in (-m, m))
def cobbles():
    G.name('streets'); reseed(100); under = [(a+6, b+6, c-6, d-6) for a, b, c, d in L.TOP+L.LANDING]
    def skip(x, y): return not free(x, y, 2.5) or L.slab(int(x//T), int(y//T)) or L.built(x, y, -4) or L.inside(under, x, y) or any(a < x < c and b < y < d for _, a, b, c, d, _e in L.GREENS) or not street(x, y)
    for i, (x0, y0, x1, y1) in enumerate(((-300, 400, 112, 640), (40, -330, 560, 200), (112, 200, 480, 560), (480, 200, 900, 560), (600, -330, 860, 200), (112, 560, 480, 800), (480, 560, 800, 800), (900, 480, 1330, 620), (800, 560, 900, 720))): floor(x0, y0, x1, y1, 0., 7.6, COBBLES, .36, 110+i, skip, 1.2, .28, .34)
def slabs():
    G.name('quays'); reseed(200)
    flags([(a*T, p*T, (b+1)*T, (q+1)*T) for a, b, p, q in L.PAVED], .25, size=12.)
def banks():                                                                                                         # every edge between land and water: a wall that goes down, and the stones along its top
    G.name('banks'); reseed(300); c0, r0, c1, r1 = -19, -21, 84, 89; wet = np.array([[L.wet(c, r) for c in range(c0, c1+1)] for r in range(r0, r1+1)]); salt = np.array([[L.salt(c, r) for c in range(c0, c1+1)] for r in range(r0, r1+1)])
    def runs(m, other):
        for k in range(m.shape[0]):
            i = 0
            while i < m.shape[1]:
                if not m[k, i]: i += 1; continue
                j = i
                while j < m.shape[1] and m[k, j] and other[k, j] == other[k, i]: j += 1
                yield k, i, j; i = j
    def edge(f, sea, mouth=(), name=''):
        bed = L.SEA_BED if sea else L.CANAL_BED; holes = [(a, b, bed-1, t+4.) for a, b, z, t in mouth]
        for a, b, z, t in mouth: vault(f, a, b, z, t, bed)
        if name != 'N': wall(f, 0, f.len, max(bed, -42.), -4., holes, h=7.6, big=0, kind=QUAY, rough=.8) if f.len > 2 else None; row(f, 0, f.len, -4.2, 1.1, -5.4, 1.3, SLAB if sea else TRIM, 15. if sea else 11., .7)
        else: f.box(0, f.len, bed, -3, -3, -1, DARK, .1, .5); row(f, 0, f.len, -4.2, 1.1, -5.4, 1.3, SLAB if sea else TRIM, 15. if sea else 11., .7)
    hide = lambda x, y: L.inside(L.TOP, x, y)
    for k, i, j in runs(~wet[:-1] & wet[1:], salt[1:]):                                                                # land in the north, water in the south: the face we look at
        y = (r0+k+1)*T; x0, x1 = (c0+i)*T, (c0+j)*T
        if hide((x0+x1)/2, y-3): continue
        f = Face(P(x0, y), P(x1, y)); edge(f, salt[k+1, i], [(max(a, x0)-x0, min(b, x1)-x0, L.WATER+2, -2.4) for a, b, yy, _ in L.MOUTHS if yy == y and a < x1 and b > x0])
    for k, i, j in runs(wet[:-1] & ~wet[1:], salt[:-1]):
        y = (r0+k+1)*T; x0, x1 = (c0+i)*T, (c0+j)*T; hide((x0+x1)/2, y+3) or edge(Face(P(x1, y), P(x0, y)), salt[k, i], name='N')
    for k, i, j in runs((~wet[:, :-1] & wet[:, 1:]).T, salt[:, 1:].T): x = (c0+k+1)*T; edge(Face(P(x, (r0+j)*T), P(x, (r0+i)*T)), salt[i, k+1])      # water in the east
    for k, i, j in runs((wet[:, :-1] & ~wet[:, 1:]).T, salt[:, :-1].T): x = (c0+k+1)*T; edge(Face(P(x, (r0+i)*T), P(x, (r0+j)*T)), salt[i, k])
def harbour():
    G.name('harbour'); reseed(400)
    for c, r in ((3, 43), (6, 43), (9, 48), (11, 48), (14, 50), (16, 50), (22, 50), (24, 46), (24, 48), (27, 44), (28, 46), (31, 46), (35, 49), (38, 49), (41, 49), (44, 49), (46, 45), (46, 47), (54, 35)): right, left = L.wet(c+1, r), L.wet(c-1, r); bollard(c*T+(13.6 if right else 2.4 if left else 8), r*T+(8 if right or left else 13.6))
    for y in range(L.PAVED[5][2]*T+28, 78*T, 74): bollard(18*T+2.4, y), bollard(21*T-2.4, y+34)
    for x, y in ((9*T+11, 48*T+5), (36*T+3, 49*T+5), (22*T+14, 50*T+4)): rope_ring(x, y, .2)
    for x, y0 in ((17.8*T, 850), (21.2*T, 820), (17.8*T, 940), (21.2*T, 930)): lathe(P(x, y0, L.SEA_BED), [(3., 0), (2.8, 66), (3.2, 66.2), (3.2, 68), (0, 69.5)], WOOD, 12, tone=.35), lathe(P(x, y0, 2), [(3., 0), (3.3, .2), (3.3, 2), (3., 2.2)], IRON, 12)      # mooring posts beside the pier
    boats.fleet()
def kerbs():                                                                                                         # around the gardens
    for g, up in [(g, 0.) for g in L.GREENS]+[(g, L.WALL) for g in L.HIGH_GREENS]:
        n, a, b, c, d, on = g; G.name('kerbs'); G.up = up; reseed(500+ord(n))
        for k, p, q in (('N', (c, b), (a, b)), ('S', (a, d), (c, d)), ('E', (c, d), (c, b)), ('W', (a, b), (a, d))): k in on and row(Face(P(*p), P(*q)), 0, math.dist(p, q), -1.2, 2.1, -3.6, .4, TRIM, 9., .7)
        G.up = 0.

# ---- the town wall with its walks, the stairs, the ladder
def town_wall():
    G.name('town wall'); reseed(600); W = L.WALL; tunnels = L.TUNNELS
    for rects, z, low in ((L.TOP, W, -1.), (L.LANDING, L.TERRACE, -1.)):
        for k, at_, a, b in L.edges(rects):
            f = {'S': lambda: Face(P(a, at_), P(b, at_)), 'N': lambda: Face(P(b, at_), P(a, at_)), 'E': lambda: Face(P(at_, b), P(at_, a)), 'W': lambda: Face(P(at_, a), P(at_, b))}[k](); n = f.len; u = (lambda v: v-a) if k in 'SW' else (lambda v: b-v)
            if z < W and any(x0-1 < (at_ if k in 'EW' else (a+b)/2) < x1+1 and y0-1 < ((a+b)/2 if k in 'EW' else at_) < y1+1 for x0, y0, x1, y1 in L.TOP): continue      # inside the higher part
            if k != 'N':
                holes = []
                for x0, x1 in tunnels:
                    if k == 'S' and z == W and at_ == 200 and a < x0 and x1 < b: holes = [(x0-a-4, x1-a+4, L.CANAL_BED, 22.)]; vault(f, x0-a, x1-a, 2., 17., L.CANAL_BED, BRICK, 54., 5.4); wall(f, x0-a-4, x1-a+4, 21.8, 27, h=5.2, kind=BRICK)
                wall(f, 0, n, low, z-5.2, [(h[0], h[1], h[2], 22.) for h in holes], h=6.2, big=2, kind=BRICK); studs(f, z, 0, n)
            else: f.box(0, n, low, z-3, -3, -1, DARK, .1, .4)
            coping(f, z)
            cut = sorted((u(g0), u(g1)) if k in 'SW' else (u(g1), u(g0)) for g0, g, g1 in L.GAPS.get(k, ()) if g == at_ and a-1 <= g0 and g1 <= b+1); free_ = []; s = 0.
            for c0, c1 in cut: free_.append((s, c0)); s = c1
            free_.append((s, n)); G.name('railings')
            for s0, s1 in free_:
                if s1-s0 > 4: p, q = f.p(s0, 0, -.9), f.p(s1, 0, -.9); railing((p[0]+OX, OY-p[1]), (q[0]+OX, OY-q[1]), z+.4)
            G.name('town wall')
    flags(L.TOP, W, [q[1:5] for q in L.HIGH_GREENS]); [base(x0+1, y0+1, x1-1, y1-1, W-.6) for x0, y0, x1, y1 in L.TOP]
    flags(L.LANDING, L.TERRACE, L.TOP); [base(x0+1, y0-1, x1-1, y1-1, L.TERRACE-.6) for x0, y0, x1, y1 in L.LANDING]
def flight(x0, x1, ya, yb, z0, z1, n):                                                                               # steps that run along a wall, down from x0 (height z0) to x1 in the west
    d = (x1-x0)/n; h = (z0-z1)/n
    for i in range(n): a, b = x0+d*i, x0+d*(i+1); z = z0-h*(i+1); [box_(min(a, b)-(.9 if 1 else 0), p+.1, max(a, b), q-.1, z1-2 if j == 2 else z-4, z+R.uniform(-.12, .12), TRIM, .5, R.uniform(.3, .75)) for j, (p, q) in enumerate(((ya, (ya+yb)/2), ((ya+yb)/2, yb-2.2), (yb-2.2, yb)))]; box_(min(a, b), ya, max(a, b), yb-1, z1-2, z-3.6, DARK, .1, .5)
    f = Face(P(x1, yb), P(x0, yb)); k = 0
    for j in range(int((z0-z1)/6)+1):                                                                                  # the cheek that we look at
        v = z1+j*6.2; u0 = (v+3-z1)/(z0-z1)*(x0-x1) if j else 0
        if x0-x1-u0 > 4: row(f, max(u0, 0), x0-x1, v, min(v+6.1, z0-1), -3, .8, BRICK, 11., .45)
def stairs():
    G.name('stairs'); reseed(700); W, H = L.WALL, L.TERRACE; flight(691., 641., 677.5, 693., W, H, 8); flight(629., 585., 737.5, 754., H, 0., 8)
    for (xa, xb, y, za, zb) in ((691., 641., 692., W, H), (629., 585., 753., H, 0.)): railing((xa, y), (xb, y), za+.3, zb+.3, (1, 1), 11.5)
def ladder():
    G.name('ladder'); reseed(720); x, y = L.LADDER; a = P(x, y+6, 0); b = P(x, y-3.2, L.WALL+13)
    for s in (-5.6, 5.6): beam(a+(s, 0, -.5), b+(s*.92, 0, 0), 1.9, 1.5, WOOD, tone=.6, bevel=.35)
    for t in np.arange(.06, .96, .066): c = a+(b-a)*t; lathe(c+(-5.8, 0, 0), [(.78, 0), (.78, 11.6)], NEW, 8, (1, 0, 0), R.uniform(.3, .7))
    [boxes(P(x+s, y-3.4, L.WALL+.6), I, (1.3, 1.6, 1.), IRON, .2, .5) for s in (-5.4, 5.4)]
def wall_things():
    G.name('on the wall'); reseed(740); [cask(x, y, L.WALL) for x, y in ((196, 398), (184, 409), (168, 425))]; standing_sign(680, 519, L.WALL, 'teapot')

# ---- the houses
def north():
    reseed(1000); house('mansion', 208, 400, 223, 259, [38, 72], 'eaves', 27, [('door', 168, 0, .6), ('box', 168, 50), ('win', 18, 53), ('box', 44, 53)], dorm=[(232, True), (376, True)], west=True)
    reseed(1010); house('hall', 272, 352, 228, 336, [34, 64], 'gable', 45, [('box', 21, 44), ('box', 59, 44), ('big', 21, 11), ('big', 59, 11), ('loft', 0, 9, 11)], east=True, west=True, step=13.5)
    reseed(1020); house('side', 208, 272, 259, 307, [36], 'lean', 13, [('door', 40, 0, .45), ('win', 14, 13)], east=False, chim=[(262, 270, 30, 78)])
    reseed(1030); house('shops', 448, 592, 212, 256, [40], 'eaves', 27, [('small', 72, 20)], chim=[(486, 236, 40, 84)], foot=6); house('armour', 448, 512, 224, 291, [37], 'gable', 34, [('door', 24, 0, .5), ('small', 50, 21), ('loft', 0, 8, 9)], step=13); sign(Face(P(448, 291), P(512, 291)), 50, 13., 'sword')
    reseed(1040); house('arms', 528, 592, 224, 291, [37], 'gable', 34, [('door', 40, 0, .6), ('win', 13, 13), ('loft', 0, 8, 9)], step=13); sign(Face(P(528, 291), P(592, 291)), 57, 20., 'shield')
    reseed(1050); house('mill', 480, 576, 384, 416, [31], 'eaves', 24, [('win', 15, 12), ('win', 83, 12)], step=13)
    reseed(1060); house('niche', 656, 720, 304, 364, [34], 'gable', 32, [('win', 18, 12), ('win', 46, 12)], chim=[(706, 330, 34, 74)])
    stable()
    pump(*L.PUMPS[0], L.PUMP_FOOT, L.CANAL_BED, 1100); G.name('pump'); [box_(412, y-1.8, 452, y+1.8, -2.8, 1.4, WOOD, .4, .3) for y in (256.5, 267.5)]; pump(*L.PUMPS[1], L.PUMP_FOOT, L.CANAL_BED, 1110); G.name('pump'); [box_(x-1.8, 414, x+1.8, 431, -2.6, 1.4, WOOD, .4, .3) for x in (512, 544)]
    items(); G.name('goods'); reseed(1200)
    [cask(x, y) for x, y in ((361, 265), (361, 279), (520, 249), (104, 502), (103, 517))]
    crate(232, 472, 0, 15, 14, 14.5, .05), crate(231.5, 471.5, 14.5, 14, 13, 14, -.08), crate(216, 470, 0, 14, 13, 13, -.03), crate(232, 470, 28.5, 12, 11.5, 12, .12)
def stable():                                                                                                        # where one hires a bird: a wide gate that always stands open, straw, stalls, a lantern for whoever looks after them at night
    reseed(1070); house('stable', 112, 192, 486, 544, [47], 'gable', 37, [('gap', 40, 0, 49, 40)], step=12, chim=()); f = Face(P(112, 544), P(192, 544)); G.name('stable'); sign(f, 40, 57., 'bird', 1.6)
    for u in (14.2, 65.8): f.box(u-2.2, u+2.2, 0, 41, -4, 2.6, WOOD, .5, .35)
    f.box(11, 69, 40, 44.5, -4, 3, WOOD, .5, .4); bent(f, (16, 30), (25, 40), 1.8, 2.4, -2, 1.8), bent(f, (64, 30), (55, 40), -1.8, 2.4, -2, 1.8)
    G.name('in the stable'); box_(114, 486, 190, 541, -2., -.2, WOOD, .1, .2); back = Face(P(114, 489), P(190, 489)); wall_ = lambda g, n: [g.box(i*g.len/n+.1, (i+1)*g.len/n-.1, 0, 47, -1, 0, WOOD, .15, R.uniform(.1, .5)) for i in range(n)]; wall_(back, 14), wall_(Face(P(114.5, 542), P(114.5, 488)), 9), wall_(Face(P(189.5, 488), P(189.5, 542)), 9); box_(114, 487, 190, 541, 47, 49, DARK, .1, .3)
    for x in (134, 152, 170): box_(x-1.2, 489, x+1.2, 512, 0, 15, WOOD, .3, .4), box_(x-1.6, 510, x+1.6, 513.5, 0, 22, WOOD, .4, .5)
    for x0, x1 in ((115, 133), (153, 169)): box_(x0+1, 490, x1-1, 496, 6, 11, WOOD, .3, .5)
    for k in range(1500): x, y = R.uniform(115, 189), 489+R.random()**1.9*52; a = R.uniform(0, 6.3); beam(P(x, y, .9), P(x+math.cos(a)*5, y+math.sin(a)*5, 1.+R.random()*1.8), .42, .42, NEW, tone=R.uniform(.5, 1), bevel=.08)
    for x, y, t in ((180, 524, .1), (181, 510, -.1)): boxes(P(x, y, 4.6), flat_ax(t), (6.4, 5., 4.6), NEW, 1., .95)
    c = P(143, 515, 33); lathe(c, [(0, 0), (2., .1), (2., .8), (1.5, 1.1)], IRON, 10); lathe(c+(0, 0, 1.1), [(1.4, 0), (1.6, 2), (1.3, 3.8)], GLASS, 10, tone=.3); G.s[-1][:, 1:] = (.7, 1.); lathe(c+(0, 0, 4.9), [(2., 0), (1.4, 1.), (0, 1.6)], IRON, 10); beam(c+(0, 0, 6), c+(0, 0, 14), .4, .4, IRON)                                       # it is day: nobody has lit it
    reseed(1080); house('barn', 192, 224, 478, 512, [34], 'eaves', 20, [('win', 16, 12)], west=False, ends=(0, 1))
def items():                                                                                                         # the little shop up on the town wall
    z = L.WALL; reseed(1300); house('items', 660, 760, 481, 513, [39], 'eaves', 27, [('win', 14, 14), ('win', 87, 14)], z=z, chim=[(746, 495, 44, 84)]); house('items gable', 688, 736, 486, 528, [45], 'gable', 30, [('loft', 0, 9, 10)], z=z, step=12); house('items porch', 688, 736, 528, 547, [34], 'lean', 9, [('door', 24, 0, .5), ('small', 7, 17), ('small', 41, 17)], z=z, step=12)
def south():
    reseed(2000); house('inn', 224, 384, 562, 611, [31, 55], 'eaves', 31, [('door', 24, 0, .55), ('gap', 80, 0, 32, 31), ('box', 24, 37), ('win', 52, 37), ('box', 80, 37), ('small', 52, 14)], dorm=[(248, False), (280, True), (312, False)], chim=[(266, 582, 60, 104)], east=False); f = Face(P(224, 611), P(384, 611)); sign(f, 8, 20, 'ring'), sign(f, 42, 20, 'bed')
    G.name('alley'); [timber(q, 0, 31, step=13, braces='none') for q in (Face(P(288, 611), P(288, 562)), Face(P(320, 562), P(320, 611)))]; box_(288, 562, 320, 610, 31, 32.5, WOOD, .2, .25); [box_(288, y-1.3, 320, y+1.3, 28.2, 31, WOOD, .3, .35) for y in range(570, 610, 10)]
    reseed(2010); house('pub', 320, 384, 590, 691, [46], 'gable', 34, [('door', 40, 0, .7), ('big', 15, 14, True), ('loft', 0, 10, 11)], step=13); sign(Face(P(320, 691), P(384, 691)), 57, 23, 'mug')
    reseed(2020); house('wing', 384, 480, 594, 640, [45], 'eaves', 24, [('win', 32, 20), ('box', 66, 26)], dorm=[(412, False), (452, True)], west=False, chim=[(458, 616, 62, 94)]); house('lean', 432, 480, 640, 672, [27], 'lean', 13, [('win', 13, 10), ('win', 36, 10)]); house('corner', 384, 400, 640, 656, [25], 'lean', 9, west=False)
    G.name('wing'); f = Face(P(400, 640), P(432, 640)); vault(f, 0, 32, L.WATER+3, -1.5, L.CANAL_BED, TRIM, 40., 3.4)
    reseed(2030); house('bay house', 496, 544, 566, 662, [41], 'gable', 31, [('bay', 24, 17)]); house('middle', 544, 576, 566, 640, [42], 'eaves', 24, [('small', 22, 24)], east=False, west=False, ends=(0, 0)); chimney(553, 643, 0, 82, 11.)
    reseed(2040); house('terrace house', 576, 624, 566, 683, [37], 'gable', 30, [('door', 24, 0, .5), ('loft', 0, 8, 9)], z=L.TERRACE, step=12)
    reseed(2050); house('store', 32, 128, 640, 688, [37], 'eaves', 27, [('win', 20, 13), ('box', 48, 13), ('win', 76, 13)], dorm=[(68, False), (100, True)])
    reseed(2060); house('old back', 144, 208, 628, 672, [46], 'eaves', 24, [('small', 8, 22)], ends=(1, 1)); house('old front', 160, 208, 640, 742, [38], 'gable', 31, [('bay', 24, 15)])
    reseed(2070); house('old middle', 208, 256, 676, 706, [34], 'eaves', 20, [('bay', 12, 14), ('small', 34, 15)], east=False, west=False, ends=(0, 0), step=12); house('old corner', 256, 304, 672, 784, [38], 'gable', 31, [('win', 15, 14), ('win', 33, 14), ('loft', 0, 8, 9)], step=12); chimney(312, 752, 0, 74, 11.)
    reseed(2080); house('quay house', 720, 784, 592, 643, [42], 'eaves', 29, [('door', 24, 0, .6), ('box', 50, 15)], east=False); chimney(774, 637, 0, 86, 11.); house('quay gable', 784, 832, 590, 704, [38], 'gable', 31, [('big', 13, 13), ('big', 35, 13), ('loft', 0, 8, 9)], step=12)
    G.name('goods'); reseed(2200); cask(246, 714), crate(248, 759, 0, 14, 13, 14, .06), crate(247.5, 774, 0, 14.5, 13.5, 15, -.05), crate(248, 760, 14, 12, 11, 11, .1), crate(23, 696, 0, 14, 12, 13, .03), crate(7, 696, 0, 14, 12, 13.5, -.06), crate(15, 696, 13.6, 12, 11, 11, .1)

# ---- what grows
GROWN = []
def grow(t, tone, tip, hue=.5): t = np.asarray(t, float).reshape(-1, 3, 3); n = len(t); GROWN.append((t, np.column_stack([np.broadcast_to(tone, n), np.broadcast_to(tip, n), np.broadcast_to(hue, n)])))
def leaves(c, d, size, tone, tip, hue=.5):                                                                            # leaves at the places c that look along d
    n = len(c); d = d/np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, R.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.cross(s, d); u *= np.where(u[:, 2:] > .35, -1, 1); s = np.cross(d, u)*-1; w = (size*R.uniform(.75, 1.25, n))[:, None]
    t = np.stack([c-s*w*.42-u*w*.35, c+s*w*.42-u*w*.35, c+u*w*.85+d*w*.15], 1); f = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); t[(f*d).sum(1) < 0] = t[(f*d).sum(1) < 0][:, [1, 0, 2]]; grow(t, tone, tip, hue)
def done(name=None):
    name and G.name(name)
    for c, d, size, tone, tip, hue in K.LEAFY: leaves(c, d, size, tone, tip, hue)
    for t, hue in K.PETALS: grow(t, .6, .2, hue)
    K.LEAFY.clear(), K.PETALS.clear(); GROWN and G.add(np.concatenate([t for t, s in GROWN]), LEAF, np.concatenate([s for t, s in GROWN])); GROWN.clear()
def bush(x, y, r, h, z=0., dense=1.):
    n = int(64*r*(.6+h/12)*dense); a, e = R.uniform(0, 2*math.pi, n), np.arcsin(R.uniform(.02, 1, n)); d = np.column_stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); lump = 1+.16*np.sin(a*3+r)*np.cos(e*4)+R.normal(0, .05, n); q = P(x, y, z-.6)
    leaves(q+d*[r*.72, r*.72, h*.72], d+(0, 0, .2), np.full(n, 2.2), .05, .10); leaves(q+d*[r, r, h]*lump[:, None], d+(0, 0, .25)+R.normal(0, .25, (n, 3)), np.full(n, 1.45), np.clip(.12+.40*d[:, 2]+R.normal(0, .14, n), 0, 1), .26+.30*d[:, 2])
def tree(x, y, h, r, z=0.):                                                                                          # a broad-leaved tree: a crooked trunk, limbs, clouds of leaves
    top = P(x+R.uniform(-3, 3), y, z+h*.55); foot_ = P(x, y, z-1); mid = (top+foot_)/2+(R.uniform(-2, 2), 0, 0); wilds.twig([foot_, mid, top], h*.055, h*.032, 0, WOOD, .3, 9); n = 9
    for k in range(n):
        a = k*2.4; q = top+np.array((math.cos(a)*r*.62, math.sin(a)*r*.62, h*R.uniform(-.06, .30))) if k else top+(0, 0, h*.30); wilds.twig([mid*.35+top*.65, (top+q)/2+(0, 0, 2), q], h*.020, h*.008, 0, WOOD, .3, 6); rr = r*R.uniform(.42, .56); m = int(190*rr/8); u, e = R.uniform(0, 6.3, m), np.arcsin(R.uniform(-.55, 1, m)); d = np.column_stack([np.cos(u)*np.cos(e), np.sin(u)*np.cos(e), np.sin(e)])
        leaves(q+d*rr*.7, d+(0, 0, .2), np.full(m, 3.4), .05, .12); leaves(q+d*rr*(1+R.normal(0, .07, m))[:, None], d+(0, 0, .3)+R.normal(0, .3, (m, 3)), np.full(m, 2.7), np.clip(.20+.38*d[:, 2]+R.normal(0, .15, m), 0, 1), .30+.28*d[:, 2])
def fir(p, h, fine):                                                                                                 # tiers of boughs that hang down a little; those deep in the wood have fewer and broader ones
    p = np.asarray(p, float); up = np.array((*R.normal(0, .012, 2), 1.)); wide = h*R.uniform(.19, .235); n = max(6, int(h/(8.4 if fine else 11.5))); turn = R.uniform(0, 6.3); lathe(p-up*3, [(h*.020+.5, 0), (h*.016+.3, h*.4), (.2, h*.97)], K.DARK, 7 if fine else 5, up, .25); c = 3 if fine else 2; t = np.linspace(0, 1, c+1); T_, S_ = [], []
    u = np.arange(n)/(n-1); m = np.maximum(5, (5+wide*(1-u)*(.34 if fine else .20)).astype(int)); k = np.repeat(np.arange(n), m); u = u[k]; j = np.concatenate([np.arange(q) for q in m]); a = turn+k*2.4+j*2*math.pi/m[k]+R.uniform(-.16, .16, len(k)); d = np.column_stack([np.cos(a), np.sin(a), 0*a]); s = np.column_stack([-np.sin(a), np.cos(a), 0*a]); r0 = wide*(1-u)**.82*R.uniform(.92, 1.08, n)[k]+h*.018
    L_ = r0*R.uniform(.80, 1.16, len(k)); drop = L_*R.uniform(.42, .62, len(k)); w = 2*math.pi*r0/m[k]*R.uniform(.54, .68, len(k))+.5; z = h*(.10+.80*u**.92); mid = p+np.outer(z, up)[:, None]+d[:, None]*np.outer(L_, t)[..., None]; mid[..., 2] += h*.035*(1-t)-np.outer(drop, t**1.5); ww = np.outer(w, {3: (.35, .98, .80, .08), 2: (.45, .95, .08)}[c]); low = np.array((0, 0, -1.))
    for sd, g in ((1, 0.), (-1, .10)):
        e = mid+sd*s[:, None]*ww[..., None]+low*(ww*.42)[..., None]-d[:, None]*(ww*.25)[..., None]; l, r = (e, mid) if sd > 0 else (mid, e); q = np.stack([np.stack([l[:, :-1], r[:, :-1], r[:, 1:]], 2), np.stack([l[:, :-1], r[:, 1:], l[:, 1:]], 2)], 2).reshape(-1, 3, 3); T_.append(q); S_.append(np.repeat(np.clip(R.uniform(.05, .75, len(k))+g, 0, 1), 2*c))
    top = p+up*h; a = np.arange(5)*2*math.pi/5; q = top-up*h*.10+np.column_stack([np.cos(a), np.sin(a), 0*a])*h*.020; T_.append(np.stack([q, np.roll(q, -1, 0), np.repeat(top[None], 5, 0)], 1)); S_.append(np.full(5, .5)); t_, s_ = np.concatenate(T_), np.concatenate(S_); grow(t_, s_, np.clip(.30+.45*s_+R.normal(0, .12, len(s_)), .08, .9), .1)
def ivy(f, u0, u1, v0, v1, n, seed):                                                                                 # climbs a wall from its foot
    reseed(seed); u = R.uniform(u0, u1, n); k = fbm(u*.12+seed, u*0, seed, 2); top = np.clip(k*1.9-.35, .08, 1); v = v0+(v1-v0)*top*R.random(n)**.75; thin = fbm(u*.16+3, v*.13, seed+4, 2)+.10*(v-v0)/(v1-v0) < .60; u, v, k, n = u[thin], v[thin], k[thin], int(thin.sum()); lump = fbm(u*.30, v*.30, seed+7, 2); q = f.o+np.outer(u, f.u)+np.outer(v, f.z)+np.outer(.8+2.6*lump+R.uniform(0, .8, n), f.n)
    for a in np.arange(u0+3, u1, 9.): w = a+np.cumsum(R.normal(0, 1.3, 7)); h = v0+(v1-v0)*np.linspace(0, .9*float(np.clip(fbm(np.array(a*.12+seed), np.array(0.), seed, 2)*1.9-.35, .08, 1)), 7); [beam(f.p(w[i], h[i], 1.2), f.p(w[i+1], h[i+1], 1.2), .8-.08*i, .8-.08*i, WOOD, tone=.3, bevel=.2) for i in range(6)]
    leaves(q, np.outer(R.normal(0, .5, n), f.u)+np.outer(np.full(n, 1.), f.n)+np.outer(R.uniform(.0, .9, n), f.z), R.uniform(1.3, 2.1, n), np.clip(.1+.9*lump+R.normal(0, .18, n), 0, 1), np.clip(-.05+.75*lump+R.normal(0, .07, n), .04, .6))
def bed(x, y, z, seed):                                                                                              # a flower bed of one tile
    reseed(seed); n = 130; q = np.column_stack([R.uniform(-7, 7, n), R.uniform(-6.5, 6.5, n)]); c = np.array([P(x+a, y+b, z+R.uniform(1., 4.6)) for a, b in q]); leaves(c, np.column_stack([R.normal(0, .5, n), R.normal(-.1, .5, n), np.full(n, .8)]), np.full(n, 2.5), R.uniform(.2, .8, n), .2); hue = (.9, .8, .7)[seed % 3]
    for h_, m in ((hue, 34), ((.9, .8, .7)[(seed+1) % 3], 16)): flowers(np.array([P(x+R.uniform(-7, 7), y+R.uniform(-6.5, 6.5), z+R.uniform(4.2, 6.4)) for _ in range(m)]), h_, 1.35)
def lawn(x0, y0, x1, y1, z, seed, high=2.5, s=2.9, where=None):
    reseed(seed); a, b = np.meshgrid(np.arange(x0+1.5, x1-1, s), np.arange(y0+1.5, y1-1, s)); x, y = (a+R.uniform(-.5, .5, a.shape)*s).ravel(), (b+R.uniform(-.5, .5, b.shape)*s).ravel(); ok = np.ones(len(x), bool) if where is None else where(x, y); x, y = x[ok], y[ok]; thick = fbm(x*.03, y*.03, 612); n, k = len(x), 6
    if not n: return
    zz = np.broadcast_to(z(x, y) if callable(z) else z, n); h = high*(.7+.7*thick)*R.uniform(.75, 1.2, n); a = np.repeat(np.column_stack([x-OX, OY-y, zz-.5]), k, 0)+np.column_stack([R.normal(0, s*.33, n*k), R.normal(0, s*.33, n*k), np.zeros(n*k)]); H = np.repeat(h, k)*R.uniform(.55, 1.15, n*k)+.5; w = (.24+.045*H)*R.uniform(.8, 1.25, n*k); lean = np.column_stack([R.normal(0, .34, n*k)*H, R.normal(-.08, .22, n*k)*H, H]); side_ = np.column_stack([w, R.normal(0, .25, n*k)*w, np.zeros(n*k)]); grow(np.stack([a-side_, a+side_, a+lean], 1), np.clip(np.repeat(.25+.55*thick, k)+R.normal(0, .17, n*k), 0, 1), np.clip(H/7.5, .15, 1))
def green():
    walk, far, land = ALL['walk'], ALL['far'], ALL['land']; x0, y0 = ALL['at']; look = lambda m, x, y: m[np.clip((np.asarray(y)-y0).astype(int), 0, m.shape[0]-1), np.clip((np.asarray(x)-x0).astype(int), 0, m.shape[1]-1)]; rise = lambda x, y: look(land, x, y)
    G.name('grass')
    for i, (n, a, b, c, d, on) in enumerate(L.GREENS): lawn(a+3, b+3, c-3, d-3, .2, 3000+i, 2.3)
    for i, (n, a, b, c, d, on) in enumerate(L.HIGH_GREENS): lawn(a+3, b+1, c-1, d-3, L.WALL+.2, 3050+i, 2.3, where=lambda x, y: ~((x > 656) & (y < 520)) & ~((x > 686) & (y < 562)))
    grassy = lambda x, y: (look(ALL['turf'], x, y) > .5)
    lawn(-300, -330, 1330, 720, rise, 3100, 3.4, 4.0, lambda x, y: grassy(x, y) & (look(far, x, y) < 110)); done()
    G.name('gardens')
    for i, (x, y, up) in enumerate(L.BEDS): bed(x, y, up, 3200+i)
    bed(648, 482, L.WALL, 3220), bed(650, 566, L.WALL, 3221); reseed(3300); [bush(x, y, r, r*1.25) for x, y, r in L.SHRUBS]; done()
    G.name('ivy'); ivy(Face(P(148, 448), P(204, 448)), 2, 54, 0, 40, 2100, 3401), ivy(Face(P(596, 276), P(724, 276)), 84, 124, 0, 42, 1800, 3402), ivy(Face(P(628, 596), P(764, 596)), 92, 134, 0, 46, 2000, 3403), ivy(Face(P(276, 200), P(596, 200)), 176, 260, 0, 44, 2400, 3404), ivy(Face(P(256, 784), P(304, 784)), 35, 47, 0, 40, 900, 3405), ivy(Face(P(496, 662), P(544, 662)), 0, 11, 0, 40, 900, 3406), ivy(Face(P(272, 336), P(352, 336)), 68, 80, 0, 62, 1300, 3407); done()
    G.name('firs'); reseed(3500); put = []; a, b, c, d = L.AREA
    busy = {}
    for _ in range(9000):
        x, y = R.uniform(a+10, c-10), R.uniform(b+10, d-400); f = float(look(far, x, y))
        if f < 17 or look(ALL['turf'], x, y) < .5 or f > 330: continue
        near = f < 60; h = R.uniform(78, 122); r = h*.21; gap = 18 if near else 30; i, j = int(x//32), int(y//32)
        if any(math.hypot(x-p, y-q) < gap for a_ in (-1, 0, 1) for b_ in (-1, 0, 1) for p, q in busy.get((i+a_, j+b_), ())): continue
        for dy in range(6, 140, 8):                                                                                  # a tree south of a path may not hide it
            if look(walk, x, y-dy) or look(walk, x-r*.5, y-dy) or look(walk, x+r*.5, y-dy): h = min(h, dy/1.11+14); break
        if h < 34: continue
        put.append((x, y, h)); busy.setdefault((i, j), []).append((x, y))
    close = [q for q in put if float(look(far, q[0], q[1])) < 62]
    for x, y, h in put: (x, y, h) in close or fir(P(x, y, float(rise(x, y))-1), h, float(look(far, x, y)) < 120)
    for x, y, h in close: wilds.fir(P(x, y, float(rise(x, y))-1), h, 0.)
    t, s = np.concatenate(wilds.GREEN.t), np.concatenate(wilds.GREEN.s); s[:, 1] = np.clip(.30+.45*s[:, 0]+R.normal(0, .12, len(s)), .08, .9); s[:, 2] = .1; G.add(t, LEAF, s); wilds.GREEN.t.clear(), wilds.GREEN.s.clear(); print('close firs', len(close))
    done(); print('firs', len(put))
    G.name('bushes'); reseed(3600); n = 0
    for _ in range(4000):
        x, y = R.uniform(-60, 980), R.uniform(-60, 640); f = float(look(far, x, y))
        if n > 60 or f < 11 or f > 60 or look(ALL['turf'], x, y) < .5 or min((math.hypot(x-p, y-q) for p, q, _ in put), default=99) < 13: continue
        r = R.uniform(4, 8); put.append((x, y, 0)); bush(x, y, r, r*R.uniform(.9, 1.3), float(rise(x, y))); n += 1
    done(); G.name('meadow flowers'); reseed(3700)
    for k in range(46):
        for _ in range(60):
            x, y = R.uniform(0, 940), R.uniform(0, 640); f = float(look(far, x, y))
            if 6 < f < 70 and look(ALL['turf'], x, y) > .5: break
        m = R.integers(5, 12); q = np.array([(x+R.normal(0, 7), y+R.normal(0, 5)) for _ in range(m)]); q = np.array([v for v in q if look(ALL['turf'], *v) > .5 and look(far, *v) > 3]); len(q) and flowers(np.array([P(a, b, float(rise(a, b))+R.uniform(2.6, 4.2)) for a, b in q]), (.9, .8, .9, .7)[k % 4], .95)
    done()
if what == 'ground': cobbles(), slabs(), banks(), harbour(), kerbs()
elif what == 'wall': town_wall(), stairs(), ladder(), wall_things()
elif what == 'north': north(), done('flower boxes')
elif what == 'south': south(), done('flower boxes')
elif what == 'green': green()
print('took', round(time.time()-started), 's'); t, k, s, o = G.all(); np.savez(f'{out}/part_{what}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART', what, len(t), 'triangles', {n: int((o == i).sum()) for i, n in enumerate(G.names) if (o == i).any()})
