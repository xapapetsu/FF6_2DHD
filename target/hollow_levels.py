"""The hollow before the South Figaro cave (Map_30030, map 328): how high everything lies, and what stands where.  The same names as in town_levels.py, so that town_prep.py and town_scene.py can build it too.
x and y are places on the original map (16 to a tile), heights are real (15 units are one metre).
Nothing but grass between high brown cliffs, green ledges on both sides, and a doorway of sandstone that leads into the mountain.  A track has been worn into the grass by everybody who ever carried something over to South Figaro."""
import math, numpy as np, os
import snow_ways
from town_levels import hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT
MEADOW, ICY, EVENING = True, -1, 1                                            # green instead of white (the renderer reads the -1), and it is day
SUNLIGHT = (-.50, -.44, .72, .62, .42)                                        # where the sun stands, how bright it is, how bright the sky is
MAP, PAVED, WILD, SIZE, COVERS, AREA, MARGIN, PARTS = 'Map_30030', False, True, None, 2, (-130, -130, 642, 400), 140, ('things', 'ground', 'rocks', 'faces')
def cover_like(b, g, r): return g-r > 4                                       # where the original is green
STREET, WAYS = 0, 1
FILE = os.environ.get('FF6_MAPS', '')+'/south_hollow/ways.json'; _lanes = {}
def _drop(y, a, b): return (.5 if y < 8 else 1.3 if y < 11 else .7), 1        # the ground falls gently away from the mountain
def prepare(walk): _lanes.update(snow_ways.solve(walk, _drop, {(14, 7): 9.})); snow_ways.save(_lanes, FILE)
def tile(x, y):
    if not _lanes: _lanes.update(snow_ways.load(FILE))
    return _lanes[x, y]
