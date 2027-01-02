"""Furniture and wares for the shops, the inn and the homes of Narshe: bars with rounded corners, brass stoves, cabinets, tables, chairs, signs, weapons, potions, flowers, stairs.  Used by houses_scene.py inside Blender.
Everything has its real size, 15 units are one metre: a bar is 1 m high, a table 75 cm, a seat 45 cm."""
from room_kit import *
north = lambda x0, x1, y, z=0.: Face(P(x0, y, z), P(x1, y, z))
class At:                                                                                                           # a place for something that can be turned.  u to the right, v to the back, h up; turn 0 = its front looks towards us, a quarter turn = to the right
    def __init__(s, x, y, z=0., turn=0.): s.c = P(x, y, z); s.ax = turned(turn)
    def p(s, u, v, h): return s.c+u*s.ax[0]+v*s.ax[1]+np.array((0, 0, h), float)
    def box(s, u0, u1, v0, v1, h0, h1, kind=WOOD, bevel=.25, tone=None): boxes(s.p((u0+u1)/2, (v0+v1)/2, (h0+h1)/2), s.ax, ((u1-u0)/2, (v1-v0)/2, (h1-h0)/2), kind, bevel, tone)
    def bar(s, a, b, w, h, kind=WOOD, tone=None): beam(s.p(*a), s.p(*b), w, h, kind, tone=tone)
    def turn(s, u, v, h, prof, kind, seg=12, tone=.6): lathe(s.p(u, v, h), prof, kind, seg, tone=tone)
def sawn(a, pts, v0, v1, kind=WOOD, tone=.6, lean=None):                                                             # a shape sawn from a board, pts: its outline (u, h) against the clock, the middle sees every corner; lean(h): how far it leans back at that height
    q = np.array(pts, float); lean = lean or (lambda h: 0.*h); m = q.mean(0); inner = m+(q-m)*(1-.28/np.maximum(np.linalg.norm(q-m, axis=1), .6))[:, None]; at = lambda w, v: a.c+w[:, :1]*a.ax[0]+(v+lean(w[:, 1]))[:, None]*a.ax[1]+np.column_stack([np.zeros((len(w), 2)), w[:, 1]]); n = len(q); nx = np.roll(np.arange(n), -1)
    for front, edge, back in ((at(inner, v0), at(q, v0+.28), 0), (at(inner, v1), at(q, v1-.28), 1)):
        c = front.mean(0); t = np.concatenate([np.stack([np.repeat(c[None], n, 0), front, front[nx]], 1), np.stack([front, edge, edge[nx]], 1), np.stack([front, edge[nx], front[nx]], 1)]); G.add(t[:, ::-1] if back else t, kind, np.column_stack([np.full(3*n, tone), np.repeat([0, 1, 1], n), np.full(3*n, .5)]))
    f, b = at(q, v0+.28), at(q, v1-.28); G.add(np.concatenate([np.stack([f, b, b[nx]], 1), np.stack([f, b[nx], f[nx]], 1)]), kind, (tone, 0, .5))
def proud(f, w=.9): g = Face(f.o, f.o+f.u*f.len); g.o = f.o+f.n*w; return g                                            # the same wall a little nearer to us: some of its stones stand out
def tube(pts, r, kind=BRASS, tone=.6, seg=12, rings=()):                                                            # a bent pipe
    q = np.array(pts, float); q = np.array([np.asarray(catmull(q, t)) for t in np.linspace(0, len(q)-1, (len(q)-1)*6+1)]); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = unit(np.cross(d[0], (.3, .9, .2))); R_ = []; an = np.linspace(0, 2*math.pi, seg+1)
    for c, t in zip(q, d): n = unit(n-t*(n @ t)); b = np.cross(t, n); R_.append(c+(np.cos(an)[:, None]*n+np.sin(an)[:, None]*b)*r)
    sheet(np.array(R_), kind, tone=tone)
    for k in rings: i = int(k*(len(q)-1)); lathe(q[i]-d[i]*.7, [(r, 0), (r+.6, .1), (r+.6, 1.3), (r, 1.4)], kind, seg, d[i], min(tone+.3, 1))
def catmull(q, t): i = min(int(t), len(q)-2); f = t-i; a, b, c, d = q[max(i-1, 0)], q[i], q[i+1], q[min(i+2, len(q)-1)]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
def trim(since, a, b, keep):                                                                                        # cut everything built since then along the line a - b and keep the side where `keep` lies
    a, b, k = [P(*v)[:2] for v in (a, b, keep)]; n = np.array((-(b-a)[1], (b-a)[0])); n = n/np.linalg.norm(n); n = n if (k-a) @ n > 0 else -n
    for i in range(since, len(G.t)):
        t = G.t[i].astype(float); d = (t[:, :, :2]-a) @ n; full = (d >= 0).all(1); part = ~full & (d > 0).any(1); T, S = [], []
        for j in np.where(part)[0]:
            v, e, o = t[j], d[j], []
            for m in range(3):
                x, y = m, (m+1) % 3
                if e[x] >= 0: o.append(v[x])
                if (e[x] >= 0) != (e[y] >= 0): o.append(v[x]+(v[y]-v[x])*e[x]/(e[x]-e[y]))
            T += [(o[0], o[m], o[m+1]) for m in range(1, len(o)-1)]; S += [j]*(len(o)-2)
        S = np.array(S, int); G.t[i] = np.concatenate([G.t[i][full], np.array(T, np.float32).reshape(-1, 3, 3)]); G.k[i], G.s[i], G.g[i] = [np.concatenate([w[full], w[S]]) for w in (G.k[i], G.s[i], G.g[i])]
def fill(x0, x1, y0, y1, z, top=62.): black([P(x0, y0+3, z+1.5), P(x1, y0+3, z+1.5), P(x1, y1-7, top), P(x0, y1-7, top)])      # the dark between a room at the back that ends at y0 and the wall of the room before it at y1

# ---- bars
def rounded(pts, r=8., n=5):
    q = [np.array(pts[0], float)]
    for a, b, c in zip(pts, pts[1:], pts[2:]): a, b, c = (np.array(v, float) for v in (a, b, c)); p, s = b+unit(a-b)*r, b+unit(c-b)*r; q += [(1-t)**2*p+2*t*(1-t)*b+t*t*s for t in np.linspace(0, 1, n+1)]
    return np.array(q+[np.array(pts[-1], float)])
