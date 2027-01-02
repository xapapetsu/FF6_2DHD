"""The frames of old timber at every cave mouth of Mount Kolts, outside (kolts_parts.py) and inside (koltscave_parts.py), and the rock they are let into.  x, y: the middle of the opening and where its front stands, z its floor, w half its clear width, h its height."""
from town_kit import *
from mine_kit import I3, flat_ax
from mathutils.geometry import convex_hull_2d
FAMILIES = [(t, [stone(t, False) for i in range(16)]) for t in (1.15, 1.9, 2.9)]
def frame(x, y, z, w, h, at_, group='mouths'):                                                                         # at_: how far in the frames stand, the first one at the front
    G.name(group); tone = lambda: R.uniform(.10, .55)                                                       # the frame: round logs, grey from the weather, let into the rock on both sides and wedged
    for v in at_:
        d = R.uniform(-.8, .8, 4); k = 1. if v > -10 else .93
        for s, e in ((-1, d[0]), (1, d[1])):
            b, t = P(x+s*(w-1.1)*k, y+v, z-3), P(x+s*(w-2.)*k+e, y+v-.4, z+h*.80); log(b, t, 1.75, tone()); [boxes(P(x+s*(w-1.1)*k+a_, y+v+1.9, z+.2), flat_ax(R.uniform(-.5, .5)), (1.4, 1., 1.2), STONE, .4, .4) for a_ in (-1.7, 1.5)]
            [coil(b+(t-b)*q, unit(t-b), 1.95, 4) for q in (.93,)]
        a, b = P(x-(w+2.6)*k, y+v-.2, z+h*.80+1.4+d[2]), P(x+(w+2.6)*k, y+v-.2, z+h*.80+1.4+d[3]); log(a, b, 2., tone()); log(P(x-(w-2.2)*k, y+v+.5, z+h*.52), P(x-w*.42, y+v+.5, z+h*.80-.4), 1.05, tone()); log(P(x+(w-2.2)*k, y+v+.5, z+h*.52), P(x+w*.42, y+v+.5, z+h*.80-.4), 1.05, tone())
        for s in (-1, 1): boxes(P(x+s*(w-1.5)*k, y+v-.2, z+h*.80+4.0), flat_ax(.1), (2.4, 1.5, .9), WOOD, .25, .35)              # wedges between the log and the rock
