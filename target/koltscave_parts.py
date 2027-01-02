"""What stands in the seven caves inside Mount Kolts (maps 335 to 341, see kolts_ground.py): mouths with the same frames of old timber as outside, steps of logs and earth, plank ways, holes ringed with round stones, a cold camp.  Sizes are real, 15 units are one metre.  mine_scene.py loads this for all of them."""
from south_kit import *; from kolts_frame import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

# ---- the passage behind an opening: a rough tube, so that nobody looks past it into nothing
def bore(x, y, z, w, h, deep, seed, dark, lid=99):                                                                            # w: half its width; dark: nothing can be seen at its end
    t = np.linspace(0, math.pi, 19); u, up = np.sign(-np.cos(t))*np.abs(np.cos(t))**.55*w, np.abs(np.sin(t))**.5*h-3; rows = []
    for i, v in enumerate(np.linspace(-4.5, -deep, 11)): rough = (fbm(up*.11+seed, np.full(len(t), v*.13)+t, 210)-.5)*5; bend = 8*max(-v-22, 0)/30*(1 if seed % 2 else -1); rows.append(np.stack([x-OX+bend+u*(1.06+rough*.03), np.full(len(t), OY-y-v), z+up+rough*.5], 1))
    q = np.stack(rows); q[..., 2] = np.minimum(q[..., 2], z+lid-6); n = np.cross(q[1, 2]-q[0, 2], q[0, 3]-q[0, 2]); q = q[:, ::-1] if n[0] < 0 else q; sheet(q[:5], STONE, tone=.35); sheet(q[4:], IRON if dark else STONE, tone=0 if dark else .3)
    e = q[-1]; c = e.mean(0); f = np.stack([np.broadcast_to(c, e[1:].shape), e[:-1], e[1:]], 1); f = f[:, ::-1] if np.cross(f[3, 1]-f[3, 0], f[3, 2]-f[3, 0])[1] > 0 else f; G.add(f, IRON if dark else STONE, (0, 0, .5))
def daylight(n, seed):                                                                                                # an opening to the mountainside: what comes in through it is the day
    x, y, _, w, h, deep = MOUTHS[n]; z = float(mouth_z(n, y)); G.name('mouths'); frame(x, y, z, w/2, h, [-3.5, -25.]); bore(x, y, z, w/2+3.5, h+2, deep, seed, False)
    snug(x, y, z, w/2, h, 99, lambda a, b: float(at('allways', a, b)), group='mouth rock', keep=10); return [(P(x, y-25, z+25), 7.5e4), (P(x, y+25, z+9), 7.e3)]      # and what the lit ground throws back onto the frame
# ---- a hole that somebody has set with round stones
def round_stone(c, r, tone, kind=PAVING):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.); v = np.array([q.co[:] for q in bm.verts]); f = np.array([[q.index for q in p.verts] for p in bm.faces]); bm.free(); s = R.uniform(0, 90); d = 1+.34*(fbm(v[:, 0]*1.1+s, v[:, 1]*1.1+v[:, 2]*1.7, 300)-.5); G.add(((v*d[:, None])*r @ flat_ax(R.uniform(0, 6.3)).T+np.asarray(c))[f], kind, (tone, 0, R.random()))
def ring(n, seed):
    x, y, _, w, h, deep = MOUTHS[n]; z = float(mouth_z(n, y)); w = w/2+3.3; top = h+1.5; lid = LIDS.get(n, 99); G.name('hole'); bore(x, y, z, w+1, h+3, deep, seed, True, lid); g = np.stack([np.stack([P(x+u, y-v, z+.9) for u in (-w-3, 0, w+3)]) for v in (5, 9, 14, deep)]); [sheet(g[i:i+2], IRON, tone=.1-.05*i) for i in range(3)];      # it leads into the dark
    arc = lambda e, t: np.stack([x-OX-np.sign(np.cos(t))*np.abs(np.cos(t))**.8*(w+e), np.full(np.shape(t), OY-y+3.4), z-1+np.abs(np.sin(t))**.72*(top+e)], -1); t = np.linspace(0, math.pi, 161); p = arc(0, t); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.stack([arc(e, t[::4])+(0, d, 0) for e, d in ((-1.5, 1), (4, 2.), (11, 4), (20, 7))]); q[..., 2] = np.minimum(q[..., 2], z+lid); q = q if np.cross(q[1, 20]-q[0, 20], q[0, 21]-q[0, 20])[1] < 0 else q[:, ::-1]; G.name('hole rock'); sheet(q, STONE, tone=.35)                    # the rock the stones are let into
    G.name('round stones'); m = round(s[-1]/7.1)
    for j in range(m): k = (j+.5)/m*s[-1]; c = np.array([np.interp(k, s, p[:, i]) for i in range(3)]); round_stone(c+(0, R.uniform(-.5, .5), 0), np.array((1, .92, 1))*s[-1]/m*.5*R.uniform(1.0, 1.13), R.uniform(.35, .9))
    if n in LIDS: u, v = np.meshgrid(np.arange(x-w-8, x+w+13, 2), np.arange(y-deep-6, y-5, 2)); f = float(at('ground', x, y-deep-10)); G.name('ground over the passage'); earth(u, v, np.full(u.shape, f), ((np.min([at('ground', u+a, v+b) for a in (-4, 0, 4) for b in (-4, 0, 4)], axis=0) < f-5) & ((np.abs(u-x) < w+4) | (at('inrock', u, v) > .5)))[:-1, :-1])
    snug(x, y-1, z, w+2.2, (top+.2)/.8, lid, lambda a, b: float(at('allways', a, b)), group='hole rock', keep=10)

