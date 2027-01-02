"""What stands on the open places of Mount Kolts (see kolts_face.py): the mouths of the caves with their frames of old timber, the bridge of ropes, strongboxes, boulders, the flowers at the corner of the peak, and everything that grows, from the grass on the terraces to the woods in the valley.  town_scene.py loads this when PLACE=kolts, koltspeak, koltsbowl or koltsgate."""
from town_kit import *
from mine_kit import I3, flat_ax, rope
from wilds import *
import wilds
def know(g):                                                                                                          # everything town_scene.py can do
    wilds.know(g); globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__})
    g['FAM'] = globals()['FAM'] = FAMILIES                                                                            # the rock of this mountain stands upright: slender blocks, and pillars twice and three times as high as wide
from kolts_frame import *
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
gate, LEAF, EARTH_ = None, 15, PAVING

# ---- the mouths of the caves
def arch(t): return np.where(np.abs(t) < 1, 1-.34*np.abs(t)**2.6, .66)                                                 # how high the rock hangs across the width, t from -1 to 1
def mouth(name, x, y, z, w, h, lit, CAVE_DEEP, lid, seed):
    reseed(seed); G.name('mouths'); up_ = np.linspace(-.05, .66, 8)[:-1]; a = np.linspace(-1, 1, 15); across, up = np.concatenate([np.full(7, -1.), a, np.full(7, 1.)]), np.concatenate([up_, arch(a), up_[::-1]]); rows = []
    for v, k in ((-2.6, 1.14), *((-3-i*(CAVE_DEEP-3)/11, 1.10-.012*i+.05*math.sin(i*1.9+seed)) for i in range(1, 12))):       # the walls, from behind the first frame on
        rough = (fbm(np.full(len(across), v*.13)+up*2.2, across*2+up*3+seed, 210)-.5)*6.5; bend = 9*max(-v-26, 0)/30*(1 if seed % 2 else -1); rows.append(np.stack([x-OX+bend+across*w*k+rough*np.sign(across)*np.clip(1.15-up*.5, 0, 1), np.full(len(across), OY-y-v), z+up*h*(.94+.05*k)+rough*.5*(up > .5)], 1))
    q = np.stack(rows)[:, ::-1]; deep_ = (STONE, .2) if lit == 2 else (IRON, 0); sheet(q[:7], STONE, tone=.34); sheet(q[6:], deep_[0], tone=deep_[1]); e = q[-1]; c = np.array([e[:, 0].mean(), OY-y+CAVE_DEEP, z+h*.4]); G.add(np.stack([np.repeat(c[None], len(e)-1, 0), e[:-1], e[1:]], 1), IRON, (0, 0, 0))
    g, v = np.meshgrid(np.linspace(-1.35, 1.35, 23), np.linspace(9, -CAVE_DEEP, 40)); bend = 9*np.maximum(-v-26, 0)/30*(1 if seed % 2 else -1); f = np.stack([x-OX+bend+g*w, OY-y-v, z-.55-.75*np.maximum(v+.5-5.5*fbm(g*w*.16+seed, v*0+seed, 223), 0)-9*np.maximum(np.abs(g)-.92-.30*(fbm(v*.17+seed, g*0+seed+g, 224)-.5), 0)*(v > -2)+1.5*(fbm(g*3+seed, v*.16, 220)-.5)+2.6*np.maximum(np.abs(g)-.72, 0)*(v < 2)], 2); sheet(f[:27], EARTH_, tone=.35); sheet(f[26:], EARTH_ if lit == 2 else IRON, tone=.35 if lit == 2 else 0)
    boxes(P(x, y-9-CAVE_DEEP/2, z+h+3.2), I3, (w+12, CAVE_DEEP/2, 3.), STONE, 1.5, .3); [boxes(P(x+s*(w+11), y-10-CAVE_DEEP/2, z+h/2), I3, (4.5, CAVE_DEEP/2, h/2+5), STONE, 1.5, .25) for s in (-1, 1)]      # the living rock around it, behind the loose blocks
    W_, d0, d1, z0, z1 = w+10., 3., -CAVE_DEEP-3, z-5., z+h+(16 if lid > 99 else 2); wall = lambda *q, kind=STONE, tone=.16: sheet(np.stack([np.linspace(P(*q[0]), P(*q[1]), 9), np.linspace(P(*q[3]), P(*q[2]), 9)]), kind, tone=tone)      # and behind the shell, so that no gap between the blocks shows the sky
    wall((x-W_, y+22, z-15), (x+W_, y+22, z-15), (x+W_, y+d0, z0), (x-W_, y+d0, z0), tone=.3); wall((x-W_, y+d0, z0), (x+W_, y+d0, z0), (x+W_, y+d1, z0), (x-W_, y+d1, z0)); wall((x-W_, y+d1, z0), (x+W_, y+d1, z0), (x+W_, y+d1, z1), (x-W_, y+d1, z1), kind=IRON, tone=0); wall((x-W_, y-7, z0), (x-W_, y+d1, z0), (x-W_, y+d1, z1), (x-W_, y-7, z1)); wall((x+W_, y+d1, z0), (x+W_, y-7, z0), (x+W_, y-7, z1), (x+W_, y+d1, z1))
    for _ in range(26):                                                                                               # pebbles along the walls, where nobody steps
        s = R.choice((-1, 1)); r = R.uniform(.7, 2.3); p = Pile(); p.put(BARE[R.integers(0, len(BARE))], P(x+s*w*R.uniform(.80, 1.02), y+R.uniform(-30, 5), z-.5), r, .5); G.add(p.t[0], p.k[0], p.s[0])
    frame(x, y, z, w, h, [-3.5, -25.] if lit or w > 15 else [-3.5])
    snug(x, y, z, w, h, lid, lambda a, b: float(at('offall', a, b)), [(c*16+8, r_*16+11) for c, r_ in BOXES])
    if lit == 2: lamps.append((P(x+(w*.3 if seed % 2 else -w*.3), y-CAVE_DEEP+7, z+h*.35), -6.5e3)); return                                # only the glow of a fire further in
    if lit: lantern(P(x+(w*.26 if seed % 2 else -w*.26), y-11, z+h*.80-11.), 2.1e4, 10.)                                      # somebody has left a light for whoever comes after: the way goes on here
