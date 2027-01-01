"""What only stands in the hollow before the South Figaro cave: the doorway of sandstone with the guard's fire in it, a signpost, two boulders, grass, flowers, bushes and ivy.  town_scene.py loads this when PLACE=hollow."""
from town_kit import *
from mine_kit import COAL, I3, flat_ax, rope
from wilds import *
import wilds
def know(g): wilds.know(g); globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__})      # everything town_scene.py can do
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
gate, SAND, LEAF = None, PAVING, 15
DX, DY, DW, DH, DD = DOOR

def pillar(x, y, z, h, w, d):                                                                                         # the same masons as inside, see south_kit.py: blocks of uneven height, every second one a little wider
    k, a = 0, -3.
    while a < h-.4: t = R.uniform(5.6, 7.8); t = h-a if h-a-t < 3.6 else t; e = (.5 if k % 2 else -.1)+R.uniform(-.15, .2); boxes(P(x, y, z+a+t/2), I3, (w/2+e, d/2+e*.8, t/2-.08), SAND, .7, R.uniform(.28, .8)); a += t; k += 1
def doorway_():
    G.name('doorway'); z = float(at('ground', DX, DY+6)); T = 11.
    for sd in (-1, 1):
        x = DX+sd*(DW+T/2); pillar(x, DY, z, DH, T, 12.); boxes(P(x+sd*.3, DY+.4, z+1.), I3, (T/2+1.8, 8., 2.2), SAND, .9, R.uniform(.35, .6)); boxes(P(x, DY+.4, z+DH-1.3), I3, (T/2+1.3, 7.2, 1.3), SAND, .6, .75); boxes(P(DX+sd*(DW-1.8), DY, z+DH-2.6), I3, (2.4, 5., 2.6), SAND, .8, .5)
    boxes(P(DX-DW*.5-5.4, DY, z+DH+5.2), I3, (DW*.5+7.6, 7., 5.1), SAND, 1.1, .6); boxes(P(DX+DW*.5+5.4, DY, z+DH+5.2), I3, (DW*.5+7.6, 7., 5.1), SAND, 1.1, .46); boxes(P(DX, DY+.9, z+DH+5.6), I3, (4.6, 7.4, 6.6), SAND, 1., .8)      # two long stones and the one that locks them
    boxes(P(DX-17, DY+.6, z+DH+12.), I3, (19.5, 8.4, 1.7), SAND, .7, .8); boxes(P(DX+19, DY+.6, z+DH+12.), I3, (17.4, 8.4, 1.7), SAND, .7, .68)
    c = P(DX, DY+8.6, z+DH+5.8); lathe(c, [(0, .9), (2.1, .8), (2.3, .3), (3.1, .3), (3.3, -.6)][::-1], SAND, 20, (0, -1, 0), .95)                                                    # a worn round mark that once was the arms of Figaro
    for sd in (-1, 1):
        for j, a in enumerate(np.arange(-4, DH+5, 6.4)):
            y = DY-6.2-(j % 2)*3.5
            while y > DY-DD+2: l = R.uniform(8.5, 13); boxes(P(DX+sd*(DW+3.6), y-l/2, z+a+3.2), I3, (3.3, l/2-.1, 3.1), SAND, .5, R.uniform(.12, .5)); y -= l
    boxes(P(DX, DY-DD/2+5, z-4.4), I3, (DW+15, DD/2+6, 2.4), IRON, .2, 0.)                                            # what lies under the slabs
    for sd in (-1, 1): boxes(P(DX+sd*(DW+15.5), DY-9, z+DH/2+2), I3, (5.4, 9.5, DH/2+7), STONE, 2.2, .2)              # the living rock it was cut into, behind the loose stones
    for y in np.arange(DY-11, DY-DD, -9.): boxes(P(DX, y, z+DH+3.4), I3, (DW+6.8, 4.4, 2.8), SAND, .5, R.uniform(.1, .4))
    boxes(P(DX, DY-DD-1, z+DH/2), I3, (DW+6, 1, DH/2+6), IRON, .2, 0.)                                                 # it goes on into the dark
    y = DY+8.5
    while y > DY-DD:                                                                                                  # a floor of big slabs
        d, x = R.uniform(7.5, 10.5), DX-DW-.6
        while x < DX+DW: w = min(R.uniform(9, 16), DX+DW+.6-x); w = DX+DW+.6-x if DX+DW+.6-x-w < 5 else w; boxes(P(x+w/2, y-d/2, z-.95+R.uniform(-.12, .12)), I3, (w/2-.14, d/2-.14, 1.6), SAND, .5, R.uniform(.2, .6)); x += w
        y -= d
    for x, y_, w, d in ((DX-9, DY+15, 11, 5.4), (DX+13, DY+16, 9.5, 5.), (DX+2, DY+27, 12, 4.8)): boxes(P(x, y_, surf_(x, y_)-.75), flat_ax(R.uniform(-.1, .1)), (w, d, 1.5), SAND, .7, R.uniform(.35, .65))      # and some before it that the grass has nearly swallowed