def counter(pts, z=0., h=14.6, w=10.6, top=12.2, trimmed=STEEL):                                                     # along the middle line pts; boards on both sides, a rail for the feet, a top of long planks
    q = rounded(pts) if len(pts) > 2 else np.array(pts, float); d = np.diff(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.array([d[0], *[unit(a+b) for a, b in zip(d, d[1:])], d[-1]]); k = np.array([1, *[1/max(a @ unit(a+b), .3) for a, b in zip(d, d[1:])], 1]); off = lambda o: q+np.column_stack([-m[:, 1], m[:, 0]])*k[:, None]*o
    for sd in (1, -1):
        o = off(sd*w/2)
        for a, b in zip(o, o[1:]):
            f = Face(P(*a, z), P(*b, z)) if sd > 0 else Face(P(*b, z), P(*a, z)); L = f.len
            if L < .8: continue
            n = max(1, round(L/4.4)); f.box(0, L, 0, 1.9, -1.5, .7, WOOD, .22, .25); f.box(0, L, h-3., h-.7, -1.5, .75, WOOD, .22, .7)
            for i in range(n): f.box(L*i/n+.05, L*(i+1)/n-.05, 1.6, h-2.6, -1.2, .1, WOOD, .16, R.uniform(.15, .55))
            if L > 9: [f.box(L*i/round(L/15)-.55, L*i/round(L/15)+.55, 1.6, h-2.4, -1., .6, WOOD, .2, .8) for i in range(round(L/15)+1)]
    for e, a, b in ((0, off(w/2)[0], off(-w/2)[0]), (1, off(-w/2)[-1], off(w/2)[-1])): f = Face(P(*b, z), P(*a, z)); f = f if f.n[:2] @ (np.array((d[0][0], -d[0][1]))*-1 if not e else np.array((d[-1][0], -d[-1][1]))) > 0 else Face(P(*a, z), P(*b, z)); f.box(0, f.len, 0, h-.7, -1., .25, WOOD, .22, .4); f.box(0, f.len, h-3., h-.7, -1., .7, WOOD, .22, .7)
    for i in range(5):
        o = off(top*((i+.5)/5-.5)); t = R.uniform(.45, .9)
        for a, b in zip(o, o[1:]): beam(P(*a, z+h), P(*b, z+h), top/5-.12, 1.4, tone=np.clip(t+R.uniform(-.06, .06), 0, 1), bevel=.12)
    for sd in (1, -1):
        o = off(sd*(top/2+.1)); [beam(P(*a, z+h), P(*b, z+h), .6, 1.6, trimmed, tone=.0, bevel=.15) for a, b in zip(o, o[1:])]
    for a, b in ((off(-top/2)[0], off(top/2)[0]), (off(-top/2)[-1], off(top/2)[-1])): beam(P(*a, z+h), P(*b, z+h), .6, 1.6, trimmed, tone=.0, bevel=.15)
    return z+h+.7

# ---- warmth and light
def flue(pts, rs, kind=BRASS, tone=.6, seg=16):                                                                      # a pipe that swells at its joints; rs: how thick it is at each of the points
    q = np.array(pts, float); m = np.linspace(0, len(q)-1, (len(q)-1)*7+1); c = np.array([np.asarray(catmull(q, t)) for t in m]); rr = np.interp(m, range(len(rs)), rs); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = unit(np.cross(d[0], (.3, .9, .2))); R_ = []; an = np.linspace(0, 2*math.pi, seg+1)
    for o, t, r in zip(c, d, rr): n = unit(n-t*(n @ t)); R_.append(o+(np.cos(an)[:, None]*n+np.sin(an)[:, None]*np.cross(t, n))*r)
    sheet(np.array(R_), kind, tone=tone); return c, d, rr
def teakettle(c, s=1., side_=1):                                                                                     # of red enamel: a round belly, a beak on the left, a handle on the right, a black knob on its lid
    c = np.asarray(c, float); k = side_; q = lambda u, v, h: c+np.array((k*u, v, h))*s; lathe(c, [(r*s, h*s) for r, h in ((0, 0), (3.5, 0), (4.5, .7), (5., 2.4), (4.7, 4.5), (3.7, 6.3), (2.9, 7.), (0, 7.))], RED, 26, tone=.72); lathe(c, [(r*s, h*s) for r, h in ((3.55, .02), (4.1, .05), (4.15, .5), (3.6, .6))], IRON, 24, tone=.5)
    lathe(q(0, 0, 6.9), [(r*s, h*s) for r, h in ((3.2, 0), (3.25, .35), (2.5, 1.1), (1., 1.6), (0, 1.7))], RED, 22, tone=.95); lathe(q(0, 0, 8.4), [(r*s, h*s) for r, h in ((.5, 0), (.45, .5), (1., 1.), (1.05, 1.5), (.6, 2.), (0, 2.1))], IRON, 14, tone=.7)
    flue([q(-3.6, 0, 1.9), q(-5.4, 0, 3.2), q(-6.2, 0, 5.2), q(-7.4, 0, 6.9)], [1.5*s, 1.15*s, .85*s, .75*s], RED, .8, 12); lathe(q(-7.3, 0, 6.8), [(0, 0), (.95*s, 0), (.95*s, .45*s), (0, .46*s)], IRON, 12, (-.55*k, 0, .84), .2)
    flue([q(3.2, 0, 6.5), q(5.4, 0, 7.1), q(6.9, 0, 5.7), q(6.5, 0, 3.6), q(4.5, 0, 2.2)], [.6*s, .7*s, .75*s, .7*s, .6*s], RED, .55, 10); return q(-8., 0, 7.8)
def stove(x, y, z=0., back=10., side_=1, power=-1.3e4, kettle=True, up=0.):                                                # a brass stove as it stands in so many houses: a round belly on a broad foot, a square door with the embers behind it, a red kettle on top, and a pipe that leaves it at the side, climbs in a curve and goes into the wall `back` behind it.  up: no wall is near, so the pipe climbs that high, above everybody's head, and runs back to the wall
    c = P(x, y, z); q = lambda u, v, h: c+(u, v, h); a = At(x, y, z); s = side_
    for u in (-1, 1):
        for v in (-5.2, 4.8): lathe(q(u*6.6, v, 0), [(0, 0), (1.25, 0), (1.45, .6), (.95, 1.5), (1.1, 2.2), (0, 2.2)], BRASS, 12, tone=.5)
    a.box(-7.9, 7.9, -6.5, 6., 2., 3.3, BRASS, .45, .85); a.box(-7., 7., -5.6, 5.2, 3.3, 4.3, BRASS, .35, .45); [a.bar((u*7.2, -5.7, 3.2), (u*5.4, -4.6, 7.4), 1.3, 1.1, BRASS, .9) for u in (-1, 1)]      # its foot, with a brace at each corner
    lathe(q(0, -.3, 4.2), [(0, 0), (4.9, 0), (6.3, 1.1), (7.5, 3.), (8.1, 5.6), (7.9, 8.), (6.9, 10.3), (5.3, 12.1), (4., 13.), (3.9, 13.6), (4.8, 13.9), (5., 14.1), (5., 15.), (0, 15.)], BRASS, 36, tone=.6); lathe(q(0, -.3, 16.9), [(4.2, 0), (4.7, .15), (4.7, .9), (4.1, 1.)], BRASS, 30, tone=.95)
    f = Face(q(-3.8, -7.9, 4.6), q(3.8, -7.9, 4.6)); [f.box(*w, -2.2, .9, BRASS, .3, t) for w, t in (((-.2, 7.8, 7., 8.2), 1.), ((-.2, 7.8, 0, 1.1), .7), ((-.2, 1., 1.1, 7.), .95), ((6.6, 7.8, 1.1, 7.), .6))]; f.box(.9, 6.7, 1., 7.1, -1.9, -.7, GLASS, .1, .2); glow(.30, .05, 1.); [f.box(*w, -.8, .3, IRON, .15, .4) for w in ((1., 6.6, 5.7, 7.), (1., 6.6, 1.1, 2.1), (1., 2., 2.1, 5.7), (5.6, 6.6, 2.1, 5.7))]; [f.box(u-.27, u+.27, 2., 5.8, -.6, .1, IRON, .1, .4) for u in (3.2, 4.4)]; f.box(-.8, 8., -1., -.1, -1.4, 2.1, BRASS, .25, .75); lathe(f.p(6.55, 3.8, .9), [(0, 0), (.4, 0), (.4, .6), (.8, .9), (.6, 1.6), (0, 1.7)], IRON, 10, f.n, .9)
    if up: p, d, r = flue([q(s*5., .6, 11.8), q(s*8.2, .9, 12.8), q(s*10.4, 1.2, 15.), q(s*10.6, 1.4, 19.), q(s*10.7, 2., up-4.), q(s*10.9, 5., up-.4), q(s*11.4, 10., up), *[q(s*(11.4+3.2*t), 10+(back-10)*t, up+.4*t) for t in (.25, .5, .75, 1.)]], [1.6, 1.55, 2.15, 1.75, 1.75, 2.2, 1.8, 1.7, 1.7, 1.7, 1.7], BRASS, .62)
    else: p, d, r = flue([q(s*5., .6, 11.8), q(s*8.2, .9, 12.8), q(s*10.6, 1.3, 14.8), q(s*10.9, 1.9, 19.), q(s*9.7, 2.6, 24.5), q(s*8.4, 3.4, 30.), q(s*8., 4.4, 34.5), q(s*8.9, 6.6, 38.2), q(s*9.8, min(9.4, back-.6), 39.8), q(s*10., back, 40.)], [1.6, 1.55, 2.15, 1.85, 1.5, 1.45, 2.15, 1.9, 1.75, 1.75], BRASS, .62)
    for i in (5, 20, 31, 46) if not up else (5, 20, 34, 48, 62): lathe(p[i]-d[i]*.6, [(r[i]-.1, 0), (r[i]+.5, .1), (r[i]+.5, 1.1), (r[i]-.1, 1.2)], BRASS, 16, d[i], .95)      # the rings where its pieces meet
    lathe(q(s*(14.6 if up else 10.), back-.2, up+.4 if up else 40.), [(1.6, 0), (2.9, 0), (2.9, .5), (2.1, 1.), (1.6, 1.1)], BRASS, 20, (0, -1, 0), .25)
    if kettle: STEAMS.append(teakettle(q(-.4, -.3, 19.2), .92, s))
    if power: lamps.append((q(-.2, -15.5, 8.), power))
def lamps_on(f, u, v, power, two=False): [sconce(f, u+s, v, power/(2 if two else 1)) for s in ((-4.4, 4.4) if two else (0,))]

# ---- cabinets, tables, chairs
def hutch(f, u0, u1, h=36., d=9.6):                                                                                  # a cupboard for the good plates: doors and drawers below, a glazed upper part with a rounded top
    W = u1-u0; m = (u0+u1)/2; f.box(u0, u1, 1.4, 13.6, .3, d-.9, WOOD, .3, .35); f.box(u0-.4, u1+.4, 0, 1.6, .3, d-.4, WOOD, .3, .3); f.box(u0-.9, u1+.9, 13.6, 14.9, .1, d, WOOD, .3, .85)
    for i in range(2):
        a, b = u0+.9+(W-1.8)*i/2, u0+.9+(W-1.8)*(i+1)/2; f.box(a+.2, b-.2, 2.2, 9.6, d-1.1, d-.4, WOOD, .25, .65); f.box(a+1.2, b-1.2, 3.2, 8.6, d-.6, d-.1, WOOD, .3, .3); f.box(a+.2, b-.2, 10.1, 13., d-1.1, d-.4, WOOD, .25, .75); [lathe(f.p(u, v, d-.3), [(0, 0), (.3, 0), (.3, .3), (.62, .6), (.45, 1.), (0, 1.05)], BRASS, 8, f.n, .85) for u, v in ((b-1.1 if i == 0 else a+1.1, 6.2), ((a+b)/2, 11.5))]
    D = d-3.4; f.box(u0, u1, 14.9, h, .2, .9, WOOD, .1, .12); [f.box(a, b, 14.9, h, .2, D, WOOD, .25, .55) for a, b in ((u0, u0+1.3), (u1-1.3, u1))]; f.box(m-.45, m+.45, 14.9, h, D-.8, D, WOOD, .2, .6); f.box(u0-1., u1+1., h, h+1.5, .1, D+1., WOOD, .3, .85); arc = [(m+math.cos(t)*(W/2-.2), h+1.3+math.sin(t)*3.4) for t in np.linspace(0, math.pi, 10)]; [f.bar(a, b, 1.5, .3, D+.4, WOOD) for a, b in zip(arc, arc[1:])]; f.box(u0+2, u1-2, h+1.3, h+3.4, .3, D-.6, WOOD, .3, .35)
    step = (h-14.9)/3
    for i in range(3):
        v = 14.9+i*step; f.box(u0+.5, u1-.5, v-.45, v+.35, .4, D-1., WOOD, .15, .6); n = int((W-3)/3.1)
        for j in range(n):
            u = u0+1.6+(W-3.2)*(j+.5)/n; t = R.random()
            if (i+j) % 3 == 2: lathe(f.p(u, v+.35, D*.55), [(0, 0), (.9, 0), (1.15, .5), (1.25, 2.2), (.9, 2.3), (.8, .6), (0, .5)], (BRASS, PAINT)[j % 2], 12, tone=.7)
            else: r = min(1.5, step*.33); lathe(f.p(u, v+.35+r, 1.6), [(0, 0), (r*.6, .1), (r, .5), (r, .75), (r*.6, .35), (0, .3)], (LINEN, PAINT, PAVING)[int(t*3)], 16, f.n+np.array((0, 0, .22)), .8)
    for a, b in ((u0+1.3, m-.45), (m+.45, u1-1.3)): f.bar((a, h-6.), ((a+b)/2, h-.4), .5, D-.6, D-.15, WOOD); f.bar((b, h-6.), ((a+b)/2, h-.4), .5, D-.6, D-.15, WOOD); f.box((a+b)/2-.22, (a+b)/2+.22, 15., h-6, D-.6, D-.15, WOOD, .1, .6)
def book(c, turn=0., s=1.):                                                                                         # lying open
    ax = turned(turn); [boxes(np.asarray(c)+ax[0]*sd*1.75*s+(0, 0, .55*s), np.stack([ax[0]*math.cos(.12)-np.array((0, 0, sd*math.sin(.12))), ax[1], (0, 0, 1.)]), (1.7*s, 2.2*s, .3*s), LINEN, .12, .85) for sd in (-1, 1)]; boxes(np.asarray(c)+(0, 0, .12*s), ax, (3.7*s, 2.45*s, .14*s), RED, .08, .5)
    for sd in (-1, 1): boxes(np.array([np.asarray(c)+ax[0]*sd*1.75*s+ax[1]*(1.5-.62*j)*s+(0, 0, .98*s) for j in range(6)]), ax, (1.15*s, .11*s, .05), IRON, .02, .3)
def desk(x, y, z=0., w=30., d=13., h=11.4, turn=0., stool_=False):                                                    # a writing desk with drawers; the front, where one sits, looks towards us
    a = At(x, y, z, turn); W, D = w/2, d/2
    for i in range(4): a.box(-W, W, -D+d*i/4+.05, -D+d*(i+1)/4-.05, h-1.3, h, WOOD, .25, R.uniform(.55, .85))
    for s in (-1, 1):
        a.box(s*(W-4.4)-3.6, s*(W-4.4)+3.6, -D+1.2, D-1, 1.2, h-1.3, WOOD, .25, .35); [a.box(s*(W-4.4)-3.1, s*(W-4.4)+3.1, -D+.6, -D+1.4, 1.7+i*2.8, 4.2+i*2.8, WOOD, .2, R.uniform(.6, .8)) for i in range(3)]; [a.turn(s*(W-4.4), -D+.5, 2.6+i*2.8, [(0, 0), (.5, 0), (.5, .7), (0, .8)], BRASS, 8, .9) for i in range(3)]; [a.box(s*(W-4.4)+u-.6, s*(W-4.4)+u+.6, v-.6, v+.6, 0, 1.4, WOOD, .2, .3) for u in (-2.8, 2.8) for v in (-D+1.9, D-1.8)]
    a.box(-W+7.6, W-7.6, D-1.6, D-.9, 3, h-1.3, WOOD, .2, .3); return z+h
def ink(c): lathe(c, [(0, 0), (.8, 0), (.85, .9), (.45, 1.2), (.5, 1.5), (0, 1.5)], PAVING, 10, tone=.2); beam(np.asarray(c)+(0, 0, 1.2), np.asarray(c)+(1.5, .5, 4.6), .32, .12, LINEN, tone=.9)
def bottle(c, s=1., kind=GREEN, tone=.85): lathe(c, [(0, 0), (1.*s, 0), (1.1*s, .3*s), (1.1*s, 2.6*s), (.45*s, 3.7*s), (.42*s, 5.*s), (.55*s, 5.1*s), (.55*s, 5.4*s), (0, 5.4*s)], kind, 12, tone=tone)
def mug(c, kind=BRASS): lathe(c, [(0, 0), (.95, 0), (.95, 1.9), (.75, 1.9), (.7, .4), (0, .4)], kind, 12, tone=.75)
def plate(c, bread=True):
    lathe(c, [(0, 0), (1.3, 0), (2.1, .35), (2.1, .5), (1.2, .25), (0, .2)], PAINT, 18, tone=.8)
    if bread: cushion(np.asarray(c)+(0, 0, .2), 1.25, .85, 1.1, BRICK, .85)
def table(x, y, z=0., r=6.4, h=12., laid=1, small=False):                                                                        # round, with a white cloth that hangs in folds and has a woven border
    r = r if small else max(r, min(r*1.18, 6.7)); TABLES.append((x, y)); c = P(x, y, z); lathe(c, [(0, 0), (1.2, 0), (1.5, 1.6), (1.9, 2.4), (1.2, 3.4), (1.1, 4.4), (1.9, 6), (1.3, 8), (1.1, 8.8), (1.9, h-1.2), (0, h-1.2)], WOOD, 20, tone=.55)
    for t in (.5, 2.1, 3.7, 5.3): d = np.array((math.cos(t), -math.sin(t), 0)); p = [c+d*u+(0, 0, v) for u, v in ((1., 2.9), (2.4, 2.5), (3.7, 1.5), (4.9, .7))]; [beam(a, b, 1.3, 1.5, WOOD, tone=.5, bevel=.3) for a, b in zip(p, p[1:])]      # four feet that curl outwards
    t = np.linspace(0, 2*math.pi, 145); lathe(c, [(r+.02, h-.35), (r-.15, h-.06), (r-.6, h+.02), (0, h+.02)], LINEN, 48, tone=.72); hang = lambda t, k, out=0.: (r+.05+out+.35*np.minimum(k*4, 1)+k*(.35+.85*(.5+.5*np.sin(t*9+np.sin(t*2)*.8))**1.5), h-.35-(5.4+.9*np.sin(t*4+1))*k)
    def skirt(k0, k1, n, kind, tone, out=0.): T, K = np.meshgrid(t, np.linspace(k1, k0, n)); rr, hh = hang(T, K, out); sheet(np.stack([c[0]+np.cos(T)*rr, c[1]+np.sin(T)*rr, c[2]+hh], 2), kind, tone=tone)
    skirt(0, 1, 14, LINEN, .55); skirt(.70, .86, 3, RED, .75, .09); q = lambda u, w: c+(u, w, h)
    if laid: bottle(q(-2.9, 2.1), 1.15); mug(q(2.7, 1.8)); mug(q(-1., -3.5), PAINT); plate(q(2.4, -2.5)); plate(q(-3.7, -.9), False)
    if laid > 1: candle(q(.3, 1.3), 3.8, .6, True)
def chair(x, y, z=0., turn=0., soft=GREEN, tall=20.):                                                               # turned legs, a back that leans and is a little hollow, a carved board in its middle, a thick cushion
    SEATS.append((x, y, turn)); a = At(x, y, z, turn); tall = max(tall, 20.); lean = lambda h: .115*np.maximum(np.asarray(h, float)-7.4, 0); leg = lambda s, v: a.turn(s*3.9, v, 0, [(0, 0), (.62, 0), (.55, 1.), (.85, 2.6), (.6, 3.4), (.95, 4.4), (.95, 5.6), (0, 5.6)], WOOD, 12, .7)
    for s in (-1, 1): leg(s, -3.5); sawn(a, [(s*4.1+u*.72, h) for u, h in ((-1, 0), (1, 0), (1, 7), (.9, tall*.6), (.8, tall-1.6), (-.8, tall-1.6), (-.9, tall*.6), (-1, 7))], 3.0, 4.4, WOOD, .6, lean)
    a.box(-4.8, 4.8, -4.5, 4.3, 7., 8.2, WOOD, .45, .85); a.box(-4.1, 4.1, -4., -3.2, 5.5, 7., WOOD, .25, .6); [a.box(s*4.-.4, s*4.+.4, -3.2, 3., 5.6, 7., WOOD, .2, .5) for s in (-1, 1)]; [a.bar((s*3.9, -3.3, 3.), (s*3.9, 3.4, 3.), .75, .75, tone=.5) for s in (-1, 1)]; a.bar((-3.9, 0, 3.), (3.9, 0, 3.), .75, .75, tone=.5)
    U = np.linspace(-5.1, 5.1, 15); top = lambda u: tall+.1+1.5*np.cos(u*math.pi/10.2)**1.2-.5*(np.abs(u) > 4.6); sawn(a, [(u, tall-3.1+.7*math.cos(u*math.pi/10.2)) for u in U]+[(u, float(top(min(max(u, -5.09), 5.09)))) for u in U[::-1]], 2.9, 4.5, WOOD, .9, lean)
    sawn(a, [(-3.6, 9.9), (3.6, 9.9), (3.6, 11.1), (-3.6, 11.1)], 3.2, 4.2, WOOD, .65, lean); K = np.linspace(0, 1, 11); wide = 1.05+.85*np.sin(K*math.pi)**2*(1-.25*K)+.5*(1-K)**6; H_ = 11.+K*(tall-13.6); sawn(a, [(w, h) for w, h in zip(wide, H_)]+[(-w, h) for w, h in zip(wide[::-1], H_[::-1])], 3.3, 4., WOOD, .8, lean)
    for s in (-1, 1): p = [a.p(s*2.75, 3.65+float(lean(h)), h) for h in (11., tall-2.8)]; limb(p[0], p[1], .42, .42, WOOD, 9, .65)
    if soft is not None: cushion(a.p(0, -.3, 8.), 4.1, 3.7, 1.9, soft, .78, a.ax); [ball(a.p(u, v, 9.55), .34, BRASS, .9, seg=8) for u, v in ((-1.4, -1.5), (1.4, -1.5), (-1.4, .9), (1.4, .9))]
def armchair(x, y, z=0., turn=0.):                                                                                  # carved, with green cushions and a back taller than whoever sits in it
    SEATS.append((x, y, turn)); a = At(x, y, z, turn); [a.turn(s*5.2, v, 0, [(0, 0), (1.1, 0), (.7, 1), (.95, 3), (.95, t), (1.3, t+.6), (.8, t+1.5), (0, t+1.9)], WOOD, 12, .75) for s in (-1, 1) for v, t in ((-4.4, 10.4), (4.2, 22.4))]; a.box(-5.4, 5.4, -4.6, 4.4, 3.4, 5.6, WOOD, .3, .5); cushion(a.p(0, -.4, 5.5), 4.7, 4.2, 2.6, GREEN, .75, a.ax)
    for s in (-1, 1): a.box(s*5.2-1., s*5.2+1., -5., 3.6, 10.6, 12., WOOD, .4, .85); [a.turn(s*5.2, v, 5.6, [(.3, 0), (.6, .8), (.35, 2.4), (.6, 4), (.3, 5)], WOOD, 8, .6) for v in (-1.8, .8)]
    a.box(-4.3, 4.3, 3.8, 4.7, 7.6, 22.4, WOOD, .3, .4); f = Face(a.p(-3.6, 3.9, 0), a.p(3.6, 3.9, 0)); u, v = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 22)); e = np.minimum(np.minimum(u, 1-u)*7.2, np.minimum(v, 1-v)*13.4); q = f.o+(u*7.2)[..., None]*f.u+(8.6+v*13.4)[..., None]*f.z+(.2+1.25*np.sqrt(np.clip(e/1.5, 0, 1))-.35*(np.cos(u*2*math.pi*2)*np.cos(v*2*math.pi*3) < -.86))[..., None]*f.n; sheet(q, GREEN, tone=.72)
    arc = [(5.6*math.cos(t), 22.6+3.4*math.sin(t)) for t in np.linspace(0, math.pi, 9)]; [a.bar((p[0], 4.2, p[1]), (r[0], 4.2, r[1]), 1.3, 1.7, tone=.8) for p, r in zip(arc, arc[1:])]; a.box(-4.4, 4.4, 3.9, 4.6, 22.2, 24.4, WOOD, .3, .5); ball(a.p(0, 4., 26.4), 1., BRASS, .9)
