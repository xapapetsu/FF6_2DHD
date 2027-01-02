"""Builds a mine of Narshe (see mine_place.py): timber, bridges, rails, chests, cobbles and rock.  blender -b --factory-startup --python mine_scene.py -- <work folder> <part>   Parts: things, floor, rocks; then write and the checks ways, cuts, sight.  See mine_build.sh"""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mine_kit import *; from mine_place import *
part = sys.argv[sys.argv.index('--')+2]

# ---- timber
def stairs(c, a, b, zt, zb, foot=COBBLE):                                                                                       # worn treads between two side boards, a hand rail where nobody can step off
    x = X(c)+8; n = round((zt-zb)/3.2); d = (b-a)/n; zz = lambda y: ramp(y, a, zt, b, zb); rise = (zt-zb)/n
    for j in range(n):
        y = b-(j+.5)*d; z = zz(y); q = R.uniform(-.25, .25); y0, y1 = max(y-d/2-.1, a+.6), y+d/2-.6; boxes(P(x+q, (y0+y1)/2, z-.62), I3, (7.3, (y1-y0)/2, .6), WOOD, .18, R.uniform(.55, .8)); boxes(P(x+q*.5, y+d/2-.25, z-.66+R.uniform(-.06, .04)), I3, (7.35, .78, .70), WOOD, .3, R.uniform(.82, .96)); boxes(P(x+R.uniform(-.5, .5), y+d/2+.42, z-.42), I3, (R.uniform(4.6, 6.2), .2, .34), PLASTER, .12, R.uniform(.1, .5)); boxes(P(x, y+d/2-.75, z-rise/2-1.05), I3, (7.2, .3, rise/2+.1), WOOD, .08, .02)
    for sx in (-1, 1): beam(P(x+sx*7.9, b-1.2, zz(b-1.2)-1.8), P(x+sx*7.9, a+1.4, zz(a+1.4)-1.8), 1.1, 5.2, tone=.3)
    boxes(P(x, b+.9, zb-.35), I3, (8, 1.8, .95), foot, .35, .7); boxes(P(x, a-.6, zt-.5), I3, (8, 1.5, .8), WOOD, .3, .6)
    for sx in (-1, 1):                                                                                             # not beside a tile somebody can stand on
        y0, y1 = a+5, b-3
        for r in range(int(a//16)-1, int(b//16)+2):
            if (c+sx, r) in SET and -14 < zz(Y(r)+8)-KIND[c+sx, r][1](Y(r)+8) < 36: y1, y0 = (min(y1, Y(r)-9), y0) if Y(r)+8 > (a+b)/2 else (y1, max(y0, Y(r)+18))
        if y1-y0 < 13: continue
        rx = x+sx*10; k = max(1, round((y1-y0)/14)); u, v = P(rx, y1, zz(y1)), P(rx, y0, zz(y0)); beam(u+(0, 0, 13), v+(0, 0, 13), 1.5, 1.2, tone=.7); beam(u+(0, 0, 7), v+(0, 0, 7), .9, .95, tone=.4)
        for i in range(k+1): q = u+(v-u)*i/k; beam(q-(0, 0, 5), q+(0, 0, 14.6), 1.9, 1.9, tone=.45); boxes(q+(-sx*1., 0, -1.6), I3, (1, .5, .6), IRON, .1, .6)
def bridge(x0, y0, x1, y1, how, za, zb, gaps=()):                                                                  # loose boards on two long beams, trestles that go down into the dark, posts with ropes
    along = how == 'x'; L = (x1-x0) if along else (y1-y0); mid = (y0+y1)/2 if along else (x0+x1)/2; zz = lambda t: za+(zb-za)*t/L
    Q = lambda t, s, h=0: P(x0+t, mid-s, zz(t)+h) if along else P(mid+s, y0+t, zz(t)+h); d = unit(Q(L, 0)-Q(0, 0)); w = unit(Q(0, 1)-Q(0, 0)); up = np.cross(d, w); up = up*np.sign(up[2]); t = -.6
    while t < L+.2:
        b = min(R.uniform(3.4, 4.9), L+.6-t); a_ = R.uniform(-.035, .035); D, W_ = d*math.cos(a_)+w*math.sin(a_), w*math.cos(a_)-d*math.sin(a_); boxes(Q(t+b/2, R.uniform(-.7, .7), -.72+R.uniform(-.14, .1)), np.stack([W_, D, up]), (9.1+R.uniform(-.5, .6), b/2-.16, .7), WOOD, .22, R.uniform(.62, 1.))
        [boxes(Q(t+b/2, s+R.uniform(-.2, .2), .02), np.stack([W_, D, up]), (.28, .28, .1), IRON, .05, .8) for s in (-6.4, 6.4)]; t += b
    for s in (-6.4, 6.4): beam(Q(-3, s, -3.3), Q(L+3, s, -3.3), 2.5, 3.6, tone=.25)
    k = max(1, round(L/27)); was = G.names[G.now]
    for j in range(k+1):                                                                                           # trestles
        t = j*L/k; inner = 0 < j < k; e = t if inner else (3 if j == 0 else L-3); top = -5.2; beam(Q(e, -9.4, top-1.6), Q(e, 9.4, top-1.6), 3, 3.2, up=up, tone=.4)
        if not inner: continue
        G.name('trestles'); feet_ = []
        for s in (-1, 1):
            deepest = min(float(at('low', *(lambda p: (p[0]+OX, OY-p[1]))(Q(e, s*(8+q)))) ) for q in (0, 6)); h = max(deepest-3, -100)-zz(e); a, b = Q(e, s*7.2, top-3), Q(e, s*(7.2+min(-h, 130)*.075), h); feet_.append((a, b)); beam(a, b, 3.1, 3.1, up=d, tone=.35)
        H_ = feet_[0][0][2]-feet_[0][1][2]; n = max(1, round(H_/26))
        for i in range(n):
            u0, u1 = i/n, (i+1)/n; l, r_ = [[f[0]+(f[1]-f[0])*u for u in (u0, u1)] for f in feet_]; beam(l[1]+d*1.8, r_[1]+d*1.8, 1.6, 2.3, up=(0, 0, 1), tone=.3); beam(l[0]+d*1.8, r_[1]+d*1.8, 1.2, 1.9, tone=.45); beam(r_[0]-d*1.8, l[1]-d*1.8, 1.2, 1.9, tone=.3)
        G.name(was)
    n = max(2, round(L/20)); ts = np.linspace(2.6, L-2.6, n+1)
    for s in (-1, 1):
        ok = [not any(a < t < b and s == g for a, b, g in gaps) for t in ts]; pts = sorted([t for t, o in zip(ts, ok) if o]+[e for a, b, g in gaps if g == s for e in (a, b) if -50 < e < L+50])
        for t in pts: beam(Q(t, s*10.2, -4.6), Q(t, s*10.6, 14.8), 1.7, 1.7, up=d, tone=.5); [boxes(Q(t, s*10.6, h), np.stack([w, d, up]), (1.1, 1.1, .5), PLASTER, .2, .35) for h in (13.2, 7.2)]
        for a, b in zip(pts, pts[1:]):
            if any(g == s and a <= u+.01 and b >= v-.01 for u, v, g in gaps): continue
            rope(Q(a, s*10.6, 13.2), Q(b, s*10.6, 13.2), .9+R.uniform(0, .5)); rope(Q(a, s*10.6, 7.2), Q(b, s*10.6, 7.2), .8+R.uniform(0, .7), .5)
def way_out(c, r, z, lamp=0.):                                                                                      # steps cut into the rock that lead down and away from us, with timber over them
    x, y = X(c)+8, Y(r); k = 11; d = 8.2; h = 5.9
    for j in range(k):
        e = -11.2
        while e < 11.2-.5: f = e+R.uniform(6, 13); f = 11.2 if f > 7.5 else f; boxes(P(x+(e+f)/2, y+(j+.5)*d+.4, z-(j+1)*h-2.6+R.uniform(-.15, .15)), I3, ((f-e)/2-.1, d/2+.3, 2.7), COBBLE, .45, R.uniform(.2, .55)); boxes(P(x+(e+f)/2, y+(j+1)*d-.3, z-(j+1)*h-.35), I3, ((f-e)/2-.12, .9, .55), COBBLE, .32, R.uniform(.6, .95)); e = f
    boxes(P(x, y+.2, z-1.1), I3, (11, 1.2, 1.25), COBBLE, .4, .6)
    for j, (dy, dz) in enumerate(((5, 0), (36, -24))):
        for sd in (-1, 1): beam(P(x+sd*14.6, y+dy, z+dz-(9 if j else 6)), P(x+sd*13.6, y+dy, z+dz+33), 3.6, 3.6, up=(0, 1, 0), tone=.5-.2*j); beam(P(x+sd*13.4, y+dy, z+dz+24), P(x+sd*6, y+dy, z+dz+32.6), 1.9, 2.1, up=(0, 1, 0), tone=.4)
        beam(P(x-19, y+dy, z+dz+35), P(x+19, y+dy, z+dz+35.4), 4, 4.3, tone=.6-.2*j)
    if lamp: hang(P(x-19.5, y+8.6, z+26.4), lamp, 4.6); beam(P(x-19.5, y+2, z+34.8), P(x-19.5, y+10.2, z+34.6), 1.6, 1.6, tone=.5)
# ---- broken stones: the same tall blocks as in the moogles' cave, and flat ones for the floor
def spread(step):
    gx, gy = np.meshgrid(np.arange(-90, COLS*16+90, step), np.arange(-90, ROWS*16+90+globals().get('FRONT', 0), step*.88)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*step/2; return (gx+R.uniform(-.3, .3, gx.shape)*step).ravel(), (gy+R.uniform(-.3, .3, gy.shape)*step).ravel()
def over_ways(u, v): return np.any([(np.abs(u-X(c)-8) < 27) & (v > y) & (v < y+218) for c, y, *_ in OUTS.values()]+[np.zeros(u.shape, bool)], axis=0)      # over a way out towards us the rock is built with it
def steep(u, v, z, keep):                                                                                            # no curtain of earth hanging down beside the steps, where the ground jumps from one height to the other
    w = np.stack([z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]]); w = np.ptp(w, axis=0) > 5
    for c, a, b, zt, zb in STAIRS:
        o, y = np.abs(u[:-1, :-1]+1-X(c)-8), v[:-1, :-1]; keep = keep & ~(w & (o < 11) & (y > a-3) & (y < b+5)) & ~((o < 10.5) & (y > a+1) & (y < b+5) & (np.maximum.reduce([z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]]) > np.interp(y, [a, b], [zt, zb])+2.5))
    return keep
def earth(u, v, z, keep):                                                                                           # trodden earth instead of slabs: uneven, darker and lighter in patches
    keep = steep(u, v, z, keep); z = z-.15+1.1*(fbm(u*.07, v*.07, 400)-.5)+.5*(fbm(u*.3, v*.3, 404)-.5); q = np.stack([u-OX, OY-v, z], 2); a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; t = np.concatenate([np.stack([a, c, b], 2)[keep], np.stack([a, d, c], 2)[keep]]); m = t.mean(1); G.add(t, COBBLE, np.column_stack([np.clip(.5+1.5*(fbm(m[:, 0]*.05+50, m[:, 1]*.05+50, 410)-.5), 0, 1), np.zeros(len(t)), np.full(len(t), .5)]))
def floor():
    G.name('floor'); FLAT = [slab(q) for q in (.35, .45, .6) for _ in range(12)]; p = Pile(); x, y = spread(4.7); ok = at('land', x, y).astype(bool) | (at('inrock', x, y) < 4) & ~at('under', x, y).astype(bool) & (at('offdeep', x, y) > 6); x, y = x[ok], y[ok]
    EARTHY_ = globals().get('EARTHY')
    if EARTHY_:                                                                                                      # rock behind the rock, so that no gap between two stones opens into nothing
        u, v = np.meshgrid(np.arange(-88, COLS*16+88, 4), np.arange(-88, ROWS*16+88+globals().get('FRONT', 0), 4)); k = at('inrock', u, v) > 5; k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:] & (at('far', u, v)[1:, 1:] < 130) & ~over_ways(u, v)[1:, 1:]; q = np.stack([u-OX, OY-v, at('low', u, v)-4.], 2); G.name('bottom'); sheet(q[:, ::-1], STONE, k[:, ::-1], .2); G.name('floor')
    for a, b, z, u in zip(x, y, at('ground', x, y), at('offunder', x, y)):
        if EARTHY_ and 'SLABS' not in globals() and R.random() > .07: continue                                       # only here and there a flat stone
        r = min(R.uniform(2.7, 3.8), u/1.12)
        if r < 1.1: continue
        t, k, s = FLAT[R.integers(0, len(FLAT))]; p.put((t, k, s), P(a, b, z+R.uniform(-.35, .22)-r*.42), r, .05, COBBLE); q = p.t[-1]; q[..., 2] = np.minimum(q[..., 2], z+.42); p.s[-1][:, 0] = R.random()
    for t, k, s in zip(p.t, p.k, p.s): c = t.mean((0, 1)); G.part = 5*int(in_hole(c[0]+OX, OY-c[1])); G.add(t, k, s); G.part = 0
    xs, ys = [np.arange(-80, n*16+80, 2 if EARTHY_ else 4) for n in (COLS, ROWS)]; u, v = np.meshgrid(xs, ys); k = at('land', u, v).astype(bool) | (at('inrock', u, v) < SKIRT) & ~at('under', u, v).astype(bool) & (at('offdeep', u, v) > 6); k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:]; h_ = in_hole(u, v); h_ = h_[:-1, :-1] | h_[1:, :-1] | h_[:-1, 1:] | h_[1:, 1:]; q = np.stack([u-OX, OY-v, at('ground', u, v)-1.15], 2); earth(u, v, at('ground', u, v)-.16*np.clip(at('inrock', u, v), 0, 9)**1.6*(at('offdeep', u, v) < 9), k | (lambda w: w[:-1, :-1] & w[1:, :-1] & w[:-1, 1:] & w[1:, 1:])((at('inrock', u, v) < 6.5) & ~at('under', u, v).astype(bool))) if EARTHY_ else sheet(q, COBBLE, k & ~h_, .1); G.part = 5; sheet(q, COBBLE, k & h_, .1); G.part = 0; pit(FLAT); k = at('offdeep', u, v) < 20; k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:]; G.name('bottom'); sheet(np.stack([u-OX, OY-v, 0*u+BOTTOM], 2), STONE, k, .1); print('floor stones', len(p.t))
    if 'SLABS' in globals():                                                                                         # under a floor of boards the stone stays down
        for a, b, c, d, f in BOARDS:
            top = float(ground(f, (a+c)/2, (b+d)/2))
            for t in G.t: u, v = t[..., 0]+OX, OY-t[..., 1]; t[..., 2] = np.where((u > a+.4) & (u < c-.4) & (v > b+.4) & (v < d-.4), np.minimum(t[..., 2], top-1.4), t[..., 2])

