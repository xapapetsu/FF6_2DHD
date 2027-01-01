"""The dunes around Figaro Castle as a place to fight in (the game's battle picture 3).  Used by battle_scene.py.  x to the right, b away from us, z up.
The camera looks flatter than in the other places, so that the blue sky of the original stands over the crests.  The sun stands low on the left and a little behind the dunes: what faces left is bright, what faces right lies in the shade.
Colours, ripples, sky and far mountains are the renderer's, see DRY == 2 in world.hlsl."""
from mine_kit import *
W = lambda x, b, z=0.: np.array((x, b, z), float); SAND, SANDSTONE, BONE, STRAW = SNOW, COBBLE, PLASTER, 14          # the numbers that the desert shaders know
PITCH, FOV, TALL = 8.5, 30, 256; EYE_B = -TALL/2/math.tan(math.radians(FOV/2))*math.cos(math.radians(PITCH))
SUN, REACH = (-.80, .30, .47), 900                                                                                   # where the sun stands, and how far around the middle it throws shadows

# ---- dunes: a crest that winds away from us and is highest at one place.  The wind side is long and hollow, the lee side short, straight and steep
#         x, b and height of the top, how far the crest runs towards us and away from us, how far it drifts to the right on its way towards us, how it winds
TOPS = [(-226, 660, 104, 420, 420, 120, .4), (-60, 860, 86, 400, 360, 90, 2.1), (120, 640, 98, 400, 420, 150, 1.2), (345, 700, 112, 420, 420, 90, 3.3), (-470, 560, 96, 380, 380, 90, 5.), (560, 520, 90, 360, 360, 80, .9),
        (-330, 1180, 116, 420, 460, 90, 1.9), (20, 1260, 112, 430, 460, 120, 4.1), (262, 1150, 96, 380, 420, 90, 2.8), (560, 1260, 128, 460, 460, 100, .2), (-640, 1290, 126, 460, 460, 90, 3.9)]
def far_tops():
    r = np.random.default_rng(3)
    for k in range(64): b = 1650+3900*(k/64)**1.25+r.uniform(-60, 60); yield (r.uniform(-.78, .78)*(b+480), b, r.uniform(50, 104)*(1+b/9000), r.uniform(380, 620), r.uniform(380, 620), r.uniform(40, 190), r.uniform(0, 6.3))
def dune(x, b, px, pb, top, near, far, drift, turn):
    t = pb-b; s = np.where(t > 0, t/near, -t/far); on = s < 1; s = np.clip(s, 0, 1); high = top*(.55*np.cos(s*math.pi/2)**np.where(t > 0, 1.7, 1.25)+.45*(1-s)**1.5); k = t/near
    u = x-(px+drift*k*(1+.35*np.abs(k))+30*(np.sin(t/74+turn)-math.sin(turn)*np.exp(-(t/60)**2))+9*np.sin(t/31+turn*2)); u = np.sign(u)*(np.sqrt(u*u+6)-2.45); wind, lee = high/.24+40, high/.58+2
    return np.where(on, np.where(u < 0, high*(.35*np.clip(1+u/wind, 0, 1)**3.2+.65*smooth(np.clip(1+u/wind, 0, 1))), high*np.clip(1-u/lee, 0, 1)**1.08), 0)