def lane(x, y, upper): q = tile(x, y); return WAYS, lambda py: snow_ways.height(q, y, py)
# how high the land lies away from the ways: the ledges left and right, the shoulders of the mountain, and in the south the plain
FAR = [(118, 132, 58), (100, 160, 50), (150, 96, 74), (470, 104, 78), (440, 92, 82), (480, 150, 70), (346, 66, 104), (-130, -130, 330), (100, -130, 320), (256, -130, 320), (400, -130, 330), (642, -130, 330), (-130, 120, 210), (20, 120, 130), (642, 60, 230), (642, 200, 150),
       (-130, 300, 110), (60, 300, 74), (-130, 400, 60), (120, 400, 8), (256, 400, -8), (256, 340, -3), (400, 400, 0), (500, 300, 56), (642, 330, 90), (642, 400, 40)]
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 2, [0, 0], (), ()
def level_heights(xx, yy, one, like): z = snow_ways.field(_lanes, xx, yy, FAR); return [z, z]
def broad(x, y, up): return False
STAIRS, STONE_STAIRS, DECKS, LOOSE_DECKS, DEEP, SHELF, FIELDS, FORCE, CRAG, MOUTHS, PICTURE, HOLLOWS, HOUSES, GONE, REDO, ARCHES, BOILERS, FOOT, WALLS, STEPS, SHOWN, STAIR_FEET, FREE, GRATES, GRATINGS, RUTS, STONES_MORE = [[] for _ in range(27)]
COVERED, INSIDE, DOORS, LOOSE = set(), set(), {(14, 7), (15, 7)}, set(); FOOT = [(5000, 5000, 5010, 5010, 0)]; ROADS = [(5000, 5000, 5010, 5010)]
DOOR = (240, 113, 21., 43., 62.)                                              # the doorway: its middle, where its front stands, half its clear width, its height, how far one can look in
SIGNPOST, BOULDERS = (266., 133.5), [(200, 168, 6.9), (280, 184, 7.)]
BASE = 9.
HOLLOWS = [(DOOR[0]-DOOR[2]-5.5, DOOR[0]+DOOR[2]+5.5, DOOR[1]-DOOR[4]-4, DOOR[1]+1, BASE-4, BASE+DOOR[3]+6), (DOOR[0]-DOOR[2]-12.4, DOOR[0]+DOOR[2]+12.4, DOOR[1]-7, DOOR[1]+40, BASE-4, BASE+DOOR[3]+14)]
PICTURE = [(DOOR[0]-46, 36, DOOR[0]+46, DOOR[1]-1)]
MOUNTAIN = [(240, 108, BASE, 170, 170, 220, 150, 0, 0, True)]
_x, _y, _h = DOOR[0], DOOR[1], BASE+DOOR[3]                                   # rock beside the doorway and over it, in one piece: x, y, height of its top, size, how slender
STONES_MORE = [(_x+s*(DOOR[2]+24+k % 2*3), _y-5-k*2.2, BASE+11+k*11.5, 11.5-k*.3, 1) for s in (-1, 1) for k in range(6)]+[(_x+s*(DOOR[2]+39), _y-1-k*3, BASE+9+k*11, 10.5, 1) for s in (-1, 1) for k in range(5)]
STONES_MORE += [(_x+u, _y-18.5, _h+25.5+(1.5 if k % 2 else 0), 12., 0) for k, u in enumerate((-38, -25, -12, 2, 15, 27, 39))]+[(_x+s*(DOOR[2]+22), _y-9-k*1.5, BASE+13+k*12, 10.5, 2) for s in (-1, 1) for k in range(5)]+[(_x+u, _y-11-abs(u)*.05, _h+33+(3 if k % 2 else 0), 11.5, 0) for k, u in enumerate((-36, -22, -8, 7, 21, 36))]+[(_x+u, _y-20, _h+46+(k % 2)*3, 13.5, 0) for k, u in enumerate((-34, -17, 1, 18, 35))]+[(_x+u, _y-33, _h+60+(k % 2)*4, 15, 0) for k, u in enumerate((-38, -18, 3, 22, 40))]
SOLID_MORE = [(SIGNPOST[0]-4, SIGNPOST[1]-4, SIGNPOST[0]+4, SIGNPOST[1]+4, 0)]+[(x-r, y-r*.8, x+r, y+r*.8, 0) for x, y, r in BOULDERS]
CLEARED = [(252, 122, 276, 146), (184, 138, 218, 182), (264, 152, 300, 194)]  # the boulders and the post stand in the grass
SNOW_FINE, BREAK, TERRACES, PRINTS, STEEP, TRODDEN = 160, 12, [], [], [], []
TRAIL = [(240, 60), (240, 128), (238, 152), (232, 178), (240, 204), (258, 232), (266, 262), (262, 300), (246, 340), (236, 400)]
def trail(x, y):                                                              # how much of the grass is gone: 1 in the middle of the track, 0 away from it
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(np.broadcast(x, y).shape, 1e9)
    for (a, b), (c, e) in zip(TRAIL, TRAIL[1:]): t = np.clip(((x-a)*(c-a)+(y-b)*(e-b))/((c-a)**2+(e-b)**2), 0, 1); d = np.minimum(d, np.hypot(x-a-t*(c-a), y-b-t*(e-b)))
    wide = 17+5*np.sin(x*.05+y*.037)+9*np.clip((150-y)/30, 0, 1); return np.clip(1.05-d/wide, 0, 1)
MATES = [{'rocks', 'bushes'}, {'rocks', 'doorway'}, {'ivy', 'doorway'}, {'fire bowl', 'doorway'}, {'signpost', 'doorway'}]                        # these may touch: bushes lean on the rock, the doorway is set into it, ivy lies on the stone
CAST = [('terra_up', 15, 9, 0, 0), ('locke_up', 14, 11, 0, 0), ('terra_front', 18, 9, 0, 0), ('locke_front', 11, 12, 0, 0), ('terra_up', 16, 14, 0, 0), ('locke_up', 21, 13, 0, 0), ('terra_front', 12, 9, 0, 0), ('locke_front', 24, 16, 0, 0)]
def puffs(pot, top): return [((208, 176), None, 'the boulder the game draws here: ours is of stone'), ((288, 192), None, 'and the other one')]
