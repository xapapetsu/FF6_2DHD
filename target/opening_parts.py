"""What only stands in the place of the opening (Map_40037): the town on its terraces across the valley, the wall of rock behind it, and mountains further away.  town_scene.py loads this when PLACE=opening."""
import summit_parts as S
from summit_parts import *
from mine_kit import I3
import battle_street as B
import opening_levels as L, town_kit
def know(g):
    S.know(g); globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__}); S.HOUSES_, S.lamps_ = HOUSES_, []; wilds.NEEDLES = S.NEEDLES = 14
gate = None; HOUSES_ = L.town(); smooth_ = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def turned(first, mid, angle, scale):                                         # what was built since `first` gets smaller and turns around a point
    c, s = math.cos(angle)*scale, math.sin(angle)*scale; m = np.array([(c, s, 0), (-s, c, 0), (0, 0, scale)]); mid = np.asarray(mid, float)
    for i in range(first, len(G.t)): G.t[i] = ((G.t[i]-mid)@m+mid).astype(np.float32)
def shed(x, b, z, w, h):                                                       # a lean-to of boards
    f = Face(P(x-w/2, b, z), P(x+w/2, b, z)); B.boards(f, 0, w, 0, h, tone=(.2, .5)); slope(P(x-w/2, b+1, z+h), P(x+w/2, b+1, z+h), P(x-w/2, b-14, z+h+9), P(x+w/2, b-14, z+h+9), seed=R.uniform(0, 99), snow=.75, icicles=False)
def houses():
    town_kit.ROOF = 2.3
    for i, (x0, y0, x1, y1, z) in enumerate(HOUSES_):
        reseed(1700+i); first = len(G.t); mid = P((x0+x1)/2, (y0+y1)/2, z); k = L.SCALE; w, d = (x1-x0)/k, (y1-y0)/k; X, Y = mid[0], mid[1]; tall = R.random(); n = max(2, int(w/25)); at_ = [(j+.5)*w/n for j in range(n)]
        walls = (R.uniform(30, 35), R.uniform(58, 66)) if tall < .72 else (R.uniform(30, 34), R.uniform(58, 62), R.uniform(84, 92)) if tall < .84 else (R.uniform(34, 40),); awake = R.random() < .55; lit = lambda: bool(awake and R.random() < .5)
        rows_ = [(u, 9+(walls[k_-1] if k_ else 0), lit()) for k_ in range(len(walls)) for u in at_]; B.cottage(X-w/2, X+w/2, Y-d/2, d, z, walls, 'gable' if R.random() < .52 else 'eaves', rows_, ang=R.uniform(41, 47))
        if R.random() < .5: chimney(X+OX+R.uniform(-.3, .3)*w, OY-Y-6, z+walls[-1]+6, z+walls[-1]+w*.44)
        turned(first, mid, R.normal(0, .11), k)
        if R.random() < .20: shed(x1+R.uniform(-4, 12), y1+4, z, R.uniform(18, 26), R.uniform(15, 19))
def trestle(x0, x1, y, z, deep=14):                                            # a wooden way on posts from one terrace to the next, as the town has them everywhere
    planks(x0, y-deep/2, x1, y+deep/2, z, 'y'); n = max(1, round((x1-x0)/30)); xs = np.linspace(x0+3, x1-3, n+1)
    for v in (y-deep/2+1.5, y+deep/2-1.5):
        beam(P(x0, v, z-2.6), P(x1, v, z-2.6), 2.2, 2.6, tone=.35)
        for x in xs: beam(P(x, v, surf_(x, v)-5), P(x, v, z-1), 2.6, 2.6, up=(0, 1, 0), tone=R.uniform(.25, .5))
    for a, b in zip(xs, xs[1:]):
        g = max(surf_(a, y+deep/2), surf_(b, y+deep/2)); lo, hi = max(g, z-34)+3, z-4
        if hi-lo > 9: beam(P(a, y+deep/2, lo), P(b, y+deep/2, hi), 1.8, 1.8, up=(0, 1, 0), tone=.3), beam(P(b, y+deep/2, lo), P(a, y+deep/2, hi), 1.8, 1.8, up=(0, 1, 0), tone=.3)
    B.railing(P(x0+1, y+deep/2-1, z), P(x1-1, y+deep/2-1, z), step=6.2, high=13, posts=30.)