def bench(x0, x1, y, z=0.): W = x1-x0; a = At((x0+x1)/2, y, z); [a.box(-W/2, W/2, v-1.25, v+1.25, 6., 7., WOOD, .25, R.uniform(.6, .85)) for v in (-1.35, 1.35)]; [a.box(s*(W/2-2)-.7, s*(W/2-2)+.7, -2.2, 2.2, 0, 6., WOOD, .25, .4) for s in (-1, 1)]; a.box(-W/2+2, W/2-2, -.5, .5, 2.6, 3.8, WOOD, .2, .5)

# ---- things that stand about
def pot(x, y, z=0., s=1.): lathe(P(x, y, z), [(0, 0), (3.2*s, 0), (3.4*s, .6*s), (5.*s, 2.4*s), (5.5*s, 4.8*s), (4.8*s, 7.2*s), (4.1*s, 8.2*s), (4.9*s, 9.*s), (4.9*s, 9.7*s), (4.*s, 9.7*s), (3.9*s, 8.4*s), (4.4*s, 6.*s), (3.*s, 3.*s), (0, 2.6*s)], BRASS, 24, tone=.6); lathe(P(x, y, z+3.9*s), [(5.3*s, 0), (5.75*s, .2), (5.75*s, 1.), (5.4*s, 1.2)], BRASS, 24, tone=.95)
def cask(x, y, z=0., full=None):                                                                                    # an open barrel: full of apples, or of water
    G.up = z; barrel(x, y, False); G.up = 0.
    if full == 'apples': [ball(P(x+math.cos(t)*r, y+math.sin(t)*r, z+12.9+h), 1.35, (RED, RED, GREEN)[i % 3], .95, .9, 9) for i, (t, r, h) in enumerate([(k*1.05, 3., 0) for k in range(6)]+[(k*2.1+.4, 1.5, .9) for k in range(3)]+[(0, 0, 1.6)])]