# ---- who stands where, as boxes on the right height
SET = {(c, r) for c, r, *_ in json.load(open(out+'/lanes.json'))}; KIND = {q: lane(*q) for q in SET}; LOW, TOP_, SLOPE = 1.15, 28.5, math.tan(math.radians(16)); BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]
def setup(half=10.):
    global LANES, room, FEET
    LANES = []; FEET = np.full((ROWS*16, COLS*16), np.nan)
    for c, r in sorted(SET):
        for dx, dy in ((0, 0), (1, 0), (0, 1)):
            o = (c+dx, r+dy)
            if o not in SET: continue
            a, b = KIND[c, r], KIND[o]; Y0, Y1 = r*16+6.5, (r+dy)*16+9.5; z_ = lambda y: a[1](y) if y < r*16+16 else b[1](y)
            if abs(a[1](Y0)-(b if dx else a)[1](Y0)) > 3 or (dy and abs(a[1](r*16+16)-b[1](r*16+16)) > 3): continue
            n = 5 if dy else 1; ys = np.linspace(Y0, Y1, n+1)
            for y0, y1 in zip(ys, ys[1:]):                                                                          # short pieces, because stairs begin and end in the middle of a tile
                za = [z_(y0), z_(y1)]; zb = [b[1](y0), b[1](y1)] if dx else za; m = 2.8 if 'stairs' in (a[0], b[0]) else min(LOW+.5*abs(za[1]-za[0]), 2.6); LANES.append([P(x, y-z*SLOPE, zz[k]+z) for x, zz in ((X(c)+8-half, za), (X(c+dx)+8+half, zb)) for k, y in enumerate((y0, y1)) for z in (m, TOP_)])
                i0, i1, j0, j1 = int(y0), int(y1)+1, int(X(c)+8-half), int(X(c+dx)+8+half); FEET[max(i0, 0):i1, max(j0, 0):j1] = np.linspace(za[0], za[1], i1-i0)[:, None]
    LANES = np.array(LANES); room = BVHTree.FromPolygons([Vector(v) for b in LANES for v in b], [tuple(k*8+j for j in f) for k in range(len(LANES)) for f in BOX])
