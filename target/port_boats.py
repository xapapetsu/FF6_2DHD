"""The boats in the harbour of South Figaro, for port_scene.py: clinker-built hulls (planks that overlap) with ribs, benches, oars and what fishermen leave in them.  They are parts that rock, see port_write.py.
The third number of NEW wood says how it is painted: above .97 blue, above .94 white, above .91 red lead, see harbour() in world.hlsl."""
from port_kit import *
import port_levels as L
BLUE, WHITE, RED, BARE_, ROCK = .985, .955, .925, .5, 5; M = np.array([0, .2, .37, .53, .69, .85, 1.])
def skin(a, b, kind, out_, tone=.5, worn=0., own=BARE_):                                                              # a strip between two lines, its front towards out_
    a, b = np.asarray(a, float), np.asarray(b, float); q = np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1), np.stack([a[:-1], b[1:], a[1:]], 1)]); n = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]); tone = np.tile(np.broadcast_to(tone, len(a)-1), 2); ok = np.linalg.norm(n, axis=1) > 1e-5; q, n, tone = q[ok], n[ok], tone[ok]
    turn = (n@np.asarray(out_, float)) < 0; q[turn] = q[turn][:, ::-1]; G.add(q, kind, np.column_stack([tone, np.full(len(q), worn), np.full(len(q), own)]))
def sweep(path, side_, w, h, kind, tone=.5, own=BARE_):                                                               # a rail along a line: four sides and both ends
    path, side_ = np.asarray(path, float), np.asarray(side_, float); up = np.array((0, 0, 1.)); c = [path+side_*w/2*i+up*h/2*j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; m = side_.mean(0) if side_.ndim > 1 else side_
    for k, o in enumerate((-up, m, up, -m)): skin(c[k], c[(k+1) % 4], kind, o, tone, .8 if k == 2 else .1, own)
    for e in (0, -1): d = (path[0]-path[1]) if e == 0 else (path[-1]-path[-2]); skin(np.array([c[0][e], c[3][e]]), np.array([c[1][e], c[2][e]]), kind, d, tone, .5, own)
class Hull:
    def __init__(s, x, y, turn, l, w, h, deep): s.at, s.l, s.w, s.h, s.deep, s.c, s.s = (x, y), l, w, h, deep, math.cos(turn), math.sin(turn); s.ahead, s.across = np.array((s.c, -s.s, 0)), np.array((-s.s, -s.c, 0))      # ahead: towards the bow; across: to its right, seen from above with the bow to the right
    def q(s, u, v, z): u, v, z = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float), np.asarray(z, float)); x, y = s.at[0]+u*s.c-v*s.s, s.at[1]+u*s.s+v*s.c; return np.stack([x-OX, OY-y, L.WATER+z], -1)
    def form(s, t, m):                                                                                              # t: -1 stern to 1 bow, m: 0 keel to 1 rail -> along, half width, height above the water
        t, m = np.broadcast_arrays(np.asarray(t, float), np.asarray(m, float)); bow, stern = np.clip(t, 0, 1), np.clip(-t, 0, 1); full, vee = (1-(1-m)**2.5)**.60, m**.9; b = bow**1.6; k = full*(1-b)+vee*b; v = s.w/2*(1-bow**2.4)**.92*(1-.40*stern**2.3)*k
        zk, zs = -s.deep*(1-.75*bow**5-.45*stern**3), s.h*(1+.42*bow**2.3+.15*stern**2); return s.l/2*(t+bow**4*(.13*m-.10)-.045*stern**4*m), v, zk+(zs-zk)*m**1.08
    def wide(s, t, z): m = np.linspace(0, 1, 60); u, v, h = s.form(t, m); return float(np.interp(z, h, v)), float(np.interp(z, h, u))