# ---- the wall of rock.  A sheet that stands upright: for every place along it and every height it knows how far the rock comes forward
MESAS = [(-250, 130, 196), (-20, 92, 142), (170, 104, 206), (352, 74, 158), (520, 98, 214), (668, 60, 168), (820, 100, 232), (1010, 96, 178), (1190, 110, 210)]      # middle, half width, height of the top
BASE = -646                                                                    # where it stands (on the map: y)
MINES = [(262, 26), (566, 24), (748, 28)]                                      # mine doors at its foot: x, half width
def wall_top(x):
    t = np.full(np.shape(x), -40.); r = 20*(fbm(x*.017, x*0+3, 301)-.5)+8*(fbm(x*.10, x*0+5, 302)-.5)
    for c, w, h in MESAS: u = np.abs(x-c)/w; t = np.maximum(t, h-24*np.clip(u, 0, 1)**2.4-210*np.clip(u-.86, 0, 9)**1.2)
    return np.maximum(t, 62)+r
ledge_ = []
def wall_out(x, z):                                                            # how far the rock comes forward (towards the south)
    q = np.zeros(np.broadcast(x, z).shape)-96.
    for i, (c, w, h) in enumerate(MESAS): u = (x-c)/w+.10*(fbm(x*.02+i, z*.02, 310)-.5); q = np.maximum(q, 22*math.sin(i*2.1)-46*np.abs(u)**2.6-150*np.clip(np.abs(u)-.92, 0, 1))
    crease = np.abs(fbm(x*.034, z*.0052, 311, 4)-.5)*2; fine = np.abs(fbm(x*.085, z*.013, 317, 3)-.5)*2; q = q+38*(fbm(x*.017, z*.006, 312)-.5)+24*np.minimum(crease*3.4, 1)-24+9*np.minimum(fine*3.2, 1)-9                     # upright creases
    step = z/31+3.4*fbm(x*.0085, z*.010, 313); k = np.floor(step); fr = step-k; wide = np.clip((fbm(x*.013+k*7.3, k*3.1, 318)-.44)/.16, 0, 1); q = q-.13*np.maximum(z, 0)-12*wide*np.clip(1-fr*7, 0, 1)-3.*k*.5          # courses here and there: a ledge, and a face that stands back above it
    ledge_[:] = [wide*np.clip(1.25-fr*7, 0, 1) if np.ndim(wide) else 0.]; return q+7*(fbm(x*.075, z*.055, 315)-.5)+3*(fbm(x*.21, z*.16, 316)-.5)
def rock_wall():
    G.name('rock wall'); xs = np.arange(-330, 1170, 3.1); T = wall_top(xs); n = 86; v = np.linspace(0, 1, n)[:, None]; foot = np.array([surf_(a, BASE+14) for a in xs])-26; Z = foot+(T-foot)*v; X = np.broadcast_to(xs, Z.shape); Y = BASE+wall_out(X, Z); shelf_ = ledge_[0]
    for x, w in MINES: k = (np.abs(X-x) < w*.62) & (Z < surf_(x, BASE+16)+36); Y[k] -= 34                      # a hole for the mine
    back = np.linspace(0, 1, 26)[1:, None]; cap = Z[-1:]+18*np.sqrt(back)+16*(fbm(np.broadcast_to(xs, (25, len(xs)))*.03, back*4, 320)-.5)*back-46*back**3; X = np.concatenate([X, np.broadcast_to(xs, cap.shape)]); Y = np.concatenate([Y, Y[-1:]-150*back]); Z = np.concatenate([Z, cap]); q = np.stack([X-OX, OY-Y, Z], 2)
    nrm = np.cross(q[:-1, 1:]-q[:-1, :-1], q[1:, :-1]-q[:-1, :-1]); up = np.abs(nrm[..., 2])/np.maximum(np.linalg.norm(nrm, axis=2), 1e-6); lies = np.zeros(up.shape, bool); lies[:n-1] = (shelf_[:-1, :-1] > .35) & (up[:n-1] > .18) | (up[:n-1] > .86); lies[n-1:] = True; tone = np.clip(.78+.7*(fbm(X[:-1, :-1]*.011, Z[:-1, :-1]*.02, 322)-.5)+.25*(fbm(X[:-1, :-1]*.05, Z[:-1, :-1]*.012, 323)-.5), 0, 1)
    a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]
    for on, kind in ((~lies, STONE), (lies, SNOW)): t = np.concatenate([np.stack([a, b, c], 2)[on], np.stack([a, c, d], 2)[on]]); s = np.tile(tone[on] if kind == STONE else np.full(on.sum(), .6), 2); G.add(t, kind, np.column_stack([s, np.full(len(t), .15), np.full(len(t), .5)]))
    G.name('mines')
    for x, w in MINES:                                                         # timber round each hole, and light from inside
        z = surf_(x, BASE+16); y = BASE+float(wall_out(np.array(float(x)), np.array(z+20.)))+7; h = 33
        for sd in (-1, 1): beam(P(x+sd*w*.62, y, z-6), P(x+sd*w*.56, y, z+h), 4.6, 4.6, up=(0, 1, 0), tone=.45)
        beam(P(x-w*.8, y, z+h+2), P(x+w*.8, y, z+h+2), 5, 5.4, tone=.5); pad(P(x, y, z+h+4.6), w*.7, 2.4, 2.2); lantern(P(x+w*.3, y+1, z+h-7), 0., 3.); lamps.pop(); lamps.append((P(x, y-11, z+20), 6.5e4))
