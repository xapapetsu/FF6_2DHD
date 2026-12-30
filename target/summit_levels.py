"""The summit above the Narshe Cliffs (Map_20040): how high everything lies, and what stands where.  The same names as in town_levels.py, so that town_prep.py and town_scene.py can build it too.
x and y are places on the original map (16 to a tile), heights are real (15 units are one metre).
The original draws two crags in a black nothing.  Behind it the game shows Narshe at night, far below.  Here that is a deep valley with the town in it: the way climbs a narrow crag, a bridge of logs and ropes hangs across to the second one, and there the esper stands frozen in its block of ice."""
import math, numpy as np, os
import snow_ways
from town_levels import hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT
MAP, PAVED, WILD, SIZE, COVERS, AREA, PARTS, MARGIN = 'Map_20040', False, True, None, 2, (-260, -560, 960, 760), ('things', 'ground', 'rocks', 'faces'), 580
ICY = 1                                                                       # material 15 is ice here, not fir green
STREET, WAYS, TOP, DEPTH = 0, 1, 100., 330.                                   # how high the bridge lies, and how far below it the floor of the valley
FILE = os.environ.get('FF6_MAPS', '')+'/narshe_summit/ways.json'; _lanes = {}
BRIDGE = (24, 32, 20)                                                         # first and last column, row
ESPER = (312, 200)                                                            # tile 19, 12
def _drop(y, a, b):                                                           # how much the ground falls from one row to the next (see snow_ways.solve)
    if y in (19, 20): return 0, 20
    if y == 21: return 2, 3
    if y < 19: return (3.4 if y > 14 else .8), 1.5
    return 7.4, 1
def prepare(walk): _lanes.update(snow_ways.solve(walk, _drop, {(20, 20): TOP})); snow_ways.save(_lanes, FILE)
def tile(x, y):
    if not _lanes: _lanes.update(snow_ways.load(FILE))
    return _lanes[x, y]
on_bridge = lambda x, y: y == BRIDGE[2] and BRIDGE[0] <= x <= BRIDGE[1]
def lane(x, y, upper):
    if on_bridge(x, y): return 'deck', lambda py: TOP
    q = tile(x, y); return WAYS, lambda py: snow_ways.height(q, y, py)
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 2, [0, 0], (), ()
# shoulders of the mountain below the two crags: middle, half sizes, height, how steep they fall
SHOULDERS = [(222, 492, 66, 54, -62, 1.05), (318, 560, 60, 40, -30, 1.2), (566, 560, 90, 34, 34, 1.25), (470, 590, 60, 30, -20, 1.2), (700, 610, 60, 30, -10, 1.1), (60, 640, 120, 60, -110, .9)]
PEAKS = [(20, -520, 260, 250), (330, -600, 300, 280), (660, -560, 260, 250), (960, -300, 190, 190), (-250, -220, 200, 190), (960, 240, 170, 70), (-230, 330, 180, 40)]      # mountains on the other side of the valley: middle, how wide, how high above its floor
def town():                                                                    # the houses down there: x0, y0 (the back), x1, y1 (the front), height of the ground; none closer to the crags than their foot
    r = np.random.default_rng(20); T = np.array([(x*16+8, y*16+8) for x, y in _lanes]) if _lanes else np.array([(k[0]*16+8, k[1]*16+8) for k in snow_ways.load(FILE)]); out = []
    for i, y in enumerate((112, 18, -72, -160, -244, -326)):
        x = -150+r.uniform(0, 70)
        while x < 880:
            w, d, b = r.uniform(70, 104), r.uniform(52, 62), y+r.uniform(-9, 9)+10*math.sin(x*.012+i); c = [(u, v) for u in (x, x+w/2, x+w) for v in (b-d, b)]
            if min(np.hypot(T[:, 0]-u, T[:, 1]-v).min() for u, v in c) > 212 and r.random() < .86: out.append((round(x), round(b-d), round(x+w), round(b), round(valley(b-d/2)+r.uniform(-2, 2))))
            x += w+r.choice((12, 20, 46))+r.uniform(0, 10)
    return out
