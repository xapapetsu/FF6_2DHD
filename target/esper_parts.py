"""What stands in the cave of the frozen esper (map 324): the esper's block of ice, the frozen river with its two falls, crystals and icicles, steps cut into the rock, the miners' lanterns and tools.  mine_scene.py loads this."""
from mine_kit import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
ICE = 15                                                                     # see-through, see native/world.hlsl.  Shades: how milky, worn edge, a number of its own.  Every piece has to be closed all around, or its thickness comes out wrong

# ---- ice
def _shard(sides, sharp):                                                    # one crystal of radius 1 and length 1, broken off unevenly
    bm = bmesh.new(); a0 = R.random()*6; f = [R.uniform(.80, 1.12) for _ in range(sides)]; a = [a0+(j+R.uniform(-.22, .22))*2*math.pi/sides for j in range(sides)]; tip = R.uniform(-.28, .28, 2)
    for z, r in ((0, .92), (.30, 1.), (sharp, .84)):
        for j in range(sides): bm.verts.new((math.cos(a[j])*f[j]*r, math.sin(a[j])*f[j]*r, z+(R.uniform(-.07, .07) if z > .3 else 0)))
    for j in range(2 if sides > 5 else 1): bm.verts.new((tip[0]+(j*.16), tip[1]-j*.10, 1-j*.03))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.10, verts=bm.verts[:], edges=bm.edges[:])
    worn = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.034, segments=1, affect='EDGES', clamp_overlap=True)['faces']); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); T, S = [], []
    for q in bm.faces: v = [np.array(p.co[:]) for p in q.verts]; [(T.append((v[0], v[i+1], v[i+2])), S.append(float(q in worn))) for i in range(len(v)-2)]
    bm.free(); return np.array(T), np.array(S)
SHARDS = [_shard(s, z) for s in (5, 6, 6, 7) for z in (.62, .72, .82)]
def shard(p, d, r, long, milky=.25, own=None):
    t, w = SHARDS[R.integers(0, len(SHARDS))] if own is None else own; z = unit(d); x = unit(np.cross(z, R.normal(size=3))) if own is None else unit(np.cross((0, 1, 0), z)); G.add((t*(r, r, long)) @ np.stack([x, np.cross(z, x), z])+np.asarray(p, float), ICE, np.column_stack([np.full(len(t), milky), w, np.full(len(t), R.random())]))
def cluster(x, y, z, size, n, lean=(0, 0), milky=.25, wide=1.):               # crystals that grow out of one spot, the longest in the middle
    for i in range(n):
        a = R.uniform(0, 6.3); s = size*(1 if i == 0 else R.uniform(.28, .74)); o = 0 if i == 0 else size*R.uniform(.12, .30)*wide; k = 0 if i == 0 else R.uniform(.25, .75); shard(P(x+math.cos(a)*o, y-math.sin(a)*o*.8, z-2-s*.12), (lean[0]+math.cos(a)*k, -lean[1]+math.sin(a)*k, 1), max(s*R.uniform(.13, .19), 1.1), s, milky)
def slab(gx, gy, top, low, keep, milky):                                      # a closed skin of ice between two heights, given on a grid
    a = np.stack([gx-OX, OY-gy, top], 2); b = np.stack([gx-OX, OY-gy, np.minimum(low, top-.4)], 2); k = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]; T, M_ = [], []; m = np.broadcast_to(milky, gx.shape)[:-1, :-1]
    def quad(p0, p1, p2, p3, q, up): T.append(np.stack([p0, p1, p2] if up else [p0, p2, p1], 1)); T.append(np.stack([p0, p2, p3] if up else [p0, p3, p2], 1)); M_.extend([q, q])
    g = lambda s: (s[:-1, :-1], s[1:, :-1], s[1:, 1:], s[:-1, 1:])            # rows go towards us, so this order looks up
    quad(*[v[k] for v in g(a)], m[k], True); quad(*[v[k] for v in g(b)], m[k], False); e = np.pad(k, 1)
    for di, dj, (c0, c1) in ((-1, 0, (0, 3)), (1, 0, (2, 1)), (0, -1, (1, 0)), (0, 1, (3, 2))): r = k & ~e[1+di:e.shape[0]-1+di, 1+dj:e.shape[1]-1+dj]; quad(g(a)[c0][r], g(a)[c1][r], g(b)[c1][r], g(b)[c0][r], m[r], True)
    t = np.concatenate(T); G.add(t, ICE, np.column_stack([np.concatenate(M_), np.zeros(len(t)), np.full(len(t), .37)]))