def feet(x, y): return FEET[np.clip(y.astype(int), 0, ROWS*16-1), np.clip(x.astype(int), 0, COLS*16-1)]
def inside(v):                                                                                                      # points within a person's space
    x, y, z = v[:, 0]+OX, OY-v[:, 1], v[:, 2]; f = feet(x, y); hit = np.zeros(len(v), bool)
    for _ in range(3): d = np.where(np.isnan(f), 10., z-f); f = feet(x, y+np.clip(d, 0, 30)*SLOPE); hit |= (z-f > 2.7) & (z-f < TOP_)
    return hit
def bvh(t): return BVHTree.FromPolygons(t.reshape(-1, 3).tolist(), np.arange(len(t)*3).reshape(-1, 3).tolist())
def touching(t, own):
    c = t.mean(1); r = np.abs(t-c[:, None]).max((1, 2)); k = at('allways', c[:, 0]+OX, OY-c[:, 1]) < 24+r*1.5; t, own = t[k], own[k]
    return ({int(own[q]) for q, _ in bvh(t).overlap(room)} | set(own[inside(t.reshape(-1, 3)).reshape(-1, 3).any(1)].tolist())) if len(t) else set()
def flat(p, w=None): w = range(len(p.t)) if w is None else w; return np.concatenate([p.t[j] for j in w]), np.repeat(np.asarray(list(w)), [len(p.t[j]) for j in w])
Dc = TALL/2/math.tan(math.radians(FOV/2)); rp = math.radians(PITCH); OFF = np.array((0, -Dc*math.cos(rp), Dc*math.sin(rp)))
def look(tri, own, tiles):                                                                                          # which things stand between the camera and a person on these tiles
    c = tri.mean(1); M = np.zeros((ROWS*16+400, COLS*16+200), bool)
    for x, y in tiles: M[y*16+90:y*16+330, int(X(x))+92:int(X(x))+124] = True
    k = M[np.clip(OY-c[:, 1]+100, 0, M.shape[0]-1).astype(int), np.clip(c[:, 0]+OX+100, 0, M.shape[1]-1).astype(int)] | (np.ptp(tri, axis=1).max(1) > 12); tri, own = tri[k], own[k]; t = bvh(tri); res = {}
    for q in tiles:
        x, y = q; f = KIND[q][1](y*16+8); eye = Vector(P(X(x)+8, y*16+8, f)+OFF); m = 2.8 if KIND[q][0] == 'stairs' else 1.4; pts = [Vector(P(X(x)+8+a, y*16+8-z*SLOPE, f+z)) for a in (-9, -5, 0, 5, 9) for z in (m, 5, 10, 16, 23)]; res[q] = [int(own[g]) for g in [t.ray_cast(eye, (p_-eye).normalized(), (p_-eye).length-.5)[2] for p_ in pts] if g is not None]
    return res