def land(x, b):
    x, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(b, float)); out_ = smooth((np.hypot(x*.9, b-40)-170)/260); z = .9*(fbm(x*.011+3, b*.011, 41)-.5)+out_*(9*(fbm(x*.006+1, b*.006, 42)-.45)+2.2*(fbm(x*.021, b*.014, 43)-.5)); s = np.zeros(x.shape)
    for q in TOPS+list(far_tops()):
        k = (np.abs(b-q[1]) < max(q[3], q[4])) & (np.abs(x-q[0]) < q[2]*6+300)
        if k.any(): s[k] += dune(x[k], b[k], *q)**4                                                                   # where two meet the higher one wins, without a hard edge
    z = z+s**.25; side = smooth((np.abs(x+6)-205-50*fbm(b*.010, x*0, 44))/190)*smooth((430-b)/240); z = z+side*(7+24*fbm(x*.010, b*.011, 45))                                   # the ground rises on both sides of the fight
    for px, pb, r in HOLLOWS: q = np.hypot(x-px, (b-pb)*1.2)/r; z = z-1.5*np.exp(-q*q*1.5)+.7*np.exp(-((q-1.25)/.32)**2)
    for px, pb, r in LYING: q = np.hypot(x-px-r*1.5, (b-pb)*1.35); d = np.hypot(x-px, b-pb); z = z+r*.30*np.exp(-(q/(r*1.25))**2)-r*.16*np.exp(-((x-px+r*1.25)**2+(b-pb)**2)/(r*.55)**2)+r*.10*np.exp(-((d-r)/(r*.4))**2)      # a tail of sand in the lee of whatever lies there, a hollow on its wind side
    return z
HOLLOWS = [(-120, -60, 15), (36, 96, 12), (150, 150, 17), (-30, 210, 14), (-196, 120, 13)]
ROCKS = [(-232, 118, 17, .9), (-258, 96, 11, .7), (-212, 100, 6.5, .6), (238, 62, 14, .8), (262, 84, 20, 1.), (222, 84, 6, .6), (-300, -6, 14, .9), (318, -40, 13, .8), (196, 262, 11, .8), (212, 274, 6.5, .6), (-22, 322, 8, .7), (-116, 372, 9, .7)]
LYING = [(x, b, r) for x, b, r, _ in ROCKS if r > 6]+[(-204, 190, 9)]

def sand():                                                                                                          # as fine everywhere as the picture needs it: rows and columns spread out with the distance
    G.name('floor'); rows = [150.]
    while rows[-1] < 6400: d = rows[-1]; rows.append(d+(min(max(d*d/170000*3, 1.), d*.0034) if d < 1900 else d*.0052))
    rows = np.array(rows); cuts = [(0, 760, 560), (760, 1900, 1040), (1900, 9e9, 620)]
    for lo, hi, n in cuts:
        r = rows[max(np.searchsorted(rows, lo)-1, 0):np.searchsorted(rows, hi)+1]; u, d = np.meshgrid(np.linspace(-.66, .66, n), r); b = d+EYE_B; x = u*(d+45); sheet(np.stack([x, b, land(x, b)], 2), SAND, None, .5)
def rocks():                                                                                                         # weathered sandstone, half buried
    fam = {k: [stone(k, False) for _ in range(6)] for k in (.6, .8, 1.)}; low = [stone(t, False) for t in (.45, .6) for _ in range(6)]; at = lambda x, b: float(land(x, b))
    for x, b, r, k in ROCKS: q = fam[min(fam, key=lambda v: abs(v-k))]; BIG.put(q[R.integers(0, 6)], W(x, b, at(x, b)-r*.30*k), r, .22, SANDSTONE)
    for _ in range(64):
        x, b, r, _k = ROCKS[R.integers(0, len(ROCKS))]; a = R.uniform(0, 6.3); d = r*R.uniform(1.1, 2.8); s = R.uniform(.7, 2.3); x, b = x+math.cos(a)*d, b+math.sin(a)*d*.8; BIG.put(low[R.integers(0, 12)], W(x, b, at(x, b)-s*.15), s, .35, SANDSTONE)