def blur(a, n):
    for _ in range(n): q = np.pad(a, 1, 'edge'); a = (q[1:-1, 1:-1]*2+q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:])/6
    return a
def fall(x0, y0, x1, y1, thick, step=1.5, milky=.35):                         # water that froze while it ran down a rock
    gx, gy = np.meshgrid(np.arange(x0, x1+.1, step), np.arange(y0, y1+.1, step)); s = blur(at('surface', gx, gy).astype(float), 3); t = thick(gx, gy); slab(gx, gy, s+np.maximum(t, 0), s-7, t > .25, np.clip(milky+.5*(fbm(gx*.09, gy*.05, 33)-.4), 0, 1))
def drip(x, y, z, l, r=None): r = r or .34+l*.062; q = [(0, 0), (r*.10, l*.03), (r*.42, l*.38), (r*.74, l*.74), (r, l*.97), (0, l*1.0)]; n = len(G.t); lathe(P(x, y, z-l), q, ICE, 8); G.s[n] = np.column_stack([np.full(len(G.t[n]), .2), np.zeros(len(G.t[n])), np.full(len(G.t[n]), R.random())])
def frozen_river():
    gx, gy = np.meshgrid(np.arange(150, 292, 1.6), np.arange(222, 456, 1.6)); e = river(gx, gy); z = np.vectorize(climb, otypes=[float])(gy)+.30+.25*(fbm(gx*.08, gy*.08, 21)-.5); slab(gx, gy, z, z-DEPTH-3, e > -2.5, np.clip(.80-e*.20, .04, .8))
def body(x, y, z, rx, ry, h, milky):                                          # one great block, cut by many planes whose edges have melted round: a narrow foot, steep sides, a broken point
    n, m = 120, 76; planes = [(-1.45, .10, .93), (-.42, -.10, .90), (.48, .08, .98), (1.50, .05, 1.), (2.55, -.06, .93), (3.55, .12, .98), (-2.35, -.14, .88), (-1.62, .60, 1.74), (-.35, .52, 1.55), (.95, .62, 1.86), (2.5, .50, 1.44), (3.75, .66, 1.98)]      # which way it faces (-1.57 is towards us), how much it looks up, how far out it lies
    a = np.arange(n)*2*math.pi/n; H = min(d/e for _, e, d in planes if e > .3)*.985; V, A = np.meshgrid(np.linspace(0, 1, m)**.95*H, a, indexing='ij'); f = np.sort([np.clip((d-e*V)/np.maximum(math.sqrt(1-e*e)*np.cos(A-az), .12), 0, 3) for az, e, d in planes], 0); s = np.exp(-80*f).sum(0); edge = np.exp(-((f[1]-f[0])/.030)**2); edge = np.concatenate([edge[:1], edge, edge[-1:]]); edge = np.concatenate([edge, edge[:, :1]], 1)[:-1, :-1]
    r = np.maximum(-np.log(s)/80, .012); cx, cy = np.cos(A), np.sin(A); r = r*(1+.045*(fbm(cx*2.2+9, cy*2.2+V*1.7, 3)-.5)-.018*np.abs(np.sin(A*8+3*fbm(cx*2, V+cy, 8)))**3*np.clip(1.2-V*.5, 0, 1))
    q = np.stack([x-OX+cx*r*rx-V*1.1, OY-y+cy*r*ry+V*.8, z+V*h/H], 2); lid = lambda u: np.broadcast_to(u.mean(0), u.shape); q = np.concatenate([lid(q[0])[None], q, lid(q[-1])[None]]); q = np.concatenate([q, q[:, :1]], 1); s = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]
    t = np.concatenate([np.stack([s[0], s[1], s[2]], 2), np.stack([s[0], s[2], s[3]], 2)]).reshape(-1, 3, 3); edge = np.tile(edge.ravel(), 2); G.add(t, ICE, np.column_stack([np.full(len(t), milky), edge, np.full(len(t), .61)]))