# ---- rock
def gap(x, y): return np.min([np.min([np.hypot(np.asarray(x)-a, np.asarray(y)-b) for a, b in TRACK[::2]], axis=0)-8.4]+[np.hypot(np.maximum(np.maximum(a-x, x-c), 0), np.maximum(np.maximum(b-y, y-d), 0)) for a, b, c, d in SOLID], axis=0)
def stones():
    FAMS = [(t, [stone(t, False) for _ in range(14)]) for t in (1.3, 1.7, 2.3)]
    for step, zone, big in ((7.6, (0, 78), 1.), (11., (78, 150), 1.4)):
        x, y = spread(step); f = at('far', x, y); d = at('inrock', x, y); lip = at('lip', x, y).astype(bool); s = at('surface', x, y); base = at('base', x, y); ok = (f >= zone[0]) & (f < zone[1]) & (d > 1.2) & ~((s < BOTTOM+16) & (f > 60)); x, y, d, lip, s = x[ok], y[ok], d[ok], lip[ok], s[ok]
        T = np.where(lip, at('ground', x, y)-1.2, s); lo = at('low', x, y); g = gap(x, y); drop = at('offdeep', x, y) < 14
        for a, b, dd, t, l, gg, lp, dp in zip(x, y, d, T, lo, g, lip, drop):
            for k in range(max(1, min(18 if dp else 8, int(math.ceil((t-l)/(10.5*big)))))):
                r = min(R.choice([R.uniform(4.6, 7.2), R.uniform(7, 11.5), R.uniform(11, 15)], p=(.45, .42, .13))*big, 3.2+dd*.8 if not lp else 6.2, gg/1.12-.6)
                if r < 2.2: continue
                top = t-k*10.5*big+(R.normal(0, .8)+(R.uniform(2, 7) if R.random() < .16 and dd > 3 else 0) if not lp and k == 0 else R.normal(0, 1)*(k > 0)); an = np.arange(8)*math.pi/4; top = min(top, float(at('cap', a+np.r_[0, np.cos(an)*r*1.1], b+np.r_[0, np.sin(an)*r*1.1]).min())); j = R.integers(0, 3); BIG.put(FAMS[j][1][R.integers(0, 14)], P(a, b, top-r*FAMS[j][0]), r, .09)
    faces()
    x, y = spread(3.4); e = at('inrock', x, y); d = np.where(e > 0, 99, at('offrock', x, y)); z = at('ground', x, y); g = gap(x, y); ok = (d < 40) & ~at('under', x, y).astype(bool) & (g > 1) & (at('offdeep', x, y) > 9) & ~np.any([(x > a) & (x < c) & (y > b) & (y < e) for a, b, c, e in globals().get('SWEPT', [])]+[np.zeros(x.shape, bool)], axis=0)       # rubble gathered at the foot of the walls
    for a, b, c, q in zip(x[ok], y[ok], z[ok], d[ok]):
        if q > .4 and R.random() < .55*math.exp(-q/4.)+.010: BIG.put(BARE[R.integers(0, len(BARE))], P(a, b, c-.35), R.uniform(.7, 2.5)*(1 if q < 7 else .55), .5)
    door_stones(FAMS)
    n = 0
    for t in BIG.t:
        q = np.concatenate([t.reshape(-1, 3), t.mean(1), (t[:, 0]+t[:, 1])/2, (t[:, 1]+t[:, 2])/2]); a = (q[:, 0]+OX, OY-q[:, 1], q[:, 2])
        if blocked(*a).any(): t[..., 2] -= 900; n += 1
    print('stones', len(BIG.t), 'kept out of doors', n)
