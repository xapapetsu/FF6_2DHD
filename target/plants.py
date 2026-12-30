"""What grows in damp caves, for the battlefields: moss, ferns, grass, ivy, toadstools, and a torch stuck in the ground.  Sizes are real, 15 units are one metre."""
from mine_kit import *
__all__ = 'MOSSY OVERGROWN LEAF CUSHION GREEN SOFT coat cushion fern grass ivy dangle toadstool torch'.split()                 # and not the kit's own camera
MOSSY, OVERGROWN, LEAF, CUSHION, LINEN = 17, 18, 19, 20, 14                                                           # floor stones and rock with moss on them, leaves, soft moss
class Bed:                                                                                                          # many small things, put into the store at once
    def __init__(s): s.t, s.s = [], []
    def add(s, t, tone): t = np.asarray(t, float).reshape(-1, 3, 3); s.t.append(np.concatenate([t, t[:, ::-1]])); s.s.append(np.tile(np.column_stack([np.broadcast_to(tone, len(t)), np.zeros(len(t)), R.random(len(t))]), (2, 1)))     # a leaf has two sides
    def done(s, kind=LEAF): s.t and G.add(np.concatenate(s.t), kind, np.concatenate(s.s)); s.t, s.s = [], []
GREEN, SOFT = Bed(), Bed()
def frame(n): z = unit(n); x = unit(np.cross(z, (.31, .9, .27))); return x, np.cross(z, x), z

def coat(t, s, amount):                                                                                             # how much moss lies on each side of a stone: more on what looks up, none underneath
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); up = n[:, 2]/np.maximum(np.linalg.norm(n, axis=1), 1e-9); s = s.copy(); worn = s[:, 1] > .5; s[:, 1] = np.clip(amount*(.35+.65*smooth((np.abs(up)-.05)/.7)), 0, .98)*.49+.5*worn; return s

def _dome():
    a, r = np.arange(12)*2*math.pi/12, (1., .93, .74, .42, .001); e = 1+.30*(R.random(12)-.5); wob = R.uniform(-.06, .06, (5, 12)); q = np.stack([np.column_stack([np.cos(a)*k*e, np.sin(a)*k*e, np.full(12, .52*math.sqrt(max(1-k*k, 0))-.10*(k > .99))+wob[i]*(k > .1)]) for i, k in enumerate(r)]); q = np.concatenate([q, q[:, :1]], 1)
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; return np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)])
DOMES = [_dome() for _ in range(14)]
def cushion(p, n, r):                                                                                               # a soft lump of moss that sits on the stone and follows it
    x, y, z = frame(n); a = R.uniform(0, 6.3); u, v = x*math.cos(a)+y*math.sin(a), y*math.cos(a)-x*math.sin(a); t = DOMES[R.integers(0, 14)]*(r*R.uniform(.8, 1.35), r*R.uniform(.7, 1.), r); t = t[..., :1]*u+t[..., 1:2]*v+t[..., 2:]*z+np.asarray(p, float); SOFT.t.append(t); SOFT.s.append(np.column_stack([np.full(len(t), R.random()), np.zeros(len(t)), np.full(len(t), R.random())]))

def fern(p, size, n=9, lean=(0, 0)):                                                                                 # fronds that rise, bow outward and hang at the tips, with leaflets on both sides
    p = np.asarray(p, float); a0 = R.uniform(0, 6.3)
    for i in range(n):
        a = a0+i*2.39996+R.uniform(-.25, .25); out_ = np.array((math.cos(a)+lean[0], math.sin(a)+lean[1], 0)); L = size*R.uniform(.70, 1.10); e = R.uniform(1.05, 1.40); bow = R.uniform(1.5, 2.3); m = 13; q, w, g = p.copy(), unit(out_), R.uniform(.25, .75); pts = [q]
        for k in range(m): f = e-bow*(k/m)**1.35; q = q+(w*math.cos(f)+np.array((0, 0, math.sin(f))))*L/m; pts.append(q)
        pts = np.array(pts); side = np.array((-w[1], w[0], 0))
        for k in range(1, m+1):
            u = k/m; d = unit(pts[k]-pts[k-1]); long = L*.30*math.sin(math.pi*min(1, u*.86+.13))**.75+.25; wide = L/m*.62; up = np.cross(side, d)
            for sd in (-1, 1): tip = pts[k]+(side*sd*.86+d*.50-up*.0+np.array((0, 0, -.16)))*long; mid = (pts[k]*.55+tip*.45); GREEN.add([(pts[k]-d*wide*.35, mid+d*wide*.62, tip), (pts[k]-d*wide*.35, tip, mid-d*wide*.62)], min(1, g+.18+.30*u+R.uniform(-.08, .08)))
        for k in range(m): d = side*.11*(1.3-k/m)*size/9; GREEN.add([(pts[k]-d, pts[k]+d, pts[k+1]+d), (pts[k]-d, pts[k+1]+d, pts[k+1]-d)], .12)