def hull(x, y, turn, l, w, h, deep, top=BLUE, rail=BARE_, second=BARE_, benches=(-.40, .10, .54), ribs=9, body=(.30, .62), locks=True):
    s = Hull(x, y, turn, l, w, h, deep); q = s.q; t = np.linspace(-1, 1, 31); up = np.array((0, 0, 1.)); G.part = ROCK; fade = 1-np.clip(t, 0, 1)**9
    for sd in (-1, 1):
        o = s.across*sd*-1 if (s.q(0, sd, 0)-s.q(0, 0, 0))@s.across*sd < 0 else s.across*sd
        for j in range(6):
            (ua, va, za), (ub, vb, zb) = s.form(t, M[j]), s.form(t, M[j+1]); joint = R.integers(8, 22); tone = np.where(np.arange(30) < joint, R.uniform(*body), R.uniform(*body)); own = top if j == 5 else second if j >= 2 else BARE_; a = q(ua, sd*(va+.62*fade), za-.30); skin(a, q(ub, sd*(vb+.02), zb+.05), NEW, o-(0, 0, .25), tone, .1, own); skin(a, q(ua, sd*va, za+.05), NEW, -up, .0, 0., own)
            if j > 1: skin(q(ua, sd*np.maximum(va-.8, 0), za+.3), q(ub, sd*np.maximum(vb-.8, 0), zb), NEW, -o+(0, 0, .3), np.clip(tone-.25, 0, 1), 0., BARE_)
        u, v, z = s.form(t, 1.); line = q(u, sd*(v-.15), z+.5); sweep(line, o, 2.3, 1.3, NEW, .55, rail); sweep(q(u[:-1], sd*(v[:-1]+.55*fade[:-1]), z[:-1]-1.3), o, .9, .8, NEW, .5, WHITE if rail == BARE_ and top != WHITE else BARE_); u, v, z = s.form(t[2:-3], 1.); sweep(q(u, sd*(v-1.5), z-3.9), o, .8, 1.3, NEW, .25)
        for k in np.linspace(-.84, .76, ribs): m = np.linspace(.30, .98, 7); u, v, z = s.form(k, m); p = q(u, sd*np.maximum(v-1.1, 0), z+.3); [beam(a, b, 1.3, .9, NEW, -o+(0, 0, .2), .22, .15) for a, b in zip(p, p[1:])]
    m = np.linspace(.15, 1, 8); u, v, z = s.form(1., m); p = q(u+.5, 0, z); p = np.vstack([p, p[-1]+(0, 0, 2.6)+s.ahead*.7]); [beam(a, b, 2., 2.4, NEW, s.ahead, .35, .3) for a, b in zip(p, p[1:])]; s.nose = p[-1]-(0, 0, 1.6)      # the stem
    for j in range(1, 6):                                                                                             # the board that closes the stern
        for off, o, tn in ((0., -1, .5), (1.3, 1, .25)): (ua, va, za), (ub, vb, zb) = s.form(-1., M[j]), s.form(-1., M[j+1]); skin(q(ua+off, np.array((-va, va)), za), q(ub+off, np.array((-vb, vb)), zb), NEW, s.ahead*o, tn+.08*(j % 2), .1, (top if j == 5 else second if j >= 2 else BARE_) if o < 0 else BARE_)
    u, v, z = s.form(-1., 1.); beam(q(u+.6, -v-.6, z+.6), q(u+.6, v+.6, z+.6), 2.4, 1.3, NEW, tone=.55, bevel=.3); s.stern = q(u+.6, 0, z+1)
    k = np.linspace(-.985, .90, 24); wd = np.array([s.wide(a, .9) for a in k]); skin(q(wd[:, 1], -wd[:, 0], .9), q(wd[:, 1], wd[:, 0], .9), NEW, up, .0)                 # the bottom: just above the water, which would otherwise stand in the boat
    for a in (-2, -1, 0, 1, 2):
        v0 = a*w*.125; on = [n for n in range(24) if wd[n, 0] > abs(v0)+w*.07 and k[n] < .78]
        if len(on) > 2: sweep(q(wd[on, 1], v0, 1.5), s.across, w*.105, .7, NEW, R.uniform(.25, .6))
    for k in benches: seat(s, k, 3.4)
    for a, b in ((-.965, .2), ): [seat(s, -.95+.085*i, 3.4, one=True) for i in range(3)]
    for sd in (-1, 1) if locks else ():                                                                               # rowlocks
        u, v, z = s.form(.02, 1.); c = q(u, sd*(v-.2), z+1.1); boxes(c, np.stack([s.ahead, s.across, up]), (1.7, .9, .35), IRON, .15, .4); [lathe(c+s.ahead*e, [(.32, 0), (.32, 1.9), (0, 2.1)], IRON, 7, up+s.ahead*e*.35, .5) for e in (-.8, .8)]
    return s
def seat(s, k, low, one=False):
    u, v, z = s.form(k, 1.); z = float(z)-low
    for e in ((0,) if one else (-1.45, 1.45)): wd = s.wide(k+e*2/s.l, z)[0]-.9; c = s.l/2*k+e; beam(s.q(c, -wd, z), s.q(c, wd, z), 2.6, .9, NEW, tone=R.uniform(.35, .6), bevel=.2)