def snug(x, y, z, w, h, lid, off_, chests_=(), group='mouths', keep=0):                                                                                          # the rock the frame is let into: blocks that touch its posts on both sides and lie on its beam, so that nothing is left open around the timber
    G.name(group); beam_ = h*.80+3.2; p = Pile()
    for s in (-1, 1) if keep else ():                                                                                  # in a cave one may come close to it: broken stone instead of a slab
        z0 = -4.
        while z0 < min(beam_+4, lid-9):
            tall = min(R.uniform(10, 15), (lid-z0)*1.1); c = Pile(); t, k, s_ = FAMILIES[0][1][R.integers(0, 16)]; c.put((t*(1, .8, tall/5.6/FAMILIES[0][0]), k, s_), P(x, y-9.6, z+z0), 5.6, .06); q = c.t[0]; q[..., 0] += s*(w-2.3-((q[..., 0]-(x-OX))*s).min()); p.t.append(q); p.k.append(c.k[0]); p.s.append(c.s[0]); z0 += tall*.82
    for s in () if keep else (-1, 1): boxes(P(x+s*(w+4.6), y-8.5, z+h*.4), flat_ax(s*.12), (5.4, 2.6, h*.44), STONE, 1.4, .5)                  # and right behind the posts the mountain itself
    def lay(u, v, z0, r, tall, side):                                                                                 # side: -1, 1 = left and right of the opening, 0 = over it.  Every block is pushed up against the timber, however it is shaped
        if side and any(abs(x+side*(w+9)-a) < 19 and abs(y-4-b) < 14 for a, b in chests_): r = 5.; v -= 3.8                 # the sun has to reach the chest that stands beside it
        elif not side and z0 < beam_-4 and off_(x+u, y+v-4) < r+3: return                                               # somebody can stand there
        if side and keep and off_(x+u, y+v) < r+keep:                                                                  # somebody can stand right beside it: a slim stone, or none
            s_ = side*(abs(u)-r); r = max([q for q in np.arange(2.4, r, .4) if off_(x+s_+side*q, y+v) >= q+keep], default=0); u = s_+side*r
            if not r: return
        fam = min(range(3), key=lambda i: abs(FAMILIES[i][0]-tall/r)); best = None
        for _ in range(14):                                                                                           # of a dozen blocks the one that closes its edge best, as we see it
            t, k, s = FAMILIES[fam][1][R.integers(0, 16)]; c = Pile(); c.put((t*(1, 1, tall/r/FAMILIES[fam][0]), k, s), P(x+u, y+v, z+z0), r, .05); q = c.t[0]; q[..., 1] += (OY-y-v)-q[..., 1].min()
            if side: e = (q[..., 0]-(x-OX))*side; zz = (q[..., 2]-z)/(h*.8); q[..., 0] += side*((w+.2-1.3*np.clip(zz, 0, 1))-e).max()
            else: q[..., 2] += z+z0-q[..., 2].min()
            a = np.unique(np.round(np.column_stack([q[..., 0].ravel(), q[..., 2].ravel()*.743+q[..., 1].ravel()*.669]), 3), axis=0); hull = a[convex_hull_2d(a.tolist())]; g = np.array([(x-OX+side*(w+d-1.3*max(i, 0)/(h*.8)), z+i) for d in (.9, 1.8, 3.2) for i in np.linspace(z0+1, z0+tall-1, 8)] if side else [(x-OX+u+i, z+z0+d) for d in (.5, 1.4, 2.6) for i in np.linspace(-r*.85, r*.85, 8)])
            g = np.column_stack([g[:, 0], g[:, 1]*.743+(OY-y+3.5)*.669]); n = np.roll(hull, -1, 0)-hull; side_ = n[:, 0]*(g[:, None, 1]-hull[:, 1])-n[:, 1]*(g[:, None, 0]-hull[:, 0]); good = max((side_ >= 0).all(1).sum(), (side_ <= 0).all(1).sum())
            if best is None or good > best[0]: best = (good, q, c.k[0], c.s[0])
        p.t.append(best[1]); p.k.append(best[2]); p.s.append(best[3])
    for s in (-1, 1):
        for back, v in ((0, 1.2), (9, -4), (19, -6)) if lid > 60 else ((0, 1.2),):                                                                   # courses beside the posts; the further out, the further back
            z0 = -3.
            while z0 < min(beam_+2, lid-7): tall = R.uniform(10, 19); tall = lid-2-z0 if z0+tall > lid-6 else beam_+6-z0 if beam_+2-z0-tall < 7 else tall; r = R.uniform(7., 9.); lay(s*(w+r+back), v+R.uniform(-1.2, 1.2)-z0*.05, z0, r, tall+1.5, s if not back else 0); z0 += tall
    top = min(lid, 99); far_ = [next((u for u in np.arange(w+6, w+17, 1.) if keep and min(off_(x+s*u, y-d) for d in range(0, 62, 6)) < keep-.5), w+17) for s in (-1, 1)]      # above the beam: no further out than where somebody can walk behind it
    for row, (lift, v, lo, hi) in enumerate(((0, .4, 12, 17), (11.5, -4.5, 12, 19), (1., -9.5, 11, 14), (23, -10, 13, 20))):
        if beam_+lift+hi > top+4: continue
        u = max(-w-15+row % 2*4., -far_[0]-.5)
        while u < min(w+15, far_[1]-3): r = R.uniform(6.4, 9.2); r = min(r, max((far_[1]+1-u)/2, 3.)) if keep else r; lay(u+r, v+R.uniform(-1., 1.), beam_+lift-.4+(R.uniform(0, 2.5) if row % 2 else 0), r, R.uniform(lo, hi), 0); u += r*1.4
    [G.add(a, b, c) for a, b, c in zip(p.t, p.k, p.s)]
def log(a, b, r, tone=.3, seg=9):                                                                                     # a trunk with its bark off, a little crooked and a little thicker at one end
    a, b = np.asarray(a, float), np.asarray(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; lathe(a, [(0, 0), (r*.86, 0), (r*1.02, .5), (r*1.05, l*.3), (r*.94, l*.62), (r*.97, l-.5), (r*.80, l), (0, l)], WOOD, seg, d, tone)
def coil(c, d, r, n, kind=PLASTER): lathe(c-d*n*.42, [v for i in range(n) for v in ((r+.05, i*.84), (r+.5, i*.84+.22), (r+.5, i*.84+.6), (r+.05, i*.84+.82))], kind, 12, d, .32)      # rope wound around a post