def roses(c, s=1.):                                                                                                 # red ones in a golden vase
    c = np.asarray(c, float); lathe(c, [(0, 0), (1.7*s, 0), (1.5*s, .5*s), (2.6*s, 1.8*s), (3.*s, 3.4*s), (2.2*s, 5.2*s), (1.7*s, 5.8*s), (2.3*s, 6.6*s), (1.8*s, 6.6*s), (0, 5.6*s)], BRASS, 20, tone=.75); k = 13
    for i in range(k):
        t = i*2.4; r = 4.4*s*math.sqrt((i+.4)/k); h = (12.6-r*r*.13/s)*s+R.uniform(-.4, .4); q = c+(math.cos(t)*r, math.sin(t)*r*.8, h); beam(c+(math.cos(t)*.8*s, math.sin(t)*.8*s, 6*s), q, .3, .3, GREEN, tone=.6); lathe(q-(0, 0, .9*s), [(.3*s, 0), (1.25*s, .5*s), (1.55*s, 1.5*s), (1.2*s, 2.3*s), (.95*s, 1.9*s), (.8*s, 2.6*s), (.4*s, 2.3*s), (0, 2.7*s)], RED, 9, (math.cos(t)*r*.09, math.sin(t)*r*.09, 1), R.uniform(.75, 1.))
        for j in range(3): e = t+j*2.1+.6; m = c+(math.cos(t)*r*.8, math.sin(t)*r*.65, h*.72+R.uniform(-1, 1)); boxes(m+(math.cos(e)*1.3*s, math.sin(e)*1.3*s, 0), np.stack([(math.cos(e)*.92, math.sin(e)*.92, .38), (-math.sin(e), math.cos(e), 0), np.cross((math.cos(e)*.92, math.sin(e)*.92, .38), (-math.sin(e), math.cos(e), 0))]), (1.4*s, .75*s, .1), GREEN, .06, R.uniform(.5, 1.))