# ---- ledges, and ways out towards us: logs let into the earth as steps, rock beside them, a roof of logs where they go under the mountain
def beside(x, y0, y1, zz, half, tall=(7, 12)):                                                                        # stones tight against both sides of a flight
    for sd in (-1, 1):
        y = y0
        while y < y1: r = R.uniform(4.2, 5.8); q = Pile(); q.put(FAMILIES[0][1][R.integers(0, 16)], P(x, y+r*.8, zz(y+r)), r, .08); v = q.t[0]; e = (v[..., 0]-(x-OX))*sd; v[..., 0] += sd*(half+.3-e.min()); v[..., 2] += zz(y+r*.8)+R.uniform(*tall)-v[..., 2].max(); G.add(v, q.k[0], q.s[0]); y += r*1.25
def ledge(x0, y0, x1, y1, a, b):                                                                                      # a step of rock between two floors, or only a low row of stones: nobody gets across, and one sees why
    L = math.hypot(x1-x0, y1-y0); d = np.array((x1-x0, y1-y0))/L; n = max(2, round(L/(4.4+.1*b))+1); G.name('ledge')
    for i in range(n):
        x, y = x0+d[0]*L*i/(n-1), y0+d[1]*L*i/(n-1)+R.uniform(-.6, .6); z = [float(at('ground', x+s*d[1]*7, y-s*d[0]*7)) for s in (-1, 1)]; top, low = max(z)+R.uniform(a, b)*(1 if i % 3 else .72), min(z)
        while top > low+2: q = FAMILIES[0][1][R.integers(0, 16)]; r = R.uniform(4.3, 5.4)+.09*b; p = Pile(); t = q[0]*((.8, 1, 1.25) if abs(d[1]) > .5 else (1, .8, 1.1)); p.put((t, *q[1:]), P(x+R.uniform(-.5, .5), y, top-r*t[..., 2].max()), r, .05); G.add(p.t[0], p.k[0], p.s[0]); top -= R.uniform(5.5, 7)
