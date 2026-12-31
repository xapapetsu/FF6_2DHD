"""What only stands on the summit above the Narshe Cliffs.  town_scene.py loads this when PLACE=summit."""
from town_kit import *
from mine_kit import I3, hang, rope, rope_coil
from mine_ice import ICE, shard, cluster
from wilds import *
import snow_ways, wilds
from summit_levels import town as L_town
def know(g): wilds.know(g); globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__})                                                                # everything town_scene.py can do
wilds.NEEDLES = 14                                                            # material 15 is the ice here
gate = None
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
def drip(p, l, kind=SNOW): r = .26+l*.055; lathe(np.asarray(p, float)-(0, 0, l), [(.03, 0), (r*.5, l*.45), (r, l*.94), (0, l)], kind, 6, tone=.95)
def bridge():                                                                 # two long logs with boards across, tied up with ropes between crossed poles
    z, x0, x1, ya, yb = TOP, 380, 532, 321, 335; G.name('bridge'); planks(x0, ya, x1, yb, z, 'y')
    for y in (ya+2.2, yb-2.2): lathe(P(x0-3, y, z-3.6), [(0, 0), (2.1, 0), (2.2, .5), (1.9, x1-x0+5.5), (0, x1-x0+6)], WOOD, 12, (1, 0, 0), .3)
    for x in np.arange(x0+9, x1-4, 21.): [beam(P(x+a, ya+2.2+b, z-3.6), P(x+a, yb-2.2-b, z-3.6), 1.1, 1.3, tone=.35) for a, b in ((0, 0),)]; [lathe(P(x+1.8, y, z-3.6), [(2.15, -.7), (2.5, -.6), (2.5, .6), (2.15, .7)], PLASTER, 12, (1, 0, 0), .35) for y in (ya+2.2, yb-2.2)]                # crossbars, bound on with rope
    for y in (ya+2.2, yb-2.2):                                                # struts against the rock on both sides
        for xe, sd in ((x0, 1), (x1, -1)):
            xs = np.arange(xe, xe+sd*30, sd*.5); k = np.argmax(at('surface', xs, np.full(len(xs), y)) < z-40); x = xs[k]-sd*3; beam(P(x, y, z-40), P(xe+sd*40, y, z-5), 2.4, 2.6, tone=.35)
    ends = (386, 456, 526)
    for y, sd in ((ya-3.4, -1), (yb+3.6, 1)):
        tall = 30 if sd < 0 else 15; tops = []
        for x in ends:
            if sd < 0:
                for a in (-1, 1): beam(P(x+a*4.6, y, z-13), P(x-a*3.2, y, z+tall+2), 2., 2., up=(0, 1, 0), tone=.5)
                lathe(P(x, y+1.3, z+tall*.60), [(0, -2.2), (2.6, -2.2), (2.6, 2.2), (0, 2.2)], PLASTER, 12, tone=.4); pad(P(x-3.2, y, z+tall+2.6), 1.4, 1.2, 1.), pad(P(x+3.2, y, z+tall+2.6), 1.4, 1.2, 1.); tops.append((x, z+tall*.60+1))
            else: beam(P(x, y, z-13), P(x, y, z+tall), 2.2, 2.2, tone=.5); pad(P(x, y, z+tall), 1.5, 1.5, 1.); tops.append((x, z+tall-2))
        for (xa, za), (xb, zb) in zip(tops, tops[1:]):
            rope(P(xa, y, za), P(xb, y, zb), 5. if sd < 0 else 3.4, .8, 12)
            if sd < 0: rope(P(xa, y+.4, z+7), P(xb, y+.4, z+7), 1.6, .6, 10)
            for t in np.linspace(.12, .88, 7): x = xa+(xb-xa)*t; sag = (5. if sd < 0 else 3.4)*4*t*(1-t); beam(P(x, y, za-sag), P(x+R.uniform(-1, 1), y-sd*1.4, z-1), .42, .42, PLASTER, tone=.4)
        for x, e, (xa, za) in ((x0-19, -1, tops[0]), (x1+19, 1, tops[-1])): g = surf_(x, y); rope(P(xa, y, za), P(x, y+sd*2, g+.6), .8, .8, 6); beam(P(x, y+sd*2, g-4), P(x-e*.6, y+sd*2, g+3.4), 1.6, 1.6, tone=.4)
    for _ in range(26): x = R.uniform(x0+2, x1-2); s = R.choice((-1, 1)); w = R.uniform(1.4, 4.2); pad(P(x, (ya+1.6 if s < 0 else yb-1.6)+R.uniform(-.4, .6), z-.05), w, R.uniform(.7, 1.5), R.uniform(.4, .85), .2)
    for x in np.arange(x0+8, x1-6, 1.5):
        if fbm(np.array(x*.09), np.array(3.), 60) > .5: drip(P(x+R.uniform(-.5, .5), yb-2.2+1.4, z-5.2), R.uniform(1.4, 5.5)*(1.6 if R.random() < .2 else 1))
