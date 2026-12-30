"""What stands in the moogles' home (map 319): beds of straw with quilts and pillows, woven mats, a hearth, a rack with their crockery, baskets full of nuts, berries and wool, a line with flags and red bobbles along the back wall, mushrooms that shine in the dark, steps, a timbered way into the mine and the way out.  mine_scene.py loads this."""
from mine_ways import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
BRICK, RED, LINEN = 12, 13, 14
def ball(c, r, kind, tone=.55, flat=1., seg=10): lathe(c, [(math.sin(t)*r, -math.cos(t)*r*flat) for t in np.linspace(0, math.pi, 7)], kind, seg, tone=tone)

# ---- straw: thousands of single stalks over a trodden layer
HAY = (PAINT, PLASTER, BRASS)
def stalks(a, b, w):                                                          # each one a small roof of two sides, from a to b
    d = b-a; L = np.linalg.norm(d, axis=1)[:, None]; s = np.cross(d/L, (0, 0, 1.)); s /= np.linalg.norm(s, axis=1)[:, None]+1e-9; u = np.cross(s, d/L)*np.sign(np.cross(s, d/L)[:, 2:]+1e-9); w = w[:, None]; r0, r1 = a+u*w*.8, b+u*w*.5; l0, l1, e0, e1 = a-s*w, b-s*w*.7, a+s*w, b+s*w*.7
    t = np.stack([np.stack(q, 1) for q in ((l0, r1, r0), (l0, l1, r1), (e0, r0, r1), (e0, r1, e1))], 1).reshape(-1, 3, 3); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])[:, 2] < 0; t[n] = t[n][:, ::-1]; k = R.choice(HAY, len(a), p=(.42, .43, .15)); tone = R.uniform(.05, .95, len(a))
    G.add(t, np.repeat(k, 4), np.repeat(np.column_stack([tone, np.zeros(len(a)), R.random(len(a))]), 4, 0))
def oval(x, y, cx, cy, rx, ry, seed): t = np.arctan2(y-cy, x-cx); return np.hypot((x-cx)/rx, (y-cy)/ry)-.17*(fbm(np.cos(t)*1.7+seed, np.sin(t)*1.7, 60+seed, 2)-.5)*2      # below 1: inside, with a frayed edge
KEEP = [(441, 164, 12), (423, 168.4, 5.6), (457.6, 168, 5.6), (431, 169.6, 4), (456, 158.5, 7), (523, 285, 9.5), (536.4, 291, 6), (521.5, 301.6, 6), (449, 362, 6.5), (330.2, 149.6, 9.5), (539.6, 306, 8)]           # no straw under these: x, y, how wide
def free(x, y): return np.min([np.hypot(x-a, y-b)-r for a, b, r in KEEP], 0) > 0
def flat_straw(ovals, seed):                                                  # where people walk: pressed flat, never higher than a toe
    f = lambda x, y: np.min([oval(x, y, *q, seed+i) for i, q in enumerate(ovals)], 0); x0, y0, x1, y1 = [g([s_*q[r]+q[c] for q in ovals])+e for g, s_, r, c, e in ((min, -1.2, 2, 0, -4), (min, -1.2, 3, 1, -4), (max, 1.2, 2, 0, 4), (max, 1.2, 3, 1, 4))]
    u, v = np.meshgrid(np.arange(x0, x1, 2.), np.arange(y0, y1, 2.)); q = np.stack([u-OX, OY-v, at('ground', u, v)+.43+.08*fbm(u*.3, v*.3, 5)], 2); m = (f(u, v) < .93) & free(u, v); k = m[:-1, :-1] & m[1:, 1:] & m[1:, :-1] & m[:-1, 1:]; sheet(q, PLASTER, k, .1)
    n = int((x1-x0)*(y1-y0)*.92); x, y = R.uniform(x0, x1, n), R.uniform(y0, y1, n); e = f(x, y); k = (e < .96) | (R.random(n) < .55*np.exp(-np.maximum(e-.9, 0)*13)); k &= free(x, y); x, y = x[k], y[k]; n = len(x); t = R.uniform(0, math.pi, n); t = np.where(R.random(n) < .5, fbm(x*.035, y*.035, seed+9)*7+R.normal(0, .3, n), t); L = np.minimum(R.uniform(2.6, 6.2, n), np.min([np.hypot(x-a, y-b)-r+3 for a, b, r in KEEP], 0))       # half of them lie the way somebody pushed them
    e0 = (x-np.cos(t)*L, y-np.sin(t)*L); e1 = (x+np.cos(t)*L, y+np.sin(t)*L); z = lambda q: at('ground', *q)+R.uniform(.50, .70, n); stalks(np.stack([e0[0]-OX, OY-e0[1], z(e0)], 1), np.stack([e1[0]-OX, OY-e1[1], z(e1)], 1), R.uniform(.17, .30, n))
