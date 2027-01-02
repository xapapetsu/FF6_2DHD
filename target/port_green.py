"""What grows around South Figaro and in the woods near it: leaves, bushes, broad-leaved trees, firs, ivy, flower beds, lawns.  Used by port_scene.py and lodge_scene.py inside Blender.  Sizes are real, 15 units are one metre.
Everything that grows is collected first; done() hands it over under one name."""
from port_kit import *
import port_kit as K, wilds
GROWN = []
def grow(t, tone, tip, hue=.5): t = np.asarray(t, float).reshape(-1, 3, 3); n = len(t); GROWN.append((t, np.column_stack([np.broadcast_to(tone, n), np.broadcast_to(tip, n), np.broadcast_to(hue, n)])))
def leaves(c, d, size, tone, tip, hue=.5):                                                                            # leaves at the places c that look along d
    n = len(c); d = d/np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d, R.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]; u = np.cross(s, d); u *= np.where(u[:, 2:] > .35, -1, 1); s = np.cross(d, u)*-1; w = (size*R.uniform(.75, 1.25, n))[:, None]
    t = np.stack([c-s*w*.42-u*w*.35, c+s*w*.42-u*w*.35, c+u*w*.85+d*w*.15], 1); f = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); t[(f*d).sum(1) < 0] = t[(f*d).sum(1) < 0][:, [1, 0, 2]]; grow(t, tone, tip, hue)
def done(name=None):
    name and G.name(name)
    for c, d, size, tone, tip, hue in K.LEAFY: leaves(c, d, size, tone, tip, hue)
    for t, hue in K.PETALS: grow(t, .6, .2, hue)
    K.LEAFY.clear(), K.PETALS.clear(); GROWN and G.add(np.concatenate([t for t, s in GROWN]), LEAF, np.concatenate([s for t, s in GROWN])); GROWN.clear()
def bush(x, y, r, h, z=0., dense=1.):
    n = int(64*r*(.6+h/12)*dense); a, e = R.uniform(0, 2*math.pi, n), np.arcsin(R.uniform(.02, 1, n)); d = np.column_stack([np.cos(a)*np.cos(e), np.sin(a)*np.cos(e), np.sin(e)]); lump = 1+.16*np.sin(a*3+r)*np.cos(e*4)+R.normal(0, .05, n); q = P(x, y, z-.6)
    leaves(q+d*[r*.72, r*.72, h*.72], d+(0, 0, .2), np.full(n, 2.2), .05, .10); leaves(q+d*[r, r, h]*lump[:, None], d+(0, 0, .25)+R.normal(0, .25, (n, 3)), np.full(n, 1.45), np.clip(.12+.40*d[:, 2]+R.normal(0, .14, n), 0, 1), .26+.30*d[:, 2])
def tree(x, y, h, r, z=0.):                                                                                          # a broad-leaved tree: a crooked trunk, limbs, clouds of leaves
    top = P(x+R.uniform(-3, 3), y, z+h*.55); foot_ = P(x, y, z-1); mid = (top+foot_)/2+(R.uniform(-2, 2), 0, 0); wilds.twig([foot_, mid, top], h*.055, h*.032, 0, WOOD, .3, 9); n = 9
    for k in range(n):
        a = k*2.4; q = top+np.array((math.cos(a)*r*.62, math.sin(a)*r*.62, h*R.uniform(-.06, .30))) if k else top+(0, 0, h*.30); wilds.twig([mid*.35+top*.65, (top+q)/2+(0, 0, 2), q], h*.020, h*.008, 0, WOOD, .3, 6); rr = r*R.uniform(.42, .56); m = int(190*rr/8); u, e = R.uniform(0, 6.3, m), np.arcsin(R.uniform(-.55, 1, m)); d = np.column_stack([np.cos(u)*np.cos(e), np.sin(u)*np.cos(e), np.sin(e)])
        leaves(q+d*rr*.7, d+(0, 0, .2), np.full(m, 3.4), .05, .12); leaves(q+d*rr*(1+R.normal(0, .07, m))[:, None], d+(0, 0, .3)+R.normal(0, .3, (m, 3)), np.full(m, 2.7), np.clip(.20+.38*d[:, 2]+R.normal(0, .15, m), 0, 1), .30+.28*d[:, 2])
