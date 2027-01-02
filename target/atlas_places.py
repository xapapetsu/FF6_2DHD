"""What people have built on the world map, in miniature: towns, castles, bridges and the ways into the mountains.  atlas_places.py <work folder>     See atlas_build.sh
A town lies on the squares where the game lets somebody walk into it, and nothing of it reaches onto a square beside them: whoever walks past is never inside a wall.
People stand at the lower edge of a square, so a town may reach a little past the lower edge of its own squares, and has to begin a little below the upper one."""
import sys; from atlas_kit import *
work = sys.argv[1]; Q = np.load(work+'/land.npz'); z, land = Q['z'].astype(np.float64), Q['land'].astype(np.float64); R = np.random.default_rng(5); L = Mesh(); stand = z.copy(); lamps = []; PART = [0]
g = lambda x, y: float(at(z, [x], [y])[0]); rnd = lambda a=0, b=1: float(R.uniform(a, b))
def flat(t, s, k): L.flat(t, s, np.asarray(k)+16*PART[0])
def quad(a, b, c, d, s, k): flat([(a, b, c), (a, c, d)], s, k)
CUBE = [((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1))]
CUBE = np.array([t for a, b, c, d in CUBE for t in ((a, b, c), (a, c, d))], float)                                       # without its underside; 0 is west, the front (south) and below
def box(x0, y0, z0, x1, y1, z1, s, k): flat(CUBE*(x1-x0, y0-y1, z1-z0)+(x0, y1, z0), s, k)
def boxes(b, s, k): b = np.asarray(b, float).reshape(-1, 6); t = CUBE[None]*(b[:, 3:]-b[:, :3])[:, None, None]*(1, -1, 1)+np.stack([b[:, 0], b[:, 4], b[:, 2]], 1)[:, None, None]; flat(t.reshape(-1, 3, 3), np.repeat(np.broadcast_to(s, (len(b), 3)), 10, 0), k)        # many at once: each x0 y0 z0 x1 y1 z1
def lump(x, y, zz, size, s=(.3, .2, .99), k=EARTH, n=1, tall=.8): b = ball(n); flat(b*(1+.30*(np.sin(b*3.1+R.uniform(0, 6, 3)).sum(2, keepdims=True)/3))*size*(1, -1, tall)+(x, y, zz+size*.15), s, k)
def turned(x, y, prof, s, k, n=10, a0=0., a1=2*math.pi):                                                                    # something round that stands upright: its outline as (radius, height)
    a = np.linspace(a0, a1, n+1); p = np.array(prof, float); P = np.stack([x+p[:, :1]*np.cos(a), y+p[:, :1]*np.sin(a), np.repeat(p[:, 1:], n+1, 1)], 2); A, B, C, D = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
    t = np.concatenate([np.stack([A, C, B], 2).reshape(-1, 3, 3), np.stack([A, D, C], 2).reshape(-1, 3, 3)]); v = t*(1, -1, 1); area = np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1) > 1e-6; t = t[area]
    d = np.diff(p, axis=0); m = np.stack([d[:, 1], -d[:, 0]], 1); m /= np.linalg.norm(m, axis=1)[:, None]+1e-9; row = np.tile(np.repeat(np.arange(len(d)), n), 2)[area]; c = t-(x, y, 0); w = np.linalg.norm(c[..., :2], axis=2, keepdims=True); mid = c.mean(1, keepdims=True); c = np.where(w > 1e-3, c, mid); w = np.linalg.norm(c[..., :2], axis=2, keepdims=True)
    nn = np.concatenate([c[..., :2]/w*m[row][:, None, :1]*(1, -1), np.repeat(m[row][:, None, 1:], 3, 1)], 2); L.add(t, nn, s, k+16*PART[0])
GREY = [0.]                                                                                                                     # .6 and more: the grey stone of Figaro
def ashlar(a, b, z0, z1, k=BRICK, hue=(.2, .8), course=2.1, long_=3.2, deep=.0, tone=.3, skip=None):                          # a wall of separate stones from a to b, seen from its right hand side
    a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); d /= l; o = np.array((-d[1], d[0])); o = -o if False else o; T_ = lambda u, v, w: np.array((*(a+d*u+o*w), v)); quad(T_(0, z0, -.16), T_(l, z0, -.16), T_(l, z1, -.16), T_(0, z1, -.16), (.3, .2, .5), DARK); out, sh = [], []; zz = z0; r = 0
    while zz < z1-.3:
        h = min(course*rnd(.9, 1.1), z1-zz); h = h if z1-zz-h > .6 else z1-zz; u = -long_*(.5 if r % 2 else 0)*rnd(.8, 1.1)
        while u < l-.05:
            w = long_*rnd(.75, 1.25); u0, u1 = max(u, 0), min(u+w, l); u += w
            if u1-u0 < .25 or (skip and skip((u0+u1)/2, zz+h/2)): continue
            f = deep+rnd(-.05, .12); g_ = .09; p = [T_(u0+g_, zz+g_, f), T_(u1-g_, zz+g_, f), T_(u1-g_, zz+h-g_, f), T_(u0+g_, zz+h-g_, f)]; q = [T_(u0+g_, zz+h-g_, -.16), T_(u1-g_, zz+h-g_, -.16)]; out += [(p[0], p[1], p[2]), (p[0], p[2], p[3]), (p[3], p[2], q[1]), (p[3], q[1], q[0])]; c = (rnd(tone-.2, tone+.2), rnd(.1, .4)+GREY[0], rnd(*hue)); sh += [c]*4
        zz += h; r += 1
    flat(np.array(out), sh, k)
def round_wall(x, y, r, z0, z1, k=BRICK, hue=(.2, .8), course=2.1, n=9, tone=.3, lean=0.):                                     # the same round a tower, only the half that can be seen and a little more
    turned(x, y, [(r-.16, z0), (r-.16-lean, z1)], (.3, .2, .5), DARK, 14); out, sh = [], []; zz = z0; i = 0
    while zz < z1-.3:
        h = min(course*rnd(.92, 1.08), z1-zz); h = h if z1-zz-h > .6 else z1-zz; e = 2*math.pi/n
        for j in range(n):
            c = (j+(.5 if i % 2 else 0)+rnd(-.08, .08))*e; 
            if math.sin(c+e/2) < -.6: continue
            f = rnd(-.05, .10); m = 2; c0, c1 = c+.05, c+e-.02; pt = lambda q, v, w=0.: (x+(r+f-w-lean*(v-z0)/(z1-z0))*math.cos(q), y+(r+f-w-lean*(v-z0)/(z1-z0))*math.sin(q), v); tone_ = (rnd(tone-.2, tone+.2), rnd(.1, .4)+GREY[0], rnd(*hue))
            for u in range(m):
                q0, q1 = c0+(c1-c0)*u/m, c0+(c1-c0)*(u+1)/m; p = [pt(q1, zz+.08), pt(q0, zz+.08), pt(q0, zz+h-.08), pt(q1, zz+h-.08)]; w = [pt(q0, zz+h-.08, .3), pt(q1, zz+h-.08, .3)]; out += [(p[0], p[1], p[2]), (p[0], p[2], p[3]), (p[3], p[2], w[0]), (p[3], w[0], w[1])]; sh += [tone_]*4
        zz += h; i += 1
    flat(np.array(out), sh, k)
def teeth(pts, zz, k=BRICK, w=1.1, gap=.9, h=1.5, thick=.9, s=(.55, .6, .5)):                                                 # battlements along a line of corners
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); n = max(1, round((l+gap)/(w+gap)))
        for i in range(n): c = a+(b-a)*((i+.5)/n); d = abs(b-a)/l; e = d*w/2+(1-d)*thick/2; out.append((c[0]-e[0], c[1]-e[1], zz, c[0]+e[0], c[1]+e[1], zz+h*rnd(.92, 1.06)))
    boxes(out, s, k)
def tower(x, y, z0, z1, r, k=BRICK, hue=(.2, .8), slits=(.45,), n=9, tone=.3, top=True, crown=.45, course=2.1):
    round_wall(x, y, r, z0, z1-1.6, k, hue, course, n, tone); turned(x, y, [(r, z1-2.2), (r+crown, z1-1.5), (r+crown, z1-.2), (r+crown-.5, z1-.2), (0, z1-.5)], (.5, .5+GREY[0]*.5, np.mean(hue)), k, 14)
    for f in slits: a = math.pi/2+rnd(-.25, .25); zz = z0+(z1-z0)*f; sx, sy = x+math.cos(a)*r, y+math.sin(a)*r; box(sx-.34, sy-.3, zz, sx+.34, sy+.14, zz+1.9, (.2, .2, .5), DARK); box(sx-.6, sy-.3, zz-.35, sx+.6, sy+.22, zz, (.6, .7, .5), TRIM)
    if top:
        m = max(5, round(r*2.6))
        for i in range(m): a = 2*math.pi*(i+.25)/m; cx, cy = x+(r+crown-.35)*math.cos(a), y+(r+crown-.35)*math.sin(a); box(cx-.46, cy-.42, z1-.3, cx+.46, cy+.42, z1+1.15, (rnd(.35, .65), .6+GREY[0]*.3, rnd(*hue)), k)