def body(x, y, z, rx, ry, h, milky):                                          # one great block, cut by many planes whose edges have melted round: the same as in the cave of map 324
    n, m = 216, 136; planes = [(-1.45, .10, .93), (-.42, -.10, .90), (.48, .08, .98), (1.50, .05, 1.), (2.55, -.06, .93), (3.55, .12, .98), (-2.35, -.14, .88), (-1.62, .60, 1.74), (-.35, .52, 1.55), (.95, .62, 1.86), (2.5, .50, 1.44), (3.75, .66, 1.98)]
    a = np.arange(n)*2*math.pi/n; H = min(d/e for _, e, d in planes if e > .3)*.985; V, A = np.meshgrid(np.linspace(0, 1, m)**.95*H, a, indexing='ij'); f = np.sort([np.clip((d-e*V)/np.maximum(math.sqrt(1-e*e)*np.cos(A-az), .12), 0, 3) for az, e, d in planes], 0); s = np.exp(-80*f).sum(0); edge = np.exp(-((f[1]-f[0])/.030)**2); edge = np.concatenate([edge[:1], edge, edge[-1:]]); edge = np.concatenate([edge, edge[:, :1]], 1)[:-1, :-1]
    r = np.maximum(-np.log(s)/80, .012); cx, cy = np.cos(A), np.sin(A); r = r*(1+.045*(fbm(cx*2.2+9, cy*2.2+V*1.7, 3)-.5)-.018*np.abs(np.sin(A*8+3*fbm(cx*2, V+cy, 8)))**3*np.clip(1.2-V*.5, 0, 1))
    q = np.stack([x-OX+cx*r*rx-V*1.1, OY-y+cy*r*ry+V*.8, z+V*h/H], 2); lid = lambda u: np.broadcast_to(u.mean(0), u.shape); q = np.concatenate([lid(q[0])[None], q, lid(q[-1])[None]]); q = np.concatenate([q, q[:, :1]], 1); s = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]
    t = np.concatenate([np.stack([s[0], s[1], s[2]], 2), np.stack([s[0], s[2], s[3]], 2)]).reshape(-1, 3, 3); edge = np.tile(edge.ravel(), 2); G.add(t, ICE, np.column_stack([np.full(len(t), milky), edge, np.full(len(t), .61)]))
def esper_ice():
    x, y = ESPER; z = surf_(x, y); G.name('esper ice'); body(x, y+1.5, z-3, 26, 23, 80, .10); G.name('esper shards'); s = .88
    for u, v, du, dv, r, l, m in ((-24, 4, -.24, .10, 8, 46, .25), (24, 6, .26, .14, 8.5, 40, .25), (-15, -14, -.20, -.12, 11, 58, .3), (19, -14, .26, -.10, 10, 52, .3), (-28, 14, -.25, .25, 5, 25, .4), (28, 15, .28, .22, 5.5, 24, .4), (-17, 23, -.22, .22, 5, 17, .45), (15, 24, .20, .20, 5, 15, .45)): shard(P(x+u*s, y+v*s, z-3), (du, -dv, 1), r*s, l*s, m)
    for t in np.arange(0, 6.28, .42): shard(P(x+math.cos(t)*R.uniform(23, 25.5), y+1+math.sin(t)*R.uniform(21, 23), z-1.5), (math.cos(t)*.3, -math.sin(t)*.3, 1), R.uniform(1.2, 2.2), R.uniform(4, 9), .5)
