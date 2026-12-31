"""Iron, as the Empire builds with it: riveted plates, girders, pipes, vents, floor plates, railings and lamps.  Used by vector_scene.py and hall_scene.py.  x and y are pixels of the original map, z is up, 15 units are one metre."""
from mine_kit import *
RUST, PLATE, SOOT, GATE, SHEET, COPPER, FLOOR, WAY = WOOD, IRON, SNOW, SLATE, PLASTER, BRASS, PAVING, PAINT      # the renderer has colours of its own for these, see PLATE in world.hlsl
lights, red = [], []

class Side(Face):                                                                                                      # a wall that may lean: a = lower left corner, b = lower right one, c = upper left one, seen from outside
    def __init__(f, a, b, c): f.o, b, c = (np.asarray(P(*q), float) for q in (a, b, c)); f.len, f.high = np.linalg.norm(b-f.o), np.linalg.norm(c-f.o); f.u, f.z = (b-f.o)/f.len, (c-f.o)/f.high; f.n = np.cross(f.u, f.z); f.ax = np.stack([f.u, f.z, f.n])
    def at(f, u, v, w=0.): return f.o+np.multiply.outer(u, f.u)+np.multiply.outer(v, f.z)+np.multiply.outer(w, f.n)
def studs(p, ax, r=.48, h=.42, kind=STEEL, tone=.55):                                                                  # rivets: four small triangles each
    p = np.atleast_2d(p); q = [p+ax[0]*a*r+ax[1]*b*r for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; top = p+ax[2]*h; t = np.concatenate([np.stack([q[i], q[(i+1) % 4], top], 1) for i in range(4)]); G.add(t, kind, (tone, .6, .5))
def cut(r, h):                                                                                                         # what is left of a rectangle beside a hole
    a0, a1, b0, b1 = r; c0, c1, d0, d1 = h
    if c0 >= a1 or c1 <= a0 or d0 >= b1 or d1 <= b0: return [r]
    return [q for q in ((a0, max(a0, c0), b0, b1), (min(a1, c1), a1, b0, b1), (max(a0, c0), min(a1, c1), b0, max(b0, d0)), (max(a0, c0), min(a1, c1), min(b1, d1), b1)) if q[1]-q[0] > 1.1 and q[3]-q[2] > 1.1]
def plates(f, u0, u1, v0, v1, holes=(), big=27, small=9, rust=.22, lift=(.5, 2.1), keep=None, rivets=.8, kind=PLATE, back_=True):      # riveted plates of all sizes, each a little further out or in than the next
    todo, done = [(u0, u1, v0, v1)], []
    for h in holes: todo = [q for r in todo for q in cut(r, h)]
    if back_: q = np.array(todo); q = q if keep is None else np.array([r for r in _fine(todo, 5) if keep(((r[0]+r[1])/2,)*2+((r[2]+r[3])/2,)*2)]); boxes(f.at((q[:, 0]+q[:, 1])/2, (q[:, 2]+q[:, 3])/2, np.full(len(q), -1.)), f.ax, np.column_stack([(q[:, 1]-q[:, 0])/2+.05, (q[:, 3]-q[:, 2])/2+.05, np.full(len(q), 1.)]), SOOT, .01, .4)
    while todo:
        a0, a1, b0, b1 = r = todo.pop(); w, h = a1-a0, b1-b0
        if w > big or h > big*1.25 or (max(w, h) > small*2.2 and R.random() < .5) or (keep is not None and max(w, h) > 3.6 and not keep(r)):
            c = R.uniform(.3, .7)
            if w*R.uniform(.7, 1.4) > h: todo += [(a0, a0+w*c, b0, b1), (a0+w*c, a1, b0, b1)]
            else: todo += [(a0, a1, b0, b0+h*c), (a0, a1, b0+h*c, b1)]
        elif min(w, h) > 1.2 and (keep is None or keep(r)): done.append(r)
    if not done: return
    q = np.array(done); n = len(q); up = R.uniform(*lift, n); g = R.uniform(.12, .42, n); half = np.column_stack([(q[:, 1]-q[:, 0])/2-g, (q[:, 3]-q[:, 2])/2-g, up/2+.2]); which = R.random(n); mid = f.at((q[:, 0]+q[:, 1])/2, (q[:, 2]+q[:, 3])/2, up/2-.2); sort = np.where(which < rust, RUST, np.where(which > .95, SHEET, kind))
    for k in np.unique(sort): m = sort == k; boxes(mid[m], f.ax, half[m], int(k), .22, R.uniform(.15, .85, m.sum()))
    p = []
    for (a0, a1, b0, b1), h in zip(done, up):
        if min(a1-a0, b1-b0) < 5.5 or R.random() > rivets: continue
        s = R.uniform(2.9, 4.6); us, vs = np.arange(a0+1.5, a1-1.2, s), np.arange(b0+1.5, b1-1.2, s); p += [(u, v, h) for u in us for v in (b0+1.4, b1-1.4)]+[(u, v, h) for v in vs[1:] for u in (a0+1.4, a1-1.4)]
    if p: q = np.array(p); studs(f.at(q[:, 0], q[:, 1], q[:, 2]), f.ax)
def _fine(rects, s): return [(a, min(a+s, r[1]), b, min(b+s, r[3])) for r in rects for a in np.arange(r[0], r[1]-.01, s) for b in np.arange(r[2], r[3]-.01, s)]
def tube(pts, r, kind=COPPER, seg=10, clamp=15., tone=.55):                                                            # a pipe around corners, with clamps
    pts = [np.asarray(p, float) for p in pts]
    for a, b in zip(pts, pts[1:]):
        L = np.linalg.norm(b-a); lathe(a, [(r, 0), (r, L)], kind, seg, b-a, tone)
        for t in np.arange(clamp*.5, L-1, clamp): lathe(a+unit(b-a)*(t-.7), [(r, 0), (r+.55, .1), (r+.55, 1.3), (r, 1.4)], kind, seg, b-a, .85)
    for p in pts[1:-1]: lathe(p, [(0, -r*1.25), (r*.9, -r*.88), (r*1.25, 0), (r*.9, r*.88), (0, r*1.25)], kind, seg, tone=.8)
def vent(f, u, v, w, h, glow=0.):                                                                                      # a frame with slats; behind some of them it glows
    f.box(u-w/2, u+w/2, v, v+h, .5, 1.6, SOOT, .05, .3); [f.box(u-w/2+a, u+w/2-b, v+c, v+d, .6, 3.4, PLATE, .15, .7) for a, b, c, d in ((0, 0, 0, 1), (0, 0, h-1, h), (0, w-1, 0, h), (w-1, 0, 0, h))]
    if glow: f.box(u-w/2+1, u+w/2-1, v+1, v+h-1, 1.6, 1.8, GLASS, .02, .5); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), glow), np.full(len(G.s[-1]), .04), np.ones(len(G.s[-1]))])
    s = np.arange(v+1.8, v+h-1, 1.7); boxes(f.at(np.full(len(s), u), s, np.full(len(s), 2.4)), np.stack([f.u, unit(f.z*.72-f.n*.69), unit(f.n*.72+f.z*.69)]), (w/2-1, .85, .16), STEEL, .05, .35)