def faces():                                                                                                        # where the floor breaks off: stacks of stones right under its edge
    FAMS = [(t, [stone(t, False) for _ in range(12)]) for t in (.9, 1.2, 1.5)]; q = np.argwhere(mask['edge']); R.shuffle(q); taken = np.zeros((0, 2)); n = 0
    for i, j in q:
        if len(taken) and ((taken-(i, j))**2).sum(1).min() < 15: continue
        taken = np.vstack([taken, (i, j)]); x0, y0 = j-PAD, i-PAD; d = (float(at('offx', x0, y0)), float(at('offy', x0, y0))); top0 = top = float(at('ground', x0, y0))-1.1; low = max(float(at('low', x0, y0)), BOTTOM)
        while top > low+2 and n < 14000:
            r = R.uniform(4.2, 7.6); f, fam = FAMS[R.integers(0, 3)]; o = .15*r+(top0-top)*.05+R.uniform(-.6, .8); a, b = x0+d[0]*o, y0+d[1]*o; an = np.arange(8)*math.pi/4; t = min(top+R.normal(0, .3)*(top < top0), float(at('cap', a+np.cos(an)*r*1.1, b+np.sin(an)*r*1.1).min())); BIG.put(fam[R.integers(0, 12)], P(a, b, t-r*f), r, .07); top -= min(r*f*.8, 9); n += 1
    print('stones under the edges', n)