def pane(x, y, zz, w=1.8, h=2.4, frame=WOOD, glass=GLASS, sill=True): box(x-w/2-.28, y-.4, zz-.25, x+w/2+.28, y+.14, zz+h+.28, (.5, .6, .5), frame); quad((x-w/2, y+.18, zz), (x+w/2, y+.18, zz), (x+w/2, y+.18, zz+h), (x-w/2, y+.18, zz+h), (.3, .3, .3), glass); box(x-.1, y, zz, x+.1, y+.26, zz+h, (.5, .6, .5), frame); sill and box(x-w/2-.45, y-.2, zz-.5, x+w/2+.45, y+.42, zz-.2, (.6, .8, .5), TRIM)
def door(x, y, zz, w=2., h=4.2, hood=True): box(x-w/2-.32, y-.4, zz, x+w/2+.32, y+.16, zz+h+.35, (.3, .5, .5), WOOD); box(x-w/2, y-.3, zz, x+w/2, y+.26, zz+h, (rnd(.3, .7), .5, rnd()), PAINT); box(x-w/2-.5, y, zz-.1, x+w/2+.5, y+1.2, zz+.35, (.5, .6, .4), SLAB); hood and quad((x-w/2-.7, y+1.3, zz+h+.4), (x+w/2+.7, y+1.3, zz+h+.4), (x+w/2+.7, y, zz+h+1.3), (x-w/2-.7, y, zz+h+1.3), (.4, .6, .5), WOOD)
def tiles_(a, b, c, d, hue, n=6, k=SLATE):                                                                                    # one slope of a roof, from its eaves a b up to the ridge d c: rows of tiles, each lies on the one below
    a, b, c, d = [np.array(q, float) for q in (a, b, c, d)]; up = np.array((0, 0, 1.)); m = max(2, round(np.linalg.norm(b-a)/2.4)); out, sh = [], []
    for i in range(n):
        f0, f1 = i/n, (i+1.12)/n if i < n-1 else 1.; A, B, C, D = a+(d-a)*f0+up*.5, b+(c-b)*f0+up*.5, b+(c-b)*f1+up*.12, a+(d-a)*f1+up*.12
        for j in range(m):
            u0, u1 = j/m, (j+1)/m; j_ = rnd(-.10, .10); P = [A+(B-A)*u0+up*j_, A+(B-A)*u1+up*j_, D+(C-D)*u1, D+(C-D)*u0]; s = (rnd(.28, .72), .3, hue); out += [(P[0], P[1], P[2]), (P[0], P[2], P[3]), (P[0]-up*.5, P[1]-up*.5, P[1]), (P[0]-up*.5, P[1], P[0])]; sh += [s, s, (s[0]*.7, .8, hue)]*1+[(s[0]*.7, .8, hue)]
    flat(np.array(out), sh, k)
def house(x, y, w, d, e, rise, hue=.1, turn=False, chimney=.3, zz=None, wall=PLASTER, beams=True, windows=1, floors=1, o=.9, ridge=True, roof=SLATE, tone=None, front=True):      # x: its middle, y: its front; width, depth, height of the eaves and of the roof. hue: .1 blue slates, .9 red tiles; turn: the gable looks at us
    b0 = g(x, y-d/2) if zz is None else zz; s = rnd(.35, .75) if tone is None else tone; h_ = rnd(); x0, x1, y1, y0 = x-w/2, x+w/2, y, y-d; box(x0-.2, y0-.2, b0-4, x1+.2, y1+.2, b0+1., (rnd(.3, .6), .3, rnd()), BRICK); box(x0+.2, y0+.2, b0+1., x1-.2, y1-.1, b0+e, (s, .2, h_), wall); top = b0+e+rise
    if beams:
        p = [(v-.3, y1-.5, b0+1., v+.3, y1+.08, b0+e) for v in np.linspace(x0+.45, x1-.45, max(3, round(w/3.6)+1))]+[(x0, y1-.5, b0+e-.6, x1, y1+.14, b0+e)]+[(x0, y1-.5, b0+1.+(e-1.)*i/floors-.25, x1, y1+.18, b0+1.+(e-1.)*i/floors+.25) for i in range(1, floors)]; boxes(p, (.4, .3, .5), WOOD)
    if not turn:
        ym = (y0+y1)/2; tiles_((x0-o, y1+o, b0+e-.8), (x1+o, y1+o, b0+e-.8), (x1+o, ym, top), (x0-o, ym, top), hue, k=roof); tiles_((x1+o, y0-o, b0+e-.8), (x0-o, y0-o, b0+e-.8), (x0-o, ym, top), (x1+o, ym, top), hue, 3, roof); flat([[(x1-.3, y1, b0+e-.2), (x1-.3, y0, b0+e-.2), (x1-.3, ym, top-.3)], [(x0+.3, y0, b0+e-.2), (x0+.3, y1, b0+e-.2), (x0+.3, ym, top-.3)]], (s, .2, h_), wall)
        ridge and box(x0-o, ym-.42, top-.2, x1+o, ym+.42, top+.5, (.45, .8, hue), roof)
    else:
        xm = (x0+x1)/2; tiles_((x0-o, y0-o, b0+e-.8), (x0-o, y1+o, b0+e-.8), (xm, y1+o, top), (xm, y0-o, top), hue, k=roof); tiles_((x1+o, y1+o, b0+e-.8), (x1+o, y0-o, b0+e-.8), (xm, y0-o, top), (xm, y1+o, top), hue, k=roof); flat([[(x0+.3, y1-.2, b0+e-.2), (x1-.3, y1-.2, b0+e-.2), (xm, y1-.2, top-.3)]], (s, .2, h_), wall); ridge and box(xm-.42, y0-o, top-.2, xm+.42, y1+o, top+.5, (.45, .8, hue), roof)
        for a, c in ((x0-o, 1), (x1+o, -1)): quad(*[(q, y1+o+.06, v) for q, v in (((a, b0+e-1.1), (xm, top-.3), (xm, top+.35), (a, b0+e-.3)) if c > 0 else ((xm, top-.3), (a, b0+e-1.1), (a, b0+e-.3), (xm, top+.35)))], (.5, .7, .5), TRIM if beams else WOOD)
        if beams: boxes([(xm-.3, y1-.5, b0+e, xm+.3, y1+.02, top-.8), (x0+w*.2, y1-.5, b0+e+rise*.36, x1-w*.2, y1+.02, b0+e+rise*.36+.5)], (.4, .3, .5), WOOD)
        if rise > 6: pane(xm, y1-.05, b0+e+.9, 1.3, 1.6, sill=False)
    if front:
        dx = x+(-.20 if turn else .22)*w; door(dx, y1, b0+.9, h=min(4.2, e/floors-1.)); 
        for i in range(floors):
            zf = b0+1.+(e-1.)*i/floors; n = windows if i == 0 else max(1, round(w/4.4)); pos = [x+(.25 if turn else -.22)*w] if n == 1 and i == 0 else np.linspace(x0+w*.2, x1-w*.2, n) if i else [q for q in np.linspace(x0+w*.16, x1-w*.16, n+1) if abs(q-dx) > 2.2]
            for q in pos: pane(q, y1, zf+(e-1.)/floors*.34, min(1.9, w*.16), (e-1.)/floors*.40)
    if chimney: cx = x+chimney*w; cy = y0+d*.3; box(cx-.8, cy, b0+e, cx+.8, cy+1.6, top+1.8, (.4, .3, rnd()), BRICK); box(cx-1.1, cy-.3, top+1.6, cx+1.1, cy+1.9, top+2.2, (.5, .8, .5), TRIM); box(cx-.4, cy+.4, top+2.2, cx+.4, cy+1.2, top+2.8, (.3, .5, .9), SLATE)
    return b0