class Down(Out):
    def __init__(s, n): super().__init__(n); s.gate += globals().get('LONG', {}).get(n, 0)                              # where the rock closes over the steps: further out when somebody arrives far down on them
    def inside(s, x, y, z): return super().inside(x, y, z) & ((y < s.gate+40) | (z > s.z+(.669*(y-s.gate+4))/.743) & (z > 30))      # the passage ends where nobody sees it any more; from there on there is rock again
    def cover(s, low):                                                                                               # rock over the passage, as far as anybody can see, and in one piece with the rock beside it
        had = len(BIG.t); super().cover(low); far_ = s.gate+44
        for t in BIG.t[had:]: c = t.mean((0, 1)); t[..., 2] -= 900*(OY-c[1] > far_+9*math.sin((c[0]+OX)*.13))
        top = lambda y: min(s.z+.9*(y-s.gate)+.5, 75.)                                                                # as high as it may be without hiding the steps, and under it nothing shines through
        q = np.stack([np.stack([P(s.x+u, y, top(y)-9) for u in np.linspace(-34, 34, 9)]) for y in np.arange(s.gate+5, s.gate+165, 8.)]); G.name('way out rock'); sheet(q, STONE, tone=.1); sheet(q[::-1], STONE, tone=.1)
        for y in np.arange(s.gate+6, s.gate+160, 5.2):
            for u in np.arange(-27, 28, 7.): t = low[R.integers(0, len(low))]; r = R.uniform(5.5, 7.5); y_ = y+R.uniform(-1.5, 1.5); BIG.put(t, P(s.x+u+R.uniform(-1.5, 1.5), y_, top(y_-r)-R.uniform(.2, 2.6)-r*t[0][..., 2].max()), r, .06)
    def build(s):
        x, W_, n, d = s.x, 11.+s.wide, 12+round((s.gate-s.y-58)/8.4), 8.4; h = s.s*d; zg = s.zz(s.gate); G.name('way out')
        for j in range(n):
            y, z = s.y+(j+.5)*d, s.z-(j+.5)*h; e = -W_-1
            while e < W_+.5: f = e+R.uniform(7, 12); f = W_+1 if f > W_-4 else f; boxes(P(x+(e+f)/2, y, z-3+R.uniform(-.15, .1)), I3, ((f-e)/2+.1, d/2+.5, 3.), COBBLE, .5, R.uniform(.35, .7)); e = f
            a, b = P(x-W_-1, y+d/2-.5+R.uniform(-.3, .3), z-1.1), P(x+W_+1, y+d/2-.5+R.uniform(-.3, .3), z-1.1+R.uniform(-.25, .25)); log(a, b, 1.3, R.uniform(.2, .6)); [beam(a+(b-a)*t+(0, -1.9, -4), a+(b-a)*t+(0, -1.7, 1.5), 1.1, 1.1, tone=.25) for t in (.16, .84)]
        frame(x, s.gate+3.5, zg, W_+3.2, 43., [-3.5], group='way out'); boxes(P(x, s.y-3.4, s.z-2.2), I3, (W_+2.5, 4.4, 2.2), COBBLE, .5, .5); G.t[-1][..., 2] -= .5
        for k in range(7): y = s.gate+3.6+k*3.55; z = s.zz(y)+39.2; log(P(x-W_-7-R.uniform(0, 2.5), y, z+R.uniform(-.2, .2)), P(x+W_+7+R.uniform(0, 2.5), y+R.uniform(-.3, .3), z+R.uniform(-.2, .2)), 1.75, R.uniform(.1, .6))
        ys = np.arange(s.gate+2, s.gate+48, 8.)
        for sd in (-1, 1): q = np.stack([np.stack([P(x+sd*(W_+4.5+2*(fbm(np.float64(y*.1), np.float64(k*.15), 41)-.5)), y, s.zz(y)+k) for k in np.arange(-5, 42, 6.5)]) for y in ys]); sheet(q if sd > 0 else q[:, ::-1], STONE, tone=.35)
        q = np.stack([np.stack([P(x+u, s.gate+46, s.zz(s.gate+46)+k) for u in np.linspace(-W_-9, W_+9, 7)]) for k in np.arange(-8, 52, 8.)]); sheet(q, STONE, tone=.2); sheet(q[::-1], STONE, tone=.2)
        G.name('way out rock'); beside(x, s.y+1, s.gate+2, s.zz, W_+.6); beside(x, s.gate-6, s.gate+12, s.zz, W_+5.2, (40, 44)); return [(P(x, s.gate+24, s.zz(s.gate+24)+22), 9.e4), (P(x, s.y+28, s.zz(s.y+28)+30), 1.1e4)]
WAYS = {n: Down(n) for n in OUTS}

# ---- light: lanterns on posts of round wood, and what is left of a fire
def lamp_post(x, y, side, power, h):
    z = here(x, y); G.name('posts'); a, b = P(x, y, z-2), P(x+R.uniform(-.6, .6), y, z+h); log(a, b, 1.55, .35); log(P(x-side*3, y+.3, z+h-3.6), P(x+side*8, y+.3, z+h-2.6), 1., .55); log(P(x, y, z+h-9), P(x+side*4.8, y, z+h-3.8), .75, .3); coil(a+(b-a)*(1-3.2/(h+2)), unit(b-a), 1.9, 4); hang(P(x+side*6.3, y+.3, z+h-10.6), power, 3.8)
    for k in range(6): t = k*1.05+R.uniform(-.3, .3); BIG.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(t)*3.1, y+math.sin(t)*2.6, z-.7), R.uniform(1.7, 2.7), .4)