# ---- the bridge: four ropes with boards between the lower two, hung from two crossed pairs of posts on each side.  It sags, and the hand ropes come down to the walker's hip in the middle
def bridge(mid, y, z, stakes=None, **_):
    G.name('bridge'); reseed(40); HANG, MID, x0, x1, ya, yb, YM = z, mid, mid-59., mid+59., y-12., y+12., y; POSTS = [(mid+a, y+b) for a in (-73, 73) for b in (-32, 18)]; n = 64; X_ = np.linspace(x0, x1, n); foot = lambda x: HANG-.5-2.55*(1-((x-MID)/59)**2) if abs(x-MID) < 59 else HANG-.5
    x = x0+1
    while x < x1-1:                                                                                                   # boards, no two alike; one is missing and one has cracked
        d = R.uniform(4.2, 5.6); m = x+d/2; gone = -29 < m-MID < -24.5
        if not gone: a = R.normal(0, .022); t = (foot(m+2)-foot(m-2))/4; l = (yb-ya)/2+R.uniform(.2, 2.); boxes(P(m, YM+R.uniform(-.7, .7), foot(m)-.45+R.uniform(-.1, .12)), np.array([(math.cos(a), math.sin(a), t), (-math.sin(a), math.cos(a), 0), (-t, 0, 1)]), (d/2-.28, l, .55), WOOD, .22, R.uniform(.12, .62))
        x += d
    for y, s in ((ya, -1), (yb, 1)):
        low = [P(x, y+s*.4, foot(x)-.9) for x in X_]; line(low, .95); line([p+(0, s*-3.2, -.25) for p in low], .6)     # what the boards lie on
        post = [POSTS[0 if s < 0 else 1], POSTS[2 if s < 0 else 3]]; top = lambda x: foot(x)+10.5+13.5*abs((x-MID)/73)**2.1; side = lambda x: y+s*(1.2+(20-3*(s > 0))*max(abs(x-MID)/73-.72, 0)**1.6/.13); hand = [P(x, side(x), top(x)) for x in np.linspace(post[0][0], post[1][0], 70)]
        za, zb = [surf_(*q)+25.5 for q in post]; hand[0], hand[-1] = P(*post[0], za), P(*post[1], zb); line(hand, .85)
        for i in range(3, 67, 2):                                                                                       # every board is tied up to the hand rope, now and then with a loose end
            p, xq = hand[i], min(max(hand[i][0]+OX+R.uniform(-1.2, 1.2), x0+2), x1-2); q = P(xq, y+s*.5, foot(xq)-.9); line([p, (p+q)/2+(R.normal(0, .25), s*-.5, 0), q], .30); coil(q-(0, 0, .2), np.array((1., 0, 0)), 1.0, 1)
            if R.random() < .22: line([p, p+(R.normal(0, .6), s*-.9, -R.uniform(2.5, 6))], .26)
        for (px, py), e, zt in ((post[0], -1, za), (post[1], 1, zb)):                                                   # the posts lean back against the pull, and a rope runs from each of them to a stake
            g = surf_(px, py); log(P(px-e*1.5, py, g-7), P(px+e*.8, py, g+28.5), 2.3, R.uniform(.15, .45), 10); coil(P(px+e*.55, py, g+24.6), unit(np.array((e*.07, 0, 1.))), 2.45, 5); sx, sy = (px+e*25, py+s*5) if s > 0 or not stakes else (stakes[e > 0], stakes[2]); gs = surf_(sx, sy); line([P(px+e*.6, py, g+25.2), P((px+sx)/2, (py+sy)/2, (g+25.2+gs)/2-1.2), P(sx, sy, gs+2.4)], .8); log(P(sx+e*1.6, sy, gs-4), P(sx-e*1.2, sy, gs+4.6), 1.25, .3); coil(P(sx-e*.2, sy, gs+1.5), np.array((0., 0, 1.)), 1.4, 2)
    for e, xe in ((-1, x0), (1, x1)):                                                                                   # where it meets the rock: a thick log across with the ropes around it, and worn boards on the ground before it
        g = HANG-.4; log(P(xe+e*3, ya-4, g-2.2), P(xe+e*3, yb+4, g-2.2), 2.1, .2, 10); [coil(P(xe+e*3, y, g-2.2), np.array((0., 1, 0)), 2.25, 4) for y in (ya+1, yb-1)]
        for i in range(3): x = xe+e*(7.2+i*5.); l = R.uniform(12, 15); cy = YM-4+R.uniform(-1.5, 1.5); zz = max(surf_(x, cy+a) for a in (-9, 0, 9)); boxes(P(x, cy, max(zz, HANG-1.)+.15), flat_ax(R.normal(0, .03)), (2.3, l, .55), WOOD, .25, R.uniform(.15, .5))