def dress(f, u0, u1, v0, v1, n, holes=(), keep=None, fire=0.):                                                         # what hangs on the plates: pipes, ducts, vents, boxes, a few ladders.  Nothing lies on top of the other
    taken = [(a-1, b+1, c-1, d+1) for a, b, c, d in holes]
    def free(q): return all(q[0] >= b or q[1] <= a or q[2] >= d or q[3] <= c for a, b, c, d in taken) and (keep is None or all(keep(r) for r in _fine([q], 12)))
    for _ in range(n):
        for _ in range(12):
            what = R.choice(('pipe', 'pipe', 'pipes', 'duct', 'vent', 'box', 'ladder', 'bar'), p=(.17, .12, .14, .13, .17, .15, .05, .07)); w, h = {'pipe': (4, R.uniform(18, 60)), 'pipes': (9, R.uniform(24, 70)), 'duct': (R.uniform(5, 8), R.uniform(16, 46)), 'vent': (R.uniform(7, 13), R.uniform(6, 10)), 'box': (R.uniform(4, 7), R.uniform(5, 9)), 'ladder': (6, R.uniform(26, 60)), 'bar': (R.uniform(20, 60), 4)}[what]
            h = min(h, v1-v0-2); w = min(w, u1-u0-2); u, v = R.uniform(u0+w/2+.5, u1-w/2-.5) if u1-u0 > w+1 else (u0+u1)/2, R.uniform(v0+.5, v1-h-.5) if v1-v0 > h+1 else v0+.5; q = (u-w/2, u+w/2, v, v+h)
            if free(q): break
        else: continue
        taken.append(q); pt = lambda a, b, c: f.p(a, b, c)
        if what in ('pipe', 'pipes'):
            for du, r in (((0, R.uniform(.9, 1.7)),) if what == 'pipe' else ((-2.7, 1.3), (0, .9), (2.6, 1.1))): tube([pt(u+du, v+1, 0), pt(u+du, v+1, 3.4), pt(u+du, v+h-1, 3.4), pt(u+du, v+h-1, 0)], r, COPPER if R.random() < .6 else STEEL, 8, tone=R.uniform(.3, .6))
        if what == 'duct': f.box(u-w/2+.4, u+w/2-.4, v, v+h, 0, 4.6, SHEET if R.random() < .5 else PLATE, .4, R.uniform(.3, .7)); [f.box(u-w/2, u+w/2, a, a+1.1, 0, 5.1, PLATE, .15, .7) for a in np.arange(v+1, v+h-1, 8.)]
        if what == 'vent': vent(f, u, v, w, h, R.uniform(.35, .75) if R.random() < fire else 0)
        if what == 'box': f.box(u-w/2, u+w/2, v, v+h, .4, R.uniform(3, 5), SHEET, .35, R.uniform(.3, .8)); f.box(u-w/2+1, u+w/2-1, v+h*.55, v+h-1, 3, 5.3, PLATE, .15, .4); tube([pt(u, v+h, 2), pt(u, min(v+h+R.uniform(4, 14), v1), 2)], .5, STEEL, 6, 99)
        if what == 'ladder': [f.box(u+s*2.6-.35, u+s*2.6+.35, v, v+h, 2.2, 3., STEEL, .08, .6) for s in (-1, 1)]; s = np.arange(v+1.5, v+h, 3.2); boxes(f.at(np.full(len(s), u), s, np.full(len(s), 2.6)), f.ax, (2.6, .28, .28), STEEL, .05, .7)
        if what == 'bar': f.box(u-w/2, u+w/2, v, v+1., 0, 4., PLATE, .15, .7), f.box(u-w/2, u+w/2, v+3, v+4, 0, 4., PLATE, .15, .7), f.box(u-w/2, u+w/2, v+.8, v+3.2, 0, 2.4, PLATE, .1, .4)
