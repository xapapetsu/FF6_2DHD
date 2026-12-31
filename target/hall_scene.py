"""The machine hall in the Emperor's palace where Kefka puts the slave crown on Terra (map 179, only in her memory).  blender -b --factory-startup --python hall_scene.py -- <work folder>      See hall_build.sh
The original shows a room of five tiles and nothing around it.  Here that room is a platform that hangs in a deep hall: behind it the great machine with its two lamps, on both sides boilers that stand far below, and dark walls with narrow walks.
x and y are pixels of the original map, so both of them walk where the game wants them to; z is up, the podium lies one metre higher than the floor.  Left and right are mirrored around x = 1800."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from iron_kit import *
MID, TOP, LOW = 1800, 16, -190; MX = lambda x: 2*MID-x; I3 = np.eye(3); both = (lambda x: x, MX)
def shine(bright, kind='milk'): G.s[-1] = np.column_stack([np.full(len(G.s[-1]), v) for v in {'milk': (bright, .95, .45), 'red': (bright, 1., 1.), 'bed': (bright, .04, 1.)}[kind]])      # what was built last glows: milky glass, a red signal, or the bed of a fire
def wall(x0, y0, x1, y1, z0, z1): return Side((x0, y0, z0), (x1, y1, z0), (x0, y0, z1))
def bowl(p, r, h, d, kind=STEEL, tone=.6): lathe(p, [(0, 0), (r, 0), (r*1.06, h*.3), (r*1.06, h*.7), (r, h), (0, h)], kind, 24, d, tone)
def signal(p, r=.9): lathe(p, [(r*1.5, 0), (r*1.5, .5), (0, .5)], PLATE, 8, (0, -1, 0)); lathe(np.asarray(p)+(0, -.5, 0), [(r, 0), (r*.8, r*.7), (0, r)], GLASS, 8, (0, -1, 0)); shine(R.random(), 'red')
def gauge(f, u, v, r=2.6): lathe(f.p(u, v, .5), [(r*1.2, 0), (r*1.2, 1.4), (r, 1.7), (r, 1.1), (0, 1.1)], COPPER, 18, f.n, .6); lathe(f.p(u, v, 1.7), [(r*.95, 0), (0, .05)], STEEL, 16, f.n, 1.); f.bar((u, v), (u+r*.6, v+r*.45), .35, 1.75, 2.0, SOOT)
def lattice(x0, y0, x1, y1, z, glow=0.):                                                                              # a floor one can look through; in the shaft below it something may burn
    xs, ys = np.arange(x0+1.6, x1, 2.6), np.arange(y0+1.6, y1, 5.2); boxes(np.column_stack([xs-OX, np.full(len(xs), OY-(y0+y1)/2), np.full(len(xs), z-.5)]), I3, (.42, (y1-y0)/2, .7), STEEL, .08, .5); boxes(np.column_stack([np.full(len(ys), (x0+x1)/2-OX), OY-ys, np.full(len(ys), z-.6)]), I3, ((x1-x0)/2, .42, .6), PLATE, .08, .6)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y1), (x0, y1)), ((x1, y0), (x1, y1)), ((x0, y1), (x0, y0))): f = Face(P(*a, z), P(*b, z)); f.box(-.4, f.len+.4, -1.3, .35, -.5, .9, STEEL, .15, .6); f.box(0, f.len, -16, -1, -.3, .3, PLATE, .1, .4)
    if glow: q = np.array([[P(x0, y0, z-15), P(x1, y0, z-15), P(x1, y1, z-15)], [P(x0, y0, z-15), P(x1, y1, z-15), P(x0, y1, z-15)]])[:, ::-1]; G.add(q, GLASS, (glow, .04, 1.)); lights.append((P((x0+x1)/2, (y0+y1)/2, z-6), -glow*2.4e4))

# ---- the great machine behind the podium
def machine():
    G.name('machine'); f = wall(MID-25, 774, MID+25, 774, LOW, 230); door = (16, 34, TOP-LOW, TOP-LOW+28); plates(f, 0, 50, TOP-LOW-2, f.high, [door], big=17, small=6, rust=.2); g0 = TOP-LOW
    dress(f, 1, 49, g0+62, f.high-2, 22, (), None, .22); lamp_z = g0+40
    for s in (-1, 1):                                                                                                 # the two big lamps, each in a dish of rings
        c = f.p(25+s*15.5, lamp_z, 0); [lathe(c, q, k, 32, f.n, t) for q, k, t in (([(11, 0), (11.6, 1), (11.6, 3.4), (10.6, 4), (9.4, 3.2), (8.2, 1.6), (0, 1.4)], COPPER, .55), ([(8.8, 2), (9.2, 4.4), (8, 5), (7.4, 4.2)], STEEL, .7))]; lathe(c+f.n*1.6, [(7.2, 0), (7, 1.6), (5.4, 3.4), (3, 4.4), (0, 4.8)], GLASS, 28, f.n); shine(.16); lights.append((c+f.n*17+np.array((0, 0, -1)), 2.7e4))
        for j in range(12): t = j*math.pi/6; q = c+np.array((math.cos(t)*10.9, 0, math.sin(t)*10.9)); lathe(q+f.n*3.2, [(.8, 0), (.8, 1), (0, 1.2)], STEEL, 6, f.n, .8)
        for a, b, r in ((4.2, 1, 1.5), (7.6, 5, 1.1)): u = 25+s*15.5+s*0; tube([f.p(u-s*a, lamp_z-12, 2), f.p(u-s*a, g0+20-b, 2), f.p(u-s*(a-3), g0+16-b, 2), f.p(u-s*(a-3), g0+1, 2)], r, COPPER, 9, 8)
        f.box(25+s*20-1.6, 25+s*20+1.6, g0, lamp_z-13, .4, 4, SHEET, .4, .5); gauge(f, 25+s*20.4, g0+21, 2.2)
    f.box(14.2, 35.8, g0+27.6, g0+33, -2, 6.5, PLATE, .6, .6); f.box(15.4, 34.6, g0+26.6, g0+28.2, -2, 7.6, STEEL, .4, .8); [f.box(a, b, g0, g0+27, -9, 4.6, PLATE, .5, .55) for a, b in ((13.6, 16.6), (33.4, 36.4))]; studs(np.stack([f.p(u, g0+v, 4.6) for u in (15.1, 34.9) for v in np.arange(2.5, 26, 3.7)]), f.ax, .6, .5)      # the door between them
    f.box(16, 34, g0, g0+27, -9, -8, SOOT, .1, .2); [f.box(a, b, g0, g0+26.8, -8, -5, GATE, .3, .55) for a, b in ((16.2, 24.9), (25.1, 33.8))]; [f.box(a, b, g0+v, g0+v+8, -5, -4.2, GATE, .3, .7) for a, b in ((17.2, 24), (26, 32.8)) for v in (2, 13)]; warning(f, 25, g0+34.4, 1.3e3)
    f.box(17, 33, lamp_z+1.5, lamp_z+20, .4, 5, SHEET, .6, .4); [f.box(18.2+k*2.45, 19.6+k*2.45, lamp_z+3, lamp_z+18.6, 4.6, 6, SOOT if k % 2 else COPPER, .3, .5) for k in range(6)]; vent(f, 25, lamp_z+24, 15, 14, .5)
    for w, m in enumerate(both):                                                                                      # the columns beside the podium come forward, and the machine goes on into the dark
        s = 1 if not w else -1; q = lambda a, b, y0, y1, z0, z1: wall(*((a, y0, b, y1) if not w else (m(b), y1, m(a), y0)), z0, z1)
        G.name('columns'); g = q(1758, 1775.5, 801, 801, LOW, 96); plates(g, 0, g.len, 120, g.high, big=13, small=5, rust=.24); dress(g, .5, g.len-.5, 192, g.high-3, 13, (), None, .1); boxes(P(m(1766.7), 789, 97), I3, (9.6, 13, 1.4), PLATE, .5, .5); h = wall(m(1775.5), 801 if not w else 774, m(1775.5), 774 if not w else 801, TOP, 96); plates(h, 0, h.len, 0, h.high, big=13, small=5, rust=.2); dress(h, 1, h.len-1, 2, h.high-2, 5, (), None, 0)
        beam(P(m(1775.6), 801.4, 0), P(m(1775.6), 801.4, 95), 2.2, 2.2, COPPER, (0, 1, 0), .85); beam(P(m(1757.6), 801.2, -60), P(m(1757.6), 801.2, 95), 2.4, 2.4, PLATE, (0, 1, 0), .7)
        [tube([P(m(x), 795, 98), P(m(x), 795, 98+h_), P(m(x), 776, 98+h_)], r, COPPER, 10, 10) for x, h_, r in ((1762, 16, 2.4), (1770, 24, 1.8))]
        G.name('flanks'); g = q(1700, 1758, 784, 784, LOW, 128); plates(g, 0, g.len, 20, g.high, big=24, small=8, rust=.3); dress(g, 1, g.len-1, 60, g.high-4, 34, (), None, .16); g = q(1640, 1700, 752, 752, LOW, 74); plates(g, 0, g.len, 20, g.high, big=30, small=9, rust=.34); dress(g, 1, g.len-1, 60, g.high-4, 26, (), None, .2)
        for x0, x1, y, z in ((1698, 1760, 768, 129), (1638, 1702, 736, 75), (1756, 1778, 762, 100)): boxes(P(m((x0+x1)/2), y-14, z), I3, ((x1-x0)/2, 32, 1.6), PLATE, .6, .45)
        e = wall(*((1700, 752, 1700, 784) if not w else (m(1700), 784, m(1700), 752)), 74, 128); plates(e, 0, e.len, 0, e.high, big=16, rust=.3); e = wall(*((1758, 784, 1758, 801) if not w else (m(1758), 801, m(1758), 784)), -60, 96); plates(e, 0, e.len, 0, e.high, big=13, rust=.3)
        [rib((m(x), y, LOW+20), (m(x), y, z), (0, -1, 0), 9, 6) for x, y, z in ((1701, 784, 126), (1730, 784, 126), (1641, 752, 72))]
        [tube([P(m(x), 760, z), P(m(x), 760, z+h_), P(m(x-26*k), 756, z+h_), P(m(x-26*k), 748, 40)], r, COPPER if k > 1 else SHEET, 12, 14) for x, z, h_, r, k in ((1742, 130, 18, 4.4, 1.7), (1722, 130, 11, 3, 1.6))]
        [gauge(wall(*((1700, 784, 1758, 784) if not w else (m(1758), 784, m(1700), 784)), 0, 128), (u if not w else 58-u), v, 3.2) for u, v in ((14, 58), (44, 30))]

# ---- where the two of them walk
def podium():
    G.name('podium'); floor(MID-24, 774, MID-8, 808, TOP, edges='s'); floor(MID+8, 774, MID+24, 808, TOP, edges='s'); floor(MID-8, 774, MID+8, 799, TOP, WAY, 16, (0, 0)); n = 5
    for m in both:                                                                                                    # its front: bright plates, lit from both sides
        a, b = sorted((m(MID-24), m(MID-9.6))); f = wall(a, 808, b, 808, 0, TOP); f.box(0, f.len, 0, TOP-7.6, -1, .2, SHEET, .1, .45); [f.box(f.len*i/2+.5, f.len*(i+1)/2-.5, j*4.1+.5, j*4.1+3.9, 0, 1., SHEET, .3, R.uniform(.6, .95)) for i in range(2) for j in range(2)]; studs(np.stack([f.p(f.len*i/2+u, j*4.1+v, 1) for i in range(2) for j in range(2) for u in (1.4, f.len/2-1.4) for v in (1.3, 3.1)]), f.ax, .45, .35)
        for j in range(3): c = f.p(2.4+j*4.6, 10.6, 1.4); lathe(c, [(1.5, 0), (1.5, .6), (.9, .9)], COPPER, 10, f.n, .7); lathe(c, [(.95, .5), (.6, 1.1), (0, 1.3)], GLASS, 10, f.n); shine(.24)
        x = m(MID-9.2); beam(P(x, 797, TOP+.4), P(x, 819.5, .8), 1.7, 3.2, PLATE, tone=.7); beam(P(x, 797, TOP+2.6), P(x, 819.5, 3), 2.2, .8, STEEL, tone=.8); lights.append((P(m(MID-16), 818, 9), 1.1e3))
        G.name('railings'); railing([(m(MID-10.5), 805, TOP), (m(MID-22.5), 805, TOP)], h=13, gap=7); G.name('podium')
    for i in range(n): z = TOP*(1-(i+1)/(n+1)); y = 799+i*4; boxes(P(MID, y+2, z-.6), I3, (8.6, 2.2, .7), WAY, .15, R.uniform(.45, .8)); boxes(P(MID, y+4.1, z-.7), I3, (8.6, .35, .9), STEEL, .1, .85); boxes(P(MID, y+.4, z+1.), I3, (8.4, .25, 1.4), SOOT, .05, .5)
def ground():
    G.name('floor'); y1 = 938
    for m in both:
        a, b = sorted((m(1744), m(1776))); floor(a, 818, b, y1, 0, FLOOR, 32, (16, 0), 's'+('w' if m(0) == 0 else 'e')); a, b = sorted((m(1744), m(1760))); floor(a, 801, b, 818, 0, edges='w' if m(0) == 0 else 'e'); a, b = sorted((m(1776), m(1792))); floor(a, 816, b, 819, 0, SHEET, 16); floor(a, 866, b, 890, 0); floor(a, 907, b, y1, 0, edges='s')
        a, b = sorted((m(1760), m(1776))); lattice(a, 801, b, 818, 0, .22); a, b = sorted((m(1776), m(1792))); lattice(a, 890, b, 907, 0, .16)
    floor(1792, 819, 1808, 1130, 0, WAY, 16, (0, 0), 's'); G.name('gangway')
    for m in both:                                                                                                    # the way in: a bridge that comes out of the dark
        a, b = sorted((m(1780), m(1792))); floor(a, y1, b, 1130, 0, edges='w' if m(0) == 0 else 'e'); railing([(m(1782), y1-2, 0), (m(1782), 1130, 0)], gap=19); railing([(m(1746.5), 803, 0), (m(1746.5), y1-2.5, 0), (m(1782), y1-2.5, 0)], gap=15); beam(P(m(1786), y1, -9), P(m(1786), 1130, -9), 4, 9, PLATE, tone=.4)
    G.name('lamps'); [globe(x, 935, 0, 19, 5.0e3) for x in (1746.5, MX(1746.5), 1782, MX(1782))]; [globe(x, 868, 0, 19, 4.4e3) for x in (1746.5, MX(1746.5))]
    G.name('under the floor')
    for x in (1752, 1776, 1824, 1848): beam(P(x, 806, -9), P(x, y1, -9), 3.4, 8, PLATE, tone=.4)
    for y in (830, 880, 930): beam(P(1742, y, -13), P(1858, y, -13), 4, 6, PLATE, tone=.35); [beam(P(m(1746), y, -14), P(m(1762), 790, -92), 4, 5, PLATE, tone=.3) for m in both]
def engines():                                                                                                          # what stands on both sides of the chair and belongs to it
    for m in both:
        G.name('engines'); a, b = sorted((m(1776.6), m(1790.4))); c = (a+b)/2; boxes(P(c, 850, 1.2), I3, (7.2, 15.6, 1.2), PLATE, .4, .6)      # it begins at 834: along 824 somebody walks round the chair
        for y, w, h, k in ((840.5, 6., 5.2, SHEET), (850, 6.2, 4., PLATE), (859.5, 5.2, 5.8, SHEET)): boxes(P(c, y, 2.4+h), I3, (w, w*.92, h), k, .7, R.uniform(.35, .6)); boxes(P(c, y, 2.4+2*h), I3, (w+.5, w*.92+.5, .6), STEEL, .25, .7); f = wall(c-w, y+w*.92, c+w, y+w*.92, 2.4, 2.4+2*h); vent(f, w, 1, w*1.3, h*1.2, .35); [f.box(1+i*2.3, 2.4+i*2.3, h*1.55, h*1.55+1.1, .2, .9, COPPER, .1, .7) for i in range(4)]
        for r, y, z in ((1.5, 838, 9), (1.1, 842.5, 7), (1.3, 852, 6)): x = m(1790); s = 1 if m(0) == 0 else -1; q = [P(x-s*2, y, z), P(x+s*1.5, y, z+1.5), P(x+s*2.6, y+1, z-3), P(x+s*2.4, y+.5, 3)]; [limb_(u, v, r) for u, v in zip(bend(q), bend(q)[1:])]
        lathe(P(c, 850, 10.4), [(4.4, 0), (4.4, 6), (3.6, 7.4), (0, 8)], COPPER, 18, tone=.6); [lathe(P(c, 850, 10.4+h), [(4.4, 0), (4.9, .2), (4.9, .9), (4.4, 1.1)], STEEL, 18, tone=.8) for h in (1, 4.2)]; tube([P(c, 860, 14.6), P(c, 860, 19), P(c, 852, 19), P(c, 852, 16)], 1.1, COPPER, 8, 5)
def bend(p, n=9): p = np.array(p, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); return [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:]) for t in np.arange(n)/n]+[p[-2]]
def limb_(a, b, r, kind=SOOT, tone=.75): L = np.linalg.norm(b-a); lathe(a, [(r, 0), (r*1.12, L*.5), (r, L)], kind, 9, b-a, tone)
def chair():                                                                                                            # a high back that ends in a point, with ribs and red lights; whoever is to be crowned stands on the disc before it
    G.name('chair'); c = P(MID, 841, 0); lathe(c, [(0, 0), (12, 0), (12, .9), (11, 1.3), (11, 2), (9.6, 2.2), (0, 2.2)], STEEL, 40, tone=.5); lathe(c+(0, 0, 2.2), [(8.8, 0), (8.4, .35), (0, .35)], COPPER, 36, tone=.85)
    for j in range(20): t = j*math.pi/10+.1; lathe(c+(math.cos(t)*10.3, math.sin(t)*10.3, 2.1), [(.55, 0), (.4, .4), (0, .5)], GLASS, 6); shine(j/20, 'red')
    def edge(z): return 9.8 if z < 15 else 9.8*(1-((z-15)/21)**1.55)                                                     # half of its width at this height
    zs = np.linspace(2, 35.5, 18); y = 829.4
    for z0, z1 in zip(zs, zs[1:]):
        w0, w1 = edge(z0), edge(z1); m = (z0+z1)/2; w = (w0+w1)/2; boxes(P(MID, y, m), I3, (max(w-.6, .3), 1.3, (z1-z0)/2+.05), SOOT, .05, .5)
        for s in (-1, 1): beam(P(MID+s*w0, y, z0), P(MID+s*w1, y, z1+.1), 3.4, 2.4, STEEL, (0, 1, 0), .72); boxes(P(MID+s*(w+.2), y+2.6, m), I3, (1.0, 2.2*(1 if z1 < 24 else max(.15, 1-(z1-24)/11)), (z1-z0)/2+.05), PLATE, .1, .7)      # the rim, and cheeks that get narrower towards the top
    lathe(P(MID, y, 35), [(0, 0), (1.6, .4), (1.2, 1.6), (0, 3.4)], STEEL, 10, tone=.8)
    for z in np.arange(7, 32, 2.5):
        w = edge(z+.5)-2.2
        if w > 1: boxes(P(MID, y+1.6, z), I3, (w*.62, .6, .62), PLATE, .2, .8); [signal(P(MID+s*w*.86, y+1.4, z), .62) for s in (-1, 1)] if w > 2.5 else 0
    lathe(P(MID, y-1.2, 22), [(5.4, 0), (5.4, 1), (4, 2), (0, 2.2)], COPPER, 20, (0, 1, 0), .5)
    for s in (-1, 1): q = [P(MID+s*3, y-2.2, 26), P(MID+s*8, y-1.6, 31.5), P(MID+s*15, 834, 26), P(MID+s*17.5, 840.5, 13)]; q = bend(q); [limb_(a, b, .95) for a, b in zip(q, q[1:])]

# ---- the hall around it
def boiler(x, y, r, top, seg=44):
    q = [(r, 0)]; z = 0; H_ = top-LOW; G.name('boilers')
    while z < H_-6: h = min(R.uniform(20, 32), H_-z); q += [(r, z+1), (r+1.1, z+1.2), (r+1.1, z+4), (r, z+4.2), (r, z+h)]; z += h
    lathe(P(x, y, LOW), q, PLATE if R.random() < .6 else RUST, seg, tone=R.uniform(.4, .65)); lathe(P(x, y, top), [(r, 0), (r+1.4, .4), (r+1.4, 3), (r*.9, r*.24+2), (r*.55, r*.42+2), (r*.2, r*.48+2), (0, r*.5+2)], SHEET, seg, tone=.5)
    for h in np.arange(LOW+30, top, 26): t = np.arange(0, 2*math.pi, 5/r); studs(np.column_stack([x-OX+np.cos(t)*(r+1), OY-y+np.sin(t)*(r+1), np.full(len(t), h)]), np.stack([(1, 0, 0), (0, 0, 1), (0, -1, 0)]).astype(float), .8, .7)
    s = 1 if x < MID else -1; tube([P(x, y, top+r*.4), P(x, y, top+r*.5+16), P(x+s*(r+16), y-10, top+r*.5+16), P(x+s*(r+16), y-24, top+r*.5+16), P(x+s*(r+16), y-24, LOW)], r*.15, COPPER, 14, 14); a = math.atan2(-1, .55*s); d = np.array((math.cos(a), math.sin(a), 0)); lathe(P(x, y, top-24)+d*(r-1.5), [(r*.24, 0), (r*.24, 4.6), (r*.19, 5.2), (r*.18, 4.2)], COPPER, 24, d, .6); lathe(P(x, y, top-24)+d*(r+2.4), [(r*.185, 0), (0, .8)], GLASS, 18, d); shine(.12)
def hall():
    for m in both:
        w = m(0) == 0; X = lambda a, y0, y1: (m(a), y0, m(a), y1) if w else (m(a), y1, m(a), y0); G.name('hall walls'); x = 1586
        f = wall(*X(x, 520, 1180), LOW, 210); plates(f, 0, f.len, 0, f.high, big=62, small=20, rust=.3, rivets=.35); dress(f, 0, f.len, 20, f.high-4, 110, (), None, .16)
        for y in range(560, 1180, 66): rib((m(x), y, LOW), (m(x), y, 208), (1 if w else -1, 0, 0), 14, 10, 22)
        G.name('walks')
        for z in (-70, 34):                                                                                           # narrow walks along the wall, with small lamps
            boxes(P(m(x+15), 850, z), I3, (15, 330, 1), FLOOR, .2, .5); beam(P(m(x+29), 520, z-3), P(m(x+29), 1180, z-3), 2, 5, PLATE, tone=.5); ys = np.arange(530, 1180, 21); [beam(P(m(x+28.6), y, z), P(m(x+28.6), y, z+14), 1.1, 1.1, STEEL) for y in ys]; [beam(P(m(x+28.6), 520, z+h), P(m(x+28.6), 1180, z+h), 1.2, 1.1, STEEL, tone=.6) for h in (7, 14)]
            for y in (593, 725, 857, 989): lathe(P(m(x+3), y, z+34), [(0, -3.4), (2.4, -2.6), (3.2, 0), (2.4, 2.6), (0, 3.4)], GLASS, 12); shine(.35); lathe(P(m(x+3), y, z+37), [(0, 0), (4, 0), (2, 2.4), (0, 2.8)], PLATE, 12)
        lights.extend((P(m(x+12), y, z), 7.5e3) for y, z in ((725, 66), (857, 66)))
        for x_, y, r, top in ((1690, 868, 25, 6), (1640, 800, 24, 34), (1668, 962, 26, -34), (1640, 690, 30, 66)): boiler(m(x_), y, r, top)
        G.name('great pipes'); tube([P(m(1590), 905, -20), P(m(1650), 905, -20), P(m(1650), 905, -90), P(m(1720), 905, -90), P(m(1720), 905, LOW)], 8, SHEET, 16, 26); tube([P(m(1590), 1010, 6), P(m(1700), 1010, 6), P(m(1700), 1010, -80), P(m(1764), 1010, -80), P(m(1764), 780, -80)], 6, COPPER, 16, 24); tube([P(m(1588), 770, 104), P(m(1700), 770, 104)], 7, SHEET, 16, 28)
        for y, z in ((640, 150), (900, 168), (1060, 140)): tube([P(m(1588), y, z), P(m(1660), y, z), P(m(1660), y, 240)], 5, COPPER, 14, 26)
    G.name('hall end'); f = wall(1586, 560, 2014, 560, LOW, 240); plates(f, 0, f.len, 0, f.high, big=58, small=18, rust=.3, rivets=.3); dress(f, 0, f.len, 60, f.high-4, 60, (), None, .25); [rib((x, 560, LOW), (x, 560, 236), (0, -1, 0), 15, 10, 22) for x in range(1612, 2010, 47)]
    G.name('fires below'); q = [P(1586, 560, LOW), P(2014, 560, LOW), P(2014, 1180, LOW), P(1586, 1180, LOW)]; G.add(np.array([(q[0], q[3], q[2]), (q[0], q[2], q[1])]), SOOT, (.5, 0, .5))
    for x, y, a, b in ((1690, 912, 26, 9), (1900, 930, 30, 9), (1735, 1010, 16, 12), (1888, 1040, 20, 9)): boxes(P(x, y, LOW+4), I3, (a+3, b+3, 5), PLATE, .8, .4); G.add(np.array([[P(x-a, y+b, LOW+9.6), P(x+a, y+b, LOW+9.6), P(x+a, y-b, LOW+9.6)], [P(x-a, y+b, LOW+9.6), P(x+a, y-b, LOW+9.6), P(x-a, y-b, LOW+9.6)]]), GLASS, (.8, .04, 1.))
    lights.extend([(P(1692, 915, LOW+44), -6e4), (P(1900, 932, LOW+44), -6e4)])

reseed(179); machine(); reseed(180); podium(); ground(); reseed(181); engines(); chair(); reseed(182); hall()
t, k, s, o = G.all(); np.savez(f'{out}/hall.npz', tri=t, kind=k, shade=s, own=o, names=np.array(G.names), lights=np.array([(*p, w) for p, w in lights]), red=np.array([(*p, w) for p, w in red])); print('HALL', len(t), 'triangles', len(lights), '+', len(red), 'lamps', {n: int((o == i).sum()) for i, n in enumerate(G.names)})