def fern(x, y, z=0., s=1.):
    c = P(x, y, z); lathe(c, [(0, 0), (2.6*s, 0), (3.5*s, 5.*s), (3.9*s, 5.*s), (3.9*s, 6.2*s), (3.2*s, 6.2*s), (3.1*s, 5.2*s), (0, 5.2*s)], BRICK, 18, tone=.6)
    for i in range(20):
        t = i*2.4+R.uniform(-.2, .2); L = R.uniform(6, 9.5)*s; up = R.uniform(.6, 1.5); u = np.linspace(0, 1, 9); r = u*L*.8; h = 5.6*s+L*(up*u-1.05*u*u); w = .85*s*np.sin(np.clip(u*1.05+.08, 0, 1)*math.pi)**.6+.05; m = np.stack([c[0]+math.cos(t)*r, c[1]+math.sin(t)*r, c[2]+h], 1); sd = np.array((-math.sin(t), math.cos(t), 0)); q = np.stack([m-sd*w[:, None], m+(0, 0, -.12), m+sd*w[:, None]], 1); sheet(q[::-1], GREEN, tone=R.uniform(.5, 1.)); sheet(q[:, ::-1][::-1], GREEN, tone=.4)
def till(x, y, z, turn=0.):                                                                                         # an old cash register: black iron, brass, rows of round keys
    a = At(x, y, z, turn); a.box(-3.6, 3.6, -3., 3., 0, 2.4, IRON, .3, .7); a.box(-3.1, 3.1, -3.25, -2.9, .5, 1.9, BRASS, .15, .6); a.box(-3.3, 3.3, -.2, 2.9, 2.4, 7.2, IRON, .5, .8); a.box(-2.6, 2.6, -.5, -.1, 5., 6.7, LINEN, .1, .8); a.box(-3.5, 3.5, -.3, 3., 7.2, 8.2, BRASS, .3, .7)
    for r in range(3): [a.turn(u, -2.4+r*.8, 2.4+r*.75, [(0, 0), (.16, 0), (.16, .7), (.42, .7), (.42, 1.), (0, 1.1)], LINEN if r else BRASS, 8, .9) for u in np.linspace(-2.6, 2.6, 6)]
    a.bar((3.4, 1.2, 4.6), (4.6, 1.2, 4.6), .5, .5, BRASS); a.bar((4.5, 1.2, 4.6), (4.5, -1., 6.6), .5, .5, BRASS); ball(a.p(4.5, -1.2, 6.8), .6, WOOD, .8)
def shelf(f, u0, u1, v, d=4.6): f.box(u0, u1, v-1.1, v, .3, d, WOOD, .25, .8); n = max(2, round((u1-u0)/16)); [f.bar((u, v-4.6), (u, v-1.1), 1., .5, d*.72, WOOD) for u in np.linspace(u0+1.6, u1-1.6, n)]
def potions(f, u0, u1, v, w=2.6, s=1.):                                                                             # flasks with coloured drinks
    u = u0+1.2
    while u < u1-1.:
        k = R.choice([RED, GREEN, BRASS, LINEN, PAVING, RED, GREEN]); m = R.integers(0, 3); g = s*R.uniform(.85, 1.1)
        if m == 0: lathe(f.p(u, v, w), [(0, 0), (.9*g, 0), (1.35*g, .8*g), (1.2*g, 1.9*g), (.45*g, 2.7*g), (.42*g, 3.6*g), (.62*g, 3.7*g), (.62*g, 4.*g), (0, 4.*g)], k, 12, tone=.9)
        elif m == 1: bottle(f.p(u, v, w), .8*g, k, .9)
        else: lathe(f.p(u, v, w), [(0, 0), (1.05*g, 0), (1.05*g, 2.2*g), (.8*g, 2.5*g), (.8*g, 2.9*g), (0, 2.9*g)], k, 10, tone=.85); lathe(f.p(u, v+2.8*g, w), [(.95*g, 0), (.95*g, .6*g), (0, .7*g)], WOOD, 10, tone=.7)
        u += R.uniform(2.7, 3.5)*s

# ---- signs, and wares on the wall
def sign(f, u, v, what, w=12.5, h=11.5):
    f.box(u-w/2, u+w/2, v-h/2, v+h/2, .5, 1.4, WOOD, .2, .3); [f.box(u-w/2+w*i/3+.05, u-w/2+w*(i+1)/3-.05, v-h/2+.4, v+h/2-.4, 1.2, 1.7, WOOD, .15, R.uniform(.6, .9)) for i in range(3)]; [f.box(a, b, c, d, .5, 2.3, WOOD, .25, .7) for a, b, c, d in ((u-w/2-.6, u+w/2+.6, v+h/2-.9, v+h/2+.5), (u-w/2-.6, u+w/2+.6, v-h/2-.5, v-h/2+.9), (u-w/2-.6, u-w/2+.8, v-h/2, v+h/2), (u+w/2-.8, u+w/2+.6, v-h/2, v+h/2))]; [f.box(u+a*(w/2-.1)-.4, u+a*(w/2-.1)+.4, v+b*(h/2-.2)-.4, v+b*(h/2-.2)+.4, 2.1, 2.7, STEEL, .2, .8) for a in (-1, 1) for b in (-1, 1)]; B = lambda a, b, t, k=STEEL: f.bar((u+a[0], v+a[1]), (u+b[0], v+b[1]), t, 1.7, 2.6, k)
    if what == 'sword': B((-4.2, 0), (2.4, 0), 1.3); B((-5.2, 0), (-4.2, 0), .7); B((2.4, -1.9), (2.4, 1.9), .9, BRASS); B((2.6, 0), (4.6, 0), .8, BRASS)
    if what == 'shield': q = [(-3.2, 3.), (3.2, 3.), (3.1, .2), (1.9, -2.3), (0, -3.8), (-1.9, -2.3), (-3.1, .2)]; [B(a, b, 1.) for a, b in zip(q, q[1:]+q[:1])]; f.box(u-2.6, u+2.6, v-.9, v+2.7, 1.6, 2.2, PAVING, .2, .7); f.box(u-1.4, u+1.4, v-2.6, v-.6, 1.6, 2.2, PAVING, .2, .7); B((0, 2.6), (0, -3.), .9); B((-2.6, .9), (2.6, .9), .9)
    if what == 'bed': B((-4.6, -2.6), (-4.6, 2.2), .9); B((4.6, -2.6), (4.6, .4), .9); B((-4.6, -1.), (4.6, -1.), 1.7); B((-3.8, .7), (-1.6, .7), 1.4, LINEN); B((-1.4, .4), (4.2, .1), 1., LINEN)
    if what == 'drink': B((-2.8, -2.8), (-2.8, 1.8), 2.2); B((-2.8, 1.8), (-2.8, 3.8), .9); B((1.6, -2.6), (1.6, .6), 3.); B((3.6, -.2), (3.6, -1.8), .7); B((2.8, .1), (3.8, .1), .7)
    if what == 'potion': lathe(f.p(u, v-1., 1.7), [(3., 0), (3., .7), (2.4, 1.), (0, 1.)], STEEL, 20, f.n, .5); lathe(f.p(u, v-1.1, 2.6), [(2., 0), (1.6, .4), (0, .5)], RED, 18, f.n, .9); B((0, 1.4), (0, 3.6), 1.5); B((-1.3, 3.7), (1.3, 3.7), .8)
    if what == 'ring': [B((2.8*math.cos(t), -1+2.8*math.sin(t)), (2.8*math.cos(t+.52), -1+2.8*math.sin(t+.52)), .9, BRASS) for t in np.arange(12)*math.pi/6]; lathe(f.p(u, v+2.6, 1.9), [(0, 0), (1.5, .1), (1.6, .8), (.8, 1.5), (0, 1.5)], RED, 6, f.n, 1.)
