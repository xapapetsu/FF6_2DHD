"""What stands in the deep hall (map 330): three doorways, steps cut into the stone, the bowls of fire that the guards of Figaro keep, dripstones, two chests.  mine_scene.py loads this."""
from south_kit import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def things():
    for i, m in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); flight(m)
    for m in MOUTHS: G.name('door '+m); w = Portal(m); w.build()
    for x, y, power in BOWLS: bowl(x, y, power)
    G.name('fire wood'); fire_wood(158, 135); fire_wood(372, 86, 6, 12., -.08)
    for i, (c, r) in enumerate(CHESTS): G.name('chest %d' % (i+1)); x, y = X(c)+8, Y(r)+7; strongbox(x, y, here(x, y), 2*i+1, 2*i+2)
    for x in np.arange(X(11)-5, X(14)+6, 4.4): COAL.put(BARE[R.integers(0, len(BARE))], P(x, Y(19)+R.uniform(-1.9, .2), Z_SHELF+R.uniform(-.6, .8)), R.uniform(3.8, 6.2), .35)      # broken stones along the edge of the shelf, so that one sees where the passage ends below it
    G.name('dripstones')
    for q in DRIPS: drip_stones(*q)
    Way('to the bend').m; lamps.append((Way('to the bend').q(0, -24, 20), 1.9e4))                                      # the lantern at the bend shines down the steps
    lamps.append((Way('to the chasm').q(0, -26, 22), 1.5e4)); lamps.append((Way('to the spring').q(0, -28, 20), 3.4e4))      # a little day from the chasm, and the glow of the spring
DRIPS = [(258, 102, 4, 36, 13), (246, 92, 2, 20), (270, 112, 2, 14), (70, 150, 3, 24), (92, 200, 2, 15), (312, 138, 3, 20), (424, 128, 3, 26), (340, 210, 2, 18), (408, 236, 3, 22), (592, 360, 3, 20), (470, 330, 2, 15), (528, 338, 3, 22), (212, 430, 3, 24), (222, 476, 2, 14), (392, 420, 3, 20), (60, 320, 3, 22), (100, 330, 2, 16), (252, 320, 3, 26), (70, 440, 2, 18), (180, 250, 2, 16), (232, 262, 3, 22)]
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(X(7)+6, 128, X(11), 145), (X(20)+8, 74, X(24), 99), (X(7)+4, 384, X(10)-4, 403), (X(35)-1, Y(23)-1, X(36)+2, Y(24)), (X(5)-1, Y(18)-1, X(6)+1, Y(19)), (X(4), Y(18), X(5), Y(19))]+[(X(c)-7, a, X(c)+23, b+7) for c, a, b, *_ in FLIGHTS.values()]
TRACK = np.array([(-900., -900.)])
blocked = bare
def door_stones(FAMS):
    low = lowstones(); [over(m, FAMS, low) for m in MOUTHS]
MATES = [{a, b} for a in ('dripstones', 'footing', 'coal', 'fire bowls', 'fire', *('door '+m for m in MOUTHS)) for b in ('rocks', 'footing', 'dripstones', 'floor', 'fire', 'fire bowls', 'coal', 'stairs 1', 'stairs 2', 'stairs 3')]+[{'rocks', 'stairs %d' % k} for k in (1, 2, 3)]
MOVES, EASY = set(), {'dripstones'}
RIME = dyed()
CAST = [('terra_front', 12, 5, 0), ('locke_front', 9, 10, 0), ('terra_up', 6, 9, 0), ('locke_front', 22, 8, 0), ('terra_front', 23, 15, 0), ('locke_front', 29, 23, 0), ('terra_up', 19, 26, 0), ('locke_front', 15, 25, 0), ('terra_front', 13, 21, 0), ('locke_front', 7, 26, 0), ('terra_up', 4, 20, 0), ('locke_front', 12, 17, 0)]
SHAFT, COLD, CLEAR = (*P(310, 30, 330), 3.0e5, *P(256, 104, Z_LEDGE), math.radians(8)), 2, .25      # day falls through a crack far above onto the ledge
