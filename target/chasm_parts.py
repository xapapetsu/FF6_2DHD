"""What stands at the chasm (map 331): the bridge with its lantern, the chest on the far side, dripstones, the steps down.  mine_scene.py loads this."""
from south_kit import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def things():
    G.name('bridge'); bridge(*BRIDGES[0]); G.name('way down'); GATES['down'].build(1.8e4)
    G.name('lantern post'); post(X(47)+4, Y(8)+9, 1, 4.2e4, 34)                # so that nobody steps into the dark
    G.name('chest 1'); c, r = CHESTS[0]; strongbox(X(c)+8, Y(r)+7, 0., 1, 2)
    G.name('dripstones')
    for q in DRIPS: drip_stones(*q)
    lamps.append((P(X(49)+10, Y(10)+10, -58), 1.1e5))                            # what is left of the day down there
DRIPS = [(40, 86, 3, 24), (100, 84, 2, 15), (250, 128, 3, 24), (236, 196, 2, 16), (30, 132, 2, 18), (150, 196, 3, 18), (84, 138, 3, 20)]
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(X(47)-1, Y(8)+2, X(48), Y(9)+2), (X(52)-1, Y(10)-1, X(53)+1, Y(11)), (X(48)-6, Y(9)-4, X(51)+6, Y(10)+4)]
TRACK = np.array([(-900., -900.)])
blocked = bare
def door_stones(FAMS): low = lowstones(); [g.cover(low) for g in GATES.values()]
MATES = [{a, b} for a in ('dripstones', 'footing', 'way down', 'bridge', 'trestles', 'lantern post') for b in ('rocks', 'footing', 'dripstones', 'floor', 'trestles')]
MOVES, EASY = set(), {'dripstones'}
RIME = dyed()
CAST = [('terra_up', 41, 7, 0), ('locke_front', 45, 6, 0), ('terra_front', 49, 9, 0), ('locke_front', 53, 9, 0)]
SHAFT, COLD, CLEAR = (*P(150, 60, 330), 4.5e5, *P(186, 166, -70), math.radians(9)), 1, .15      # the crack goes on up to the open air