def barrel(x, y, zz, r=.8, h=2.): turned(x, y, [(r*.82, zz), (r, zz+h*.35), (r, zz+h*.65), (r*.82, zz+h), (0, zz+h-.1)], (rnd(.3, .7), .5, rnd()), PAINT, 9); [turned(x, y, [(r+.06, zz+h*f), (r+.06, zz+h*f+.2)], (.5, .5, .5), IRON, 9) for f in (.24, .68)]
def crate(x, y, zz, s=1.7): box(x-s/2, y-s, zz, x+s/2, y, zz+s, (rnd(.3, .7), .5, rnd()), PAINT)
def steps_(x, y, n, zz=None):                                                                                                 # flat stones in the grass before a door
    for i in range(n): a = x+rnd(-.7, .7); b = y+1.6*i+rnd(-.2, .2); r = rnd(.8, 1.2); h = (g(a, b) if zz is None else zz)+.12; turned(a, b, [(r, h-.4), (r, h), (0, h+.05)], (rnd(.3, .7), .5, rnd()), SLAB, 7)
def fence(pts, zz=None, h=2.2):
    for (a, b), (c, d) in zip(pts[:-1], pts[1:]):
        n = max(1, round(math.hypot(c-a, d-b)/2.6)); q = [(a+(c-a)*i/n, b+(d-b)*i/n) for i in range(n+1)]; e = [(g(*p) if zz is None else zz) for p in q]; boxes([(u-.2, v-.2, w-.5, u+.2, v+.2, w+h) for (u, v), w in zip(q, e)], (.5, .5, .5), WOOD)
        for (p0, p1), e0, e1 in zip(zip(q[:-1], q[1:]), e[:-1], e[1:]):
            for f in (.45, .85): A, B = np.array((*p0, e0+h*f)), np.array((*p1, e1+h*f)); up = np.array((0, 0, .36)); quad(A-up/2, B-up/2, B+up/2, A+up/2, (.5, .5, .5), WOOD); quad(A+up/2, B+up/2, B+up/2-(0, .3, 0), A+up/2-(0, .3, 0), (.5, .9, .5), WOOD)
def bush(x, y, r, tone=.5, hue=.5, n=46, zz=None):                                                                             # leaves round a dark core
    b = (g(x, y) if zz is None else zz)+r*.7; flat(ball(1)*r*.72*(1, -1, 1)+(x, y, b), (tone, .10, hue), LEAF); v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = abs(v[:, 2])*.9-.1; c = v*r*.86+(x, y, b); q = np.cross(v, R.normal(size=(n, 3))); q /= np.linalg.norm(q, axis=1)[:, None]; u = np.cross(v, q); l = R.uniform(.5, .9, (n, 1))*max(.8, r*.35)
    t = np.stack([c-q*l*.5, c+q*l*.5, c+u*l+v*.2], 1); s = np.stack([np.full(n, tone), .35+.55*np.clip(v[:, 2], 0, 1), np.full(n, hue)], 1); L.add(np.concatenate([t, t[:, ::-1]]), np.repeat((v*(1, -1, 1))[:, None], 3, 1).repeat(1, 0) if False else np.concatenate([np.repeat((v*(1, -1, 1))[:, None], 3, 1)]*2), np.repeat(np.concatenate([s, s])[:, None], 3, 1), LEAF+16*PART[0])
def column(x, y, z0, z1, r=.5): turned(x, y, [(r*1.5, z0), (r*1.5, z0+.5), (r, z0+.6), (r*.86, z1-.7), (r*1.4, z1-.4), (r*1.4, z1)], (.7, .6, .6), TRIM, 9)
def cone(x, y, z0, z1, r, hue, n=12):                                                                                          # a pointed roof of slates
    m = 6; 
    for i in range(m): f0, f1 = i/m, (i+1.1)/m if i < m-1 else 1; turned(x, y, [(r*(1-f0)+.16, z0+(z1-z0)*f0-.2), (r*(1-f0)+.16, z0+(z1-z0)*f0+.16), (max(r*(1-f1), .02), z0+(z1-z0)*f1)], (rnd(.35, .6), .4, hue), SLATE, n)
    turned(x, y, [(.16, z1-.3), (.16, z1+1.6), (0, z1+1.9)], (.6, .6, .5), BRASS, 6)
def flag(x, y, z0, h, c=.1, w=3.2): box(x-.14, y-.14, z0, x+.14, y+.14, z0+h, (.5, .5, .5), IRON); P = [(x+.1+w*i/4, y+.3*math.sin(i*1.6), z0+h-.2-.12*i*i/4) for i in range(5)]; [quad((a[0], a[1], a[2]-1.9), (b[0], b[1], b[2]-1.9), b, a, (.5, c, .5), PAINT) or quad(a, b, (b[0], b[1], b[2]-1.9), (a[0], a[1], a[2]-1.9), (.5, c, .5), PAINT) for a, b in zip(P[:-1], P[1:])]
BLUE, RED, SLATES, TILES_ = (96.5+.5)/255, (33.)/255, .1, .9                                                                    # paint of boats and flags: see harbour() in world.hlsl
def boat(x, y, l=7., turn_=0., mast=True):
    a = np.linspace(-1, 1, 9); c, s_ = math.cos(turn_), math.sin(turn_); pt = lambda u, v, w: (x+u*c-v*s_, y+u*s_+v*c, WATER+w); beam = lambda t: l*.17*(1-abs(t)**2.4); gun = lambda t: 1.1+.7*t*t
    for t0, t1 in zip(a[:-1], a[1:]):
        for sg in (-1, 1):
            P = [pt(t0*l/2, sg*beam(t0)*.55, -.5), pt(t1*l/2, sg*beam(t1)*.55, -.5), pt(t1*l/2, sg*beam(t1), gun(t1)), pt(t0*l/2, sg*beam(t0), gun(t0))]; P = P if sg > 0 else P[::-1]; quad(*P, (.5, BLUE, .5), PAINT); quad(*P[::-1], (.5, .6, .5), WOOD)
        quad(pt(t0*l/2, beam(t0)*.9, .35), pt(t1*l/2, beam(t1)*.9, .35), pt(t1*l/2, -beam(t1)*.9, .35), pt(t0*l/2, -beam(t0)*.9, .35), (.5, .5, .5), WOOD)
    if mast: m = pt(0, 0, 0); box(m[0]-.16, m[1]-.16, WATER+.3, m[0]+.16, m[1]+.16, WATER+l*1.05, (.5, .6, .5), WOOD); q = [pt(-.05*l, 0, l*.98), pt(-.05*l, 0, 2.), pt(-.48*l, .05*l, 2.3)]; flat([q, q[::-1]], (.9, .3, .5), PLASTER)
def jetty(x, y0, y1, w=3.4, top=-3.2):
    n = round((y1-y0)/1.1); boxes([(x-w/2+rnd(-.15, .15), y0+(y1-y0)*i/n, top-.3, x+w/2+rnd(-.15, .15), y0+(y1-y0)*(i+1)/n-.14, top+rnd(-.05, .08)) for i in range(n)], (.45, .5, .5), WOOD); [turned(x+s_*(w/2+.1), v, [(.34, WATER-6), (.34, top+1.1), (0, top+1.2)], (.4, .5, .5), WOOD, 7) for v in np.linspace(y0+.6, y1-.6, max(2, round((y1-y0)/5))) for s_ in (-1, 1)]
px = lambda c: c*T; cell = lambda c, r: (c*T, r*T)