def esper_ice():
    x, y = ESPER; z = Z_SHELF; G.name('esper ice'); body(x, y+1, z-3, 28, 23, 84, .10); G.name('esper shards')
    for u, v, du, dv, r, l, m in ((-25, 4, -.34, .10, 9, 46, .25), (24, 6, .36, .14, 10, 40, .25), (-15, -14, -.20, -.12, 11, 58, .3), (19, -14, .26, -.10, 10, 52, .3), (-31, 14, -.55, .25, 6, 25, .4), (31, 15, .60, .22, 6.5, 24, .4), (-17, 21, -.32, .42, 5, 17, .45), (15, 23, .30, .50, 5, 15, .45)): shard(P(x+u, y+v, z-3), (du, -dv, 1), r, l, m)
    for t in np.arange(0, 6.28, .42): shard(P(x+math.cos(t)*R.uniform(29, 34), y+3+math.sin(t)*R.uniform(23, 27), z-1.5), (math.cos(t)*.7, -math.sin(t)*.7, 1), R.uniform(1.4, 2.8), R.uniform(5, 11), .5)
def esper_gone():                                                             # what is left when it has been taken away: a broken rim where nobody walks, crushed ice on the floor
    x, y = ESPER
    for u, v in ((-31, -34), (-22, -40), (24, -40), (33, -32), (38, -14), (-39, -26), (39, 6), (-52, -4)): cluster(x+u, y+v, Z_SHELF, R.uniform(9, 16), 4, (u*.006, v*.004), .5)
    for _ in range(46): a, d = R.uniform(0, 6.3), R.uniform(.3, 1); shard(P(x+math.cos(a)*30*d, y+math.sin(a)*22*d, Z_SHELF-.6), (R.normal(), R.normal(), .5), R.uniform(.5, 1.1), R.uniform(1., 1.9), .5)

# ---- steps and the way out
def stone_steps(x, y0, y1, zt, zb, n, half=8.):                              # treads of cut stone, worn in the middle
    d = (y1-y0)/n; h = (zt-zb)/n
    for j in range(n):
        y = y1-(j+.5)*d; z = zb+(j+.5)*h; e = -half
        while e < half-.5: f = e+R.uniform(5, 9); f = half if f > half-3.5 else f; boxes(P(x+(e+f)/2, y+R.uniform(-.12, .12), z-2.9+R.uniform(-.12, .08)), I3, ((f-e)/2-.08, d/2+.45, 3.), COBBLE, .5, R.uniform(.25, .75)); e = f
FRAME = 557                                                                 # where the first timbers of the way out stand
def way_down():                                                               # out of the cave: steps down into the rock, towards us. Rock closes over them behind the first timbers
    x, n, d = OUT_X, 16, 8.6; h = SLOPE_OUT*d; zz = lambda y: -SLOPE_OUT*(y-OUT_Y); stone_steps(x, OUT_Y, OUT_Y+n*d, 0, -n*h, n, 10.5)
    for k, y in enumerate((FRAME, FRAME+22, FRAME+46)):
        z = zz(y); th = (5., 3.6, 3.4)[k]
        for sd in (-1, 1): beam(P(x+sd*14.4, y, z-4), P(x+sd*13.6, y, z+34), th, th, up=(0, 1, 0), tone=.55-.1*k); beam(P(x+sd*13, y, z+25), P(x+sd*6, y, z+33.6), 2., 2.2, up=(0, 1, 0), tone=.4)
        beam(P(x-(21 if not k else 15), y, z+36), P(x+(21 if not k else 15), y, z+36.3), th+.4, 4.6, tone=.6-.1*k)
    for u in np.linspace(-15, 15, 7): beam(P(x+u, FRAME-2+R.uniform(-1, 1), zz(FRAME)+39.4), P(x+u+R.uniform(-.4, .4), FRAME+54, zz(FRAME+52)+38.4), 4.3, 1.4, tone=R.uniform(.3, .75))
    for sd in (-1, 1):
        for q in np.arange(3, 33, 5.1): beam(P(x+sd*17, FRAME-1, zz(FRAME-1)+q), P(x+sd*17, FRAME+56, zz(FRAME+56)+q), 1.1, 4.7, tone=R.uniform(.15, .55))
    storm_lantern(P(x-9.5, FRAME, zz(FRAME)+40.4)); lamps.append((P(x-5, FRAME-9, zz(FRAME)+49), 2.8e4))        # its lantern stands on the timber over the steps

