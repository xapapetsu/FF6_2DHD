"""What stands in the repair yard (map 327): turn plates and short pieces of track, a tub on its siding, a workbench, spare wheels and sleepers, two fires, and a snowy doorway on each side.  mine_scene.py loads this."""
from mine_yard import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
def things():
    for m in MOUTHS: G.name(m); snowy(m, (0, -13, -27, -41, -54), 2.6e4)
    G.name('rails'); [track(q, k in ('to the wall', 'siding')) for k, q in RAILS.items()]; G.name('plates'); [plate(*q, PLATE_R) for q in PLATES]; G.name('tub'); tub(84, 219)
    G.name('workbench'); workbench(177, 131, 36); hang(P(177, 134.4, 44.6), 3.0e4, 4.); beam(P(177, 118, 50.6), P(177, 137, 50.4), 2.2, 2.6, tone=.5); G.name('boards')
    for i in range(7): boxes(P(176+R.uniform(-.8, .8), 150.2+i*3.5, .62), flat_ax(R.uniform(-.015, .015)), (15.6, 1.62, .3), WOOD, .15, R.uniform(.35, .9)); [boxes(P(176+u, 150.2+i*3.5, .94), I3, (.28, .28, .05), IRON, .03, .8) for u in (-12, 12)]
    G.name('wheels'); wheels(202, 141, 4); G.name('crate'); crate(200, 166.6, 10.4, 11, 9.5, .04); oil_can(P(199, 166, 9.8), 1.5, 5.4)
    for x, y, power in FIRES: basket(x, y, power)
    G.name('sleepers'); ties(246, 199.5, .04, ((0, 1, 2), (0, 1)), 10.5); G.name('stores'); G.up = 0.; barrel(102.6, 178.6, False); G.name('sacks'); sacks(91.5, 191, 3); G.name('coal store'); coal_heap(138, 233, 7., 60); G.name('tools'); shovel(P(129.5, 234.6, 0), P(132, 229, 16.5)); bucket(230.6, 201.5)
    lamps.extend(COLD_)                                                       # the cold lights have to be the last ones, see COLD
def pit(flat_): pass

# ---- where no rock may be
FIRES = [(121, 149.5, -4.6e4), (215.5, 149.5, -4.6e4)]
SOLID = [(q[0]+1, q[1]+2, q[2]-1, q[3]) for q in NOOK[:10]]
TRACK = np.vstack([curve(q) for q in RAILS.values()]+[np.array([(x+math.cos(t)*4, y+math.sin(t)*4) for x, y in PLATES for t in np.arange(8)*math.pi/4])])
def blocked(x, y, z): return in_mouths(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; [(Way(m).cover(FAMS, low, 54), boulders(FAMS, low, m)) for m in MOUTHS]
MATES = [{a, b} for a, b in (('coal', 'tub'), ('coal', 'coal store'), ('coal', 'tools'), ('rails', 'tub'), ('plates', 'rails'), ('footing', 'rocks'), ('fire', 'fire baskets'), ('left', 'rocks'), ('right', 'rocks'), ('drift', 'rocks'), ('left', 'drift'), ('right', 'drift'))]      # these belong together
MOVES = set()
CAST = [('terra_front', 109, 12, 0), ('locke_up', 112, 9, 0), ('locke_front', 115, 10, 0), ('terra_front', 113, 14, 0), ('locke_front', 111, 13, 0), ('terra_front', 116, 14, 0)]
SHAFT, COLD, CLEAR = (*P(250, 210, 330), 4.e4, *P(178, 206, 0), math.radians(9)), 2, .45      # a pale beam through a crack far above
