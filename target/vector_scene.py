"""The heights of Vector, capital of the Empire, at sunset (map 178).  blender -b --factory-startup --python vector_scene.py -- <work folder> tower|city      See vector_build.sh
A stepped tower of iron plates over a smoking city.  The original draws its floors one above the other on a flat picture; here they are real steps: the main floor lies at 0, the upper one at 48, the winch stands at 110, and below the last railing it goes down 420 units into the streets.
x and y are pixels of the original map, so everybody walks where the game wants them to; z is up.  15 units are one metre.  Left and right are mirrored around x = 296."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mine_kit import *
RUST, PLATE, SOOT, GATE, SHEET, COPPER, FLOOR, WAY = WOOD, IRON, SNOW, SLATE, PLASTER, BRASS, PAVING, PAINT; part_ = sys.argv[sys.argv.index('--')+2]; MID = 296; MX = lambda x: 2*MID-x      # the renderer has colours of its own for this city, see PLATE in world.hlsl
B, T, C, D, E, LOW = 48, 110, -64, -150, -260, -420; LEAN = .42; west = lambda z: 133+LEAN*z                              # heights of the floors, and how the flanks lean
def front(z): return 372 if z > C else 440+LEAN*(C-z) if z > D else 500+LEAN*(D-z) if z > E else 566+LEAN*(E-z)          # how far south the tower reaches at this height
back = lambda z: 118+LEAN*z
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
def key(f, u, v, s, w, kind=STEEL, up=1):                                                                                    # the angular pattern on the small doors: a line that winds inwards
    q = [(-1, -1), (-1, 1), (1, 1), (1, -.35), (-.3, -.35), (-.3, .35), (.35, .35)]
    g = math.copysign(1, s); s = abs(s)
    for (a, b), (c, d) in zip(q, q[1:]): a, c = sorted((a*g, c*g)); b, d = sorted((b*up, d*up)); f.box(u+a*s-.45, u+c*s+.45, v+b*s-.45, v+d*s+.45, w, w+.9, kind, .12, .8)
def small_door(x, y, up, parts):                                                                                       # a portal that stands out of the leaning wall; its two leaves slide apart (movable parts, see src/Parts.cs)
    f = Side((x-14, y, 0), (x+14, y, 0), (x-14, y, 10)); w0, w1 = 4, 24; h = 31
    [f.box(a, b, 0, h+6, -30, 3, PLATE, .5, .5) for a, b in ((0, w0), (w1, 28))]; f.box(-1.2, 29.2, h, h+6.5, -34, 4.4, PLATE, .5, .65); f.box(w0-.2, w1+.2, 0, h, -32, -30, SOOT, .1, .2); [f.box(a, b, 0, h, 3, 4.2, STEEL, .3, .6) for a, b in ((w0-1.6, w0), (w1, w1+1.6))]
    studs(np.stack([f.p(u, v, 3) for u in (1.2, 26.8) for v in np.arange(3, h, 4.)]), f.ax, .6, .5); warning(f, 14, h+8, 2.6e3); f.box(6, 22, h+6, h+9, -15, -4, SHEET, .4, .5); [f.box(7, 21, h+8.9, h+9.6, a, a+1, SOOT, .05, .3) for a in np.arange(-14, -5, 2.2)]; studs(np.stack([P(x-14+u, y+.5+d, h+6.5) for u in np.arange(1, 28, 4.3) for d in (-2, 9)]), np.eye(3), .7, .5)
    G.name('doors')
    for state, o in zip(parts, (0, 8.4)):
        G.part = state
        for s in (-1, 1): a, b = (w0-o, 14-o) if s < 0 else (14+o, w1+o); a, b = max(a, w0-.1), min(b, w1+.1); f.box(a, b, 0, h, -8, -6, GATE, .25, .5); (o == 0 and (key(f, 14+s*5, 10, 3.4*s, -6), key(f, 14+s*5, 21, 3.4*s, -6, up=-1), f.box(a+.3, b-.3, 14.8, 16, -6, -5.2, STEEL, .15, .7)))
        G.part = 0
    G.name('portals')
def prism(poly, x0, x1, lean=0., kind=PLATE):                                                                          # a slab that stands along the way north; poly = (y, z), lean = how far its top is shifted
    z0 = min(z for _, z in poly); z1 = max(z for _, z in poly); s = lambda x, y, z: P(x+lean*(z-z0)/(z1-z0), y, z); m = len(poly); c = (sum(y for y, _ in poly)/m, sum(z for _, z in poly)/m)
    t = [(s(x, *c), s(x, *poly[i]), s(x, *poly[(i+1) % m])) for x in (x0, x1) for i in range(m)]+[q for i in range(m) for a, b in ((poly[i], poly[(i+1) % m]),) for q in ((s(x0, *a), s(x1, *a), s(x1, *b)), (s(x0, *a), s(x1, *b), s(x0, *b)))]; t = np.array(t); mid = t.reshape(-1, 3).mean(0); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); bad = (n*(t.mean(1)-mid)).sum(1) < 0; t[bad] = t[bad][:, ::-1]; G.add(t, kind, (.4, 0, .5)); return s
def fin(poly, x0, x1, lean, side):                                                                                     # the great blades beside the winch
    s = prism(poly, x0, x1, lean); m = len(poly); mid = (x0+x1)/2
    for i in range(m):                                                                                                 # a strong rim all around, and rivets along it
        a, b = s(mid, *poly[i]), s(mid, *poly[(i+1) % m]); d = unit(b-a); beam(a-d*.8, b+d*.8, abs(x1-x0)+3.4, 2.4, PLATE, np.cross(d, (1, 0, 0)), .62); o = unit(np.cross(d, (1, 0, 0))); o = o if (a-s(mid, sum(y for y, _ in poly)/m, sum(z for _, z in poly)/m))@o > 0 else -o; beam(a+o*1.3+d*1.5, b+o*1.3-d*1.5, abs(x1-x0)*.42, 1.2, SHEET, o, .4); q = np.arange(2.5, np.linalg.norm(b-a)-1, 5.); len(q) and studs(np.concatenate([a+np.outer(q, d)+o*1.2+np.array((e*(abs(x1-x0)/2-.4), 0, 0)) for e in (-1, 1)]), np.stack([d, np.cross(o, d), o]), .75, .6)
        for x in (min(x0, x1)-.2, max(x0, x1)+.2):
            q = np.arange(3, np.linalg.norm(b-a)-2, 4.4); sg = -1 if x < mid else 1; k = unit(np.cross((sg, 0, 0), d)); c = s(mid, sum(y for y, _ in poly)/m, sum(z for _, z in poly)/m); k = k if (c-a)@k > 0 else -k; len(q) and studs(a+np.outer(q, d)+k*3.2+np.array((x-mid, 0, 0)), np.stack([d, k, np.array((sg, 0, 0.))]), .6, .5)
    ys = [y for y, _ in poly]; zs = [z for _, z in poly]; inside = lambda y, z: all((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(y-a[0]) <= 0 for a, b in zip(poly, poly[1:]+poly[:1])) or all((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(y-a[0]) >= 0 for a, b in zip(poly, poly[1:]+poly[:1]))
    for x, sg in ((min(x0, x1), -1), (max(x0, x1), 1)):
        y0, y1, z0, z1 = min(ys), max(ys), min(zs), max(zs); l = lean*1.; f = Side((x, y0, z0), (x, y1, z0), (x+l, y0, z1)) if sg < 0 else Side((x, y1, z0), (x, y0, z0), (x+l, y1, z1)); yy = (lambda u: y0+u) if sg < 0 else (lambda u: y1-u); k = (z1-z0)/f.high
        plates(f, 0, f.len, 0, f.high, keep=lambda r: all(inside(yy(u), z0+v*k) for u in r[:2] for v in r[2:]), big=22, small=8, rust=.35, back_=False)

# ---- the tower
def trunk():
    G.name('flanks')
    for w in (1, 0):
        m = (lambda x: x) if w else MX; z = lambda v, f: LOW+v/f.high*-LOW; y0, y1 = back(LOW), front(LOW); f = Side((m(west(LOW)), y0, LOW), (m(west(LOW)), y1, LOW), (m(133), y0, 0)) if w else Side((m(west(LOW)), y1, LOW), (m(west(LOW)), y0, LOW), (m(133), y1, 0)); yy = (lambda u: y0+u) if w else (lambda u: y1-u)
        def keep(r): return all(back(z(v, f))-.5 <= yy(u) <= front(z(v, f)-.01)+.5 for u in r[:2] for v in r[2:])
        L = f.len; high = f.high; cols = [118, 196, 274, 352]                                                          # the girders divide the flank into fields
        plates(f, 0, L, high*.33, high-1, keep=keep, big=30, small=9, rust=.42); plates(f, 0, L, 0, high*.33, keep=keep, big=52, small=17, rust=.35, rivets=.3)
        G.name('flank works'); hold = [((c-7-y0, c+7-y0) if w else (y1-c-7, y1-c+7))+(0, high) for c in cols[1:]]; ledges = [(0, L, (q-LOW)/-LOW*high-4, (q-LOW)/-LOW*high+4) for q in (C, D, E)]
        dress(f, 0, L, high*.45, high-3, 95 if w else 40, hold+ledges, keep, .07); dress(f, 0, L, 0, high*.45, 40 if w else 15, hold+ledges, keep, .10); G.name('girders'); n = np.array((-1 if w else 1, 0, LEAN))
        for c in cols[1:]: rib((m(west(LOW)), c, LOW), (m(133), c, 0), n)
        rib((m(west(LOW)), back(LOW), LOW), (m(133), back(0), 0), n, 14, 8); rib((m(west(LOW)), front(LOW), LOW), (m(west(E)), front(E-.1), E), n+(0, -.6, 0), 15, 7); rib((m(west(E)), front(E+.1), E), (m(west(D)), front(D-.1), D), n+(0, -.6, 0), 15, 7); rib((m(west(D)), front(D+.1), D), (m(west(C)), front(C-.1), C), n+(0, -.6, 0), 14, 7); rib((m(west(C)), 372, C), (m(133), 372, 0), n+(0, -.8, 0), 12, 6)
        G.name('ledges')
        for q in (C, D, E):                                                                                            # narrow walks along the flank, with a hand rail: they show how big it is
            x = west(q); a, b = back(q)+6, (366 if q == C else front(q+.1)-4); boxes(P(m(x-4), (a+b)/2, q), np.eye(3), (5.5, (b-a)/2, .8), FLOOR, .2, .5); [beam(P(m(x-8.8), y, q), P(m(x-8.8), y, q+12), 1, 1, STEEL, tone=.6) for y in np.arange(a+2, b, 19)]; [beam(P(m(x-8.8), a, q+h), P(m(x-8.8), b, q+h), .9, .9, STEEL, tone=.6) for h in (6, 12)]; [beam(P(m(x-8), y, q-1), P(m(x+LEAN*-9), y, q-10), 1.6, 1.6, PLATE) for y in np.arange(a+6, b, 38)]
            tube([P(m(x-2.5), a+3, q+5), P(m(x-2.5), b-3, q+5)], 1.7, COPPER, 8, 24)
    G.name('front walls')
    for za, zb, n in ((D, C, 40), (E, D, 34), (LOW, E, 20)):
        yb, yt = front(za+.1), front(zb-.1); f = Side((west(za), yb, za), (MX(west(za)), yb, za), (west(za), yt, zb)); k = (west(zb)-west(za))/f.high; keep = lambda r: all(k*v-.5 <= u <= f.len-k*v+.5 for u in r[:2] for v in r[2:]); far = za == LOW
        plates(f, 0, f.len, 0, f.high-1, keep=keep, big=44 if far else 30, small=14 if far else 9, rust=.24, rivets=.3 if far else .75); dress(f, 0, f.len, 1, f.high-3, n, (), keep, .16)
        for x in np.arange(MID-200, MID+201, 80.): rib((x, yb, za), (x, yt, zb), (0, -1, LEAN), 10, 7)
    G.name('lower floors'); floor(100, 372, 492, 440, C, edges='swe'); floor(west(D), 476, MX(west(D)), 500, D, edges='s'); floor(west(E), 546, MX(west(E)), 566, E, size=40, edges='s')
    G.name('railings'); railing([(103.5, 377), (103.5, 436.5), (488.5, 436.5), (488.5, 377)], z=C); railing([(west(D)+4, 496), (MX(west(D))-4, 496)], z=D, gap=18); G.name('main wall')
    f = Side((160, 418, C), (432, 418, C), (160, 406, 0)); plates(f, 0, f.len, 0, f.high-6, big=27, rust=.2); dress(f, 2, f.len-2, 1, f.high-8, 34, [(u-6, u+6, 0, 99) for u in (0, 54.4, 108.8, 163.2, 217.6, 272)], None, .18); [rib((160+u, 418, C), (160+u, 406, -4), (0, -1, .19), 10, 6) for u in (3, 54.4, 108.8, 163.2, 217.6, 269)]
    for w in (1, 0):
        m = (lambda x: x) if w else MX; a, b = ((160, 372), (160, 418)) if w else ((432, 418), (432, 372)); f = Side((*a, C), (*b, C), (a[0]+(4 if w else -4), a[1], 0)); plates(f, 0, f.len, 0, f.high-6); a, b = ((west(C), 378), (161, 378)) if w else ((431, 378), (MX(west(C)), 378)); f = Side((*a, C), (*b, C), (a[0], 372, 0)); k = -LEAN*C/f.high; keep = (lambda r: r[0] >= k*r[3]-.5) if w else (lambda r: r[1] <= f.len-k*r[3]+.5); plates(f, 0, f.len, 0, f.high-6, keep=keep); dress(f, 4, f.len-4, 2, f.high-8, 7, (), keep, .2)
def main_floor():
    G.name('main floor'); [floor(a, c, b, d, 0, edges='') for a, b, c, d in ((164, 238, 326, 376), (274, 318, 326, 376), (354, 428, 326, 376), (238, 274, 326, 337), (318, 354, 326, 337), (238, 274, 357, 376), (318, 354, 357, 376))]; floor(164, 376, 428, 391, 0, WAY, 48, edges=''); floor(164, 391, 428, 406, 0, edges='swe')
    for w in (1, 0): m = (lambda x: x) if w else MX; q = sorted((m(133), m(180))); floor(q[0], 208, q[1], 326, 0, edges='w' if w else 'e'); q = sorted((m(133), m(164))); floor(q[0], 326, q[1], 372, 0, edges=('w' if w else 'e')+'s'); q = sorted((m(133), m(196))); floor(q[0], 128, q[1], 208, 0, edges='w' if w else 'e')
    G.name('railings'); railing([(137, 180), (137, 361), (168, 361), (168, 402), (424, 402), (424, 361), (455, 361), (455, 180)], z=0); G.name('lamps'); [globe(x, 402, 0) for x in (201, 296, 391)]
def upper_floor():
    G.name('upper floor'); floor(196, 207, 288, 268, B, edges='w'); floor(304, 207, 396, 268, B, edges='e'); floor(288, 150, 304, 296, B, WAY, 48, edges=''); floor(258, 268, 288, 296, B, edges='sw'); floor(304, 268, 334, 296, B, edges='se')
    for w in (1, 0): m = (lambda x: x) if w else MX; q = sorted((m(196), m(240))); floor(q[0], 128, q[1], 207, B, edges='w' if w else 'e'); q = sorted((m(196), m(258))); floor(q[0], 268, q[1], 294, B-2, SHEET, 21, edges='')
    G.name('upper walls'); f = Side((180, 330, 0), (412, 330, 0), (180, 294, B)); k = 16/f.high; keep = lambda r: all(k*v-.5 <= u <= f.len-k*v+.5 for u in r[:2] for v in r[2:]); holes = [(20.6, 51.4, 0, 46), (180.6, 211.4, 0, 46)]; plates(f, 0, f.len, 0, f.high-2, holes, keep=keep, big=24, rust=.18); dress(f, 54, 99, 2, f.high-3, 7, (), None, .5); dress(f, 133, 178, 2, f.high-3, 7, (), None, .5)
    for u in (99, 133): rib((180+u, 330, 0), (180+u, 294, B-1), (0, -1, .7), 7, 5)
    for w in (1, 0):
        m = (lambda x: x) if w else MX; f = Side((180, 208, 0), (180, 330, 0), (196, 208, B)) if w else Side((412, 330, 0), (412, 208, 0), (396, 330, B)); k2 = 36/f.high; keep2 = (lambda r: r[1] <= f.len-k2*r[3]+.5) if w else (lambda r: r[0] >= k2*r[3]-.5); plates(f, 0, f.len, 0, f.high-6, keep=keep2, rust=.3); dress(f, 6, f.len-40, 1, f.high-8, 11, (), keep2, .1)
        rib((m(180), 330, 0), (m(196), 294, B), (-1 if w else 1, -1, .6), 11, 5); f = Side((195, 130, 0), (195, 208, 0), (195, 130, B)) if w else Side((397, 208, 0), (397, 130, 0), (397, 208, B)); plates(f, 0, f.len, 0, f.high-7, rust=.25); prism([(206, 0), (215, 0), (215, 60), (206, 60)], m(174), m(200), 0); G.name('braces'); q = [(m(x), y, z) for x, y, z in ((172, 210.5, 0), (190, 210.5, 63))]; rib(q[0], q[1], (-1 if w else 1, 0, .3), 9, 3.5); G.name('upper walls')
        G.name('works on the ledge'); tube([P(m(202), 274, B+3.2), P(m(202), 290, B+3.2), P(m(240), 290, B+3.2), P(m(240), 290, B-6)], 2.1, COPPER, 10, 12); tube([P(m(208), 270, B+2.4), P(m(208), 283, B+2.4), P(m(255), 283, B+2.4)], 1.4, STEEL, 8, 11)
        for x, h in ((216, 9), (229, 12), (248, 8)): boxes(P(m(x), 275.5, B+h/2-2), np.eye(3), (4.6, 3.8, h/2), SHEET, .5, R.uniform(.3, .7)); boxes(P(m(x), 275.5, B+h-1.5), np.eye(3), (5.1, 4.3, .6), PLATE, .2, .7); [boxes(P(m(x), 279.6, B-1+j*1.8), np.eye(3), (3.4, .4, .4), SOOT, .05, .3) for j in range(1, int(h/2))]
        G.name('railings'); railing([(m(199.5), 180), (m(199.5), 265), (m(261.5), 265), (m(261.5), 292.5), (m(283), 292.5)], z=B); railing([(m(283), 292.5, B), (m(283), 298.5, B), (m(283), 354, 1.), (m(283), 359, 0)]); G.name('upper walls')
def way_down():                                                                                                        # the stairs in the middle: thirteen steps of floor plate between two girders
    G.name('stairs'); n = 12
    for i in range(n): y, z = 298+(i+.5)*56/n, B-(i+.7)*B/n; boxes(P(MID, y, z), np.eye(3), (11.6, 56/n/2+.5, .55), WAY, .15, R.uniform(.4, .8)); boxes(P(MID, y+56/n/2+.3, z-.1), np.eye(3), (11.6, .35, .8), STEEL, .1, .9); boxes(P(MID, y-1.9, z-2), np.eye(3), (11.2, .25, 1.7), SOOT, .05, .5)
    for s in (-1, 1): a, b = P(MID+s*12.4, 296, B-2.6), P(MID+s*12.4, 355.5, -1.4); beam(a, b, 1.4, 6.4, PLATE, tone=.6); beam(a+(s*.6, 0, 3), b+(s*.6, 0, 3), 2.4, .9, STEEL, tone=.7); d = b-a; L = np.linalg.norm(d); q = np.arange(3, L, 5.); studs(a+np.outer(q, d/L)+np.array((s*.8, 0, 0)), np.stack([d/L, unit(np.cross((s, 0, 0), d/L)), np.array((s, 0, 0.))]), .6, .5); [beam(P(MID+s*12.4, y, 0), P(MID+s*12.4, y, h), 2.2, 2.2, PLATE) for y, h in ((312, 32), (331, 15))]
    G.name('fire pits')                                                                                                # beside the stairs one looks down into the works: it glows
    for w in (1, 0):
        m = (lambda x: x) if w else MX; x0, x1 = sorted((m(238), m(274))); y0, y1 = 337, 357; railing([(x0-2, y0-4), (x0-2, y1+3), (x1+2, y1+3), (x1+2, y0-4)], z=0, gap=12)
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))): f = Face(P(*a, .4), P(*b, .4)); f.box(-1.5, f.len+1.5, -.6, .9, -.3, 2.2, STEEL, .2, .6)
        xs = np.arange(x0+2.2, x1, 2.6); boxes(np.column_stack([xs-OX, np.full(len(xs), OY-(y0+y1)/2), np.full(len(xs), .1)]), np.eye(3), (.42, (y1-y0)/2, .8), STEEL, .08, .5); [boxes(P((x0+x1)/2, y, -.4), np.eye(3), ((x1-x0)/2, .5, .7), PLATE, .1, .6) for y in (y0+6, y0+13)]
        for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))): f = Side((*a, -42), (*b, -42), (*a, 0)); plates(f, 0, f.len, 0, 41, big=14, small=6, rust=.3, lift=(.3, 1.2))
        q = np.array([[P(x0, y0, -36), P(x1, y0, -36), P(x1, y1, -36)], [P(x0, y0, -36), P(x1, y1, -36), P(x0, y1, -36)]])[:, ::-1]; G.add(q, GLASS, (.16, .04, 1.)); lights.append((P((x0+x1)/2, (y0+y1)/2-1, -13), -2.2e4)); tube([P(x0+4, y0+4, -14), P(x1-4, y0+4, -14)], 1.6, COPPER, 8, 9); tube([P(x0+1, y0+9, -21), P(x1-1, y0+9, -21)], 1.1, STEEL, 8, 9)
def crown():
    G.name('winch house'); f = Side((238, 207, B), (354, 207, B), (238, 203, T)); hole = (58-23, 58+23, 0, 44); plates(f, 0, f.len, 0, f.high-6, [hole], big=22, rust=.14); dress(f, 1, 33, 2, f.high-9, 9, (), None, .12); dress(f, 83, 115, 2, f.high-9, 9, (), None, .12); dress(f, 36, 80, 53, f.high-8, 4, (), None, 0)
    for w in (1, 0): m = (lambda x: x) if w else MX; g = Side((238, 100, B), (238, 207, B), (242, 100, T)) if w else Side((354, 207, B), (354, 100, B), (350, 207, T)); plates(g, 0, g.len, 0, g.high-6, rust=.3); dress(g, 0, g.len, 2, g.high-8, 9, (), None, .05); rib((m(238), 207, B), (m(242), 203, T-3), (-1 if w else 1, -1, 0), 8, 4)
    G.name('portals'); o = f.p(58, 0, 0); g = Side((MID-24, 207, B), (MID+24, 207, B), (MID-24, 207, B+10))              # the great gate
    [g.box(a, b, 0, 41, -20, 4.5, PLATE, .6, .55) for a, b in ((0, 5.5), (42.5, 48))]; g.box(-1.5, 49.5, 36, 44, -22, 6, PLATE, .6, .6); g.box(1, 47, 34.6, 36.4, -4, 5.2, STEEL, .3, .7); [g.box(a, b, 0, 35, 4.5, 5.8, STEEL, .3, .6) for a, b in ((4, 5.8), (42.2, 44))]; studs(np.stack([g.p(u, v, 4.5) for u in (1.5, 46.5) for v in np.arange(3, 36, 4.)]+[g.p(u, 40, 6) for u in np.arange(2, 48, 4.4)]), g.ax, .75, .6); warning(g, 24, 45, 3.4e3)
    for s in (-1, 1): i = Side((MID-18.5, 206, B), (MID-18.5, 152, B), (MID-18.5, 206, B+36)) if s > 0 else Side((MID+18.5, 152, B), (MID+18.5, 206, B), (MID+18.5, 152, B+36)); plates(i, 0, 54, 0, 36, big=18, rust=.1); tube([i.p(0, 28, 2.5), i.p(54, 28, 2.5)], 1.3, COPPER, 8, 11)
    boxes(P(MID, 178, B+37), np.eye(3), (19, 28, 1), PLATE, .1, .3); e = Side((MID-19, 151, B), (MID+19, 151, B), (MID-19, 151, B+36)); plates(e, 0, 38, 0, 36, big=16, rust=.1); floor(MID-18.5, 150, 288, 207, B, edges=''); floor(304, 150, MID+18.5, 207, B, edges=''); lights.append((P(MID, 172, B+30), 1.0e4)); lathe(P(MID, 172, B+35.6), [(0, -4), (2, -3.4), (2.8, -1.6), (2.8, 0)], GLASS, 14); G.s[-1] = np.column_stack([np.full(len(G.s[-1]), .30), np.full(len(G.s[-1]), .95), np.full(len(G.s[-1]), .45)])
    G.name('doors')
    for state, o in ((1, 0), (2, 14.5)):                                                                               # two leaves of violet plates with a wheel across the middle
        G.part = state
        for s in (-1, 1):
            a, b = (5.5-o, 24-o) if s < 0 else (24+o, 42.5+o); a, b = max(a, 5.4), min(b, 42.6); g.box(a, b, 0, 35, -4.5, -2, GATE, .3, .5)
            if o == 0:
                for v0, v1 in ((2, 10), (11.5, 22.5), (24, 33.5)): g.box(a+1.5, b-1.8, v0, v1, -2, -1, GATE, .35, R.uniform(.45, .8)); studs(np.stack([g.p(u, v, -1) for u in np.linspace(a+2.6, b-2.9, 5) for v in (v0+1.1, v1-1.1)]), g.ax, .55, .5)
                g.box(24+s*.2 if s > 0 else 22.4, 25.6 if s > 0 else 23.8, 0, 35, -2, -.4, STEEL, .2, .7)
            else: g.box(a, b, 2, 33.5, -2, -1, GATE, .35, .6)
        if o == 0:
            for j in range(12): t0, t1 = j*math.pi/6, (j+1)*math.pi/6; g.bar((24+math.cos(t0)*5.6, 17.5+math.sin(t0)*5.6), (24+math.cos(t1)*5.6, 17.5+math.sin(t1)*5.6), 1.3, -1, .8, STEEL)
            for t in (0, math.pi/2): g.bar((24-math.cos(t)*7.2, 17.5-math.sin(t)*7.2), (24+math.cos(t)*7.2, 17.5+math.sin(t)*7.2), 1.2, -.8, .6, STEEL)
            lathe(g.p(24, 17.5, -1), [(0, 0), (2.3, 0), (2.3, 2), (1.2, 2.8), (0, 2.8)], COPPER, 14, g.n, .8)
        G.part = 0
    G.name('winch floor'); floor(240, 96, 352, 206, T, edges='swe'); G.name('railings'); railing([(243.5, 100), (243.5, 202.5), (348.5, 202.5), (348.5, 100)], z=T); G.name('blades')
    for w in (1, 0):
        m = (lambda x: x) if w else MX; s = 1 if w else -1; fin([(222, B), (138, B), (146, 158), (158, 164), (171, 150)], m(226), m(236), 5*s, s); G.name('works on the blades')
        for y, z in ((158, 124), (166, 138)): lathe(P(m(237), y, z), [(0, 0), (3.4, 0), (3.4, 2), (2.5, 2.4), (2.5, 6), (3.6, 6.4), (3.6, 8), (0, 8.4)], COPPER, 14, (s, 0, 0), .6); tube([P(m(243), y, z), P(m(247), y, z), P(m(247), y-6, z-10), P(m(247), y-6, T)], 1.3, COPPER, 8, 9)
        for x, y, z, h in ((233, 152, 164, 22), (228.5, 205, 78, 0)):                                                   # lightning rods, crosses as in the original
            if h: beam(P(m(x), y, z-3), P(m(x), y, z+h), .9, .9, STEEL, tone=.7); beam(P(m(x)-4.5, y, z+h*.62), P(m(x)+4.5, y, z+h*.62), .7, .7, STEEL, tone=.7); lathe(P(m(x), y, z+h), [(0, -.8), (1, 0), (0, 1.6)], COPPER, 8)
        G.name('blades')
def winch():
    G.name('winch'); y, z = 148, T; ox = lambda x: P(x, y, 0)
    boxes(P(MID, y, z+3), np.eye(3), (46, 25, 3), PLATE, .6, .4); boxes(P(MID, y, z+7.5), np.eye(3), (42, 21, 2), SOOT, .4, .7); [boxes(P(MID+a, y+22.5, z+5.5), np.eye(3), (5, 5, 5.5), PLATE, .6, .55) for a in (-24, 0, 24)]; studs(np.array([P(MID+a, y+25.02, z+3) for a in np.arange(-44, 45, 5.5) if min(abs(a-b) for b in (-24, 0, 24)) > 6]), np.stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)]).astype(float), .8, .6)
    for a in (-24, 0, 24):                                                                                             # the teeth that drive the drums
        n = 14; c = P(MID+a, y+28, z+7.5); lathe(c, [(0, 0), (6.2, 0), (6.2, 2), (2.2, 2), (2.2, 3), (0, 3)], COPPER, 20, (0, -1, 0), .5)
        for j in range(n): t = j*2*math.pi/n; d = np.array((math.cos(t), 0, math.sin(t))); boxes(c+d*6.8+np.array((0, -1, 0)), np.stack([np.cross((0, 1, 0), d), d, (0, 1., 0)]), (.8, .95, 1), COPPER, .15, .75)
    for s in (-1, 1):
        c = P(MID+s*22, y, z+31); r = 18.; prof = [(0, -16.5), (r+4, -16.5), (r+4, -14.2), (r+2.6, -14), (r+2.6, -13.2)]; k = -12.8
        while k < 12.6: prof += [(r-.6, k), (r+.15, k+.28), (r+.15, k+.92), (r-.6, k+1.2)]; k += 1.28                 # rope lies around the drums in tight turns
        body = lambda q, kind, tone, seg=44: lathe(c, q, kind, seg, (1, 0, 0), tone); body(prof[5:], STEEL, .82); body(prof[:5]+[(r-.6, -12.8)], COPPER, .5); body([(r-.6, 12.6), (r+2.6, 13.2), (r+2.6, 14), (r+4, 14.2), (r+4, 16.5), (0, 16.5)], COPPER, .5)
        for j in range(8): t = j*math.pi/4; [lathe(c+(e, math.cos(t)*13, math.sin(t)*13), [(0, 0), (1.5, 0), (1.5, 1.2), (0, 1.2)], STEEL, 8, (e, 0, 0), .8) for e in (-16.5, 16.5)]
        for x in (-7.6, 0, 7.6): lathe(c+(x, 0, 0), [(r+.2, -.9), (r+1.5, -.8), (r+1.5, .8), (r+.2, .9)], COPPER, 44, (1, 0, 0), .75)
        out_ = c+(s*18, 0, 0); [boxes(out_+(s*2, 0, -9), np.eye(3), (2.2, 9, 14), PLATE, .7, .5)]; lathe(out_, [(6.5, 0), (6.5, 5), (4.6, 6), (4.6, 9), (0, 10)], COPPER, 20, (s, 0, 0), .7)
        a = P(MID+s*24, y, z+61); lathe(a, [(0, -17), (4, -16.4), (7, -14.4), (8.2, -12), (8.2, 12), (7, 14.4), (4, 16.4), (0, 17)], STEEL, 28, (1, 0, 0), .7); [lathe(a+(x, 0, 0), [(8.2, -1.1), (9.4, -1), (9.4, 1), (8.2, 1.1)], COPPER, 28, (1, 0, 0), .8) for x in (-11, -3.5, 4, 11)]; [boxes(P(MID+s*24+x, y, z+53), np.eye(3), (1.8, 7, 4), PLATE, .4, .5) for x in (-8, 8)]
        tube([P(MID+s*41, y, z+61), P(MID+s*45.5, y, z+61), P(MID+s*45.5, y+4, z+48), P(MID+s*45.5, y+4, z+8)], 2.1, COPPER, 10, 10); tube([P(MID+s*36, y+9, z+62), P(MID+s*36, y+19, z+58), P(MID+s*36, y+22.5, z+44), P(MID+s*36, y+22.5, z+10)], 1.4, COPPER, 8, 9); valve(P(MID+s*45.5, y+6.5, z+30))
    boxes(P(MID, y, z+27), np.eye(3), (4.6, 20, 22), PLATE, .7, .35); boxes(P(MID, y+4, z+54), np.eye(3), (6, 14, 6), PLATE, .7, .45); boxes(P(MID, y+4, z+61), np.eye(3), (7.2, 15, 1.4), STEEL, .4, .6); f = Side((MID-4.6, y+20, z+8), (MID+4.6, y+20, z+8), (MID-4.6, y+20, z+48)); [f.box(1, 8.2, v, v+1.3, 0, 1.6, COPPER, .2, .7) for v in (4, 15, 26, 37)]; [tube([f.p(u, 0, 1.6), f.p(u, 40, 1.6)], .9, COPPER, 8, 99) for u in (2.4, 6.8)]
    for s in (-1, 1): beam(P(MID+s*5, y+2, z+62), P(MID+s*5, y+2, z+72), 1.1, 1.1, STEEL); boxes(P(MID+s*48, y-8, z+9), np.eye(3), (4, 6, 9), SHEET, .6, .5)
    beam(P(MID-6, y+2, z+71), P(MID+6, y+2, z+71), 1, 1, STEEL)
def gates_beside():                                                                                                    # at the far end of the two side walks a bridge runs across, open to the west: the evening sun falls in under it
    for w in (1, 0):
        m = (lambda x: x) if w else MX; q = sorted((m(133), m(196))); G.name('bridges'); floor(q[0], 128, q[1], 176, B-2, edges='s'+('w' if w else 'e')); boxes(P((q[0]+q[1])/2, 173, B-13), np.eye(3), (31, 2.2, 3.6), PLATE, .5, .5)
        for x, y in ((138, 172), (138, 134), (191, 172)): boxes(P(m(x), y, B/2-5), np.eye(3), (3.2, 3.2, B/2-4), PLATE, .5, .5); boxes(P(m(x), y, 1.2), np.eye(3), (4.6, 4.6, 1.3), PLATE, .4, .6)
        beam(P(m(140), 172, 24), P(m(152), 172, 35), 2.6, 2.6, PLATE); beam(P(m(189), 172, 24), P(m(177), 172, 35), 2.6, 2.6, PLATE); f = Side((q[0], 130, 0), (q[1], 130, 0), (q[0], 130, B)); plates(f, 0, f.len, 0, f.high-7, rust=.25); dress(f, 3, f.len-3, 1, f.high-9, 7, (), None, .3); G.name('railings'); railing([(m(137), 131), (m(137), 172.5), (m(196), 172.5)], z=B-2); lights.append((P(m(165), 160, 30), 6e3)); G.name('lamps'); hang(P(m(165), 160, 31), 0., 3.); lamps.pop()
def clutter():                                                                                                         # what stands about on the lower floor, where nobody goes
    G.name('stores'); z = C
    for x, y in ((118, 392), (128, 385), (121, 404), (474, 392), (466, 384), (205, 428), (214, 431), (352, 429)): lathe(P(x, y, z), [(0, 0), (5, 0), (5.2, .8), (5, 1.6), (5, 6.4), (5.3, 7), (5, 7.6), (5, 13), (5.2, 13.6), (4.6, 14), (4.4, 13.2), (0, 13.2)], RUST if R.random() < .5 else SHEET, 18, tone=R.uniform(.3, .7))
    for x, y, w, d, h, t in ((146, 392, 9, 7, 8, .1), (143, 393, 5, 4, 14, .3), (236, 428, 10, 5, 6, 0), (262, 427, 7, 5, 9, .1), (330, 428, 8, 5, 7, -.1), (446, 392, 9, 7, 9, 0), (400, 428, 12, 5, 6, 0)): boxes(P(x, y, z+h/1.), flat_ax(t), (w, d, h), SHEET if R.random() < .5 else PLATE, .6, R.uniform(.3, .7)); boxes(P(x, y, z+h*2+.4), flat_ax(t), (w+.5, d+.5, .6), PLATE, .2, .8)
    tube([P(170, 422, z), P(170, 422, z+20), P(250, 422, z+20), P(250, 422, z)], 2.4, COPPER, 10, 16); tube([P(300, 423, z), P(300, 423, z+14), P(420, 423, z+14), P(420, 423, z)], 1.7, STEEL, 9, 14); [globe(x, 436.5, C, 18, 6e3) for x in (180, 412)]

# ---- the city
CHIMNEYS = []
def blocks(c, half, kind, tone, turn=None):                                                                            # plain boxes without their undersides: far away nobody sees more
    c, half = np.atleast_2d(np.asarray(c, float)), np.atleast_2d(np.asarray(half, float)); n = len(c); half = np.broadcast_to(half, (n, 3)); s = np.array([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], float); v = c[:, None]+s[None]*half[:, None]
    q = np.array([(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7), (4, 5, 6), (4, 6, 7)]); t = np.broadcast_to(np.asarray(tone, float), n); G.add(v[:, q].reshape(-1, 3, 3), np.repeat(np.broadcast_to(kind, n), len(q)).astype(np.uint8), np.column_stack([np.repeat(t, len(q)), np.zeros(n*len(q)), np.repeat(R.random(n), len(q))]))
def lit(x, y, z, w, h, b=.12):                                                                                         # windows that look south
    n = len(x); a = np.column_stack([np.asarray(x)-OX, OY-np.asarray(y), z]); o = np.array([(-w, 0, 0), (w, 0, 0), (w, 0, h), (-w, 0, h)]); v = a[:, None]+o[None]; G.add(v[:, [[0, 1, 2], [0, 2, 3]]].reshape(-1, 3, 3), GLASS, np.column_stack([np.repeat(R.uniform(b*.4, b*1.6, n), 2), np.full(2*n, .3), np.full(2*n, .1)]))
def works(x, y, w, d, h, near):                                                                                        # one of the thousand factories: a block, a smaller one on top, pilasters, ducts, tanks, masts
    z0 = LOW-4; top = LOW+h; cx, cy = x-OX, OY-y; bits = [((cx, cy, (z0+top)/2), (w/2, d/2, (top-z0)/2), .45)]; roof = [(cx, cy, w, d, top)]
    if R.random() < .75: w2, d2, h2 = w*R.uniform(.4, .8), d*R.uniform(.5, .9), h*R.uniform(.12, .5); ex = R.uniform(-1, 1)*(w-w2)/2; bits.append(((cx+ex, cy, top+h2/2), (w2/2, d2/2, h2/2), R.uniform(.2, .7))); roof.append((cx+ex, cy, w2, d2, top+h2))
    if R.random() < .5: a = R.uniform(5, 12); hh = h*R.uniform(.3, .9); bits.append(((cx+R.uniform(-.4, .4)*w, cy+R.uniform(-.2, .2)*d, top+hh/2), (a, a, hh/2), .3))
    step = R.choice((9, 12, 16)) if near else R.choice((16, 22)); xs = np.arange(cx-w/2+step/2, cx+w/2, step); pr = R.uniform(1.2, 4)
    for q in xs:
        if R.random() < .7: hh = h*R.uniform(.45, 1.02); bits.append(((q, cy-d/2-pr/2, z0+hh/2), (step*R.uniform(.12, .34), pr/2, hh/2), R.uniform(.1, .9)))
    for v in np.arange(LOW+18, top, R.choice((22, 30, 44))):
        if R.random() < .7: bits.append(((cx, cy, v), (w/2+1.6, d/2+1.6, R.uniform(.8, 2.6)), R.uniform(.2, .9)))
    for a, b, wa, da, t in roof:
        for _ in range(R.integers(3, 9 if near else 6)): s = R.uniform(2.5, min(wa, da)*.2+2.6); hh = R.uniform(3, 16); bits.append(((a+R.uniform(-.45, .45)*wa, b+R.uniform(-.45, .45)*da, t+hh/2), (s, s*R.uniform(.5, 1.2), hh/2), R.random()))
        for _ in range(R.integers(0, 4)): hh = R.uniform(14, 46); bits.append(((a+R.uniform(-.45, .45)*wa, b+R.uniform(-.3, .3)*da, t+hh/2), (.6, .6, hh/2), .3))
        if R.random() < .35: r = R.uniform(6, 13); hh = R.uniform(8, 22); lathe((a+R.uniform(-.25, .25)*wa, b, t), [(r, 0), (r, hh), (r*.7, hh+r*.35), (0, hh+r*.5)], RUST if R.random() < .5 else COBBLE, 14 if near else 9, tone=R.uniform(.3, .7))
    c, s, t = zip(*bits); k = R.random(len(bits)); blocks(c, s, np.where(k < .22, RUST, np.where(k < .32, COBBLE, STONE)), t)
    n = R.integers(3, 16) if R.random() < .75 else 0
    if n: rows_ = np.arange(LOW+16, top-6, 13.); cols = np.arange(x-w/2+5, x+w/2-4, 8.); lit(R.choice(cols, n), np.full(n, y+d/2+pr+.6), R.choice(rows_, n), R.uniform(1.1, 2.0), R.uniform(2, 3.6), .05)
def chimney_(x, y, r, h, smoke=0.):
    z = LOW; q = [(r*1.25, 0), (r*1.2, h*.05), (r, h*.4), (r*.86, h*.97), (r*1.05, h*.972), (r*1.05, h), (r*.6, h), (r*.6, h-6)]; lathe(P(x, y, z), q, STONE if R.random() < .6 else RUST, 16, tone=R.uniform(.3, .8)); [lathe(P(x, y, z+h*k), [(r*1., 0), (r*1.12, .3), (r*1.12, 2.4), (r*1., 2.7)], COBBLE, 16, tone=.6) for k in (.45, .6, .75, .88)]; smoke and CHIMNEYS.append((x, y, z+h, smoke))
def city():
    reseed(178); G.name('streets'); x, y = np.meshgrid(np.arange(-2700, 3300, 60.), np.arange(-2700, 1300, 60.)); sheet(np.stack([x-OX, OY-y, np.full(x.shape, LOW-1.)], 2)[::-1], SOOT, None, .5); G.name('city'); n = 0; y = 1050.
    while y > -2500:
        far = 1000-y; d = R.uniform(46, 78)*(1+max(far-900, 0)/3000); half = 330+.46*max(far, 0); x = MID-half-R.uniform(0, 80)
        while x < MID+half:
            w = R.uniform(48, 125)*(1+max(far-900, 0)/3600); cx = x+w/2; x += w+R.choice((9, 14, 30), p=(.5, .35, .15))
            if west(LOW)-46 < cx+w/2 and cx-w/2 < MX(west(LOW))+46 and back(LOW)-60 < y+d/2 and y-d/2 < front(LOW)+50: continue
            beside = max(abs(cx-MID)-340, 0); room_ = 70+.10*beside+.17*max(back(LOW)-y, 0); h = room_*R.uniform(.55, 1.15) if far < 2100 else R.uniform(330, 500)*(1.18 if R.random() < .16 else 1); h = min(h, 560); works(cx, y+R.uniform(-9, 9), w, d*R.uniform(.7, 1), h, far < 1700); n += 1
        y -= d+R.choice((12, 20, 34), p=(.5, .3, .2))
    print('factories', n); G.name('chimneys')
    for x, y, r, h, s in ((-160, 40, 9, 235, 15), (-250, -330, 12, 330, 21), (-40, -520, 10, 340, 0), (-430, -760, 14, 420, 26), (60, -900, 13, 440, 24), (470, -640, 12, 400, 22), (690, -120, 10, 280, 17), (830, -820, 15, 470, 28), (-640, -1300, 17, 520, 34), (-210, -1500, 18, 560, 36), (330, -1450, 17, 545, 34), (960, -1500, 18, 560, 36), (-950, -1900, 20, 600, 42), (640, -2050, 20, 610, 42), (210, -2150, 19, 600, 40)): chimney_(x, y, r, h, s)
    G.name('pipe bridges')
    for x0, x1, y, z, r in ((-420, -140, -170, -330, 6), (-700, -60, -430, -290, 8), (80, 900, -480, -280, 8), (-900, 200, -1010, -230, 11), (240, 1300, -1080, -215, 11), (660, 900, 160, -345, 6)):
        lathe(P(x0, y, z), [(r, 0), (r, x1-x0)], RUST, 14, (1, 0, 0), .5); [lathe(P(x, y, z), [(r, -1.5), (r*1.25, -1.3), (r*1.25, 1.3), (r, 1.5)], COBBLE, 14, (1, 0, 0), .7) for x in np.arange(x0+20, x1, 60)]; q = np.arange(x0+30, x1, 95.); blocks(np.column_stack([q-OX, np.full(len(q), OY-y), np.full(len(q), (LOW+z)/2)]), (3, 5, (z-LOW)/2), COBBLE, .4)
    G.name('furnaces')                                                                                                 # some of the furnaces stand open
    for x, y, z, w, h in ((-205, -88, -352, 9, 11), (-330, -395, -318, 14, 17), (-540, -905, -250, 24, 26), (560, -430, -322, 13, 16), (120, -700, -262, 18, 20), (-120, -1240, -180, 26, 28), (770, -1180, -190, 26, 28)):
        o = P(x, y, z); blocks([o+(0, 16, -6)], (w*1.6, 15, h*1.5), COBBLE, .5); v = np.array([o+(-w, .4, -h), o+(w, .4, -h), o+(w, .4, h*.7), o+(-w, .4, h*.7)]); G.add(v[[[0, 1, 2], [0, 2, 3]]], GLASS, (1., .04, 1.)); q = np.linspace(-w, w, 6); blocks(np.column_stack([o[0]+q, np.full(6, o[1]-1), np.full(6, z-h*.15)]), (w*.05, 1, h*.9), SOOT, .5)

if part_ == 'tower': reseed(26); trunk(); reseed(27); main_floor(); upper_floor(); reseed(28); G.name('portals'); [small_door(x, 326, 0, p) for x, p in ((216, (3, 4)), (376, (5, 6)))]; way_down(); reseed(29); crown(); winch(); reseed(30); gates_beside(); clutter()
else: city()
t, k, s, o = G.all(); np.savez(f'{out}/part_{part_}.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array([(*p, w) for p, w in lights]).reshape(-1, 4), red=np.array([(*p, w) for p, w in red]).reshape(-1, 4), smoke=np.array(CHIMNEYS, float).reshape(-1, 4)); print('PART', part_, len(t), 'triangles', len(lights), '+', len(red), 'lamps', {n: int((o == i).sum()) for i, n in enumerate(G.names)})