def apart():                                                                                                        # no stone inside a thing, and air around every lantern
    q = np.load(out+'/part_things.npz', allow_pickle=False); names = q['names'].tolist(); solid = np.isin(q['own'], [i for i, n in enumerate(names) if n not in {'footing', 'coal', 'trestles', 'rails'} | EASY]); T = bvh(q['tri'][solid]); L = q['lamps'][:, :3]; hit_all = set(); gone_ = 0
    for t in BIG.t:
        for l in L[np.abs(L-t[0, 0]).max(1) < 60]:
            v = t.reshape(-1, 3); d = v-l; e = np.linalg.norm(d, axis=1).min()
            if e < 13 and abs(v[:, 2].mean()-l[2]) < 30:
                w = (v.mean(0)-l)[:2]; w = w/(np.linalg.norm(w)+1e-6)
                if v[:, 2].max() > l[2]+3 and np.linalg.norm((v.mean(0)-l)[:2]) < 7: t[..., 2] -= 900; gone_ += 1; break
                t[..., :2] += w*(14-e)
    hit = None
    for turn in range(10):                                                                                          # only stones that were just moved can still be in the way
        f, own = flat(BIG, None if hit is None else sorted(hit)); c = f.mean(1); f, own = f[c[:, 2] > -300], own[c[:, 2] > -300]; hit = {int(own[a]) for a, _ in bvh(f).overlap(T)}
        if not hit: break
        hit_all |= hit
        for j in hit: BIG.t[j][..., 2] -= 4 if turn < 8 else 900
    print('APART lowered', len(hit_all), 'left', len(hit), 'away from lanterns', gone_)
