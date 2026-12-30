"""Builds the place a fight happens in, seen from low down.  blender -b --factory-startup --python battle_scene.py -- <work folder> <18, 10 or 09>   See battle_build.sh
18 = the crystal cave under Narshe, 10 = the mine with its rails, 09 = Narshe's street.  x to the right, b away from us (0 = where the fighters stand), z up.  15 units are one metre, a fighter is 24 high."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mine_kit
from mine_kit import *
WHICH = sys.argv[sys.argv.index('--')+2]; CRYSTAL = 16; PITCH, FOV, TALL = 18, 30, 256; MINE = WHICH == '10'
DIST = TALL/2/math.tan(math.radians(FOV/2)); EYE = np.array((0, -DIST*math.cos(math.radians(PITCH)), DIST*math.sin(math.radians(PITCH)))); AX = np.array((0, math.cos(math.radians(PITCH)), -math.sin(math.radians(PITCH)))); OPEN = []
W = lambda x, b, z=0.: np.array((x, b, z), float); deep = lambda x, b, z: (np.asarray(b, float)-EYE[1])*AX[1]+(np.asarray(z, float)-EYE[2])*AX[2]

# ---- the floor: the same broken cobbles as in the mine, here and there a bigger slab among them
BED = lambda x, b: 0.                                                                                                 # how much higher the ground is there (the gravel under the rails)
def floor(shade):
    G.name('floor'); FLAT = [slab(q) for q in (.35, .45, .6) for _ in range(14)]; WIDE = [slab(q) for q in (.16, .20, .24) for _ in range(8)]; PLAIN = [slab(q, False) for q in (.35, .45, .6) for _ in range(10)];      # far away nobody sees worn edges
    p = Pile(); seen = lambda x, b, m=1.16: np.abs(x) < deep(x, b, 0)*TALL/DIST*m+8; big = np.zeros((0, 3))
    for _ in range(5200):                                                                                             # big slabs lie in groups, never on top of each other
        x, b = R.uniform(-480, 480), R.uniform(-236, 330); r = R.uniform(5.5, 9)*R.choice((1, 1, 1.45))
        if not seen(x, b) or fbm(np.array(x*.017+4), np.array(b*.024), 12) < .50 or BED(x, b) > .1 or (len(big) and (np.hypot(big[:, 0]-x, big[:, 1]-b) < (big[:, 2]+r)*.93).any()): continue
        big = np.vstack([big, (x, b, r)]); p.put(WIDE[R.integers(0, len(WIDE))], W(x, b, BED(x, b)+R.uniform(-.1, .35)-r*.19), r, .035, COBBLE)
    for step, b0, b1 in ((4.7, -240, 250), (6.4, 250, 470)):
        gx, gy = np.meshgrid(np.arange(-560, 560, step), np.arange(b0, b1, step*.88)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*step/2; x, y = (gx+R.uniform(-.3, .3, gx.shape)*step).ravel(), (gy+R.uniform(-.3, .3, gy.shape)*step).ravel(); k = seen(x, y); x, y = x[k], y[k]
        d = np.full(len(x), 99.)
        for a, b, r in big: d = np.minimum(d, np.hypot(x-a, y-b)-r*.90)
        for a, b, e in zip(x, y, d):
            r = min(R.uniform(.57, .81)*step, max(e, 0)+1.1)
            if e > -.6 and r > 1.2: p.put((FLAT if b < 90 else PLAIN)[R.integers(0, 30)], W(a, b, BED(a, b)+2.4*(1-min(1, BED(a, b)))*(float(fbm(np.array(a*.035), np.array(b*.035), 77))-.5)+R.uniform(-.40, .26)-r*.42), r, .06, COBBLE)
    for t, k, s in zip(p.t, p.k, p.s): c = t.mean((0, 1)); s = s.copy(); s[:, 0] = R.random(); G.add(t, k, s); OPEN.append((len(G.t)-1, np.full(len(t), float(shade(c[0], c[1])))))
    x, b = np.meshgrid(np.arange(-600, 601, 12.), np.arange(-260, 480, 12.)); sheet(np.stack([x, b, np.vectorize(BED)(x, b)*.7-1.5], 2), COBBLE, tone=.05); OPEN.append((len(G.t)-1, np.full(len(G.t[-1]), .5))); print('floor stones', len(p.t), 'big', len(big))

# ---- rock
FAMS = [(t, [stone(t, False) for _ in range(14)]) for t in (1.1, 1.5, 2.1)]; ROCK = Pile()
def rock(x, b, top, r, k=None, tilt=.12): f, fam = FAMS[R.integers(0, 3) if k is None else k]; ROCK.put(fam[R.integers(0, len(fam))], W(x, b, top-r*f), r, tilt)
def rubble(x, b, n, spread_, big=3.2):
    for _ in range(n): a, d = R.uniform(0, 6.3), abs(R.normal(0, spread_)); s = R.uniform(.8, big)*(1.1-.5*min(d/spread_/2, 1)); ROCK.put(BARE[R.integers(0, len(BARE))], W(x+math.cos(a)*d, b+math.sin(a)*d*.7, -.4), s, .5)

# ---- crystals: six-sided, pointed, broken off unevenly
def gem():                                                                                                           # three pieces of a column, dark at the root, and a point that is never quite in the middle
    n = R.integers(5, 7); a = np.sort(np.arange(n)*2*math.pi/n+R.uniform(-.22, .22, n)); r = R.uniform(.80, 1.14, n); ring = lambda k, z: np.column_stack([np.cos(a)*r*k, np.sin(a)*r*k, np.full(n, z)]); cut = R.uniform(-.09, .09, 2); rings = [ring(.86, 0), ring(.95, .38), ring(1, .74)]; top = ring(.98, 1); top[:, 2] += top[:, 0]*cut[0]+top[:, 1]*cut[1]; rings.append(top)
    tip = np.array((R.uniform(-.5, .5), R.uniform(-.5, .5), 1+R.uniform(.16, .34))); T, S = [], []; j = np.roll(np.arange(n), -1); face = R.random(n)
    for q, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for i in range(n): T += [(lo[i], lo[j[i]], hi[j[i]]), (lo[i], hi[j[i]], hi[i])]; S += [(q/3., 0, face[i])]*2
    for i in range(n): T.append((top[i], top[j[i]], tip)); S.append((1.15, 0, R.random()))
    return np.array(T, float), np.array(S, float)
GEMS = [gem() for _ in range(40)]; GT, GS = [], []
def crystal(p, d, r, long, tone, hue): t, s = GEMS[R.integers(0, len(GEMS))]; z = unit(d); x = unit(np.cross(z, (R.normal(), R.normal(), R.normal()))); y = np.cross(z, x); q = t*(r, r, long); GT.append(q[..., :1]*x+q[..., 1:2]*y+q[..., 2:]*z+np.asarray(p, float)); s = s.copy(); s[:, 0] = np.clip(tone*.62+s[:, 0]*.36, 0, 1); s[:, 1] = hue; GS.append(s)
ON = []
def skin_of(p, n):                                                                                                  # the place on the rock that a line from outside, against n, meets first
    q = ON[0].ray_cast(Vector(np.asarray(p)+unit(n)*26), Vector(-unit(n)), 44); return (None, None) if q[0] is None else (np.array(q[0]), unit(np.array(q[1])*(1 if np.dot(q[1], n) > 0 else -1)+unit(n)*.9))
def cluster(p, n, size, count, wild=.55):                                                                            # a bunch of crystals of one colour that grow out of the rock along n: a big one and smaller ones that lean away from it
    side = unit(np.cross(n, (.3, .2, 1))); up = np.cross(n, side); hue = R.random(); tone = R.uniform(0, .5)
    for i in range(count):
        a, o = R.uniform(0, 6.3), size*(0 if i == 0 else R.uniform(.45, 1.15)); s = size*(1 if i == 0 else R.uniform(.38, .80)); d = unit(n)+(side*math.cos(a)+up*math.sin(a))*(R.uniform(0, .22) if i == 0 else R.uniform(.20, wild+.25)); crystal(np.asarray(p)+(side*math.cos(a)+up*math.sin(a))*o-unit(d)*s*.9, d, s*R.uniform(.40, .58), s*R.uniform(2.0, 2.9), np.clip(tone+R.random()*.5, 0, 1), hue)
def pillar(x, b, r, seed, gems=1., top=128, lit=-.5, size=3.6, stones=True):                                                       # a column of rock, thicker at the foot, overgrown with crystals on the side that faces us
    out = lambda a, z: r*(1+.34*math.exp(-max(z, 0)/11)+.05*math.sin(3*a+seed)+.07*(float(fbm(np.array(a*1.3+seed), np.array(z*.03), int(seed)+3))-.5)); z = 0 if stones else 999
    while z < top:
        h = R.uniform(9, 13); n = max(7, int(2*math.pi*r/(h*1.05)))
        for i in range(n): a = 2*math.pi*(i+R.uniform(-.3, .3)+z)/n; s = R.uniform(.62, 1.35)*h; o = out(a, z)-s*.72+R.normal(0, 1.7); rock(x+math.cos(a)*o, b+math.sin(a)*o, z+h+R.uniform(-1, 5), s, tilt=.13)
        z += h*.80
    if not stones:
        for i in range(int(gems*r*top/7.5)):                                                                          # thick in some places, bare rock in others
            a = -math.pi/2+R.uniform(-1.6, 1.6); z = R.uniform(.5, top); thick = float(fbm(np.array(a*r*.05+seed*7), np.array(z*.05), int(seed)+50))+.20*math.exp(-((a+math.pi/2-lit)/.75)**2)-.56
            if thick < 0: continue
            o = out(a, z); p, n = skin_of(W(x+math.cos(a)*o, b+math.sin(a)*o, z), (math.cos(a), math.sin(a), .05))
            if p is not None: cluster(p, n, size*(R.uniform(.60, 1.0) if thick < .07 or R.random() < .5 else R.uniform(1.1, 1.8)), R.integers(4, 8), .5)
        for i in range(int(gems*r*.16)): a = -math.pi/2+R.normal(lit, .6); o = r*R.uniform(1.34, 1.5); cluster(W(x+math.cos(a)*o, b+math.sin(a)*o, .4), (math.cos(a)*.5, math.sin(a)*.5, 1), size*R.uniform(.55, 1.1), R.integers(3, 6), .5)
        return
    for i in range(int(r*.42)): a = -math.pi/2+R.uniform(-1.5, 1.5); o = r*R.uniform(1.30, 1.55); rubble(x+math.cos(a)*o, b+math.sin(a)*o, 3, 6, 4.4)
def grow(): t = np.concatenate(ROCK.t); ON[:] = [BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t)*3).reshape(-1, 3).tolist())]
def wall(line, x0, x1, top=112, step=12.5, r=(9, 17)):                                                                # the far side of the cave; line(x) = how far away it is there
    for x in np.arange(x0, x1, step):
        for z in np.arange(8, top, 10.5):
            q = R.uniform(*r); rock(x+R.uniform(-5, 5), line(x)+R.uniform(-5, 5)+q*.4+max(0, z-60)*-.10, z+R.uniform(0, 7), q, tilt=.22)
def hanging(x, b, tip, r):                                                                                            # rock that hangs from the roof
    z = tip; n = 0
    while z < 135: k = r*min(1, .25+(z-tip)/34)*R.uniform(.85, 1.15); rock(x+R.uniform(-1.5, 1.5), b+R.uniform(-1.5, 1.5), z+k*2.1, k, 2, .16); z += k*1.15; n += 1

# ---- the places
def near(points):                                                                                                      # less light from all around right at the foot of the rock
    def f(x, b): return np.prod([.34+.66*smooth((np.hypot(x-px, b-pb)-pr*1.12)/(pr*.55+9)) for px, pb, pr in points], axis=0)
    return f
def cave():
    PIL = [(-146, 172, 58, 1.), (172, 178, 60, 2.), (-322, 176, 62, 3.), (30, 336, 27, 4.), (118, 372, 30, 5.), (352, 300, 40, 6.), (-232, 352, 34, 7.)]
    def columns(stones): [pillar(x, b, r, s, gems=1. if r > 50 else .7, lit=-.42 if x < 100 else -.25, size=3.5 if r > 50 else 3.3, top=128 if r > 50 else 110, stones=stones) for x, b, r, s in PIL]
    columns(True); grow(); columns(False)
    wall(lambda x: 418+26*math.sin(x*.017+1)+22*math.sin(x*.041)+46*math.exp(-((x-66)/52)**2)+50*math.exp(-((x+92)/46)**2)+40*math.exp(-((x-250)/44)**2), -600, 600)
    for x, b, t, r in ((-52, 262, 62, 10), (-34, 278, 70, 8), (76, 300, 58, 11), (96, 286, 68, 8), (262, 262, 60, 11), (-214, 268, 60, 10), (10, 372, 52, 12), (196, 338, 50, 12), (-120, 344, 48, 11)): hanging(x, b, t, r)
    for x, b, n, s in ((-60, 236, 26, 12), (72, 262, 22, 10), (246, 214, 22, 10), (-236, 226, 20, 9), (150, 330, 24, 12), (-10, 330, 18, 10)): rubble(x, b, n, s, 4.8)
    for x, b, n in ((-50, 230, 3), (66, 268, 2), (-226, 236, 2), (258, 224, 3), (-14, 318, 2)):
        for _ in range(n): cluster(W(x+R.normal(0, 7), b+R.normal(0, 5), .3), (0, -.2, 1), R.uniform(2, 3.4), R.integers(4, 8), .45)
    floor(near([(x, b, r) for x, b, r, _ in PIL]))
    cold = [(W(-176, 80, 26), 2.7e4), (W(134, 86, 24), 2.2e4), (W(-300, 84, 24), 1.4e4), (W(22, 290, 20), 1.2e4), (W(326, 240, 26), 1.1e4), (W(-34, 196, 152), 4.2e5)]
    return [], cold, dict(keys=1, shaft=(W(-104, 238, 300), 2.4e5, W(6, 26, 0), 42), around=.36, lens=(170, 520, 200, 430), haze=(.0040, .0066, .0125), dark=52)

def windlass(x, b):                                                                                                   # a drum of rope on two trestles, with a crank
    for s in (-1, 1):
        for q in (-1, 1): beam(W(x+s*9, b+q*5.5, 0), W(x+s*9, b, 14), 1.7, 1.9, tone=.5)
        beam(W(x+s*9, b-4, 4.5), W(x+s*9, b+4, 4.5), 1.3, 1.5, tone=.4)
    lathe(W(x-10.5, b, 13.4), [(0, 0), (1, 0), (1, 3), (3.1, 3), (3.1, 18), (1, 18), (1, 21), (0, 21)], WOOD, 14, (1, 0, 0), .5); [lathe(W(x-6.6+k*1.55, b, 13.4), [(3.1, 0), (3.9, .4), (3.9, 1.0), (3.1, 1.4)], PLASTER, 14, (1, 0, 0), .45) for k in range(9)]
    beam(W(x+11, b, 13.4), W(x+11, b-3, 9), 1, 1, IRON); beam(W(x+11, b-3, 9), W(x+15, b-3, 9), .9, .9, IRON)
def rail_mine():
    global BED
    way = lambda x: 250+5*math.sin(x*.011); BED = lambda x, b: 5.2*(1-float(smooth(np.array((abs(b-way(x))-8)/6.)))); mine_kit.here = lambda x, y: BED(x, -y)
    PIL = [(-138, 172, 54, 1.), (178, 178, 60, 2.), (-316, 182, 60, 3.), (62, 356, 34, 4.), (372, 318, 42, 6.)]
    def columns(stones): [pillar(x, b, r, s, gems=.55 if r > 50 else .4, lit=-.35, size=2.7, top=128 if r > 50 else 110, stones=stones) for x, b, r, s in PIL]
    columns(True); wall(lambda x: 424+22*math.sin(x*.019)+16*math.sin(x*.047)+44*math.exp(-((x+34)/40)**2)+40*math.exp(-((x-268)/38)**2)+30*math.exp(-((x+238)/40)**2), -600, 600)
    for x, b, t, r in ((-44, 300, 66, 9), (120, 296, 60, 11), (252, 300, 66, 9), (-206, 330, 66, 9)): hanging(x, b, t, r)
    for x, b, n, s in ((120, 286, 24, 12), (250, 224, 20, 10), (-228, 226, 20, 9), (-68, 252, 14, 8), (0, 392, 20, 14)): rubble(x, b, n, s, 4.8)
    grow(); columns(False)
    G.name('rails'); track([(x, -way(x)) for x in range(-520, 521, 40)]); G.name('tub'); tub(26, -way(26))
    G.name('floor'); GRIT = [slab(q, False) for q in (.55, .7, .85) for _ in range(8)]; p = Pile()                     # broken stone between and beside the sleepers
    for _ in range(9000):
        x = R.uniform(-330, 330); b = way(x)+R.normal(0, 7.5); r = R.uniform(.7, 1.7)
        if BED(x, b) > .4: p.put(GRIT[R.integers(0, 24)], W(x, b, BED(x, b)-r*.55+R.uniform(-.1, .35)), r, .5, COBBLE)
    for t, k, s in zip(p.t, p.k, p.s): s = s.copy(); s[:, 0] = R.uniform(0, .55); G.add(t, k, s); OPEN.append((len(G.t)-1, np.full(len(t), .85)))
   
    G.name('timber'); timber_set(-228, -318, 40, 42); timber_set(-232, -392, 38, 40); timber_set(268, -368, 46, 44); timber_set(-34, -420, 44, 42)
    G.name('lanterns'); hang(W(-70, 116, 47), 6.2e4, 4.6); beam(W(-94, 126, 55), W(-68, 115.5, 55.6), 1.9, 2.1, tone=.5); beam(W(-94, 126, 46), W(-78, 119, 54.6), 1.4, 1.5, tone=.35); hang(W(-228, 312, 32), 4.6e4, 6); hang(W(262, 352, 34), 5.6e4, 6); hang(W(-34, 402, 32), 5.2e4, 6)
    G.name('tools'); windlass(116, 316); barrel(-88, -112, False); barrel(-101, -110, False); crate(246, -196, 12, 10, 9, .2); crate(259, -199, 8, 8, 7, -.4); rope_coil(246, -195.6, 9.1); crate(-52, -318, 13, 9, 9, -.2); crate(-38, -322, 9, 8, 7, .3)
    pickaxe(W(-76, 98, .8), W(-88, 107, 14)); shovel(W(-66, 104, 1), W(-72, 114, 17)); pickaxe(W(240, 176, .8), W(247, 187, 15)); coal_heap(210, -240, 9, 70); bucket(-60, -98)
    floor(near([(x, b, r) for x, b, r, _ in PIL]))
    cold = [(W(156, 88, 26), 1.5e4), (W(-34, 196, 152), 3.4e5)]
    return [], cold, dict(keys=1, shaft=(W(-104, 238, 300), 1.5e5, W(6, 26, 0), 42), around=.34, lens=(190, 560, 230, 430), haze=(.0050, .0050, .0085), dark=52)

def write(warm, cold, keys, shaft, around, lens, haze, dark, sky=(0, 0, 1, 0, 0)):                                           # sky: where the moon stands, how bright it is, how bright the sky is
    t, k, s, o = G.all(); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ln = np.linalg.norm(n, axis=1); c = t.mean(1); w = c-EYE; d = w@AX; foot = .45+.55*smooth(c[:, 2]/14); at0 = np.r_[0, np.cumsum([len(q) for q in G.t])]; low = o == G.names.index('floor')
    for i, f in OPEN: foot[at0[i]:at0[i+1]] = f
    snowy = (k == SNOW) & (n[:, 2] < 0) & (o != 0); n[snowy] *= -1; foot[k == GLASS] = 1; foot[np.isin(k, (WOOD, IRON, STEEL, PLASTER))] = .75+.25*smooth(c[np.isin(k, (WOOD, IRON, STEEL, PLASTER)), 2]/8)
    ok = (ln > 1e-6) & (((n*w).sum(1) < 0) | low & (n[:, 2] < 0) | (k == GLASS)) & (t[..., 2].max(1) > -20) & ((np.abs(c[:, 0]) < d*1.18*TALL/DIST+60) | (d < 0)); t, k, s, o, n, foot = t[ok], k[ok], s[ok], o[ok], n[ok]/ln[ok][:, None], foot[ok]; n[(o == G.names.index('floor')) & (n[:, 2] < -.5)] *= -1; n = np.where(((k == PLASTER) | (k == WOOD))[:, None] & ((n*w[ok]).sum(1) > 0)[:, None], -n, n)
    if sky[4] > 0: foot[:] = 1                                                                                        # under the open sky the light from all around finds the dark corners by itself
    rec = np.empty(len(t)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = t.reshape(-1, 3); N = np.repeat(n, 3, 0)
    if (k == SNOW).any():                                                                                             # snow is soft: its triangles share their corners' directions
        q = np.repeat(k == SNOW, 3); _, same = np.unique(np.round(rec['p'][q]*50).astype(np.int64) @ np.array((1, 1 << 21, 1 << 42)), return_inverse=True); size = np.repeat(ln[ok][k == SNOW], 3); v = np.column_stack([np.bincount(same, N[q][:, i]*size) for i in range(3)]); v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; v = v[same]; N[q] = np.where(((v*N[q]).sum(1) > .35)[:, None], v, N[q])
    rec['n'] = np.column_stack([N*127, np.repeat(k, 3)]).round().astype('i1'); rec['s'] = np.repeat(np.column_stack([np.clip(s, 0, 1)*255, foot*255]).round().astype('u1'), 3, 0)
    lights = warm+cold; assert 0 < len(lights) <= 24; a, power, foot, wide = shaft
    with open(out+'/battle.world', 'wb') as f:
        f.write(b'F6W4'+struct.pack('<4i', len(rec), len(lights), 512, 256)+struct.pack('<8f', 0, 0, PITCH, FOV, TALL, 0, 0, 0)); [f.write(struct.pack('<4f', *p, q)) for p, q in lights]; f.write(struct.pack('<8f', *a, power, *foot, math.radians(wide))); f.write(struct.pack('<5f', *sky)); f.write(struct.pack('<11f', 1+keys, len(warm), around, *lens, *haze, dark)); f.write(rec.tobytes())
    print('EXPORT triangles', len(t), 'lamps', len(lights), 'MB', round(len(rec)*20/1e6, 1), {q: int((o == i).sum()) for i, q in enumerate(G.names)})

reseed(18); G.name('floor')
if WHICH == '09': from battle_street import street
place = {'18': cave, '10': rail_mine, '09': lambda: street()}[WHICH](); G.name('rock')
[G.add(t, k, s) for t, k, s in zip(ROCK.t, ROCK.k, ROCK.s)]; G.name('crystals'); GT and G.add(np.concatenate(GT), CRYSTAL, np.concatenate(GS)); G.name('coal'); [G.add(t, k, s) for t, k, s in zip(COAL.t+BIG.t, COAL.k+BIG.k, COAL.s+BIG.s)]; write(place[0]+list(lamps), place[1], **place[2])