def camp(x, y, power):                                                                                                # a ring of stones, charred wood and embers that somebody has left not long ago, a log to sit on
    z = here(x, y); c = P(x, y, z); G.name('camp'); lathe(c, [(0, .95), (4.6, .8), (6.6, .25), (7.2, -.6)], IRON, 20, tone=.15)
    for k in range(10): t = k*.628+R.uniform(-.09, .09); BIG.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(t)*7.8, y+math.sin(t)*7.2, z-.8), R.uniform(2.5, 3.3), .35)
    for a, b, r in (((-4.6, .8, 1.2), (3.6, -1., 2.9), .95), ((3.9, 2.4, 1.1), (-2., -2.2, 3.), .85), ((-.8, -4.4, 1.2), (.9, 3.2, 3.1), .8)): lathe(c+np.array(a), [(0, 0), (r, 0), (r*.85, np.linalg.norm(np.subtract(b, a))), (0, np.linalg.norm(np.subtract(b, a)))], IRON, 9, np.subtract(b, a), .2)
    G.name('embers'); t, r = R.uniform(0, 6.3, 60), R.uniform(0, 1, 60)**.6*3.8; boxes(c+np.stack([np.cos(t)*r, np.sin(t)*r, 1.15+R.uniform(-.2, .5, 60)+(3.8-r)*.18], 1), I3, (.55, .5, .42), GLASS, .15); glow(.3); lamps.append((c+(0, 0, 10.5), power))
    G.name('camp'); log(P(x-17, y+5.5, z+1.9), P(x-12.4, y-9, z+1.9), 2.3, .45)
def dry_tree(x, y, z, h, way):                                                                                        # a bare branch that has stood here for longer than the planks
    G.name('dry branches')
    def grow(a, d, l, r, k):
        b = a+d*l; lathe(a, [(0, 0), (r, 0), (r*.72, l), (0, l)], WOOD, 7, d, R.uniform(.75, .95))
        if k: [grow(a+d*l*t, unit(d+np.array((way*R.uniform(-.2, .9), R.uniform(-.3, .3), R.uniform(-.1, .5)))*q), l*R.uniform(.5, .72), r*.66, k-1) for t, q in ((.5, -1.), (.78, 1.), (1., .55))]
    grow(P(x, y, z-2), unit((way*.22, 0, 1.)), h*.5, .95, 3)