def line(pts, r, kind=PLASTER):                                                                                       # a rope through many points: six sided, twisted
    p = np.asarray(pts, float); n = len(p); rings = []
    for i in range(n): d = unit(p[min(i+1, n-1)]-p[max(i-1, 0)]); s = unit(np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0))); u = np.cross(s, d); a = np.arange(7)*math.pi/3+i*.5; rings.append(p[i]+np.cos(a)[:, None]*s*r+np.sin(a)[:, None]*u*r)
    sheet(np.stack(rings), kind, tone=.30)

# ---- what grows.  Every leaf and every blade is one triangle; its last corner is its tip.  The second of the three shades says how far the wind can move that tip (0 to 1), the third is above .66 for petals
class Leaves:
    def __init__(s): s.t, s.s = [], []
    def add(s, t, tone, tip, hue=.5): t = np.asarray(t, float).reshape(-1, 3, 3); n = len(t); s.t.append(t); s.s.append(np.column_stack([np.broadcast_to(tone, n), np.broadcast_to(tip, n), np.broadcast_to(hue, n)]))
    def done(s): s.t and G.add(np.concatenate(s.t), LEAF, np.concatenate(s.s)); s.t, s.s = [], []
GROWN = Leaves()
def leaves(c, d, size, tone, tip, hue=.5):                                                                            # leaves at the places c that look along d
    n = len(c); d = d/np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, R.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.cross(s, d); u *= np.where(u[:, 2:] > .35, -1, 1); s = np.cross(d, u)*-1; w = (size*R.uniform(.75, 1.25, n))[:, None]
    t = np.stack([c-s*w*.42-u*w*.35, c+s*w*.42-u*w*.35, c+u*w*.85+d*w*.15], 1); f = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); t[(f*d).sum(1) < 0] = t[(f*d).sum(1) < 0][:, [1, 0, 2]]; GROWN.add(t, tone, tip, hue)