def straw_heap(x, y, rx, ry, h, n=None):                                      # piled up where nobody walks
    z = here(x, y); hill = lambda u, v: h*np.clip(1-u*u-v*v, 0, 1)**.62; r_, a_ = np.linspace(0, 1, 9), np.linspace(0, 2*math.pi, 25); r_, a_ = np.meshgrid(r_, a_, indexing='ij'); u, v = r_*np.cos(a_), r_*np.sin(a_); sheet(np.stack([x+u*rx-OX, OY-(y+v*ry), z+hill(u, v)*.93+.2], 2), PLASTER, None, .12); G.t[-1] = np.where((np.cross(G.t[-1][:, 1]-G.t[-1][:, 0], G.t[-1][:, 2]-G.t[-1][:, 0])[:, 2] < 0)[:, None, None], G.t[-1][:, ::-1], G.t[-1])
    n = n or int(rx*ry*3.4); r, a = np.sqrt(R.random(n))*1.04, R.uniform(0, 6.3, n); u, v = r*np.cos(a), r*np.sin(a); t = R.uniform(0, 6.3, n); L = R.uniform(2., 4.6, n); c = np.stack([x+u*rx-OX, OY-(y+v*ry), z+hill(u, v)+R.uniform(0, .7, n)], 1); du, dv = np.cos(t)*L/rx, np.sin(t)*L/ry; dz = (hill(u+du, v+dv)-hill(u-du, v-dv))/2+R.normal(0, .55, n); d = np.stack([np.cos(t)*L, -np.sin(t)*L, dz], 1); stalks(c-d, c+d, R.uniform(.18, .30, n))
def quilt(x, y, w, d, turn, seed):                                            # patchwork, a little rumpled
    ax = flat_ax(turn); n, m = max(3, round(w/4.6)), max(3, round(d/4.6)); kinds = (BRICK, PAVING, PLASTER, RED, WOOD, PLASTER, PAVING, LINEN, BRICK, WOOD); f = lambda u, v: .74+.24*fbm((x+u)*.13, (y+v)*.13, seed, 2)
    for i in range(n):
        for j in range(m):
            u, v = np.meshgrid(np.linspace(i/n, (i+1)/n, 5), np.linspace(j/m, (j+1)/m, 5)); u, v = (u-.5)*w, (v-.5)*d; u, v = u+.5*np.sin(v*.5+seed), v+.5*np.sin(u*.45+seed); wx, wy = x+u*ax[0][0]+v*ax[1][0], y-(u*ax[0][1]+v*ax[1][1]); edge = np.minimum(1, np.minimum(w/2-np.abs(u)+.9, d/2-np.abs(v)+.9)); q = np.stack([wx-OX, OY-wy, at('ground', wx, wy)+f(u, v)*np.clip(edge, .75, 1)], 2); sheet(q, kinds[(i*3+j*7+i*j+seed) % 10], None, R.uniform(.1, .9))