def far_mountains():                                                           # the next range, pale in the distance
    G.name('far mountains'); xs = np.arange(-520, 1360, 9.); r = lambda k, s: 1-2*np.abs(fbm(xs*k, xs*0+s, s)-.5); T = 150+72*r(.0046, 331)+70*(fbm(xs*.012, xs*0, 332)-.5)+34*(fbm(xs*.05, xs*0, 333, 4)-.5); v = np.linspace(0, 1, 34)[:, None]; Z = -40+(T+40)*v; X = np.broadcast_to(xs, Z.shape)
    Y = -1080-(1-v)*-120+60*(fbm(X*.012, Z*.010, 334)-.5)-90*v+34*np.abs(fbm(X*.035, Z*.012, 335)-.5); q = np.stack([X-OX, OY-Y, Z], 2); a, b, c, d = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; on = fbm(X[:-1, :-1]*.03, Z[:-1, :-1]*.05, 336)+.35*v[:-1] < .80
    for k, kind in ((on, STONE), (~on, SNOW)): t = np.concatenate([np.stack([a, b, c], 2)[k], np.stack([a, c, d], 2)[k]]); G.add(t, kind, (.4, .1, .5))
def street_lights():                                                           # lanterns on posts along the lanes, and light that falls out of the windows onto the snow
    G.name('street lights')
    for x, y in LIGHTS: z = surf_(x, y); beam(P(x, y, z-3), P(x, y, z+30), 2.4, 2.4, tone=.5); lantern(P(x, y+2.6, z+27), 6.2e4, 2.)
LIGHTS = [(128, -455), (212, -330), (330, -500), (392, -392), (468, -300), (520, -470), (640, -372), (700, -520), (806, -420), (900, -330), (60, -350), (470, -150), (610, -200), (330, -210), (440, 40)]
def things():
    reseed(5); S.bridge(); G.name('lantern'); x, y = 583, 313; z = surf_(x, y); beam(P(x, y, z-4), P(x, y, z+36), 2.3, 2.3, tone=.6); beam(P(x+2, y+.1, z+33), P(x-11, y+.1, z+33.6), 1.7, 1.9, tone=.6); beam(P(x, y, z+25), P(x-7, y, z+32.4), 1.3, 1.3, tone=.4); lantern(P(x-9, y, z+25.8), 2.4e4, 3.4); pad(P(x, y, z-.4), 3.6, 3.2, 1.2)
    G.name('branch'); wilds.branch(276, 249)
    G.name('town'); houses(); reseed(6); street_lights(); G.name('trestles')
    for x0, x1, y, up in ((36, 128, -405, 30), (232, 330, -452, 26), (560, 664, -430, 30), (690, 800, -300, 26), (120, 214, -262, 24), (842, 940, -470, 26)): trestle(x0, x1, y, max(surf_(x0, y-8), surf_(x1, y-8))+up*.4)
    rock_wall(); far_mountains(); G.name('firs'); S.forest(12)