def bush(x, y, r, h, n=None):
    z = surf_(x, y); n = n or int(64*r*(.6+h/12)); a, e = R.uniform(0, 2*math.pi, n), np.arcsin(R.uniform(.02, 1, n)); d = np.column_stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); lump = 1+.22*np.sin(a*3+r)*np.cos(e*4)+R.normal(0, .05, n); q = P(x, y, z-.6)
    leaves(q+d*[r*.72, r*.72, h*.72], d+(0, 0, .2), np.full(n, 2.2), .05, .10); leaves(q+d*[r, r, h]*lump[:, None], d+(0, 0, .25)+R.normal(0, .25, (n, 3)), np.full(n, 1.45), np.clip(.12+.40*d[:, 2]+R.normal(0, .14, n), 0, 1), .26+.30*d[:, 2])
def conifer(x, y, z, h, tiers, blades):                                                                               # a fir of the valley: rings of drooping boughs, each one leaf long; from far away that is all one sees of it
    c = P(x, y, z); wide = h*R.uniform(.17, .22); t = R.uniform(0, 6.3); tone = R.uniform(.0, .34); rad = h*.022; a = np.arange(6)*math.pi/3; q = c+np.column_stack([np.cos(a)*rad, np.sin(a)*rad, np.zeros(6)]); G.add([(q[i], q[(i+1) % 6], c+(0, 0, h*.5)) for i in range(6)], WOOD, (.2, 0, .5))
    for k in range(tiers):
        u = k/tiers; r = wide*(1-u)**.85*R.uniform(.92, 1.08)+h*.012; m = max(5, int(blades*(1-u*.6))); a = t+k*1.3+np.arange(m)*2*math.pi/m+R.uniform(-.2, .2, m); l = r*R.uniform(.78, 1.16, m); d = np.column_stack([np.cos(a), np.sin(a), np.zeros(m)]); s = np.column_stack([-np.sin(a), np.cos(a), np.zeros(m)]); b = c+(0, 0, h*(.10+.86*u)); w = (l*math.pi/m*1.35)[:, None]
        root = b+d*(l*.10)[:, None]+(0, 0, h*.085); tip = b+d*l[:, None]-np.column_stack([np.zeros((m, 2)), l*R.uniform(.25, .5, m)]); side = (root+tip)/2+d*(l*.12)[:, None]; GROWN.add(np.stack([root, side-s*w-(0, 0, h*.01), tip], 1), np.clip(tone+.10+R.normal(0, .07, m), 0, 1), .0); GROWN.add(np.stack([root, tip, side+s*w-(0, 0, h*.01)], 1), np.clip(tone+.26+R.normal(0, .07, m), 0, 1), .0)
    top = c+(0, 0, h); a = np.arange(5)*2*math.pi/5; q = c+(0, 0, h*.90)+np.column_stack([np.cos(a), np.sin(a), np.zeros(5)])*h*.022; GROWN.add([(q[i], q[(i+1) % 5], top) for i in range(5)], tone+.3, .0)
def broadleaf(x, y, z, h, n):                                                                                         # a tree with a round crown of a few clumps
    c = P(x, y, z); r = h*.34; G.add([(c+(math.cos(a)*h*.035, math.sin(a)*h*.035, 0), c+(math.cos(a+1.05)*h*.035, math.sin(a+1.05)*h*.035, 0), c+(0, 0, h*.7)) for a in np.arange(6)*math.pi/3], WOOD, (.2, 0, .5)); tone = R.uniform(.05, .5)
    for k in range(5):
        a = k*2.4+x; o = c+(math.cos(a)*r*.55*(k > 0), math.sin(a)*r*.55*(k > 0), h*(.66 if k == 0 else R.uniform(.46, .62))); q = r*(.78 if k == 0 else R.uniform(.5, .66)); m = n//5; d = R.normal(0, 1, (m, 3)); d[:, 2] = np.abs(d[:, 2])*1.1-.35; d /= np.linalg.norm(d, axis=1)[:, None]; leaves(o+d*q*[1, 1, .82], d+(0, 0, .2), np.full(m, h*.075), np.clip(tone+.30*d[:, 2]+R.normal(0, .10, m), 0, 1), .06+.16*np.clip(d[:, 2], 0, 1))
