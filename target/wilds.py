"""What stands on the snowy mountain above Narshe: firs, bare trees, a fallen branch, log steps, marker poles, cairns and a wooden bucket.  Sizes are real, 15 units are one metre."""
from town_kit import *
NEEDLES, RED = 15, 13                                                                                               # outdoors material 15 is dark green
def know(g): globals().setdefault('snow_line', g['snow_line'])
class Many:                                                                                                         # many small triangles, put into the store at once; leaves and twigs are seen from both sides
    def __init__(s): s.t, s.s = [], []
    def add(s, t, tone, both=True): t = np.asarray(t, float).reshape(-1, 3, 3); t = np.concatenate([t, t[:, ::-1]]) if both else t; s.t.append(t); s.s.append(np.column_stack([np.broadcast_to(tone, len(t)), np.zeros(len(t)), np.full(len(t), .5)]))
    def done(s, kind): s.t and G.add(np.concatenate(s.t), kind, np.concatenate(s.s)); s.t, s.s = [], []
GREEN, WHITE = Many(), Many()
def flat_strip(l, r): a, b, c, d = l[:-1], r[:-1], r[1:], l[1:]; return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
def fir(p, h, snow=.6, skirt=.10, fine=1.):                                                                                              # tiers of boughs that hang under their load of snow; p its foot, h its height
    p = np.asarray(p, float); lean = R.normal(0, .012, 2); up = np.array((*lean, 1.)); wide = h*R.uniform(.19, .235); n = max(7, int(h*fine**.5/7.2)); turn = R.uniform(0, 6.3); side_ = R.uniform(0, 6.3)
    lathe(p-up*3, [(h*.020+.5, 0), (h*.016+.3, h*.4), (.2, h*.97)], WOOD, 8, up, .25)
    for k in range(n):
        u = k/(n-1); z = h*(skirt+(.90-skirt)*u**.92); r0 = wide*(1-u)**.82*R.uniform(.92, 1.08)+h*.018; m = max(5, int((6+r0*.42)*fine)); turn += 2.4
        for j in range(m):
            a = turn+j*2*math.pi/m+R.uniform(-.16, .16); d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0)); L = r0*R.uniform(.80, 1.16); drop = L*R.uniform(.42, .62); w = 2*math.pi*r0/m*R.uniform(.50, .64)+.5; g = R.uniform(.05, .75); c = 5 if L > 9 else 4; t = np.linspace(0, 1, c+1)
            mid = p+up*z+d*(L*t)[:, None]+np.array((0, 0, 1.))*(h*.035*(1-t)-drop*t**1.5)[:, None]; mid[:, 2] += R.normal(0, .15, c+1); ww = w*np.array([.35]+[(1.-.62*(q-.25)**2*1.9)*(1.12 if i % 2 else .74) for i, q in enumerate(t[1:-1])]+[.10]); low = np.array((0, 0, -1.))
            left, right = mid+s*ww[:, None]+low*(ww*.42)[:, None]-d*(ww*.25)[:, None], mid-s*ww[:, None]+low*(ww*.42)[:, None]-d*(ww*.25)[:, None]; GREEN.add(flat_strip(left, mid), g, False), GREEN.add(flat_strip(mid, right), min(1, g+.10), False)
            if R.random() < snow*(1.25 if math.cos(a-side_) > 0 else .8) and L > 2.4:                                                                  # a pad of snow along the bough
                q = slice(1 if L > 9 else 0, c); f = R.uniform(.55, .86); lift = .35+.05*L**.5; e = mid[q]+(0, 0, lift+.35); l, r = mid[q]+(left-mid)[q]*f+(0, 0, lift*.3), mid[q]+(right-mid)[q]*f+(0, 0, lift*.3); tip = mid[c-1]*.45+mid[c]*.55+(0, 0, .12); l, r, e = np.vstack([l, tip]), np.vstack([r, tip]), np.vstack([e, tip]); WHITE.add(flat_strip(l, e), .55, False), WHITE.add(flat_strip(e, r), .55, False)
    top = p+up*h; a = np.arange(5)*2*math.pi/5; q = top-up*h*.10+np.column_stack([np.cos(a), np.sin(a), np.zeros(5)])*h*.020; GREEN.add([(q[i], q[(i+1) % 5], top) for i in range(5)], .5)