def sword(f, u, v, L=17., lean=90., w=1.2, out=1.):                                                                 # u, v: the guard; lean: where the point shows, in degrees, 0 = to the right
    d = np.array((math.cos(math.radians(lean)), math.sin(math.radians(lean)))); n = np.array((-d[1], d[0])); p = lambda a, b=0.: tuple(np.array((u, v))+d*a+n*b); f.bar(p(0), p(L*.86), w, out, out+.5, STEEL); f.bar(p(L*.86), p(L), w*.55, out+.05, out+.45, STEEL); f.bar(p(.6), p(L*.8), w*.22, out+.4, out+.75, PAVING); f.bar(p(0, -2.1), p(0, 2.1), .85, out-.15, out+.9, BRASS); f.bar(p(-3.2), p(0), .8, out, out+.75, RED); ball(f.p(*p(-3.6), out+.35), .7, BRASS, .9)
def shield(f, u, v, r=5., kind=RED, out=.8): lathe(f.p(u, v, out), [(r, 0), (r, .6), (r*.9, 1.1), (r*.84, .8), (0, 1.5)], STEEL, 26, f.n, .5); lathe(f.p(u, v, out+.75), [(r*.82, .05), (r*.4, .55), (r*.3, .6)], kind, 26, f.n, .85); lathe(f.p(u, v, out+1.2), [(r*.32, 0), (r*.3, .5), (r*.12, 1.2), (0, 1.3)], BRASS, 16, f.n, .8); [ball(f.p(u+math.cos(t)*r*.92, v+math.sin(t)*r*.92, out+1.), .35, BRASS, 1., seg=6) for t in np.arange(8)*math.pi/4]
def kite(f, u, v, h=13., kind=PAVING, out=.8):                                                                      # a long shield with a cross
    y = np.linspace(0, 1, 14); wd = h*.36*np.where(y < .45, np.sqrt(np.clip(y/.45, 0, 1))**1.1, 1-.10*((y-.45)/.55)**3); a = np.linspace(-1, 1, 13); A, Y = np.meshgrid(a, y); W_ = np.interp(Y, y, wd); q = f.o+(u+A*W_)[..., None]*f.u+(v-h/2+Y*h)[..., None]*f.z+(out+1.5*(1-A*A))[..., None]*f.n; sheet(q, STEEL, tone=.45); q2 = f.o+(u+A*W_*.84)[..., None]*f.u+(v-h/2+.8+Y*(h-1.6))[..., None]*f.z+(out+.35+1.5*(1-A*A))[..., None]*f.n; sheet(q2, kind, tone=.75); f.bar((u, v-h/2+1.4), (u, v+h/2-.8), .9, out+1.7, out+2.2, BRASS); f.bar((u-h*.27, v+h*.16), (u+h*.27, v+h*.16), .9, out+1.5, out+2.2, BRASS)
def helmet(c, s=1.): c = np.asarray(c, float); lathe(c, [(0, 0), (2.1*s, 0), (2.5*s, .8*s), (2.5*s, 3.*s), (2.1*s, 4.4*s), (1.2*s, 5.4*s), (0, 5.8*s)], STEEL, 18, tone=.6); boxes(c+(0, -2.5*s, 2.6*s), I3, (1.7*s, .3*s, .3*s), IRON, .05, 0); boxes(c+(0, -2.55*s, 1.3*s), I3, (.3*s, .3*s, 1.2*s), BRASS, .1, .9); boxes(c+(0, .2*s, 5.6*s), I3, (.3*s, 2.2*s, .8*s), BRASS, .2, .9); lathe(c, [(2.2*s, 0), (2.75*s, .1), (2.75*s, .7*s), (2.4*s, .8*s)], BRASS, 18, tone=.8)
def arms_barrel(x, y, z=0.):                                                                                        # swords and spears in a barrel
    G.up = z; barrel(x, y, False); G.up = 0.
    for i, (t, r, L) in enumerate(((.3, 2.6, 20), (1.5, 2.2, 25), (2.6, 2.7, 18), (3.6, 2.3, 22), (4.7, 2.7, 19), (5.6, 2., 26))):
        a = P(x+math.cos(t)*r*.6, y+math.sin(t)*r*.6, z+9); d = unit((math.cos(t)*.16+R.uniform(-.05, .05), -math.sin(t)*.12, 1.)); b = a+d*(L-6)
        if i % 2: beam(a, b, .75, .75, tone=.7); lathe(b, [(.5, 0), (1., .9), (.6, 2.4), (0, 4.4)], STEEL, 6, d, .8, .45)
        else: beam(a, b-d*3.4, .9, .35, STEEL, tone=.6); s = unit(np.cross(d, (0, 1, 0))); beam(b-d*3.2-s*1.8, b-d*3.2+s*1.8, .7, .7, BRASS); beam(b-d*3, b, .65, .65, RED, tone=.6); ball(b+d*.3, .6, BRASS, .9)
def blackboard(f, u0, u1, v0, v1):                                                                                  # what the beginners learn today
    f = proud(f); f.box(u0, u1, v0, v1, .4, 1.1, SLATE, .1, .12); [f.box(a, b, c, d, .3, 2., WOOD, .25, .75) for a, b, c, d in ((u0-1.2, u1+1.2, v1, v1+1.3), (u0-1.2, u1+1.2, v0-1.3, v0), (u0-1.3, u0, v0, v1), (u1, u1+1.3, v0, v1))]; f.box(u0, u1, v0-1.7, v0-1.1, .4, 3.4, WOOD, .2, .6); [f.box(u0+3+i*2.2, u0+4.4+i*2.2, v0-1.1, v0-.75, 2.2, 2.7, LINEN, .1, 1.) for i in range(3)]; L = lambda a, b, t=.34: f.bar((u0+a[0], v0+a[1]), (u0+b[0], v0+b[1]), t, 1.05, 1.22, LINEN); W, H = u1-u0, v1-v0
    L((4, H*.30), (4+7, H*.72), .5); L((5., H*.52), (7.6, H*.36), .5); L((13.5, H*.34), (13.5, H*.70), .5); L((13.5, H*.70), (20, H*.70), .5); L((20, H*.70), (20, H*.44), .5); L((20, H*.44), (16.8, H*.26), .5); L((16.8, H*.26), (13.5, H*.34), .5)
    for j in range(4): e = H*(.76-.17*j); a = 24.; [L((a+i*2.3, e+R.uniform(-.2, .2)), (a+i*2.3+R.uniform(1., 1.7), e+R.uniform(-.2, .2))) for i in range(int((W-a-2)/2.3))]
def chart(f, u, v, w=17., h=12.):                                                                                   # a map of the land on parchment
    f = proud(f); f.box(u-w/2, u+w/2, v-h/2, v+h/2, .4, .7, LINEN, .05, .15); [f.box(u-w/2-.6, u+w/2+.6, y-.55, y+.55, .3, 1.5, WOOD, .3, .6) for y in (v-h/2, v+h/2)]; t = np.linspace(0, 2*math.pi, 15); L = lambda q, k, s: [f.bar(a, b, s, .65, .85, k) for a, b in zip(q, q[1:])]
    L([(u-3.4+math.cos(a)*(3.4+.7*math.sin(3*a)), v+.8+math.sin(a)*(3.1+.6*math.cos(2*a))) for a in t], BRICK, .45); L([(u+4.6+math.cos(a)*(2.2+.4*math.sin(4*a)), v-1.4+math.sin(a)*2.6) for a in t], GREEN, .45); L([(u-4, v+1), (u-1, v-.5), (u+1.6, v-2.8), (u+4.4, v-1.6)], RED, .3); ball(f.p(u-4, v+1, .8), .5, RED, 1., seg=6)