def oar(a, b, flat=(0, 0, 1)):                                                                                        # from the grip to the tip of the blade
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b-a); n = np.linalg.norm(b-a); lathe(a, [(0, 0), (.42, .1), (.42, 3.2), (.62, 3.6), (.66, n*.45), (.50, n-9), (.30, n-1)], NEW, 9, d, .62); lathe(a+d*n*.36, [(.9, 0), (.9, 2.6), (.6, 2.7)], WOOD, 9, d, .2); w = unit(np.cross(flat, d)); u = np.cross(d, w); t = np.linspace(0, 1, 9); h = 1.65*np.sin(np.pi*np.clip(t*.62+.16, 0, 1))**.8*(t < 2); h[-1] *= .72; p = a+d*(n-9.5)+np.outer(t*9.5, d)
    for o in (1, -1): skin(p-np.outer(h, w)+u*.17*o, p+np.outer(h, w)+u*.17*o, NEW, u*o, .7)
    for o in (1, -1): skin(p+np.outer(h, w)*o-u*.17, p+np.outer(h, w)*o+u*.17, NEW, w*o, .5)
def stowed(s, v, ends, low=3.4): (a, b), z = ends, float(s.form(.0, 1.)[2])-low+1.1; oar(s.q(s.l/2*a, v[0], z), s.q(s.l/2*b, v[1], z+.5))
def bucket(c, r=2.9, h=4.8): lathe(c, [(0, .5), (r*.7, .5), (r*.9, h-.2), (r, h), (r*.98, h-.3), (r*.78, 0), (0, 0)][::-1], NEW, 14, tone=.35); [lathe(c+(0, 0, z), [(r*k, 0), (r*k+.14, .1), (r*k+.16, .8), (r*k, .9)], IRON, 14, tone=.5) for z, k in ((.8, .84), (3.4, .97))]
def net(c, rx, ry, h, n=420):                                                                                         # a heap of fishing net with its corks
    a, d = R.uniform(0, 2*math.pi, n), np.sqrt(R.random(n)); p = np.column_stack([np.cos(a)*d*rx, np.sin(a)*d*ry, h*(1-d**2.2)*R.uniform(.55, 1., n)+.3]); t = R.uniform(0, math.pi, n); e = np.column_stack([np.cos(t), np.sin(t), R.normal(-.05, .3, n)])*R.uniform(1., 2.2, n)[:, None]
    lathe(c, [(rx*.98, 0), (rx*.85, h*.35), (rx*.5, h*.75), (0, h*.9)], WOOD, 16, tone=.1, squash=ry/rx); [beam(c+u-v, c+u+v, .34, .34, WOOD, tone=R.uniform(.25, .95), bevel=.08) for u, v in zip(p, e)]
    for i in range(11): u = p[i*7]; lathe(c+u+(0, 0, .2), [(0, 0), (.9, .3), (1.1, 1.), (.9, 1.7), (0, 2.)], NEW, 9, tone=.9, )
def awning(s, t0, t1):                                                                                                # a sheet of canvas tied over an open boat
    t = np.linspace(t0, t1, 26); e = np.linspace(-1, 1, 15); g = []
    for k, a in enumerate(t):
        u, v, z = s.form(a, 1.); v, z = float(v)+1.5, float(z); x = np.clip(e*1.14, -1, 1); drop = np.clip(np.abs(e)*1.14-1, 0, 1)/.14; g.append(s.q(np.full(15, float(u)), x*v, z+1.5+2.9*(1-np.abs(x)**1.6)-2.5*drop+.30*np.sin(a*23+x*3)*(1-np.abs(x))-.35*np.abs(np.sin(a*12))*(np.abs(x) < .98)))
    g = np.array(g); n_ = g.shape[0]
    for i in range(14): skin(g[:, i], g[:, i+1], PLASTER, (0, 0, 1.) if abs(e[i]+e[i+1]) < 1.72 else s.across*np.sign(e[i]+e[i+1])*np.sign((s.q(0, 1, 0)-s.q(0, 0, 0))@s.across)+(0, 0, .2), .30+.16*np.sin(np.arange(n_-1)*.9+i*.5), 0., .4)
    for k in (3, 9, 15, 21): [beam(a+(0, 0, .25), b+(0, 0, .25), .5, .5, NEW, tone=.55, bevel=.12) for a, b in zip(g[k], g[k][1:])]