def esper_gone():                                                             # what is left when it is gone: crushed ice in the snow
    x, y = ESPER; z = surf_(x, y)
    for _ in range(60): a, d = R.uniform(0, 6.3), R.uniform(.3, 1); shard(P(x+math.cos(a)*24*d, y+math.sin(a)*20*d, z-.6), (R.normal(), R.normal(), .5), R.uniform(.4, .9), R.uniform(.9, 1.6), .5)
def narshe():                                                                 # the town in the valley: the houses of the battle in its street, seen from above
    import battle_street as S
    for i, (x0, y0, x1, y1, z) in enumerate(L_town()):
        reseed(900+i); w = x1-x0; n = max(2, int(w/26)); at_ = [(j+.5)*w/n for j in range(n)]; kind = 'gable' if R.random() < .45 else 'eaves'; walls = (R.uniform(31, 36), R.uniform(60, 70)); S.cottage(x0-OX, x1-OX, OY-y1, y1-y0, z, walls, kind, [(u, 9, R.random() < .30) for u in at_]+[(u, walls[0]+8, R.random() < .24) for u in at_], R.uniform(40, 46))
        if R.random() < .6: chimney(R.uniform(x0+16, x1-16), (y0+y1)/2-6, z+walls[1]+6, z+walls[1]+w*.42)
    for x, y in lamps_: z = surf_(x, y); beam(P(x, y, z-3), P(x, y, z+38), 2.6, 2.6, tone=.5); lantern(P(x, y+3, z+34), 5.2e4, 2.)
HOUSES_ = [] if os.environ.get('PLACE') == 'opening' else L_town(); lamps_ = [(248, -36), (430, -20), (590, -112), (352, -196), (736, -20), (120, -128)]
def forest(seed=9):                                                           # far below, half lost in the haze, and a few on the shoulders
    reseed(seed); W = np.array([(x*16+8, y*16+8, TOP if on_bridge(x, y) else snow_ways.height(q, y, y*16+8)) for (x, y), q in snow_ways.load(FILE).items()], float); X0, Y0, X1, Y1 = AREA; put = []
    for _ in range(9000):
        x, y = R.uniform(X0+20, X1-20), R.uniform(Y0+40, Y1-20); far = float(at('offall', x, y)); z = surf_(x, y)
        if far < 24 or far > 420 or at('rock', x, y) or any(a-22 < x < c+22 and b-14 < y < e+34 for a, b, c, e, _ in HOUSES_) or any(math.hypot(x-a, y-b) < 36 for a, b in lamps_) or any(a < x < c and b < y < e for a, b, c, e in globals().get('TREELESS', ())): continue
        thick = float(fbm(np.array(x*.0095), np.array(y*.011), 210))
        if R.random() > (thick-.36)*(2.2 if z > -90 else 1.2): continue
        h = (40+58*R.random()**1.2)*(1 if z < -60 else .62); r = h*.2
        if any((x-a)**2+(y-b)**2 < (r*.6+c*.6)**2 for a, b, c in put) or any(at('rock', x+math.cos(a)*r*1.2, y+math.sin(a)*r*1.2) or at('rock', x+math.cos(a)*r*2, y+math.sin(a)*r*2) for a in np.arange(8)*math.pi/4) or hides(x, y, h, W): continue
        put.append((x, y, r)); fir(P(x, y, z-1), h, R.uniform(.5, .8))
    planted(); print('firs', len(put))
def things():
    reseed(5); bridge(); G.name('lantern'); x, y = 583, 313; z = surf_(x, y); beam(P(x, y, z-4), P(x, y, z+36), 2.3, 2.3, tone=.6); beam(P(x+2, y+.1, z+33), P(x-11, y+.1, z+33.6), 1.7, 1.9, tone=.6); beam(P(x, y, z+25), P(x-7, y, z+32.4), 1.3, 1.3, tone=.4); lantern(P(x-9, y, z+25.8), 2.4e4, 3.4); pad(P(x, y, z-.4), 3.6, 3.2, 1.8, .2)
    G.part = 1; esper_ice(); G.part = 2; G.name('broken ice'); esper_gone(); G.part = 0
    G.name('crystals')
    for x, y, size, n, lx, ly in ((248, 222, 17, 5, .3, .1),): cluster(x, y, surf_(x, y), size, n, (lx, ly), .3)
    G.name('town'); narshe(); G.name('firs'); forest()