def on_barrel(x, y, power, dx=0, dy=8): z = here(x, y); G.up = z; barrel(x, y, False); G.up = 0.; storm_lantern(P(x, y, z+13.7)); lamps.append((P(x+dx, y+dy, z+27), power))
def things():
    G.name('steps'); c, a, b, zt, zb = STAIRS[0]; stone_steps(X(c)+8, a, b, zt, zb, 10); G.name('way out'); way_down()
    G.part = 1; esper_ice(); G.part = 2; G.name('broken ice'); esper_gone(); G.part = 0
    G.name('river'); frozen_river()
    G.name('back fall'); fall(*FALLS[0]); G.name('ledge fall'); fall(*FALLS[1], 1.3); fall(*FALLS[2], 1.3, .45)
    G.name('icicles'); xs = np.r_[np.arange(172, 221, 2.7), np.arange(243, 296, 2.7)]
    for x in xs:                                                             # along the edge of the ledge
        x += R.uniform(-1, 1); ys = np.arange(236, 196, -1.); s = at('surface', np.full(len(ys), x), ys); k = np.argmax(s > Z_HALL+22)
        if s[k] > Z_HALL+22: drip(x, ys[k]+R.uniform(.5, 2.5), s[k]+R.uniform(-1, 1), R.uniform(5, 13)*(1.5 if R.random() < .3 else 1))
    G.name('crystals')
    for q in CRYSTALS: x, y, size, n, lx, ly, m = q; cluster(x, y, float(at('surface', x, y)) if at('inrock', x, y) > 3 else here(x, y), size, n, (lx, ly), m)
    G.name('barrel'); on_barrel(181, 474, 2.4e4, 4, 8); G.name('camp'); z = here(268, 424); crate(270, 420, 12, 10, 9.5, .12); storm_lantern(P(270, 420, z+9.6)); lamps.append((P(266, 428, z+18), 2.8e4)); pickaxe(P(262, 416, z), P(265, 410.5, z+16)); bucket(262, 430); rope_coil(274, 432)
    G.name('hall lantern'); on_barrel(151, 250, 2.0e4, 5, 7); shovel(P(159, 246, here(159, 246)), P(157.5, 240.5, here(159, 246)+17))
    lamps.append((P(236, 128, Z_SHELF+82), 1.8e4)); lamps.append((P(222, 222, Z_SHELF+52), 4.0e4)); lamps.append((P(292, 250, Z_HALL+22), 1.2e4)); lamps.append((P(120, 328, 42), 1.3e4))
# x, y, size, how many, leaning which way, how milky
CRYSTALS = [(311, 235, 34, 7, -.25, .2, .2), (318, 258, 20, 5, -.4, .1, .3), (166, 226, 26, 6, .2, .3, .25), (138, 270, 20, 5, .4, .1, .35), (318, 290, 22, 5, -.3, .1, .3), (99, 314, 30, 7, .35, .2, .2), (102, 340, 18, 4, .4, 0, .35), (168, 366, 26, 5, .1, .4, .3), (182, 394, 15, 4, .1, .4, .4), (264, 380, 24, 6, -.35, .25, .25), (270, 398, 14, 4, -.4, .1, .4), (177, 440, 16, 4, .4, 0, .4), (250, 462, 18, 5, -.35, .1, .35), (196, 126, 30, 6, .2, .3, .3), (270, 128, 34, 6, -.2, .3, .3), (286, 160, 22, 5, -.35, .1, .35), (180, 164, 20, 5, .35, .1, .35)]
def pit(flat_): pass

ridge = lambda x, y, k, s: np.abs(np.sin(x*k+2.4*fbm(x*.03, y*.012, s)+.5*np.sin(y*.05)))**.7
FALLS = [(180, 54, 286, 152, lambda x, y: (5+9*ridge(x+14*fbm(x*.03, y*.02, 31), y, .115+.05*smooth((x-225)/30), 5)+4*fbm(x*.2, y*.05, 8))*smooth((np.interp(y, (54, 76, 108), (15, 30, 47))+12*(fbm(x*.09, y*.06, 21)-.5)-np.abs(x-233-.10*(120-y)))/17)*smooth((y-60-10*fbm(x*.07, 0*y, 17))/26)*smooth((133+4*np.sin(x*.24)-y)/13)-.4),
         (178, 184, 226, 240, lambda x, y: (5+6*ridge(x, y, .21, 6))*smooth((21-np.abs(x-201))/9)*smooth((y-184)/10)*smooth((230-y)/8)-.4),
         (242, 194, 290, 234, lambda x, y: (3+6*ridge(x, y, .26, 7))*smooth((20-np.abs(x-266))/10)*smooth((y-194)/9)*smooth((228+2*np.sin(x*.5)-y)/7)-.4)]
