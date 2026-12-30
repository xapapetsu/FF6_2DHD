"""What stands in the first Narshe mine (map 317): the door to the town, the tub, crates, tools, both chests, the floor that breaks.  mine_scene.py loads this."""
from mine_kit import *; from mine_place import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def portal():                                                                                                       # the way in from the town, seen from inside: timber, boards, snow that blew in, the pale night behind
    Q = lambda u, v, z: P(*door_xy(u, v), z); w, h = DOOR_W/2, DOOR_H; R3, O3 = unit(Q(1, 0, 0)-Q(0, 0, 0)), unit(Q(0, -1, 0)-Q(0, 0, 0)); ax = np.stack([R3, O3, (0, 0, 1.)])
    for k, v in enumerate((0, -13, -29, -46)):
        t, q = (.62, .5, .4, .3)[k], 3.8 if k < 1 else 3.2; e = 0 if k < 1 else -1.
        for sd in (-1, 1): beam(Q(sd*(w+2.3+e), v, -2), Q(sd*(w+1.2+e), v, h-.4), q, q, up=O3, tone=t+R.uniform(-.06, .06))
        beam(Q(-w-(6.5 if k < 1 else 1.5), v+.2, h+1.6), Q(w+(6.5 if k < 1 else 1.5), v+.2, h+1.6+R.uniform(-.5, .5)), 4.2, 4.4 if k < 1 else 3, tone=t+.06)
        if not k: [(beam(Q(sd*(w+.7), v, h-9.5), Q(sd*(w-6.5), v, h-.3), 2.1, 2.3, up=O3, tone=.45), boxes(Q(sd*(w+2.4), v, .5), ax, (3.1, 3.1, 1.4), COBBLE, .4), [boxes(Q(sd*(w+1.3)+a, v+2.3, h+1.6+b), ax, (.45, .3, .45), IRON, .1, .8) for a, b in ((-1, -1), (1, 1))]) for sd in (-1, 1)]
    for sd in (-1, 1):
        for v0, v1 in ((-1.6, -14.5), (-13.5, -30), (-28.5, -47)):
            for z in np.arange(2.6, h-1, 5.1): beam(Q(sd*(w+4.1), v0+R.uniform(-.6, .6), z), Q(sd*(w+4.0), v1+R.uniform(-.6, .6), z+R.uniform(-.4, .4)), 1.1, 4.7, tone=R.uniform(.15, .55))
    for u in np.linspace(-w-3, w+3, 8): beam(Q(u, 3.4+R.uniform(-1, 1), h+4.6), Q(u+R.uniform(-.5, .5), -48, h+4.8), 3.8*R.uniform(.88, 1.02), 1.4, tone=R.uniform(.3, .75))
    x, y = np.meshgrid(np.linspace(-w-2, w+2, 22), np.linspace(-74, -9, 44)); t = np.clip((-14-y)/50, 0, 1); z = -.6+t**1.6*9+1.5*t*fbm(x*.13+9, y*.13+9, 7)+.9*(fbm(x*.21, y*.21, 5)-.32)*np.clip((-y-6)/12, 0, 1)*2.2; q = np.array([[Q(a, b, c) for a, b, c in zip(*r)] for r in zip(x, y, z)]); sheet(q[::-1], SNOW)
    for u, v, r, k in ((-7, -6, 3.6, .9), (4, -8.5, 5, 1.), (8.6, -3.5, 2.6, .8), (-2, -2.5, 2.4, .5), (-9.2, 1.2, 1.7, .5)): pad(Q(u, v, -.05), r, r*.7, k, .3, ax)
    hang(Q(-w-10.4, 2.6, 26), 3.3e4, 6.4); beam(Q(-w-5, .6, h+1.6), Q(-w-12, 2.8, h+1.4), 1.7, 1.8, tone=.5)

# ---- things for work: rails, a tub of coal, barrels, crates, tools, chests
def chest(c, r, shut, open_): x, y = X(c)+(8 if r < 32 else 4.6), Y(r)+7; strongbox(x, y, float(ground(region(c, r), x, y)), shut, open_)

