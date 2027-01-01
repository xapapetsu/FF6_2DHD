"""What stands at the bend (map 332): a way post with a lantern between the two ways down, dripstones.  mine_scene.py loads this."""
from south_kit import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def way_post(x, y, power):                                                    # two boards that point to both ways, and a lantern over them
    z = here(x, y); beam(P(x, y, z-2), P(x, y, z+37), 2.8, 2.8, tone=.45); beam(P(x-1.5, y+.2, z+35), P(x+11, y+.2, z+35.6), 1.7, 1.9, tone=.55); beam(P(x, y, z+28), P(x+7.6, y, z+34.4), 1.3, 1.3, tone=.35); hang(P(x+9, y+.2, z+27.4), power, 3.8)
    for sd, h in ((-1, 23.5), (1, 17.5)):
        for k in range(3): l = (8.6, 10., 7.8)[k]; beam(P(x-sd*3.4, y+2., z+h+(k-1)*1.95), P(x+sd*(4.+l), y+2.+sd*.2, z+h+(k-1)*1.95-.5), 1., 1.85, tone=R.uniform(.55, .95))
        [boxes(P(x+u, y+2.7, z+h), I3, (.35, .3, .35), IRON, .1, .8) for u in (-.8, .8)]
    for k in range(5): t = R.uniform(0, 6.3); BIG.put(BARE[R.integers(0, len(BARE))], P(x+math.cos(t)*3., y+math.sin(t)*2.4, z-.6), R.uniform(1.6, 2.6), .4)
def things():
    G.name('way down left'); GATES['to the gate'].build(1.7e4, up=33); G.name('way down right'); GATES['to the deep hall'].build()
    G.name('way post'); way_post(*POST, 4.6e4); G.name('dripstones')
    for q in DRIPS: drip_stones(*q)
    l = lamps.pop(0); lamps.append(l)                                         # a little day comes up from the last hall, none from the other side
POST = (X(58)+8, Y(6)+13)
DRIPS = [(48, 92, 3, 26), (30, 130, 3, 20), (196, 128, 3, 24), (160, 92, 2, 18), (116, 168, 3, 18), (176, 190, 2, 14)]
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(POST[0]-14, POST[1]-5, POST[0]+15, POST[1]+4)]
TRACK = np.array([(-900., -900.)])
blocked = bare
def door_stones(FAMS): low = lowstones(); [g.cover(low) for g in GATES.values()]
MATES = [{a, b} for a in ('dripstones', 'footing', 'way down left', 'way down right') for b in ('rocks', 'footing', 'dripstones', 'floor', 'way post')]
MOVES, EASY = set(), {'dripstones'}
RIME = dyed()
CAST = [('terra_front', 55, 8, 0), ('locke_front', 61, 8, 0), ('locke_front', 58, 8, 0)]
SHAFT, COLD, CLEAR = (*P(150, 60, 330), 0., *P(104, 120, 0), math.radians(8)), 1, .45
