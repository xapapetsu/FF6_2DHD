"""What stands at the spring (map 329): the basin and its water, both ways out, the doorway behind the water, a bench for whoever crosses the mountain.  mine_scene.py loads this."""
from south_kit import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def water():                                                                  # one closed body: its upper side is what one sees, its lower side lies under the bed
    st = 2.; gx, gy = np.meshgrid(np.arange(76, 222, st), np.arange(104, 252, st)); k = pool(gx, gy) > -6.; k = k[:-1, :-1] & k[1:, :-1] & k[:-1, 1:] & k[1:, 1:]; a = np.stack([gx-OX, OY-gy, np.full(gx.shape, WATER)], 2); b = a-(0, 0, DEPTH+4); T = []
    g = lambda s: (s[:-1, :-1], s[1:, :-1], s[1:, 1:], s[:-1, 1:])           # rows go towards us, so this order looks up
    def quad(p, q, r, s): T.extend([np.stack([p, q, r], 1), np.stack([p, r, s], 1)])
    u, l, e = g(a), g(b), np.pad(k, 1); quad(*[v[k] for v in u]); quad(*[v[k] for v in l[::-1]])
    for di, dj, c0, c1 in ((-1, 0, 0, 3), (1, 0, 2, 1), (0, -1, 1, 0), (0, 1, 3, 2)): r = k & ~e[1+di:e.shape[0]-1+di, 1+dj:e.shape[1]-1+dj]; quad(u[c0][r], u[c1][r], l[c1][r], l[c0][r])
    G.add(np.concatenate(T), WATERY, (.1, 0, .4))
def paving():                                                                 # flat stones along the edge where people kneel down to drink
    for x in np.arange(X(46)+4, X(49)-3, 7.): boxes(P(x+R.uniform(-.4, .4), Y(12)+1.6, -.25), flat_ax(R.uniform(-.06, .06)), (3.3, 3.6, .9), SAND, .5, R.uniform(.3, .75))
def jug(x, y, h, tone): z = here(x, y); lathe(P(x, y, z), [(0, 0), (h*.22, 0), (h*.36, h*.28), (h*.35, h*.52), (h*.17, h*.78), (h*.15, h*.88), (h*.21, h), (h*.15, h), (h*.10, h*.86)], PLASTER, 18, tone=tone)
def things():
    G.name('water'); water(); G.name('edge'); paving()
    G.name('way out'); GATES['daylight'].build(); G.name('way down'); GATES['down'].build(1.8e4)
    G.name('doorway'); Portal('behind the water').build()
    G.name('bench'); bench(262, 152, 22, .03); G.name('lantern'); lantern_on(280, 153, 0., 3.4e4, -2, 9); G.name('jugs'); jug(245.5, 151, 9.5, .35); jug(238.5, 154.5, 7., .6); G.name('bucket'); bucket(228, 154)
    G.name('dripstones')
    for q in DRIPS: drip_stones(*q)
    g = GATES['daylight']; lamps.append((P(g.x, g.gate+20, g.zz(g.gate+20)+20), 1.25e5)); lamps.append((P(g.x, g.y+28, g.zz(g.y+28)+30), 1.2e4))      # day comes in from the hollow
    lamps.append((P(*SPRING, WATER+9), 4.4e4))                                # and what heals people glows a little: the last lamp, above the water
SPRING = (X(47)+2, Y(9)+14)
DRIPS = [(91, 122, 3, 26), (206, 116, 3, 30), (112, 112, 2, 15), (182, 116, 2, 13), (302, 148, 2, 20), (86, 214, 2, 18), (232, 228, 3, 17), (116, 266, 3, 20), (184, 300, 2, 17)]
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(222, 144, 289, 162)]
TRACK = np.array([(-900., -900.)])
blocked = bare
def door_stones(FAMS):
    low = lowstones(); over('behind the water', FAMS, low)
    for g in GATES.values(): g.cover(low)
MATES = [{a, b} for a in ('water', 'dripstones', 'way out', 'way down', 'doorway', 'edge', 'footing') for b in ('rocks', 'water', 'footing', 'dripstones', 'floor')]
MOVES, EASY = {'water'}, {'water', 'dripstones'}
RIME = dyed(WATER)
CAST = [('n083_c00', 45, 10, 0), ('terra_up', 47, 12, 0), ('locke_front', 53, 12, 0), ('locke_front', 47, 18, 0)]
SHAFT, COLD, CLEAR = (*P(150, 60, 330), 0., *P(150, 150, 0), math.radians(9)), 3, .45