def pillow(x, y, z, rx, ry, kind, tone, turn=0.): pad(P(x, y, z), rx, ry, 2.7, .06, flat_ax(turn)); G.k[-1] = np.full(len(G.k[-1]), kind, np.uint8); G.s[-1][:, 0] = tone
def mat(x, y, w, d, kinds, turn=0.):                                          # woven out of strips, with a fringe at both ends
    ax = flat_ax(turn); n = round(d/1.5); at_ = lambda u, v: (x+u*ax[0][0]+v*ax[1][0], y-(u*ax[0][1]+v*ax[1][1])); m = max(2, round(w/6))
    for i in range(n):
        v = (i+.5)*d/n-d/2; k = kinds[min(i, n-1-i)*len(kinds)*2//(n+1) % len(kinds)]
        for j in range(m): u = (j+.5)*w/m-w/2; p = at_(u, v); boxes(P(*p, here(*p)+.66), ax, (w/m/2+.1, d/n/2-.05, .2), k, .1, .25+.5*((i+j) % 2)+R.uniform(-.12, .12))
        for s in (-1, 1): p, q = at_(s*w/2, v), at_(s*(w/2+1.7), v+R.uniform(-.4, .4)); beam(P(*p, here(*p)+.66), P(*q, here(*q)+.6), .3, .2, LINEN, tone=.5, bevel=.05)

def round_mat(x, y, r, kinds):                                                # a braid laid in rings
    n = round(r/1.35); q = lambda t, d: (x+math.cos(t)*d, y+math.sin(t)*d)
    for i in range(n):
        d = (i+.6)*r/n; m = max(6, round(2*math.pi*d/2.7)); k = kinds[i % len(kinds)]
        for j in range(m): t = (j+.5*(i % 2))*2*math.pi/m; p = q(t, d); boxes(P(*p, here(*p)+.56), flat_ax(-t+.22*(-1)**j), (r/n/2+.04, 1.42, .22), k, .14, .2+.5*(j % 2)+R.uniform(-.1, .1))
def loose(n):                                                                 # what everybody carries around on their feet
    x, y = R.uniform(300, 540, n), R.uniform(165, 372, n); k = at('land', x, y).astype(bool) & (at('offrock', x, y) > 5) & free(x, y) & (R.random(n) < .25+.75*smooth((fbm(x*.03, y*.03, 21)-.42)*6)); x, y = x[k], y[k]; n = len(x); t, L = R.uniform(0, math.pi, n), R.uniform(1.6, 4.4, n); a, b = [np.stack([x+s*np.cos(t)*L-OX, OY-(y+s*np.sin(t)*L), at('ground', x+s*np.cos(t)*L, y+s*np.sin(t)*L)+.56], 1) for s in (-1, 1)]; stalks(a, b, R.uniform(.16, .26, n))

# ---- baskets, crockery, furniture for somebody who is only a metre tall
def wicker(x, y, r, h, full=None, z=None):                                    # rods woven around stakes
    c = P(x, y, here(x, y) if z is None else z); n = max(4, round(h/1.05)); a = np.linspace(0, 2*math.pi, 33); wide = lambda t: r*(.80+.20*math.sin(t*math.pi*.62))
    for i in range(n):
        t = (i+.5)/n; q = wide(t)+.24*np.sign(np.sin(a*8+math.pi*(i % 2)+.2)); ring = c+np.stack([np.cos(a)*q, np.sin(a)*q, np.full(33, t*h)], 1); [beam(u, v, .62, h/n*.94, PLASTER if i % 5 else BRICK, tone=.35+.4*(i % 2), bevel=.12) for u, v in zip(ring, ring[1:])]
    q = c+np.stack([np.cos(a)*wide(1)*1.02, np.sin(a)*wide(1)*1.02, np.full(33, h+.3)], 1); [beam(u, v, 1.15, .95, PLASTER, tone=.75, bevel=.2) for u, v in zip(q, q[1:])]; lathe(c, [(0, .3), (wide(.1)-.3, .3), (wide(.8)-.4, h*.8), (0, h*.8)], WOOD, 16, tone=.05)
    if not full: return
    kinds, size = {'nuts': ((BRICK, WOOD, BRICK), 1.05), 'berries': ((RED, RED, BRICK), .75), 'wool': ((RED, LINEN, RED, PLASTER), 2.1), 'apples': ((RED, RED, PAINT), 1.35)}[full]; m = round(1.1*(r/size)**2)
    for i in range(m): t, d = i*2.39996, math.sqrt((i+.3)/m)*(r-size*.95); ball(c+(math.cos(t)*d, math.sin(t)*d, h*.86+(1-(d/r)**2)*size*1.25+R.uniform(-.2, .2)), size*R.uniform(.88, 1.1), kinds[R.integers(0, len(kinds))], R.uniform(.35, .85), .92, 8 if size < 1.2 else 12)
def bowl(c, r, kind=BRICK, tone=.6, soup=None):
    lathe(c, [(0, 0), (r*.45, 0), (r*.5, r*.15), (r*.95, r*.55), (r, r*.75), (r*.86, r*.74), (r*.45, r*.28), (0, r*.22)], kind, 16, tone=tone)
    if soup: lathe(c, [(r*.8, r*.6), (0, r*.62)], soup, 16, tone=.5)
def jar(c, r, h, kind=BRICK, tone=.5, lid=True):
    lathe(c, [(0, 0), (r*.7, 0), (r, h*.3), (r*.98, h*.55), (r*.62, h*.84), (r*.72, h*.9), (r*.7, h)], kind, 16, tone=tone)
    if lid: lathe(np.asarray(c)+(0, 0, h), [(r*.8, 0), (r*.8, .4), (r*.3, .7), (r*.25, 1.2), (0, 1.3)], WOOD, 14, tone=.7)
def stump(x, y, r, h, z=None):                                                # a slice of a trunk to sit on, with rings on its cut
    c = P(x, y, here(x, y) if z is None else z); lathe(c, [(r*1.06, -.4), (r, h*.3), (r*.97, h-.2), (r*.92, h)], WOOD, 14, tone=.15); [lathe(c+(0, 0, h+i*.02), [(r*q, 0), (r*q*.72 if i < 3 else 0, .01)], WOOD if i % 2 else PLASTER, 14, tone=(.45, .85, .55, .8)[i]) for i, q in enumerate((.93, .70, .48, .28))]
def rack(x, y, w, turn=0.):                                                   # two posts and three boards with what they eat from
    ax = flat_ax(turn); z = here(x, y); q = lambda u, v, h: P(x, y, z)+u*ax[0]+v*ax[1]+(0, 0, h); [beam(q(s*(w/2-1), v, -.5), q(s*(w/2-1), v, 27), 1.5, 1.5, tone=.4) for s in (-1, 1) for v in (-2.4, 2.4)]
    for h in (6.4, 14.6, 22.8): boxes(q(0, 0, h), ax, (w/2, 3.3, .55), WOOD, .2, R.uniform(.55, .8))
    for h, row_ in ((7., 'jbj'), (15.2, 'bmjb'), (23.4, 'jmb')):
        n = len(row_)
        for i, s in enumerate(row_):
            c = q((i+.5)*(w-5)/n-(w-5)/2+R.uniform(-.4, .4), R.uniform(-.4, .4), h); k, t = ((BRICK, .6), (PLASTER, .7), (BRICK, .3), (PAVING, .8))[R.integers(0, 4)]
            if s == 'j': jar(c, R.uniform(1.7, 2.2), R.uniform(4.2, 5.4), k, t)
            elif s == 'b': [bowl(c+(0, 0, g*.75), 2.3-.05*g, k, t) for g in range(3)]
            else: [lathe(c+(e, 0, 0), [(0, 0), (.95, 0), (1., 2.1), (.8, 2.1), (.75, .4), (0, .4)], k, 12, tone=t) for e in (-1.3, 1.3)]
def bunch(p, long):                                                           # herbs and onions, tied together and hung up to dry
    p = np.asarray(p, float); beam(p, p-(0, 0, long*.3), .3, .3, PLASTER, tone=.3)
    for i in range(16): t, s = i*2.4, R.uniform(.5, 1.25); e = p+(math.cos(t)*s*1.4, math.sin(t)*s, -long*R.uniform(.8, 1.05)); beam(p-(0, 0, long*.25), e, .3, .3, BRASS if i % 3 else BRICK, tone=R.uniform(.05, .5), bevel=.06); i % 4 or ball(e, .7, (RED, PAINT)[i // 4 % 2], .6)
def hearth(x, y, r, power):                                                   # field stones around the fire
    z = here(x, y); G.name('hearth'); n = round(2*math.pi*r/3.3)
    for i in range(n): t = i*2*math.pi/n+R.uniform(-.08, .08); boxes(P(x+math.cos(t)*r, y+math.sin(t)*r*.92, z+1.1+R.uniform(-.2, .3)), flat_ax(-t), (1.5, 1.45+R.uniform(0, .25), 1.7+R.uniform(-.2, .4)), COBBLE, .5, R.uniform(.05, .5))
    lathe(P(x, y, z+.5), [(r, 0), (r*.4, .5), (0, .6)], IRON, 18, tone=.05); flames(P(x, y, z), 1., power)
def line_(pts, sag):                                                          # a cord from post to post with small flags and red bobbles
    G.name('line')
    for a, b in zip(pts, pts[1:]):
        rope(a, b, sag, .45, 12); L = np.linalg.norm(b-a); n = max(3, round(L/6.4)); d = unit(b-a)
        for i in range(n):
            t = (i+.5)/n; p = a+(b-a)*t-(0, 0, sag*4*t*(1-t)); s = R.uniform(-.15, .15)
            if i % 2: beam(p, p-(0, 0, 2.6), .28, .28, LINEN, tone=.5, bevel=.05); ball(p-(0, 0, 4.1), 1.65, RED, R.uniform(.55, .95), 1., 12)
            else: k = (LINEN, BRICK, PLASTER, PAINT)[i//2 % 4]; u = d*2.1; q = np.array([p-u-(0, 0, .2), p+u-(0, 0, .2), p+(s*4, -s*3, -5.4)]); G.add(np.stack([q, q[::-1]]), k, (.6, 0, R.random()))
def peg(x, y, h, lean=0.): z = here(x, y); beam(P(x, y, z-1), P(x+lean, y, z+h), 1.9, 1.9, tone=.4); ball(P(x+lean, y, z+h+.7), 1.3, WOOD, .8); return P(x+lean*.97, y+.9, z+h-1.4)
def shroom(p, h, lean=(0, 0)):                                                # pale mushrooms, the moogles let them grow for their light: a slim, bent stem, gills and a flat cap
    p = np.asarray(p, float); ax = unit((*lean, 1.)); r = h*R.uniform(.34, .46); e = h*R.uniform(.10, .2); lathe(p-ax*.4, [(h*.10, 0), (h*.065, h*.3), (h*.055, h*.86)], PLASTER, 10, ax, .85); q = p+ax*h*.80
    lathe(q, [(h*.055, 0), (r*.5, h*.02), (r*.97, -h*.035)], BRICK, 18, ax, .75); lathe(q, [(r*.97, -h*.05), (r, h*.0), (r*.93, e*.42), (r*.72, e*.78), (r*.38, e*.97), (0, e*1.02)], LINEN, 18, ax, R.uniform(.35, .75)); [ball(q+ax*e*(1.0-.55*g*g)+np.array((math.cos(t), math.sin(t), 0))*r*g, r*.10, PAINT, .7, .5, 7) for g, t in ((.1, 0), (.55, 1.), (.62, 3.1), (.58, 5.2))]
def ring(x, y, n, size, spread_=5., power=0.):                                # a family of them, the big ones in the middle
    z0 = here(x, y)
    for i in range(n): t, d = i*2.39996+x, spread_*1.25*math.sqrt((i+.1)/n); s = size*(1.10-.70*math.sqrt(i/n))*R.uniform(.85, 1.12); a, b = x+math.cos(t)*d, y+math.sin(t)*d*.8; shroom(P(a, b, here(a, b) if at('inrock', a, b) < 1 else z0), s, (math.cos(t)*.22*d/spread_, -math.sin(t)*.16*d/spread_))
    if power: COLD_.append((P(x+1, y+6, z0+size*1.2+9), power))
COLD_ = []
def way_back():
    w = Way('back'); [w.frame(v, 4.8 if not v else 3.4, (.62, .5, .42, .35)[k], not v) for k, v in enumerate((0, -12, -24, -36))]; w.lining([1.4, -12, -24, -40]); boxes(w.q(0, -3.2, .1), w.ax, (19, 4.2, .9), COBBLE, .35, .6)
    storm_lantern(w.q(15.4, -30, 0)); lamps.append((w.q(6, -24, 19), 2.6e4))

def things():
    for i, (c0, c1, a, b, zt, zb, n) in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); q = ((X(c0)+X(c1))/2+8, a, b, zt, zb); stone_steps(*q, n, 8.4); kerbs(*q, 8.4)
    G.name('way out'); way_down(); boxes(P(OUT_X, OUT_Y-2.4, -2.3), I3, (14.6, 3.1, 2.5), COBBLE, .45, .5); G.name('doorway'); way_back()
    G.name('chest 1'); strongbox(X(98)+6.4, Y(17)+4.5, 0., 1, 2)
    # the beds, where the original has them
    G.name('straw'); flat_straw([(381, 184, 31, 27)], 1); flat_straw([(488, 203, 45, 33)], 2); flat_straw([(387, 283, 33, 24), (398, 322, 28, 25)], 3); loose(1500)
    for q in ((352.6, 150, 10.5, 7.5, 8.5), (412.5, 150.5, 9, 8, 6.5), (528, 160, 12, 8.5, 9), (558.5, 199, 9, 15, 8), (337.5, 277, 9, 16, 8)): straw_heap(*q)
    G.name('quilts'); quilt(496, 208, 30, 21, .22, 2); quilt(377, 190, 24, 18, -.3, 5); quilt(402, 326, 22, 27, .12, 3); [pillow(*q) for q in ((352.6, 151, here(352, 151)+7.4, 5., 3.6, PLASTER, .9, .3), (528, 162, here(528, 162)+7.8, 5.4, 3.6, BRICK, .7, -.35), (338.5, 279, here(338, 279)+7., 3.6, 5.2, PLASTER, .7, .2))]
    G.name('mats'); mat(440, 204, 27, 17, (BRICK, PLASTER, PAVING, PLASTER), .04); mat(488, 340, 31, 19, (WOOD, BRICK, PLASTER, RED), -.03); mat(326, 189, 22, 15, (PAVING, PLASTER, WOOD, PLASTER), .06); round_mat(466, 276, 19, (BRICK, PLASTER, PAVING, PLASTER, RED, WOOD))
    # the kitchen between the two upper beds
    hearth(441, 164, 7.6, -5.6e4)
    G.name('kitchen'); rack(442, 145.5, 25); stump(423, 168.4, 3.7, 6.2); stump(457.6, 168, 3.6, 5.8); jar(P(426, 155, here(426, 155)), 4., 9.4, BRICK, .55); bowl(P(431., 169.6, here(431, 169)), 2.4, WOOD, .7, BRICK); bowl(P(423, 168.4, here(423, 168)+6.3), 2.2, WOOD, .75, BRICK)
    pot_ = P(456, 158.5, here(456, 158)); lathe(pot_, [(0, .8), (3.4, .8), (4.9, 2.6), (5.1, 4.8), (4.2, 7.), (4.6, 7.7), (4., 7.7), (3.7, 6.8), (4.4, 4.6), (0, 4.4)], IRON, 20, tone=.7); lathe(pot_, [(4.1, 6.2), (0, 6.4)], BRICK, 20, tone=.7); beam(pot_+(1, .6, 5), pot_+(4.4, 2.4, 13.4), .7, .7, tone=.8); [beam(pot_+(math.cos(t)*3.4, math.sin(t)*3.4, -.3), pot_+(math.cos(t)*3.4, math.sin(t)*3.4, 2), .9, .9, IRON) for t in (.5, 2.6, 4.7)]
    G.name('firewood'); [log(P(473+dx, 162, here(473, 162)+z), P(473+dx, 148, here(473, 150)+z), 1.75, R.uniform(.25, .7)) for n_, z in ((4, 1.6), (3, 4.6), (2, 7.6)) for dx in (np.arange(n_)-(n_-1)/2)*3.6]
    # the cord along the back wall
    G.name('line posts'); a = [peg(*q) for q in ((297, 146, 41, -.6), (346, 141, 44, .4), (416, 140, 45, -.3), (468, 141, 45, .5), (541, 150, 42, .6))]; line_([a[0], a[1], a[2]], 5.5); line_([a[3], a[4]], 6.5); [bunch(a[2]+(a[3]-a[2])*t-(0, 0, .6), 6.6) for t in (.14, .3, .72, .87)]; rope(a[2], a[3], .8, .5, 8)
    # what they gather
    G.name('baskets'); wicker(305, 151, 5.2, 8.4, 'nuts'); wicker(317.5, 149, 4.2, 6.6, 'berries'); wicker(554.5, 226, 5., 8., 'wool'); wicker(553, 239.6, 3.7, 5.6, 'nuts'); wicker(546, 163, 4.4, 7., 'apples'); wicker(338.6, 249, 4.6, 7.4, 'wool'); G.name('crate'); crate(330.2, 149.6, 13, 10, 9.6, .08); storm_lantern(P(330.2, 149.6, here(330, 150)+9.8)); lamps.append((P(332, 158, here(332, 158)+21), 2.3e4))
    G.name('stools'); stump(523, 285, 6.8, 7.4); bowl(P(520.6, 287.2, here(523, 285)+7.5), 2.1, BRICK, .6, RED); bowl(P(526, 287.4, here(523, 285)+7.5), 1.7, PLASTER, .7); stump(536.4, 291, 3.6, 5.4); stump(521.5, 301.6, 3.5, 5.6); G.name('lantern'); stump(449, 362, 4.3, 3.2); storm_lantern(P(449, 362, here(449, 362)+3.35)); lamps.append((P(450, 354, here(449, 354)+18), 1.8e4)); storm_lantern(P(523.4, 281.4, here(523, 285)+7.5)); lamps.append((P(520, 288, here(521, 288)+21), 1.8e4))
    # the small room above, and the treasure cave
    G.name('barrel'); on_barrel(183.5, 312, 2.3e4, 4, 8); G.name('room'); pickaxe(P(176.2, 307, Z_ROOM), P(174.8, 300.4, Z_ROOM+15)); rope_coil(188.4, 326)
    G.name('mushrooms'); ring(100.5, 268, 8, 9.5, 7.5, 5.2e3); ring(116, 357, 5, 7., 5); ring(250.5, 380, 7, 8.5, 6, 4.6e3); ring(101.5, 293, 4, 5.5, 5); ring(296.5, 156, 3, 5., 3, 1.8e3); ring(539.6, 306, 7, 8., 5, 2.6e3)
    lamps.extend(COLD_)                                                       # the cold lights have to be the last ones, see COLD
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(q[0]+1, q[1]+3, q[2]-1, q[3]) for q in NOOK[:14]]+[(X(98)-1, Y(17)-1, X(98)+17, Y(17)+17), (426, 195, 454, 213), (472, 330, 504, 350), (314, 181, 338, 197), (447, 257, 485, 295), (386, 308, 418, 344)]
TRACK = np.array([(-900., -900.)])
def blocked(x, y, z): return in_mouths(x, y, z) | in_way_down(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; tall = FAMS[0][1]+FAMS[1][1]
    for m, d in (('back', 60), ('secret', 118)):
        w = Way(m); w.cover(FAMS, low, d)
        for _ in range(110): v = R.uniform(-d*.7, -1); BIG.put(tall[R.integers(0, len(tall))] if R.random() < .4 else low[R.integers(0, 30)], w.q(R.uniform(-44, 44) if m == 'back' else R.uniform(-30, 30), v, w.h+9-min(v, 0)*(.82 if m == 'back' else .1)+R.uniform(-3, 4)), R.uniform(5.5, 11), .12)      # so that they do not lie in rows
    cover_way_down(low)
EASY = {'straw', 'mats', 'quilts', 'mushrooms'}
MATES = [{a, b} for a, b in (('footing', 'rocks'), ('way out', 'rocks'), ('doorway', 'rocks'), ('straw', 'rocks'), ('straw', 'quilts'), ('straw', 'mats'), ('straw', 'line posts'), ('straw', 'baskets'), ('mushrooms', 'rocks'), ('fire', 'hearth'), ('line', 'line posts'), ('line posts', 'rocks'), ('crate', 'lantern'), ('straw', 'kitchen'), ('straw', 'firewood'))]      # these belong together
MOVES = set()
CAST = [('mogA', 122, 11, 0), ('mogC', 119, 13, 1), ('mogE', 114, 12, 0), ('mogF', 117, 11, 1), ('mogD', 115, 17, 0), ('terra_front', 120, 19, 0), ('locke_front', 121, 23, 0), ('mogA', 110, 12, 1), ('terra_front', 99, 12, 0), ('locke_front', 101, 21, 0), ('terra_front', 104, 20, 0), ('mogB', 121, 10, 0)]
SHAFT, COLD, CLEAR, RIME = (*P(470, 150, 330), 6.e4, *P(484, 214, 10), math.radians(11)), 4, .45, 0      # pale daylight falls onto the biggest bed; the last four lamps are mushrooms