def moor(a, to, sag=5.): rope(a, P(*to, 6.), sag); lathe(P(*to, 5.), [(2.3, 0), (2.9, .5), (2.9, 1.6), (2.3, 2.1)], NEW, 12, tone=.5)
def fleet():
    for i, (kind_, x, y, turn, l, w, h, deep, *ropes) in enumerate(L.BOATS):
        reseed(4300+i); G.name(f'boat {i}'); up = np.array((0, 0, 1.))
        if kind_ == 'row':
            s = hull(x, y, turn, l, w, h, deep, WHITE, second=BLUE); stowed(s, (-w*.20, -w*.10), (-.72, .66)), stowed(s, (w*.15, w*.07), (-.74, .63)); bucket(s.q(-l*.30, w*.20, 1.9)); rope_ring(*(lambda p: (p[0]+OX, OY-p[1], p[2]))(s.q(l*.33, 0, 1.9)), 3.)
        elif kind_ == 'net': s = hull(x, y, turn, l, w, h, deep, WHITE, second=RED); net(s.q(-l*.27, 0, 1.6), w*.34, l*.13, 7.5); oar(s.q(-l*.10, w*.24, h-1.6), s.q(l*.40, w*.10, h+2.2)); bucket(s.q(l*.17, -w*.18, 1.9))
        elif kind_ == 'canvas': s = hull(x, y, turn, l, w, h, deep, BLUE, second=WHITE, locks=False); awning(s, -.99, .80)
        else:
            s = hull(x, y, turn, l, w, h, deep, WHITE, second=BLUE, benches=(-.52,), ribs=12, body=(.16, .44)); z0 = h-1.6; k = np.linspace(.40, .965, 12)                                                                                  # a fishing boat with a short deck in front of the mast
            for a, b in zip(k, k[1:]): (va, ua), (vb, ub) = s.wide(a, z0+1.5*a), s.wide(b, z0+1.5*b); skin(s.q(ua+.1, np.array((-va, va)), z0+1.5*a), s.q(ub-.1, np.array((-vb, vb)), z0+1.5*b), NEW, up, R.uniform(.3, .6), 0.); 
            v0, u0 = s.wide(.40, z0+.6); beam(s.q(u0, -v0, z0), s.q(u0, v0, z0), 1.4, 2.6, NEW, tone=.35); foot_ = s.q(l*.155, 0, 1.); top = foot_+np.array((0, 0, 84.))-s.ahead*2.; lathe(foot_, [(2.1, 0), (2.0, 30), (1.5, 62), (1.0, 83), (1.6, 83.3), (1.6, 84.6), (0, 86)], NEW, 12, top-foot_, .45); seat(s, .31, 2.2)
            a, b = foot_+np.array((0, 0, 27.))+s.ahead*9+s.across*2.4, foot_+np.array((0, 0, 33.))-s.ahead*50+s.across*1.2; d = unit(b-a); n = np.linalg.norm(b-a); lathe(a-d*2, [(0, 0), (.9, .4), (1.2, n*.5), (.8, n+4), (0, n+4.4)], NEW, 9, d, .4)      # the yard, lowered, with the sail rolled up under it
            t = np.linspace(0, 1, 34); tie = np.abs(np.sin(t*math.pi*7)); r = (1.5+1.9*np.sin(np.pi*np.clip(t*.9+.05, 0, 1))**.6)*(.62+.38*tie**.5); lathe(a+d*1.5-(0, 0, 2.5), [(0, 0), *[(float(q_), float(n*.95*t_)) for q_, t_ in zip(r, t)], (0, n*.95+.2)], PLASTER, 12, d, .45); [lathe(a+d*(1.5+n*.95*(k_/7))-(0, 0, 2.5)-d*.3, [(1.9+.9*math.sin(math.pi*k_/7), 0), (1.9+.9*math.sin(math.pi*k_/7), .7)], NEW, 12, d, .8) for k_ in range(1, 7)]
            for sd in (-1, 1): u, v, z = s.form(.18, 1.); beam(s.q(u, sd*v, z+1), top-(0, 0, 8), .42, .42, NEW, tone=.35, bevel=.1)
            beam(s.nose, top-(0, 0, 3), .42, .42, NEW, tone=.35, bevel=.1), beam(a*.4+b*.6+(0, 0, 1), top-(0, 0, 3), .36, .36, NEW, tone=.35, bevel=.1)
            u, v, z = s.form(-1., 1.); beam(s.q(u-.9, 0, z-15), s.q(u-1.1, 0, z+2.4), 1.1, 6.5, NEW, s.ahead, .3); beam(s.q(u-1.5, 0, z+2.2), s.q(u+15, 1.5, z+4.4), 1.1, 1.1, NEW, tone=.6)      # rudder and tiller
            net(s.q(-l*.13, w*.10, 1.6), w*.27, l*.08, 8.5, 380); bucket(s.q(-l*.32, -w*.22, 1.9), 3.2, 5.4); was = G.part; p = s.q(-l*.30, w*.16, 0); crate(p[0]+OX, OY-p[1], L.WATER+1.9, 11, 9, 6, .2+turn)
            [lathe(p+(R.uniform(-4, 4), R.uniform(-3, 3), 8.2), [(0, 0), (.8, .8), (1., 2.4), (.5, 4.6), (1., 5.6), (0, 5.7)], SLAB, 7, (R.normal(), R.normal(), .15), R.uniform(.5, 1)) for _ in range(9)]      # the catch
        G.part = 0; ends = (s.nose, s.stern); [moor(ends[j], to) for j, to in enumerate(ropes) if to]