def grass():                                                                                                         # tufts of hard dry grass, bent by the wind
    T, S = [], []; spots = [(x+R.normal(0, r*.9), b+R.normal(0, r*.7)-r*.3) for x, b, r, _ in ROCKS for _ in range(4)]+[(R.choice((-1, 1))*R.uniform(165, 330), R.uniform(-90, 330)) for _ in range(34)]+[(R.uniform(-170, 190), R.uniform(215, 400)) for _ in range(16)]
    for x, b in spots:
        z = float(land(x, b))-.3; big = R.uniform(.65, 1.2)
        for _ in range(R.integers(16, 34)):
            a, l = R.uniform(0, 6.3), R.uniform(4, 10.5)*big; lean = R.uniform(.10, .60); p = W(x+R.normal(0, 1.5)*big, b+R.normal(0, 1.3)*big, z); d = np.array((math.cos(a)*lean+.22, math.sin(a)*lean, 1.)); w = unit(np.array((-math.sin(a), math.cos(a)*.6, 0))+(.5, 0, 0))*R.uniform(.16, .30); q = [p]; tone = R.uniform(.1, .9)
            for i in range(1, 5): q.append(q[-1]+unit(d)*l/4); d = d+np.array((math.cos(a)*lean*.5+.16, math.sin(a)*lean*.5, -.26))
            for i in range(4):
                e, f = w*(1-i*.24), w*(1-(i+1)*.24)
                for t in ([(q[i]-e, q[i]+e, q[i+1]+f), (q[i]-e, q[i+1]+f, q[i+1]-f)]): T += [t, t[::-1]]; S += [(tone, i/4, .5)]*2
    G.name('grass'); G.add(np.array(T), STRAW, np.array(S))
def bones(x, b, size=1.):                                                                                            # a large beast has lain here for many years: its ribs stand out of the sand like claws, in front of them the skull
    G.name('bones'); ax = unit((.66, .75, 0)); sd = np.array((-ax[1], ax[0], 0)); on = lambda q: np.array((q[0], q[1], float(land(q[0], q[1])))); o = W(x, b)
    def horn(pts, r0, r1): n = len(pts)-1; [beam(p, q+(q-p)*.12, 2*(r0+(r1-r0)*(i+.5)/n)*size, 2*(r0+(r1-r0)*(i+.5)/n)*size, BONE, (.2, 1, .1), .8) for i, (p, q) in enumerate(zip(pts, pts[1:]))]
    for i in range(7):
        high = (13+10*math.sin((i+.9)/7.2*math.pi))*size; lean = ax*R.uniform(-1.5, 1.)*size
        for s in (-1, 1):
            if (i, s) == (4, -1): continue                                                                           # one has broken off
            l = high*R.uniform(.88, 1.06)*(.55 if (i, s) == (1, -1) else 1); foot = on(o+ax*(i*8.6-18)*size+sd*s*9.5*size)-(0, 0, 2.); a = np.linspace(0, 1, 10); horn([foot+sd*s*(6.5*math.sin(v*2.1)-10.5*v**2.0)*size*l/22+lean*v*v*2+np.array((0, 0, l*(v+.10*math.sin(v*3.1)))) for v in a], 1.15, .38)
    for i in range(13): q = on(o+ax*(i*4.3-22)*size); beam(q-ax*1.3*size+(0, 0, .2), q+ax*1.3*size+(0, 0, .2), 2.6*size, (2.2+.9*(i % 2))*size, BONE, (0, 0, 1), .8)
    h = on(o-ax*35*size); m = np.stack([ax, sd, (0, 0, 1.)]); lathe(h+ax*7*size+(0, 0, 2.5*size), [(0, 0), (3.4, .6), (4.6, 3), (4.4, 6), (3.3, 9), (2.5, 13), (2.2, 16), (1.2, 17.5), (0, 17.6)], BONE, 14, tuple(-ax*.97+np.array((0, 0, -.22))), .8)
    for s in (-1, 1): a = np.linspace(0, 1, 9); horn([h+ax*(5.5+5*v)*size+sd*s*(3+10*math.sin(v*1.7))*size+np.array((0, 0, (4+12*v**1.6)*size)) for v in a], 1.25, .22)

def dunes():
    sand(); rocks(); grass(); bones(-204, 190, 1.); print('land at the fighters', [round(float(land(x, b)), 2) for x, b in ((-80, 0), (-30, 120), (80, 60), (90, -60))])
    return [(W(0, 900, 900), 1.)], [], dict(keys=0, shaft=(W(0, 0, 900), 0, W(0, 330, 0), .57), around=-REACH, lens=(330, 2600, 420, 3300), haze=(0, 0, 0), dark=900, sky=(*unit(SUN), .80, .30), dawn=(1., .80, .56), deep=-700, view=(PITCH, FOV, TALL))
