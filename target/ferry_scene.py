"""The pier and the ship of South Figaro (map 65).  blender -b --factory-startup --python ferry_scene.py -- <work folder> ferry      See ferry_build.sh
Where everything stands is in ferry_levels.py; stones, crates and ropes come from port_kit.py, the boats beside the pier from port_boats.py.  The water is added by port_write.py."""
import os, sys, time
started = time.time(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import port_levels, ferry_levels as F; port_levels.WATER, port_levels.BOATS = F.WATER, F.BOATS
from port_kit import *; import port_boats as boats; from port_boats import skin, sweep, BLUE, WHITE, RED, BARE_
H, W0, CY, half = F.PIER, F.WATER, F.MIDDLE, F.half; up = np.array((0, 0, 1.)); S_ = np.array((0, -1., 0)); own = lambda v, part=-1: G.s[part].__setitem__((slice(None), 2), v)

# ---- stone: the pier, the steps down from it, the landing in front of the ship, the quay of the town far behind
def stones():
    G.name('quays'); reseed(6100); flags([(208, -215, 256, 72), (208, 72, 240, 104), (-320, -330, 960, -215)], H+.25, size=12.); flags([(240, 64, 336, 126), (208, 99, 240, 126)], .25, size=12.); low = -44.
    def face(a, b, z0, z1, top=True): f = Face(P(*a), P(*b)); wall(f, 0, f.len, z0, z1-4., h=7.6, big=0, kind=QUAY, rough=.8); top and row(f, 0, f.len, z1-4.2, z1+1.1, -5.4, 1.3, SLAB, 15., .7)
    G.name('banks'); reseed(6200); face((208, 104), (240, 104), 0, H); face((240, 104), (240, 72), 0, H); face((256, 72), (256, 64), 0, H); face((256, 64), (256, -215), low, H); face((208, -215), (208, 104), low, H); face((208, 104), (208, 126), low, 0); face((208, 126), (336, 126), low, 0); face((336, 126), (336, 64), low, 0); face((-320, -215), (208, -215), low, H); face((256, -215), (960, -215), low, H)
    [boxes(P(x, 102.4, z), I, (2.5+(k % 2)*.5, 2.2, 3.1), QUAY, .45, R.uniform(.3, .7)) for x in (209.9, 238.1) for k, z in enumerate((3.2, 9.7, 16.2))]
    G.name('steps'); reseed(6300); n = 6
    for i in range(n): z = H*(1-(i+.6)/n); d = 40/n; boxes(P(248, 72+(i+.5)*d, z/2), I, (7.9, d/2+.25, z/2), SLAB, .45, R.uniform(.35, .8))
    beam(P(257.6, 71, H+.6), P(257.6, 112.6, .9), 4.4, 3.2, SLAB, tone=.6, bevel=.5); G.add(np.array([(P(258.5, 72, 0), P(258.5, 112, 0), P(258.5, 72, H))]), QUAY, (.5, 0, .5))
    G.name('bollards'); [bollard(x, y, z) for x, y, z in ((211, -14, H), (253, -30, H), (211, -110, H), (253, -120, H), (212, 116.4, 0), (332, 116.4, 0))]; rope_ring(214, 24, H+.3, 3.6)
def goods():                                                                                                          # what waits beside the steps for a place on board
    G.name('boat goods'); reseed(6400); crate(265, 72, 0, 14, 12, 10, .08); crate(281, 71.6, 0, 13, 11, 8, -.10); crate(264.4, 72.4, 10.1, 10, 9, 7, .3)
    for i in range(6): c = P(277+(i % 3)*3.6, 69.4+(i//3)*3.8, 8); lathe(c, [(0, 0), (1.3, 0), (1.4, .4), (1.4, 3.6), (.55, 5.), (.5, 6.8), (.7, 6.9), (.7, 7.4), (0, 7.4)], NEW, 12, tone=.3); own(BLUE)
    c = P(281, 88, 0); lathe(c, [(0, 0), (4.6, 0), (5.6, 1.5), (6.6, 4.6), (6.9, 5.2), (6.3, 5.3), (5.8, 4.2), (0, 3.9)], WOOD, 20, tone=.75); [lathe(c+(0, 0, h), [(r_, 0), (r_+.5, .25), (r_, .6)], NEW, 20, tone=.5) for h, r_ in ((1.6, 5.5), (3.2, 6.1))]
    for a, r_, h in [(k*1.05, 4.0, 4.0) for k in range(6)]+[(.5, .2, 4.3), (.5, 2.2, 6.1), (2.6, 2.2, 6.1), (4.7, 2.2, 6.1)]: lathe(c+(math.cos(a)*r_, math.sin(a)*r_, h), [(0, .15), (.9, 0), (1.75, .9), (1.85, 1.9), (1.2, 2.9), (.3, 2.7), (0, 2.5)], NEW, 12, tone=R.uniform(.2, .6)); own(RED)
    sack(263, 88, 0, 4.4); sack(269.6, 90.6, 0, 3.8)

# ---- the ship
def top(x, near): x = np.asarray(x, float); return np.where(x < F.FORE, F.FORE_Z+8.5+9*np.clip((F.FORE-x)/104, 0, 1)**2, np.where(x > F.POOP, F.POOP_Z+10.5+6*np.clip((x-F.POOP)/188, 0, 1)**2, 7.6 if near else 12.6))
def at(x, z, s, in_=0.):                                                                                              # a point of its side: s 1 towards us, -1 towards the landing
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); k = np.clip((z+38)/46, 0, 1); b = np.clip((F.FULL-x)/(F.FULL-F.BOW), 0, 1); y = CY+s*np.maximum(half(x)*(1-.17*(1-k)**1.6)-in_, 0); return np.stack([x+(1-k)*26*b**2-OX, OY-y, z], -1)
def strakes(x, lo, hi, s, n, out_, in_=0., body=(.15, .42), paint=()):                                                # planks one above the other between two heights; paint: the colours of the topmost
    for j in range(n):
        a, b = lo+(hi-lo)*j/n, lo+(hi-lo)*(j+1)/n; m = len(x)-1; tone = np.repeat(R.uniform(*body, m//5+2), 5)[R.integers(0, 5):][:m]; c = paint[n-1-j] if n-1-j < len(paint) else BARE_
        skin(at(x, a, s, in_)+out_*.55, at(x, b, s, in_), NEW, out_+up*.05, tone, .1, c); skin(at(x, a, s, in_)+out_*.55, at(x, a, s, in_-.01), NEW, -up, .0, 0., c)
def ship():
    G.name('boat ship'); reseed(6500); xs = np.unique(np.r_[F.BOW+(F.FULL-F.BOW)*np.linspace(0, 1, 34)**1.35, np.arange(F.FULL, F.STERN, 11), F.FORE, F.POOP, F.STERN]); fore, mid, poop = xs[xs <= F.FORE], xs[(xs >= F.FORE) & (xs <= F.POOP)], xs[xs >= F.POOP]; g0, g1 = F.GATE
    strakes(xs, -38., .5, 1, 7, S_); gate = [np.unique(np.r_[mid[mid < g0], g0]), np.unique(np.r_[g1, mid[mid > g1]])]
    strakes(mid, .5, top(mid, 1), 1, 1, S_, paint=(BLUE,)); strakes(fore, .5, top(fore-.01, 1), 1, 4, S_, paint=(BLUE, WHITE)); strakes(poop, .5, top(poop+.01, 1), 1, 7, S_, paint=(BLUE, WHITE))
    for z, h, c in ((.6, 2.6, BARE_), (-9.5, 2.2, BARE_)): p = at(xs, z, 1)+S_*.9; sweep(p, S_, 2.4, h, NEW, .30, c)
    for x, z0, zone in ((gate[0], 0, 12.6), (gate[1], 0, 12.6)): strakes(x, 0., np.full(len(x), 12.6), -1, 2, S_, 1.6, (.32, .62))
    strakes(fore, F.FORE_Z, top(fore-.01, 0), -1, 2, S_, 1.6, (.32, .6)); strakes(poop, F.POOP_Z, top(poop+.01, 0), -1, 2, S_, 1.6, (.32, .6))
    for x, near in ((gate[0], 0), (gate[1], 0), (mid, 1), (fore-.01, 1), (fore-.01, 0), (poop+.01, 1), (poop+.01, 0)): s = 1 if near else -1; sweep(at(x, top(x, near)+.6, s, .8), S_, 4.6, 1.7, NEW, .62, BARE_)
    for x0, x1, z, near in ((F.FORE, g0-3, 0, 0), (g1+3, F.POOP, 0, 0), (100, F.FORE, F.FORE_Z, 0), (F.POOP+4, F.STERN, F.POOP_Z, 0)):
        for x in np.linspace(x0+3, x1-1, int((x1-x0)/14)+1): p = at(x, z, -1, 3.2); h = float(top(x, 0))-z; boxes(p+up*h/2, I, (1.15, 1.3, h/2), NEW, .3, R.uniform(.2, .45))
    for x in (F.FORE, F.POOP):                                                                                        # where a deck steps up, the rail ends in a post
        for s in (1, -1): z = float(top(x+(-1 if x == F.FORE else 1), s == 1)); boxes(at(x, z/2+1, s, 1.), I, (2.2, 2.4, z/2+2), NEW, .5, .4)
    for x in F.GATE: boxes(at(x, 7.4, -1, 1.2), I, (1.9, 2.2, 8.2), NEW, .5, .55); own(WHITE)
    p = np.array([at(F.BOW-1, z, 1)*(1, 0, 1)+(0, OY-CY, 0) for z in np.linspace(-38, 33, 9)]); [beam(a, b, 3.4, 4.6, NEW, (1, 0, 0), .35, .5) for a, b in zip(p, p[1:])]
    b = np.stack([at(F.STERN, z, s) for z in (-38, 46.) for s in (1, -1)]); skin(b[[0, 1]], b[[2, 3]], NEW, (1, 0, 0), .3)
def deck(x0, x1, z, seed, hole=()):
    reseed(seed); d = 4.7; grid = np.arange(F.BOW, F.STERN, .5); wide = half(grid)
    for k in range(-11, 12):
        y = CY+k*d; on = grid[(wide > abs(k*d)+d/2+1.) & (grid >= x0) & (grid <= x1)]
        if len(on) < 8: continue
        x = on[0]-R.uniform(0, 50)
        while x < on[-1]:
            e = x+R.uniform(48, 92); a, b = max(x, on[0]), min(e, on[-1]); x = e
            for p, q in ([(a, b)] if not any(l < y < m for _, l, _, m in hole) else [(a, min(b, hole[0][0])), (max(a, hole[0][2]), b)]):
                if q-p > 1: boxes(P((p+q)/2, y, z-.7), I, ((q-p)/2-.12, d/2-.13, .7), NEW, .2, R.uniform(.22, .58)); own(.4)
def under():                                                                                                          # the decks reach the ship's side everywhere
    for x0, x1, z in ((F.FORE, F.POOP, .2), (F.BOW+1, F.FORE, F.FORE_Z), (F.POOP, F.STERN, F.POOP_Z)): x = np.linspace(x0, x1, 40); skin(at(x, z-.9, 1, .9), at(x, z-.9, -1, .9), NEW, up, .22)
def bulkhead(x, z0, z1, towards, door=False):                                                                         # where a deck steps up: boards from side to side.  towards 1: it looks to the stern
    w = float(half(x))-1.5; f = Face(P(x, CY+w), P(x, CY-w)) if towards > 0 else Face(P(x, CY-w), P(x, CY+w)); n = int(2*w/5); e = np.linspace(0, 2*w, n+1); [f.box(a+.08, b-.08, z0, z1-1, -1.4, 0, NEW, .2, R.uniform(.2, .5)) for a, b in zip(e, e[1:])]
    f.box(0, 2*w, z1-2.6, z1+.9, -2.4, 1.6, NEW, .5, .6); f.box(0, 2*w, z0, z0+1.8, -1, 1., NEW, .3, .25); return f, w
def furl(a, b, r=4.2, seed=1):                                                                                        # a yard with its sail rolled up under it
    reseed(seed); a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b-a); n = np.linalg.norm(b-a); lathe(a, [(0, 0), (1.3, .4), (2.1, n*.5), (1.2, n-.4), (0, n)], NEW, 12, d, .4); t = np.linspace(0, 1, 46); q = (1.3+r*np.sin(np.pi*np.clip(t*.92+.04, 0, 1))**.55)*(.68+.32*np.abs(np.sin(t*math.pi*9))**.5)
    c = a+d*3-up*(r*.95); lathe(c, [(0, 0), *[(float(v), float((n-6)*k)) for v, k in zip(q, t)], (0, n-5.8)], PLASTER, 16, d, .5); [lathe(c+d*((n-6)*k/9-.4), [(1.5+r*.72*math.sin(math.pi*k/9)**.55, 0), (1.5+r*.72*math.sin(math.pi*k/9)**.55, .9)], NEW, 14, d, .75) for k in range(1, 9)]
def mast(x, z, h, yards, seed, rails):
    G.name('mast'); reseed(seed); lathe(P(x, CY, z), [(6.4, 0), (6.4, 1.6), (4.7, 2.4), (4.5, 60), (3.5, h*.72), (2.2, h), (0, h+1)], NEW, 18, tone=.45); [lathe(P(x, CY, z+v), [(4.75, 0), (5., .1), (5., 2.), (4.7, 2.1)], IRON, 18, tone=.5) for v in (14, 26, 54)]
    lathe(P(x, CY, z+h*.72), [(0, 0), (8.2, 0), (9.4, 8.2), (8.7, 8.4), (7.7, 1.2), (0, 1.2)], NEW, 18, tone=.35)
    for v, l, a in yards: d = np.array((math.cos(a), math.sin(a), 0)); c = P(x, CY, z+v)+np.array((0, -5.5, 0)); furl(c-d*l/2, c+d*l/2, 3.8, seed+int(v))
    G.name('rigging'); t = P(x, CY, z+h*.70)
    for s in (1, -1):
        e = [at(x+q, float(top(x+q, s == 1))+1.4, s, .8) for q in rails]; [beam(p, t+(0, -3*s, 0), .55, .55, WOOD, tone=.25, bevel=.1) for p in e]; [lathe(p-up*.6, [(0, 0), (1., .2), (1.1, 1.2), (.8, 2.), (0, 2.1)], WOOD, 10, tone=.3) for p in e]
        for k in np.arange(.05, .80, .055): [beam(a+(t-a)*k, b+(t-b)*k, .36, .36, WOOD, tone=.5, bevel=.05) for a, b in zip(e, e[1:])]
def aboard():
    G.name('deck'); deck(F.FORE, F.POOP, .2, 6600, [(289.5, 161.5, 302.5, 190.5)]); deck(F.BOW+6, F.FORE-1, F.FORE_Z, 6610); deck(F.POOP+1, F.STERN-2, F.POOP_Z, 6620); under(); G.name('bulkheads'); reseed(6630); f, w = bulkhead(F.FORE, 0, F.FORE_Z, 1)
    for i in range(3): f.box(w-9, w+9, 0, 11-i*3.6, .4+i*3.2, 3.5+i*3.2, NEW, .3, .45)                                # up to the deck in front
    f, w = bulkhead(F.POOP, 0, F.POOP_Z, -1); f.box(w-7, w+7, 1, 25, -.2, .9, NEW, .25, .25); f.box(w-8.4, w-7, 0, 26.4, -.4, 1.6, NEW, .3, .6); f.box(w+7, w+8.4, 0, 26.4, -.4, 1.6, NEW, .3, .6); f.box(w-8.4, w+8.4, 25, 26.6, -.4, 1.6, NEW, .3, .6); lathe(f.p(w+4.6, 12.5, .9), [(0, 0), (.9, .1), (.9, .9), (0, 1.1)], BRASS, 12, f.n, .8); [window(f, w+q, 11, 9, 9, shutters=False, panes=(2, 2)) for q in (-27, 27)]
    for x in (492, 534, 576, 614): a, b = at(x-9, 12, 1), at(x+9, 12, 1); g = Face(a*(1, 1, 0)+S_*.4, b*(1, 1, 0)+S_*.4); window(g, g.len/2, 11.5, 9, 9, shutters=False, panes=(2, 2))
    f = Face(P(F.POOP+1, CY-half(F.POOP)+4, F.POOP_Z), P(F.POOP+1, CY+half(F.POOP)-4, F.POOP_Z)); L_ = f.len; f.box(0, L_, 10.4, 12.2, -1.2, 1.2, NEW, .4, .65); [lathe(f.p(u, 0, 0), [(1.1, 0), (.7, 2), (1.3, 5), (.7, 8), (1., 10.5)], NEW, 10, tone=.5) for u in np.linspace(2, L_-2, 14)]
    G.name('hatch'); g = [(289.5, 161.5, 302.5, 190.5)][0]; f = Face(P(g[0], g[3]), P(g[2], g[3])); G.add([(P(g[0], g[1], -3), P(g[0], g[3], -3), P(g[2], g[3], -3)), (P(g[0], g[1], -3), P(g[2], g[3], -3), P(g[2], g[1], -3))], DARK, (0, 0, .5)); [boxes(P(*c, -.2), I, h, NEW, .25, .6) for c, h in (((296, g[1]-.6), (8, 1.1, .8)), ((296, g[3]+.6), (8, 1.1, .8)), ((g[0]-.6, 176), (1.1, 15, .8)), ((g[2]+.6, 176), (1.1, 15, .8)))]
    [boxes(P(x, 176, -.3), I, (.55, 14.6, .5), NEW, .12, .5) for x in np.linspace(g[0]+2.2, g[2]-2.2, 5)]; [boxes(P(296, y, -.1), I, (6.6, .55, .5), NEW, .12, .6) for y in np.linspace(g[1]+2.2, g[3]-2.2, 11)]
    G.name('gangplank'); reseed(6640); [boxes(P(x, 133, 1.2), I, (3.0, 15.5, .7), NEW, .25, R.uniform(.45, .8)) for x in np.linspace(292, 316, 5)]; [boxes(P(304, y, 2.1), I, (15, .8, .5), NEW, .2, .4) for y in np.arange(122, 147, 5.6)]
def cargo():
    G.name('cargo'); reseed(6700)
    for x0, n in ((208, 3), (320, 4)):                                                                               # crates lashed down with rope
        for i in range(n): x = x0+8.4+i*15.6; h = (11, 9.5, 12, 10, 11)[i]; crate(x, 184.6, .2, 14, 12.4, h, R.uniform(-.05, .05)); [beam(P(x+q, 191.2, .6), P(x+q, 191, h+.6), .55, .55, NEW, tone=.8, bevel=.1) for q in (-3.4, 3.4)]; [beam(P(x+q, 191, h+.6), P(x+q, 178.2, h+.6), .55, .55, NEW, tone=.8, bevel=.1) for q in (-3.4, 3.4)]
    [cask(x, y, .2) for x, y in ((264.4, 184.6), (392, 168), (393, 184), (392, 200), (408, 176))]
    for x in (264, 392):                                                                                              # a sail, rolled and tied
        for dy, dz, l in ((-3, 0, 17), (3.6, 0, 16), (.2, 5.4, 15)): a = P(x-l/2, 152+dy, 3.4+dz); t = np.linspace(0, 1, 26); lathe(a, [(0, 0), *[(3.5*(.80+.20*abs(math.sin(k*math.pi*3))**.5), l*k) for k in t], (0, l+.1)], PLASTER, 14, (1, .04, 0), .6); [lathe(a+np.array((l*k-.4, 0, 0)), [(2.95, 0), (2.95, .9)], NEW, 14, (1, .04, 0), .75) for k in (1/3, 2/3)]
    rope_ring(200, 139, .3, 4.); rope_ring(342, 139.6, .3, 4.4); rope_ring(414, 212, .3, 4.2); sack(408, 196, .2, 4.4); sack(414.6, 191, .2, 4.)
    G.name('capstan'); lathe(P(140, CY+20, F.FORE_Z), [(6.5, 0), (6.5, 1.4), (4.2, 2.2), (3.4, 8), (4.6, 11), (4.6, 13.6), (3.8, 14.4), (0, 14.6)], NEW, 18, tone=.4); [beam(P(140, CY+20, F.FORE_Z+12.3), P(140+13*math.cos(a), CY+20+13*math.sin(a), F.FORE_Z+12.3), 1.3, 1.3, NEW, tone=.6) for a in np.arange(4)*math.pi/2+.4]
    G.name('bowsprit'); a, b = P(104, CY, F.FORE_Z+10), P(20, CY, F.FORE_Z+38); d = unit(b-a); lathe(a, [(0, 0), (3.2, .3), (2.9, 40), (1.6, np.linalg.norm(b-a)), (0, np.linalg.norm(b-a)+.5)], NEW, 14, d, .45); furl(a+d*26+up*6, a+d*74+up*5, 2.6, 6720)
    G.name('ropes'); reseed(6800); [rope(at(x, float(top(x, 0))+1.5, -1, .8), P(u, 116.4, 7), 2.5) for x, u in ((194, 212), (364, 332))]
def lantern():                                                                                                        # at the stern, for the night
    G.name('lantern'); c = P(F.STERN-4, CY, F.POOP_Z+17); lathe(c-up*17, [(1.1, 0), (.9, 17)], IRON, 10, tone=.4); lathe(c, [(0, 0), (2.8, 0), (2.8, .8), (2.2, 1.), (2.5, 7), (3.2, 7.2), (1.4, 9.6), (0, 10.4)], BRASS, 12, tone=.6); lamps.append((c+up*4, 1200.))
stones(), goods(), ship(), aboard(), mast(150., F.FORE_Z, 176., [(118, 70, .95)], 6710, (-22, -8, 6, 20)), mast(432., 0., 214., [(150, 84, .95)], 6715, (-16, 0, 14, 28)); G.name('boom'); furl(P(440, CY+1, 62), P(628, CY+1, 72), 5.6, 6716); cargo(), boats.fleet(), lantern()
t, k, s, o = G.all(); np.savez(f'{out}/part_ferry.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART ferry', len(t), 'triangles', {n: int((o == i).sum()) for i, n in enumerate(G.names) if (o == i).any()}, 'took', round(time.time()-started), 's')