def glow(bright): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), .05), np.full(len(G.s[-1]), 1.)])
def guards_fire():                                                                                                    # Figaro posts somebody here; who stands guard at a draughty cave keeps a fire just inside, on the side where the wood is dry
    x, y, h = DX-DW+10., DY-19., 15.5; z = float(at('ground', DX, DY+6)); c = P(x, y, z); G.name('fire bowl'); boxes(c+(0, 0, 1.), I3, (5.6, 5.6, 1.5), SAND, .6, .45); boxes(c+(0, 0, 3.2), flat_ax(.02), (4.3, 4.3, .95), SAND, .5, .7)
    lathe(c, [(0, 3.9), (3.5, 3.9), (2.7, 5.2), (2.3, 7.), (2.5, 8.6), (3.6, 9.8), (6.2, 11.2), (7.6, 13.), (8.1, h-.5), (8., h), (6.9, h), (6.5, 13.9), (4., 12.6), (0, 12.2)], SAND, 26, tone=.5)
    for a in np.arange(10)*.628: q = Pile(); q.put(BARE[R.integers(0, len(BARE))], c+(math.cos(a)*4.9, math.sin(a)*4.9, h-2.2), R.uniform(1.3, 2.1), .8, IRON); G.add(q.t[0], q.k[0], q.s[0])
    boxes(np.array([c+(math.cos(t)*r, math.sin(t)*r, h-1.2+R.uniform(-.3, 1.7)) for t, r in zip(R.uniform(0, 6.3, 46), R.uniform(0, 2.7, 46))]), I3, (.7, .65, .55), GLASS, .2); glow(.25)
    for u, v, l, r in ((0, .2, 13., 2.1), (-1.9, -.5, 9.4, 1.6), (1.9, -.3, 10.4, 1.7), (.9, 1.3, 8., 1.5), (-1., 1.4, 7., 1.4), (.2, -2., 7.2, 1.5), (-2.9, .6, 5.4, 1.1), (3., .9, 6., 1.1)): lathe(c+(u, v, h-.4), [(.1, 0), (r*.8, l*.12), (r, l*.28), (r*.72, l*.52), (r*.34, l*.78), (.04, l)], GLASS, 9, squash=.8); glow(1.)
    lamps.append((c+(3., -4., h+10.), -4.2e4)); G.name('fire wood'); ax = flat_ax(1.5); k = 0
    for row, m in enumerate((4, 3, 2)):
        for j in range(m): q = P(DX-DW+8.4, DY-37, z+2.5+row*2.5)+ax[1]*((j-(m-1)/2)*2.95); lathe(q-ax[0]*6.4+ax[0]*R.uniform(-.8, .8), [(0, 0), (1.42, 0), (1.5, .3), (1.5, 12.5), (1.42, 12.8), (0, 12.8)], WOOD, 8, ax[0], R.uniform(.25, .75), R.uniform(.85, 1.))
def signpost():                                                                                                      # where the track splits for everybody who has never been here: into the mountain, or back to the desert
    G.name('signpost'); x, y = SIGNPOST; z = surf_(x, y); beam(P(x, y, z-4), P(x+.6, y, z+30), 2.5, 2.5, tone=.45); boxes(P(x+.6, y, z+30.4), I3, (1.7, 1.7, .6), WOOD, .3, .7)
    for h, sd, l, t in ((24.5, -1, 12.5, .06), (18., 1, 9.5, -.05)):
        ax = np.array([(math.cos(t), 0, math.sin(t)), (0, -1, 0), (-math.sin(t), 0, math.cos(t))]); c = P(x+.5+(-3. if sd < 0 else -1.), y+1.9, z+h); boxes(c, ax, (l/2, .55, 2.5), WOOD, .25, .72); tip = c+ax[0]*sd*(l/2+2.6); e = [c+ax[0]*sd*l/2+ax[2]*q+ax[1]*w for q in (2.5, -2.5) for w in (.5, -.5)]; a, b = tip+ax[1]*.5, tip-ax[1]*.5
        t_ = [(e[0], e[2], a), (e[1], b, e[3]), (e[0], a, b), (e[0], b, e[1]), (e[2], e[3], b), (e[2], b, a)]; G.add([q if sd < 0 else q[::-1] for q in t_], WOOD, (.72, .3, .5))
        for q in (-.3, .05, .34): boxes(c+ax[0]*l*q+ax[1]*.62, ax, (l*.10, .08, .42), IRON, .03, .2)                       # burnt-in letters
        [boxes(P(x+.5+a_, y+2.6, z+h+b_), I3, (.4, .3, .4), IRON, .1, .8) for a_, b_ in ((-.6, 1.), (.5, -1.))]
    for k in range(6): a = k*1.05+R.uniform(-.2, .2); q = Pile(); q.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(a)*3.1, y+math.sin(a)*2.7, z-.8), R.uniform(1.5, 2.5), .4); G.add(q.t[0], q.k[0], q.s[0])
