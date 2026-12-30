"""What stands in the storeroom (map 326): crates, shelves, sacks and barrels under a gallery, a stub of track with a tub, sleepers in stacks, the snowy doorway and the steps down.  mine_scene.py loads this."""
from mine_yard import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays
def things():
    G.name('doorway'); snowy('door', (0, -13, -27, -41, -54), 2.6e4); G.name('way out'); way_down(); boxes(P(OUT_X, OUT_Y-2.4, -2.3), I3, (12.6, 3.1, 2.5), COBBLE, .45, .5)
    for i, q in enumerate(SETS): G.name('timber %d' % (i+1)); timber_set(*q); x, y, w, h = q; hang(P(x-14.5, y+.2, here(x, y)+h-9.6), 3.0e4, 5.6)
    z = Z_DECK; G.name('gallery'); gallery(160, 266, 142, 165, z, [(162.5, 162), (186.5, 162), (209, 162), (237, 162), (263.5, 162)], [(178, 264)]); G.name('ladder'); ladder(170, 175, 166.6, here(170, 175), z+11, 6.8)
    G.name('on the gallery'); crate_at(186, 150, z+.6, 13, 11, 11, .06); crate_at(200, 150, z+.6, 11, 10, 9, -.1); crate_at(192.6, 149.6, z+11.8, 10, 9, 8, .18); sacks(219, 149, 4, z+.6); G.up = z+.6; barrel(243, 149, False); barrel(254, 151, False); G.up = 0.; G.name('lantern post'); arm(236, 155, z, -1, 3.8e4)
    G.name('crates'); crate(185.4, 214.6, 12, 10.6, 11, .02); crate(199.2, 214.4, 12.4, 11, 10, -.04); crate(192, 214, 10, 9, 8, .1, 11.3); crate(182.2, 199, 13, 12, 12, -.03); crate(181.8, 198.6, 11, 10, 9, .15, 12.2); crate(167.2, 198.6, 13.4, 11, 11, .05); crate(168, 185, 12, 11, 10, -.1); crate(181.6, 184.6, 12, 12, 12, .05); crate(181.8, 184.4, 11, 10.5, 10, -.06, 12.2)
    G.name('rails'); [track(q, False) for q in RAILS.values()]; G.name('tub'); tub(197.5, 183, math.pi/2)
    G.name('shelf 1'); shelf(224.5, 178, 27); G.name('shelf 2'); shelf(251.5, 178.4, 25, 0., 27., ('bcc', 'obo', 'cbb')); G.name('sacks'); sacks(253.6, 200, 4); G.name('oil'); G.up = here(250, 217); barrel(250.4, 217.5, False); G.up = 0.; oil_can(P(259, 217, here(259, 217)), 2., 6.4, STEEL); oil_can(P(259.6, 211.6, here(259, 211)), 1.7, 5.6)
    G.name('barrel'); on_barrel(141.5, 210.5, 2.8e4, 2, 9); G.up = here(151, 206); barrel(152, 204.4, False); G.up = 0.; G.name('tools'); w = here(133, 205); shovel(P(133.6, 209, w), P(132.6, 202.6, w+17)); pickaxe(P(168, 210, here(168, 210)), P(167, 205.4, here(168, 210)+15))
    G.name('sleepers'); ties(113, 270, math.pi/2+.03); G.name('planks'); ties(165, 300, .04, ((0, 1, 2),), 13.)
    lamps.extend(COLD_)                                                       # the cold light has to be the last one, see COLD
def pit(flat_): pass

# ---- where no rock may be
SOLID = [(q[0]+1, q[1]+2, q[2]-1, q[3]) for q in NOOK[:8]]+[(x+sd*(w/2+2.5)-3, y-3, x+sd*(w/2+2.5)+3, y+3) for x, y, w, h in SETS for sd in (-1, 1)]
TRACK = np.vstack([curve(q) for q in RAILS.values()])
def blocked(x, y, z): return in_mouths(x, y, z) | in_way_down(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]; Way('door').cover(FAMS, low, 54); boulders(FAMS, low, 'door'); cover_way_down(low)
MATES = [{a, b} for a, b in (('coal', 'tub'), ('rails', 'tub'), ('footing', 'rocks'), ('gallery', 'on the gallery'), ('gallery', 'lantern post'), ('gallery', 'ladder'), ('gallery', 'rocks'), ('doorway', 'rocks'), ('doorway', 'drift'), ('drift', 'rocks'), ('way out', 'rocks'))]      # these belong together
MOVES = set()
CAST = [('terra_front', 21, 14, 0), ('locke_up', 22, 13, 0), ('terra_up', 25, 12, 0), ('locke_front', 23, 16, 0), ('terra_front', 25, 18, 0), ('locke_front', 25, 20, 0), ('locke_front', 20, 17, 0)]
SHAFT, COLD, CLEAR = (*P(300, 236, 330), 4.e4, *P(222, 214, 6), math.radians(8)), 1, .45      # a pale beam through a crack far above