def strand(x, y, z, long):                                                                                           # a creeper that hangs over an edge
    n = max(int(long/1.25), 3); t = np.arange(n)/max(n-1, 1); a = R.uniform(0, 6.3); c = np.column_stack([x-OX+1.5*np.sin(t*4+a)+R.uniform(-.9, .9, n), OY-y-.5*t*3+R.uniform(-.35, .1, n), z-t*long]); leaves(c, np.column_stack([R.normal(0, .35, n), np.full(n, -1.), R.uniform(.1, .7, n)]), 2.1*(1-.45*t), np.clip(.45-.3*t+R.normal(0, .14, n), 0, 1), .30+.25*t)
def flower(a, b, c, hue, h, r, m=5):
    q = P(a, b, c); GROWN.add([(q-(.22, 0, 0), q+(.22, 0, 0), q+(0, 0, h))], .4, .2); o = q+(0, 0, h); t = R.uniform(0, 6.3)+np.arange(m)*2*math.pi/m; e = lambda u, r: o+np.column_stack([np.cos(u)*r, np.sin(u)*r*.75-.15*r, .45*r+.35*np.sin(u)*r]); GROWN.add(np.stack([e(t-.55, r*.8), e(t+.55, r*.8), np.repeat(o[None], m, 0)+(0, 0, .1)], 1), .6, .25, hue)
def corner_flowers():                                                                                                 # the one thing on the whole mountain that somebody would stop for.  The game draws them where the way turns the corner
    G.name('flowers'); reseed(77); x, y = FLOWERS
    for k in range(17): a, d = R.uniform(0, 6.3), R.uniform(.1, 1)**.5; u, v = x+math.cos(a)*6.5*d, y+math.sin(a)*3.6*d; flower(u, v, surf_(u, v)-.3, (.70, .70, .70, .9)[k % 4], R.uniform(4.2, 7.4), R.uniform(1.2, 1.75), 6)
    n = 46; a, d = R.uniform(0, 6.3, n), R.uniform(.1, 1, n)**.5; c = np.array([P(x+math.cos(p)*7.5*q, y+math.sin(p)*4.4*q, surf_(x+math.cos(p)*7.5*q, y+math.sin(p)*4.4*q)+.6) for p, q in zip(a, d)]); leaves(c, np.column_stack([np.cos(a)*.6, np.sin(a)*.6, np.ones(n)]), np.full(n, 2.3), R.uniform(.3, .8, n), .18); GROWN.done()
def boulders():                                                                                                       # the game draws two of them itself; ours are of the rock beside them, sunk into the turf, with a few crumbs that broke off
    for k, (x, y, r) in enumerate(BOULDERS):
        G.name('boulders'); reseed(71+k*3); z = surf_(x, y); q = Pile(); q.put(FAMILIES[0][1][3+k], P(x, y, z-r*.22), r*1.04, .12); q.put(FAMILIES[0][1][9+k], P(x+r*.55, y+r*.36, z-r*.2), r*.44, .2); q.put(BARE[9+k], P(x-r*.74, y+r*.55, z-.8), r*.24, .4); q.put(BARE[3+k], P(x+r*.15, y+r*.86, z-.6), r*.18, .4); [G.add(a, b, c) for a, b, c in zip(q.t, q.k, q.s)]
