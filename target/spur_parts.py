"""What stands in the loading place (map 325): the gallery with its chute over the tubs, the track and its turn plate, the timbered cut, crates and tools, and both ways into the rock.  mine_scene.py loads this."""
from mine_yard import *
_in = dict(globals())
def know(g): globals().update({k: v for k, v in g.items() if not k.startswith('__') and (k not in globals() or globals()[k] is _in.get(k))})      # everything mine_scene.py can do, but what is defined below stays

def west():                                                                                                          # the rails come from the crossing of the rail mine
    w = Way('west'); [w.frame(v, 4.6 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate((0, -13, -27, -41, -54))]; w.lining([1.4, -13, -27, -41, -56]); w.lamp(-9, -19, 21, 3.4e4, 12.)
def steps():                                                                                                         # up to the storeroom: the steps go on inside
    w = Way('steps'); [w.frame(v, 4.6 if not v else 3.2, (.62, .48, .4)[k], not v) for k, v in enumerate((0, -20, -42))]; w.lining([1.4, -20, -42, -56]); w.lamp(w.w-.2, -11, 20, 3.0e4, 14.)
def loading():
    G.name('gallery'); z = Z_DECK; gallery(151, 263, 106, 131, z, [(153.5, 128), (192, 128), (240, 128), (260.5, 128)], [(174, 203), (229, 261)])
    chute(216, 124, z+1.6, 141, Z_UP+20.4, 12); [beam(P(216+sd*8.2, 131.6, z-5), P(216+sd*8.2, 131.6, z+9.5), 1.7, 1.7, up=(0, 1, 0), tone=.5) for sd in (-1, 1)]
    G.name('ladder'); ladder(163.5, 143, 133.4, Z_UP, z+11, 6.8)
    G.name('on the gallery'); crate_at(159, 113.5, z+.6, 12, 11, 10, .1); crate_at(158.4, 113.2, z+10.8, 9, 8, 7, -.2); crate_at(174, 113, z+.6, 11, 10, 9, -.08); G.up = z+.6; barrel(188, 113, False); G.up = 0.; barrow(251, 114.5, math.pi+.12, z+.6)
    for _ in range(120): a, d = R.random()*6.3, R.random()**.6*11; COAL.put(BARE[R.integers(0, len(BARE))], P(216+math.cos(a)*d, 114+math.sin(a)*d*.55, z+.8+max(0, (1-(d/11)**1.4)*6)-.3), R.uniform(1., 2.3), .8, IRON)
    shovel(P(205, 121, z+.8), P(202.4, 116.6, z+17)); G.name('lantern post'); arm(236.5, 121, z, -1, 4.6e4)
def things():
    for i, (c0, c1, a, b, zt, zb, n) in enumerate(FLIGHTS): G.name('stairs %d' % (i+1)); q = (X(c0)+8, a, b, zt, zb); stone_steps(*q, n, 8.4); kerbs(*q, 8.4)
    G.name('west'); west(); G.name('steps up'); steps(); loading()
    for i, q in enumerate(SETS):
        G.name('timber %d' % (i+1)); timber_set(*q); x, y, w, h = q
        if i == 0: hang(P(x-14.5, y+.2, here(x, y)+h-9.6), 2.6e4, 5.6)
    G.name('sleepers'); ties(186.5, 146.5, .05); G.name('wheels'); wheels(247, 146, 4)
    G.name('rails'); [track(q, k != 'from the rail mine') for k, q in RAILS.items()]; G.name('plates'); [plate(*q) for q in PLATES]; G.name('tub 1'); tub(216, 145.5, math.pi/2); G.name('tub 2'); tub(216, 459, math.pi/2)
    G.name('crates'); crate(232, 216.4, 10.4, 12, 10.5, .03); crate(232, 216, 8.8, 9.5, 8, -.12, 10.7); G.name('ore box'); crate(184, 214, 9.6, 9, 8, .06); G.name('tools'); z = here(184, 221); pickaxe(P(186.4, 223, z), P(182.6, 219.6, z+15)); z = here(252, 196); G.up = z; barrel(252, 189, False); G.up = 0.; pickaxe(P(248.6, 203, z), P(250.8, 196.2, z+16)); shovel(P(256, 201, z), P(255.4, 195.8, z+17))
    G.name('store'); crate(250.6, 393, 11.5, 11, 11, .03); crate(267, 391.5, 14, 13, 12, -.05); crate(266, 391, 10, 9, 8, .2, 12.2); crate(268, 376.5, 13, 12, 10, .1); rope_coil(250.6, 393, 11.2); G.name('barrels'); on_barrel(249.5, 354, 2.6e4, -4, 8); G.up = here(256, 343); barrel(255, 342.5, False); G.up = 0.
    for x, y, power in FIRES: basket(x, y, power)
    G.name('coal store'); coal_heap(181.5, 379.5, 5., 40); bucket(157.5, 381)
def pit(flat_): pass

# ---- where no rock may be
FIRES = [(168.5, 388, -5.0e4)]
SOLID = [(q[0]+1, q[1]+2, q[2]-1, q[3]) for q in NOOK[:8]]+[(x+sd*(w/2+2.5)-3, y-3, x+sd*(w/2+2.5)+3, y+3) for x, y, w, h in SETS for sd in (-1, 1)]
TRACK = np.vstack([curve(q) for q in RAILS.values()]+[np.array([(x+math.cos(t)*4, y+math.sin(t)*4) for x, y in PLATES for t in np.arange(8)*math.pi/4])])
def blocked(x, y, z): return in_mouths(x, y, z)
def door_stones(FAMS):
    low = [stone(t, False) for t in (.8, 1., 1.2) for _ in range(10)]
    Way('west').cover(FAMS, low, 54); boulders(FAMS, low, 'west'); cover_steps('steps', FAMS, low); boulders(FAMS, low, 'steps', 60, 40, .1)
MATES = [{a, b} for a, b in (('coal', 'tub 1'), ('coal', 'tub 2'), ('rails', 'tub 1'), ('rails', 'tub 2'), ('rails', 'west'), ('footing', 'rocks'), ('fire', 'fire baskets'), ('plates', 'rails'), ('gallery', 'on the gallery'), ('gallery', 'lantern post'), ('gallery', 'ladder'), ('coal', 'gallery'), ('coal', 'on the gallery'), ('coal', 'coal store'), ('west', 'rocks'), ('steps up', 'rocks'), ('gallery', 'rocks'))]      # these belong together
MOVES = set()
CAST = [('terra_front', 59, 12, 0), ('locke_front', 62, 10, 0), ('locke_front', 62, 16, 0), ('terra_up', 63, 20, 0), ('terra_up', 57, 23, 0), ('locke_front', 60, 26, 0), ('terra_front', 65, 14, 0)]
SHAFT, COLD, CLEAR = (*P(90, 190, 330), 5.e4, *P(186, 212, 22), math.radians(9)), 0, .45      # a pale beam through a crack far above