def boulders():
    for k, (x, y, r) in enumerate(BOULDERS):
        G.name('boulder %d' % k); reseed(71+k*3); z = surf_(x, y); q = Pile(); q.put(FAM[1][1][3+k*5], P(x, y, z-r*.20), r*1.02, .12); q.put(FAM[0][1][6+k], P(x+r*.50, y+r*.34, z-r*.2), r*.46, .2); q.put(BARE[9+k], P(x-r*.72, y+r*.55, z-.8), r*.24, .4); q.put(BARE[3+k], P(x+r*.15, y+r*.84, z-.6), r*.18, .4); [G.add(a, b, c) for a, b, c in zip(q.t, q.k, q.s)]

# ---- what grows.  Every leaf and every blade is one triangle; its last corner is its tip.  The second of the three shades says how far the wind can move that tip (0 to 1), the third is above .66 for petals
class Leaves:
    def __init__(s): s.t, s.s = [], []
    def add(s, t, tone, tip, hue=.5): t = np.asarray(t, float).reshape(-1, 3, 3); n = len(t); s.t.append(t); s.s.append(np.column_stack([np.broadcast_to(tone, n), np.broadcast_to(tip, n), np.broadcast_to(hue, n)]))
    def done(s): s.t and G.add(np.concatenate(s.t), LEAF, np.concatenate(s.s)); s.t, s.s = [], []
GROWN = Leaves()
def leaves(c, d, size, tone, tip):                                                                                    # leaves at the places c that look along d
    n = len(c); d = d/np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, R.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.cross(s, d); u *= np.where(u[:, 2:] > .35, -1, 1); s = np.cross(d, u)*-1; w = (size*R.uniform(.75, 1.25, n))[:, None]
    t = np.stack([c-s*w*.42-u*w*.35, c+s*w*.42-u*w*.35, c+u*w*.85+d*w*.15], 1); f = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); t[(f*d).sum(1) < 0] = t[(f*d).sum(1) < 0][:, [1, 0, 2]]; GROWN.add(t, tone, tip)
def bush(x, y, r, h):
    z = surf_(x, y); n = int(64*r*(.6+h/12)); a, e = R.uniform(0, 2*math.pi, n), np.arcsin(R.uniform(.02, 1, n)); d = np.column_stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); lump = 1+.22*np.sin(a*3+r)*np.cos(e*4)+R.normal(0, .05, n); q = P(x, y, z-.6)
    leaves(q+d*[r*.72, r*.72, h*.72], d+(0, 0, .2), np.full(n, 2.2), .05, .10); leaves(q+d*[r, r, h]*lump[:, None], d+(0, 0, .25)+R.normal(0, .25, (n, 3)), np.full(n, 1.45), np.clip(.12+.40*d[:, 2]+R.normal(0, .14, n), 0, 1), .26+.30*d[:, 2])
def strand(x, y, z, long):                                                                                           # ivy that hangs down a wall
    n = int(long/1.15); t = np.arange(n)/max(n-1, 1); a = R.uniform(0, 6.3); c = np.column_stack([x-OX+1.5*np.sin(t*4+a)+R.uniform(-.9, .9, n), OY-y+R.uniform(-.35, .1, n)-.5, z-t*long]); leaves(c, np.column_stack([R.normal(0, .35, n), np.full(n, -1.), R.uniform(.1, .7, n)]), 1.9*(1-.45*t), np.clip(.55-.3*t+R.normal(0, .14, n), 0, 1), .30+.25*t)