def things():
    G.name('stairs'); [stairs(*q) for q in STAIRS]
    for i, q in enumerate(BRIDGES): G.name('bridge %d' % (i+1)); bridge(*q, gaps=[(X(56)-q[0]-3.6, X(57)-q[0]+3.6, 1)] if i == 1 else ())
    for i, q in enumerate(SETS):
        G.name('timber %d' % (i+1)); timber_set(*q); x, y, w, h = q; z = here(x, y)
        if i < 2: hang(P(x+w/2+11.4, y+1.4, z+h-6.4), (3.9e4, 2.1e4)[i], 4.6); beam(P(x+w/2+5, y+.4, z+h+1.9), P(x+w/2+13, y+1.4, z+h+1.7), 1.7, 1.8, tone=.5)
    for i, (c, r, z) in enumerate(EXITS): G.name('way out %d' % (i+1)); way_out(c, r, z, (0, 3.6e4)[i])
    G.name('door'); portal(); G.name('rails'); track(RAILS); G.name('tub'); tub(*CART)
    G.name('posts'); post(514, 516, -1, 4.6e4); post(389, 402, 1, 4.6e4); post(322, 136, 1, 5.2e4)
    def on_barrel(x, y, power, dx=0, dy=8): G.up = here(x, y); barrel(x, y, False); G.up = 0.; storm_lantern(P(x, y, here(x, y)+13.7)); lamps.append((P(x+dx, y+dy, here(x, y)+22), power))
    G.name('barrels'); on_barrel(591, 776, 2.6e4, 1, 9); G.up = here(306, 137); barrel(306, 137, False); G.up = 0.; G.name('crates'); crate(698, 868, 13, 10, 10, .14); crate(709, 872, 8, 7, 7, -.5); crate(697.5, 867.5, 9, 7.5, 6.5, -.22, 10.1); crate(619, 695, 12, 10, 9, -.2); rope_coil(619.5, 694.6, 9.1); bucket(623, 704); crate(338, 136, 11, 9, 9, .12)
    G.name('tools'); z = here(370, 405); pickaxe(P(366, 408, z), P(362, 400.5, z+16)); shovel(P(374, 408.5, z), P(376, 400.5, z+17)); coal_heap(414, 405, 7.5, 60); bucket(402, 408)
    for i, q in enumerate(CHESTS): G.name('chest %d' % (i+1)); chest(*q, 2*i+1, 2*i+2)

def pit(flat_):                                                                                                       # under the floor that breaks: walls of stone down into the dark, and loose slabs at the edge once it has gone
    G.name('pit'); x0, y0, a, b = HOLE; z = here(x0, y0); q = Pile(); fam = [stone(t, False) for t in (.9, 1.2, 1.5) for _ in range(8)]
    for t in np.arange(0, 2*math.pi, .24):
        top = z-1.7+0.; k = 1+.12*math.sin(3*t+1)+.08*math.sin(7*t)
        while top > z-104:
            r = R.uniform(5, 8); o = r*.72-(z-top)*.05+R.uniform(-.8, .8); st = fam[R.integers(0, len(fam))]; q.put(st, P(x0+math.cos(t)*(a*k+o), y0+math.sin(t)*(b*k+o), top-np.ptp(st[0][..., 2])*r-R.uniform(0, .5)), r, .06); top -= R.uniform(5, 8)
    [G.add(*v) for v in zip(q.t, q.k, q.s)]; u, v = np.meshgrid(np.linspace(x0-46, x0+46, 12), np.linspace(y0-38, y0+38, 10)); sheet(np.stack([u-OX, OY-v, 0*u+z-106], 2), STONE, None, .1); q = Pile()
    for t in np.linspace(0, 2*math.pi, 15)[:-1]: t += R.uniform(-.15, .15); k = 1.03+.12*math.sin(3*t+1)+.08*math.sin(7*t); q.put(flat_[R.integers(0, len(flat_))], P(x0+math.cos(t)*a*k, y0+math.sin(t)*b*k, z-R.uniform(1.4, 2.6)), R.uniform(2.6, 4.2), .55, COBBLE)
    G.part = 6; [G.add(*v) for v in zip(q.t, q.k, q.s)]; G.part = 0