def picture(f, u, v, w=13., h=10.):                                                                                 # the mountains above the town, in a golden frame
    f = proud(f); f.box(u-w/2, u+w/2, v-h/2, v+h/2, .4, .8, PAVING, .05, .45); f.box(u-w/2, u+w/2, v-h/2, v-h*.18, .7, .95, SNOW, .05, .4)
    for a, r, t in ((-.22, .46, .5), (.20, .58, .55), (.02, .36, .6)): n = 9; [f.box(u+a*w-r*w/2*(1-j/n), u+a*w+r*w/2*(1-j/n), v-h*.18+j*r*h/n*.95, v-h*.18+(j+1)*r*h/n*.95+.05, .72, .92+.02*t, SNOW if j > n*.55 else STONE, .02, .6) for j in range(n)]
    [f.box(*q, .3, 1.8, BRASS, .3, .7) for q in ((u-w/2-1, u+w/2+1, v+h/2, v+h/2+1.1), (u-w/2-1, u+w/2+1, v-h/2-1.1, v-h/2), (u-w/2-1.1, u-w/2, v-h/2, v+h/2), (u+w/2, u+w/2+1.1, v-h/2, v+h/2))]
def keys(f, u, v, n=5):                                                                                             # the keys of the rooms on their hooks
    f = proud(f, .6); W = n*3.4+1.6; f.box(u-W/2, u+W/2, v-4.4, v+3., .4, 1.2, WOOD, .25, .55); f.box(u-W/2-.5, u+W/2+.5, v+3., v+4., .3, 1.9, WOOD, .25, .85)
    for i in range(n): a = u+(i-(n-1)/2)*3.4; f.box(a-.25, a+.25, v+1., v+1.5, 1.1, 2., IRON, .1, .8); lathe(f.p(a, v+.1, 1.3), [(.5, 0), (.95, 0), (.95, .4), (.5, .4)], BRASS, 10, f.n, .9); f.bar((a, v-.7), (a, v-3.2), .4, 1.3, 1.7, BRASS); f.bar((a, v-3.), (a+.9, v-3.), .5, 1.3, 1.7, BRASS)
def corner_braces(f, H, s=19., ends=(1, 1)):                                                                        # slanting timbers in the upper corners of a wall
    for on, a, b in ((ends[0], (.4, H-s-5), (s, H-5.4)), (ends[1], (f.len-.4, H-s-5), (f.len-s, H-5.4))):
        if on: f.bar(a, b, 3.2, .4, 3., WOOD); d = np.array((b[0]-a[0], b[1]-a[1]))/s; [f.box(a[0]+d[0]*t-.5, a[0]+d[0]*t+.5, a[1]+d[1]*t-.5, a[1]+d[1]*t+.5, 2.8, 3.4, STEEL, .2, .5) for t in (s*.2, s*.8)]
def peg_rail(f, u0, u1, v, things=()):                                                                              # a board with pegs; things: (how far along, material or None)
    f.box(u0, u1, v-1.1, v+1.1, .3, 1.3, WOOD, .25, .7); n = max(2, round((u1-u0)/5)); [lathe(f.p(u0+(u1-u0)*(i+.5)/n, v, 1.2), [(.35, 0), (.35, 2.), (.65, 2.3), (0, 2.7)], WOOD, 8, f.n, .8) for i in range(n)]

# ---- fire
def fireplace(x, y, z, H, deep, w=42., tall=1., tools=True, power=-5.2e4):                                           # of brick; x its middle, y its front, `deep` how far the wall is behind the front
    f = north(x-w/2, x+w/2, y, z); a = (w/2, 5.5, 8.2); br = dict(h=2.7, wide=(4.6, 7.4), kind=BRICK, bevel=.28, spread=.38); Y = y-deep; G.name('fireplace'); courses(f, 0, 19, arch=a, thick=2.4, back=False, **br); voussoirs(f, a); S = lambda p, q, v0, v1, t=2.: courses(Face(P(*p, z), P(*q, z)), v0, v1, thick=t, back=False, **br)
    S((x-w/2, Y), (x-w/2, y), 0, 19); S((x+w/2, y), (x+w/2, Y), 0, 19); courses(north(x-10, x+10, y-10, z), 0, 16, thick=.5, back=False, h=2.7, wide=(4.6, 7.4), kind=BRICK, spread=.12); G.s[-1][:, 0] *= .3
    for p, q in (((x-8.8, y-1.5), (x-8.8, y-10)), ((x+8.8, y-10), (x+8.8, y-1.5))): courses(Face(P(*p, z), P(*q, z)), 0, 13, thick=.5, back=False, h=2.7, wide=(4., 7.), kind=BRICK, spread=.15); G.s[-1][:, 0] *= .4
    boxes(P(x, y-6, z+16.6), I3, (w/2-.4, 4.6, 2.2), BRICK, .2, .0); [f.box(-1.4+(w+2.8)*i/9+.1, -1.4+(w+2.8)*(i+1)/9-.1, 19.1, 22.3, -deep+1, 2.4, BRICK, .4, R.uniform(.7, 1.)) for i in range(9)]; f.box(-2.4, w+2.4, 22.3, 23.9, -deep+1, 3.3, WOOD, .45, .8)
    def corner(u, yy, v0, v1, s):                                                                                    # long and short bricks take turns, as a mason lays them
        n = max(1, round((v1-v0)/2.7)); hh = (v1-v0)/n
        for i in range(n): L, D = (4.6, 2.6) if i % 2 else (2.6, 4.6); D = min(D, max(deep-(y-yy)-.4, 1.)); boxes(P(u-s*(L/2-.45), yy-D/2+.45, z+v0+(i+.5)*hh), I3, (L/2, D/2, hh/2-.1), BRICK, .32, R.uniform(.45, .85))
    for m, v0, v1, back in ((2.5, 23.9, 32, 5.5), (6.5, 32, 38, 6.2), (10.5, 38, H+4, 7)):
        q = north(x-w/2+m, x+w/2-m, y-back, z); thick = max(deep-back-1, 1.5); boxes(P(x, y-back-thick/2-.6, z+(v0+v1)/2), I3, (w/2-m-1., thick/2, (v1-v0)/2), BRICK, .1, .05); courses(north(x-w/2+m+1.6, x+w/2-m-1.6, y-back, z), v0, v1, thick=1.4, back=False, **br); S((x-w/2+m, Y+.5), (x-w/2+m, y-back-3), v0, v1, 1.2); S((x+w/2-m, y-back-3), (x+w/2-m, Y+.5), v0, v1, 1.2); [corner(x+s_*(w/2-m), y-back, v0, v1, s_) for s_ in (-1, 1)]
        if v1 < H: L = q.len; n_ = 5; [q.box(-.7+(L+1.4)*i/n_+.08, -.7+(L+1.4)*(i+1)/n_-.08, v1-1., v1+.9, -min(5.6, deep-back), 1.5, COBBLE, .45, R.uniform(.6, .9)) for i in range(n_)]
    for s_ in (-1, 1): corner(x+s_*w/2, y, 0, 19, s_); k_ = At(x+s_*(w/2-3.2), y, z); [k_.box(-a_, a_, -b_, 1., c0, c1, WOOD, .35, t_) for a_, b_, c0, c1, t_ in ((1.5, 1.6, 14.6, 16.6, .5), (1.9, 2.6, 16.6, 18.6, .65), (2.3, 3.5, 18.6, 20.4, .8))]      # carved brackets under the shelf
    f.box(-1.6, w+1.6, 20.5, 22.2, 1.2, 2.9, WOOD, .3, .45)
    for i in range(5): f.box(w/2-16+6.4*i+.1, w/2-9.6+6.4*i-.1, -.4, .5, 1., 5.6+R.uniform(-.3, .3), COBBLE, .3, R.uniform(.2, .6))
    G.name('fire'); c = P(x, y-5, z)
    for v in (-2.2, 2.2): beam(c+(-7, v, 2.2), c+(7, v, 2.2), .8, .8, IRON, tone=.7); [beam(c+(s*6.4, v, 0), c+(s*6.4, v, 5.4 if v < 0 else 2.4), .9, .9, IRON, tone=.7) for s in (-1, 1)]
    for p, q, r in (((-7, 1.6, 3.6), (6.6, .4, 3.8), 1.45), ((-6.2, -1.4, 3.5), (7, -1.1, 3.4), 1.3), ((-5, -.4, 5.7), (5.4, 1.1, 6.1), 1.2)): limb(c+np.array(p), c+np.array(q), r, r*.9, WOOD, 10, .0)
    boxes(np.array([c+(R.uniform(-6.6, 6.6), R.uniform(-3, 3), R.uniform(.5, 1.6)) for _ in range(60)]), turned(.4), (.75, .7, .55), GLASS, .2); glow(.10, .02, 1.)
    for u, v, h, r, e in ((-4.6, .3, 5.6, 1.5, .10), (-2.4, -.6, 9.4, 1.9, .13), (.5, .7, 11.2, 2.2, .15), (3., -.5, 8., 1.7, .12), (5., .5, 5, 1.2, .09), (-.9, -1.4, 6., 1.35, .30), (1.7, -1.6, 5.2, 1.1, .32), (-2.9, -1.5, 4., .9, .28), (.5, -1.9, 4.2, 1., .42), (3.3, -1.7, 3.6, .8, .30)):      # tall orange tongues at the back, small bright ones in front
        k = np.linspace(0, 1, 12); th = np.linspace(0, 2*math.pi, 11); T, K = np.meshgrid(th, k); rr = r*np.sin(np.clip(K*1.25+.10, 0, 1)*math.pi*.92)**.8*(1-K)**.45+.02; sway = .9*np.sin(K*3.4+u)*K; sheet(np.stack([c[0]+u+sway+np.cos(T)*rr, c[1]+v+np.sin(T)*rr*.55, c[2]+3.6+K*h], 2), GLASS, tone=.5); glow(e, .05 if e > .2 else .0, 1.)
    lamps.append((P(x, y+5.5, z+13), power)); return f