def planted(): GREEN.done(NEEDLES), WHITE.done(SNOW)
def twig(pts, r0, r1, snow=0., kind=WOOD, tone=.15, seg=6):                                                          # a crooked round branch; with snow, some lies along its upper side
    p = np.asarray(pts, float); n = len(p); rad = np.linspace(r0, r1, n)*R.uniform(.9, 1.1, n); rings = []
    for i in range(n): d = unit(p[min(i+1, n-1)]-p[max(i-1, 0)]); s = np.cross(d, (0, 0, 1.)); s = unit(s) if np.linalg.norm(s) > 1e-3 else np.array((1., 0, 0)); u = np.cross(s, d); a = np.arange(seg+1)*2*math.pi/seg; rings.append(p[i]+(np.cos(a)[:, None]*s+np.sin(a)[:, None]*u)*rad[i])
    sheet(np.stack(rings), kind, tone=tone)
    if snow:
        for i in range(n-1):
            if R.random() < snow and abs(unit(p[i+1]-p[i])[2]) < .8: snow_line(p[i]+(0, 0, rad[i]*.7), p[i+1]+(0, 0, rad[i+1]*.7), rad[i]*.85, max(.35, rad[i]*.7), 1.)
def bare_tree(p, h, turn=0., snow=.5):                                                                               # dead, broken off at the top
    p = np.asarray(p, float); n = 7; t = np.linspace(0, 1, n); way = p+np.column_stack([h*.10*np.sin(t*2.3+turn), h*.07*np.sin(t*3.1+turn*2), h*t-2]); twig(way, h*.042, h*.014, .5, tone=.72, seg=8)
    def limb(q, d, l, r, deep):
        m = 5; e = q+np.cumsum(np.vstack([np.zeros(3), np.outer(np.full(m-1, l/(m-1)), d)+np.column_stack([R.normal(0, l*.05, m-1), R.normal(0, l*.05, m-1), np.linspace(l*.01, l*.07, m-1)])]), 0); twig(e, r, r*.42, min(1, snow*1.3), tone=R.uniform(.6, .8), seg=5)
        if deep:
            for i in (2, 3): a = R.uniform(.5, 1.)*R.choice((-1, 1)); c, s = math.cos(a), math.sin(a); limb(e[i], unit((d[0]*c-d[1]*s, d[0]*s+d[1]*c, d[2]+R.uniform(-.1, .4))), l*R.uniform(.38, .6), r*.5, deep-1)
    for i, k in enumerate((2, 3, 3, 4, 5, 5)): a = turn+i*2.4; limb(way[k]*.8+way[min(k+1, n-1)]*.2, unit((math.cos(a), math.sin(a), R.uniform(.25, .8))), h*R.uniform(.24, .40)*(1.15-k*.1), h*.016, 1)