def rib(a, b, n, w=11., d=9., rung=17.):                                                                               # a great girder down the flank: a core, a cap with rivets, cross pieces
    a, b, n = np.asarray(P(*a), float), np.asarray(P(*b), float), unit(n); z = unit(b-a); n = unit(n-z*(n@z)); x = np.cross(z, n); L = np.linalg.norm(b-a); m = (a+b)/2; ax = np.stack([x, z, n]); n1 = max(2, int(L/24)); s = np.linspace(-L/2, L/2, n1+1); c = (s[1:]+s[:-1])/2
    boxes(m+np.outer(c, z)+n*(d/2-1), ax, (w*.30, L/n1/2-.15, d/2+1), PLATE, .3, R.uniform(.2, .6, n1)); boxes(m+np.outer(c, z)+n*(d+.6), ax, (w/2, L/n1/2-.2, .9), PLATE, .3, R.uniform(.35, .9, n1)); boxes(m+n*.5, ax, (w/2, L/2, .9), PLATE, .3, .4)
    q = np.arange(-L/2+2, L/2, 5.); studs(np.concatenate([m+np.outer(q, z)+x*s*(w/2-1.5)+n*(d+1.4) for s in (-1, 1)]), ax, .6, .5)
    q = np.arange(-L/2+rung/2, L/2, rung); boxes(m+np.outer(q, z)+n*(d/2), ax, (w/2-.3, .7, d/2), PLATE, .2, .6)
def floor(x0, y0, x1, y1, z, kind=FLOOR, size=32, off=(0, 0), edges=''):                                               # floor plates on a grid of two tiles, as in the original; edges: on which sides one sees how thick it is
    xs = np.unique(np.r_[x0, np.arange(math.ceil((x0-off[0])/size)*size+off[0], x1, size), x1]); ys = np.unique(np.r_[y0, np.arange(math.ceil((y0-off[1])/size)*size+off[1], y1, size), y1]); xs = xs[np.r_[True, np.diff(xs) > 2]]; xs[-1] = x1; ys = ys[np.r_[True, np.diff(ys) > 2]]; ys[-1] = y1
    c = [((a+b)/2, (d+e)/2, (b-a)/2, (e-d)/2) for a, b in zip(xs, xs[1:]) for d, e in zip(ys, ys[1:])]; c = np.array(c); mid = np.column_stack([c[:, 0]-OX, OY-c[:, 1], np.full(len(c), z-.6)]); boxes(mid, np.eye(3), np.column_stack([c[:, 2]-.22, c[:, 3]-.22, np.full(len(c), .6)]), kind, .2, R.uniform(.22, .78, len(c)))
    q = np.array([(a+sa*(w-1.9), b+sb*(h-1.9)) for a, b, w, h in c if min(w, h) > 5 for sa in (-1, 1) for sb in (-1, 1)]); len(q) and studs(np.column_stack([q[:, 0]-OX, OY-q[:, 1], np.full(len(q), z)]), np.eye(3), .7, .3)
    boxes(P((x0+x1)/2, (y0+y1)/2, z-1.7), np.eye(3), ((x1-x0)/2-.3, (y1-y0)/2-.3, .6), SOOT, .05, .5)
    for s in edges:
        a, b = {'s': ((x0, y1), (x1, y1)), 'n': ((x1, y0), (x0, y0)), 'w': ((x0, y0), (x0, y1)), 'e': ((x1, y1), (x1, y0))}[s]; f = Face(P(*a, z-7.4), P(*b, z-7.4)); f.box(0, f.len, 5.9, 7.7, -1.2, 1.7, STEEL, .3, .62); f.box(0, f.len, .0, 1.3, -1, 1.5, PLATE, .3, .7); f.box(0, f.len, 1.2, 6, -1, .3, PLATE, .1, .4); q = np.arange(3, f.len, 6.5); studs(np.stack([f.p(u, 6.8, 1.7) for u in q]), f.ax, .6, .4); [f.box(u-.4, u+.4, 1.2, 6, 0, 1.2, PLATE, .1, .6) for u in np.arange(8, f.len, 16.)]