def ivy():
    G.name('ivy'); reseed(640); z = float(at('ground', DX, DY+6))+DH+13.5
    for x in np.r_[np.linspace(DX-36, DX-15, 9), np.linspace(DX+20, DX+36, 7)]: k = min(abs(x-(DX-36)), abs(x-(DX+36))); strand(x+R.uniform(-1, 1), DY+9.2, z+R.uniform(-.6, .3), max(4, R.uniform(.5, 1.)*(34-k*1.5)))
    n = 260; x = np.r_[R.uniform(DX-38, DX-12, 170), R.uniform(DX+17, DX+38, 90)]; leaves(np.column_stack([x-OX, OY-DY-R.uniform(-5, 9.5, n), z+.8+R.uniform(0, 1.2, n)]), np.column_stack([R.normal(0, .4, n), R.uniform(-.8, 0, n), np.full(n, 1.)]), np.full(n, 2.1), R.uniform(.3, .9, n), .35)      # and lies on top of the stone it hangs from
    GROWN.done()
def bushes():
    G.name('bushes'); reseed(650); W = np.array([(x*16+8, y*16+8, snow_ways_height(x, y)) for x, y, *_ in TILES], float); put = []; X0, Y0, X1, Y1 = AREA
    for _ in range(5000):
        x, y = R.uniform(X0+20, X1-20), R.uniform(Y0+30, Y1-30); off = float(at('offall', x, y))
        if off < 11 or at('rock', x, y) or len(put) > 54: continue
        near = any(at('rock', x+math.cos(a)*9, y+math.sin(a)*9) for a in np.arange(8)*math.pi/4)
        if not near and R.random() > .10: continue
        r = R.uniform(4., 8.5); h = r*R.uniform(.85, 1.25); g = [float(at('ground', x+math.cos(a)*r, y+math.sin(a)*r)) for a in np.arange(8)*math.pi/4]
        if off < r+9 or max(g)-min(g) > 7 or trail(x, y) > 0 or any((x-a)**2+(y-b)**2 < (r+c)**2*.7 for a, b, c in put) or hides(x, y, h, W): continue
        put.append((x, y, r)); bush(x, y, r, h)
    GROWN.done(); print('bushes', len(put))
def snow_ways_height(x, y): return float(lane(x, y, False)[1](y*16+8))
def things():
    doorway_(); guards_fire(); signpost(); boulders(); ivy(); bushes()