def push(p):                                                                                                        # stones that reach into a way are moved aside, or taken out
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
def rocks():
    import time; T0 = time.time(); clock = lambda n: print('  time', n, round(time.time()-T0)); setup(); stones(); clock('stones'); apart(); clock('apart'); tiles = sorted(SET-HIDDEN)
    for again in range(5):
        left = push(BIG); low = set(); todo = tiles
        for turn in range(25):
            near = [j for j, t in enumerate(BIG.t) if t[..., 2].max() > -300]; got = {q: v for q, v in look(*flat(BIG, near), todo).items() if v}; n = {j for v in got.values() for j in v}
            if not n: break
            low |= n; todo = sorted(got)
            for j in n: BIG.t[j][..., 2] -= 5
        print('REVEAL lowered', len(low), 'still hiding', len(n))
        clock('round'); 
        if not low and not left: break
    if globals().get('EARTHY'):                                                                                      # what has sunk into a passage there would stand in its light
        for t in BIG.t: v = t.reshape(-1, 3); t[..., 2] -= 900*bool(v[:, 2].max() > -300 and blocked(v[:, 0]+OX, OY-v[:, 1], v[:, 2]).any())
    G.name('rocks')
    for t, k, s in zip(BIG.t, BIG.k, BIG.s):
        if t[..., 2].max() > -300: G.add(t, k, s)