# ---- where no rock may be
SOLID = [(X(c)-3, a-1, X(c)+19, b+1) for c, a, b, *_ in STAIRS]+[(589-7, 776-7, 589+9, 776+7), (CART[0]-13, CART[1]-9, CART[0]+13, CART[1]+9), (691, 861, 714, 877), (611, 688, 628, 708), (508, 512, 517, 520), (384, 398, 400, 406), (358, 398, 422, 411), (298, 129, 345, 142)]+[(X(c)-9, Y(r)+1, X(c)-4, Y(r)+12) for c, r, _ in EXITS]+[(X(c)+20, Y(r)+1, X(c)+25, Y(r)+12) for c, r, _ in EXITS]+[(x+sd*(w/2+2.5)-3, y-3, x+sd*(w/2+2.5)+3, y+3) for x, y, w, h in SETS for sd in (-1, 1)]+[(X(c)+1, Y(r)+1, X(c)+15, Y(r)+13) for c, r in CHESTS]
TRACK = curve(RAILS)
def in_mouth(x, y, z):                                                                                              # no rock in the tunnel to the town
    u, v = door_uv(x, y); return (np.abs(u) < DOOR_W/2+4.6) & (v < 5) & (v > -DOOR_DEEP) & (z > -.8) & (z < DOOR_H+6)
def out_way(x, y, z): return np.any([(np.abs(x-X(c)-8) < 11.6+2.6*(y < Y(r)+42)) & (y > Y(r)-2) & (y < Y(r)+92) & (z > z0-.72*(y-Y(r))-9) & (z < z0-.72*(y-Y(r))+34) for c, r, z0 in EXITS], axis=0)
def blocked(x, y, z): return in_mouth(x, y, z) | out_way(x, y, z)
def door_stones(FAMS):
    for j in range(110):                                                                                            # over the timber of the door and behind it
        u, v = R.uniform(-DOOR_W/2-22, DOOR_W/2+22), R.uniform(-DOOR_DEEP-6, 5); r = R.uniform(6, 11); over = abs(u) < DOOR_W/2+8+r*.7
        if not over and v > -8: continue
        j_ = R.integers(0, 3); top = (DOOR_H+7+r*1.2+R.uniform(0, 7)+max(0, -v)*.25) if over else R.uniform(24, 50); BIG.put(FAMS[j_][1][R.integers(0, 14)], P(*door_xy(u, v-r*.5*over), (DOOR_H+6.4 if over else top-r*FAMS[j_][0])), r, .1)

MATES = ({'coal', 'tub'}, {'footing', 'posts'}, {'rails', 'door'}, {'rails', 'tub'}, {'footing', 'rocks'}, {'bridge 2', 'bridge 3'})      # these belong together
MOVES = set()                                                               # things that are gone when somebody walks there
CAST = [('terra_front', 77, 60, 0), ('terra_up', 71, 55, 0), ('locke_up', 65, 50, 0), ('terra_up', 63, 47, 0), ('locke_front', 66, 44, 0), ('terra_up', 62, 39, 0), ('locke_front', 58, 33, 0), ('terra_up', 65, 31, 0), ('terra_front', 56, 31, 0), ('locke_front', 53, 36, 0), ('terra_front', 54, 26, 0), ('locke_up', 59, 22, 0), ('terra_front', 58, 18, 0), ('locke_front', 53, 10, 0), ('terra_front', 49, 13, 0), ('locke_front', 40, 15, 0), ('terra_front', 37, 24, 0)]
SHAFT, COLD, CLEAR = (*P(*door_xy(0, -50), 44), 1.5e5, *P(*door_xy(0, 40), -4), math.radians(46)), 0, 0     # the pale night that falls in: from, how bright, to, how wide; and how many of the last lamps are cold; how much of the haze in the shaft is left out