def grass(p, h, n=9, spread=1.6):                                                                                     # a tuft of thin blades
    for i in range(n):
        a = R.uniform(0, 6.3); w = np.array((math.cos(a), math.sin(a), 0)); q = np.asarray(p, float)+w*abs(R.normal(0, spread))*.5; L = h*R.uniform(.55, 1.15); b = R.uniform(.15, .75); s = np.array((-w[1], w[0], 0))*R.uniform(.16, .26); a1, a2 = q+(w*b*.28+np.array((0, 0, .55)))*L, q+(w*b+np.array((0, 0, .95-.3*b)))*L; g = R.uniform(.35, .9)
        GREEN.add([(q-s, q+s, a1+s*.8), (q-s, a1+s*.8, a1-s*.8)], g*.6); GREEN.add([(a1-s*.8, a1+s*.8, a2)], g)
def leaf(p, d, n, r, tone): s = unit(np.cross(d, n)); GREEN.add([(p, p+d*r*.55+s*r*.55, p+d*r*1.25), (p, p+d*r*1.25, p+d*r*.55-s*r*.55)], tone)
def ivy(way, r=1.5):                                                                                                  # leaves along a line of (place, direction away from the rock)
    for i, (p, n) in enumerate(way):
        for _ in range(2): a = R.uniform(-1.3, 1.3); x, y, z = frame(n); d = unit(np.array((0, 0, -1.))+unit(np.cross(n, (0, 0, 1)))*math.sin(a)*1.2+unit(n)*R.uniform(.2, .7)); leaf(np.asarray(p)+unit(n)*R.uniform(.2, .9)+R.normal(0, .5, 3), d, n, r*R.uniform(.65, 1.2)*(1-.35*i/len(way)), R.uniform(.15, .8))
def dangle(p, long):                                                                                                  # a strand that hangs down free
    q = np.asarray(p, float); way = []
    for k in range(int(long/1.7)): q = q+(R.normal(0, .16), R.normal(0, .16), -1.7); way.append((q.copy(), (R.normal(), -1, .1)))
    ivy(way, 1.25); [beam(a[0], b[0], .22, .22, tone=.2) for a, b in zip(way[::3], way[3::3])]
def toadstool(p, h):
    p = np.asarray(p, float); a = R.uniform(0, 6.3); ax = unit((math.cos(a)*.18, math.sin(a)*.18, 1)); r = h*R.uniform(.42, .60); lathe(p-ax*.3, [(h*.15, 0), (h*.10, h*.5), (h*.12, h*.85)], LINEN, 9, ax, .35); lathe(p-ax*.3, [(h*.1, h*.80), (r, h*.76), (r*.96, h*.88), (r*.66, h*1.06), (r*.25, h*1.15), (0, h*1.16)], PLASTER, 14, ax, R.uniform(.15, .55))

def glow(bright): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), bright), np.full(len(G.s[-1]), .05), np.full(len(G.s[-1]), 1.)])
def torch(foot, top, power, s=1.):                                                                                    # a stake with a wrapped, burning head
    f, t = np.asarray(foot, float), np.asarray(top, float); d = unit(t-f); beam(f-d*2, t, 1.5*s, 1.5*s, tone=.35); lathe(t-d*3.2*s, [(0, 0), (1.35*s, .1), (1.7*s, 1.4*s), (1.55*s, 3.4*s), (0, 4.*s)], PLASTER, 12, d, .02); [lathe(t-d*(3.2-k)*s, [(1.75*s, 0), (1.95*s, .15), (1.95*s, .5), (1.75*s, .65)], IRON, 12, d, .4) for k in (.9, 2.4)]
    G.name('fire')
    for u, v, l, r in ((0, .2, 9.4, 1.75), (-1.1, -.4, 6.6, 1.25), (1.1, -.2, 7.4, 1.3), (.5, .9, 5.8, 1.15), (-.6, .9, 5., 1.1), (.1, -1.2, 5.4, 1.15)): lathe(t+np.array((u, v, -.4))*s, [(.1, 0), (r*s*.8, l*s*.12), (r*s, l*s*.28), (r*s*.72, l*s*.52), (r*s*.34, l*s*.78), (.04, l*s)], GLASS, 9, squash=.85); glow(1.)
    lamps.append((t+np.array((0, -.5, 5.*s)), -power))
