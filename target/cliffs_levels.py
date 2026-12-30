"""The Narshe Cliffs (Map_20030): how high everything lies, and what stands where.  The same names as in town_levels.py, so that town_prep.py and town_scene.py can build it too.
x and y are places on the original map (16 to a tile), heights are real (15 units are one metre).
A gully climbs from the town to a snow field.  Behind it the mountain rises in terraces with a maze of ways between bare rocks, up to a high snow field with a bucket of spring water, and from there a cleft leads on to the summit.
The heights of the ways are worked out by snow_ways.py from the tiles somebody can walk on."""
import math, numpy as np, os
import snow_ways
from town_levels import hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT
EVENING = 1                                                                   # the day turns towards evening: a low, warm sun in the west
MAP, PAVED, WILD, SIZE, COVERS, AREA, PARTS = 'Map_20030', False, True, None, 2, (-90, -90, 714, 850), ('things', 'ground', 'rocks', 'faces')
STREET, WAYS = 0, 1
FILE = os.environ.get('FF6_MAPS', '')+'/narshe_cliffs/ways.json'; _lanes = {}
def _drop(y, a, b):                                                           # how much the ground falls from one row to the next (see snow_ways.solve)
    n = b-a+1
    if y <= 6: return (3 if n == 1 else 1), 1
    if y <= 11: return 1.5, 1.5
    if y >= 32: return (3 if y >= 36 else 2), 1.5
    return (12.5, .6) if n == 1 else (6.5, .8) if n == 2 else (2.2, 1.6)
def prepare(walk): _lanes.update(snow_ways.solve(walk, _drop, {(18, 41): 20.})); snow_ways.save(_lanes, FILE)
def tile(x, y):
    if not _lanes: _lanes.update(snow_ways.load(FILE))
    return _lanes[x, y]
def lane(x, y, upper): q = tile(x, y); return WAYS, lambda py: snow_ways.height(q, y, py)
# how high the land lies far away from the ways: it falls away to the east and to the south, and rises towards the peaks in the north and west
FAR = [(-90, -90, 330), (60, 60, 250), (-90, 200, 250), (20, 330, 130), (-90, 420, 90), (60, 500, 40), (-60, 640, 0), (120, 720, -10), (300, 740, 0), (300, 850, -20), (-90, 850, -40), (470, 730, -40), (560, 560, -20), (560, 440, 0), (580, 330, 10), (610, 230, 40), (700, 200, 40), (714, 420, -10), (714, 640, -60), (600, 740, -70), (660, 40, 210), (480, -90, 330), (620, -90, 320), (330, -90, 212), (100, -90, 340)]
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 2, [0, 0], (), ()
def level_heights(xx, yy, one, like): z = snow_ways.field(_lanes, xx, yy, FAR); return [z, z]
def broad(x, y, up): return False
STAIRS, STONE_STAIRS, DECKS, LOOSE_DECKS, DEEP, SHELF, FIELDS, FORCE, CRAG, MOUTHS, PICTURE, HOLLOWS, HOUSES, GONE, REDO, ARCHES, BOILERS, FOOT, WALLS, STEPS, SHOWN, STAIR_FEET, FREE, GRATES, GRATINGS, RUTS, STONES_MORE = [[] for _ in range(27)]
COVERED, INSIDE, DOORS, LOOSE = set(), set(), {(24, 5)}, set(); FOOT = [(5000, 5000, 5010, 5010, 0)]; ROADS = [(5000, 5000, 5010, 5010)]; POLES, CAIRNS = [(440, 187), (330, 314), (336, 516), (278, 617), (150, 346)], [(438, 409), (200, 455)]
SOLID_MORE = [(396, 55, 408, 65, 0), (293, 119, 303, 129, 0)]+[(x-3, y-3, x+3, y+3, 0) for x, y in POLES]+[(x-6, y-5, x+6, y+5, 0) for x, y in CAIRNS]; CLEARED = [(388, 54, 414, 68), (286, 114, 311, 134), (376, 222, 390, 242)]+[(x-9, y-8, x+9, y+8) for x, y in POLES]+[(x-15, y-13, x+15, y+13) for x, y in CAIRNS]     # the bucket stands on tile 24, 5, with a lantern behind it
MOUNTAIN = [(150, 130, 200, 210, 130, 240, 150, 0, 0, True)]
SNOW_FINE, BREAK = 160, 12                                                  # BREAK: only where the ground drops this much at once does the snow end in a rim; everything else is a slope
TERRACES = [(192, 190, 516, 524)]                                           # the maze
PRINTS = [(326, 640, -.1, -1, 11), (346, 560, .25, -1, 6), (300, 512, -.08, -1, 3), (330, 188, .06, -1, 12), (300, 182, 1, -.5, 5), (356, 200, 1, .02, 9), (332, 90, 0, -1, 8), (376, 118, .7, -1, 4), (330, 332, 1, -.05, 11), (260, 344, .2, 1, 3), (330, 392, 1, .03, 5), (410, 430, 1, -.05, 5), (164, 300, .05, -1, 7), (224, 474, -1, -.05, 6), (336, 540, 1, -.3, 4)]
STEEP = [(13, 16, 18), (17, 18, 19), (18, 14, 15), (18, 29, 31), (20, 25, 26), (22, 17, 19), (22, 28, 30), (23, 13, 14), (30, 14, 15)]              # column, first and last row: too steep to walk up in snow, so somebody has laid stones
TRODDEN = [(c*16, a*16, c*16+16, b*16+16) for c, a, b in STEEP]
CAST = [('terra_up', 19, 35, 0, 0), ('locke_up', 20, 34, 0, 0), ('terra_front', 18, 29, 0, 0), ("locke_front", 23, 26, 0, 0), ('terra_up', 25, 20, 0, 0), ('locke_front', 17, 16, 0, 0), ('terra_front', 20, 16, 0, 0), ('locke_up', 21, 12, 0, 0), ('terra_front', 21, 9, 0, 0), ('locke_front', 25, 6, 0, 0), ('terra_up', 20, 4, 0, 0), ('locke_up', 18, 40, 0, 0), ('terra_front', 13, 24, 0, 0), ('locke_front', 10, 19, 0, 0), ('terra_front', 28, 26, 0, 0), ('locke_front', 30, 15, 0, 0)]
CAST = [q for q in CAST if (q[1], q[2]) != (17, 16)]
def puffs(pot, top): return []