BELOW = -40                                                                   # what lies deeper than this is only seen from high above: small bits and backs are left out
def valley(y): return float(np.interp(y, (-420, -330, -240, -160, -70, 20, 140), (-104, -132, -164, -190, -210, -224, -232)))
def level_heights(xx, yy, one, like):
    import cv2
    n = lambda k, s, d=3: snow_ways.fbm(xx*k, yy*k, s, d); solid = {k: v for k, v in _lanes.items() if not on_bridge(*k)}
    for r in range(32, 40): solid.update({(c, r): (_lanes[c, 31][1]-(r-32)*7., _lanes[c, 31][1]-(r-31)*7., -.44, -.44) for c in (35, 36)})      # the way goes on to the south, out of the picture
    near = snow_ways.field(solid, xx, yy, ()); free = np.ones(xx.shape, np.uint8); x0, y0 = int(xx[0, 0]), int(yy[0, 0])
    for x, y in solid: free[y*16-y0:y*16+16-y0, x*16-x0:x*16+16-x0] = 0
    d = cv2.distanceTransform(free, cv2.DIST_L2, 5); rim = 5+15*np.clip((n(.05, 11)-.34)/.32, 0, 1); a = np.maximum(d-rim, 0); a = a*(.72+.56*n(.016, 12))+7*(n(.05, 13)-.5)*np.clip(a/10, 0, 1); a = np.maximum(a, 0)
    fall = np.interp(a, (0, 9, 26, 38, 60, 84, 130, 230), (0, 40, 96, 116, 206, 256, 304, 332)); z = near-fall
    for cx, cy, rx, ry, top, k in SHOULDERS: u = np.hypot(np.maximum(np.abs(xx-cx)-rx*.55, 0), np.maximum(np.abs(yy-cy)-ry*.55, 0))+26*(n(.018, 20)-.5); z = np.maximum(z, np.where(d > 0, np.minimum(top-k*np.maximum(u-rx*.3, 0)-.10*(yy-cy)+7*(n(.03, 21)-.5), near-.7*np.maximum(d-3, 0)), z))
    floor = TOP-DEPTH+44*(n(.0065, 30)-.5)+16*(n(.02, 31)-.5)+.05*np.maximum(300-yy, 0)
    s_ = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); in_town = s_((np.minimum(xx+230, 960-xx))/90)*s_((np.minimum(yy+430, 210-yy))/80); floor = floor*(1-in_town)+(np.interp(yy, (-420, -330, -240, -160, -70, 20, 140), (-104, -132, -164, -190, -210, -224, -232))+7*(n(.02, 31)-.5))*in_town
    for cx, cy, wide, high in PEAKS: u = np.hypot(xx-cx, (yy-cy)*1.25)/wide; floor = floor+high*np.clip(1-u, 0, 1)**1.25*(.74+.52*n(.013, 33))
    top = np.maximum(z, floor); soft = np.exp(-((z-floor)/26)**2)*7; z = top+soft*(d > 40)
    for a_, b_, c_, d_, h_ in town():                                              # level ground for every house
        i_, j_ = np.nonzero((yy[:, 0] > b_-30) & (yy[:, 0] < d_+32))[0], np.nonzero((xx[0] > a_-30) & (xx[0] < c_+30))[0]
        if len(i_) and len(j_): w_ = np.s_[i_[0]:i_[-1]+1, j_[0]:j_[-1]+1]; X_, Y_ = xx[w_], yy[w_]; t = s_(1-np.hypot(np.maximum(np.maximum(a_-6-X_, X_-c_-6), 0), np.maximum(np.maximum(b_-6-Y_, Y_-d_-8), 0))/22); z[w_] = z[w_]*(1-t)+h_*t
    z = z.astype(np.float32); return [z, z]
def broad(x, y, up): return True
STAIRS, STONE_STAIRS, DECKS, LOOSE_DECKS, DEEP, SHELF, FIELDS, FORCE, CRAG, MOUTHS, PICTURE, HOLLOWS, HOUSES, GONE, REDO, ARCHES, BOILERS, FOOT, WALLS, STEPS, SHOWN, STAIR_FEET, FREE, GRATES, GRATINGS, RUTS, STONES_MORE = [[] for _ in range(27)]
FOOT = [(5000, 5000, 5010, 5010, 0)]; ROADS = [(5000, 5000, 5010, 5010)]; TERRACES = []; COVERED, INSIDE, LOOSE = set(), set(), set()
CLEARED = [(573, 303, 593, 320), (240, 214, 254, 230), (352, 326, 372, 348), (548, 326, 564, 350)]      # room for the lantern, the crystals and the pegs of the ropes
DOORS = {(x, y) for x in (18, 19, 20) for y in (11, 12, 13)}                  # here stands the block of ice
SOLID_MORE = [(576, 306, 590, 320, 0)]+[(x-5, 314, x+5, 320, TOP) for x in (386, 526)]+[(x-5, 336, x+5, 343, TOP) for x in (386, 526)]+[(ESPER[0]-30, ESPER[1]-26, ESPER[0]+30, ESPER[1]+27, 0)]
ROCKY, SLIDES, BREAK, SNOW_FINE = False, 1.05, 12, 150                         # ROCKY: not where the original draws rock, but wherever it is steep; SLIDES: how steep
MOUNTAIN = [(318, 172, 116, 34, 40, 34, 46, 0, 0, True), (560, 300, 98, 22, 20, 20, 24, 0, 0, True), (602, 316, 98, 14, 16, 14, 15, 0, 0, True)]
SWAPS = ['gate 312 200 1 2 64x66', 'glow 312 200 32x32']                       # the game's drawing of the ice makes way for the 3D block; what is frozen in it shows through
MATES = [{'broken ice', 'esper ice'}, {'broken ice', 'esper shards'}, {'esper ice', 'esper shards'}, {'bridge', 'rocks'}, {'bridge', 'rock faces'}]      # what may touch: ice that is never there at the same time or has frozen together, struts let into the rock
PRINTS = [(576, 484, -.1, -1, 9), (584, 402, .06, -1, 5), (560, 330, -1, -.02, 5), (372, 330, -1, -.1, 5), (328, 306, -.06, -1, 8)]
CAST = [('terra_up', 35, 28, 0, 0), ('locke_up', 36, 29, 0, 0), ('terra_front', 28, 20, 0, 0), ('locke_front', 22, 19, 0, 0), ('terra_up', 19, 15, 0, 0), ('locke_front', 34, 20, 0, 0)]
def puffs(pot, top): return []