MAIN = ((29, 15, -.8), (26, 13.2, .5), (23.4, 12.1, 1.2), (20.6, 10.0, 1.8), (18, 9.4, 1.5), (15.2, 7.6, 2.2), (12.4, 7.3, 2.9), (9.6, 5.5, 2.5), (7.2, 5.3, 3.3), (4.4, 3.3, 3.0), (2.2, 3.1, 3.7))
TWIGS = (((18, 9.4, 1.5), (16.6, 11.6, 1.3), (14.8, 13, 2.1), (13.4, 15, 1.4)), ((16.6, 11.6, 1.3), (17.4, 13.4, 2.2), (16.8, 15.0, 2.9)), ((12.4, 7.3, 2.9), (10.4, 8.9, 4.2), (7.6, 9.3, 5.2), (5.4, 10.9, 5.3)), ((7.6, 9.3, 5.2), (6.2, 8.2, 6.4)), ((20.6, 10, 1.8), (21.2, 7.2, 3.2), (20.0, 4.8, 4.5), (20.8, 2.8, 4.9)), ((9.6, 5.5, 2.5), (9.0, 3.0, 3.9), (7.0, 1.5, 4.6)))
def branch(x, y, s=.86, low=.30, snow=.5):                                                                                   # half sunk in the snow
    f = lambda q: [P(x+15+(a-15)*s, y+8.5+(b-8.5)*s, surf_(x+15+(a-15)*s, y+8.5+(b-8.5)*s)+c*s*low) for a, b, c in q]; twig(f(MAIN), .95, .34, snow, tone=.85, seg=8); [twig(f(t), .42, .20, snow*.6, tone=.8, seg=6) for t in TWIGS]
surf_ = lambda x, y: float(at('ground', x, y))
def rough_steps(x0, x1, y0, y1, high):                                                                                  # flat field stones laid as steps up a slope whose height is high(y); snow lies on them, mostly only their front edges are bare
    ys = np.arange(y0, y1+.01, .1); zs = np.array([high(y) for y in ys]); n = max(2, round((zs[0]-zs[-1])/2.75)); cut = np.interp(np.linspace(zs[-1], zs[0], n+1), zs[::-1], ys[::-1])[::-1]; mid = (x0+x1)/2
    for ya, yb in zip(cut, cut[1:]):                                                                                    # ya its upper edge, yb its lower
        top = high(yb)+R.uniform(.72, .95); d = yb-ya; a0, b0 = x0+R.uniform(0, 1.8), x1-R.uniform(0, 1.8); e = [a0, mid+R.uniform(-2.4, 2.4), b0] if R.random() < .62 else [a0, b0]
        for a, b in zip(e, e[1:]): t = R.normal(0, .035); ax = np.array([(math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0), (0, 0, 1.)]); up = top+R.uniform(-.2, .1); boxes(P((a+b)/2, (ya+yb)/2+.3, up-1.9), ax, ((b-a)/2-.12, d/2+.55, 1.9), PAVING, .45, np.clip(R.normal(.95, .08), .5, 1), .2)
        w = (x1-x0)/2; pad(P(mid+R.uniform(-.4, .4), ya+d*.40, top-.12), w*R.uniform(.92, .99), d*.58, R.uniform(1.0, 1.5), .07)                         # blown against the foot of the next step
        if R.random() < .75: s = R.choice((-1, 1)); l = w*R.uniform(.35, .95); pad(P((x0 if s < 0 else x1)-s*l*.94, yb+d*.05, top-1.5), l, d*.80, 1.9, .20)                         # and over the front of some
def pole(x, y, h=30, rag=True):                                                                                       # marks the way when everything is snowed in
    z = surf_(x, y); a, b = P(x, y, z-4), P(x+R.uniform(-1.6, 1.6), y+R.uniform(-1, 1), z+h); beam(a, b, 1.6, 1.6, tone=.75); pad(b, 1.1, 1.1, .8); pad(P(x, y, z-.3), 3.2, 2.8, 1.5, .2)
    if rag:
        d = unit(b-a); c = b-d*5; lathe(c-d*.9, [(.95, 0), (1.15, .1), (1.15, 1.7), (.95, 1.8)], RED, 8, d, .5); n = 7
        for e, w, t0 in ((0, 1.5, 0), (1, 1.2, .7)): t = np.linspace(0, 1, n); m = c+np.column_stack([1+t*(8-e*2), .3*np.sin(t*5+e), -t*t*(4.4+e*1.5)-.7*np.sin(t*6+t0)*t]); q = np.stack([m+(0, 0, w*.5), m-(0, 0, w*.5*(1-.25*t[-1]))]); sheet(q, RED, tone=1.), sheet(q[::-1], RED, tone=.8)
