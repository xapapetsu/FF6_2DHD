"""What stands in the last hall before South Figaro (map 333): the steps from the bend, the broad ones into the daylight, goods that wait to be carried over the mountain.  mine_scene.py loads this."""
from mine_yard import *; from south_kit import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def things():
    G.name('stairs 1'); flight('from the bend'); G.name('door'); w = Portal('from the bend'); w.build(); G.name('way out'); GATES['daylight'].build()
    G.name('goods'); crate(127, 82, 13, 11, 11, .05); crate(126.4, 81.6, 9.5, 9, 8, -.2, 11.2); crate(143, 84, 12, 11, 9.5, -.07); G.name('sacks'); sacks(159, 86, 3); G.name('barrels'); G.up = 0.; barrel(184, 122, False); barrel(185, 135, False); G.name('barrow'); barrow(38, 93, .36, None, False)
    G.name('dripstones')
    for q in DRIPS: drip_stones(*q)
    lamps.append((w.q(0, -24, 20), 1.6e4)); g = GATES['daylight']              # the lantern at the bend
    lamps.append((P(g.x, g.gate+22, g.zz(g.gate+22)+22), 1.25e5)); lamps.append((P(g.x, g.y+26, g.zz(g.y+26)+30), 1.1e4))      # and the day over South Figaro
DRIPS = [(62, 84, 2, 16), (20, 128, 3, 24), (22, 166, 2, 16), (190, 160, 3, 22), (60, 186, 2, 16)]
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(117, 74, 172, 95), (177, 114, 192, 143), (23, 82, 54, 103)]+[(X(c)-7, a, X(c)+23, b+7) for c, a, b, *_ in FLIGHTS.values()]
TRACK = np.array([(-900., -900.)])
blocked = bare
def door_stones(FAMS): low = lowstones(); over('from the bend', FAMS, low); [g.cover(low) for g in GATES.values()]
MATES = [{a, b} for a in ('dripstones', 'footing', 'way out', 'door', 'stairs 1') for b in ('rocks', 'footing', 'dripstones', 'floor', 'door')]
MOVES, EASY = set(), {'dripstones'}
RIME = dyed()
CAST = [('terra_front', 14, 7, 0), ('locke_front', 17, 8, 0), ('terra_up', 16, 11, 0), ('locke_front', 11, 8, 0)]
SHAFT, COLD, CLEAR = (*P(150, 60, 330), 0., *P(104, 120, 0), math.radians(8)), 2, .45