# ---- plank ways: a rope only where one could fall, none where somebody steps off
def walkway(i):
    x0, y0, x1, y1, how, za, zb = BRIDGES[i]; r = int((y0+y1)/2//16); L = x1-x0; gaps = []
    for sd, o in ((1, r-1), (-1, r+1)):
        b = sorted((X(c)-x0-1, X(c)-x0+17) for c in range(COL, COL+COLS) if x0-4 < X(c)+8 < x1+4 and (c, o) in SET and abs(KIND[c, o][1](Y(o)+(15 if sd > 0 else 1))-za) < 9); m = []
        for a, e in b: m = m[:-1]+[(m[-1][0], e)] if m and a <= m[-1][1]+1 else m+[(a, e)]
        if sd > 0 and min(float(at('offdeep', x0+L*t, y0-9)) for t in (.3, .7)) > 2: m = [(-999, 999)]      # rock behind it
        gaps += [(a if a > 4 else -999, e if e < L-4 else 999, sd) for a, e in m]
    broken = any(x0 == q[0] and y0 == q[1] for q in BROKEN); G.name('bridge %d' % (i+1)); bridge(x0, y0, x1, y1, how, za, zb, [(-999, 999, 1), (-999, 999, -1)] if broken else gaps)
    if not broken: return
    for k, (v, l, drop) in enumerate(((-5.6, 7., .5), (-1.4, 3.6, .9), (3., 9., .35), (6.6, 5., 1.25))): a = P(x1-2, (y0+y1)/2-v, za-.8); beam(a, a+np.array((math.cos(drop), 0, -math.sin(drop)))*l, 3.2, 1.1, tone=R.uniform(.5, .9))       # what is left of the next boards, and of the rope
    p = P(x1-5, y1+2, za); beam(p-(0, 0, 4.6), p+(.5, 0, 14.6), 1.7, 1.7, tone=.5); rope(p+(0, 0, 13), p+(4.5, 0, -14), -1.2, .5)

def gangway(x0, y0, x1, y1, za, zb):                                                                                  # a bridge of boards laid slantwise from the end of one plank way onto the next, with battens against slipping
    d_ = np.array((x1-x0, y1-y0))/math.hypot(x1-x0, y1-y0); e = 6.; a, b = P(x0+d_[0]*e, y0+d_[1]*e, za+.75), P(x1-d_[0]*e, y1-d_[1]*e, zb+.75); L = float(np.linalg.norm(b-a)); d = (b-a)/L; w = unit(np.cross((0, 0, 1.), d)); up = np.cross(d, w); G.name('gangway')
    for k, v in enumerate((-6.9, -2.3, 2.3, 6.9)): s = R.uniform(-1.6, 1.6); boxes((a+b)/2+w*(v+R.uniform(-.15, .15))+d*s, np.stack([d, w, up]), (L/2+2.2, 2.16, .55), WOOD, .18, R.uniform(.45, .95))
    for t in np.arange(3.2, L-1, 5.6): boxes(a+d*t+up*.95, np.stack([w, d, up]), (8.6+R.uniform(-.5, .4), .75, .45), WOOD, .15, R.uniform(.3, .6))
    for v in (-4.6, 4.6): beam(a+w*v+d*9-up*1.9, b+w*v-d*9-up*1.9, 2.2, 2.6, tone=.25)
def things():
    day = [q for i, n in enumerate(DAYS) for q in daylight(n, 3+i)]; [ring(n, 7+i) for i, n in enumerate(HOLES)]
    for c, a, b, zt, zb in STAIRS:                                                                                    # earth beside the boards, as high as the floor there
        G.name('flanks')
        for sd in (-1, 1):
            for y in np.arange(a+1, b-1, 4.):
                x = X(c)+8+sd*9.7; g = float(at('ground', x+sd*4, y)); z = float(ramp(y+2, a, zt, b, zb))
                if at('land', x+sd*4, y) and g > z-1.5: boxes(P(x+sd*1.4, y+2, g-7), I3, (2.5, 2.1, 6.75+R.uniform(-.15, .1)), COBBLE, .3, .5)
    for c, a, b, zt, zb in STAIRS:                                                                                    # stones beside the upper end of a flight, where it leaves the floor
        if not any(x0-4 < X(c)+8 < x1+4 and abs(a-y1) < 9 for x0, y0, x1, y1, *_ in BRIDGES): G.name('footing'); [BIG.put(FAMILIES[0][1][R.integers(0, 16)], P(X(c)+8+sd*13.2, a+5+j*7, ramp(a+5+j*7, a, zt, b, zb)-8), R.uniform(3.8, 4.4), .05) for sd in (-1, 1) for j in range(2)]
    for i, q in enumerate(STAIRS): G.name('stairs %d' % (i+1)); stairs(*q, foot=WOOD if any(a-4 < X(q[0])+8 < c+4 and abs(b-q[2]) < 9 for a, b, c, *_ in BRIDGES) else COBBLE)
    for i in range(len(BRIDGES)): walkway(i)
    for q in GANGS: gangway(*q)
    for i, (c, r) in enumerate(CHESTS): G.name('chest %d' % (i+1)); x, y = X(c)+8, Y(r)+7; strongbox(x, y, here(x, y), 2*i+1, 2*i+2)
    for q in LEDGES: ledge(*q)
    for how, *q in LIGHTS: (lamp_post if how == 'post' else camp)(*q)
    for g in WAYS.values(): day += g.build()
    for q in globals().get('TWIGS', []): dry_tree(*q)
    G.name('dripstones')
    for x, y, n, size, *z in SPIKES:
        if z: drip_stone(x, y, z[0], size, size*.085+2)
        else: drip_stones(x, y, n, size)
    if BEAM: day.append((P(BEAM[3], BEAM[4]+4, BEAM[5]+13), 1.1e4))                                                  # the day that the floor throws back where it falls through the crack
    lamps.extend(day)
def pit(flat_): pass

# ---- where no rock may be
def blocked(x, y, z):
    b = np.zeros(len(x), bool)
    for m, (_, _, _, w, h, deep) in MOUTHS.items(): u, v = mouth_uv(m, x, y); g = np.array([mouth_z(m, q) for q in y]); b |= (np.abs(u) < w/2+3) & (v <= -4) & (v > -deep) & (z > g-.8) & (z < g+h-(4 if m in LIDS else -1)) | (np.abs(u) < w/2+(12 if m in DAYS else 15)) & (v < 9) & (v > -4) & (z > g-.8) & (z < g+h+8)
    for g in WAYS.values(): b |= g.inside(x, y, z)
    for c, a, e, zt, zb in STAIRS: b |= (np.abs(x-X(c)-8) < 12.6) & (y > a-5) & (y < e+5) & (z > np.interp(y, [a, e], [zt, zb])-1.5)               # nor over a flight and its rails
    return b
def door_stones(FAMS):
    low = lowstones(); had = len(BIG.t); [over(m, FAMS, low) for m in MOUTHS if m not in LIDS]
    for t in BIG.t[had:]: c = t.mean((0, 1)); t[..., 2] -= 900*(float(at('allways', c[0]+OX, OY-c[1])) < np.ptp(t[..., 0])/2+9)                                       # not over the heads of those who pass beside it
    for m, lid in LIDS.items():                                                                                      # a flat roof of stone over a passage that runs under the floor behind it
        x, y, _, w, h, deep = MOUTHS[m]; z = float(mouth_z(m, y))
        for v in np.arange(6, deep+4, 5.5):
            for u in np.arange(-w/2-6, w/2+7, 6.5): q = low[R.integers(0, len(low))]; t = (q[0]*(1, 1, .3), *q[1:]); r = R.uniform(4.9, 6.4); BIG.put(t, P(x+u+R.uniform(-1, 1), y-v, z+lid-R.uniform(.5, 1.5)-r*t[0][..., 2].max()), r, .04)
    [g.cover(low) for g in WAYS.values()]
    for c, r in ROOFED:                                                                                              # rock over a passage that nobody is meant to see
        z = KIND[c, r][1](Y(r)+8)+33 if (c, r) in KIND else 33
        for a in (1, 6, 11):
            for b in (1, 6, 11):
                for k in range(2): s = R.uniform(5., 7.5); BIG.put(FAMS[0][1][R.integers(0, 14)], P(X(c)+a+R.uniform(0, 4), Y(r)+b+R.uniform(0, 4), z+k*9+R.uniform(0, 2.5)), s, .1)
SOLID = [(x-4, y-4, x+4, y+4) if how == 'post' else (x-20, y-11, x+11, y+11) for how, x, y, *_ in LIGHTS]+[(X(c)-1, Y(r)-1, X(c)+17, Y(r)+16) for c, r in CHESTS]+[(X(c)-4, a+4, X(c)+20, b+7) for c, a, b, *_ in STAIRS]
TRACK = np.array([(-900., -900.)])
_rock = ('rocks', 'ground over the passage', 'flanks', 'footing', 'dripstones', 'floor', 'mouth rock', 'hole rock', 'way out rock', 'ledge')
MATES = [{a, b} for a in _rock+('mouths', 'hole', 'round stones', 'way out', 'dry branches') for b in _rock+('mouths', 'hole', 'round stones')]+[{'rocks', n} for n in [*('stairs %d' % (i+1) for i in range(len(STAIRS))), *('bridge %d' % (i+1) for i in range(len(BRIDGES))), 'gangway']]+[{n, 'stairs %d' % (i+1)} for i in range(len(STAIRS)) for n in ('flanks', 'footing', 'hole rock', 'bridge 1')]+[{'camp', 'embers'}, {'camp', 'footing'}, {'posts', 'footing'}]
MOVES, EASY, SMOOTH = set(), {'ledge', 'dripstones', 'mouth rock', 'hole rock', 'way out rock'}, {'round stones', 'floor', 'ground over the passage'}
RIME = -2.                                                                                                           # the brown rock of this mountain, see MOUNT in native/world.hlsl
CAST = PEOPLE
SHAFT, COLD, CLEAR = (*P(*BEAM[:3]), 9.e4, *P(*BEAM[3:6]), math.radians(BEAM[6])) if BEAM else (*P(150, 60, 330), 0., *P(104, 120, 0), math.radians(8)), 2*len(DAYS)+2*len(OUTS)+bool(BEAM), .45 if BEAM else 1.