def feet(): return np.array([(x*16+8, y*16+8, lane(x, y, False)[1](y*16+8)) for x, y, *_ in TILES], float)
def crowded(x, y): return any(abs(x-q['mid']) < 200 and abs(y-q['y']) < 60 for q in BRIDGES) or any(math.hypot(x-a, y-b) < r*2.4 for a, b, r in BOULDERS) or trail(x, y) > 0 or any(trail(x+a, y+b) > .2 for a in (-16, 16) for b in (-16, 16, 30))      # a bridge needs room at its ends, and one wants to see the boulders
def rim_stones():                                                                                                     # low rocks along an edge that one can only look over
    for pts, big in RIMSTONES:
        G.name('rim'); reseed(len(pts)*7); q = Pile(); p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; u = 2.
        while u < s[-1]: x, y = np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1]); r = R.uniform(4.2, 6.8)*big; z = lane(int(x//16), int((y+9)//16), True)[1](y+9); q.put(FAMILIES[R.integers(0, 2)][1][R.integers(0, 16)], P(x, y+R.uniform(-1.5, 1.), z-r*.95+R.uniform(1.2, 4.4)), r, .2); u += r*R.uniform(1.0, 1.5)
        [G.add(a, b, c) for a, b, c in zip(q.t, q.k, q.s)]
def bushes():
    G.name('bushes'); reseed(650); W = feet(); put = []
    for _ in range(30000):
        x, y = R.uniform(GROW[0], GROW[2]), R.uniform(GROW[1], GROW[3]); off = float(at('offall', x, y))
        if off < 10 or off > 150 or at('rock', x, y) or len(put) > 92 or crowded(x, y): continue
        near = any(at('rock', x+math.cos(a)*9, y+math.sin(a)*9) for a in np.arange(8)*math.pi/4)
        if not near and R.random() > .12: continue
        r = R.uniform(3.6, 7.8); h = r*R.uniform(.85, 1.25); g = [float(at('ground', x+math.cos(a)*r, y+math.sin(a)*r)) for a in np.arange(8)*math.pi/4]
        if off < r+8 or max(g)-min(g) > 7 or trail(x, y) > 0 or solid_built(np.array([x]), np.array([y]), r)[0] or any((x-a)**2+(y-b)**2 < (r+c)**2*.8 for a, b, c in put) or hides(x, y, h, W): continue
        put.append((x, y, r)); bush(x, y, r, h)
    GROWN.done(); G.name('ivy'); n = 0                                                                                       # creepers hang over the edges of the terraces
    for _ in range(9000):
        x, y = R.uniform(GROW[0]+40, GROW[2]-40), R.uniform(GROW[1]+30, GROW[3]-60); off = float(at('offall', x, y))
        if off > 60 or at('rock', x, y) or off < 4 or n > 240: continue
        z = float(at('ground', x, y)); drop = z-float(at('surface', x, y+14))
        if drop < 11 or fbm(np.array(x*.03), np.array(y*.03), 641) < .45: continue
        strand(x, y+6, z+.8, min(R.uniform(8, 30), drop+6)); n += 1
    for i in globals().get('VEILS', []):                                                                                     # and over an opening that is not meant to be seen: long at the sides, short where one goes in
        x, y, z, w, h = CAVES[i][1:6]
        for u in np.linspace(-w-9, w+9, 34): u += R.uniform(-.8, .8); strand(x+u, y+R.uniform(2.5, 5.5), z+h+R.uniform(5, 13), R.uniform(.8, 1.15)*(13+27*min(abs(u)/w, 1.1)**2.2))
    GROWN.done(); print('bushes', len(put), 'creepers', n)
def valley():                                                                                                        # the woods far below, half lost in the haze, and some on the foot of the mountain
    G.name('valley'); reseed(9); W = feet(); X0, Y0, X1, Y1 = AREA; put = []; cells = {}; gy, gx = np.gradient(soft(at('surface', *np.meshgrid(np.arange(X0, X1), np.arange(Y0, Y1))).astype(float), 3)); n = [0, 0]
    for _ in range(26000):
        x, y = R.uniform(X0+20, X1-20), R.uniform(Y0+20, Y1-20); far = float(at('offall', x, y)); z = surf_(x, y)
        if far < 66 or at('rock', x, y) or z < RIVER_Z+6 or np.hypot(gx, gy)[int(y-Y0), int(x-X0)] > .8 if _ < 1 else (far < 66 or at('rock', x, y) or z < RIVER_Z+6 or math.hypot(gx[int(y-Y0), int(x-X0)], gy[int(y-Y0), int(x-X0)]) > .8): continue
        thick = float(fbm(np.array(x*.0085), np.array(y*.0105), 210)); deep = z < SINK+60 and y < 420
        if R.random() > (thick-.30)*(3.2 if deep else .55): continue
        if crowded(x, y): continue
        h = (R.uniform(62, 104) if deep else R.uniform(34, 62))*(1 if thick > .42 else .8); r = h*.17; c = (int(x//40), int(y//40))
        if any((x-a)**2+(y-b)**2 < (r+e)**2*.72 for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b, e in cells.get((c[0]+i, c[1]+j), ())) or (y > 60 and hides(x, y, h, W)): continue
        cells.setdefault(c, []).append((x, y, r)); leafy = fbm(np.array(x*.012), np.array(y*.012), 215) > .56; n[int(leafy)] += 1
        if leafy: broadleaf(x, y, z-1, h*.72, 190 if deep else 300)
        else: conifer(x, y, z-1, h, 9 if deep else 12, 13 if deep else 17)
    GROWN.done(); print('trees in the valley: firs', n[0], 'round', n[1])
def river():
    G.name('river'); p = np.array(RIVER, float); t = np.linspace(0, len(p)-1, 170); s = np.column_stack([np.interp(t, np.arange(len(p)), p[:, i]) for i in (0, 1)]); k = np.exp(-np.arange(-8, 9)**2/18.); s = np.column_stack([np.convolve(np.pad(s[:, i], 8, mode='edge'), k/k.sum(), 'valid') for i in (0, 1)]); d = np.gradient(s, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.linspace(-1, 1, 7); q = np.stack([np.stack([s[:, 0]-d[:, 1]*v*30-OX, OY-s[:, 1]-d[:, 0]*v*30, np.full(len(s), RIVER_Z)], 1) for v in u], 1)
    a, b, c, e = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; t = np.concatenate([np.stack([a, b, c], 2), np.stack([a, c, e], 2)]).reshape(-1, 3, 3); m = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2] < 0; t[m] = t[m][:, [0, 2, 1]]; c = t.mean(1); G.add(t, GLASS, np.column_stack([np.clip(.55+1.2*(fbm(c[:, 0]*.02, c[:, 1]*.05, 300)-.5), 0, 1), np.full(len(t), .5), np.full(len(t), .3)]))
def things():
    for i, q in enumerate(CAVES): mouth(*q, 500+i)
    if not lamps: lamps.append((P(CAVES[0][1], CAVES[0][2]-20, CAVES[0][3]+20), 0.))                                     # nothing burns here, but the renderer wants at least one
    [bridge(**q) for q in BRIDGES]; reseed(60)
    for i, (c, r) in enumerate(BOXES): x, y = c*16+8, r*16+11; G.name('chest %d' % (i+1)); strongbox(x, y, lane(c, r, False)[1](r*16+8), 2*i+1, 2*i+2)
    FLOWERS and corner_flowers(); boulders(); rim_stones(); bushes(); len(RIVER) > 2 and river(); valley()

def green(X, Y, top, rock):                                                                                          # called when the ground is finished (top = how high it lies)
    reseed(611); G.name('grass'); x0, y0, x1, y1 = AREA; near_rock = widest((rock > 0).astype(float), 7, np.maximum) > 0; gy, gx = np.gradient(top); steep = widest(np.hypot(gx, gy), 2, np.maximum)
    def spots(s): a, b = np.meshgrid(np.arange(x0+6, x1-6, s), np.arange(y0+6, y1-6, s)); return (a+R.uniform(-.5, .5, a.shape)*s).ravel(), (b+R.uniform(-.5, .5, b.shape)*s).ravel()
    def look_(x, y): i, j = (y-y0).astype(int), (x-x0).astype(int); return top[i, j], (rock[i, j] == 0) & (steep[i, j] < 1.3), near_rock[i, j]
    inside = lambda x, y: np.any([(np.abs(x-a) < w+3) & (y < b+3) & (y > b-e-4) for _, a, b, _, w, _, _, e, _ in CAVES], axis=0) | np.any([(np.abs(x-q['mid']) < 78) & (y > q['y']-20) & (y < q['y']+15) & (np.abs(x-q['mid']) > 50) for q in BRIDGES]+[0*x > 1], axis=0)
    for s, lo, hi, K in ((2.7, 0, 110, 7), (4.6, 110, 230, 6)):
        x, y = spots(s); f = at('far', x, y); ok = (f >= lo) & (f < hi); x, y = x[ok], y[ok]; z, ok, close = look_(x, y); ok &= (z > SINK+20) | (y > 420); thick = fbm(x*.030, y*.030, 612); ok &= R.random(len(x)) < (1-trail(x, y)*1.05)**1.5*(.62+.5*thick); ok &= ~inside(x, y); ok &= ~solid_built(x, y, -2.5)
        x, y, z, close, thick = (q[ok] for q in (x, y, z, close, thick)); off = at('offall', x, y); h = np.where(off > 3, 3.4+4.2*thick, 2.2+2.4*thick)*np.where(close, 1.35, 1)*R.uniform(.75, 1.2, len(x))*(1 if s < 3 else 1.25); n = len(x)
        a = np.repeat(np.column_stack([x-OX, OY-y, z-.5]), K, 0)+np.column_stack([R.normal(0, s*.33, n*K), R.normal(0, s*.33, n*K), np.zeros(n*K)]); H = np.repeat(h, K)*R.uniform(.55, 1.15, n*K)+.5; w = (.24+.045*H)*R.uniform(.8, 1.25, n*K)*(1 if s < 3 else 1.5); lean = np.column_stack([R.normal(0, .34, n*K)*H, R.normal(-.08, .22, n*K)*H, H]); side = np.column_stack([w, R.normal(0, .25, n*K)*w, np.zeros(n*K)])
        GROWN.add(np.stack([a-side, a+side, a+lean], 1), np.clip(np.repeat(.25+.55*thick, K)+R.normal(0, .17, n*K), 0, 1), np.clip(H/7.5, .15, 1)); print('grass', n, 'tufts')
    x, y = spots(14.); ok = (at('far', x, y) < 120) & (R.random(len(x)) < .6) & (trail(x, y) < .12); x, y = x[ok], y[ok]; z, ok, _ = look_(x, y); ok &= ~solid_built(x, y, 1) & ~inside(x, y) & ((z > SINK+20) | (y > 420))      # here and there a tall tuft
    for a, b, c, o in zip(x[ok], y[ok], z[ok], at('offall', x[ok], y[ok])):
        m = R.integers(13, 20); h = R.uniform(5.5, 9.5)*(1 if o > 4 else .68); t = R.uniform(0, 6.3, m); q = np.column_stack([a-OX+np.cos(t)*1.5*R.random(m), OY-b+np.sin(t)*1.1*R.random(m), np.full(m, c-.5)]); H = h*R.uniform(.6, 1.1, m); w = .42+.02*H; out_ = R.uniform(.15, .75, m); lean = np.column_stack([np.cos(t)*H*out_, np.sin(t)*H*out_*.7, H*(1.05-.35*out_)]); side = np.column_stack([w, 0*w, 0*w]); GROWN.add(np.stack([q-side, q+side, q+lean], 1), np.clip(.55+R.normal(0, .2, m), 0, 1), np.clip(H/8, .2, 1))
    for cx, cy, hue, n in POSIES:      # a few flowers, white and yellow, always some of one kind together
        x, y = cx+R.normal(0, 7, n), cy+R.normal(0, 5, n); z, ok, _ = look_(x, y); ok &= trail(x, y) < .1; [flower(a, b, c, hue, R.uniform(3., 4.8), R.uniform(.85, 1.2)) for a, b, c in zip(x[ok], y[ok], z[ok])]
    GROWN.done()

def finish(rec, tri, kind, shade, own, names):                                                                       # the last touch before the file is written: how trodden the turf is, which corner of a blade is its tip, and light as on a soft surface
    k = np.nonzero(kind == SNOW)[0]; c = tri[k].mean(1); rec['s'][:, 1].reshape(-1, 3)[k] = np.round(trail(c[:, 0]+OX, OY-c[:, 1])*255).astype('u1')[:, None]
    k = np.nonzero(kind == LEAF)[0]; grass = own[k] == names.index('grass'); tip = np.clip(shade[k, 1], 0, 1); s = np.column_stack([tip*np.where(grass, 0, .72)]*2+[tip]); s[shade[k, 2] > .66] = tip[shade[k, 2] > .66][:, None]; rec['s'][:, 1].reshape(-1, 3)[k] = np.round(s*255).astype('u1')
    n = np.cross(tri[k, 1]-tri[k, 0], tri[k, 2]-tri[k, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; n = np.where(grass[:, None], n*(.35, .35, .35)+(0, 0, 1.), n*.8+(0, 0, .45)); n /= np.linalg.norm(n, axis=1)[:, None]; q = rec['n'].reshape(-1, 3, 4); q[k, :, :3] = np.round(n*127).astype('i1')[:, None]