def cairn(x, y, s=1.):                                                                                                 # flat stones piled up by hand
    z = surf_(x, y)-1.2; p = Pile(); top = 0.
    for r in (4.6, 3.8, 3.3, 2.5, 1.8): st = BARE[R.integers(0, 8)]; p.put(st, P(x+R.uniform(-.4, .4), y+R.uniform(-.4, .4), z+top), r*s, .06); top += float(st[0][..., 2].max())*r*s*.86
    [G.add(a, b, c) for a, b, c in zip(p.t, p.k, p.s)]; pad(P(x, y, z+top), 1.5*s, 1.4*s, .9); pad(P(x+1, y+1.5, z+.7), 6*s, 4.6*s, 1.9, .2)
def wooden_bucket(x, y, z, s=.32*15/9.6, water=.72):                                                                    # staves, two iron hoops, a handle that hangs down in front, water in it
    c = P(x, y, z); K = 16; rad = lambda h: 4.5+1.75*h/9.6; t = np.arange(K)*2*math.pi/K; v = lambda a, r, h: c+np.array((math.cos(a)*r, math.sin(a)*r, h))*s
    for i in range(K):
        a, b = t[i]+.012, t[i]+2*math.pi/K-.012; q = [v(a, rad(0), 0), v(b, rad(0), 0), v(b, rad(9.6), 9.6), v(a, rad(9.6), 9.6), v(a, rad(9.6)-.8, 9.6), v(b, rad(9.6)-.8, 9.6), v(b, rad(1)-.8, 1), v(a, rad(1)-.8, 1)]; G.add([(q[0], q[1], q[2]), (q[0], q[2], q[3]), (q[3], q[2], q[5]), (q[3], q[5], q[4]), (q[4], q[5], q[6]), (q[4], q[6], q[7])], WOOD, (R.uniform(.2, .8), 0, .5))
    lathe(c, [(0, .2*s), (rad(0)*s, .2*s)][::-1], WOOD, K, tone=.3); [lathe(c+(0, 0, h*s), [((rad(h)-.1)*s, 0), ((rad(h)+.4)*s, 0), ((rad(h+1)+.4)*s, 1.1*s), ((rad(h+1)-.1)*s, 1.1*s)], IRON, 24, tone=.8) for h in (1.2, 7.4)]; lathe(c+(0, 0, 9.6*water*s), [((rad(9.6*water)-.85)*s, 0), (0, 0)], PAVING, 24, tone=.9)
    q = [v(math.pi+u, rad(8.7)+.75, 8.7-4.9*math.sin(u)) for u in np.linspace(0, math.pi, 11)]; [beam(a, b, .5*s+.06, .5*s+.06, IRON, tone=.8) for a, b in zip(q, q[1:])]; pad(v(1.4, rad(9.6)-.3, 9.5), 1.5*s, .8*s, .5)
# ---- where trees may stand: in deep snow, away from rock and from every way, and never where they would hide somebody
COS, SIN = math.cos(math.radians(PITCH)), math.sin(math.radians(PITCH))
def hides(x, y, h, ways, wide=.22, more=7.):                                                                         # ways: x, y, z of everything that has to be seen
    z = surf_(x, y); d = ways[:, 1]*-1*COS-ways[:, 2]*SIN; me = -y*COS-z*SIN; behind = d > me-4; v = lambda yy, zz: zz*COS-yy*SIN
    for t in np.linspace(0, 1, 9):
        r = h*wide*(1-t)+more; s = v(y, z+h*t)
        for up in (0, 12, 26):
            if (behind & (np.abs(ways[:, 0]-x) < r) & (np.abs(v(ways[:, 1], ways[:, 2]+up)-s) < h/9+more)).any(): return True
    return False
