"""Builds the first Narshe mine: timber, bridges, rails, chests, cobbles and rock.  blender -b --factory-startup --python mine_scene.py -- <work folder> <part>   Parts: things, floor, rocks; then write and the checks ways, cuts, sight.  See mine_build.sh"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from town_kit import *; from mine_levels import *
part = sys.argv[sys.argv.index('--')+2]; I3 = np.eye(3); here = lambda x, y: float(at('ground', x, y)); flat_ax = lambda t: np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)])
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state

# ---- timber
def hang(p, power, chain=3.): lantern(p, power, chain); G.t.pop(), G.k.pop(), G.s.pop(), G.g.pop()        # the kit's lantern without its cap of snow
def post(x, y, side, power, h=36):                                                                                 # a post with an arm and a lantern
    z = here(x, y); beam(P(x, y, z-2), P(x, y, z+h), 2.6, 2.6, tone=.45); beam(P(x-side*2.4, y+.1, z+h-3), P(x+side*9.4, y+.1, z+h-2.4), 1.7, 1.9, tone=.55); beam(P(x, y, z+h-10.5), P(x+side*6.6, y, z+h-3.6), 1.3, 1.3, tone=.35); hang(P(x+side*7.6, y, z+h-10.1), power, 3.4)
    for k in range(3): t = R.uniform(0, 6.3); BIG.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(t)*2.7, y+math.sin(t)*2.2, z-.6), R.uniform(1.3, 2.1), .4)
def timber_set(x, y, w, h):                                                                                        # two posts, a cap, braces, wedges and boards above: holds the roof
    z = here(x, y)
    for sd in (-1, 1):
        a, b = P(x+sd*(w/2+2.9), y, z-2), P(x+sd*(w/2+1.4), y, z+h); beam(a, b, 4., 4., up=(0, 1, 0), tone=R.uniform(.4, .6)); beam(P(x+sd*(w/2+1.2), y, z+h-10), P(x+sd*(w/2-7), y, z+h-.4), 2.1, 2.4, up=(0, 1, 0), tone=.4)
        boxes(P(x+sd*(w/2+1.3), y, z+h+5.3), I3, (2.2, 1.7, .7), WOOD, .2, .8); boxes(P(x+sd*(w/2+2.9), y, z+.5), I3, (3.2, 3.1, 1.4), COBBLE, .4); [boxes(P(x+sd*(w/2+1.4)+q, y+2.25, z+h+1.6+r), I3, (.45, .3, .45), IRON, .1, .8) for q, r in ((-1, -1), (1, 1))]
    beam(P(x-w/2-6.6, y, z+h+2.1+R.uniform(-.5, .5)), P(x+w/2+6.6, y, z+h+2.1+R.uniform(-.5, .5)), 4.2, 4.6, tone=.6)
def stairs(c, a, b, zt, zb):                                                                                       # worn treads between two side boards, a hand rail where nobody can step off
    x = X(c)+8; n = round((zt-zb)/3.2); d = (b-a)/n; zz = lambda y: ramp(y, a, zt, b, zb); rise = (zt-zb)/n
    for j in range(n):
        y = b-(j+.5)*d; z = zz(y); q = R.uniform(-.25, .25); y0, y1 = max(y-d/2-.1, a+.6), y+d/2-.6; boxes(P(x+q, (y0+y1)/2, z-.62), I3, (7.3, (y1-y0)/2, .6), WOOD, .18, R.uniform(.55, .8)); boxes(P(x+q*.5, y+d/2-.25, z-.66+R.uniform(-.06, .04)), I3, (7.35, .78, .70), WOOD, .3, R.uniform(.82, .96)); boxes(P(x+R.uniform(-.5, .5), y+d/2+.42, z-.42), I3, (R.uniform(4.6, 6.2), .2, .34), PLASTER, .12, R.uniform(.1, .5)); boxes(P(x, y+d/2-.75, z-rise/2-1.05), I3, (7.2, .3, rise/2+.1), WOOD, .08, .02)
    for sx in (-1, 1): beam(P(x+sx*7.9, b-1.2, zz(b-1.2)-1.8), P(x+sx*7.9, a+1.4, zz(a+1.4)-1.8), 1.1, 5.2, tone=.3)
    boxes(P(x, b+.9, zb-.35), I3, (8, 1.8, .95), COBBLE, .35, .7); boxes(P(x, a-.6, zt-.5), I3, (8, 1.5, .8), WOOD, .3, .6)
    for sx in (-1, 1):                                                                                             # not beside a tile somebody can stand on
        y0, y1 = a+5, b-3
        for r in range(int(a//16)-1, int(b//16)+2):
            if (c+sx, r) in SET and -14 < zz(Y(r)+8)-KIND[c+sx, r][1](Y(r)+8) < 36: y1, y0 = (min(y1, Y(r)-9), y0) if Y(r)+8 > (a+b)/2 else (y1, max(y0, Y(r)+18))
        if y1-y0 < 13: continue
        rx = x+sx*10; k = max(1, round((y1-y0)/14)); u, v = P(rx, y1, zz(y1)), P(rx, y0, zz(y0)); beam(u+(0, 0, 13), v+(0, 0, 13), 1.5, 1.2, tone=.7); beam(u+(0, 0, 7), v+(0, 0, 7), .9, .95, tone=.4)
        for i in range(k+1): q = u+(v-u)*i/k; beam(q-(0, 0, 5), q+(0, 0, 14.6), 1.9, 1.9, tone=.45); boxes(q+(-sx*1., 0, -1.6), I3, (1, .5, .6), IRON, .1, .6)
def rope(a, b, sag, r=.62, n=7):
    q = [np.asarray(a)+(np.asarray(b)-a)*t-(0, 0, sag*4*t*(1-t)) for t in np.linspace(0, 1, n)]; [beam(u, v, r, r, PLASTER, tone=.42) for u, v in zip(q, q[1:])]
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
        ok = [not any(a < t < b and s == g for a, b, g in gaps) for t in ts]; pts = sorted([t for t, o in zip(ts, ok) if o]+[e for a, b, g in gaps if g == s for e in (a, b)])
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
def portal():                                                                                                       # the way in from the town, seen from inside: timber, boards, snow that blew in, the pale night behind
    Q = lambda u, v, z: P(*door_xy(u, v), z); w, h = DOOR_W/2, DOOR_H; R3, O3 = unit(Q(1, 0, 0)-Q(0, 0, 0)), unit(Q(0, -1, 0)-Q(0, 0, 0)); ax = np.stack([R3, O3, (0, 0, 1.)])
    for k, v in enumerate((0, -13, -29, -46)):
        t, q = (.62, .5, .4, .3)[k], 3.8 if k < 1 else 3.2; e = 0 if k < 1 else -1.
        for sd in (-1, 1): beam(Q(sd*(w+2.3+e), v, -2), Q(sd*(w+1.2+e), v, h-.4), q, q, up=O3, tone=t+R.uniform(-.06, .06))
        beam(Q(-w-(6.5 if k < 1 else 1.5), v+.2, h+1.6), Q(w+(6.5 if k < 1 else 1.5), v+.2, h+1.6+R.uniform(-.5, .5)), 4.2, 4.4 if k < 1 else 3, tone=t+.06)
        if not k: [(beam(Q(sd*(w+.7), v, h-9.5), Q(sd*(w-6.5), v, h-.3), 2.1, 2.3, up=O3, tone=.45), boxes(Q(sd*(w+2.4), v, .5), ax, (3.1, 3.1, 1.4), COBBLE, .4), [boxes(Q(sd*(w+1.3)+a, v+2.3, h+1.6+b), ax, (.45, .3, .45), IRON, .1, .8) for a, b in ((-1, -1), (1, 1))]) for sd in (-1, 1)]
    for sd in (-1, 1):
        for v0, v1 in ((-1.6, -14.5), (-13.5, -30), (-28.5, -47)):
            for z in np.arange(2.6, h-1, 5.1): beam(Q(sd*(w+4.1), v0+R.uniform(-.6, .6), z), Q(sd*(w+4.0), v1+R.uniform(-.6, .6), z+R.uniform(-.4, .4)), 1.1, 4.7, tone=R.uniform(.15, .55))
    for u in np.linspace(-w-3, w+3, 8): beam(Q(u, 3.4+R.uniform(-1, 1), h+4.6), Q(u+R.uniform(-.5, .5), -48, h+4.8), 3.8*R.uniform(.88, 1.02), 1.4, tone=R.uniform(.3, .75))
    x, y = np.meshgrid(np.linspace(-w-2, w+2, 22), np.linspace(-74, -9, 44)); t = np.clip((-14-y)/50, 0, 1); z = -.6+t**1.6*9+1.5*t*fbm(x*.13+9, y*.13+9, 7)+.9*(fbm(x*.21, y*.21, 5)-.32)*np.clip((-y-6)/12, 0, 1)*2.2; q = np.array([[Q(a, b, c) for a, b, c in zip(*r)] for r in zip(x, y, z)]); sheet(q[::-1], SNOW)
    for u, v, r, k in ((-7, -6, 3.6, .9), (4, -8.5, 5, 1.), (8.6, -3.5, 2.6, .8), (-2, -2.5, 2.4, .5), (-9.2, 1.2, 1.7, .5)): pad(Q(u, v, -.05), r, r*.7, k, .3, ax)
    hang(Q(-w-10.4, 2.6, 26), 3.3e4, 6.4); beam(Q(-w-5, .6, h+1.6), Q(-w-12, 2.8, h+1.4), 1.7, 1.8, tone=.5)

# ---- things for work: rails, a tub of coal, barrels, crates, tools, chests
def curve(pts, step=1.6):
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); q = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]): n = max(2, int(np.linalg.norm(c-b)/step)); t = np.arange(n)[:, None]/n; q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(q+[p[-2:-1]])
def track():
    q = curve(RAILS); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; at_ = lambda t: np.array([np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]); L = s[-1]; zg = lambda p: here(*p)
    for t in np.arange(1, L, 7.6): p = at_(t); d = at_(t+1)-at_(t-1); a = -math.atan2(d[1], d[0])+R.uniform(-.06, .06); boxes(P(*p, zg(p)-.28), flat_ax(a), (1.5, 7.4+R.uniform(-.4, .5), .7), WOOD, .25, R.uniform(.15, .6))
    for sd in (-1, 1):
        e = []
        for t in np.arange(0, L+.1, 4.5): p = at_(t); d = unit(at_(min(t+1, L))-at_(max(t-1, 0))); e.append(P(p[0]-d[1]*sd*4.6, p[1]+d[0]*sd*4.6, zg(p)+.52))
        [(beam(a, b+unit(b-a)*.12, .75, 1., IRON, tone=.75), beam(a+(0, 0, .42), b+unit(b-a)*.12+(0, 0, .42), .5, .16, STEEL, tone=.35, bevel=.04)) for a, b in zip(e, e[1:])]
    p = at_(L); d = unit(at_(L)-at_(L-2)); z = zg(p); c = P(*(p+d*1.5), z); w_ = np.array((d[1], d[0], 0.)); [beam(c+w_*sd*5.4-(0, 0, 1.4), c+w_*sd*5.4+(0, 0, 7.5), 2.2, 2.2, tone=.4) for sd in (-1, 1)]; beam(c-w_*7.6+(0, 0, 6.4), c+w_*7.6+(0, 0, 6.4), 2.3, 3, tone=.6)      # a buffer of timber
def tub(x, y):                                                                                                      # a mine tub, heaped with coal
    z = here(x, y)+1.05; a0 = R.uniform(-.01, .01); ax = flat_ax(a0); q = lambda u, v, h: P(x, y, z+h)+u*ax[0]+v*ax[1]
    for u in (-5.6, 5.6):
        beam(q(u, -5.2, 2.5), q(u, 5.2, 2.5), 1., 1., IRON)
        for v in (-4.6, 4.6): lathe(q(u, v-.6*np.sign(v)-.45, 2.55), [(0, 0), (2.5, 0), (2.5, .9), (1.9, .9), (1.9, .6), (.8, .6), (.8, 1.1), (0, 1.1)], IRON, 16, (0, 1, 0), .8)
    for v in (-3.1, 3.1): boxes(q(0, v, 4.6), ax, (10.8, 1., .9), WOOD, .25, .3)
    boxes(q(0, 0, 5.8), ax, (9.4, 5, .5), WOOD, .2, .2); [boxes(q(sd*11.4, 0, 4.7), ax, (.9, 1.7, 1.), IRON, .3, .7) for sd in (-1, 1)]
    for k in range(3):                                                                                              # boards, a little wider towards the top
        h = 7.6+k*2.95; o = k*.5
        for sd in (-1, 1): boxes(q(0, sd*(5.4+o), h), ax, (10.1+o, .55, 1.4), WOOD, .2, R.uniform(.35, .75)); boxes(q(sd*(9.9+o), 0, h), ax, (.55, 5.3+o, 1.4), WOOD, .2, R.uniform(.35, .75))
    for su in (-1, 1):
        for sv in (-1, 1): beam(q(su*10.1, sv*5.9, 5.6), q(su*11.4, sv*7.1, 15.4), 1.5, 1.5, IRON, tone=.7)
    for u in (-3.6, 3.6): [beam(q(u, sv*6.1, 5.4), q(u, sv*7.1, 15.2), 1.2, .5, IRON, up=ax[1], tone=.8) for sv in (-1, 1)]
    for sd in (-1, 1): beam(q(-11.6, sd*7., 15.2), q(11.6, sd*7., 15.2), 1.1, 1., IRON, tone=.85); beam(q(sd*11.3, -7, 15.2), q(sd*11.3, 7, 15.2), 1.1, 1., IRON, tone=.85)
    boxes(q(0, 0, 12.4), ax, (10.2, 5.6, .5), IRON, .1, .1)
    for _ in range(120): u, v = R.uniform(-9.6, 9.6), R.uniform(-5.4, 5.4); COAL.put(BARE[R.integers(0, len(BARE))], q(u, v, 12.4+4.4*(1-(u/11)**2)*(1-(v/7)**2)-.8+R.uniform(-.5, .5)), R.uniform(1., 2.1), .8, IRON)
def crate(x, y, w, d, h, turn, z=0.):
    ax = flat_ax(turn); c = P(x, y, here(x, y)+z); q = lambda u, v, t: c+u*ax[0]+v*ax[1]+(0, 0, t); n = max(2, round(h/3.4))
    boxes(q(0, 0, h/2), ax, (w/2-.7, d/2-.7, h/2-.4), WOOD, .1, .1)
    for i in range(n):
        t = (i+.5)*h/n
        for sd in (-1, 1): boxes(q(0, sd*(d/2-.5), t), ax, (w/2-.2, .4, h/n/2-.12), WOOD, .14, R.uniform(.35, .85)); boxes(q(sd*(w/2-.5), 0, t), ax, (.4, d/2-.2, h/n/2-.12), WOOD, .14, R.uniform(.35, .85))
    k = max(3, round(d/3.2)); [boxes(q(0, -d/2+(i+.5)*d/k, h-.35), ax, (w/2-.1, d/k/2-.12, .4), WOOD, .14, R.uniform(.4, .9)) for i in range(k)]
    for su in (-1, 1):
        for sv in (-1, 1): boxes(q(su*(w/2-.9), sv*(d/2+.05), h/2), ax, (.9, .42, h/2), WOOD, .16, .3)
def coal_heap(x, y, r, n):
    z = here(x, y)
    for _ in range(n): a, d = R.random()*6.3, R.random()**.6*r; COAL.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(a)*d, y+math.sin(a)*d*.62, z+max(0, (1-(d/r)**1.4)*r*.5)-.5), R.uniform(1., 2.2), .8, IRON)
def bucket(x, y):
    c = P(x, y, here(x, y)); lathe(c, [(0, .5), (2.6, .5), (2.5, 0), (3.4, 5.6), (3.65, 5.7), (3.65, 6.1), (3.2, 6.1), (2.5, 1.2), (0, 1.2)], STEEL, 18, tone=.15); [lathe(c+(0, 0, h), [(r, 0), (r+.25, .05), (r+.25, .6), (r, .65)], IRON, 18, tone=.7) for h, r in ((1.2, 2.72), (4.2, 3.2))]; q = [c+(math.cos(t)*3.7, .4+math.sin(t)*2.6, 5.8+math.sin(t)*1.1) for t in np.linspace(0, math.pi, 9)]; [beam(a, b, .35, .35, IRON) for a, b in zip(q, q[1:])]
def shovel(foot, top): f, t = np.asarray(foot, float), np.asarray(top, float); d = unit(t-f); s = unit(np.cross(d, (0, 1, 0))); ax = np.stack([s, d, np.cross(s, d)]); beam(f+d*4.6, t, .85, .85, tone=.7); boxes(f+d*2.6, ax, (2., 2.6, .28), STEEL, .25, .4); beam(t-s*1.5, t+s*1.5, .8, .8, tone=.6)
def pickaxe(foot, top):
    f, t = np.asarray(foot, float), np.asarray(top, float); d = unit(t-f); s = unit(np.cross(d, (0, 1, 0))); beam(f, t, .95, .95, tone=.65); c = t-d*1.; q = [c+s*(math.sin(a)*9.6)+d*(math.cos(a)*9.6-9.6) for a in np.linspace(-.72, .72, 8)]; [beam(a, b, g, 1., STEEL, up=(0, 1, 0), tone=.45) for a, b, g in zip(q, q[1:], (.5, .8, 1.1, 1.4, 1.1, .8, .5))]
def rope_coil(x, y, z=0.):
    for k in range(4): c = P(x, y, here(x, y)+z+.6+k*1.05); r = 3.4+R.uniform(-.25, .25); q = [c+(math.cos(t)*r, math.sin(t)*r, 0) for t in np.linspace(0, 2*math.pi, 17)]; [beam(a, b, 1.1, 1.1, PLASTER, tone=R.uniform(.3, .5)) for a, b in zip(q, q[1:])]
def chest(c, r, shut, open_):                                                                                       # a miner's strongbox of wood and blue steel. The lid is there twice, shut and open; the mod shows the right one
    x, y = X(c)+(8 if r < 32 else 4.6), Y(r)+7; z = float(ground(region(c, r), x, y)); q = lambda u, v, h: P(x+u, y-v, z+h); W2, D2, H2 = 6.9, 4.5, 6.2
    for sd in (-1, 1):
        for i in range(2): boxes(q(0, sd*(D2-.5), 1.6+i*2.9), I3, (W2-.3, .5, 1.4), WOOD, .16, R.uniform(.75, 1.)); boxes(q(sd*(W2-.5), 0, 1.6+i*2.9), I3, (.5, D2-.3, 1.4), WOOD, .16, R.uniform(.7, 1.))
    boxes(q(0, 0, .5), I3, (W2-.3, D2-.3, .4), WOOD, .1, .3); boxes(q(0, 0, 1.15), I3, (W2-.9, D2-.9, .25), IRON, .05, .1)
    for su in (-1, 1):
        for sv in (-1, 1): boxes(q(su*(W2-.35), sv*(D2-.35), H2/2), I3, (.95, .95, H2/2+.25), BRASS, .28, .05)
    for sv in (-1, 1): boxes(q(0, sv*(D2-.1), .8), I3, (W2-.9, .55, .7), IRON, .2, .8); boxes(q(0, sv*(D2-.1), H2-.5), I3, (W2-.9, .5, .55), IRON, .2, .9); [boxes(q(u, sv*(D2+.42), h), I3, (.3, .22, .3), BRASS, .1, .4) for u in (-W2+.4, W2-.4) for h in (1.3, H2-1.)]
    for su in (-1, 1): boxes(q(su*(W2-.1), 0, .8), I3, (.55, D2-.9, .7), IRON, .2, .8); boxes(q(su*(W2-.1), 0, H2-.5), I3, (.5, D2-.9, .55), IRON, .2, .9)
    def lid(turn):                                                                                                  # built shut around the hinge at the back edge, then turned
        c_, s_ = math.cos(turn), math.sin(turn); M = np.array([(1, 0, 0), (0, c_, -s_), (0, s_, c_)]); hinge = q(0, D2-.2, H2+.1); B = lambda c, half, kind, tone, a=0., bevel=.16: boxes(hinge+np.asarray(c, float) @ M.T, np.stack([(1., 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))]) @ M.T, half, kind, bevel, tone)
        n = 6; arc = lambda t, k=1.: (-(D2-.2)+math.cos(t)*D2*k, .4+math.sin(t)*3.4*k)
        for i in range(n):
            (ya, za), (yb, zb) = arc(math.pi*i/n), arc(math.pi*(i+1)/n); a = math.atan2(zb-za, yb-ya); l = math.hypot(yb-ya, zb-za)/2; mid = (0, (ya+yb)/2, (za+zb)/2); B(mid, (W2-.4, l+.05, .42), WOOD, R.uniform(.75, 1.), a); f = np.array([0, (ya+yb)/2+D2-.2, (za+zb)/2-.4]); f = f/np.linalg.norm(f)*.52      # the straps lie on the outside only
            for u in (-W2+.5, W2-.5): B(np.array((u, *mid[1:]))+f, (1., l+.16, .3), IRON, 1., a, .14)
            B(np.array(mid)+f, (.95, l+.16, .3), IRON, .9, a, .14)
        for sd in (-1, 1):
            for i in range(3): h = .5+i*1.1; hw = D2*math.sqrt(max(1-((h-.1)/3.4)**2, 0))-.2; B((sd*(W2-.7), -(D2-.2), h+.25), (.4, hw, .55), WOOD, .5)
        for v in (-2*D2+.35, 0): B((0, v+(.1 if v else -.1), .35), (W2-.2, .5, .5), IRON, .9)
        B((0, -2*D2+.1, -.5), (1.35, .55, 1.5), BRASS, .7); B((0, -2*D2-.35, -.7), (.32, .3, .5), IRON, .1)
    for p, turn in ((shut, 0.), (open_, -math.radians(102))): G.part = p; lid(turn); G.part = 0

def things():
    G.name('stairs'); [stairs(*q) for q in STAIRS]
    for i, q in enumerate(BRIDGES): G.name('bridge %d' % (i+1)); bridge(*q, gaps=[(X(56)-q[0]-3.6, X(57)-q[0]+3.6, 1)] if i == 1 else ())
    for i, q in enumerate(SETS):
        G.name('timber %d' % (i+1)); timber_set(*q); x, y, w, h = q; z = here(x, y)
        if i < 2: hang(P(x+w/2+11.4, y+1.4, z+h-6.4), (3.9e4, 2.1e4)[i], 4.6); beam(P(x+w/2+5, y+.4, z+h+1.9), P(x+w/2+13, y+1.4, z+h+1.7), 1.7, 1.8, tone=.5)
    for i, (c, r, z) in enumerate(EXITS): G.name('way out %d' % (i+1)); way_out(c, r, z, (0, 3.6e4)[i])
    G.name('door'); portal(); G.name('rails'); track(); G.name('tub'); tub(*CART)
    G.name('posts'); post(514, 516, -1, 4.6e4); post(389, 402, 1, 4.6e4); post(322, 136, 1, 5.2e4)
    def on_barrel(x, y, power, dx=0, dy=8): G.up = here(x, y); barrel(x, y, False); G.up = 0.; storm_lantern(P(x, y, here(x, y)+13.7)); lamps.append((P(x+dx, y+dy, here(x, y)+22), power))
    G.name('barrels'); on_barrel(591, 776, 2.6e4, 1, 9); G.up = here(306, 137); barrel(306, 137, False); G.up = 0.; G.name('crates'); crate(698, 868, 13, 10, 10, .14); crate(709, 872, 8, 7, 7, -.5); crate(697.5, 867.5, 9, 7.5, 6.5, -.22, 10.1); crate(619, 695, 12, 10, 9, -.2); rope_coil(619.5, 694.6, 9.1); bucket(623, 704); crate(338, 136, 11, 9, 9, .12)
    G.name('tools'); z = here(370, 405); pickaxe(P(366, 408, z), P(362, 400.5, z+16)); shovel(P(374, 408.5, z), P(376, 400.5, z+17)); coal_heap(414, 405, 7.5, 60); bucket(402, 408)
    for i, q in enumerate(CHESTS): G.name('chest %d' % (i+1)); chest(*q, 2*i+1, 2*i+2)

# ---- broken stones: the same tall blocks as in the moogles' cave, and flat ones for the floor
def slab(ratio):
    bm = bmesh.new(); k = R.integers(4, 7); a0 = R.random()*6; sq = R.uniform(.72, 1)
    for z, r in ((0, 1), (.75, 1), (1, .84)):
        for j in range(k): an = a0+(j+R.uniform(-.28, .28))*2*math.pi/k; q = r*R.uniform(.84, 1.1); bm.verts.new((math.cos(an)*q, math.sin(an)*q*sq, z*ratio))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.16, verts=bm.verts[:], edges=bm.edges[:]); e = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.055, segments=1, affect='EDGES', clamp_overlap=True); worn = set(e['faces']); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); T, S = [], []
    for f in bm.faces:
        if f.normal.z < -.6: continue
        v = [np.array(q.co[:]) for q in f.verts]; r = R.random(); [(T.append((v[0], v[i+1], v[i+2])), S.append((0, float(f in worn), r))) for i in range(len(v)-2)]
    bm.free(); return np.array(T, np.float32), np.full(len(T), STONE, np.uint8), np.array(S, np.float32)
def spread(step):
    gx, gy = np.meshgrid(np.arange(-90, COLS*16+90, step), np.arange(-90, ROWS*16+90, step*.88)); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*step/2; return (gx+R.uniform(-.3, .3, gx.shape)*step).ravel(), (gy+R.uniform(-.3, .3, gy.shape)*step).ravel()
def pit(flat_):                                                                                                       # under the floor that breaks: walls of stone down into the dark, and loose slabs at the edge once it has gone
    G.name('pit'); x0, y0, a, b = HOLE; z = here(x0, y0); q = Pile(); fam = [stone(t, False) for t in (.9, 1.2, 1.5) for _ in range(8)]
    for t in np.arange(0, 2*math.pi, .24):
        top = z-1.7+0.; k = 1+.12*math.sin(3*t+1)+.08*math.sin(7*t)
        while top > z-104:
            r = R.uniform(5, 8); o = r*.72-(z-top)*.05+R.uniform(-.8, .8); st = fam[R.integers(0, len(fam))]; q.put(st, P(x0+math.cos(t)*(a*k+o), y0+math.sin(t)*(b*k+o), top-np.ptp(st[0][..., 2])*r-R.uniform(0, .5)), r, .06); top -= R.uniform(5, 8)
    [G.add(*v) for v in zip(q.t, q.k, q.s)]; u, v = np.meshgrid(np.linspace(x0-46, x0+46, 12), np.linspace(y0-38, y0+38, 10)); sheet(np.stack([u-OX, OY-v, 0*u+z-106], 2), STONE, None, .1); q = Pile()
    for t in np.linspace(0, 2*math.pi, 15)[:-1]: t += R.uniform(-.15, .15); k = 1.03+.12*math.sin(3*t+1)+.08*math.sin(7*t); q.put(flat_[R.integers(0, len(flat_))], P(x0+math.cos(t)*a*k, y0+math.sin(t)*b*k, z-R.uniform(1.4, 2.6)), R.uniform(2.6, 4.2), .55, COBBLE)
    G.part = 6; [G.add(*v) for v in zip(q.t, q.k, q.s)]; G.part = 0
def floor():
    G.name('floor'); FLAT = [slab(q) for q in (.35, .45, .6) for _ in range(12)]; p = Pile(); x, y = spread(4.7); ok = at('land', x, y).astype(bool) | (at('inrock', x, y) < 4) & ~at('under', x, y).astype(bool) & (at('offdeep', x, y) > 6); x, y = x[ok], y[ok]
    for a, b, z, u in zip(x, y, at('ground', x, y), at('offunder', x, y)):
        r = min(R.uniform(2.7, 3.8), u/1.12)
        if r < 1.1: continue
        t, k, s = FLAT[R.integers(0, len(FLAT))]; p.put((t, k, s), P(a, b, z+R.uniform(-.35, .22)-r*.42), r, .05, COBBLE); q = p.t[-1]; q[..., 2] = np.minimum(q[..., 2], z+.42); p.s[-1][:, 0] = R.random()
    for t, k, s in zip(p.t, p.k, p.s): c = t.mean((0, 1)); G.part = 5*int(in_hole(c[0]+OX, OY-c[1])); G.add(t, k, s); G.part = 0
    xs, ys = np.arange(-80, COLS*16+80, 4), np.arange(-80, ROWS*16+80, 4); u, v = np.meshgrid(xs, ys); k = at('land', u, v).astype(bool); k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:]; h_ = in_hole(u, v); h_ = h_[:-1, :-1] | h_[1:, :-1] | h_[:-1, 1:] | h_[1:, 1:]; q = np.stack([u-OX, OY-v, at('ground', u, v)-1.15], 2); sheet(q, COBBLE, k & ~h_, .1); G.part = 5; sheet(q, COBBLE, k & h_, .1); G.part = 0; pit(FLAT); k = at('offdeep', u, v) < 20; k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:]; G.name('bottom'); sheet(np.stack([u-OX, OY-v, 0*u+BOTTOM], 2), STONE, k, .1); print('floor stones', len(p.t))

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
SOLID = [(X(c)-3, a-1, X(c)+19, b+1) for c, a, b, *_ in STAIRS]+[(589-7, 776-7, 589+9, 776+7), (CART[0]-13, CART[1]-9, CART[0]+13, CART[1]+9), (691, 861, 714, 877), (611, 688, 628, 708), (508, 512, 517, 520), (384, 398, 400, 406), (358, 398, 422, 411), (298, 129, 345, 142)]+[(X(c)-9, Y(r)+1, X(c)-4, Y(r)+12) for c, r, _ in EXITS]+[(X(c)+20, Y(r)+1, X(c)+25, Y(r)+12) for c, r, _ in EXITS]+[(x+sd*(w/2+2.5)-3, y-3, x+sd*(w/2+2.5)+3, y+3) for x, y, w, h in SETS for sd in (-1, 1)]+[(X(c)+1, Y(r)+1, X(c)+15, Y(r)+13) for c, r in CHESTS]
TRACK = curve(RAILS)
def gap(x, y): return np.min([np.min([np.hypot(np.asarray(x)-a, np.asarray(y)-b) for a, b in TRACK[::2]], axis=0)-8.4]+[np.hypot(np.maximum(np.maximum(a-x, x-c), 0), np.maximum(np.maximum(b-y, y-d), 0)) for a, b, c, d in SOLID], axis=0)
def in_mouth(x, y, z):                                                                                              # no rock in the tunnel to the town
    u, v = door_uv(x, y); return (np.abs(u) < DOOR_W/2+4.6) & (v < 5) & (v > -DOOR_DEEP) & (z > -.8) & (z < DOOR_H+6)
def out_way(x, y, z): return np.any([(np.abs(x-X(c)-8) < 11.6+2.6*(y < Y(r)+42)) & (y > Y(r)-2) & (y < Y(r)+92) & (z > z0-.72*(y-Y(r))-9) & (z < z0-.72*(y-Y(r))+34) for c, r, z0 in EXITS], axis=0)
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
    x, y = spread(3.4); e = at('inrock', x, y); d = np.where(e > 0, 99, at('offrock', x, y)); z = at('ground', x, y); g = gap(x, y); ok = (d < 40) & ~at('under', x, y).astype(bool) & (g > 1) & (at('offdeep', x, y) > 9)       # rubble gathered at the foot of the walls
    for a, b, c, q in zip(x[ok], y[ok], z[ok], d[ok]):
        if q > .4 and R.random() < .55*math.exp(-q/4.)+.010: BIG.put(BARE[R.integers(0, len(BARE))], P(a, b, c-.35), R.uniform(.7, 2.5)*(1 if q < 7 else .55), .5)
    for j in range(110):                                                                                            # over the timber of the door and behind it
        u, v = R.uniform(-DOOR_W/2-22, DOOR_W/2+22), R.uniform(-DOOR_DEEP-6, 5); r = R.uniform(6, 11); over = abs(u) < DOOR_W/2+8+r*.7
        if not over and v > -8: continue
        j_ = R.integers(0, 3); top = (DOOR_H+7+r*1.2+R.uniform(0, 7)+max(0, -v)*.25) if over else R.uniform(24, 50); BIG.put(FAMS[j_][1][R.integers(0, 14)], P(*door_xy(u, v-r*.5*over), (DOOR_H+6.4 if over else top-r*FAMS[j_][0])), r, .1)
    n = 0
    for t in BIG.t:
        q = np.concatenate([t.reshape(-1, 3), t.mean(1), (t[:, 0]+t[:, 1])/2, (t[:, 1]+t[:, 2])/2]); a = (q[:, 0]+OX, OY-q[:, 1], q[:, 2])
        if in_mouth(*a).any() or out_way(*a).any(): t[..., 2] -= 900; n += 1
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
    q = np.load(out+'/part_things.npz', allow_pickle=False); names = q['names'].tolist(); solid = np.isin(q['own'], [i for i, n in enumerate(names) if n not in ('footing', 'coal', 'trestles', 'rails')]); T = bvh(q['tri'][solid]); L = q['lamps'][:, :3]; hit_all = set(); gone_ = 0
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
    import time; T0 = time.time(); clock = lambda n: print('  time', n, round(time.time()-T0)); setup(); stones(); clock('stones'); apart(); clock('apart'); tiles = sorted(SET)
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
            setup(8.4 if tight(n) else 10.); t = tri[own == idx(n)]; b = touching(t, np.arange(len(t))) if len(t) else []
            if b: c = t[sorted(b)].mean(1); print('  in the walkway:', n, len(b), [where_(q) for q in c[::max(1, len(c)//5)]])
        print('CHECK walkway done', len(names), 'groups')
    if what == 'cuts':
        th = [n for n in names if n not in ('floor', 'trestles', 'bottom', 'pit') and (own == idx(n)).any()]; T_ = {n: tri[own == idx(n)] for n in th}; lo = {n: t.reshape(-1, 3).min(0) for n, t in T_.items()}; hi = {n: t.reshape(-1, 3).max(0) for n, t in T_.items()}; bad = 0
        for i, a in enumerate(th):
            for b in th[:i]:
                l, h_ = np.maximum(lo[a], lo[b])-.05, np.minimum(hi[a], hi[b])+.05
                if (l > h_).any() or {a, b} in ({'coal', 'tub'}, {'footing', 'posts'}, {'rails', 'door'}, {'rails', 'tub'}, {'footing', 'rocks'}, {'bridge 2', 'bridge 3'}): continue      # these belong together
                q = [t[((t.max(1) > l) & (t.min(1) < h_)).all(1)] for t in (T_[a], T_[b])]
                if len(q[0]) and len(q[1]):
                    m = bvh(q[0]).overlap(bvh(q[1]))
                    if m: c = q[0][sorted({k for k, _ in m})].mean(1); bad += 1; print('  cut:', a, '/', b, len(m), [where_(v) for v in c[::max(1, len(c)//4)]])
        print('CHECK cutting through each other:', bad or 'none')
    if what == 'sight':
        k = ~np.isin(own, [idx('floor'), idx('bottom'), idx('pit')]); seen = {q: v for q, v in look(tri[k], own[k], sorted(SET)).items() if v}; print('SIGHT tiles', len(SET), 'fully seen', len(SET)-len(seen)); by_ = {}
        for q, v in seen.items(): by_.setdefault(names[max(set(v), key=v.count)], []).append((*q, len(v)))
        [print('  behind', n, sorted(v, key=lambda q: -q[2])[:12], len(v)) for n, v in by_.items()]
    if what != 'write': return
    n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = (ln > 1e-6) & (tri[..., 2].max(1) > BOTTOM-30); tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; snow_ = (kind & 15) == SNOW; n[snow_ & (n[:, 2] < 0)] *= -1; k = np.isin(own, [idx('floor'), idx('bottom')]) & (n[:, 2] < -.5); n[k] *= -1
    c = tri.mean(1); level = np.clip(np.round(at('base', c[:, 0]+OX, OY-c[:, 1])+120), 0, 254)
    rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); rec['n'] = np.repeat(np.column_stack([n*127, kind]).round().astype('i1'), 3, 0); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, level]).round().astype('u1'), 3, 0); assert 0 < len(lamps) <= 24
    sx, sy = door_xy(0, -50); fx, fy = door_xy(0, 40)
    with open(out+'/mine.world', 'wb') as f:
        f.write(b'F6W1'+struct.pack('<4i', len(rec), len(lamps), COLS*16, ROWS*16)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, 0, 0, 0)); [f.write(struct.pack('<4f', *p, w)) for p, w in lamps]; f.write(struct.pack('<8f', *P(sx, sy, 44), 1.5e5, *P(fx, fy, -4), math.radians(46))); f.write(rec.tobytes())
    CAST = [('terra_front', 77, 60, 0), ('terra_up', 71, 55, 0), ('locke_up', 65, 50, 0), ('terra_up', 63, 47, 0), ('locke_front', 66, 44, 0), ('terra_up', 62, 39, 0), ('locke_front', 58, 33, 0), ('terra_up', 65, 31, 0), ('terra_front', 56, 31, 0), ('locke_front', 53, 36, 0), ('terra_front', 54, 26, 0), ('locke_up', 59, 22, 0), ('terra_front', 58, 18, 0), ('locke_front', 53, 10, 0), ('terra_front', 49, 13, 0), ('locke_front', 40, 15, 0), ('terra_front', 37, 24, 0)]
    json.dump([(q, c-COL, r, fl, round(float(lane(c, r)[1](r*16+8)), 2)) for q, c, r, fl in CAST], open(out+'/cast.json', 'w')); print('EXPORT triangles', len(tri), 'lamps', len(lamps), 'MB', round(len(rec)*20/1e6, 1), {k: int((own == i).sum()) for i, k in enumerate(names)})

BIG, COAL = Pile(), Pile(); reseed({'things': 1, 'floor': 2, 'rocks': 3}.get(part, 0))
if part in ('write', 'ways', 'cuts', 'sight'): join(part)
else:
    {'things': things, 'floor': floor, 'rocks': rocks}[part]()
    if part == 'things': [G.add(t, k, s) for p, n in ((COAL, 'coal'), (BIG, 'footing')) for _ in (G.name(n),) for t, k, s in zip(p.t, p.k, p.s)]
    t, k, s, o = G.all(); np.savez(f'{out}/part_{part}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lamps=np.array([(*p, w) for p, w in lamps]).reshape(-1, 4)); print('PART', part, len(t), 'triangles', len(lamps), 'lamps')