def railing(pts, h=14., z=None, gap=15.):                                                                              # posts, three bars and a strip at the foot; pts = (x, y[, z])
    q = [np.asarray(P(*(p if len(p) == 3 else (*p, z))), float) for p in pts]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        L = np.linalg.norm(b-a); n = max(1, round(L/gap)); up = np.array((0, 0, 1.)); [beam(a+(b-a)*j/n, a+(b-a)*j/n+up*(h+.4), 1.25, 1.25, STEEL, unit(b-a) if abs((b-a)[2]) < 1 else (1, 0, 0), .55) for j in range(0 if i == 0 else 1, n+1)]
        for k, w in ((h, 1.45), (h*.66, .8), (h*.36, .8)): beam(a+up*k, b+up*k, w, w, STEEL, tone=.75 if k == h else .5)
        beam(a+up*1.3, b+up*1.3, .5, 2.2, PLATE, tone=.6); [lathe(a+(b-a)*j/n, [(0, 0), (1.6, 0), (1.6, .5), (0, .5)], STEEL, 8, tone=.4) for j in range(n+1)]
def globe(x, y, z, h=19., power=5.5e3):                                                                                  # a round lamp of milky glass on the railing
    p = P(x, y, z); lathe(p, [(1.7, 0), (1.7, 1), (.9, 1.6), (.9, h-3.6), (2.2, h-3), (2.2, h-2.2), (0, h-2.2)], STEEL, 12, tone=.6); lathe(p+(0, 0, h), [(0, -2.9), (1.7, -2.4), (2.7, -1), (2.9, .2), (2.4, 1.7), (1.3, 2.6), (0, 2.9)], GLASS, 16); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .30), np.full(len(G.s[-1]), .95), np.full(len(G.s[-1]), .45)]); lights.append((p+(0, -1.5, h), power))
def warning(f, u, v, power=2.6e3):                                                                                     # the red lamp above a door
    f.box(u-2.6, u+2.6, v, v+5.2, .5, 2.2, PLATE, .3, .5); lathe(f.p(u, v+2.6, 2), [(1.9, 0), (1.9, 1.2), (1.5, 2.5), (.8, 3.3), (0, 3.5)], GLASS, 12, f.n); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), R.random()), np.ones(len(G.s[-1])), np.ones(len(G.s[-1]))])
    for a in range(4): t = a*math.pi/2+.78; beam(f.p(u+math.cos(t)*2.3, v+2.6+math.sin(t)*2.3, 2), f.p(u+math.cos(t)*1.3, v+2.6+math.sin(t)*1.3, 5.9), .4, .4, PLATE)
    red.append((f.p(u, v+2, 9), power))
def prism(poly, x0, x1, lean=0., kind=PLATE):                                                                          # a slab that stands along the way north; poly = (y, z), lean = how far its top is shifted
    z0 = min(z for _, z in poly); z1 = max(z for _, z in poly); s = lambda x, y, z: P(x+lean*(z-z0)/(z1-z0), y, z); m = len(poly); c = (sum(y for y, _ in poly)/m, sum(z for _, z in poly)/m)
    t = [(s(x, *c), s(x, *poly[i]), s(x, *poly[(i+1) % m])) for x in (x0, x1) for i in range(m)]+[q for i in range(m) for a, b in ((poly[i], poly[(i+1) % m]),) for q in ((s(x0, *a), s(x1, *a), s(x1, *b)), (s(x0, *a), s(x1, *b), s(x0, *b)))]; t = np.array(t); mid = t.reshape(-1, 3).mean(0); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); bad = (n*(t.mean(1)-mid)).sum(1) < 0; t[bad] = t[bad][:, ::-1]; G.add(t, kind, (.4, 0, .5)); return s
