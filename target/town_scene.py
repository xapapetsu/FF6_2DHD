"""Narshe town (Map_20010) with real heights.  town_levels.py says what stands where, town_kit.py knows how to build it, and this puts it together in parts that can be made at the same time:
blender -b --factory-startup --python town_scene.py -- <work folder> <part>      parts: gate, west, east, things, ground, rocks, faces; then write (makes town.world) and the checks ways, cuts0, cuts1, cuts2 and sight, which can also run at the same time.  Needs town_prep.py first."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import town_kit; from town_kit import *
part = sys.argv[sys.argv.index('--')+2]; tn = lambda a: math.tan(math.radians(a)); surf = lambda x, y: float(at('surface', x, y))
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state

# ---- the buildings of the south gate (x, y are places on the original map, heights are real)
def house_left():
    G.name('left house'); yb, yg, z, rise = 872, 876, 41, 27; f = Face(P(438, yb), P(515, yb)); g = Face(P(515, yg), P(555, yg)); s = Face(P(555, yg), P(555, 806)); w = Face(P(438, 812), P(438, yb)); holes = [(20, 6.5), (51, 6.5)]
    HOLES.append(doorway(g, 21))
    for q in (f, g, s, w): masonry(q, 0, q.len, 0, 6, w=.3 if q is s else 1.6, h=6)
    framed(f, 5.5, z, holes); window(f, 20, 17, 9.5, 14, False); window(f, 51, 17, 9.5, 14, True); tn = math.tan(math.radians(49)); framed(g, 5.5, z, [(21, 8)]); HOLES.clear(); gable(g, z, 20*tn); entry(g, 21, 1391); door(g, 21, part=GEAR['leaf']); framed(s, 5.5, z, step=12); framed(w, 5.5, z, step=12)
    ry, top = 842, z+27; slope(P(438, yb+.5, z), P(536, yb+.5, z), P(438, ry, top), P(536, ry, top), seed=1, snow=.66, right=False); slope(P(536, 812-.5, z), P(438, 812-.5, z), P(536, ry, top), P(438, ry, top), seed=2, icicles=False, left=False); ridge(P(437, ry, top), P(534, ry, top))
    gt = z+20*tn; slope(P(515, 804, z), P(515, yg+1.5, z), P(535, 804, gt), P(535, yg+1.5, gt), seed=3, snow=.60, icicles=False); slope(P(555, yg+1.5, z), P(555, 804, z), P(535, yg+1.5, gt), P(535, 804, gt), seed=4, snow=.66); ridge(P(535, yg+4.2, gt), P(535, 802, gt))
    chimney(470, 836, z+14, top+13); tool_sign(g, 5.7, 22.5)
    boxes(P(536, yg+2.6, -.15), np.eye(3), (9, 3.2, .55), COBBLE, .3, .8)                                                                          # a worn door stone, no higher than the street
def gatehouse():
    G.name('gate house'); X0, X1, Y, YB, AX, SP, RAD, S0, S1 = 500, 744, 794, 756, 616, 21.5, 27, 55, 79; f = Face(P(X0, Y), P(X1, Y)); bk = Face(P(X1, YB), P(X0, YB)); masonry(f, 0, f.len, 0, S0, (AX-X0, SP, RAD)); masonry(bk, 0, bk.len, 0, S0, (X1-AX, SP, RAD))
    for sd, a, b in ((-1, P(AX-RAD-1, Y+.1), P(AX-RAD-1, YB-.1)), (1, P(AX+RAD+1, YB-.1), P(AX+RAD+1, Y+.1))): q = Face(a, b); masonry(q, 0, q.len, 0, SP+1, w=.2)
    n = 15                                                                                                                                         # the vault
    for j in range(n):
        t = (j+.5)*math.pi/n; d = np.array((math.cos(t), 0, math.sin(t)))
        for k in range(5): boxes(P(AX, Y-3-(k+.5)*(Y-YB-6)/5, SP)+d*(RAD+2.7), np.stack([d, (0, 1, 0), np.cross(d, (0, 1, 0))]), (2.4, (Y-YB-6)/10-.12, (RAD+2.7)*math.pi/n/2-.1), COBBLE, .3)
    f.box(-1, f.len+1, S0-.8, S0+1.6, -1.2, 2.2, COBBLE, .4, .75); bays = [(560, 592), (640, 672)]; parts = [(X0, 560), (592, 640), (672, X1)]
    for a, b in parts:
        q = Face(P(a, Y), P(b, Y)); L = q.len; mid = (a, b) == (592, 640); framed(q, S0+1, S1, [] if mid else [(L*.42, 5.5)], step=11 if not mid else 12)
        if not mid: window(q, L*.42, S0+10, 8.5, 11, False, panes=(2, 2))
    sun_sign(Face(P(594, Y), P(638, Y)), 22, S0+14, S0+4, S1-3.5, FANS[0][3])                                                                                    # the sun sign over the arch
    top = S1+11; ry = 771; slope(P(X0, Y+1, S1), P(X1, Y+1, S1), P(X0, ry, top), P(X1, ry, top), seed=5, snow=.66); slope(P(X1, YB-1, 71), P(X0, YB-1, 71), P(X1, ry, top), P(X0, ry, top), seed=6, icicles=False); ridge(P(X0-2, ry, top), P(X1+2, ry, top)); chimney(513, 771, S1+6, top+12)
    for x, (a, b) in enumerate(bays):                                                                                                               # two bays leaning out over the wall on struts
        out_ = 9; q = Face(P(a, Y+out_), P(b, Y+out_)); s0 = S0-4; lit = 23 if x == 0 else 9; framed(q, s0, S1+1, [(9, 5), (23, 5)], step=16, rail=False); window(q, 9, s0+10, 7.5, 13.5, lit == 9, False); window(q, 23, s0+10, 7.5, 13.5, lit == 23, False)
        for c0, c1 in ((P(b, Y+out_), P(b, Y)), (P(a, Y), P(a, Y+out_))): framed(Face(c0, c1), s0, S1+1, step=9, rail=True)
        boxes(P((a+b)/2, Y+out_/2, s0-.6), np.eye(3), (16.5, out_/2+1, 1), WOOD, .2, .3); rise = 16*math.tan(math.radians(46)); gable(q, S1+1, rise)
        for u in (a+3, (a+b)/2, b-3): beam(P(u, Y+.5, s0-17), P(u, Y+out_-1, s0-1.4), 2.3, 2.3, WOOD); boxes(P(u, Y+1.6, s0-18), np.eye(3), (2, 1.8, 1.6), COBBLE, .3)
        z = S1+1; slope(P(a, ry, z), P(a, Y+out_+1, z), P((a+b)/2, ry, z+rise), P((a+b)/2, Y+out_+1, z+rise), seed=7+x, snow=.7, icicles=False); slope(P(b, Y+out_+1, z), P(b, ry, z), P((a+b)/2, Y+out_+1, z+rise), P((a+b)/2, ry, z+rise), seed=9+x, snow=.66, icicles=False); ridge(P((a+b)/2, Y+out_+3.7, z+rise), P((a+b)/2, ry, z+rise))
    lantern(P(616, Y+7, 47), 3.6e4, 4); beam(P(616, Y, 54), P(616, Y+8, 54), 1.1, 1.1, IRON); beam(P(616, Y+.5, 60), P(616, Y+7, 54.4), .7, .7, IRON)
    G.name('terrace'); t = 21                                                                                                                       # the low walls either side of the way in, with snow on top
    for a, b, y in ((563, 588, 829), (644, 696, 811)):
        q = Face(P(a, y), P(b, y)); masonry(q, 0, q.len, 0, t, w=1.2); e = Face(P(b, y), P(b, Y)); e2 = Face(P(a, Y), P(a, y)); masonry(e, 0, e.len, 0, t); masonry(e2, 0, e2.len, 0, t); boxes(P((a+b)/2, (y+Y)/2, t/2-.5), np.eye(3), ((b-a)/2-.6, (y-Y)/2-.6, t/2-.5), COBBLE, .2, .3); cover(a-.6, Y, b+.6, y+.8, t-.1, 2.6)
    R.random(63*27)                                                                                                                                 # (as many chance numbers as the still wheel needed that was here before)
def winding_gear(m, seed):                                                                                                                          # see MACHINES in town_levels.py
    (x, y), (a, b), (ub, us) = gear_face(m); z = m[4]; G.up = z; f = Face(P(x, y), P(x+a, y+b)); machine(f, ub, us, seed, m[5])
    if m[6]:                                                                                                                                        # a timber platform with its feet in the rock
        with aside(seed+1):
            lo, hi = min(ub, us)-(15. if ub < us else 7), max(ub, us)+(15. if us < ub else 7); G.name('posts'); n = round((hi-lo)/3.3)
            for i in range(n): u0, u1 = lo+(hi-lo)*i/n, lo+(hi-lo)*(i+1)/n; f.box(u0+.08, u1-.08, -1.3, -.05, -7.2+R.uniform(-.6, .5), 8.6+R.uniform(-.6, .7), WOOD, .2, R.uniform(.35, .75))
            for w in (-5.4, 6.8): f.box(lo-.8, hi+.8, -4., -1.3, w-1.2, w+1.2, WOOD, .25, .3)
            for w in (-5.4, 6.8):
                for u in (lo+2, (lo+hi)/2, hi-2): f.box(u-1.4, u+1.4, -34, -3.8, w-1.4, w+1.4, WOOD, .3, .35)
                for u, sd in ((lo+2, 1), (hi-2, -1)): f.bar((u, -14), (u+sd*10, -3.6), 1.7, w-.8, w+.8, WOOD)
            for u, w, l in ((lo+4, 7.4, 5), (hi-7, -6, 6), ((lo+hi)/2, 7.6, 4)): pad(f.p(u, -.1, w), l, 1.4, 1., .12, np.stack([f.u, f.n, f.z]))
    G.up = 0.
def gate():                                                                                                                                         # the approved south gate, exactly as it was
    house_left(); gatehouse(); G.name('machine 1'); winding_gear(MACHINES[0], 4100)
    G.name('small wall'); q = Face(P(724, 865), P(780, 865)); masonry(q, 0, q.len, 0, 14, w=1.2); boxes(P(752, 856, 6.5), np.eye(3), (27.5, 8.5, 6.5), COBBLE, .2, .3); cover(723, 847, 781, 866.5, 13.9, 2.8)
    G.name('boiler 1'); boiler(656, 886); G.name('barrels'); barrel(472.5, 879.8); barrel(485, 880.1); G.name('coal'); heap(664, 901.5, 4.1, IRON); heap(588.8, 842.4, 3., IRON)

# ---- the houses of the town
def emblem(f, u, v, kind):                                                                                                                         # a pale board with a dark picture, like the miners' sign
    for i in range(3): f.box(u-5.1, u+5.1, v-4.9+i*3.3+.05, v-4.9+(i+1)*3.3-.05, 1., 1.7, PAINT, .15, R.uniform(.35, .65))
    for y0, y1 in ((v-5.6, v-4.8), (v+4.9, v+5.7)): f.box(u-5.5, u+5.5, y0, y1, .8, 2.2, WOOD, .15, .3)
    for sd in (-1, 1): f.box(u+sd*5.2-.4, u+sd*5.2+.4, v-5.6, v+5.7, .8, 2.2, WOOD, .15, .3)
    an = np.linspace(0, 2*math.pi, 17)[:-1]; oval = lambda x, y, a, b: [(x+math.cos(t)*a, y+math.sin(t)*b) for t in an]
    parts = {'pouch': [oval(0, -.9, 3.4, 2.7), [(-1.6, 1.2), (1.6, 1.2), (.8, 2.4), (2., 3.7), (-2., 3.7), (-.8, 2.4)]], 'teapot': [oval(0, -.6, 2.7, 2.2), [(-1.6, 1.3), (1.6, 1.3), (1.2, 2.2), (-1.2, 2.2)], oval(0, 2.7, .6, .6), [(2.2, -1.2), (4.2, 1.6), (3.5, 1.9), (2.2, .6)], [(-2.3, -1.3), (-4.1, -.6), (-4.1, 1.1), (-2.3, .9), (-2.3, .2), (-3.4, .4), (-3.4, -.1), (-2.3, -.6)]],
             'shield': [[(-3, 3.2), (3, 3.2), (3, .2), (2.2, -2), (0, -3.7), (-2.2, -2), (-3, .2)]], 'sword': [[(-1.4, -.6), (3.4, -.6), (4.4, 0), (3.4, .6), (-1.4, .6)], [(-1.9, -2.1), (-1.3, -2.1), (-1.3, 2.1), (-1.9, 2.1)], [(-4.2, -.45), (-1.9, -.45), (-1.9, .45), (-4.2, .45)]], 'bed': [[(-4, -2.6), (-3.3, -2.6), (-3.3, -1.4), (3.3, -1.4), (3.3, -2.6), (4, -2.6), (4, .9), (-3.3, .9), (-3.3, 2.7), (-4, 2.7)], oval(-1.9, 1.6, 1.2, .7)]}[kind]
    from mathutils.geometry import tessellate_polygon
    for q in parts:
        q = np.array(q); t = np.array(tessellate_polygon([[Vector((a, b, 0)) for a, b in q]])); up = lambda w: np.array([f.p(u+a, v+b-.1, w) for a, b in q]); a, b = up(1.6), up(2.25); G.add(b[t], IRON, (.35, 0, .5)); n = np.roll(np.arange(len(q)), -1); G.add(np.concatenate([np.stack([a, a[n], b[n]], 1), np.stack([a, b[n], b], 1)]), IRON, (.35, .4, .5))
    pad(f.p(u, v+5.6, 1.5), 5.4, 1., 1.)
def hanging_sign(x, y, z, kind, wall):                                                                                                             # a board on an iron arm, high enough to walk under
    f = Face(P(x-8, y, z), P(x+8, y, z)); emblem(f, 8, 5.6, kind); a = P(wall, y-1.4, z+13.4); b = P(x+(x-wall)/abs(x-wall)*6, y-1.4, z+13.4); beam(a, b, .9, .9, IRON); beam(P(wall, y-1.4, z+19.5), P(x, y-1.4, z+13.8), .6, .6, IRON)
    for sx in (-3.4, 3.4): beam(P(x+sx, y-1.4, z+11.2), P(x+sx, y-1.4, z+13.2), .45, .45, IRON)
def bay(f, u, v):                                                                                                                                  # a round wooden lookout with its own little roof
    c = f.p(u, v, 0); lathe(c, [(1.2, -13), (3.4, -9), (7.6, -2.5), (8.9, -1.2), (8.9, .8), (8.2, .9), (8.2, 13.6), (9.4, 14), (9.4, 15.6), (0, 15.6)], WOOD, 10, tone=.35); lathe(c, [(11.2, 14.7), (11.2, 15.4), (6.4, 19.6), (1.2, 24.4), (0, 24.6)], SLATE, 10, tone=.5)
    for k in range(10): t = (k+.5)*math.pi/5; d = f.u*math.cos(t)+f.n*math.sin(t); beam(c+d*8.7+(0, 0, .5), c+d*8.7+(0, 0, 14), 1.5, 1.2, WOOD, d, .25) if math.sin(t) > -.1 else None
    q = Face(f.p(u-4, v, 8.0), f.p(u+4, v, 8.0)); q.box(.7, 7.3, 3, 12, -.8, .55, IRON, .1, .2)
    for a, b, d, e in ((.2, 1, 2.6, 12.4), (7, 7.8, 2.6, 12.4), (.2, 7.8, 11.8, 12.8), (.2, 7.8, 2.2, 3.1), (3.7, 4.3, 3, 12), (.7, 7.3, 7.2, 7.8)): q.box(a, b, d, e, .3, 1.25, WOOD, .08, .3)
    s = np.array([(9.6, 17.3), (7.2, 19.8), (4.2, 22.8), (1.4, 25.6), (.01, 26)]); an = np.linspace(-.2, math.pi+.2, 19); sheet(np.array([[c+f.u*math.cos(t)*a*(1+.05*math.sin(t*5))+f.n*math.sin(t)*a+(0, 0, h) for t in an] for a, h in s]), SNOW, tone=.55)
def dormer(x, lit, yf, z, k):                                                                                                                      # a small gabled window standing on the roof
    w, back = 6.2, 6.; b = z+back*k; f = Face(P(x-w, yf-back), P(x+w, yf-back)); h = b+11.5; L = (h-b)/k+1; f.box(0, 2*w, b-3, h, -L, 0, PLASTER, .1, .4); window(f, w, b+2, 6.2, 7.6, lit, False, (2, 2)); rise = w*tn(48)
    for u in (.7, 2*w-.7): f.box(u-.8, u+.8, b-1.5, h, -.4, .7, WOOD, tone=.3)
    f.box(-.2, 2*w+.2, h-1.3, h+.2, -.4, .8, WOOD, tone=.3); gable(f, h, rise); y0, y1 = yf-back-(h+rise-b)/k-1, yf-back+.6
    slope(P(x-w, y0, h), P(x-w, y1, h), P(x, y0, h+rise), P(x, y1, h+rise), 1.4, 1.2, .7, R.uniform(0, 90), False, False); slope(P(x+w, y1, h), P(x+w, y0, h), P(x, y1, h+rise), P(x, y0, h+rise), 1.4, 1.2, .66, R.uniform(0, 90), False, True, False); ridge(P(x, y1+1.6, h+rise), P(x, y0+2, h+rise))
def back_slope(x0, x1, y0, z, y1, top):                                                                                                            # the far side of a roof, which is never seen from close by
    q = np.array([[P(x, y0+(y1-y0)*t-3*(1-t), z+(top-z)*t+d-2.6*(1-t)) for x in np.linspace(x0-2.4, x1+2.4, 9)] for t, d in ((0, .6), (.3, 1.7), (.7, 1.9), (1, 1.2))]); sheet(q, SNOW, tone=.5); a, b, c, d = P(x0-2.2, y0-3, z-3), P(x1+2.2, y0-3, z-3), P(x1+2.2, y1, top-.6), P(x0-2.2, y1, top-.6); G.add([(a, b, c), (a, c, d)], SLATE, (.3, 0, .5))
def house(h):
    name = h['name']; G.name(' '.join(w for w in name.split() if w not in ('front',)) if not name.startswith('smithy') else 'smithy'); z, x0, x1, yb, yf, k = h['z'], h['x0'], h['x1'], h['yb'], h['yf'], tn(h['ang']); G.up = z; W, D = x1-x0, yf-yb; top = h['floors'][-1]; seed = R.uniform(0, 200)
    f, e, w = Face(P(x0, yf), P(x1, yf)), Face(P(x1, yf), P(x1, yb)), Face(P(x0, yb), P(x0, yf)); boxes(P((x0+x1)/2, yb+1.2, top/2), np.eye(3), (W/2-.2, 1.2, top/2), PLASTER, .1, .4); v0 = 5.5 if h.get('plinth', True) else 0; HOLES.extend(doorway(f, u) for t, u, v in h['holes'] if t == 'door')
    if v0: [masonry(q, 0, q.len, 0, 6, w=1.4, h=6) for q in (f, e, w)]
    wide = {'door': 8, 'lit': 6.5, 'dark': 6.5, 'small': 5.2, 'bay': 8}; tall = {'door': (0, 33), 'lit': (0, 16), 'dark': (0, 16), 'small': (0, 11), 'bay': (-13, 25)}; a = v0
    for n, b in enumerate(h['floors']):
        framed(f, a, b, [(u, wide[t]) for t, u, v in h['holes'] if t in wide and v+tall[t][0] < b-2 and v+tall[t][1] > a+2]); framed(e, a, b, step=13); framed(w, a, b, step=13)
        if n+1 < len(h['floors']): f.box(-.9, W+.9, b-1, b+1.4, -.5, 1.9, WOOD, .2, .25); pad(f.p(W/2, b+1.1, 1.1), W/2+.6, .9, .7, .06, np.stack([f.u, f.n, f.z]))
        a = b
    HOLES.clear(); opens = PLACE == 'town'
    for t, u, v in h['holes']:
        if t == 'door' and opens: entry(f, u, int(x0+yf), next(d for a, b, d in halls() if (a, b) == (x0+u, yf)))
        if t == 'door': door(f, u, part=GEAR['leaf'] if opens else 0); boxes(f.p(u, -.15, 3.2), f.ax[[0, 2, 1]], (7.9, 3.2, .55), COBBLE, .3, .8)
        elif t in ('lit', 'dark'): window(f, u, v, 9.5, 14, t == 'lit')
        elif t == 'small': window(f, u, v, 6.8, 8.4, False, False, (2, 2))
        elif t == 'tools': tool_sign(f, u, v)
        elif t == 'bay': bay(f, u, v)
        else: emblem(f, u, v, t)
    if h.get('floor'):
        boxes(P((x0+x1)/2, (yb+yf)/2+.8, -1.3), np.eye(3), (W/2+1.6, D/2+1.4, 1.3), WOOD, .2, .3); [beam(P(x, yb+2, -3.8), P(x, yf+3.4, -3.8), 2.2, 2.4, WOOD) for x in np.linspace(x0+2, x1-2, max(3, int(W/14)))]
    for px, py in h.get('posts', ()):
        g = float(at('low', px, py))-z-1.5; g = min(g, surf(px, py)-z-1) if 'feet' not in h else h['feet'][h['posts'].index((px, py))]; beam(P(px, py, g), P(px, py, -4.8), 2.8, 2.8, WOOD); boxes(P(px, py, max(g, surf(px, py)-z)+.6), np.eye(3), (2.6, 2.6, 1.6), COBBLE, .35)
        if -5-g > 14: [beam(P(px, py, -15), P(px+sd*9, py, -5), 1.7, 1.7, WOOD) for sd in (-1, 1) if x0 < px+sd*9 < x1]
    if h['roof'] == 'gable':
        m, rise = (x0+x1)/2, W/2*k; gable(f, top, rise); H = top+rise; slope(P(x0, yb, top), P(x0, yf+1, top), P(m, yb, H), P(m, yf+1, H), seed=seed, snow=.68, icicles=False); slope(P(x1, yf+1, top), P(x1, yb, top), P(m, yf+1, H), P(m, yb, H), seed=seed+1, snow=.60, icicles=False); ridge(P(m, yf+3.7, H), P(m, yb, H))
    elif h['roof'] == 'eaves':
        ry, rise = (yb+yf)/2, D/2*k; H = top+rise; vg = h.get('verge', 2.4); gable(e, top, rise); gable(w, top, rise); slope(P(x0, yf+.5, top), P(x1, yf+.5, top), P(x0, ry, H), P(x1, ry, H), verge=vg, seed=seed, snow=.66); back_slope(x0+2.4-vg, x1-2.4+vg, yb, top, ry, H); ridge(P(x0+.9-vg, ry, H), P(x1-.9+vg, ry, H))
        for x, lit in h.get('dormers', ()): dormer(x, lit, yf, top, k)
    else:
        H = top+D*k; slope(P(x0, yf+.5, top), P(x1, yf+.5, top), P(x0, yb, H), P(x1, yb, H), seed=seed, snow=.66)
        for q, a, b in ((e, 0, D), (w, D, 0)): G.add(np.array([q.p(0, top, -.15), q.p(D, top, -.15), q.p(b, H, -.15)])[None], PLASTER, (.45, 0, .5)); q.bar((a, top+.6), (b, H-.4), 2.2, -.4, 1.1)
    for x, y in h['chim']: chimney(x, y, top+4, H+9)
    G.up = 0.
def arch(cx, yf, yb, z, span=None, A=38, B=53):                                                                                                                           # a roofed timber gateway between two houses, with the sun sign over the road
    G.name('archway %d' % cx); G.up = z; x0, x1 = span or ((587.6, 645.4) if cx < 650 else (683.2, 742.4)); f = Face(P(x0, yf), P(x1, yf)); W = f.len; c = cx-x0; framed(f, A, B, [(c, 14)], step=13, rail=False); b = Face(P(x1, yb), P(x0, yb)); framed(b, A, B, step=14)
    sun_sign(f, c, A+6, A+2.2, B-1.6, 7.6); boxes(P((x0+x1)/2, (yf+yb)/2, A-.8), np.eye(3), (W/2, (yf-yb)/2+.6, 1), WOOD, .2, .3); [beam(P(x, yb+1, A-2.6), P(x, yf-1, A-2.6), 2.2, 2.2, WOOD) for x in np.linspace(x0+4, x1-4, 5)]
    for y in (yf-1.2, yb+1.2):
        for x, sd in ((x0+.9, 1), (x1-.9, -1)): beam(P(x, y, -1), P(x, y, A-1), 2.4, 1.8, WOOD, (1, 0, 0), .3); beam(P(x+sd*.8, y, A-8.4), P(x+sd*9, y, A-1.6), 2., 2.2, WOOD, (0, 1, 0), .3)
    ry = (yb+yf)/2; H = B+(yf-yb)/2*tn(34); slope(P(x0, yf+.5, B), P(x1, yf+.5, B), P(x0, ry, H), P(x1, ry, H), 3.2, -.6, .56, R.uniform(0, 90)); back_slope(x0+3, x1-3, yb, B, ry, H); ridge(P(x0+1, ry, H), P(x1-1, ry, H)); G.up = 0.

# ---- stairs, decks, bridges, walls and everything else that stands about
CHANCE = {'bridge': 115335148965571818483047155063209259179, 'walls': 46492911972292228847629481605905664774, 'lamps': 141577343057300626369317692685595546505}                                       # the chance numbers of the things that come after the stairs and the steps, so that those stay as they were approved
def go_on(name): R.bit_generator.state = {'bit_generator': 'PCG64', 'state': {'state': CHANCE[name], 'inc': 257021277176971159849013100093794092687}, 'has_uint32': 0, 'uinteger': 0}
def snow_line(a, b, wide, high, part=.6, least=3., most=9.):                                                                                        # snow lying along a rail or a board, broken up where it has fallen off
    a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b-a)); d = (b-a)/L; side = unit(np.cross(d, (0, 0, 1))); up = np.cross(side, d); u = R.uniform(0, 3)
    while u < L-1:
        l = min(R.uniform(least, most), L-u)
        if R.random() < part and l > 1.4: pad(a+d*(u+l/2), l/2, wide*R.uniform(.85, 1.05), high*R.uniform(.7, 1.15), .10, np.stack([d, side, up]))
        u += l+R.uniform(.3, 2.2)
def rails(c, r0, r1, zz):                                                                                                                            # where a hand rail has room: not where somebody can stand right beside the flight
    for sx in (-1, 1):
        ys = [y for y in range(r0*16+5, r1*16+12) if not any(X == c+sx and Y*16-6 < y < Y*16+15 and -14 < zz(y)-KIND[X, Y, u][1](Y*16+8) < 36 for X, Y, u in TILES)]; run = []
        for y in ys+[1e9]:
            if run and y > run[-1]+1: yield from [(sx, run[0], run[-1])] if run[-1]-run[0] > 13 else []; run = []
            run.append(y)
def stairs(c, r0, r1, zt, zb):                                                                                                                       # a flight of timber stairs: worn treads between two side boards, a hand rail, and snow where nobody steps
    x, ya, yb = c*16+8, r0*16, r1*16+16; n = round((zt-zb)/3.2); d = (yb-ya)/n; zz = lambda y: ramp(y, ya, zt, yb, zb); ya += .8; ys = [yb-(j+.5)*d for j in range(n)]; rise = (zt-zb)/n
    for y in ys:
        z = zz(y); j_ = R.uniform(-.25, .25); t = R.uniform(.45, .7)
        y0, y1 = max(y-d/2-.1, ya), y+d/2-.6; boxes(P(x+j_, (y0+y1)/2, z-.62), np.eye(3), (6.85, (y1-y0)/2, .6), WOOD, .18, t); boxes(P(x+j_*.5, y+d/2-.25, z-.66+R.uniform(-.06, .04)), np.eye(3), (6.9, .78, .70), WOOD, .3, R.uniform(.86, 1.)); boxes(P(x+j_*.5+R.uniform(-.4, .4), y+d/2+.42, z-.42), np.eye(3), (R.uniform(5.2, 6.4), .2, .34), PLASTER, .12, R.uniform(.1, .6))      # the front edge is worn pale
        boxes(P(x, y+d/2-.75, z-rise/2-1.05), np.eye(3), (6.8, .3, rise/2+.1), WOOD, .08, .02)                                                       # deep shadow under each tread
        for sd in (-1, 1):                                                                                                                           # snow stays in the corners, some deep, some nearly gone
            if R.random() < .56 and y > ya+d: w = .7+1.7*R.random()**1.8; pad(P(x+sd*(6.75-w), y-d*R.uniform(.02, .16), z-.12), w, d/2*R.uniform(.4, .75), .35+.28*w*R.uniform(.7, 1.1), .16)
        if R.random() < .3 and y > ya+d: w = R.uniform(1.8, 3.6); pad(P(x+R.uniform(-2.5, 2.5), y-d/2+.75, z-.1), w, R.uniform(.4, .6), R.uniform(.35, .5), .2)
    slope_ = unit(P(x, ya, zt)-P(x, yb, zb)); nose = np.cross((1., 0, 0), slope_)
    for sx in (-1, 1):
        a, b = P(x+sx*7.3, yb-1.7, zz(yb-1.7)-1.85), P(x+sx*7.3, ya+1.9, zz(ya+1.9)-1.85); beam(a, b, .96, 4.9, WOOD, tone=.32); snow_line(a+nose*2.38, b+nose*2.38, .44, .55, .5)
    if zb in STAIR_FEET: boxes(P(x, yb+1.6, zb-.45), np.eye(3), (7.6, 1.9, .95), COBBLE, .35, .7)                                                   # a flat stone where the flight meets the ground
    m = max(1, round((yb-ya)/34))
    for j in range(m):
        y = ya+6+j*34; g = min(float(at('low', x+sx, y)) for sx in (-6.6, 6.6))-1.5; t = zz(y)-4; was = G.names[G.now]; G.name('posts')
        if t-g > 5: [beam(P(x+sx, y, g), P(x+sx, y, t), 2, 2, WOOD) for sx in (-6.6, 6.6)]; beam(P(x-6.6, y, max(g+2, t-14)), P(x+6.6, y, t-1), 1.4, 1.4, WOOD); beam(P(x-6.6, y+.2, max(g+1, t-13)), P(x+6.6, y+.2, t-2), 1.2, 1.4, WOOD)
        G.name(was)
    for sx, y0, y1 in rails(c, r0, r1, zz):                                                                                                             # hand rail: a thick post at both ends, thin ones between
        rx = x+sx*9.55; k = max(1, round(abs(y1-y0)/17)); a, b = P(rx, y1, zz(y1)), P(rx, y0, zz(y0)); beam(a+(0, 0, 13), b+(0, 0, 13), 1.5, 1.15, WOOD, tone=.62); beam(a+(0, 0, 7.2), b+(0, 0, 7.2), .9, .95, WOOD, tone=.4); snow_line(a+(0, 0, 13.55), b+(0, 0, 13.55), .72, .75, .6, 3, 8)
        for i in range(k+1):
            q = a+(b-a)*i/k; end = i in (0, k); w = 2.1 if end else 1.35; beam(q+(0, 0, -4.4), q+(0, 0, 15.2 if end else 12.6), w, w, WOOD, tone=.45); boxes(q+(-sx*.85, 0, -1.6), np.eye(3), (.75, .45, .6), IRON, .1, .6)
            if end: boxes(q+(0, 0, 15.5), np.eye(3), (1.3, 1.3, .45), WOOD, .2, .7); pad(q+(0, 0, 15.9), 1.25, 1.25, 1.2, .08)
def planks(x0, y0, x1, y1, z, along):                                                                                                              # a floor of loose boards on beams
    L = x1-x0 if along == 'x' else y1-y0; S = y1-y0 if along == 'x' else x1-x0; n = max(2, round(S/3.7))
    for j in range(n):
        s = (j+.5)*S/n; cuts = [0]+([L*R.uniform(.3, .7)] if L > 34 and along == 'x' else [])+[L]
        for a, b in zip(cuts, cuts[1:]): m = (a+b)/2; h = ((b-a)/2+R.uniform(-.7, .4), S/n/2-.11); boxes(P(x0+m, y0+s, z-.7+R.uniform(-.12, .1)) if along == 'x' else P(x0+s, y0+m, z-.7+R.uniform(-.12, .1)), np.eye(3), (h[0], h[1], .7) if along == 'x' else (h[1], h[0], .7), WOOD, .2, R.uniform(.4, .95))
def deck(c0, r0, c1, r1, z):
    x0, y0, x1, y1 = c0*16-1, r0*16+.4, c1*16+17, r1*16+15.5; was = G.names[G.now]; planks(x0, y0, x1, y1, z, 'x')
    for y in (y0+2, y1-1.5): beam(P(x0+.5, y, z-3), P(x1-.5, y, z-3), 2, 3, WOOD, tone=.25)
    for x in np.arange(x0+2.5, x1-1, 6.2): boxes(P(x, y1+.35, z-2.1), np.eye(3), (.75, .5, .75), WOOD, .15, .85)                                      # the ends of the joists
    step_ = [(a*16-1, a*16+17, b*16) for a, b, *_ in STAIRS]+[(a*16-1, a*16+17, q*16+16) for a, b, q, *_ in STAIRS]                                       # no snow where a flight of stairs begins or ends
    for e, y in ((y0, y0+.75), (y1, y1-.65)):
        gaps = sorted((max(a, x0), min(b, x1)) for a, b, Y in step_ if abs(Y-e) < 3 and a < x1 and b > x0); u = x0+.6
        for a, b in gaps+[(x1-.6, x1)]: (snow_line(P(u, y, z-.06), P(a, y, z-.06), .8, .8, .62, 2.5, 8) if a-u > 2.5 else None); u = max(u, b)
    for x, y in ((x0+1.8, y0+2.2), (x1-1.8, y0+2.2)): pad(P(x, y, z-.08), R.uniform(1.2, 2), R.uniform(1.4, 2.2), R.uniform(.6, 1), .2)
    for x in np.linspace(x0+3, x1-3, 2+int((x1-x0)/40)):
        for y in (y0+2, y1-1.5):
            g = float(at('low', x, y))-1.5
            G.name('posts')
            if z-4.5-g > 3 and not blocked(x, y, g, z): beam(P(x, y, g), P(x, y, z-4.4), 2.3, 2.3, WOOD); beam(P(x, y, z-13), P(x+(7 if x < (x0+x1)/2 else -7), y, z-4.4), 1.5, 1.5, WOOD) if z-13 > g else None
            G.name(was)
def blocked(x, y, g, z):                                                                                                                           # would a post stand where people walk below?
    return any(abs(x-(X*16+8)) < 11.5 and Y*16-4 < y < Y*16+20 and not u and lane(X, Y, u)[1](y) < z-20 for X, Y, u in ((int(x//16)+a, int(y//16)+b, u) for a in (-1, 0, 1) for b in (-1, 0, 1) for u in (False,)) if (X, Y) in LOWER)
LOWER = {(a, b) for a, b, u, *_ in json.load(open(out+'/lanes.json')) if not u}
def scaffold(c0, r0, c1, r1, z):                                                                                                                   # a long bridge of boards on a timber frame
    x0, y0, x1, y1 = c0*16-2, r0*16, c1*16+18, r1*16+16; planks(x0, y0, x1, y1, z, 'y')
    for y in (y0+1.6, y1-1.6): beam(P(x0, y, z-3.2), P(x1, y, z-3.2), 2.2, 3.4, WOOD, tone=.25)
    xs = np.linspace(x0+3, x1-3, round((x1-x0)/27)+1)
    for a, b in zip(xs, xs[1:]):
        over = c0 == 28 and b > 586 and a < 662                                                                                                  # nothing hangs down where the street passes below
        for y in (y0+1.6, y1-1.6) if not over else (): beam(P(a, y, z-17), P(b, y, z-17), 1.7, 1.9, WOOD, tone=.3); beam(P(a, y, z-16.6), P(b, y, z-4.6), 1.5, 1.5, WOOD); beam(P(b, y+.1, z-16.6), P(a, y+.1, z-4.6), 1.5, 1.5, WOOD)
        beam(P(a, y0-1.6, z+1), P(b, y0-1.6, z+12), 1.1, 1.1, WOOD)
    beam(P(xs[0]-1.5, y0-1.6, z+12.6), P(xs[-1]+1.5, y0-1.6, z+12.6), 1.5, 1.4, WOOD, tone=.4); beam(P(xs[0]-1.5, y0-1.6, z+6.4), P(xs[-1]+1.5, y0-1.6, z+6.4), 1.1, 1, WOOD, tone=.4)
    for x in xs:
        beam(P(x, y0-1.6, z-4), P(x, y0-1.6, z+14), 1.8, 1.8, WOOD); pad(P(x, y0-1.6, z+13.9), 1.4, 1.4, 1.)
        for y in (y0+1.6, y1-1.6):
            g = float(at('low', x, y))-1.5; was = G.names[G.now]; G.name('posts'); beam(P(x, y, g), P(x, y, z-4.8), 2.4, 2.4, WOOD) if not blocked(x, y, g, z) else None; G.name(was)
        if not (c0 == 28 and 588 < x < 660): beam(P(x, y0+1.6, z-17), P(x, y1-1.6, z-5), 1.4, 1.4, WOOD)
def minedoor(m):                                                                                                                                    # a way into the mine: two posts and a beam before the rock, a roof of poles with snow on it, more timber inside, and a barrel with a lantern beside it
    cx, cy, z0 = m[:3]; Q = lambda u, v, z: P(*door_xy(m, u, v), z0+z); w, h = DOOR_W/2, DOOR_H; R3, O3 = unit(Q(1, 0, 0)-Q(0, 0, 0)), unit(Q(0, -1, 0)-Q(0, 0, 0)); ax = np.stack([R3, O3, (0, 0, 1.)]); G.name('posts')
    for k, v in enumerate((0, -11.5, -27, -43)):
        t = (.62, .4, .25, .1)[k]; q = 3.7 if k < 2 else 3; e = 0 if k < 2 else -2.6
        for sd in (-1, 1): beam(Q(sd*(w+2.1+e), v, -2), Q(sd*(w+1.1+e), v, h-.4), q, q, WOOD, up=O3, tone=t+R.uniform(-.06, .06))
        beam(Q(-w-(6.5 if k < 2 else 1), v+.2, h+1.6), Q(w+(6.5 if k < 2 else 1), v+.2, h+1.6+R.uniform(-.5, .5)), 4.2, 4.3 if k < 2 else 3, WOOD, tone=t+.06)
        if k: continue
        for sd in (-1, 1): beam(Q(sd*(w+.6), v, h-9.5), Q(sd*(w-6.5), v, h-.3), 2.1, 2.3, WOOD, up=O3, tone=.45); boxes(Q(sd*(w+2), v, .7), ax, (3.1, 3.1, 1.5), COBBLE, .4); pad(Q(sd*(w+4), v+1.6, 0), 3.6, 2.4, 1.6, .2, ax); [boxes(Q(sd*(w+1.2)+a, v+2.25, h+1.6+b), ax, (.45, .3, .45), IRON, .1, .8) for a, b in ((-1, -1), (1, 1))]
    for sd in (-1, 1):                                                                                                                              # boards that hold back the rock at both sides
        for k, z in enumerate(np.arange(2.6, h-1, 5.1)): beam(Q(sd*(w+4.3), -.6+R.uniform(-.8, .6), z), Q(sd*(w+4.1), -13, z+R.uniform(-.4, .4)), 1.1, 4.7, WOOD, tone=R.uniform(.15, .5))
    for u in np.linspace(-w-4.6, w+4.6, 8): v = 3.1+R.uniform(-1.2, 1.1); beam(Q(u+R.uniform(-.3, .3), v, h+5.1), Q(u+R.uniform(-.5, .5), -15.5, h+5.9), 4.0*R.uniform(.88, 1.02), 2.2, WOOD, tone=R.uniform(.3, .75))
    for u, v, rx, ry, q in ((-11.5, -6.6, 6.2, 6.6, 3.3), (.5, -7.8, 8.6, 5.6, 3.9), (12.2, -6.2, 5.8, 6.9, 3.1), (5.6, -3.2, 4.4, 3.4, 2.3), (-4.8, -2.6, 3.8, 3.1, 1.9)): pad(Q(u, v, h+6.1), rx, ry, q, .16, ax)
    x, y = door_xy(m, BARREL_AT[0]*hand(m), BARREL_AT[1]); G.name('mine barrels'); G.up = z0; barrel(x, y, False); G.up = 0.; c = P(x, y, z0+12.7); storm_lantern(c)
    for t in (2.2, 3.4, 4.3): pad(c+(4.0*math.cos(t), 4.0*math.sin(t), .7), 1.3, .9, .6, .2)                                                         # a little snow left on the rim, away from the warm lantern
    lamps.append((Q((BARREL_AT[0]-1)*hand(m), BARREL_AT[1]+9.5, 23), 2.1e4))
def secret():                                                                                                                                      # the hidden way out: timber and a lantern on a barrel inside, and before it a door made of the same rock as the cliff
    cx, cy, w, h, deep = SECRET; reseed(880); G.name('posts')
    for k, v in enumerate((-21.5, -31, -43)):
        t = (.6, .36, .2)[k]; [beam(P(cx+sd*(w+.8), cy+v, -2), P(cx+sd*(w-.4), cy+v, h-5), 3.5, 3.5, WOOD, up=(0, 1, 0), tone=t+R.uniform(-.06, .06)) for sd in (-1, 1)]; beam(P(cx-w-3, cy+v+.2, h-3.2), P(cx+w+3, cy+v+.2, h-3.2+R.uniform(-.5, .5)), 3.9, 3.8, WOOD, tone=t+.08)
        [beam(P(cx+sd*(w-.6), cy+v, h-12), P(cx+sd*(w-6.8), cy+v, h-4.6), 1.9, 2.1, WOOD, up=(0, 1, 0), tone=t) for sd in (-1, 1)]
    G.name('secret drifts'); [pad(P(cx+u, cy+v, -.4), rx, ry, q, .25) for u, v, rx, ry, q in ((-14.2, -9, 3.9, 5.4, 2.8), (-14.6, -16, 3., 6, 1.9), (14.4, -6, 3.6, 4, 2.1))]
    for u, v, r in ((-9.5, -27.5, 1.5), (3.8, -30.5, 1.2), (-2.5, -34, .9)): ROCKS_SMALL.put(BARE[R.integers(0, len(BARE))], P(cx+u, cy+v, .3), r, .5)
    G.name('secret barrel'); x, y = cx+11.6, cy-24.; barrel(x, y, False); c = P(x, y, 12.7); n = len(G.t); storm_lantern(c)
    for j in range(n, len(G.t)): b = G.k[j] == GLASS; G.s[j] = np.where(b[:, None], np.array((1, 0, 1), np.float32)*G.s[j]+np.array((0, .05, .6), np.float32), G.s[j])                                              # deep in the rock it burns by day too, see Daylight in native/world.h
    lamps.append((P(cx+7., cy-18.5, 21), -1.3e4))
    S = Pile(); G.name('secret door'); G.part = 1; mid = cy-3.6; boxes(P(cx, mid-1.5, 18.7), np.eye(3), (w+3.6, 2.2, 23), STONE, .5, .3)
    for u, v, z, r, f in ((-8.4, 0, 24, 10.4, 1), (8.2, .3, 22, 10.2, 1), (-6.6, -.6, 42.6, 10.6, 1), (8.8, -.4, 42.2, 10.4, 1), (.4, .8, 32, 8, 0), (-14.6, 0, 35, 6.8, 1), (14.8, 0, 33.5, 6.8, 1), (-16.2, .4, 18, 7, 1), (15.2, .4, 16, 6.4, 1), (0, .8, 11, 6.8, 0)): S.put(FAM[f][1][R.integers(0, 16)], P(cx+u, mid+v, z-r*FAM[f][0]), r, .03)
    [G.add(np.stack([t[..., 0], OY-mid+(t[..., 1]-OY+mid)*.48, t[..., 2]], -1), k, s) for t, k, s in zip(S.t, S.k, S.s)]; G.part = 0                                     # a slab, half as thick as it is wide
def steps(x0, x1, y0, y1, zt, zb):                                                                                                                  # worn stone steps: pale front edges, snow swept into the corners
    n = round((zt-zb)/2.); y0, y1 = y0+.4, y1-.7; d = (y1-y0)/n; W = x1-x0
    for j in range(n):
        x = x0-R.uniform(0, 6); z = zt+(zb-zt)*(j+.5)/n; yf = y0+(j+1)*d+.3
        while x < x1-.5:
            e = x+R.uniform(9, 17); e = x1 if e > x1-5 else e; l = max(x, x0); m, h, up = (l+e)/2, (e-l)/2-.12, z+R.uniform(-.12, .08); t = np.clip(.55+R.normal(0, .14), 0, .85)
            boxes(P(m, y0+(j+.5)*d-.1, up-3), np.eye(3), (h, d/2-.05, 3), PAVING, .4, t); boxes(P(m, yf-.5+R.uniform(-.1, .1), up-.55), np.eye(3), (h, .85, .62), COBBLE, .34, np.clip(.86+R.normal(0, .1), 0, 1)); boxes(P(m, yf+.12, up-1.6), np.eye(3), (h, .2, .55), PAVING, .05, 0); x = e
        side = min(W*.30, 13)
        for sd in (-1, 1):
            e = x0 if sd < 0 else x1
            if R.random() < .6: w = side*(.14+.36*R.random()**1.5); pad(P(e-sd*(w*1.24+.3), y0+(j+.36)*d, z-.1), w, d*R.uniform(.22, .38), .35+.12*w*R.uniform(.7, 1.1), .18)
            if W > 30 and R.random() < .5: w = R.uniform(1.5, 4.5); pad(P(e-sd*(side+R.uniform(0, 6)), y0+j*d+.9, z-.05), w, .75, R.uniform(.35, .6), .22)
        if R.random() < .35: pad(P((x0+x1)/2+R.uniform(-.2, .2)*W, y0+j*d+.75, z-.05), min(W*.18, R.uniform(2, 5)), .6, .4, .22)
def wall(x0, x1, y, z0, z1): f = Face(P(x0, y), P(x1, y)); masonry(f, 0, f.len, z0, z1, w=1.4); boxes(P((x0+x1)/2, y-3.4, (z0+z1)/2-.6), np.eye(3), ((x1-x0)/2, 3, (z1-z0)/2-.6), COBBLE, .2, .2)
def valve_pipe(x0, x1, y, z, turn=True, wall=True):                                                                                                            # a brass pipe out of a wall, with a hand wheel, that goes into the ground
    G.up = z; a, b = P(x0, y, 10), P(x1, y, 10); pipe(a, b, 1.4); lathe(b, [(0, -1.5), (1.9, -1.5), (1.9, 1.5), (0, 1.5)], BRASS, 14, b-a, .7); pipe(b, b-(0, 0, 11), 1.4); [(pipe(a, a-(0, 0, 11), 1.4), lathe(a, [(0, -1.5), (1.9, -1.5), (1.9, 1.5), (0, 1.5)], BRASS, 14, a-b, .7)) for _ in range(not wall)]; valve(P((x0+x1)/2, y, 11.3)) if turn else None; G.up = 0.
def shelf(c, r, z):                                                                                                                              # a small landing over the street, held up by struts from the cliff on its right
    x0, y0, x1, y1 = c*16-1, r*16+.4, c*16+16, r*16+16; planks(x0, y0, x1+3.5, y1+3.5, z, 'x')
    for y in (y0+2, y1-2.5): beam(P(x0+.5, y, z-3), P(x1-1, y, z-3), 2, 3, WOOD, tone=.25); G.name('posts'); beam(P(x1-.5, y, z-14), P(x0+3, y, z-4.4), 1.6, 1.8, WOOD); G.name('landing %d %d' % (c, r))
def things():
    G.name('grates'); [grate(608, y, 624, y+15.5) for y in range(754, 830, 16)]; [grate(592+16*i, 864+16*j, 607.6+16*i, 879.6+16*j) for i in range(3) for j in range(3)]
    for c, r in GRATES: G.up = street(c*16+8, r*16+8); y0 = max([r*16+.2]+[f[3]+1.2 for f in FOOT if f[0] < c*16+15 and f[2] > c*16+1 and r*16-3 < f[3] < r*16+6]); grate(c*16+.2, y0, c*16+15.8, r*16+15.8)
    G.up = 0.
    for c, a, b, zt, zb in STAIRS: G.name('stairs %d' % c); reseed(500+c); stairs(c, a, b, zt, zb)
    for d in DECKS[:-1]: G.name('deck %d %d' % d[:2]); reseed(600+d[0]*64+d[1]); deck(*d)
    go_on('bridge'); G.name('high bridge'); scaffold(*BRIDGE); G.name('west bridge'); scaffold(*DECKS[-1])
    G.name('street steps'); [(reseed(700+k), steps(*s)) for k, s in enumerate(STEPS)]; go_on('walls'); [(G.name('brick wall %d' % w[0]), wall(*w)) for w in WALLS]
    for n, (x, y, z, e) in enumerate(((592, 373.5, 10, (552, 369.5, -1)), (400, 500.5, 10, (372, 496, -1)), (700, 568, 0, (688.6, 565, -1)), (747, 619.5, 0, (763, 616, 1)))):
        G.name('boiler %d' % (n+2)); G.up = z
        boiler(x, y, e or (x+26, y-3, 1)); G.up = 0.
    [(reseed(820+k), minedoor(m)) for k, m in enumerate(MOUTHS)]; go_on('lamps')
    G.name('more barrels')
    for x, y, z in ((680, 387.4, 10), (691.6, 387.2, 10), (691.6, 375.4, 10), (535.5, 291.2, 34), (744, 470, 10), (744, 482.3, 10), (715.4, 664, 0), (715.4, 675.8, 0), (703.8, 677.5, 0), (842, 274.2, 54)): G.up = z; barrel(x, y)
    G.up = 0.; G.name('coal')
    for x, y, z in ((569, 382, 10), (584, 391, 10), (692.6, 584.5, 0), (600, 168, 20), (744.8, 401, 10)): G.up = z; heap(x, y, 4.1 if x != 584 else 2.8, IRON)
    G.up = 0.; G.name('pipes'); valve_pipe(577, 600.5, 221, 20, False, False); valve_pipe(643.6, 632, 262, 20, False); valve_pipe(462, 488, 317, 34); valve_pipe(472, 494.5, 250, 34)
    G.name('street signs'); hanging_sign(631, 378, 10+34, 'teapot', 643.8); hanging_sign(487, 506, 10+34, 'sword', 500)
    for c, r, z in SHELF: G.name('landing %d %d' % (c, r)); shelf(c, r, z)
    for i, m in enumerate(globals().get('MACHINES', ())[1:]): G.name('machine %d' % (i+2)); winding_gear(m, 4200+10*i)
    if 'SECRET' in globals(): secret()
    G.name('street steps'); x0, x1, y0, _, zt, _ = STEPS[-1]; [boxes(P((a+b)/2, y0-1.6, zt-3), np.eye(3), ((b-a)/2-.12, 2, 3), PAVING, .5, t) for a, b, t in ((x0, x0+9.5, .62), (x0+9.5, x1, .5))]                      # the top stone reaches back to the snow

# ---- the street and the snow, lifted to the height of the ground
RX0, RY0, RX1, RY1 = AREA; DROP = globals().get('BREAK', 3); GR = GRATINGS+[(c*16, r*16, c*16+16, r*16+16) for c, r in GRATES]

def widest(a, n, f):
    for _ in range(n): b = np.pad(a, 1, mode='edge'); a = f.reduce([b[1:-1, 1:-1], b[:-2, 1:-1], b[2:, 1:-1], b[1:-1, :-2], b[1:-1, 2:]])
    return a
def parted(t, f):                                                             # triangles cut along the line where f, given at their corners, is 0: what lies above it, what lies below it
    up = f > 0; n = up.sum(1); out_ = [t[n == 3]], [t[n == 0]]
    for m, side in ((1, 0), (2, 1)):
        k = n == m; j = np.argmax(up[k] if m == 1 else ~up[k], 1); r = np.arange(len(j)); (a, b, c), (fa, fb, fc) = [[w[k][r, (j+i) % 3] for i in range(3)] for w in (t, f)]; p, q = a+(b-a)*(fa/(fa-fb))[:, None], a+(c-a)*(fa/(fa-fc))[:, None]
        out_[side].append(np.stack([a, p, q], 1)); out_[1-side].extend([np.stack([p, b, c], 1), np.stack([p, c, q], 1)])
    return [np.concatenate(o) for o in out_]
def soft(a, n):
    for _ in range(n): b = np.pad(a, 1, mode='edge'); a = (b[1:-1, 1:-1]*2+b[:-2, 1:-1]+b[2:, 1:-1]+b[1:-1, :-2]+b[1:-1, 2:])/6
    return a
def box_gap(X, Y, b): return np.hypot(np.maximum(np.maximum(b[0]-X, X-b[2]), 0), np.maximum(np.maximum(b[1]-Y, Y-b[3]), 0))
def zones(g, X):                                                                                                                                   # fine near the ways, coarser far away; neighbours overlap a little
    n = 16//g*g; far = at('far', X[0], X[1]); by, bx = [(np.arange(k-1)//16) for k in X[0].shape]; F = np.full((by[-1]+1, bx[-1]+1), 1e9); np.minimum.at(F, (np.repeat(by[:, None], len(bx), 1), np.repeat(bx[None], len(by), 0)), far[:-1, :-1]); return F[by][:, bx]
def ground():
    global h
    G.name('street'); C, H, T, AX_ = [], [], [], []; y = float(RY0); CUT = GR+[(q[0], q[2], q[1], q[3]) for q in STEPS]
    while y < RY1:
        d = R.uniform(4.2, 7.0); l = R.uniform(4.5, 11.5, int((RX1-RX0)/6))*(1 if d < 6 else 1.15); e = RX0-R.uniform(0, 8)+np.cumsum(l); cx, cy = e-l/2, y+d/2; y1 = y+d; near_ = np.any([(a-6 < cx) & (cx < c+6) & (b-6 < cy < f+6) for a, b, c, f in ROADS], axis=0)
        ok = (near_ | (((at('instreet', cx, cy) > 0) | (at('outstreet', cx, cy) < 7)) & (at('offall', cx, cy) < 22))) & (at('inrock', cx, cy) < 3) & (at('level', cx, cy) == STREET) & ~at('under', cx, cy).astype(bool) & (cx < RX1); row = []
        for a, b in zip(cx[ok], l[ok]):
            left = [(a-b/2, y, a+b/2, y+d)]
            for q in CUT:
                if not (q[0] < a+b/2 and a-b/2 < q[2] and q[1] < y+d and y < q[3]): continue
                left = [w for v in left for w in ([v] if not (q[0] < v[2] and v[0] < q[2] and q[1] < v[3] and v[1] < q[3]) else [(v[0], v[1], min(q[0], v[2]), v[3]), (max(q[2], v[0]), v[1], v[2], v[3]), (max(v[0], q[0]), v[1], min(v[2], q[2]), q[1]), (max(v[0], q[0]), q[3], min(v[2], q[2]), v[3])]) if w[2]-w[0] > .9 and w[3]-w[1] > .9]
            row += left
        for x_, y_, x2, y2 in row:
            cx, l, cy, d = (x_+x2)/2, x2-x_, (y_+y2)/2, y2-y_
            for oy, hd in (((-d/4, d/4), (d/4, d/4)) if d > 5.6 and R.random() < .34 else ((0, d/2),)): z = float(at('ground', cx, cy+oy)); top = .42-abs(R.normal(0, .24)); C.append(P(cx, cy+oy, z+top-1.5)); H.append((l/2-.16, hd-.16, 1.5)); an = R.normal(0, .025); AX_.append([(math.cos(an), math.sin(an), 0), (-math.sin(an), math.cos(an), 0), (0, 0, 1)]); T.append(np.clip(.5+R.normal(0, .22)+.5*(fbm(np.array(cx*.02), np.array(cy*.02), 40)-.5), 0, 1))
        y = y1
    g = 1.; X, Y = np.meshgrid(np.arange(RX0, RX1+g, g), np.arange(RY0, RY1+g, g)); Z = at('ground', X, Y).astype(float); wob = (fbm(X*.055, Y*.055, 50, 4)-.5)*16; sd = at('outstreet', X, Y)-at('instreet', X, Y)+wob; way = at('allways', X, Y); off = at('offall', X, Y); sd = np.maximum(sd, off-12+wob*.4)
    near = np.full(X.shape, 99.)                                                                                                                    # drifts lean against walls
    for a, b, c, d, z in FOOT:
        if (a, b, c, d) in LOOSE: continue
        k = (slice(max(int(b-RY0-99), 0), int(d-RY0+99)), slice(max(int(a-RX0-99), 0), int(c-RX0+99))); near[k] = np.where(np.abs(Z[k]-z) < 8, np.minimum(near[k], box_gap(X[k], Y[k], (a, b, c, d))), near[k])
    sd = np.maximum(sd, (4.5-near)*1.4+wob*.75); road = np.min([np.maximum(np.maximum(a-X, X-c), np.maximum(b-Y, Y-d)) for a, b, c, d in ROADS], axis=0)+(fbm(X*.06, Y*.06, 52, 4)-.5)*13; sd = np.minimum(sd, np.where(road < 6, road*1.2-1.5+wob*.25*(road > -3), 99)); sd = np.where((Y < 792) & (Y > 750) & (road < 0), -5, sd)
    sd = np.where((at('level', X, Y) != STREET) & (near > 0), np.maximum(sd, 6+wob*.3), sd)                                                       # only the street is paved
    for a, c, b, d, zt, zb in STEPS: sd = np.where((X > a-1) & (X < c+1) & (Y > b-1) & (Y < d+1), -5, sd)
    for a, b, c, d in globals().get('TRODDEN', ()): sd = np.where((Y > b) & (Y < d) & (X > a-1) & (X < c+1), np.minimum(sd, 7-2.1*np.minimum(X-a, c-X)+wob*.55), sd)                       # worn steps under the snow
    for a, b, d in halls() if 'halls' in globals() else (): u, v = np.abs(X-a), Y-b; sd = np.where((u < 13) & (v < -2.2) & (v > -d-1), -6, np.where((u < 14) & (v >= -2.2) & (v < 11), np.minimum(sd, -4+np.maximum((u-6.2)*2.2, 0)+np.maximum(v-4.5, 0)*1.6+wob*.35), sd)); near = np.where((u < 13) & (v < 0) & (v > -d-1), 99, near)                       # no snow in the halls behind the doors, and the doorstep is swept
    for a in (1, -1):                                                                                                                               # no crumbs of snow on the street, no loose holes in the snow
        m = (sd*a > 0) & (near > 0); core = widest(m, 6, np.minimum)
        for _ in range(8): core = widest(core, 1, np.maximum) & m
        sd = np.where(m & ~core & (near > (3 if a > 0 else 0)), -a*2.5, sd)
    h = -1.2+1.75*smooth((sd+1)/5)+.28*(fbm(X*.05+Y*.02, Y*.11, 60)-.5)*2+.10*fbm(X*.4, Y*.4, 61, 2); free = smooth((way-12.5)/16)
    h = np.where(sd > 0, h+free*smooth(sd/7)*(1.2+5*fbm(X*.03, Y*.03, 62)*smooth(sd/16)+2.6*np.exp(-near/5)), h); t = soft(smooth((widest(h, 3, np.maximum)-widest(h, 3, np.minimum)-.8)/2.), 3); h = soft(h, 2)*(1-t)+soft(h, 9)*t; h = np.where(way < 13, np.minimum(h, .98), h)      # snow has no steps, not even beside the paving
    under = np.array([sd[int(np.clip(round(OY-c[1]-RY0), 0, sd.shape[0]-1)), int(np.clip(round(c[0]+OX-RX0), 0, sd.shape[1]-1))] for c in C]) < 9; G.name('street'); boxes(np.array(C)[under], np.array(AX_)[under], np.array(H)[under], PAVING, .42, np.array(T)[under]) if C else None; FLOOR = np.where(sd > 17, -.22, .47)
    def prints(x, y, dx, dy, n, side=2.1, gap=8.6, rx=1.5, ry=2.7, deep=1.7):                                                                             # a line of footprints in the snow
        global h
        L = math.hypot(dx, dy); dx0, dy0 = dx/L, dy/L; way_ = 0.
        for i in range(n):
            s = side if i % 2 else -side; way_ += gap*R.uniform(.86, 1.14); t = (.13 if s < 0 else -.13)+R.uniform(-.14, .14); dx, dy = dx0*math.cos(t)-dy0*math.sin(t), dy0*math.cos(t)+dx0*math.sin(t); cx, cy = x+dx0*way_-dy0*s+R.normal(0, .5), y+dy0*way_+dx0*s+R.normal(0, .5); k = (slice(int(cy-RY0-8), int(cy-RY0+9)), slice(int(cx-RX0-8), int(cx-RX0+9))); u, v = (X[k]-cx)*dx+(Y[k]-cy)*dy, -(X[k]-cx)*dy+(Y[k]-cy)*dx; q = (u/ry)**2+(v/rx)**2; h[k] = np.where((q < 2.6) & (sd[k] > 1), np.maximum(h[k]-deep*np.exp(-q*q*.9)+.16*np.exp(-(q-1.9)**2*4), np.minimum(h[k], FLOOR[k])), h[k])
    for x0, am in RUTS:                                                                                                        # wheel ruts of the ore carts
        q = np.abs(X-x0-am*np.sin(Y*.035)-1.2*np.sin(Y*.11)); fade = smooth((Y-930)/20)*(sd > 1); h = np.where(q < 5, np.maximum(h-(.85*np.exp(-(q/1.7)**4)-.16*np.exp(-((q-3)/1.)**2))*fade, np.minimum(h, FLOOR)), h)
    for q in PRINTS: prints(*q)
    rock = at('inrock', X, Y); keep = np.maximum.reduce([h[:-1, :-1], h[1:, :-1], h[:-1, 1:], h[1:, 1:]]) > -.35; keep &= (rock[:-1, :-1] < 9) & ~at('under', X, Y)[:-1, :-1].astype(bool)
    for x0, y0, x1, y1 in GR: keep &= ~((X[:-1, :-1] > x0-1) & (X[:-1, :-1] < x1) & (Y[:-1, :-1] > y0-1) & (Y[:-1, :-1] < y1))
    G.name('snow'); F = zones(1, (X, Y)); S_ = at('surface', X, Y).astype(float); may = (rock < 5) & ~at('under', X, Y).astype(bool) & ~((rock > 0) & (Z-S_ > 3.5)); may &= ~((np.abs(X-SECRET[0]) < SECRET[2]+5) & (Y < SECRET[1]-23+11*fbm(X*.13, Y*.09, 222)+.055*(X-SECRET[0]+3)**2) & (Y > SECRET[1]-SECRET[4])) if 'SECRET' in globals() else True; corners4 = lambda w: [w[:-1, :-1], w[1:, :-1], w[:-1, 1:], w[1:, 1:]]
    for g, zone, drop in ((1, F < 60, 0), (2, widest(((F >= 60) & (F < 170)).astype(float), 2, np.maximum) > 0, .03), (4, widest((F >= 170).astype(float), 4, np.maximum) > 0, .06)):                                                         # where the ground drops, the snow ends in a smooth round rim and goes on below
        x_, y_, z_, h_, m = (w[::g, ::g] for w in (X, Y, Z, h, may)); hi, lo_ = widest(np.where(m, z_, -1e3), 5, np.maximum), widest(np.where(m, z_, 1e3), 5, np.minimum); step = widest(np.where(m, z_, -1e3), 1, np.maximum)-widest(np.where(m, z_, 1e3), 1, np.minimum); edge = m & (hi-lo_ > DROP+g) & (widest(np.where(m, step, 0), 5, np.maximum) > np.minimum(8*g, .6*(hi-lo_))); below = edge & (z_ <= (hi+lo_)/2); k = (keep & zone)[::g, ::g][:x_.shape[0]-1, :x_.shape[1]-1]
        for m1, need in ((m & ~below, None), (m & ~(edge & ~below), below)):
            share = soft(m1.astype(float), 2); z1 = np.where(m1, z_, soft(np.where(m1, z_, 0), 2)/np.maximum(share, 1e-3)); some = np.minimum.reduce(corners4(share)) > .02
            if need is None: gy, gx = np.gradient(share); g2 = np.maximum(gx*gx+gy*gy, 1e-4); on = share > .5; rim = widest((edge & ~below) | ~m, 2, np.maximum); go = np.where(on, 0, (.5-share)/g2); go = go*np.minimum(1, 1.45/np.maximum(np.abs(go)*np.sqrt(g2), 1e-6)); v = [x_+go*gx*g, y_+go*gy*g, z1+h_-1.1*rim*(1-smooth((share-.5)/.42))]; q = np.maximum.reduce(corners4(on))
            else: v = [x_, y_, z1+h_]; q = np.maximum.reduce(corners4(need))
            sheet(np.stack([v[0]-OX, OY-v[1], v[2]-drop], 2), SNOW, k & q & some, .5)
    G.name('ground'); deep = smooth((rock-4)/8); low = widest(np.where(rock > 0, S_, Z), 4, np.minimum); B = np.where(rock > 0, low-.4-deep*(3.8+1.2*fbm(X*.2, Y*.2, 33)), low-1.6); B = soft(B, 2)       # one closed sheet below everything: paving under the street, snow on ledges, bare rock where it is steep
    bare = widest(np.where((rock > 0) | (sd < 9) | at('lip', X, Y).astype(bool) | at('under', X, Y).astype(bool) | (np.abs(widest(Z, 2, np.maximum)-low) > 2.5), 1, 0), 6, np.maximum) > 0
    for g, a, b in ((2, 0, 170), (4, 170, 1e9)):
        v = np.stack([X-OX, OY-Y, B-(.3 if g > 2 else 0)], 2)[::g, ::g]; z = v[..., 2]; k = (bare & (at('far', X, Y) >= a) & (at('far', X, Y) < b+8))[::g, ::g][:-1, :-1]; q = [z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]]; rise = (np.maximum.reduce(q)-np.minimum.reduce(q))/g; steep = rise > .95; steep = ~widest(widest(~steep, 2, np.minimum), 2, np.maximum) | steep; steep &= not globals().get('WILD') or (widest(rock, 1, np.maximum) > 0)[::g, ::g][:-1, :-1]; road_ = ((sd < 3) & (rock == 0))[::g, ::g][:-1, :-1]
        k &= ~np.logical_or.reduce([in_mouth(*(w[a_::g, b_::g][:k.shape[0], :k.shape[1]] for w in (X, Y)), z[a_//g:, b_//g:][:k.shape[0], :k.shape[1]], 1.08) for a_ in (0, g) for b_ in (0, g)]) if MOUTHS or 'MEADOW' in globals() else True; sheet(v, STONE, k & steep & road_, .3); sheet(v, PAVING, k & ~steep & road_, .05)
        f = np.pad(steep.astype(float), 1, mode='edge'); f = soft((f[:-1, :-1]+f[1:, :-1]+f[:-1, 1:]+f[1:, 1:])/4, 3)-.5+.2*(fbm(X*.22, Y*.22, 34)-.5)[::g, ::g]; i, j = np.nonzero(k & ~road_); w = np.concatenate([np.stack([np.stack([s[i+a_, j+b_] for a_, b_ in c], 1) for s in (v[..., 0], v[..., 1], v[..., 2], f)], 2) for c in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0)))])
        for t, kind in zip(parted(w[..., :3], w[..., 3]), (STONE, SNOW)): G.add(t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-6], kind, (.3 if kind == STONE else .5, 0, .5))
    if 'MEADOW' in globals(): own_parts.green(X, Y, Z+h, rock)                                                                                   # grass and flowers stand on the finished ground

# ---- who stands where, as boxes on the right height
W = json.load(open(out+'/lanes.json')); TILES = [(x, y, bool(u)) for x, y, u, *_ in W if (x, y) not in DOORS and ((x, y) not in COVERED or u)]; HID = {(x, y, bool(u)) for x, y, u, *_, hid in W if hid}; SET = set(TILES); fence = {tuple(q) for q in json.load(open(out+'/walk.json'))['fence']}
LOW, TOP_, HALF, SLOPE = 1.15, 28.5, 10, math.tan(math.radians(16)); BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]; KIND = {q: lane(*q) for q in TILES}
def corners(HALF=HALF):
    res = []
    for X_, Y_, u in TILES:
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            o = (X_+dx, Y_+dy, u)
            if o not in SET or (dy and (X_, Y_) in fence): continue
            a, b = KIND[X_, Y_, u], KIND[o]; y0, y1 = Y_*16+6.5, (Y_+dy)*16+9.5; za = [a[1](y0), a[1](y1)] if not dy else [a[1](y0), b[1](y1)]; zb = [b[1](y0), b[1](y1)] if dx else za
            if abs(za[0]-zb[0]) > 3 or (dy and abs(a[1](Y_*16+16)-b[1](Y_*16+16)) > 3): continue
            m = 2.8 if 'stairs' in (a[0], b[0]) else min(LOW+.5*abs(za[1]-za[0]), 2.6)
            res.append([P(x, y-z*SLOPE, zz[k]+z) for x, zz in ((X_*16+8-HALF, za), ((X_+dx)*16+8+HALF, zb)) for k, y in enumerate((y0, y1)) for z in (m, TOP_)])
    return np.array(res)
def feet_maps():                                                                                                                                   # the height of somebody's feet at every spot, one picture for each level
    F = np.full((2, 1044, 1044), np.nan)
    for b, u in zip(LANES, OWN_U): x0, x1, y0, y1 = [int(round(v)) for v in (b[0, 0]+OX, b[7, 0]+OX, OY-b[0, 1]+LOW*SLOPE, OY-b[2, 1]+LOW*SLOPE)]; F[int(u), max(y0, 0)+10:y1+10, max(x0, 0)+10:x1+10] = np.linspace(b[1, 2]-TOP_, b[3, 2]-TOP_, y1-max(y0, 0))[:, None]
    return F
def setup(half=HALF):
    global LANES, OWN_U, room, FEET
    LANES = corners(half); OWN_U = []
    for X_, Y_, u in TILES:
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            o = (X_+dx, Y_+dy, u)
            if o not in SET or (dy and (X_, Y_) in fence): continue
            a, b = KIND[X_, Y_, u], KIND[o]; y0, y1 = Y_*16+6.5, (Y_+dy)*16+9.5
            if abs(a[1](y0)-(b[1](y0) if dx else a[1](y0))) > 3 or (dy and abs(a[1](Y_*16+16)-b[1](Y_*16+16)) > 3): continue
            OWN_U.append(u)
    room = BVHTree.FromPolygons([Vector(v) for b in LANES for v in b], [tuple(k*8+j for j in f) for k in range(len(LANES)) for f in BOX]); FEET = feet_maps()
def feet(l, x, y): return FEET[l][np.clip((y+10).astype(int), 0, 1043), np.clip((x+10).astype(int), 0, 1043)]
def inside(v):                                                                                                                                      # points within a person's space
    x, y, z = v[:, 0]+OX, OY-v[:, 1], v[:, 2]; hit = np.zeros(len(v), bool)
    for l in (0, 1):
        f = feet(l, x, y)
        for _ in range(3): d = np.where(np.isnan(f), 10., z-f); f = feet(l, x, y+np.clip(d, 0, 30)*SLOPE)
        hit |= (z-f > 2.7) & (z-f < TOP_)
    return hit
def near_way(t): c = t.mean(1); r = np.abs(t-c[:, None]).max((1, 2)); return at('allways', c[:, 0]+OX, OY-c[:, 1]) < 24+r*1.5
def bvh(t): return BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t)*3).reshape(-1, 3).tolist())
def touching(t, own):
    k = near_way(t); t, own = t[k], own[k]
    if not len(t): return set()
    return {int(own[q]) for q, _ in bvh(t).overlap(room)} | set(own[inside(t.reshape(-1, 3)).reshape(-1, 3).any(1)].tolist())
def flat(p, w=None):
    w = range(len(p.t)) if w is None else w
    if not len(w): return np.zeros((0, 3, 3), np.float32), np.zeros(0, int)
    return np.concatenate([p.t[j] for j in w]), np.repeat(np.asarray(list(w)), [len(p.t[j]) for j in w])
Dc = TALL/2/math.tan(math.radians(FOV/2)); rp = math.radians(PITCH); OFF = np.array((0, -Dc*math.cos(rp), Dc*math.sin(rp))); must = sorted(SET-HID); where = {}
def look(tri, own, tiles):                                                                                                                          # which things stand between the camera and a person on these tiles
    c, big = tri.mean(1), np.ptp(tri, axis=1).max(1) > 12; M = np.zeros((1300, 1300), bool)
    for x, y, u in tiles: M[y*16+80:y*16+320, x*16+92:x*16+124] = True                                                                              # only what can stand between these people and the camera
    k = near_sight(tri) & (big | M[np.clip(OY-c[:, 1]+100, 0, 1299).astype(int), np.clip(c[:, 0]+OX+100, 0, 1299).astype(int)]); tri, own = tri[k], own[k]; t = bvh(tri); res = {}
    for q in tiles:
        x, y, u = q; f = KIND[q][1](y*16+8); eye = Vector(P(x*16+8, y*16+8, f)+OFF); m = 2.8 if KIND[q][0] == 'stairs' else 1.4; pts = [Vector(P(x*16+8+a, y*16+8-z*SLOPE, f+z)) for a in (-9, -5, 0, 5, 9) for z in (m, 5, 10, 16, 23)]; ray = [t.ray_cast(eye, (p_-eye).normalized(), (p_-eye).length-.5) for p_ in pts]; got = [r[2] for r in ray if r[2] is not None]
        where[q] = [(round(r[0].x+OX), round(OY-r[0].y), round(r[0].z)) for r in ray if r[0] is not None][:2]; res[q] = [int(own[g]) for g in got]
    return res
def near_sight(t): c = t.mean(1); return at('far', c[:, 0]+OX, OY-c[:, 1]) < 170

# ---- crags: courses of broken stone that follow the height of the rock
def solid_built(x, y, m): return np.any([(x > a-m) & (x < c+m) & (y > b-m) & (y < d+m) for a, b, c, d, z in SOLID], axis=0)
SOLID = FOOT+[(a-1, y-7, b+1, y+2, z0) for a, b, y, z0, z1 in WALLS]+SOLID_MORE+[(c*16, q*16, c*16+16, q*16+16, 0) for c, q in GRATES]+[(q[0]-1, q[2]-1, q[1]+1, q[3]+1, 0) for q in STEPS]
def gap(x, y): return np.min([np.hypot(np.maximum(np.maximum(a-x, x-c), 0), np.maximum(np.maximum(b-y, y-d), 0)) for a, b, c, d, z in SOLID], axis=0)
KEPT, KEPT_FACES = [os.path.join(os.path.dirname(os.path.abspath(__file__)), n) for n in (PLACE+'_stones.npz', PLACE+'_faces.npz')]                        # the approved stones of the crags and of the bare walls.  A change to one corner only lays the stones of that corner anew (REDO in town_levels.py)
def keep(p, file): j = [j for j, t in enumerate(p.t) if t[..., 2].max() > -300]; np.savez_compressed(file, n=[len(p.t[i]) for i in j], t=np.concatenate([p.t[i] for i in j]), k=np.concatenate([p.k[i] for i in j]).astype(np.uint8), s=np.concatenate([p.s[i] for i in j]).astype(np.float32)); print('kept', os.path.basename(file), len(j))
def kept(p, file):                                                                                                                                 # "town_scene.py -- <work folder> rocks keep" (or faces keep) writes down how the stones lie now
    if os.path.exists(file):
        q = np.load(file); cut = np.cumsum(q['n'])[:-1]; new = [p.t, p.k, p.s]; old = [np.split(q[c], cut) for c in 'tks']; c = lambda t: (float(t[..., 0].mean())+OX, OY-float(t[..., 1].mean())); redo = lambda t: any(a <= c(t)[0] < d and b <= c(t)[1] < e for a, b, d, e in REDO)
        a, b = [j for j in range(len(old[0])) if not redo(old[0][j])], [j for j in range(len(new[0])) if redo(new[0][j])]; p.t, p.k, p.s = [[o[j] for j in a]+[w[j] for j in b] for o, w in zip(old, new)]; print('stones as before', len(a), 'laid anew', len(b))
    if 'keep' in sys.argv or (PLACE == 'town' and not os.path.exists(file)): keep(p, file)
def stones():
    def spread(step, zone):
        gx, gy = np.meshgrid(np.arange(RX0, RX1, step), np.arange(RY0, RY1, step*.88)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*step/2; x, y = (gx+R.uniform(-.3, .3, gx.shape)*step).ravel(), (gy+R.uniform(-.3, .3, gy.shape)*step).ravel(); f = at('far', x, y); k = (f >= zone[0]) & (f < zone[1]); return x[k], y[k]
    for step, zone, big in ((8.2, (0, 110), 1.), (11.5, (110, 210), 1.35), (17, (210, 999), 1.9)):
        x, y = spread(step, zone); d = at('inrock', x, y); lip = at('lip', x, y) & ~at('edge', x, y); ok = ((d > 1.5) | lip) & ~solid_built(x, y, 3) & (at('off', x, y) > 5); x, y, d, lip = x[ok], y[ok], d[ok], lip[ok]; T = np.where(lip, at('ground', x, y)-1.4, at('surface', x, y)); lo = at('low', x, y); g = gap(x, y); lump = fbm(x*.022, y*.022, 70)
        for a, b, dd, t, l, gg, lp in zip(x, y, d, T, lo, g, lip):
            for k in range(max(1, min(7, int(math.ceil((t-l)/(10*big)))))):
                r = min(R.choice([R.uniform(5, 8), R.uniform(8, 13), R.uniform(12, 18)], p=(.4, .4, .2))*big, 3.4+dd*.8 if not lp else 6.5, gg/1.12-1.8)
                if r < 3: continue
                top = t-k*10*big+(R.normal(0, .8)+(R.uniform(2, 6) if R.random() < .12 and dd > 3 else 0) if not lp and k == 0 else 0); an = np.arange(8)*math.pi/4; top = min(top, float(at('cap', a+np.r_[0, np.cos(an)*r*1.1], b+np.r_[0, np.sin(an)*r*1.1]).min())); j = R.integers(0, 3); q = FAM[j][1][R.integers(0, 16)]; ROCKS.put(q, P(a, b, top-r*FAM[j][0]), r, .05)
    x, y = spread(5., (0, 70)); d = at('inrock', x, y); e = at('offall', x, y); z = at('ground', x, y); ok = (d == 0) & (at('inrock', x+3, y+3)+at('inrock', x-3, y-3) > 0) & (e > 5) & ~solid_built(x, y, 2) & (R.random(len(x)) < .16)
    for a, b, c in zip(x[ok], y[ok], z[ok]): ROCKS.put(BARE[R.integers(0, len(BARE))], P(a, b, c-.3), R.uniform(1, 3), .5)
    portal()
    for j, t in enumerate(ROCKS.t):                                                                                                                  # nothing may fill the way into a mine
        q = np.concatenate([t.reshape(-1, 3), t.mean(1), (t[:, 0]+t[:, 1])/2, (t[:, 1]+t[:, 2])/2]); t[..., 2] -= 900*bool(in_mouth(q[:, 0]+OX, OY-q[:, 1], q[:, 2]).any())
def arch_top(u): return .82+.18*np.sqrt(np.clip(1-u*u, 0, 1))                                                                                     # how high the tunnel is across its width, u from -1 to 1
def in_mouth(x, y, z, grow=1.):                                                                                                                      # points where no rock may be: the tunnel, the timber porch before it and the place of the barrel
    hit = np.zeros(np.shape(x), bool)
    for m in MOUTHS:
        (u, v), q = door_uv(m, x, y), z-m[2]; t = np.abs(u)/(DOOR_W/2*grow)
        hit |= (t < 1) & (v < -9) & (v > -DOOR_DEEP) & (q > 1) & (q < DOOR_H*grow*arch_top(t)); hit |= (np.abs(u) < DOOR_W/2+6.4+4*(v > 1)) & (v >= -12) & (v < 20) & (q > 1) & (q < DOOR_H+11); hit |= (np.abs(u*hand(m)-BARREL_AT[0]) < 7.6) & (v > -10.5) & (v < 12) & (q > -.6) & (q < 28)
    for x0, x1, y0, y1, z0, z1 in HOLLOWS: X_, Y_ = x, y; hit |= (X_ > x0) & (X_ < x1) & (Y_ > y0) & (Y_ < y1) & (z > z0) & (z < z1)
    return hit
def portal():                                                                                                                                      # big stones round every mine door, stacked at the sides and leaning over the roof
    w, h = DOOR_W/2, DOOR_H
    for m in MOUTHS:
        big = lambda u, v, z, r, f: ROCKS.put(FAM[f][1][R.integers(0, 16)], P(*door_xy(m, u*hand(m), v), m[2]+z-r*FAM[f][0]), r, .07)                               # z is the top of the stone
        for k in range(5):
            r = R.uniform(8.4, 10.5); big(-(w+7+r*.92), -4-k*1.6, 9+k*10, r, 1); r = R.uniform(8.4, 10.5); big(w+6.5+r*.6, -13.5-r*.75-k*.8, 10+k*10, r, 1); r = R.uniform(8.4, 10.5); big(w+22+r*.5, -11-r*.7-k*1.2, 9+k*9.5, r, R.integers(0, 2))
        big(w+27, -3, 7.5, 6.5, 0); big(w+29, 2.5, 4.6, 4, 0); big(-(w+9.5), 3.5, 4.6, 3.6, 0)
        for u, v, z, r, f in ((-.62, -22, 17, 11.5, 0), (.05, -23, 19, 12, 0), (.70, -22, 16.5, 11.5, 0), (-.30, -30, 29, 13, 1), (.45, -31, 31, 13, 1), (-1.05, -27, 26, 12, 1), (1.2, -28, 27, 12.5, 1)): big(u*DOOR_W, v, h+z, r, f)
        for u, v, z, r in ((-19, -7, 50, 12), (-6, -3.5, 54, 12.5), (8, -2.5, 55, 13), (21, -4, 53, 12.5), (33, -8, 49, 11.5), (-13, -17, 62, 14), (3, -15, 66, 15), (18, -15, 65, 14.5), (31, -19, 60, 13.5), (-4, -29, 74, 15), (14, -29, 75, 15)): big(u+R.uniform(-1.5, 1.5), v+R.uniform(-1, 1), h+z, r, 0)      # a heavy brow of rock that hangs out over the timber: seen from above at this angle it covers the crag behind it, never the way below
    for x, y, z, r, f in STONES_MORE: ROCKS.put(FAM[f][1][R.integers(0, 16)], P(x, y, z-r*FAM[f][0]), r, .07)
def tunnel():                                                                                                                                      # the walls of the way into the mine: rough hewn, and black where the lantern does not reach
    w, h = DOOR_W/2, DOOR_H
    if 'SECRET' in globals():                                                                                                                       # the hidden way out: the same rough walls, but one can look in until it bends out of sight
        cx, cy, w, h, deep = SECRET; Q = lambda u, v, z: np.stack(np.broadcast_arrays(cx+u-OX, OY-cy-v, z), -1); across = np.concatenate([np.full(6, -1.), -np.cos(np.linspace(0, math.pi, 12)[1:-1]), np.full(6, 1.)]); up = np.concatenate([np.linspace(-.04, .82, 7)[:-1], arch_top(across[6:-6]), np.linspace(.82, -.04, 7)[1:]]); rows = []
        for v, k in ((-9, 1.27), (-15, 1.25), *((-15-i*(deep-15)/9, 1.16+.04*math.sin(i*2.2)) for i in range(1, 10))): rough = (fbm(np.full(len(across), v*.16)+up*2, across*2+up*3, 211)-.5)*3.4; rows.append(Q(across*w*k+rough*np.sign(across)*.7, v, up*h*(k-.06)+rough*(up > .4)))
        q = np.stack(rows)[:, ::-1]; sheet(q[:7], STONE, tone=.3); sheet(q[6:], IRON, tone=0); g, v = np.meshgrid(np.linspace(-1.5, 1.5, 21), np.linspace(-4, -deep, 27)); f = Q(g*w, v, -1.7+2.6*fbm(g*2.2, v*.15, 221)+2.2*np.maximum(np.abs(g)-.75, 0)); sheet(f[:13], STONE, tone=.1); sheet(f[12:], IRON, tone=0)
        e = q[-1]; c = Q(0., -deep, h*.4); G.add(np.stack([np.repeat(c[None], len(e)-1, 0), e[:-1], e[1:]], 1), IRON, (0, 0, 0)); boxes(P(cx, cy-14.5, h+5.6), np.eye(3), (w+6, 7, 4.6), STONE, .8, .1); w, h = DOOR_W/2, DOOR_H
    for m in MOUTHS:
        Q = lambda u, v, z: np.stack(np.broadcast_arrays(door_xy(m, u, v)[0]-OX, OY-door_xy(m, u, v)[1], m[2]+z), -1)
        across = np.concatenate([np.full(6, -1.), -np.cos(np.linspace(0, math.pi, 12)[1:-1]), np.full(6, 1.)]); up = np.concatenate([np.linspace(-.04, .82, 7)[:-1], arch_top(across[6:-6]), np.linspace(.82, -.04, 7)[1:]]); rows = []
        for v, k, kz in ((-8.5, 1.75, 1.42), (-11.5, 1.35, 1.22), (-13.5, 1.05, 1.03), *((-13.5-i*(DOOR_DEEP-13.5)/9, 1.02-.012*i, 1.) for i in range(1, 10))): rough = (fbm(np.full(len(across), v*.16)+up*2, across*2+up*3, 210)-.5)*3.0; rows.append(Q(across*w*k+rough*np.sign(across)*.6, v, up*h*kz+rough*(up > .4)))
        q = np.stack(rows)[:, ::-1]; far_ = 4; sheet(q[:far_+1], STONE, tone=.3); sheet(q[far_:], IRON, tone=0)
        g, v = np.meshgrid(np.linspace(-1.5, 1.5, 17), np.linspace(5, -DOOR_DEEP, 27)); f = Q(g*w, v, -.7+1.3*fbm(g*3, v*.2, 220)+.9*np.maximum(np.abs(g)-.9, 0)); cut = 11; sheet(f[:cut+1], STONE, tone=.2); sheet(f[cut:], IRON, tone=0)
        e = q[-1]; c = Q(0., -DOOR_DEEP, h*.4); G.add(np.stack([np.repeat(c[None], len(e)-1, 0), e[:-1], e[1:]], 1), IRON, (0, 0, 0))
        for j in range(14): u = R.uniform(-1, 1); u = np.sign(u)*(.62+.33*abs(u)); r = R.uniform(.8, 1.9); ROCKS.put(BARE[R.integers(0, len(BARE))], P(*door_xy(m, u*w, R.uniform(-22, -2)), m[2]-.5), r, .5)
def push(p):                                                                                                                                       # stones that reach into a way are moved aside, or taken out
    moved, hit, among = set(), set(), None
    for turn in range(14):
        hit = touching(*flat(p, among))
        if not hit: break
        for j in hit:
            c = p.t[j].mean((0, 1)); x, y = c[0]+OX, OY-c[1]; A = lambda dx, dy: float(at('allways', x+dx, y+dy)); d = np.array([A(3, 0)-A(-3, 0), A(0, 3)-A(0, -3)], float); d /= np.linalg.norm(d)+1e-6
            if turn >= 9 or np.ptp(p.t[j][..., 2]) < 6: p.t[j][..., 2] -= 900
            else: p.t[j][..., 0] += d[0]*2.6; p.t[j][..., 1] -= d[1]*2.6
        moved |= hit; among = sorted(hit)
    print('CLEAR moved', len(moved), 'removed', sum(t[..., 2].max() < -300 for t in p.t), 'left touching', len(hit)); return hit
def above_deck(f):                                                                                                                                 # how far points stick up into the timber of a deck, a bridge or stairs
    v = f.reshape(-1, 3); x, y = v[:, 0]+OX, OY-v[:, 1]; near_ = [(x+a, y+b) for a, b in ((0, 0), (-2, 0), (2, 0), (0, -2), (0, 2))]; return np.where(np.any([at('under', *q) for q in near_], axis=0) & (v[:, 2] > -300), v[:, 2]-np.min([at('cap', *q) for q in near_], axis=0), -1)
def rail_room(): return [(c*16+8+sx*9.55, y0-2, y1+2, a*16, b*16+16, zt, zb) for c, a, b, zt, zb in STAIRS for sx, y0, y1 in rails(c, a, b, lambda q, a=a, b=b, zt=zt, zb=zb: ramp(q, a*16, zt, b*16+16, zb))]
def at_rail(t, room_):                                                                                                                             # does a stone stick into a hand rail of the stairs
    v = t.reshape(-1, 3); x, y, z = v[:, 0]+OX, OY-v[:, 1], v[:, 2]
    return any(((np.abs(x-rx) < 1.8) & (y > y0) & (y < y1) & (np.abs(z-5.5-zt-(zb-zt)*np.clip((y-ya)/(yb-ya), 0, 1)) < 11.5)).any() for rx, y0, y1, ya, yb, zt, zb in room_)
def faces():                                                                                                                                       # stones in the bare walls between two levels, flush with the wall
    X, Y = np.meshgrid(np.arange(RX0, RX1), np.arange(RY0, RY1)); Z, S_ = at('ground', X, Y).astype(float), at('surface', X, Y).astype(float); deep = widest(S_, 4, np.minimum); gy, gx = np.gradient(soft(S_, 7)); under = widest(at('under', X, Y).astype(bool), 2, np.maximum); q = np.argwhere(at('edge', X, Y).astype(bool) & (widest(S_, 1, np.minimum) < Z-6)); R.shuffle(q); taken = np.zeros((0, 2)); E = Pile(); way = []
    for i, j in q:
        if len(taken) and ((taken-(i, j))**2).sum(1).min() < 17: continue
        taken = np.vstack([taken, (i, j)]); n = np.array((gx[i, j], gy[i, j])); l = np.linalg.norm(n)
        if l < .05: continue
        n /= l; top = Z[i, j]-(5.4 if under[i, j] else 1.7)-(3.4 if any(c*16-6 < X[i, j] < c*16+26 and r*16-6 < Y[i, j] < r*16+26 for c, r, _ in SHELF) else 0)                       # room for the boards of the landings
        while top > deep[i, j]+1:
            r = R.uniform(4, 6.8); out_ = R.uniform(-.9, -.2) if under[i, j] else R.uniform(-.2, .8); x, y = np.array((X[i, j], Y[i, j]))+n*(1.12*r-out_); g = gap(x, y)/1.12-.6
            if g > 2.6 and not any(a < x < c and b < y < d for a, b, c, d in FREE):
                r = min(r, g); f = R.integers(0, 3); E.put(FAM[f][1][R.integers(0, 16)], P(x, y, top+R.normal(0, .4)-r*FAM[f][0]), r, .05); way.append(n)
            top -= R.uniform(5, 7.5)
    for turn in range(9):
        hit = touching(*flat(E)); f, own = flat(E); hit |= set(np.repeat(own, 3)[above_deck(f) > 0].tolist())
        for j in hit: E.t[j][..., 2] -= 900*(turn == 7); E.t[j][..., 0] += way[j][0]; E.t[j][..., 1] -= way[j][1]
    print('FACES', len(E.t), 'taken out', sum(t[..., 2].max() < -300 for t in E.t), 'left touching', len(hit)); kept(E, KEPT_FACES); G.name('rock faces'); rr = rail_room(); off = [at_rail(t, rr) for t in E.t]; print('left out beside hand rails', sum(off)); [G.add(t, k, s) for t, k, s, o in zip(E.t, E.k, E.s, off) if t[..., 2].max() > -300 and not o]
def settle(p):                                                                                                                                     # a stone whose neighbours were lowered or taken out must not hang in the air: it falls until it lies on something
    js = [j for j, t in enumerate(p.t) if len(t) and t[..., 2].max() > -300]; B = {j: np.r_[p.t[j].reshape(-1, 3).min(0), p.t[j].reshape(-1, 3).max(0)] for j in js}; b = np.array([B[j] for j in js]); mid = (b[:, :3]+b[:, 3:])/2; half = (b[:, 3:]-b[:, :3])/2; floor = at('low', mid[:, 0]+OX, OY-mid[:, 1]).astype(float); held = b[:, 2] <= floor+1
    cells = {}; trees = {}
    for i, c in enumerate(np.floor(mid[:, :2]/40).astype(int).tolist()): cells.setdefault(tuple(c), []).append(i)
    def close(i): c = np.floor(mid[i, :2]/40).astype(int); return np.array([k for dx in (-1, 0, 1) for dy in (-1, 0, 1) for k in cells.get((c[0]+dx, c[1]+dy), ()) if k != i], int)
    def tree(i): trees[i] = trees.get(i) or bvh(p.t[js[i]]); return trees[i]
    def spread(q, exact):
        while q:
            i = q.pop(); n = close(i); n = n[~held[n]]; n = n[(np.abs(mid[n]-mid[i]) < (half[n]+half[i])*(1 if exact else .78)).all(1)]
            for k in n.tolist():
                if not exact or tree(i).overlap(tree(k)): held[k] = True; q.append(k)
    spread(np.flatnonzero(held).tolist(), False); near_loose = {k for i in np.flatnonzero(~held).tolist() for k in close(i).tolist() if held[k]}; spread(sorted(near_loose), True); loose = sorted(np.flatnonzero(~held).tolist(), key=lambda i: b[i, 2]); fell, gone = [], 0
    for i in loose:
        j = js[i]; v = p.t[j].reshape(-1, 3); n = [k for k in close(i).tolist() if held[k] and (np.abs(mid[k, :2]-mid[i, :2]) < half[k, :2]+half[i, :2]).all()]; gap_ = [b[i, 2]-floor[i]]
        if n:
            t = bvh(np.concatenate([p.t[js[k]] for k in n])); gap_ += [r[3] for q in np.unique(v.round(2), axis=0) for r in [t.ray_cast(Vector(q)+Vector((0, 0, .01)), Vector((0, 0, -1)))] if r[0] is not None]
        d = max(min(gap_), 0)+.12*half[i, 2]*2; fell.append((round(float(mid[i, 0]+OX)), round(float(OY-mid[i, 1])), round(float(mid[i, 2])), round(float(d)))); p.t[j][..., 2] -= d; b[i, [2, 5]] -= d; mid[i, 2] -= d; held[i] = True; trees.pop(i, None)
        if touching(p.t[j], np.full(len(p.t[j]), j)): p.t[j][..., 2] -= 900; gone += 1; held[i] = False
    print('SETTLE fell', len(fell), 'of them taken out', gone, 'farthest', sorted(fell, key=lambda q: -q[3])[:8])
def rocks():
    setup(); stones(); kept(ROCKS, KEPT); print('stones', len(ROCKS.t)); state = R.bit_generator.state; reseed(800); G.name('rocks'); tunnel(); R.bit_generator.state = state
    for again in range(5):
        left = push(ROCKS); low = set(); tiles = must
        for turn in range(25):
            near = [j for j, t in enumerate(ROCKS.t) if t[..., 2].max() > -300]; got = {q: v for q, v in look(*flat(ROCKS, near), tiles).items() if v}; n = {j for v in got.values() for j in v}
            if not n: break
            low |= n; tiles = sorted(got)
            for j in n: ROCKS.t[j][..., 2] -= 5
        print('REVEAL lowered', len(low), 'still hiding', len(n))
        if not low and not left: break
    f, own = flat(ROCKS); up = above_deck(f); own = np.repeat(own, 3)
    for j in np.unique(own[up > 0]): ROCKS.t[j][..., 2] -= up[own == j].max()+.2
    settle(ROCKS); ROCKS.t = [t if t[..., 2].max() > -300 else t[:0] for t in ROCKS.t]; keep_ = [j for j, t in enumerate(ROCKS.t) if len(t)]; lo, hi = np.array([ROCKS.t[j].reshape(-1, 3).min(0) for j in keep_]), np.array([ROCKS.t[j].reshape(-1, 3).max(0) for j in keep_]); mid = (lo+hi)/2
    G.name('rocks'); [G.add(ROCKS.t[j], ROCKS.k[j], ROCKS.s[j]) for j in keep_]
    if 'MEADOW' not in globals(): snow_on(flat(ROCKS)[0])
def snow_on(rt):                                                                                                                                    # snow lies on every ledge of the finished rocks, as a soft cushion with one round edge
    tree = bvh(rt); down = Vector((0, 0, -1)); G.name('snow on rocks'); RIM = .45
    for g, zone in ((1., (0, SNOW_FINE)), (2., (SNOW_FINE, 999))):
        X, Y = np.meshgrid(np.arange(RX0, RX1+g, g), np.arange(RY0, RY1+g, g)); far = at('far', X, Y); on = (far >= zone[0]-4*g) & (far < zone[1]+4*g) & ((at('inrock', X, Y) > 0) | (widest(at('lip', X, Y), int(4/g), np.maximum))); top = np.full(X.shape, -99.)
        for i, j in np.argwhere(on):
            q = tree.ray_cast(Vector((X[i, j]-OX, OY-Y[i, j], 400)), down)[0]
            if q is not None: top[i, j] = q.z
        n2 = max(1, int(2/g)); full = widest(widest(top, n2, np.maximum), n2, np.minimum); level = ((widest(full, 1, np.maximum)-widest(full, 1, np.minimum)) < 1.5*g) & (full > -50) & ((full > at('ground', X, Y)+3) | (at('inrock', X, Y) > 14)) & ~in_mouth(X, Y, full+2); depth = np.zeros(X.shape); e = level.astype(float)
        for _ in range(int(5/g)): depth += e; e = widest(e, 1, np.minimum)
        some = fbm(X*.035, Y*.035, 95)+.25*(fbm(X*.2, Y*.2, 96)-.5) > .36; lay = (depth > 0) & some & (at('offall', X, Y) > 7); n3 = max(1, int(3/g)); lay &= widest(np.where(lay, full, -1e3), n3, np.maximum)-widest(np.where(lay, full, 1e3), n3, np.minimum) < 4
        base = np.where(lay, full, 0.); known = lay.astype(float); ways_ = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]; look_ = lambda w, a, b: np.pad(w, 1, mode='edge')[1+a:w.shape[0]+1+a, 1+b:w.shape[1]+1+b]
        for _ in range(8):                                                                                                                              # how high the snow lies: the unevenness of the stones under it does not show, but one ledge knows nothing of the next
            sum_, num = 0., 0.
            for a, b in ways_: v, k = look_(base, a, b), look_(known, a, b); k = k*(np.abs(v-base) < 3); sum_, num = sum_+v*k, num+k
            base = np.where(lay, sum_/np.maximum(num, 1), base)
        for _ in range(3): sum_, num = [sum(look_(w, a, b) for a, b in ways_) for w in (base*known, known)]; new = (known == 0) & (num > 0); base = np.where(new, sum_/np.maximum(num, 1), base); known = np.maximum(known, new)
        share = np.clip(soft(lay.astype(float), 3), .002, .998); far_ = np.log(share/(1-share))-math.log(RIM/(1-RIM)); gy, gx = np.gradient(far_); g1 = np.sqrt(np.maximum(gx*gx+gy*gy, .04)); off = far_/g1; above = off >= .5; in_ = soft(np.where(above, np.minimum(off, 8), 0), 2); core = above & (in_*g > 1.9)
        for _ in range(48): core = widest(core, 1, np.maximum) & above
        above = core; near_ = widest(above, 2, np.maximum) & ~above; ii, jj = np.nonzero(near_); py, px = ii.astype(float), jj.astype(float)
        def at_(w): a, b = np.clip(py.astype(int), 0, w.shape[0]-2), np.clip(px.astype(int), 0, w.shape[1]-2); u, v = np.clip(py-a, 0, 1), np.clip(px-b, 0, 1); return (w[a, b]*(1-v)+w[a, b+1]*v)*(1-u)+(w[a+1, b]*(1-v)+w[a+1, b+1]*v)*u
        for _ in range(4): f, ax_, ay_ = at_(far_), at_(gx), at_(gy); n_ = np.maximum(ax_*ax_+ay_*ay_, .04); st = np.clip(-f/n_, -.8/np.sqrt(n_), .8/np.sqrt(n_)); px += ax_*st; py += ay_*st                                                                         # the corners next to the edge are drawn onto it, so that it is one smooth line and not a row of teeth
        dx_, dy_ = px-jj, py-ii; r_ = np.minimum(1, 1.5/np.maximum(np.hypot(dx_, dy_), 1e-6)); MX, MY = np.zeros(X.shape), np.zeros(X.shape); MX[ii, jj], MY[ii, jj] = dx_*r_, dy_*r_; px, py = jj+dx_*r_, ii+dy_*r_; tilt = np.zeros(X.shape); tilt[ii, jj] = at_(base)-base[ii, jj]; tilt = np.where(np.abs(tilt) < 2.5, tilt, 0)      # on a ledge that slopes, a corner that was moved also lies higher or lower
        inside = np.where(above, in_, 0)*g; up = np.sqrt(np.clip(1-(1-np.minimum(inside/3.2, 1))**2, 0, 1)); ice = base-.7+up*(2.+1.8*fbm(X*.08, Y*.08, 97))*np.minimum(1, .45+share*.55)+tilt
        keep = np.maximum.reduce([above[:-1, :-1], above[1:, :-1], above[:-1, 1:], above[1:, 1:]]) & (far >= zone[0]-(3 if g > 1 else 0))[:-1, :-1] & (far < zone[1])[:-1, :-1]
        put = np.stack([X+MX*g-OX, OY-Y-MY*g, ice-(.15 if g > 1 else 0)], 2); r, c = np.nonzero(keep); r, c = [np.stack([w, w+a, w+1, w+b], 1) for w, a, b in ((r, 0, 1), (c, 1, 0))]; four = put[r, c]; on = above[r, c]; own_z = (four[..., 2]*on).sum(1)/on.sum(1); four[..., 2] = np.where(on | (np.abs(four[..., 2]-own_z[:, None]+1.) < 2.4), four[..., 2], np.clip(four[..., 2], own_z[:, None]-4.6, own_z[:, None]-.1))      # an edge hangs down from its own ledge, never up to the next one
        t = np.concatenate([four[:, [0, 1, 2]], four[:, [0, 2, 3]]]); G.add(t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-6], SNOW, (.5, 0, .5))
    if globals().get('WILD'):                                                                                                                      # icicles hang where the top of a rock wall juts out over something much lower
        reseed(77); n = 0; ahead = Vector((0, 1, 0))
        for y in np.arange(RY0, RY1, 5.):
            for x in np.arange(RX0, RX1, 1.35):
                x_, y_ = x+R.uniform(-.6, .6), y+R.uniform(-2, 2)
                if at('far', x_, y_) > SNOW_FINE or at('inrock', x_, y_) == 0 or fbm(np.array(x_*.045), np.array(y_*.05), 240) < .53: continue
                q = tree.ray_cast(Vector((x_-OX, OY-y_, 400)), down)[0]
                if q is None: continue
                for z in (q.z-1.2, q.z-2.6):                                                                                                       # from the front, just under its upper edge
                    f = tree.ray_cast(Vector((x_-OX, OY-y_-14, z)), ahead, 26)[0]
                    if f is None: continue
                    b = tree.ray_cast(Vector((f.x, f.y-.35, f.z+.3)), down)[0]; low_ = float(at('ground', x_, OY-f.y+3)); free = f.z-max(b.z if b is not None else -99, low_)
                    if free < 5 or at('offall', x_, OY-f.y) < 3: continue
                    l = min(free*.6, R.uniform(1.3, 4.2)*(1.8 if R.random() < .2 else 1)); r = .20+.07*l; lathe((f.x, f.y-r*.35, f.z-l), [(.04, 0), (r*.55, l*.45), (r, l*.92), (r*.7, l*1.08), (0, l*1.12)], SNOW, 6, tone=.95); n += 1; break
        print('icicles', n)

# ---- put the parts together, check them, write the world
def rounded(p, n, size, which):                                                                                                                    # snow is soft: its triangles share the directions of their corners, unless they meet at a sharp edge
    N = np.repeat(n, 3, 0); q = np.repeat(which, 3); _, same = np.unique(np.round(p[q]*50).astype(np.int64) @ np.array((1, 1 << 21, 1 << 42)), return_inverse=True); w = np.repeat(size[which], 3); v = np.column_stack([np.bincount(same, N[q][:, i]*w) for i in range(3)]); v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; v = v[same]; N[q] = np.where(((v*N[q]).sum(1) > .35)[:, None], v, N[q]); return N
def join(what):                                                                                                                                    # what: write, or one of the checks (ways, cuts0-2, sight)
    from concurrent.futures import ThreadPoolExecutor
    names, tri, kind, shade, own = [], [], [], [], []
    for p in PARTS:
        q = np.load(f'{out}/part_{p}.npz', allow_pickle=False); m = np.array([(names.index(n) if n in names else (names.append(n), len(names)-1)[1]) for n in q['names'].tolist()]); tri.append(q['tri']); kind.append(q['kind']); shade.append(q['shade']); own.append(m[q['own']].astype(np.int32)); [list.append(lamps, (l[:3], float(l[3]))) for l in q['lamps']]
    tri, kind, shade, own = map(np.concatenate, (tri, kind, shade, own)); setup(); idx = names.index; tight = lambda n: n.startswith(('stairs', 'deck', 'posts', 'street', 'brick', 'bridge')) or n in ('rock faces', 'snow', 'ground', 'snow on rocks'); soft_ = np.isin(own, [idx(n) for n in ('street', 'ground', 'snow', 'rocks', 'rock faces', 'snow on rocks', 'grass') if n in names]); hard = ~soft_ & (kind < 16 if what in ('ways', 'sight') else True); close = np.isin(own, [idx(n) for n in names if tight(n)])
    if what == 'ways':
        hit = touching(tri[hard & ~close], own[hard & ~close]); wide = (LANES, OWN_U, room, FEET); setup(7.9); hit |= touching(tri[hard & close], own[hard & close]); tight_ = (LANES, OWN_U, room, FEET); print('CHECK built things in the walkway:', sorted(names[j] for j in hit) or 'none')
        def use(q): global LANES, OWN_U, room, FEET; LANES, OWN_U, room, FEET = q
        for j in sorted(hit): use(tight_ if tight(names[j]) else wide); t = tri[own == j]; t = t[near_way(t)]; b = touching(t, np.arange(len(t))); c = t[sorted(b)].mean(1); print('   ', names[j], len(b), 'pieces, for example', [(round(float(q[0])+OX), round(OY-float(q[1])), round(float(q[2]))) for q in c[::max(1, len(c)//5)]])
        for n in ('rocks', 'rock faces', 'snow on rocks', 'snow', 'street', 'ground'):
            if n not in names: continue
            use(tight_ if tight(n) else wide); t = tri[own == idx(n)]; b = touching(t, np.arange(len(t))); c = t[sorted(b)].mean(1) if b else []; print('CHECK', n, 'in the walkway:', len(b), [(round(q[0]+OX), round(OY-q[1]), round(q[2])) for q in c[::max(1, len(c)//5)]])
    if what[:4] == 'cuts':                                                                                                                         # cuts0, cuts1 and cuts2 each look at a third of the pairs
        stones = [n for n in ('rocks', 'rock faces') if (own == idx(n)).any()]; things_ = [n for n in names if hard[own == idx(n)].any()]; lo = {n: tri[own == idx(n)].reshape(-1, 3).min(0) for n in things_+stones}; hi = {n: tri[own == idx(n)].reshape(-1, 3).max(0) for n in things_+stones}; bad = {}
        for i, a in enumerate(things_+stones):
            for j, b in enumerate(things_[:i]):
                if (i+j) % 3 != int(what[4]): continue
                l, h_ = np.maximum(lo[a], lo[b])-.05, np.minimum(hi[a], hi[b])+.05
                if (l > h_).any() or 'posts' in (a, b) or 'archway' in a+b or {a, b} in ({'pipes', 'street steps'}, {'terrace', 'gate house'}, *globals().get('MATES', ())): continue                                                    # posts stand in the rock, archways lean on their houses
                q = [t[((t.max(1) > l) & (t.min(1) < h_)).all(1)] for t in (tri[own == idx(a)], tri[own == idx(b)])]
                if len(q[0]) and len(q[1]):
                    m = bvh(q[0]).overlap(bvh(q[1]))
                    if m: c = q[0][[k for k, _ in m]].mean(1); bad[a+' / '+b] = (len(m), *[(round(v[0]+OX), round(OY-v[1]), round(v[2])) for v in (c[0], c[len(c)//2])])
        print('CHECK cutting through each other:', len(bad) or 'none'); [print('   ', k, v) for k, v in bad.items()]
    if what == 'sight':
        keep_ = np.isin(own, [idx(n) for n in ('street', 'ground', 'snow', 'grass') if n in names]) | (kind > 15); seen = {k: v for k, v in look(tri[~keep_], own[~keep_], must).items() if v}; print('SIGHT tiles', len(must), 'fully seen', len(must)-len(seen), '| hidden in the original too:', len(HID)); by_ = {}
        for k, v in seen.items(): by_.setdefault(names[max(set(v), key=v.count)], []).append((k[0], k[1], 'u' if k[2] else 'g', len(v)))
        [print('    behind', n, sorted(v, key=lambda q: -q[3])[:14], len(v)) for n, v in by_.items()]
    if what != 'write': return
    if 'BELOW' in globals(): n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); far = (tri[:, :, 2].max(1) < BELOW) & (own != idx('ground')) & ~((kind == SNOW) & ('MEADOW' in globals())); ok = ~(far & ((ln < .1) | (n@np.array([0, -.743, .669]) < -.3*ln))); tri, kind, shade, own = tri[ok], kind[ok], shade[ok], own[ok]
    if 'FACING' in globals(): n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); c = tri.mean(1); far = (c[:, 1] > OY+20) & ~np.isin(own, [names.index(n_) for n_ in ('ground', 'snow', 'rock wall', 'far mountains') if n_ in names]); thin = np.linalg.norm(n, axis=1)/np.maximum(np.max([np.linalg.norm(tri[:, i]-tri[:, i-1], axis=1) for i in range(3)], 0), 1e-6); ok = ~far | (thin > THIN) & np.any([((np.array(P(*q))-c)*n).sum(1) > 0 for q in FACING], 0); tri, kind, shade, own = tri[ok], kind[ok], shade[ok], own[ok]
    day = globals().get('EVENING', 0); lit = [(p, 0.) for p, _ in lamps[:1]] if day and 'MEADOW' not in globals() else list(lamps)                                               # nobody burns oil by day: the lanterns hang there unlit, with dark glass (the renderer wants at least one lamp)
    if day and 'MEADOW' not in globals(): shade = shade.copy(); shade[kind == GLASS] = (.45, .5, .3)
    n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; flip = (kind == SNOW) & (n[:, 2] < 0); n[flip] *= -1; k = own == idx('ground'); n[k] *= np.where(n[k][:, 2:] < 0, -1, 1)
    rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); rec['n'] = np.column_stack([rounded(rec['p'], n, ln[ok], (kind == SNOW))*127, np.repeat(kind, 3)]).round().astype('i1'); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, np.full(len(tri), 255)]).round().astype('u1'), 3, 0)
    if 'MEADOW' in globals(): own_parts.finish(rec, tri, kind, shade, own, names)
    EVE = globals().get('EVENING', 0); MOON, MOONPOWER, SKYPOWER = (unit(SUNLIGHT[:3]), *SUNLIGHT[3:]) if 'SUNLIGHT' in globals() else (unit((-.74, -.42, .46)), .27, .20) if EVE else (unit(globals().get('MOONLIGHT', (-.46, -.64, .62))), .098, .072); assert len(lamps) <= 24
    with open(out+'/town.world', 'wb') as f:
        f.write(b'F6W2'+struct.pack('<4i', len(rec), len(lit), 1024, 1024)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, globals().get('ICY', 0), EVE, 0)); [f.write(struct.pack('<4f', *p, w)) for p, w in lit]; f.write(struct.pack('<8f', 0, 0, 900, 0, 0, 0, globals().get('MIST', 0), .01)+struct.pack('<5f', *MOON, MOONPOWER, SKYPOWER)); f.write(rec.tobytes())
    assert all((x, y, bool(u)) in SET for _, x, y, _, u in CAST), [q for q in CAST if (q[1], q[2], bool(q[4])) not in SET]; json.dump([(n, x, y, fl, round(float(lane(x, y, u)[1](y*16+8)), 2)) for n, x, y, fl, u in CAST], open(out+'/cast.json', 'w'))
    print('EXPORT triangles', len(tri), 'lamps', sum(w != 0 for _, w in lit), 'of', len(lamps), 'lit, MB', round(len(rec)*20/1e6, 1), {k: int((own == i).sum()) for i, k in enumerate(names)})

WESTERN = lambda q: q['x1'] < 600; order = ['gate', 'west', 'east', 'things', 'ground', 'rocks', 'faces']
if PLACE != 'town': import importlib; own_parts = importlib.import_module(globals().get('BUILT_BY', PLACE)+'_parts'); own_parts.know(globals()); gate, things = own_parts.gate, own_parts.things
if part in ('write', 'ways', 'cuts0', 'cuts1', 'cuts2', 'sight'): join(part)
else:
    if part != 'gate': reseed(100+order.index(part))
    if part in ('west', 'east'): [house(q) for q in HOUSES+GONE if WESTERN(q) == (part == 'west')]; [arch(*a) for a in ARCHES if part == 'east']
    elif part == 'rocks' and os.environ.get('SNOW_AGAIN'):                                                                                          # SNOW_AGAIN=<an older part_rocks.npz>: the same rocks, only the snow on them is laid anew
        q = np.load(os.environ['SNOW_AGAIN'], allow_pickle=False); m = q['names'].tolist(); [(G.name(n), G.t.append(q['tri'][w]), G.k.append(q['kind'][w]), G.s.append(q['shade'][w]), G.g.append(np.full(w.sum(), G.now))) for i, n in enumerate(m) if n != 'snow on rocks' for w in (q['own'] == i,) if w.any()]; snow_on(q['tri'][q['own'] == m.index('rocks')])
    else: {'gate': gate, 'things': things, 'ground': ground, 'rocks': rocks, 'faces': lambda: (setup(7.9), faces())}[part]()
    if ROCKS_SMALL.t: G.name('coal'); [G.add(t, k, s) for t, k, s in zip(ROCKS_SMALL.t, ROCKS_SMALL.k, ROCKS_SMALL.s)]
    t, k, s, o = G.all(); q = ~np.isin(o, [G.names.index(h['name']) for h in GONE if h['name'] in G.names]); t, k, s, o = t[q], k[q], s[q], o[q]; np.savez(f'{out}/part_{part}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lamps=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART', part, len(t), 'triangles', len(lamps), 'lamps')