def green(X, Y, top, rock):                                                                                          # called when the ground is finished (top = how high it lies)
    reseed(611); G.name('grass'); x0, y0, x1, y1 = AREA; near_rock = widest((rock > 0).astype(float), 7, np.maximum) > 0; gy, gx = np.gradient(top); steep = widest(np.hypot(gx, gy), 2, np.maximum)
    def spots(s): a, b = np.meshgrid(np.arange(x0+6, x1-6, s), np.arange(y0+6, y1-6, s)); return (a+R.uniform(-.5, .5, a.shape)*s).ravel(), (b+R.uniform(-.5, .5, b.shape)*s).ravel()
    def look_(x, y): i, j = (y-y0).astype(int), (x-x0).astype(int); return top[i, j], (rock[i, j] == 0) & (steep[i, j] < 1.1), near_rock[i, j]
    for s, lo, hi, K in ((2.7, 0, 150, 7), (4.6, 150, 420, 6)):
        x, y = spots(s); f = at('far', x, y); ok = (f >= lo) & (f < hi); x, y = x[ok], y[ok]; z, ok, close = look_(x, y); thick = fbm(x*.030, y*.030, 612); ok &= R.random(len(x)) < (1-trail(x, y)*1.05)**1.5*(.62+.5*thick); ok &= ~((np.abs(x-DX) < DW+12) & (y < DY+12) & (y > DY-DD-8)); ok &= ~solid_built(x, y, -2.5)
        x, y, z, close, thick = (q[ok] for q in (x, y, z, close, thick)); off = at('offall', x, y); h = np.where(off > 3, 3.4+4.2*thick, 2.2+2.4*thick)*np.where(close, 1.35, 1)*R.uniform(.75, 1.2, len(x))*(1 if s < 3 else 1.25); n = len(x)
        a = np.repeat(np.column_stack([x-OX, OY-y, z-.5]), K, 0)+np.column_stack([R.normal(0, s*.33, n*K), R.normal(0, s*.33, n*K), np.zeros(n*K)]); H = np.repeat(h, K)*R.uniform(.55, 1.15, n*K)+.5; w = (.24+.045*H)*R.uniform(.8, 1.25, n*K)*(1 if s < 3 else 1.5); lean = np.column_stack([R.normal(0, .34, n*K)*H, R.normal(-.08, .22, n*K)*H, H]); side = np.column_stack([w, R.normal(0, .25, n*K)*w, np.zeros(n*K)])
        GROWN.add(np.stack([a-side, a+side, a+lean], 1), np.clip(np.repeat(.25+.55*thick, K)+R.normal(0, .17, n*K), 0, 1), np.clip(H/7.5, .15, 1)); print('grass', n, 'tufts')
    x, y = spots(17.); ok = (at('far', x, y) < 170) & (R.random(len(x)) < .62) & (trail(x, y) < .12); x, y = x[ok], y[ok]; z, ok, _ = look_(x, y); ok &= ~solid_built(x, y, 1) & ~((np.abs(x-DX) < DW+12) & (y < DY+16) & (y > DY-DD-8))      # here and there a tall tuft
    for a, b, c, o in zip(x[ok], y[ok], z[ok], at('offall', x[ok], y[ok])):
        m = R.integers(13, 20); h = R.uniform(5.5, 9.5)*(1 if o > 4 else .68); t = R.uniform(0, 6.3, m); q = np.column_stack([a-OX+np.cos(t)*1.5*R.random(m), OY-b+np.sin(t)*1.1*R.random(m), np.full(m, c-.5)]); H = h*R.uniform(.6, 1.1, m); w = .42+.02*H; out_ = R.uniform(.15, .75, m); lean = np.column_stack([np.cos(t)*H*out_, np.sin(t)*H*out_*.7, H*(1.05-.35*out_)]); side = np.column_stack([w, 0*w, 0*w]); GROWN.add(np.stack([q-side, q+side, q+lean], 1), np.clip(.55+R.normal(0, .2, m), 0, 1), np.clip(H/8, .2, 1))
    for k in range(20):                                                                                              # a few flowers, always some of one kind together
        for _ in range(60):
            cx, cy = R.uniform(150, 440), R.uniform(128, 300)
            if trail(cx, cy) == 0 and look_(np.array([cx]), np.array([cy]))[1][0]: break
        hue, n = (.9, .8, .9, .7)[k % 4], R.integers(5, 13); x, y = cx+R.normal(0, 7, n), cy+R.normal(0, 5, n); z, ok, _ = look_(x, y); ok &= trail(x, y) < .1
        for a, b, c in zip(x[ok], y[ok], z[ok]):
            h = R.uniform(3., 4.8); q = P(a, b, c); GROWN.add([(q-(.22, 0, 0), q+(.22, 0, 0), q+(0, 0, h))], .4, .2); o = q+(0, 0, h); m = 5; t = R.uniform(0, 6.3)+np.arange(m)*2*math.pi/m; r = R.uniform(.85, 1.2); e = lambda u, r: o+np.column_stack([np.cos(u)*r, np.sin(u)*r*.75-.15*r, .45*r+.35*np.sin(u)*r]); GROWN.add(np.stack([e(t-.55, r*.8), e(t+.55, r*.8), np.repeat(o[None], m, 0)+(0, 0, .1)], 1), .6, .25, hue)
    GROWN.done()

def finish(rec, tri, kind, shade, own, names):                                                                       # the last touch before the file is written: how trodden the turf is, which corner of a blade is its tip, and light as on a soft surface
    k = np.nonzero(kind == SNOW)[0]; c = tri[k].mean(1); rec['s'][:, 1].reshape(-1, 3)[k] = np.round(trail(c[:, 0]+OX, OY-c[:, 1])*255).astype('u1')[:, None]
    k = np.nonzero(kind == LEAF)[0]; grass = own[k] == names.index('grass'); tip = np.clip(shade[k, 1], 0, 1); s = np.column_stack([tip*np.where(grass, 0, .72)]*2+[tip]); s[shade[k, 2] > .66] = tip[shade[k, 2] > .66][:, None]; rec['s'][:, 1].reshape(-1, 3)[k] = np.round(s*255).astype('u1')
    n = np.cross(tri[k, 1]-tri[k, 0], tri[k, 2]-tri[k, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; n = np.where(grass[:, None], n*(.35, .35, .35)+(0, 0, 1.), n*.8+(0, 0, .45)); n /= np.linalg.norm(n, axis=1)[:, None]; q = rec['n'].reshape(-1, 3, 4); q[k, :, :3] = np.round(n*127).astype('i1')[:, None]