# ---- where no rock may be
SOLID = [(X(87)-1.5, Y(12)-2, X(88)+1.5, Y(14.5)+1), (173, 467, 189, 481), (254, 408, 279, 436), (144, 242, 162, 257)]
TRACK = np.array([(-900., -900.)])
def blocked(x, y, z):                                                         # the tunnel itself, and all that would hide its first steps from us
    f = -SLOPE_OUT*(y-OUT_Y); a = np.abs(x-OUT_X); return (a < 11.4+6.4*(y > FRAME-4)) & (y > OUT_Y-2) & (y < FRAME+60) & (z > f-1) & (z < f+np.where(y > FRAME-4, 40, 46)) | (a < 14) & (y > OUT_Y-2) & (y < 700) & (z > np.maximum(f, (.669*y-370)/.743))
def door_stones(FAMS):                                                        # rock over the timbers of the way out, joined to the rock on both sides
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; n = 0
    for x0, y0, x1, y1, f in FALLS:                                           # the rock under a frozen fall stays inside it
        for t in BIG.t:
            c = t.mean((0, 1)); x, y = c[0]+OX, OY-c[1]
            if x0 < x < x1 and y0 < y < y1 and f(x, y) > 1.5: a = t.reshape(-1, 3); d = float((a[:, 2]-at('surface', a[:, 0]+OX, OY-a[:, 1])).max())-f(x, y)*.7; t[..., 2] -= max(d, 0); n += d > 0
    print('stones pressed into the ice', n)
    top = lambda x, y: float(at('surface', x, y))                             # the fall behind the esper comes out from between stones
    for u in np.arange(-44, 45, 7.):
        for k in range(3):
            x, y = 236+u+R.uniform(-2, 2), 53+abs(u)*.55+k*6-3+R.uniform(-2, 2)
            if k < 2 or abs(u) > 24: BIG.put(low[R.integers(0, 30)], P(x, y, top(x, y)+7-2*k), R.uniform(7, 11), .2)
    for sd in (-1, 1):                                                        # and beside the steps, from where they begin
        for y in np.arange(489, FRAME+8, 6.2):
            for q in range(5):
                z = -SLOPE_OUT*(y-OUT_Y)*.35-3+q*9.5; r = R.uniform(5.4, 7.4)
                if z < min(6+.45*(y-489), 30): BIG.put(low[R.integers(0, 30)], P(OUT_X+sd*(19.5+q*2.2+R.uniform(0, 2)), y+R.uniform(-1.2, 1.2)+q, z), r, .1)
                if q < 4 and y > 500: BIG.put(low[R.integers(0, 30)], P(OUT_X+sd*(18.6+R.uniform(0, 1.2)), y, -SLOPE_OUT*(y-OUT_Y)-3+q*8.5), r*.9, .1)
    for k in range(11):
        for y in np.arange(FRAME+11+k*6, 660, 7.5):
            for u in np.arange(-34, 35, 7.5):
                z = -SLOPE_OUT*(y-OUT_Y)+41+k*7
                if z > 22 or z < -80: continue
                r = R.uniform(5.2, 7.6); BIG.put(low[R.integers(0, 30)], P(OUT_X+u+R.uniform(-1.6, 1.6), y+R.uniform(-1.6, 1.6), z), r, .1)
ICES = ('esper ice', 'esper shards', 'broken ice', 'river', 'back fall', 'ledge fall', 'icicles', 'crystals'); SMOOTH, EASY = {'esper ice', 'river', 'back fall', 'ledge fall', 'icicles'}, set(ICES) | {'frost'}      # rounded ice; what rock may touch
MATES = [{a, b} for a in ICES for b in ICES+('rocks', 'footing', 'frost', 'steps')]+[{'frost', 'rocks'}, {'frost', 'steps'}, {'footing', 'rocks'}, {'way out', 'rocks'}]
MOVES = {'esper ice', 'esper shards'}                                                        # it is gone when somebody walks there
CAST = [('esper', 87, 10, 0), ('armor_up', 87, 15, 0), ('armor_up', 85, 17, 0), ('armor_up', 89, 17, 0), ('terra_up', 86, 23, 0), ('locke_front', 81, 20, 0), ('terra_front', 86, 27, 0), ('locke_front', 86, 30, 0)]
SHAFT, COLD, CLEAR = (*P(150, 60, 330), 1.25e5, *P(232, 172, Z_SHELF), math.radians(17)), 4, .45      # a pale beam that falls on the esper from a crack far above
