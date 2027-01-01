"""The desert that the chocobos gallop through after the escape from Figaro Castle, and that Kefka marches through (map 588).  blender -b --factory-startup --python ride_scene.py -- <work folder>   See ride_build.sh
The original slides one tile of sand under figures that run on the spot.  Here the desert stands still and they really cross it, see src/Ride.cs.  It repeats after ROUND units, without a seam: what stands at x also stands at x + ROUND.
x to the right, the way they ride; b away from us, 0 = the middle of the riders; z up.  15 units are one metre.  Between NEAR and CLEAR nothing stands in their way.
Colours, ripples, sky and far mountains are the renderer's, see DRY == 3 in world.hlsl.  The sun never moves here, so how much of it the dunes let through, and how much of the sky each place sees, is worked out once and written into the file."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mine_kit import *
W = lambda x, b, z=0.: np.array((x, b, z), float); SAND, SANDSTONE, BONE, STRAW, CLOTH, RED = SNOW, COBBLE, PLASTER, 14, PAINT, 13          # the numbers that the desert shaders know
PITCH, FOV, TALL = 12, 40, 236; ROUND = 8192.; NEAR, CLEAR = -96, 118; BACK = 6600; SUN, POWER, SKY, REACH = (-.74, .26, .50), .80, .30, 820; TILE = (264, 232)      # TILE: the place on the original map that is 0, 0 here
dice = np.random.default_rng(588)

# ---- the land.  Dunes as in battle_dunes.py, but larger and in rows one behind the other: the further away, the higher, so that each row looks over the one before it
def rows():
    for lo, hi, step, a, c, run in ((420, 640, 610, 34, 66, 300), (860, 1220, 640, 120, 185, 620), (1650, 2300, 700, 190, 290, 900), (2700, 3500, 760, 240, 370, 1100), (3900, 4700, 800, 300, 430, 1200), (5100, 6100, 860, 330, 480, 1300)):
        n = round(ROUND/step)
        for k in range(n): yield ((k+dice.uniform(.12, .88))*ROUND/n, dice.uniform(lo, hi), dice.uniform(a, c), run*dice.uniform(.8, 1.2), run*dice.uniform(.8, 1.2), run*dice.uniform(.1, .42)*dice.choice((1, 1, -1)), dice.uniform(0, 6.3))
TOPS = list(rows())
def dune(x, b, px, pb, top, near, far, drift, turn):                                                                 # a crest that winds away from us and is highest at one place.  The wind side is long and hollow, the lee side short, straight and steep
    t = pb-b; s = np.where(t > 0, t/near, -t/far); on = s < 1; s = np.clip(s, 0, 1); high = top*(.55*np.cos(s*math.pi/2)**np.where(t > 0, 1.7, 1.25)+.45*(1-s)**1.5); k = t/near; g = max(top/95, .6)
    u = x-(px+drift*k*(1+.35*np.abs(k))+g*(30*(np.sin(t/74/g+turn)-math.sin(turn)*np.exp(-(t/60/g)**2))+9*np.sin(t/31/g+turn*2))); u = np.sign(u)*(np.sqrt(u*u+6)-2.45); wind, lee = high/.24+40, high/.58+2
    return np.where(on, np.where(u < 0, high*(.35*np.clip(1+u/wind, 0, 1)**3.2+.65*smooth(np.clip(1+u/wind, 0, 1))), high*np.clip(1-u/lee, 0, 1)**1.08), 0)
def over(f, x):                                                                                                      # the same at x and x + ROUND, and no step in between
    x = np.mod(x, ROUND); t = smooth((x-ROUND+700)/700); return f(x)*(1-t)+f(x-ROUND)*t
LYING, TAILS = [], []                                                                                                # what lies on the sand: x, b, half its width, how high the wind piles the sand behind it
def land(x, b, lying=True):
    x, b = np.broadcast_arrays(np.asarray(x, float), np.asarray(b, float)); x = np.mod(x, ROUND); away = smooth((np.abs(b-10)-90)/240)
    z = over(lambda q: 7*(fbm(q*.0052+3, b*.0060, 41)-.5)+1.3*(fbm(q*.021, b*.017, 43)-.5)+away*(26*(fbm(q*.0041+1, b*.0052, 42)-.38)+3*(fbm(q*.017, b*.013, 45)-.5)), x); s = np.zeros(x.shape)
    for q in TOPS:
        for o in (-ROUND, 0, ROUND):
            k = (np.abs(b-q[1]) < max(q[3], q[4])) & (np.abs(x-q[0]-o) < q[2]*6+300+abs(q[5])*1.5)
            if k.any(): s[k] += dune(x[k]-o, b[k], *q)**4                                                            # where two meet the higher one wins, without a hard edge
    z = z+s**.25
    if lying:
        for px, pb, r in LYING:
            for o in (-ROUND, 0, ROUND):
                k = (np.abs(b-pb) < r*5) & (np.abs(x-px-o) < r*7)
                if k.any(): X, Y = x[k]-px-o, b[k]-pb; q = np.hypot((X-r*1.9)*.62, Y*1.25); d = np.hypot(X, Y); z[k] += r*.34*np.exp(-(q/(r*1.25))**2)-r*.15*np.exp(-((X+r*1.3)**2+Y**2)/(r*.6)**2)+r*.10*np.exp(-((d-r)/(r*.4))**2)      # a tail of sand in the lee, a hollow on the wind side
    return z
at_ = lambda x, b: float(land(np.array([x]), np.array([b]))[0])

# ---- what the wind has left standing
def skin(q, kind, tone, worn, odd, closed=True):                                                                     # q: rings x around x 3, shades per ring and piece or one for all
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; n = a.shape[0]*a.shape[1]; f = lambda v: np.broadcast_to(np.asarray(v, float), a.shape[:2]).reshape(-1); sh = np.stack([f(tone), f(worn), f(odd)], 1)
    G.add(np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]), kind, np.concatenate([sh, sh]))
def crag(seed, an, n):                                                                                                # the outline of a broken rock: corners, and nearly straight faces between them
    g = np.random.default_rng(int(seed*1000)); c = (np.arange(n)+g.uniform(-.33, .33, n))*2*math.pi/n; q = g.uniform(.74, 1.16, n); return np.interp(an % (2*math.pi), np.r_[c[-1]-2*math.pi, c, c[0]+2*math.pi], np.r_[q[-1], q, q[0]])
def butte(x, b, r, h, seed, foot=.80, head=1.1, lean=(0., 0.), step=2.3):                                            # sandstone in layers: hard ones stand out, soft ones are blown away, and pieces have broken off along the cracks.  foot, head: how wide it is there
    g = np.random.default_rng(int(seed*977)); n = int(np.clip(2*math.pi*r/step, 30, 150)); m = int(np.clip(h*1.15/step, 14, 110)); an = np.linspace(0, 2*math.pi, n+1); z0 = at_(x, b); k = g.integers(5, 8); sq = g.uniform(.62, .95); turn = g.uniform(0, 3)
    sect = (an*k/(2*math.pi)+.16*np.sin(an*3+seed)) % k; i = np.floor(sect).astype(int) % k; j = (i+1) % k; f = smooth((sect % 1-.86)/.14); tops = 1-g.uniform(.0, .46, k)*(g.random(k) < .75); tops[g.integers(0, k)] = 1.; crown = tops[i]*(1-f)+tops[j]*f; crown[-1] = crown[0]; crack = np.exp(-((sect % 1-.93)/.05)**2)
    T, A = np.meshgrid(np.linspace(-.16, 1, m), an, indexing='ij'); H = T*h*np.where(T > .3, .3+(T-.3)*(crown-.3)/.7, T)/np.maximum(T, 1e-3)*(T > 0)+T*h*(T <= 0); low, up = crag(seed, an, k+1), crag(seed+.5, an, k)
    thick = max(h*.085, 3.6); ca, sa = np.cos(A), np.sin(A); lay = (H+thick*(.9*fbm(ca*.8+4, sa*.8+seed, 31, 2)+.02*r*ca))/thick; L, v = np.floor(lay), lay % 1; hard = value(L, L*0+seed, 77); next_ = value(L+1, L*0+seed, 77); q = smooth((v-.80)/.20); hard = hard*(1-q)+next_*q; block = value(L, np.broadcast_to(i, L.shape)*1.+seed, 23)
    w = smooth(T/.8); R_ = r*(low*(1-w)+up*w)*(foot+(head-foot)*w-.13*np.exp(-((T-.17)/.12)**2))*(.80+.26*hard+.14*block)*(1-.13*crack)*(1+.20*(fbm(ca*4+seed, sa*4+H*.06, 15, 3)-.5)); body = np.stack([ca*R_+lean[0]*H, sa*R_*sq+lean[1]*H, H], 2); cap = [body]
    for t, d in ((.90, .6), (.62, 1.0), (.3, 1.2), (0., 1.2)): e = body[-1]*(t, t, 1)+(0, 0, d)+((1-t)*lean[0]*h*.9, (1-t)*lean[1]*h*.9, 0); e[:, 2] = e[:, 2]*t+(1-t)*np.median(e[:, 2])+1.5*(fbm(e[:, 0]*.12+seed, e[:, 1]*.12, 3, 2)-.5)*(t > 0); cap.append(e[None])
    o = np.concatenate(cap); c, s_ = math.cos(turn), math.sin(turn); o = np.stack([x+o[..., 0]*c-o[..., 1]*s_, b+(o[..., 0]*s_+o[..., 1]*c)*.9, z0+o[..., 2]], 2); hf = np.concatenate([(hard[:-1, :-1]+hard[1:, 1:])/2, np.full((4, n), .8)]); odd = np.concatenate([value(L, L*0+seed, 55)[:-1, :-1], np.full((4, n), .5)]); skin(o, SANDSTONE, .52+.42*hf, (hf > .62)*.6, odd); return z0
def rubble(x, b, r, n, big=.16):
    low = [LOW[k] for k in R.integers(0, 12, 6)]
    for _ in range(n): a, d = R.uniform(0, 6.3), r*R.uniform(.9, 2.3); s = r*big*R.uniform(.25, 1.)**1.6+.6; X, B = x+math.cos(a)*d, b+math.sin(a)*d*.8; (B > CLEAR or B < NEAR) and BIG.put(low[R.integers(0, 6)], W(X, B, at_(X, B)-s*.2), s, .35, SANDSTONE)
def column(x, b, r, h, tilt=(0, 0), broken=True, base=True):                                                         # what is left of an old hall: fluted drums of pale stone
    z0 = at_(x, b)-6; n = 60; an = np.linspace(0, 2*math.pi, n+1); drum = r*1.9; zs = np.unique(np.concatenate([np.arange(0, h+6, drum), np.arange(0, h+6, drum)+.35, np.arange(0, h+6, drum)-.35, np.arange(0, h+6, 4.)])); zs = zs[(zs >= 0) & (zs <= h+6)]; A, Z = np.meshgrid(an, zs); near = np.abs(((Z+drum/2) % drum)-drum/2); R_ = r*(1-.10*Z/(h+6))*(1-.075*np.abs(np.cos(A*10))**.7)*np.where(near < .2, .955, 1)*(1+.05*(fbm(np.cos(A)*2+x, np.sin(A)*2+Z*.06, 5)-.5))
    top = (h+6)*(1-.30*fbm(np.cos(an)*1.1+x*.1, np.sin(an)*1.1, 12, 2)) if broken else np.full(n+1, h+6.); Z = np.minimum(Z, top); bite = np.clip((Z-top*.93)/(top*.07), 0, 1)*broken; R_ = R_*(1-.16*bite*fbm(A*3, Z*.2, 66)); q = np.stack([np.cos(A)*R_, np.sin(A)*R_, Z], 2); q = np.concatenate([q, (q[-1:]*(.5, .5, 1)+(0, 0, -1.2)), np.broadcast_to(q[-1].mean(0)+(0, 0, -2.4), (1, n+1, 3))]); m = np.array(Matrix.Rotation(tilt[0], 3, 'X') @ Matrix.Rotation(tilt[1], 3, 'Y')); skin(q@m.T+W(x, b, z0), BONE, np.floor(((np.arange(len(q)-1))[:, None]*4)/drum % 3)*.12+.30, .15, .4)
    if base: boxes(W(x, b, z0+4.5), np.eye(3), (r*1.45, r*1.45, 3.2), BONE, .5, .4)
def lying(x, b, r, l, turn):                                                                                         # one that has fallen, half in the sand
    d = np.array((math.cos(turn), math.sin(turn), 0)); z = at_(x, b)+r*.25; c = W(x, b, z)-d*l/2; n = 48; an = np.linspace(0, 2*math.pi, n+1); s = np.arange(0, l+.1, 3.); A, S = np.meshgrid(an, s); side = np.array((-d[1], d[0], 0)); drum = r*1.9; near = np.abs(((S+drum/2) % drum)-drum/2); R_ = r*(1-.075*np.abs(np.cos(A*10))**.7)*np.where(near < 1.4, .93, 1); q = c+d*S[..., None]+side*(np.cos(A)*R_)[..., None]+np.array((0, 0, 1.))*(np.sin(A)*R_)[..., None]
    q = np.concatenate([np.broadcast_to(c, (1, n+1, 3)), q, np.broadcast_to(c+d*l, (1, n+1, 3))]); skin(q, BONE, .42, .15, .5)
def grass(spots):                                                                                                    # tufts of hard dry grass, bent by the wind
    T, S = [], []
    for x, b, size in spots:
        z = at_(x, b)-.3; big = R.uniform(.7, 1.2)*size
        for _ in range(R.integers(14, 28)):
            a, l = R.uniform(0, 6.3), R.uniform(4, 10.5)*big; lean = R.uniform(.10, .60); p = W(x+R.normal(0, 1.5)*big, b+R.normal(0, 1.3)*big, z); d = np.array((math.cos(a)*lean+.28, math.sin(a)*lean, 1.)); w = unit(np.array((-math.sin(a), math.cos(a)*.6, 0))+(.5, 0, 0))*R.uniform(.16, .30)*max(1, size*.8); q = [p]; tone = R.uniform(.1, .9)
            for i in range(1, 5): q.append(q[-1]+unit(d)*l/4); d = d+np.array((math.cos(a)*lean*.5+.18, math.sin(a)*lean*.5, -.26))
            for i in range(4):
                e, f = w*(1-i*.24), w*(1-(i+1)*.24)
                for t in ([(q[i]-e, q[i]+e, q[i+1]+f), (q[i]-e, q[i+1]+f, q[i+1]-f)]): T += [t, t[::-1]]; S += [(tone, i/4, .5)]*2
    G.name('grass'); G.add(np.array(T), STRAW, np.array(S))
def limb(pts, rad, flat=1.):                                                                                         # a smooth bone along a line of points, round or a little flat, with uneven thickness and a closed end
    P = np.array(pts, float); m, n = len(P), 12; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; g = np.array((.13, .97, .21)); e1 = np.cross(g, T); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T, e1); an = np.linspace(0, 2*math.pi, n+1)
    ca, sa = np.cos(an), np.sin(an); w = np.asarray(rad, float)[:, None]*(1+.22*(fbm(P[:, :1]*.35+ca*.6, P[:, 1:2]*.35+P[:, 2:]*.35+sa*.6, 41, 2)-.5)); o = P[:, None]+e1[:, None]*(w*ca)[..., None]+e2[:, None]*(w*sa*flat)[..., None]
    o = np.concatenate([np.broadcast_to(P[0], (1, n+1, 3)), o, np.broadcast_to(P[-1]+T[-1]*rad[-1]*.9, (1, n+1, 3))]); q = fbm(o[:-1, :-1, 0]*.5+o[:-1, :-1, 2]*.4, o[:-1, :-1, 1]*.5, 43, 2); skin(o, BONE, .62+.26*q, .8, .5)
def skull(back, f, size):                                                                                            # broad at the back, with deep eyes under a brow, a long snout and the teeth of the upper jaw
    f = f/np.linalg.norm(f); sd = np.cross((0, 0, 1), f); sd /= np.linalg.norm(sd); up = np.cross(f, sd); m, n = 46, 40; u = np.linspace(0, 1, m)[:, None]; an = np.linspace(0, 2*math.pi, n+1)[None]
    half = np.interp(u, (0, .05, .18, .34, .46, .60, .80, .93, 1), (.3, 3.0, 4.7, 5.5, 4.5, 3.1, 2.5, 2.1, .3)); high = np.interp(u, (0, .05, .18, .34, .46, .60, .80, .93, 1), (.3, 2.6, 4.2, 4.6, 3.7, 2.5, 1.9, 1.5, .3)); ca, sa = np.cos(an), np.sin(an)
    eye = sum(np.exp(-((u-.37)/.055)**2-((an-c)/.36)**2) for c in (.62, math.pi-.62)); nose = sum(np.exp(-((u-.90)/.030)**2-((an-c)/.26)**2) for c in (1.05, math.pi-1.05)); brow = sum(np.exp(-((u-.29)/.05)**2-((an-c)/.40)**2) for c in (.80, math.pi-.80)); side = sum(np.exp(-((u-.17)/.06)**2-((an-c)/.30)**2) for c in (.25, math.pi-.25)); ridge = np.exp(-((an-math.pi/2)/.16)**2)*(u < .55)*.07
    k = 1-.52*eye-.34*nose+.16*brow-.22*side+ridge+.07*(fbm(u*9, ca*1.5+sa, 17, 3)-.5); L = 19.5*u; c = back+f*(L*size)[..., None]; o = c+sd*(half*ca*k*size)[..., None]+up*(high*sa*k*size)[..., None]; dark = (1-np.clip(1.25*eye+1.2*nose+.45*side, 0, .88))[:-1, :-1]; skin(o, BONE, (.66+.20*fbm(u*12, ca*2, 19, 2)[:-1, :-1])*dark, .8, .5)
    for i in range(7):
        for s in (-1, 1): v = .55+i*.058; w, h = np.interp(v, (.46, .60, .80, .93), (4.5, 3.1, 2.5, 2.1)), np.interp(v, (.46, .60, .80, .93), (3.7, 2.5, 1.9, 1.5)); t = back+f*19.5*v*size+sd*s*w*.80*size-up*h*.42*size; limb([t, t-up*.9*size, t-up*(1.7+.5*(i % 2))*size], np.array((.42, .34, .10))*size, .8)
def bones(x, b, size=1., turn=.85):                                                                                  # a giant beast has lain here for many years: its ribs stand out of the sand like claws, in front of them the skull
    G.name('bones'); ax = np.array((math.cos(turn), math.sin(turn), 0)); sd = np.array((-ax[1], ax[0], 0)); on = lambda q: np.array((q[0], q[1], at_(q[0], q[1]))); o = W(x, b)
    def horn(pts, r0, r1, flat=.72): limb(pts, np.linspace(r0, r1, len(pts))*1.15*size, flat)
    for i in range(9):
        high = (13+10*math.sin((i+.9)/9.2*math.pi))*size; lean = ax*R.uniform(-1.5, 1.)*size
        for s in (-1, 1):
            if (i, s) in ((5, -1), (8, 1)): continue
            l = high*R.uniform(.88, 1.06)*(.55 if (i, s) == (1, -1) else 1); foot = on(o+ax*(i*8.6-26)*size+sd*s*9.5*size)-(0, 0, 2.*size); a = np.linspace(0, 1, 14); horn([foot+sd*s*(6.5*math.sin(v*2.1)-10.5*v**2.0)*size*l/22/size+lean*v*v*2+np.array((0, 0, l*(v+.10*math.sin(v*3.1)))) for v in a], 1.15, .38)
    for i in range(17):                                                                                              # the spine: thick discs, each with a short blade that leans back
        q = on(o+ax*(i*4.3-30)*size)+(0, 0, .9*size); t = np.array((-1.45, -1.1, -.5, 0, .5, 1.1, 1.45)); limb([q+ax*v*size for v in t], np.array((1.0, 1.7, 1.35, 1.25, 1.35, 1.7, 1.0))*size, 1.); k = 1-.5*abs(i/8-1)
        if i % 5 != 3: limb([q+np.array((0, 0, z*k))*size+ax*z*.28*size for z in (.6, 1.6, 2.6, 3.5, 4.1)], np.array((.95, .80, .62, .42, .2))*size, .55)
    skull(on(o-ax*36*size)+(0, 0, 1.9*size), -ax*.985+np.array((0, 0, -.17)), size)
    h = on(o-ax*43*size)
    for s in (-1, 1): a = np.linspace(0, 1, 12); horn([h+ax*(5.5+5*v)*size+sd*s*(3+10*math.sin(v*1.7))*size+np.array((0, 0, (4+12*v**1.6)*size)) for v in a], 1.25, .22)
def mark(x, b, h, lean, cloth):                                                                                      # posts show the caravans their way, with rags that the sun has bleached
    z = at_(x, b); foot, top = W(x, b, z-4), W(x+lean*h, b+R.uniform(-.06, .06)*h, z+h); G.name('marks'); beam(foot, top, 2.5, 2.5, WOOD, (0, 1, 0), .62, .5); c = foot+(top-foot)*.93
    for k in range(3): q = c-(0, 0, .5+k*1.1); beam(q-(1.7, 0, 0), q+(1.7, 0, 0), 3.4, .9, BONE, (0, 0, 1), .35)
    a = W(x+lean*h*.80-5.5, b, z+h*.80); beam(a, a+(11, 0, R.uniform(-1, 1.5)), 1.5, 1.5, WOOD, (0, 1, 0), .5, .4)
    for s in range(2):                                                                                               # the wind blows to the right
        l, w = R.uniform(15, 25), R.uniform(3.2, 5.0); u = np.linspace(0, 1, 15); start = c+(0, 0, -1.5-s*1.6); ph = R.uniform(0, 6.3); mid = np.array([start+(l*(v*.94), 2.6*math.sin(v*7+ph)*v, -l*(.30*v+.42*v*v)+1.6*math.sin(v*6+ph+1)*v) for v in u]); half = np.array([(0, .35*math.sin(v*9+ph), w*.5*(1-.35*v)*(1 if v < .97 else .4)) for v in u]); q = np.stack([mid-half, mid+half], 1); skin(q, cloth, .5+.35*R.random(), .2, .5); skin(q[:, ::-1]+(0, .05, 0), cloth, .4, .2, .5)
def dead_tree(x, b, h):
    z = at_(x, b); G.name('dead wood')
    def grow(p, d, l, r, deep):
        q = [p]; n = 5
        for i in range(n): d = unit(d+R.normal(0, .16, 3)+np.array((.05, 0, .03))); q.append(q[-1]+d*l/n)
        for i in range(n): a, c = r*(1-.5*i/n), r*(1-.5*(i+1)/n); beam(q[i], q[i+1]+(q[i+1]-q[i])*.08, 2*a, 2*a, WOOD, (.3, 1, .2), .80-.1*deep, .3)
        if deep < 3:
            for i in range(2+(deep < 2)): k = R.integers(2, n+1); grow(q[k], unit(d*.55+R.normal(0, .62, 3)*(1, .8, .7)+np.array((0, 0, .25))), l*R.uniform(.50, .78), r*(1-.5*k/n)*.78, deep+1)
    grow(W(x, b, z-3), np.array((.10, 0, 1.)), h*.52, h*.038, 0)

# ---- where everything stands.  A landmark every now and then, small things in between
spots, STONES = [], []
def group(x, b, *which):                                                                                             # which: dx, db, half width, height, foot, head
    for dx, db, r, h, foot, head in which: STONES.append((x+dx, b+db, r, h, foot, head)); LYING.append((x+dx, b+db, r*.9))
group(520, 345, (0, 0, 46, 104, 1., .62), (-74, 44, 30, 52, 1., .8), (62, 26, 24, 40, 1., .8), (96, -34, 10, 14, 1., .9)); group(1120, 214, (0, 0, 11, 12, 1., .9), (20, 12, 7, 8, 1., .9))
group(2050, 372, (0, 0, 27, 58, .62, 1.18), (78, 44, 19, 38, .60, 1.2), (-76, 66, 40, 74, 1., .78)); group(2560, 176, (0, 0, 9, 13, .9, 1.), (-17, 8, 6, 8, 1., .9)); group(3080, 470, (0, 0, 72, 64, 1., .84), (112, 24, 38, 40, 1., .8), (-96, -30, 22, 22, 1., .8))
group(4630, 300, (0, 0, 34, 76, 1., .7), (58, 34, 48, 128, 1., .58), (112, 6, 22, 40, 1., .7), (-50, -22, 11, 14, 1., .8)); group(5260, 196, (0, 0, 12, 13, 1., .9), (-22, 16, 8, 9, 1., .9)); group(5900, 420, (0, 0, 38, 66, .66, 1.12), (-104, 30, 30, 40, 1., .9), (70, 46, 20, 30, .7, 1.1)); group(7180, 320, (0, 0, 40, 92, 1., .66), (72, 28, 27, 54, 1., .74), (-56, 42, 20, 32, 1., .8), (20, -44, 9, 10, 1., .9)); group(7700, 190, (0, 0, 8, 9, 1., .9))
RUIN, BEAST, TREES = (3720, 232), (1560, 236), ((960, 176, 46), (4160, 196, 54), (6290, 168, 50), (7920, 246, 58)); LYING += [(BEAST[0], BEAST[1], 22)]+[(x, b, 4) for x, b, h in TREES]
COLUMNS = [(-118, 10, 9, 74), (-62, 26, 9, 96), (-4, 42, 9, 52), (54, 58, 9, 88), (-98, 78, 9, 40), (20, 108, 9, 66), (120, 74, 9, 24)]; LYING += [(RUIN[0]+x, RUIN[1]+b, 13) for x, b, r, h in COLUMNS]; MARKS = [(x+dice.uniform(-40, 40), dice.uniform(128, 146), dice.uniform(44, 56), dice.uniform(-.16, .20)) for x in np.arange(170, ROUND, 512)]; LYING += [(x, b, 3.) for x, b, h, l in MARKS]

G.name('rocks'); LOW = [stone(t, False) for t in (.45, .6, .8) for _ in range(4)]
for k, (x, b, r, h, foot, head) in enumerate(STONES): butte(x, b, r, h, k*1.37+2, foot, head, (R.uniform(-.09, .11), R.uniform(-.03, .03))); rubble(x, b, r, int(7+r*.5)); spots += [(x+R.normal(0, r*1.3), b-abs(R.normal(0, r*.9))-r*.4, 1.1) for _ in range(5)]
for _ in range(150): x, b, s = R.uniform(0, ROUND), CLEAR+20+620*R.random()**1.5, R.uniform(1., 5.); BIG.put(LOW[R.integers(0, 12)], W(x, b, at_(x, b)-s*.3), s, .3, SANDSTONE)
for _ in range(70): x, b, s = R.uniform(0, ROUND), R.uniform(-150, NEAR-4), R.uniform(.8, 3.2); BIG.put(LOW[R.integers(0, 12)], W(x, b, at_(x, b)-s*.3), s, .3, SANDSTONE)
G.name('ruin'); [column(RUIN[0]+x, RUIN[1]+b, r, h, (R.uniform(-.05, .05), R.uniform(-.06, .09)) if h > 30 else (.1, .3)) for x, b, r, h in COLUMNS]; lying(RUIN[0]-20, RUIN[1]-30, 9, 72, .22); lying(RUIN[0]+108, RUIN[1]+16, 8.5, 40, -.7); rubble(RUIN[0], RUIN[1]+10, 70, 46, .07)
for k, (x, b, w, d, z, turn) in enumerate(((-150, 34, 22, 9, 5, .1), (168, 40, 17, 8, 4, -.3), (76, 8, 12, 7, 3, .6), (-70, -16, 9, 6, 2.5, -.5))): X, B = RUIN[0]+x, RUIN[1]+b; c, s = math.cos(turn), math.sin(turn); boxes(W(X, B, at_(X, B)+z*.5), np.array(((c, s, .06), (-s, c, .05), (-.06, -.05, 1.))), (w, d, z), BONE, .6, .35)
bones(*BEAST, 2.3, 2.5); G.name('marks'); [mark(x, b, h, l, CLOTH if k % 5 == 3 else RED) for k, (x, b, h, l) in enumerate(MARKS)]; [dead_tree(*q) for q in TREES]
for _ in range(190): x, b = R.uniform(0, ROUND), CLEAR+12+560*R.random()**1.7; n = R.integers(1, 5); spots += [(x+R.normal(0, 9), max(b+R.normal(0, 9), CLEAR+6), R.uniform(.8, 1.35)) for _ in range(n)]
for _ in range(46): x = R.uniform(0, ROUND); spots += [(x+R.normal(0, 7), R.uniform(-142, NEAR-6), R.uniform(.8, 1.2)) for _ in range(R.integers(1, 4))]
grass(spots); G.name('rocks'); [G.add(a, k, s) for a, k, s in zip(BIG.t, BIG.k, BIG.s)]

# ---- the sand: strips, each coarser than the one in front of it, and as wide as the picture is there
print('things', len(STONES), 'tufts', len(spots)); grid = 12.; gx, gy = np.arange(0, ROUND, 8.), np.arange(-240, BACK+700, grid); COARSE = land(*np.meshgrid(gx, gy), lying=False)
def about(x, b):                                                                                                     # the height of the great dunes, quickly
    u = np.mod(x, ROUND)/8; v = np.clip((b+240)/grid, 0, len(gy)-1.001); i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u-i, v-j; i %= len(gx); k = (i+1) % len(gx); return (COARSE[j, i]*(1-f)+COARSE[j, k]*f)*(1-g)+(COARSE[j+1, i]*(1-f)+COARSE[j+1, k]*f)*g
def sunlit(x, b, z):                                                                                                 # how much of the sun gets past the dunes, soft at the edges
    d = unit(SUN); free = np.ones(x.shape); s = 6.
    while s < 1500: free = np.minimum(free, .5+(z+.8+d[2]*s-about(x+d[0]*s, b+d[1]*s))/(2.2+s*.045)); s = s*1.13+2
    return smooth(free)
def open_(x, b, z):                                                                                                  # how much of the sky one sees from there
    low = np.zeros(x.shape)
    for k in range(8):
        a = k*math.pi/4+.2; h = np.zeros(x.shape)
        for s in (14, 40, 110, 280): h = np.maximum(h, (about(x+math.cos(a)*s, b+math.sin(a)*s)-z-1)/s)
        low += h/np.sqrt(1+h*h)
    o = 1-low/8
    for px, pb, r in LYING:
        for t in (-ROUND, 0, ROUND):
            k = (np.abs(x-px-t) < r*3) & (np.abs(b-pb) < r*3)
            if k.any(): o[k] *= 1-.50*np.exp(-np.maximum(np.hypot(x[k]-px-t, b[k]-pb)-r*.8, 0)/(r*.45))
    return o
def strip(b0, b1, sx, sb, first):
    wide = .70*(b1+345)+90; n = int(math.ceil((ROUND+2*wide)/sx)); xs, bs = np.linspace(-wide, ROUND+wide, n+1), np.linspace(b0, b1, int(math.ceil((b1-b0)/sb))+1); x, b = np.meshgrid(xs, bs); z = land(x, b); e = 1.2; nx, nb = -(land(x+e, b)-land(x-e, b))/2/e, -(land(x, b+e)-land(x, b-e))/2/e; l = np.sqrt(nx*nx+nb*nb+1)
    s, o = sunlit(x, b, z), open_(x, b, z); z = z.copy()
    if not first: z[0] -= 7                                                                                          # where two strips meet, the coarser one dives under the finer one
    v = np.empty(x.shape, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); v['p'] = np.stack([x, b, z], 2); v['n'] = np.stack([nx/l*127, nb/l*127, 127/l, np.full(x.shape, SAND)], 2).round(); v['s'] = np.stack([np.full(x.shape, 128), 0*x, s*255, 230+25*o], 2).round(); a, c, d, f = v[:-1, :-1], v[:-1, 1:], v[1:, 1:], v[1:, :-1]
    print('strip', b0, b1, v.shape, 'highest', round(float(z.max())), 'shade', round(float((s < .5).mean()), 2)); return np.concatenate([np.stack([a, c, d], 2).reshape(-1), np.stack([a, d, f], 2).reshape(-1)])
sand = [strip(*q) for q in ((-200, 130, 5.5, 5.5, 1), (124, 640, 3.6, 3.6, 0), (632, 1500, 4.2, 5., 0), (1490, 2600, 7.5, 9, 0), (2580, 4100, 13, 16, 0), (4070, BACK, 20, 26, 0))]

# ---- everything else, twice where the round closes.  What turns its back on the camera and on the sun is left out
t, k, s, o = G.all(); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; t, k, s, o, n = t[ok], k[ok], s[ok], o[ok], n[ok]/ln[ok][:, None]; was = len(t)
inside = np.isin(o, [G.names.index(q) for q in ('rocks', 'ruin')]); mid = t.mean(1)
seen = n@unit(SUN) > .02
for turn in (-38, -20, 0, 20, 38):
    for pitch in (1, 10, 26): p, a = math.radians(pitch), math.radians(turn); seen |= n@np.array((math.sin(a)*math.cos(p), -math.cos(a)*math.cos(p), math.sin(p))) > 0
t, k, s, n, o = t[seen], k[seen], s[seen], n[seen], o[seen]; solid = k != STRAW; tree = BVHTree.FromPolygons(t[solid].reshape(-1, 3).tolist(), np.arange(solid.sum()*3).reshape(-1, 3).tolist()); mid = t.mean(1); free = np.ones(len(t)); ways = [unit((math.cos(i*2.39996)*math.sqrt(1-((i+.5)/10)**2), math.sin(i*2.39996)*math.sqrt(1-((i+.5)/10)**2), (i+.5)/10)) for i in range(10)]
for i in np.nonzero(solid)[0]:
    c, m = mid[i], n[i]; hit = tot = 0.
    for w in ways:
        d = m@w
        if d <= .05: continue
        tot += d; r = tree.ray_cast(Vector(c+m*.12), Vector(w), 70.); hit += d*(r[0] is not None)
    free[i] = 1-.85*hit/max(tot, .01) if tot else .6
v = np.empty(len(t)*3, sand[0].dtype); v['p'] = t.reshape(-1, 3); v['n'] = np.repeat(np.column_stack([n*127, k]).round(), 3, 0); v['s'] = np.repeat(np.column_stack([np.clip(s, 0, 1)*255, 230+25*free]).round(), 3, 0); x = np.repeat(mid[:, 0], 3); more = [v]
for way, on in ((ROUND, x < 1500), (-ROUND, x > ROUND-1500)): c = v[on].copy(); c['p'][:, 0] += way; more.append(c)
body = np.concatenate(more+sand); z = land(*np.meshgrid(np.arange(0, ROUND, 8.), np.arange(-208, 209, 8.)))
with open(out+'/ride.world', 'wb') as f:
    f.write(b'F6W2'+struct.pack('<4i', len(body), 1, 512, 512)+struct.pack('<8f', *TILE, PITCH, FOV, TALL, 0, -2, -REACH)+struct.pack('<4f', 0, 0, 9000, 0)+struct.pack('<8f', ROUND, 0, 900, 0, 0, 250, 20, .01)+struct.pack('<5f', *unit(SUN), POWER, SKY)+bytes(46*16)); f.write(body.tobytes())
with open(out+'/ride.heights', 'wb') as f: f.write(b'F6H3'+struct.pack('<2i4f', z.shape[1], z.shape[0], *TILE, 8., -208.)+np.round(z.T*100).astype('<i2').tobytes())                     # see src/Heights.cs
print('EXPORT triangles', len(body)//3, 'things', len(t), 'of', was, 'sand', sum(map(len, sand))//3, 'MB', round(len(body)*20/1e6, 1), 'way', round(float(land(np.arange(0, ROUND, 8.), 0).min()), 1), round(float(land(np.arange(0, ROUND, 8.), 0).max()), 1))