def fire_tools(x, y, z=0.): q = P(x, y, z); lathe(q, [(0, 0), (2.2, 0), (2.2, .6), (.5, 1.), (.5, 14), (1.6, 14.4), (1.6, 15), (0, 15.4)], IRON, 12, tone=.7); [beam(q+(s*1.4, -1., 2.), q+(s*1.4, -.6, 13.6), .5, .5, IRON, tone=.9) for s in (-1, 0, 1)]; boxes(q+(-1.4, -1., 3), I3, (1.1, .25, 1.6), IRON, .2, .9); boxes(q+(1.4, -1., 2.8), I3, (.9, .6, 1.2), WOOD, .3, .8)

# ---- rugs
def great(u, v, W, H):                                                                                                 # gold and green on brown: a border of bands, a field of lozenges with a star in each
    e = np.minimum(W/2-np.abs(u), H/2-np.abs(v)); a = np.abs((u/12.4+.5) % 1-.5)*2; b = np.abs((v/11.6+.5) % 1-.5)*2; d = a+b; k = np.full(u.shape, WOOD); t = np.full(u.shape, .6); s = lambda m, kk, tt: (k.__setitem__(m, kk), t.__setitem__(m, tt))
    s(np.abs(d-1) < .16, BRASS, .16); s(np.abs(d-1) < .05, GREEN, .8); s(d < .56, GREEN, .7); s(d < .34, BRASS, .32); s(d < .15, RED, .9); s(d > 1.60, RED, .75); s(d > 1.82, BRASS, .5)
    s(e < 9.4, WOOD, .45); s((e > 7.4) & (e < 8.4), BRASS, .40); z = np.where(H/2-np.abs(v) < W/2-np.abs(u), u, v); q = np.abs((z/6+.5) % 1-.5)*6; m = (e < 7) & (e > 2.6); s(m & (q < 2.4-np.abs(e-4.8)), GREEN, .75); s(m & (q < 1.2-np.abs(e-4.8)), BRASS, .55); s(e < 2.4, BRASS, .15); s(e < 1.2, GREEN, .55); return k, t
def _weave(u, v, W, H, kind, tone): e = np.minimum(W/2-np.abs(u), H/2-np.abs(v)); k = np.full(u.shape, kind); t = np.full(u.shape, tone); return e, k, t, lambda m, kk, tt: (k.__setitem__(m, kk), t.__setitem__(m, tt))
def _along(u, v, W, H, step): n = lambda z, L: (z/(L/max(1, round(L/step)))+.5) % 1-.5; return np.where(H/2-np.abs(v) < W/2-np.abs(u), n(u, W), n(v, H))      # how far from the middle of the next figure along the border
def ochre(u, v, W, H):                                                                                              # gold on green, crosses in lozenges, the rug of the better rooms
    e, k, t, s = _weave(u, v, W, H, BRASS, .12); nx, ny = max(1, round((W-15)/12)), max(1, round((H-15)/12)); a = np.abs((u/((W-15)/nx)+nx/2) % 1-.5)*2; b = np.abs((v/((H-15)/ny)+ny/2) % 1-.5)*2; d = a+b
    s(np.abs(d-1) < .2, GREEN, .5); s(d < .44, GREEN, .7); s((d < .44) & ((a < .1) | (b < .1)), LINEN, .3); s(d > 1.7, RED, .6); s(e < 7.5, GREEN, .35); s((e < 7.5) & (e > 6.5), LINEN, .2); q = np.abs(_along(u, v, W, H, 6))*6; s((e < 5.6) & (e > 1.8) & (q+np.abs(e-3.7) < 1.9), BRASS, .5); s(e < 1.2, BRASS, .2); return k, t
def russet(u, v, W, H):                                                                                             # red brown with a pale and a green zigzag and a dark border
    e, k, t, s = _weave(u, v, W, H, BRICK, .15); m = e > 7; n = max(1, round((W-14)/11)); z = v+np.abs((u/((W-14)/n)+n/2+.5) % 1-.5)*11; s(m & ((z % 11.) < 2.2), PAINT, .15); s(m & (((z+5.5) % 11.) < 1.9), GREEN, .45); s(e < 7, WOOD, .15); s((e < 7) & (e > 6), PAINT, .2); q = np.abs(_along(u, v, W, H, 5))*5; s((e < 5) & (e > 2.2) & (q < 1.2), BRICK, .7); s(e < 1.1, PAINT, .1); return k, t
def scarlet(u, v, W, H):                                                                                            # red with a golden border
    e, k, t, s = _weave(u, v, W, H, RED, .5); a = np.abs((u/12.+.5) % 1-.5)*2; b = np.abs((v/12.+.5) % 1-.5)*2; d = a+b; s(np.abs(d-1) < .11, BRASS, .3); s(d < .34, BRASS, .5); s(e < 6.4, RED, .2); s((e < 6.4) & (e > 5.4), BRASS, .5); s((e > 1.2) & (e < 2.2), BRASS, .4); return k, t
def doormat(x, y): rug(x-6, y-5, x+6, y+5, 0, lambda u, v, W, H: (np.where((np.abs(v) % 3) < 1.4, WOOD, PLASTER), np.where(np.minimum(W/2-np.abs(u), H/2-np.abs(v)) < 1, .1, .45)), .7)

# ---- stairs and railings
def railing(pts, h=13.5, step=5.2, ends=(1, 1)):                                                                     # pts in space: turned balusters of iron under a wooden rail, stout posts at the corners
    p = [np.asarray(q, float) for q in pts]
    for i, q in enumerate(p):
        if (i > 0 or ends[0]) and (i < len(p)-1 or ends[1]): lathe(q, [(0, 0), (1.7, 0), (1.7, 1.4), (1.15, 2.2), (1.15, 5), (1.6, 5.6), (1.15, 6.2), (1.15, h-1), (1.8, h-.4), (1.8, h+.8), (1.1, h+1.4), (1.6, h+2.6), (.9, h+3.8), (0, h+4.)], WOOD, 14, tone=.8)
    for a, b in zip(p, p[1:]):
        L = np.linalg.norm((b-a)[:2]); n = max(1, round(L/step)); beam(a+(0, 0, h), b+(0, 0, h), 1.9, 1.5, WOOD, tone=.85); beam(a+(0, 0, 1.8), b+(0, 0, 1.8), 1., .9, IRON, tone=.8)
        for j in range(1, n): c = a+(b-a)*j/n; lathe(c+(0, 0, 1.8), [(.4, 0), (.4, 2), (.95, 3.2), (.45, 4.6), (.4, h-3), (.4, h-1.8)], IRON, 8, tone=.9)
def staircase(a, b, z0, z1, w=14., n=None):                                                                          # wooden, from a below up to b; treads between two side boards
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; s = np.array((-d[1], d[0])); n = n or round((z1-z0)/3.3); ax = np.stack([(d[0], -d[1], 0), (s[0], -s[1], 0), (0, 0, 1.)]); rise = (z1-z0)/n; run_ = L/n
    for i in range(n): c = a+d*run_*(i+.5); z = z0+rise*(i+1); boxes(P(*c, z-.55), ax, (run_/2+.45, w/2, .55), WOOD, .22, R.uniform(.5, .85)); boxes(P(*(a+d*run_*(i+.1)), z-rise/2-.5), ax, (.3, w/2-.3, rise/2), WOOD, .1, .2)
    for q in (-1, 1): e = s*q*(w/2+.5); beam(P(*(a+e), z0+rise*.4), P(*(b+e), z1-rise*.6), 1.2, 4.4, tone=.35)