# ---- put the parts together, check them, write the world
def join(what):
    names, tri, kind, shade, own = [], [], [], [], []
    for p in ('things', 'floor', 'rocks'):
        q = np.load(f'{out}/part_{p}.npz', allow_pickle=False); m = np.array([(names.index(n) if n in names else (names.append(n), len(names)-1)[1]) for n in q['names'].tolist()]); tri.append(q['tri']); kind.append(q['kind']); shade.append(q['shade']); own.append(m[q['own']].astype(np.int32)); [list.append(lamps, (l[:3], float(l[3]))) for l in q['lamps']]
    tri, kind, shade, own = map(np.concatenate, (tri, kind, shade, own)); idx = names.index; tight = lambda n: n.startswith(('stairs', 'bridge')); where_ = lambda c: (round(float(c[0])+OX), round(OY-float(c[1])), round(float(c[2])))
    if what == 'ways':
        for n in names:
            if n in MOVES: continue
            setup(8.4 if tight(n) else 10.); t = tri[own == idx(n)]; b = touching(t, np.arange(len(t))) if len(t) else []
            if b: c = t[sorted(b)].mean(1); print('  in the walkway:', n, len(b), [where_(q) for q in c[::max(1, len(c)//5)]])
        print('CHECK walkway done', len(names), 'groups')
    if what == 'cuts':
        th = [n for n in names if n not in ('floor', 'trestles', 'bottom', 'pit') and (own == idx(n)).any()]; T_ = {n: tri[own == idx(n)] for n in th}; lo = {n: t.reshape(-1, 3).min(0) for n, t in T_.items()}; hi = {n: t.reshape(-1, 3).max(0) for n, t in T_.items()}; bad = 0
        for i, a in enumerate(th):
            for b in th[:i]:
                l, h_ = np.maximum(lo[a], lo[b])-.05, np.minimum(hi[a], hi[b])+.05
                if (l > h_).any() or {a, b} in MATES: continue      # these belong together
                q = [t[((t.max(1) > l) & (t.min(1) < h_)).all(1)] for t in (T_[a], T_[b])]
                if len(q[0]) and len(q[1]):
                    m = bvh(q[0]).overlap(bvh(q[1]))
                    if m: c = q[0][sorted({k for k, _ in m})].mean(1); bad += 1; print('  cut:', a, '/', b, len(m), [where_(v) for v in c[::max(1, len(c)//4)]])
        print('CHECK cutting through each other:', bad or 'none')
        for i in np.unique(own[(kind & 15) == 15]):                                                                # see-through ice has to be closed, and its faces have to look outward
            t = np.round(tri[(own == i) & ((kind & 15) == 15)]*200).astype(np.int64).reshape(-1, 3); _, v = np.unique(t, axis=0, return_inverse=True); v = v.reshape(-1, 3); v = v[(v[:, 0] != v[:, 1]) & (v[:, 1] != v[:, 2]) & (v[:, 2] != v[:, 0])]; e = np.concatenate([v[:, [0, 1]], v[:, [1, 2]], v[:, [2, 0]]]); n = v.max()+1; a, b = np.sort(e[:, 0]*n+e[:, 1]), np.sort(e[:, 1]*n+e[:, 0]); q = tri[(own == i) & ((kind & 15) == 15)].astype(float); q -= q.mean((0, 1)); print('ICE', names[i], len(v), 'open edges', int((a != b).sum()), 'volume', round(float(np.einsum('ij,ij->i', q[:, 0], np.cross(q[:, 1], q[:, 2])).sum()/6)))
    if what == 'sight':
        k = ~np.isin(own, [names.index(n) for n in names if n in {'floor', 'bottom', 'pit'} | MOVES]) & ((kind & 15) != 15); seen = {q: v for q, v in look(tri[k], own[k], sorted(SET)).items() if v}; print('SIGHT tiles', len(SET), 'fully seen', len(SET)-len(seen)); by_ = {}
        for q, v in seen.items(): by_.setdefault(names[max(set(v), key=v.count)], []).append((*q, len(v)))
        [print('  behind', n, sorted(v, key=lambda q: -q[2])[:12], len(v)) for n, v in by_.items()]
    if what != 'write': return
    n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = (ln > 1e-6) & (tri[..., 2].max(1) > BOTTOM-30); tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; snow_ = (kind & 15) == SNOW; n[snow_ & (n[:, 2] < 0)] *= -1; k = np.isin(own, [idx('floor'), idx('bottom')]) & (n[:, 2] < -.5); n[k] *= -1
    N = np.repeat(n, 3, 0); k = np.isin(own, [names.index(q) for q in SMOOTH if q in names])
    if k.any():                                                                                                     # rounded ice: every corner looks the way its neighbours look together
        q = np.unique(np.column_stack([np.repeat(own[k], 3), np.round(tri[k].reshape(-1, 3)*50)]).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); w = np.repeat(np.cross(tri[k, 1]-tri[k, 0], tri[k, 2]-tri[k, 0]), 3, 0); s = np.stack([np.bincount(q, w[:, j]) for j in range(3)], 1)[q]; N[np.repeat(k, 3)] = s/np.maximum(np.linalg.norm(s, axis=1), 1e-9)[:, None]
    c = tri.mean(1); level = np.clip(np.round(at('base', c[:, 0]+OX, OY-c[:, 1])+120), 0, 254)
    rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); rec['n'] = np.column_stack([N*127, np.repeat(kind, 3)]).round().astype('i1'); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, level]).round().astype('u1'), 3, 0); assert 0 < len(lamps) <= 24
    with open(out+'/mine.world', 'wb') as f:
        f.write(b'F6W1'+struct.pack('<4i', len(rec), len(lamps), COLS*16, ROWS*16)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, COLD, CLEAR, 1-getattr(parts, 'RIME', 1))); [f.write(struct.pack('<4f', *p, w)) for p, w in lamps]; f.write(struct.pack('<8f', *SHAFT)); f.write(rec.tobytes())
    json.dump([(q, c-COL, r, fl, round(float(lane(c, r)[1](r*16+8)), 2)) for q, c, r, fl in CAST], open(out+'/cast.json', 'w')); print('EXPORT triangles', len(tri), 'lamps', len(lamps), 'MB', round(len(rec)*20/1e6, 1), {k: int((own == i).sum()) for i, k in enumerate(names)})

parts = importlib.import_module(globals().get('BUILT_BY', MINE)+'_parts'); parts.know(globals()); things, pit, blocked, door_stones, SOLID, TRACK, MATES, MOVES, CAST, SHAFT, COLD, CLEAR = [getattr(parts, n) for n in ('things', 'pit', 'blocked', 'door_stones', 'SOLID', 'TRACK', 'MATES', 'MOVES', 'CAST', 'SHAFT', 'COLD', 'CLEAR')]      # what is different in every mine
SMOOTH, EASY = getattr(parts, 'SMOOTH', set()), getattr(parts, 'EASY', set())       # only where there is ice
reseed({'things': 1, 'floor': 2, 'rocks': 3}.get(part, 0))
if part in ('write', 'ways', 'cuts', 'sight'): join(part)
else:
    {'things': things, 'floor': floor, 'rocks': rocks}[part]()
    if part == 'things': [G.add(t, k, s) for p, n in ((COAL, 'coal'), (BIG, 'footing')) for _ in (G.name(n),) for t, k, s in zip(p.t, p.k, p.s)]
    t, k, s, o = G.all(); np.savez(f'{out}/part_{part}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lamps=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART', part, len(t), 'triangles', len(lamps), 'lamps')