def fir(p, h, fine, skirt=.10, more=1.):                                                                                                 # tiers of boughs that hang down a little; those deep in the wood have fewer and broader ones
    p = np.asarray(p, float); up = np.array((*R.normal(0, .012, 2), 1.)); wide = h*R.uniform(.19, .235); n = max(6, int(h/(8.4 if fine else 11.5))); turn = R.uniform(0, 6.3); lathe(p-up*3, [(h*.020+.5, 0), (h*.016+.3, h*.4), (.2, h*.97)], K.DARK, 7 if fine else 5, up, .25); c = 3 if fine else 2; t = np.linspace(0, 1, c+1); T_, S_ = [], []
    u = np.arange(n)/(n-1); m = np.maximum(5, ((5+wide*(1-u)*(.34 if fine else .20))*more).astype(int)); k = np.repeat(np.arange(n), m); u = u[k]; j = np.concatenate([np.arange(q) for q in m]); a = turn+k*2.4+j*2*math.pi/m[k]+R.uniform(-.16, .16, len(k)); d = np.column_stack([np.cos(a), np.sin(a), 0*a]); s = np.column_stack([-np.sin(a), np.cos(a), 0*a]); r0 = wide*(1-u)**.82*R.uniform(.92, 1.08, n)[k]+h*.018
    L_ = r0*R.uniform(.80, 1.16, len(k)); drop = L_*R.uniform(.42, .62, len(k)); w = 2*math.pi*r0/m[k]*R.uniform(.54, .68, len(k))+.5; z = h*(skirt+(.90-skirt)*u**.92); mid = p+np.outer(z, up)[:, None]+d[:, None]*np.outer(L_, t)[..., None]; mid[..., 2] += h*.035*(1-t)-np.outer(drop, t**1.5); ww = np.outer(w, {3: (.35, .98, .80, .08), 2: (.45, .95, .08)}[c]); low = np.array((0, 0, -1.))
    for sd, g in ((1, 0.), (-1, .10)):
        e = mid+sd*s[:, None]*ww[..., None]+low*(ww*.42)[..., None]-d[:, None]*(ww*.25)[..., None]; l, r = (e, mid) if sd > 0 else (mid, e); q = np.stack([np.stack([l[:, :-1], r[:, :-1], r[:, 1:]], 2), np.stack([l[:, :-1], r[:, 1:], l[:, 1:]], 2)], 2).reshape(-1, 3, 3); T_.append(q); S_.append(np.repeat(np.clip(R.uniform(.05, .75, len(k))+g, 0, 1), 2*c))
    top = p+up*h; a = np.arange(5)*2*math.pi/5; q = top-up*h*.10+np.column_stack([np.cos(a), np.sin(a), 0*a])*h*.020; T_.append(np.stack([q, np.roll(q, -1, 0), np.repeat(top[None], 5, 0)], 1)); S_.append(np.full(5, .5)); t_, s_ = np.concatenate(T_), np.concatenate(S_); grow(t_, s_, np.clip(.30+.45*s_+R.normal(0, .12, len(s_)), .08, .9), .1)
def ivy(f, u0, u1, v0, v1, n, seed):                                                                                 # climbs a wall from its foot
    reseed(seed); u = R.uniform(u0, u1, n); k = fbm(u*.12+seed, u*0, seed, 2); top = np.clip(k*1.9-.35, .08, 1); v = v0+(v1-v0)*top*R.random(n)**.75; thin = fbm(u*.16+3, v*.13, seed+4, 2)+.10*(v-v0)/(v1-v0) < .60; u, v, k, n = u[thin], v[thin], k[thin], int(thin.sum()); lump = fbm(u*.30, v*.30, seed+7, 2); q = f.o+np.outer(u, f.u)+np.outer(v, f.z)+np.outer(.8+2.6*lump+R.uniform(0, .8, n), f.n)
    for a in np.arange(u0+3, u1, 9.): w = a+np.cumsum(R.normal(0, 1.3, 7)); h = v0+(v1-v0)*np.linspace(0, .9*float(np.clip(fbm(np.array(a*.12+seed), np.array(0.), seed, 2)*1.9-.35, .08, 1)), 7); [beam(f.p(w[i], h[i], 1.2), f.p(w[i+1], h[i+1], 1.2), .8-.08*i, .8-.08*i, WOOD, tone=.3, bevel=.2) for i in range(6)]
    leaves(q, np.outer(R.normal(0, .5, n), f.u)+np.outer(np.full(n, 1.), f.n)+np.outer(R.uniform(.0, .9, n), f.z), R.uniform(1.3, 2.1, n), np.clip(.1+.9*lump+R.normal(0, .18, n), 0, 1), np.clip(-.05+.75*lump+R.normal(0, .07, n), .04, .6))
def bed(x, y, z, seed):                                                                                              # a flower bed of one tile
    reseed(seed); n = 130; q = np.column_stack([R.uniform(-7, 7, n), R.uniform(-6.5, 6.5, n)]); c = np.array([P(x+a, y+b, z+R.uniform(1., 4.6)) for a, b in q]); leaves(c, np.column_stack([R.normal(0, .5, n), R.normal(-.1, .5, n), np.full(n, .8)]), np.full(n, 2.5), R.uniform(.2, .8, n), .2); hue = (.9, .8, .7)[seed % 3]
    for h_, m in ((hue, 34), ((.9, .8, .7)[(seed+1) % 3], 16)): flowers(np.array([P(x+R.uniform(-7, 7), y+R.uniform(-6.5, 6.5), z+R.uniform(4.2, 6.4)) for _ in range(m)]), h_, 1.35)
def lawn(x0, y0, x1, y1, z, seed, high=2.5, s=2.9, where=None):
    reseed(seed); a, b = np.meshgrid(np.arange(x0+1.5, x1-1, s), np.arange(y0+1.5, y1-1, s)); x, y = (a+R.uniform(-.5, .5, a.shape)*s).ravel(), (b+R.uniform(-.5, .5, b.shape)*s).ravel(); ok = np.ones(len(x), bool) if where is None else where(x, y); x, y = x[ok], y[ok]; thick = fbm(x*.03, y*.03, 612); n, k = len(x), 6
    if not n: return
    zz = np.broadcast_to(z(x, y) if callable(z) else z, n); h = high*(.7+.7*thick)*R.uniform(.75, 1.2, n); a = np.repeat(np.column_stack([x-OX, OY-y, zz-.5]), k, 0)+np.column_stack([R.normal(0, s*.33, n*k), R.normal(0, s*.33, n*k), np.zeros(n*k)]); H = np.repeat(h, k)*R.uniform(.55, 1.15, n*k)+.5; w = (.24+.045*H)*R.uniform(.8, 1.25, n*k); lean = np.column_stack([R.normal(0, .34, n*k)*H, R.normal(-.08, .22, n*k)*H, H]); side_ = np.column_stack([w, R.normal(0, .25, n*k)*w, np.zeros(n*k)]); grow(np.stack([a-side_, a+side_, a+lean], 1), np.clip(np.repeat(.25+.55*thick, k)+R.normal(0, .17, n*k), 0, 1), np.clip(H/7.5, .15, 1))