# ==== the ways into the mountains: rock on both sides and above in one piece that grows out of the slope, a passage behind, and light inside
def grid(G, s, k): flat(np.concatenate([np.stack([G[:-1, :-1], G[:-1, 1:], G[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([G[:-1, :-1], G[1:, 1:], G[1:, :-1]], 2).reshape(-1, 3, 3)]), s, k)
for c, r, timber in MOUTHS:
    x, y = mid_x(c), foot_y(r); b0 = g(x, y+4); w, hi = (6.2, 13.) if timber else (6.8, 14.5); leg = hi-w*.92; rock_ = (.3, .2, .99)
    a = np.linspace(0, math.pi, 15); edge = np.concatenate([[(-w*1.04, -3.), (-w*1.02, 1.5), (-w, leg*.55)], np.stack([-np.cos(a)*w, leg+np.sin(a)*(hi-leg)], 1), [(w, leg*.55), (w*1.02, 1.5), (w*1.04, -3.)]]); way = np.concatenate([np.tile((-1., 0.), (3, 1)), np.stack([-np.cos(a), np.sin(a)], 1), np.tile((1., 0.), (3, 1))])
    far, out = (0, .9, 2.4, 4.4, 7., 10., 13.5), (.4, 2.2, 3.2, 2.9, .6, -4., -11.); G = []                            # how far from the edge of the opening, and how far it stands out of the slope there
    for k, (f, o) in enumerate(zip(far, out)): u = edge+way*(f+R.uniform(-.55, .55, (len(edge), 1))*(k > 0)*(1+.25*k)); G.append(np.stack([x+u[:, 0], y+o+R.uniform(-.8, .8, len(edge))*(k > 0), b0+u[:, 1]+f*.10*(way[:, 1] > .2)], 1))
    grid(np.array(G), rock_, EARTH); deep = np.array([np.stack([x+edge[:, 0]*q, np.full(len(edge), y+.4-d), b0+edge[:, 1]*q-down], 1)+R.uniform(-.35, .35, (len(edge), 3))*(0 < d) for d, q, down in ((0, 1, 0), (3, .98, .9), (7, 1.02, 3.4), (11, .96, 6.4), (16, .9, 10.4))]); grid(deep[::-1], rock_, EARTH)      # it leads down into the mountain
    quad((x-w, y-15.4, b0-13), (x+w, y-15.4, b0-13), (x+w, y-15.4, b0+hi), (x-w, y-15.4, b0+hi), (.1, .1, .5), DARK); floor = np.array([[(x+u*w*1.05, y+v, b0+.12-q+rnd(-.25, .25)*(v < 0)) for u in np.linspace(-1, 1, 7)] for v, q in ((2.4, 0), (-1, .1), (-3, .9), (-7, 3.4), (-11, 6.4), (-16, 10.4))]); grid(floor, rock_, EARTH); [lump(x+s_*rnd(w-1.2, w), y-v, b0-max(v-1.5, 0)*.62, rnd(.7, 1.4)) for s_ in (-1, 1) for v in (1., 4., 7.)]
    if (c, r) == (84, 32): [boxes([(x+s_*2.1-.16, y-v-2, b0-max(v-.4, 0)*.62+.2, x+s_*2.1+.16, y-v, b0-max(v-.4, 0)*.62+.75) for v in np.arange(-5, 9, 2.)], (.6, .6, .5), IRON) for s_ in (-1, 1)]; boxes([(x-3.2, y-v-.5, b0-max(v, 0)*.62+.1, x+3.2, y-v+.5, b0-max(v, 0)*.62+.38) for v in np.arange(-4.4, 9, 1.9)], (.4, .4, .5), WOOD)            # the rails of the coal mine
    if timber:
        box(x-w-.5, y-.2, b0-1, x-w+1.7, y+2., b0+hi-2.4, (.5, .3, .5), WOOD); box(x+w-1.7, y-.2, b0-1, x+w+.5, y+2., b0+hi-2.4, (.4, .3, .5), WOOD); box(x-w-1.6, y-.4, b0+hi-2.6, x+w+1.6, y+2.5, b0+hi-.2, (.6, .3, .5), WOOD); [box(x+s_*(w-.3)-.9, y+.2, b0+hi-4.6, x+s_*(w-.3)+.9, y+1.7, b0+hi-2.4, (.45, .3, .5), WOOD) for s_ in (-1, 1)]
        lx = x+w+2.1; box(lx-.16, y+1.9, b0+hi-1.5, lx+.16, y+3.9, b0+hi-1.1, (.5, .5, .5), IRON); turned(lx, y+3.6, [(0, b0+hi-1.5), (.75, b0+hi-2.2), (.62, b0+hi-2.3), (.62, b0+hi-3.7), (.8, b0+hi-3.9), (0, b0+hi-4.1)], (.7, .6, .5), BRASS, 8)                                                # the lantern is not lit by day
    else:
        for i in range(len(edge)): e = edge[i]+way[i]*rnd(.9, 2.1); e[1] > -1 and rnd() < .72 and lump(x+e[0], y+rnd(.4, 1.6), b0+e[1], rnd(1.5, 3.3), (rnd(.1, .6), .98, rnd(.2, .8)), TRIM, 1, .95)           # a wreath of yellow stones, as the flat map draws it
    for s_ in (-1, 1): lump(x+s_*(w+4.4), y+3.2, b0, rnd(2., 2.8)); lump(x+s_*(w+6.6), y+1.6, b0+.3, rnd(2.6, 3.6)); lump(x+s_*(w+3.2), y+6., b0, rnd(1., 1.6))
    lamps.append((x-OX, OY-(y-10), b0+.5, 1100.))

# ==== South Figaro: blue slates and red tiles above its little bay
X0, Y0 = cell(85, 111)                                                                                                       # its squares: 86 in this row, 85 and 86 in the next one, 85 in the third
for x, y, w, d, e, rise, hue, turn, ch in ((23.6, 12.2, 14, 9, 8.6, 6.4, TILES_, 0, .3), (8.4, 27.4, 13, 9, 8.2, 7.2, TILES_, 1, .28), (23.8, 25.6, 12.6, 9.4, 9.4, 7.4, SLATES, 1, -.3), (7.8, 40.0, 14, 9, 8.2, 6.2, SLATES, 0, .3), (23.4, 38.8, 13.6, 9, 7.8, 6.2, SLATES, 0, -.3), (8.6, 52.6, 12.6, 9.2, 8.8, 7.2, SLATES, 1, .28)): house(X0+x, Y0+y, w, d, e, rise, hue, turn, ch, windows=2 if not turn else 1)
barrel(X0+16.6, Y0+53.4, g(X0+16, Y0+53)); barrel(X0+18.2, Y0+54., g(X0+18, Y0+54), .7, 1.8); crate(X0+30.6, Y0+40.4, g(X0+30, Y0+40)); jetty(X0+27.5, Y0+53.5, Y0+68); boat(X0+34, Y0+65, 9, .25); boat(X0+21.5, Y0+66.5, 6, -1.2, False)

# ==== houses that stand alone
def alone(c, r, **k): x, y = cell(c, r); return x+8, y+22
x, y = alone(90, 99); b = house(x+.5, y, 15.5, 11.5, 7.6, 8.6, TILES_, True, .3); barrel(x+9.2, y-1, b+.2); bush(x-5.4, y+1., 1.1, .6, .9); steps_(x-3.0, y+2.2, 3)                # the cabin of Sabin's old master
x, y = alone(33, 9); b = house(x, y, 15, 10, 7.2, 7, SLATES, False, .32, wall=PAINT, beams=True); crate(x-8.6, y+.6, b); fence([(x+8.4, y-7), (x+8.4, y+1.6)]); steps_(x+3.3, y+2.2, 3)
x, y = alone(165, 35); b = house(x-.4, y, 14.5, 10, 7.4, 7.2, SLATES, False, -.3, tone=.2); [lump(x+rnd(-9, 9), y+rnd(.5, 2), b, rnd(.5, .9), (rnd(), .3, rnd()), BRICK, 0) for _ in range(5)]; fence([(x-9, y-8), (x-9, y+1)], h=1.8)
x, y = alone(165, 194); b = house(x-1.6, y-1, 11.5, 10, 7.6, 5.4, SLATES, False, 0, wall=BRICK, beams=False); X = x+6.6; boxes([(X+i*2.2-.35, y-5+j*4.4-.35, b-2, X+i*2.2+.35, y-5+j*4.4+.35, b+16) for i in (-1, 1) for j in (0, 1)], (.4, .4, .5), WOOD); box(X-3.2, y-6.2, b+13, X+3.2, y+.6, b+13.6, (.5, .6, .5), WOOD); teeth([(X-3, y+.3), (X+3, y+.3)], b+13.6, WOOD, 1., .5, 1.6, .4); house(X, y+.4, 6., 6., 17.2-b+b, 2.8, TILES_, False, 0, zz=b, wall=DARK, beams=False, front=False) if False else tiles_((X-3.8, y+1.2, b+17), (X+3.8, y+1.2, b+17), (X+3.8, y-2.8, b+20), (X-3.8, y-2.8, b+20), SLATES, 4); tiles_((X+3.8, y-6.8, b+17), (X-3.8, y-6.8, b+17), (X-3.8, y-2.8, b+20), (X+3.8, y-2.8, b+20), SLATES, 2); flag(X, y-2.8, b+20, 6, RED)        # the Empire's post at the long bridge

# ==== villages and towns, each with something of its own
def quay(x0, x1, y0, y1):                                                                                                     # level stone under houses that stand at the water
    t = max(g(v, y0+2) for v in np.linspace(x0+1, x1-1, 7))+.1; ashlar((x0, y1), (x1, y1), -13, t-.5, QUAY, tone=.5); ashlar((x1, y1), (x1, y0), -13, t-.5, QUAY, tone=.5); ashlar((x0, y0), (x0, y1), -13, t-.5, QUAY, tone=.5); m = round((x1-x0)/3); [box(x0+(x1-x0)*i/m+.05, y0+(y1-y0)*j/8+.05, t-.5, x0+(x1-x0)*(i+1)/m-.05, y0+(y1-y0)*(j+1)/8-.05, t+rnd(-.06, .06), (rnd(.3, .7), .3, rnd()), SLAB) for i in range(m) for j in range(8)]; i0, i1, j0, j1 = int(x0/F), int(x1/F)+1, int(y0/F), int(y1/F)+1; stand[j0:j1, i0:i1] = np.maximum(stand[j0:j1, i0:i1], t); return t
def village(c, r, rows, **k): x, y = cell(c, r); return [house(x+a, y+b, *q, **k) for a, b, *q in rows]
village(26, 39, ((6.6, 12.0, 13.4, 9, 8.2, 6.6, SLATES, False, .3), (22.4, 12.6, 14, 9.4, 9.4, 7.6, SLATES, True, .28), (25.0, 25.0, 12.6, 8.4, 7.6, 6.2, TILES_, False, -.3)), windows=2); x, y = cell(26, 39); bush(x+14.5, y+23.5, 1.5); bush(x+12., y+24.2, 1.0, .7, .9); steps_(x+27.6, y+26.4, 1); fence([(x+1, y+15), (x+1, y+24), (x+10, y+24)])                # Kohlingen
x, y = cell(117, 61); t = quay(x+1, x+34, y+12, y+31); boat(x+52, y+24, 8, 1.3); boat(x+23, y+38, 9.5, .1)
village(117, 61, ((6.8, 13.2, 13, 9.4, 8.4, 7.4, TILES_, True, .28), (24.2, 12.4, 14.6, 9.2, 9.2, 6.4, SLATES, False, .3), (11.8, 25.2, 11, 7.6, 7.2, 5.8, SLATES, False, -.3), (26.4, 25.0, 11, 8.4, 8.2, 6.6, TILES_, True, .25)), zz=t)                                                                                                # Nikeah and its market
x, y = cell(117, 61)
for i, hue in enumerate((.1, .9)):
    cx, cy = x+16.3+i*17.2, y+26.5; b = t; [box(cx+s_*2.-.14, cy+v-.14, b-.5, cx+s_*2.+.14, cy+v+.14, b+(4.2 if v else 5.), (.5, .5, .5), WOOD) for s_ in (-1, 1) for v in (-2.6, 0)]; crate(cx-.9, cy-.4, b, 1.5); crate(cx+1., cy-.5, b, 1.3)
    for j in range(6): u0, u1 = cx-2.4+j*.8, cx-1.6+j*.8; quad((u0, cy+.5, b+4.1), (u1, cy+.5, b+4.1), (u1, cy-3, b+5.3), (u0, cy-3, b+5.3), (.9, .3, .5) if j % 2 else (.5, BLUE if i == 0 else RED, .5), PLASTER if j % 2 else PAINT)
village(220, 115, ((7.6, 12.2, 13.6, 9, 7.8, 6.8, SLATES, False, .3), (8.8, 24.6, 13, 8.8, 7.6, 6.6, TILES_, True, .28)), wall=PAINT); x, y = cell(220, 115); bush(x+.4, y+23.6, 1.2); fence([(x-.6, y+4), (x-.6, y+20)])                   # Mobliz
x, y = cell(138, 203); t = quay(x+1, x+34, y+13, y+31); boat(x+20, y+38.5, 10, -.12); boat(x-7, y+39, 6.5, .9, False)
village(138, 203, ((6.8, 13.0, 13.2, 9.2, 8.4, 7.2, TILES_, True, .28), (24.0, 12.6, 14.4, 9.4, 11.6, 6, SLATES, False, .3), (8.4, 25.0, 13.6, 8.2, 7.6, 6, SLATES, False, -.3), (25.2, 25.2, 12, 8.6, 8.4, 6.8, TILES_, True, .25)), windows=2, zz=t)                                                                                             # Albrook
village(119, 149, ((7.2, 12.4, 14, 9.2, 8.6, 6.4, SLATES, False, .3), (23.8, 12.8, 13.4, 9.6, 9.4, 7.4, SLATES, True, .28), (24.4, 23.6, 13, 8.6, 7.6, 6.2, TILES_, False, -.3)), wall=BRICK, beams=False, windows=2); x, y = cell(119, 149); bush(x+13.4, y+24, 1.3, .3); barrel(x+2.5, y+14.6, g(x+2, y+14))                                                # Tzen, of stone
village(66, 226, ((7.0, 12.0, 13.4, 9, 8.2, 6.8, TILES_, True, .28), (8.8, 24.0, 14, 8.8, 8.4, 6.2, SLATES, False, .3), (7.2, 40.0, 13, 9.2, 8.2, 7., TILES_, True, -.28)), tone=.9); x, y = cell(66, 226); bush(x+14.6, y+39.6, 1.5, .8, .7); bush(x+1, y+27, 1.1, .8, .8)                                                                        # Maranda and its flowers
village(250, 128, ((8.4, 12.4, 14, 9.2, 8, 7.4, SLATES, True, .28), (5.8, 23.6, 13, 8.4, 7.4, 6.8, TILES_, False, .3)), wall=PLASTER, tone=.3); x, y = cell(250, 128); fence([(x+16.6, y+6), (x+16.6, y+22)]); bush(x+15.2, y+24.6, 1.1, .2)                                                                                                              # Thamasa

# Jidoor: where the rich live, white houses with pillars, and an owner's mansion above them
x, y = cell(27, 130); b = house(x+8, y+14, 17.6, 11, 12, 6, SLATES, False, .32, beams=False, windows=3, floors=2, tone=.95); [column(x+8+u, y+16, b+1, b+8.2, .5) for u in (-3.9, -1.3, 1.3, 3.9)]; box(x+2.8, y+13, b+8.2, x+13.2, y+16.9, b+9.2, (.7, .7, .6), TRIM); flat([[(x+2.6, y+16.95, b+9.2), (x+13.4, y+16.95, b+9.2), (x+8, y+16.95, b+12.2)]], (.9, .3, .6), TRIM); tiles_((x+2.2, y+13, b+8.8), (x+2.2, y+17.3, b+8.8), (x+8, y+17.3, b+12.2), (x+8, y+13, b+12.2), SLATES, 3); tiles_((x+13.8, y+17.3, b+8.8), (x+13.8, y+13, b+8.8), (x+8, y+13, b+12.2), (x+8, y+17.3, b+12.2), SLATES, 3); [bush(x+u, y+19.5, 1.1, .6, .85 if u < 8 else .7) for u in (.4, 15.6)]; steps_(x+8, y+18.4, 2)
for c, hue, s_ in ((26, TILES_, 1), (28, SLATES, -1)):
    x, y = cell(c, 131); b = house(x+8-s_*1.2, y+21, 13.6, 10, 10.8, 6, hue, False, 0, beams=False, windows=2, floors=2, tone=.95); tx, ty = x+8+s_*6.6, y+18; turned(tx, ty, [(2.5, b-2), (2.5, b+1), (2.3, b+1.1), (2.3, b+15), (2.7, b+15.3), (2.7, b+15.9), (0, b+16)], (.95, .2, .5), PLASTER, 14); cone(tx, ty, b+15.8, b+22, 2.9, hue); pane(tx, ty+2.25, b+10.6, 1.1, 2.4, TRIM); bush(x+8-s_*7, y+22.6, 1.2, .6, .8)
# Zozo: towers that were never finished, and planks from one to the next
x, y = cell(21, 92)
def slum(cx, cy, w, d, h, hue=.2):
    b = g(cx, cy-d/2); s = rnd(.05, .3); ashlar((cx-w/2, cy), (cx+w/2, cy), b-1, b+h*.42, BRICK, (.2, .6), 1.8, 2.6, tone=.25); box(cx-w/2+.2, cy-d, b-3, cx+w/2-.2, cy-.2, b+h*.42, (.2, .2, .5), BRICK); box(cx-w/2+.1, cy-d+.1, b+h*.42, cx+w/2-.1, cy-.1, b+h, (s, .95, rnd()), PLASTER); n = max(3, round(h/5))
    for i in range(1, n):
        zf = b+h*i/n; box(cx-w/2-.15, cy-d, zf-.25, cx+w/2+.15, cy+.2, zf+.2, (.3, .3, .5), WOOD)
        for u in np.linspace(-w*.27, w*.27, 2): (pane(cx+u, cy, zf+1.2, 1.3, 2., glass=DARK if rnd() < .6 else GLASS, sill=False) if rnd() < .85 else box(cx+u-1, cy-.2, zf+1, cx+u+1, cy+.2, zf+3.2, (.4, .5, .5), WOOD))
    door(cx, cy, b+.3, 1.7, 3.4, False); teeth([(cx-w/2+.4, cy-.4), (cx+w/2-.4, cy-.4)], b+h, BRICK, 1.5, 1.4, 1.1, .8, (.2, .3, .4)); box(cx+w*.22, cy-d*.7, b+h, cx+w*.22+1.2, cy-d*.7+1.2, b+h+3.4, (.3, .3, .4), IRON); box(cx+w/2-.6, cy-.1, b+2, cx+w/2-.15, cy+.35, b+h, (.3, .2, .5), IRON); return b+h
slum(x+5.2, y+12, 8.6, 9, 24); slum(x+14.6, y+10, 8.2, 8.6, 33); slum(x+26, y+12.8, 9.4, 9.4, 28); slum(x+8.6, y+24, 10, 8.6, 15); slum(x+22, y+26.6, 8.6, 9, 20); slum(x+27.8, y+40.6, 8, 9, 16); b = g(x+12, y+20); box(x+9, y+9.5, b+17.6, x+23, y+11.2, b+18., (.4, .5, .5), WOOD); box(x+12.6, y+20.4, b+12.6, x+19, y+21.8, b+13, (.4, .5, .5), WOOD); [crate(x+14.2+i*2, y+41-i, g(x+15, y+41)) for i in range(2)]

# ==== the opera house: pillars, a great blue roof and a round tower
x, y = cell(45, 154); x += 8; y += 23; b = g(x, y-8); box(x-9.6, y-20, b-3, x+9.6, y, b+1.4, (.6, .5, .5), SLAB); box(x-4.4, y, b-2, x+4.4, y+1.4, b+.7, (.6, .6, .5), SLAB); box(x-8.6, y-19, b+1.4, x+8.6, y-3.6, b+12, (.95, .2, .4), PLASTER); [column(x+u, y-1.4, b+1.4, b+10.4, .62) for u in np.linspace(-6.9, 3.9, 6)]; box(x-8.2, y-4, b+10.4, x+5.2, y-.4, b+11.8, (.8, .7, .6), TRIM); flat([[(x-8.2, y-.5, b+11.8), (x+5.2, y-.5, b+11.8), (x-1.5, y-.5, b+16.2)]], (.9, .3, .5), TRIM)
tiles_((x-9., y-19.5, b+11.6), (x-9., y+.1, b+11.6), (x-1.5, y+.1, b+17), (x-1.5, y-19.5, b+17), SLATES, 7); tiles_((x+6., y+.1, b+11.6), (x+6., y-19.5, b+11.6), (x-1.5, y-19.5, b+17), (x-1.5, y+.1, b+17), SLATES, 7); box(x-1.9, y-19.5, b+16.8, x-1.1, y+.1, b+17.5, (.5, .8, .1), SLATE); turned(x-1.5, y-.3, [(0, 0)]*2, (0, 0, 0), TRIM, 3) if False else None
tx, ty = x+6.9, y-5; turned(tx, ty, [(3.5, b-2), (3.5, b+2), (3.1, b+2.2), (3.1, b+17), (3.6, b+17.4), (3.6, b+18.2), (0, b+18.3)], (.95, .2, .5), PLASTER, 18); [turned(tx, ty, [(3.3, b+v), (3.3, b+v+.5)], (.8, .7, .6), TRIM, 18) for v in (7, 12)]; cone(tx, ty, b+18, b+27.5, 3.9, SLATES, 16); [pane(tx, ty+3.05, b+v, 1.2, 2.6, TRIM) for v in (3.2, 8.2, 13.2)]
for u in (-5.8, -1.5, 2.8): box(x+u-1.1, y-3.9, b+1.4, x+u+1.1, y-3.4, b+6.6, (.3, .5, .3), PAINT); box(x+u-1.5, y-3.8, b+6.6, x+u+1.5, y-3.2, b+7.2, (.8, .8, .5), TRIM)
turned(x-1.5, y-.2, [(0, b+12.4), (1.2, b+13.6), (0, b+14.8)], (.5, .5, .5), BRASS, 8, -math.pi, 0) if False else turned(x-1.5, y-.55, [(0, b+12.8), (1., b+13.8), (0, b+14.8)], (.6, .6, .5), BRASS, 10); [bush(x+s_*8.6, y+1.4, 1.2, .5, .8) for s_ in (-1, 1)]; steps_(x, y+2.6, 1)

# ==== castles
def castle(x, y, k=BRICK, hue=(.2, .8), tone=.3, glass=GLASS, gate=PAINT, grand=1.):                                                # Figaro: a gate house, the main part, the keep behind it, and two wings that hang on bridges so that all can sink into the sand
    b = g(x, y-12); W = lambda x0, x1, y_, z1, **q: ashlar((x+x0, y+y_), (x+x1, y+y_), b-2, b+z1, k, hue, tone=tone, **q); mass = lambda x0, x1, y0, y1, z1: box(x+x0, y+y0, b-3, x+x1, y+y1-.2, b+z1, (tone+.15, .5+GREY[0]*.5, np.mean(hue)), k); S = dict(k=k, hue=hue, tone=tone)
    side = lambda x_, y0, y1, z1, right: ashlar((x+x_, y+y1), (x+x_, y+y0), b-2, b+z1, k, hue, tone=tone) if right else ashlar((x+x_, y+y0), (x+x_, y+y1), b-2, b+z1, k, hue, tone=tone)
    for s_ in (-1, 1):                                                                                                                # the wings
        a, c = sorted((s_*10.4, s_*17.)); mass(a, c, -19, -7, 13); W(a, c, -7, 13); side(c if s_ > 0 else a, -19, -7, 13, s_ > 0); teeth([(x+a+1, y-7.3), (x+c-1, y-7.3)], b+13, k, s=(.55, .9, .7))
        for u, v, h in ((a+.3, -18.6, 17), (c-.3, -18.6, 17), (a+.3, -7.2, 15.5), (c-.3, -7.2, 15.5)): tower(x+u, y+v, b-2, b+h, 1.65, slits=(.42, .74) if v > -10 else (.8,), **S)
        door(x+s_*13.7, y-6.9, b+.2, 1.6, 3.4, False); pane(x+s_*13.7, y-6.9, b+7.4, 1.1, 2.2, TRIM, glass)
        for v in (-15.6, -11.6): a_, c_ = sorted((s_*6.6, s_*10.8)); box(x+a_, y+v-.25, b+8.6, x+c_, y+v+.25, b+9.1, (.5, .5, .5), IRON); box(x+a_, y+v-.2, b+10.8, x+c_, y+v+.2, b+11.2, (.5, .5, .5), IRON); [flat([[(x+a_+(c_-a_)*i/3, y+v+.2, b+9), (x+a_+(c_-a_)*i/3+.4, y+v+.2, b+9), (x+a_+(c_-a_)*(i+1)/3, y+v+.2, b+11)], [(x+a_+(c_-a_)*(i+1)/3, y+v+.2, b+9), (x+a_+(c_-a_)*i/3, y+v+.2, b+11), (x+a_+(c_-a_)*(i+1)/3-.4, y+v+.2, b+9)]], (.5, .5, .5), IRON) for i in range(3)]
        box(x+min(s_*6.6, s_*10.8), y-15.6, b+8.8, x+max(s_*6.6, s_*10.8), y-11.6, b+9.2, (.5, .5, .5), WOOD)
    mass(-7.2, 7.2, -22, -4, 14); W(-7.2, 7.2, -4, 14); side(7.2, -22, -4, 14, True); side(-7.2, -22, -4, 14, False); teeth([(x-6, y-4.4), (x+6, y-4.4)], b+14, k, s=(.55, .9, .7)); [tower(x+u, y+v, b-2, b+h, 1.9, slits=(.4, .72) if v > -10 else (.8,), **S) for u, v, h in ((-7.2, -21.6, 18), (7.2, -21.6, 18), (-7.2, -4.2, 17.5), (7.2, -4.2, 17.5))]
    mass(-4., 4., -4, 0, 8.6); W(-4., 4., 0, 8.6, skip=lambda u, v: abs(u-4.) < 1.7 and v < b+5.2); teeth([(x-2.4, y-.3), (x+2.4, y-.3)], b+8.6, k, s=(.55, .9, .7)); [tower(x+u, y-.9, b-2, b+11.5, 1.75, slits=(.35, .68), **S) for u in (-4.1, 4.1)]; box(x-1.9, y-.4, b-.5, x+1.9, y+.12, b+5.4, (.6, .7, .5), TRIM); box(x-1.45, y-.3, b-.5, x-.08, y+.24, b+4.9, (.6, .5, .5), gate); box(x+.08, y-.3, b-.5, x+1.45, y+.24, b+4.9, (.6, .5, .5), gate); box(x-2.2, y, b-1.5, x+2.2, y+1.6, b+.2, (.5, .5, .5), SLAB)
    mass(-4.2, 4.2, -21, -11.5, 27); ashlar((x-4.2, y-11.5), (x+4.2, y-11.5), b+13, b+27, k, hue, tone=tone); teeth([(x-3, y-11.8), (x+3, y-11.8)], b+27, k, s=(.55, .9, .7)); [tower(x+u, y+v, b+10, b+h, 1.75, slits=(.4, .72) if v > -15 else (), **S) for u, v, h in ((-4.2, -20.6, 31), (4.2, -20.6, 31), (-4.2, -11.7, 30), (4.2, -11.7, 30))]; pane(x, y-11.4, b+19.4, 1.7, 3.6, TRIM, glass); tower(x, y-16.6, b+24, b+36*grand, 2.7, slits=(.42,), n=11, **S); flag(x, y-16.6, b+36*grand-.4, 7, BLUE)
    if k == BRICK: box(x-1.5, y-11.7, b+14.6, x+1.5, y-11.2, b+18., (.5, BLUE, .5), PAINT)
def doma(x, y):                                                                                                                       # grey walls in steps, a tower at each corner, blue glass
    k, hue, S = SLAB, (.25, .75), dict(k=SLAB, hue=(.25, .75), tone=.55); b = g(x, y-10); mass = lambda x0, x1, y0, y1, z1: box(x+x0, y+y0, b-3, x+x1, y+y1-.2, b+z1, (.6, .4, .5), k); W = lambda x0, x1, y_, z0, z1, **q: ashlar((x+x0, y+y_), (x+x1, y+y_), b+z0, b+z1, k, hue, tone=.55, **q); gl = lambda u, v, zz, w=1.3, h=2.8: pane(x+u, y+v, b+zz, w, h, TRIM, SLATE)
    mass(-15.5, 15.5, -22, -2, 11); W(-15.5, 15.5, -2, -2, 11, skip=lambda u, v: abs(u-15.5) < 2. and v < b+5); teeth([(x-14, y-2.4), (x+14, y-2.4)], b+11, k); ashlar((x+15.5, y-2), (x+15.5, y-22), b-2, b+11, k, hue, tone=.55); ashlar((x-15.5, y-22), (x-15.5, y-2), b-2, b+11, k, hue, tone=.55)
    for u in (-15.4, -8.4, 8.4, 15.4): tower(x+u, y-2, b-2, b+(16 if abs(u) > 10 else 14), 2. if abs(u) > 10 else 1.7, slits=(.4, .7), **S)
    [tower(x+u, y-21.4, b-2, b+18, 2., slits=(.8,), **S) for u in (-15.4, 15.4)]; box(x-2.2, y-2.4, b-.5, x+2.2, y-1.75, b+5.6, (.8, .7, .5), TRIM); box(x-1.7, y-2.3, b-.5, x-.08, y-1.6, b+5., (.5, .5, .4), PAINT); box(x+.08, y-2.3, b-.5, x+1.7, y-1.6, b+5., (.5, .5, .4), PAINT); box(x-2.6, y-2, b-1.5, x+2.6, y+1.4, b+.25, (.6, .6, .5), SLAB); [gl(u, -1.95, 6.) for u in (-12, -5, 5, 12)]
    mass(-10.5, 10.5, -21, -8, 19); W(-10.5, 10.5, -8, 10, 19); teeth([(x-9.4, y-8.3), (x+9.4, y-8.3)], b+19, k); [tower(x+u, y-8.2, b+8, b+23, 1.8, slits=(.55,), **S) for u in (-10.3, 10.3)]; [gl(u, -7.95, 13) for u in (-6.6, 6.6)]; gl(0, -7.95, 12.6, 2.2, 4.4); box(x-3.4, y-8.2, b+10.6, x+3.4, y-6.6, b+11.6, (.7, .7, .5), TRIM)
    mass(-5.6, 5.6, -20, -11, 27); W(-5.6, 5.6, -11, 18, 27); [tower(x+u, y-11.2, b+17, b+30, 1.6, slits=(.5,), **S) for u in (-5.6, 5.6)]; flat([[(x-4.6, y-11, b+27), (x+4.6, y-11, b+27), (x, y-11, b+33)]], (.7, .4, .5), SLAB); tiles_((x-5., y-20, b+26.4), (x-5., y-10.4, b+26.4), (x, y-10.4, b+33.4), (x, y-20, b+33.4), SLATES, 6); tiles_((x+5., y-10.4, b+26.4), (x+5., y-20, b+26.4), (x, y-20, b+33.4), (x, y-10.4, b+33.4), SLATES, 6); gl(0, -10.9, 21, 1.8, 4.); flag(x, y-15, b+33, 7, BLUE)
def vector(x, y):                                                                                                                      # the capital of the Empire: a mountain of iron, one storey upon the other, and a tower that stands over the whole land
    b = g(x, y-10); rust = lambda: (rnd(0, .5), rnd(.7, 1.), rnd())
    def storey(w0, w1, y0, y1, z0, z1, lean, n):                                                                                       # sloping plates with ribs and pipes before them
        a = np.linspace(0, 1, n+1); F = lambda f, v, o=0.: (x+w0+(w1-w0)*f+(lean*.6*v if f < .5 else -lean*.6*v)*abs(2*f-1), y+y1-lean*v+o, b+z0+(z1-z0)*v)
        for i in range(n):
            for j in range(3): v0, v1 = j/3, (j+1)/3; quad(F(a[i], v0), F(a[i+1], v0), F(a[i+1], v1), F(a[i], v1), rust(), IRON); 
            for v in (.33, .66): p, q = F(a[i], v, .12), F(a[i+1], v, .12); quad((p[0], p[1], p[2]-.14), (q[0], q[1], q[2]-.14), (q[0], q[1], q[2]+.14), (p[0], p[1], p[2]+.14), (.2, .2, .5), DARK)
        for i in range(n+1): p, q = F(a[i], 0, .25), F(a[i], 1, .25); quad((p[0]-.28, p[1], p[2]), (p[0]+.28, p[1], p[2]), (q[0]+.28, q[1], q[2]), (q[0]-.28, q[1], q[2]), (.8, .9, .3), IRON)
        for s_, u in ((-1, w0), (1, w1)): e = lean*.6; P = [(x+u, y+y1, b+z0), (x+u, y+y0, b+z0), (x+u-s_*e, y+y0, b+z1), (x+u-s_*e, y+y1-lean, b+z1)]; quad(*(P if s_ > 0 else P[::-1]), rust(), IRON)
        box(x+w0+lean*.6-.5, y+y0, b+z1-.3, x+w1-lean*.6+.5, y+y1-lean+.5, b+z1+.35, (.4, .8, .5), IRON); rail = np.linspace(x+w0+lean*.6, x+w1-lean*.6, n*2+1); boxes([(r-.08, y+y1-lean+.2, b+z1+.3, r+.08, y+y1-lean+.36, b+z1+1.5) for r in rail]+[(rail[0], y+y1-lean+.2, b+z1+1.4, rail[-1], y+y1-lean+.38, b+z1+1.6)], (.5, .3, .5), IRON)
    storey(-18, 18, -24, 0, -1, 9, 2.4, 12); storey(-13.4, 13.4, -23, -5.4, 9, 17, 2., 9); storey(-9, 9, -22, -9.6, 17, 24, 1.6, 6); storey(-5, 5, -21, -12.6, 24, 38, 2.4, 4); box(x-3.4, y-19.5, b+38, x+3.4, y-14.4, b+40.5, rust(), IRON); box(x-2.2, y-18.6, b+40.5, x+2.2, y-15.4, b+43, rust(), IRON); [turned(x+u, y-17, [(.3, b+40), (.16, b+50), (0, b+50.4)], (.5, .6, .5), IRON, 7) for u in (-1.5, 1.5)]
    for u, v, h, r in ((-15.4, -5, 17, 1.8), (15.4, -5, 17, 1.8), (-11, -10, 25, 1.5), (11, -10, 25, 1.5)):                              # chimneys
        turned(x+u, y+v, [(r*1.25, b-1), (r*1.2, b+h*.55), (r, b+h*.6), (r*.9, b+h-1), (r*1.15, b+h-.8), (r*1.15, b+h), (r*.8, b+h), (r*.8, b+h-1.5)], (rnd(.3, .6), .9, rnd()), IRON, 14); [turned(x+u, y+v, [(r*1.3, b+h*f), (r*1.3, b+h*f+.4)], (.6, .6, .3), BRASS, 14) for f in (.2, .42, .72)]
    for u in (-8.6, -6.9, 6.9, 8.6, -12.4, 12.4): (box(x+u-.35, y-1.6, b, x+u+.35, y-.5, b+8.8, (.2, .9, .3), IRON), box(x+u-.5, y-1.7, b+4.2, x+u+.5, y-.3, b+4.8, (.5, .6, .3), BRASS))
    for u0, zz, dy, n_ in ((-11, 11.4, -6.4, 9), (-7, 19, -10.4, 6), (-3., 27, -13.6, 3), (-2.4, 32, -14., 3)):                                 # rows of small windows
        for i in range(n_): u = u0+i*(-2*u0)/(n_-1); abs(abs(u)-5.3) > 1.6 and box(x+u-.42, y+dy-.6, b+zz, x+u+.42, y+dy+.42, b+zz+1.7, (.2, .3, .5), DARK)
    for s_ in (-1, 1):                                                                                                                 # halls and boilers at its foot
        box(x+s_*13.6-3.4, y-3, b-1, x+s_*13.6+3.4, y+1.6, b+4.2, rust(), IRON); box(x+s_*13.6-3.8, y-3.2, b+4.2, x+s_*13.6+3.8, y+2., b+4.8, (.4, .5, .5), IRON); [box(x+s_*13.6+u-.6, y+1.2, b+1.2, x+s_*13.6+u+.6, y+1.8, b+3., (.3, .3, .3), GLASS) for u in (-1.9, 0, 1.9)]; turned(x+s_*7.6, y-1, [(2.1, b-1), (2.1, b+4.4), (1.5, b+5.4), (0, b+5.8)], (.3, .9, rnd()), IRON, 14); [turned(x+s_*7.6, y-1, [(2.2, b+v), (2.2, b+v+.35)], (.4, .4, .4), IRON, 14) for v in (.8, 3.6)]
    box(x-3.6, y-2, b-.5, x+3.6, y+.5, b+7.4, (.5, .9, .5), IRON); box(x-2.6, y-.5, b-.5, x+2.6, y+.62, b+6., (.1, .2, .5), DARK); boxes([(x-2.6+i*.86, y+.3, b-.5, x-2.4+i*.86, y+.75, b+6.) for i in range(7)], (.6, .6, .5), IRON); box(x-3.2, y+.3, b+6., x+3.2, y+.9, b+6.6, (.6, .7, .3), BRASS); box(x-3.4, y, b-1.5, x+3.4, y+2.4, b+.2, (.4, .4, .5), SLAB); [quad((x+u-1.4, y+v, b+zz), (x+u+1.4, y+v, b+zz), (x+u+1.4, y+v-.9, b+zz+4.), (x+u-1.4, y+v-.9, b+zz+4.), (.5, RED, .5), PAINT) for u, v, zz in ((-5.3, -6.4, 11), (5.3, -6.4, 11))]
doma(*[a+b for a, b in zip(cell(157, 84), (0, 24))]); vector(*[a+b for a, b in zip(cell(121, 187), (0, 24))])
for i, (c, r) in enumerate(((65, 76), (31, 48))): PART[0], GREY[0] = i+1, .55; castle(c*T, r*T+24.5, hue=(.55, .95), tone=.5)                       # Figaro Castle stands on one side of the mountains or on the other, or under the sand: part 1 and part 2
PART[0] = 0

# ==== bridges of pale stone: from shore to shore, a little higher in the middle
def bridge(c0, c1, r, over=9.):
    x0, x1 = c0*T-over, (c1+1)*T+over; yn, ys = r*T-1.5, r*T+19.5; b0, b1 = max(g(x0, r*T+14), 0), max(g(x1, r*T+14), 0); n = round((x1-x0)/2); u = np.linspace(0, 1, n+1); X = x0+(x1-x0)*u; rise = 5.5; D = b0+(b1-b0)*u+rise*np.sin(math.pi*u)+.4; spans = c1-c0+1; ax0, ax1 = c0*T+1.5, (c1+1)*T-1.5; wide = (ax1-ax0)/spans
    def under(x):                                                                                                                        # the arches
        q = (np.asarray(x, float)-ax0)/wide; f = (q % 1-.5)*2; return np.where((q > 0) & (q < spans) & (abs(f) < .80), WATER+.5+(8.2+.0*q)*np.sqrt(np.maximum(1-(f/.80)**2, 0)), -14.)
    for i in range(n):
        a, b = X[i], X[i+1]; c = (rnd(.3, .7), .4, rnd()); quad((a+.06, ys, D[i]), (b-.06, ys, D[i+1]), (b-.06, (yn+ys)/2+rnd(-2, 2), D[i+1]), (a+.06, (yn+ys)/2, D[i]), c, COBBLE); quad((a, (yn+ys)/2+1, D[i]-.02), (b, (yn+ys)/2+1, D[i+1]-.02), (b, yn, D[i+1]-.02), (a, yn, D[i]-.02), (rnd(.3, .7), .4, rnd()), COBBLE)
    m = n*4; v = np.linspace(x0, x1, m+1); lo = under((v[:-1]+v[1:])/2); dk = np.interp(v, X, D)
    for i in range(m):
        a, b = v[i], v[i+1]; l = min(lo[i], dk[i]-.9); course = 2.; zz = -14. if l < -13 else l
        while zz < dk[i]-.01: t = min((math.floor(zz/course)+1)*course, dk[i]); k_ = int(zz//course); brick = int((a+(1.6 if k_ % 2 else 0))//3.2); q = np.random.default_rng([abs(brick), abs(k_), r]).random(3); quad((a, ys, zz), (b, ys, zz), (b, ys, t), (a, ys, t), (.3+.5*q[0], .2+.3*q[1], q[2]), QUAY); zz = t if t-zz > 1e-6 else zz+course
        if l > -13: quad((a, yn, l), (b, yn, l), (b, ys, l), (a, ys, l), (.2, .2, .5), DARK); 
    for s_ in range(spans+1): xx = ax0+wide*s_; box(xx-1.9, ys-.5, -14, xx+1.9, ys+1.5, float(np.interp(xx, X, D))-1, (rnd(.4, .6), .4, rnd()), QUAY)
    for y_, h in ((yn+.3, 3.6), (ys-.6, 2.9)):                                                                                             # parapets, and a taller stone every few steps
        for i in range(n): a, b = X[i], X[i+1]; P = lambda q, w, e: (q, y_+w, (D[i] if q == a else D[i+1])+e); s = (rnd(.5, .8), .6, rnd(.3, .7)); quad(P(a, .8, -.6), P(b, .8, -.6), P(b, .8, h), P(a, .8, h), s, TRIM); quad(P(a, .8, h), P(b, .8, h), P(b, -.4, h), P(a, -.4, h), (.7, .9, .5), TRIM)
        for xx in np.linspace(x0+.9, x1-.9, spans*2+1): d = float(np.interp(xx, X, D)); box(xx-1.1, y_-.7, d-.8, xx+1.1, y_+1.1, d+h+1., (.6, .5, rnd(.3, .7)), TRIM); box(xx-1.35, y_-.95, d+h+1., xx+1.35, y_+1.35, d+h+1.5, (.8, .9, .5), TRIM)
    i0, i1, j0, j1 = int(x0/F), int(x1/F)+1, int(yn/F), int(ys/F)+1; stand[j0:j1, i0:i1] = np.maximum(stand[j0:j1, i0:i1] if over else -99, np.interp(np.arange(i0, i1)*F, X, D)[None])
A = Q['attr']; done = set()
for r, c in np.argwhere(A == 18):
    if (c-1, r) in done: done.add((c, r)); continue
    e = c
    while A[r, e+1] == 18: e += 1
    bridge(int(c), int(e), int(r)); done.add((c, r))
assert 1 <= len(lamps) <= 24; np.save(work+'/part_places.npy', L.all()); np.savez(work+'/places.npz', lamps=np.array(lamps, np.float32), stand=stand); print('places', len(L), 'triangles,', len(lamps), 'lamps')
