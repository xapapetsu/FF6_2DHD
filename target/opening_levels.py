"""The summit above Narshe on the night the story begins (Map_40037): how high everything lies, and what stands where.  The same names as in town_levels.py, so that town_prep.py and town_scene.py can build it too.
It is the place of summit_levels.py before anything happened there: the same bridge, but a broad snowy peak on either side of it.  The original has only a narrow crag on the right, whose way goes down out of the picture; seen from low down that left a bridge that led to a bare column of rock.  The opening text runs over it, and later three armours climb up and look down on the town.
The original draws it in front of a painting of the town.  Here the town is really there, on terraces that climb to a wall of rock, and the camera looks across the valley instead of down (see "view" in worlds/maps.txt).  So everything is made to be seen from the south and from low down.
The armours wait below the edge of the original's picture until they walk.  A ridge in the foreground hides that spot here."""
import math, numpy as np, os
import snow_ways
from town_levels import hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT
MAP, PAVED, WILD, SIZE, COVERS, AREA, PARTS, MARGIN = 'Map_40037', False, True, None, 2, (-260, -664, 1060, 700), ('things', 'ground', 'rocks', 'faces'), 700
STREET, WAYS, TOP = 0, 1, 100.                                                # how high the bridge lies
FILE = os.environ.get('FF6_MAPS', '')+'/narshe_opening/ways.json'; _lanes, _white = {}, []
BRIDGE = (24, 32, 20)                                                         # first and last column, row
FIELD = (17, 12, 22, 27)                                                      # where the armours walk
def collision(m):                                                             # nobody ever walks here freely, so the game has no table for it: the armours' field, the bridge and where it ends
    p = np.array([np.frombuffer(bytes(r), np.uint8).reshape(-1, 4) for r in m.draw(['BottomLayer'])]).astype(float); _white[:] = [p[..., 2] > 100]; col = np.ones(m.w*m.h, int)
    a, b, c, d = FIELD
    for y in range(m.h):
        for x in range(m.w):
            if a <= x <= c and b <= y <= d or (y in (19, 20) and 22 <= x <= 23) or on_bridge(x, y) or (33 <= x <= 35 and y in (19, 20)): col[y*m.w+x] = 0
    return col
def _drop(y, a, b):                                                           # how much the ground falls from one row to the next (see snow_ways.solve)
    if y in (19, 20): return 0, 20
    if y < 19: return (1.9 if y > 13 else 1.), 1.5
    return {21: 13, 22: 43, 23: 10, 24: 6, 25: 3, 26: 2}.get(y, 1), 1             # steep behind the crest
def prepare(walk): _lanes.update(snow_ways.solve(walk, _drop, {(20, 20): TOP})); snow_ways.save(_lanes, FILE)
def tile(x, y):
    if not _lanes: _lanes.update(snow_ways.load(FILE))
    return _lanes[x, y]
on_bridge = lambda x, y: y == BRIDGE[2] and BRIDGE[0] <= x <= BRIDGE[1]
def lane(x, y, upper):
    if on_bridge(x, y): return 'deck', lambda py: TOP
    q = tile(x, y); return WAYS, lambda py: snow_ways.height(q, y, py)
def people(x, v, z):                                                          # behind the crest nobody sees the ground, so the armours go down faster than it does: the last one stops on row 21 when they leave, and has to be out of sight by then
    return min(z, float(np.interp(v, (284, 300, 316, 332, 348, 364, 400), (102, 97, 84, 64, 45, 34, 22)))) if x <= FIELD[2]+1 and v > 284 else z
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 2, [0, 0], (), ()
VALLEY = ((-700, -640, -560, -300, -60, 60, 200), (26, 10, -28, -146, -238, -252, -256))
def valley(y): return np.interp(y, *VALLEY)
SCALE = .8                                                                    # the houses over there are built a little smaller: more of them fit on the slope
def town():                                                                    # the houses over there: x0, y0 (the back), x1, y1 (the front), height of the ground
    r = np.random.default_rng(31); T = np.array([(x*16+8, y*16+8) for x, y in (_lanes or snow_ways.load(FILE))]); out = []
    for i, y in enumerate(range(80, -600, -49)):
        x = -230+r.uniform(0, 60); thick = .92 if y < -100 else .62
        while x < 1010:
            w, d, b = r.uniform(56, 88), r.uniform(38, 44), y+r.uniform(-7, 7)+9*math.sin(x*.011+i*1.7); c = [(u, v) for u in (x, x+w/2, x+w) for v in (b-d, b)]
            lane_ = abs((x+w/2-430-60*math.sin(y*.012))) < 20 and y > -420                                      # a street winds up through the middle
            if min(np.hypot(T[:, 0]-u, T[:, 1]-v).min() for u, v in c) > 205 and r.random() < thick and not lane_: out.append((round(x), round(b-d), round(x+w), round(b), round(float(valley(b-d/2))+r.uniform(-3, 5))))
            x += w+r.choice((4, 9, 9, 26))+r.uniform(0, 7)
    return out
def ridge(xx, yy, n):                                                         # the snowy crest in the foreground.  From the camera it covers whoever stands on rows 22 to 26
    u = xx+30*(n(.014, 63)-.5)*np.clip((yy-440)/40, 0, 1)                                 # the outline is rounded and wanders a little below the crest, otherwise every bend of it shows as a straight crease in the snow
    top = sum(np.interp(u+o, (130, 190, 250, 290, 372, 410, 452, 500), (72, 112, 140, 147, 143, 124, 86, 40)) for o in range(-28, 29, 7))/9+9*(n(.045, 61)-.5); v = yy-(446+9*np.sin(xx*.021+1))-10*(n(.03, 62)-.5); return top-np.where(v < 0, np.minimum(-v*1.9, 24+(-v)*.9), np.minimum(v*.62, 10+v*.42)+.0016*v*v)
def level_heights(xx, yy, one, like):
    import cv2
    n = lambda k, s, d=3: snow_ways.fbm(xx*k, yy*k, s, d); solid = {k: v for k, v in _lanes.items() if not on_bridge(*k)}; x0, y0 = int(xx[0, 0]), int(yy[0, 0])
    near = snow_ways.field(solid, xx, yy, ()); ways = np.zeros(xx.shape, bool)
    for x, y in solid: ways[y*16-y0:y*16+16-y0, x*16-x0:x*16+16-x0] = True
    dist = lambda q: cv2.distanceTransform((~q).astype(np.uint8), cv2.DIST_L2, 5); w = _white[0]; h_, w_ = w.shape; q = np.zeros(xx.shape, np.float32); q[-y0:h_-y0, -x0:w_-x0] = w; q[h_-y0:h_+130-y0, -x0:w_-x0] = w[-1:]; peak = (cv2.GaussianBlur(q, (0, 0), 7) > .5) & (xx < 392) & (yy < 620) | ways
    dw = dist(ways); z = near-.17*np.maximum(dw-12, 0)-.0021*np.maximum(dw-12, 0)**2+13*(n(.019, 14)-.5)*np.clip(dw/26, 0, 1)
    s_ = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); e = xx-530                # the second peak: level where the bridge arrives, then it climbs gently to the right and out of the picture
    peak |= (e > 9*(n(.05, 71)-.5)) & (yy > 276-.16*e+24*(n(.021, 72)-.5)) & (yy < 366+.16*e+26*(n(.023, 73)-.5)) & (xx < 930); far_ = s_((e-50)/80); z = np.where(xx > 470, TOP+34*s_((e-50)/210)+9*s_((318-yy)/60)*far_+9*(n(.021, 74)-.5)*far_, z)
    d = dist(peak); rim = 4+13*np.clip((n(.05, 11)-.34)/.32, 0, 1); a = np.maximum(d-rim, 0); a = np.maximum(a*(.72+.56*n(.016, 12))+7*(n(.05, 13)-.5)*np.clip(a/10, 0, 1), 0)
    z = np.maximum(z-np.interp(a, (0, 9, 26, 38, 60, 84, 130, 230), (0, 40, 96, 116, 206, 256, 320, 400)), np.where(xx < 520, ridge(xx, yy, n), -999)*(~ways)+-999*ways)
    floor = np.interp(yy, *VALLEY)+22*(n(.0085, 30)-.5)+8*(n(.03, 31)-.5)
    for side in (np.clip((40-xx)/300, 0, 1), np.clip((xx-900)/200, 0, 1)): floor = floor+s_(side)*(70+50*n(.012, 33))*s_((60-yy)/300)       # the valley closes to both sides
    top = np.maximum(z, floor); z = top+np.exp(-((z-floor)/26)**2)*7*(d > 40)
    for a_, b_, c_, d_, h__ in town():                                             # level ground for every house
        i_, j_ = np.nonzero((yy[:, 0] > b_-20) & (yy[:, 0] < d_+24))[0], np.nonzero((xx[0] > a_-20) & (xx[0] < c_+20))[0]
        if len(i_) and len(j_): k = np.s_[i_[0]:i_[-1]+1, j_[0]:j_[-1]+1]; X_, Y_ = xx[k], yy[k]; t = s_(1-np.hypot(np.maximum(np.maximum(a_-4-X_, X_-c_-4), 0), np.maximum(np.maximum(b_-3-Y_, Y_-d_-6), 0))/15); z[k] = z[k]*(1-t)+h__*t
    z = z.astype(np.float32); return [z, z]
def broad(x, y, up): return True
STAIRS, STONE_STAIRS, DECKS, LOOSE_DECKS, DEEP, SHELF, FIELDS, FORCE, CRAG, MOUTHS, PICTURE, HOLLOWS, HOUSES, GONE, REDO, ARCHES, BOILERS, FOOT, WALLS, STEPS, SHOWN, STAIR_FEET, FREE, GRATES, GRATINGS, RUTS, STONES_MORE, DOORS = [[] for _ in range(28)]
FOOT = [(5000, 5000, 5010, 5010, 0)]; ROADS = [(5000, 5000, 5010, 5010)]; TERRACES = []; INSIDE, LOOSE, DOORS = set(), set(), set()
COVERED = {(x, y) for x in range(FIELD[0], FIELD[2]+1) for y in range(21, FIELD[3]+1)}      # nobody is meant to be seen there: the ridge stands in front of it
CLEARED = [(528, 300, 700, 352), (548, 326, 564, 350), (352, 326, 372, 348), (276, 246, 312, 272), (262, 390, 404, 520)]      # room for the lantern, the pegs of the ropes and the branch, and no stones on the crest in front of the armours
TREELESS = [(236, 372, 640, 700)]                                              # and no firs right in front of the camera
SOLID_MORE = [(588, 300, 602, 312, 0)]+[(x-5, 314, x+5, 320, TOP) for x in (386, 526)]+[(x-5, 336, x+5, 343, TOP) for x in (386, 526)]
STONES_MORE = [(545, 379, 104.5, 7.5, 0), (557, 377, 105.5, 8.5, 1), (570, 380, 106, 8, 0), (582, 384, 106.5, 9.5, 1), (593, 389, 103, 7, 0), (602, 393, 106, 10, 1), (616, 389, 105, 8, 0), (630, 391, 111, 10.5, 1), (645, 394, 112, 9, 0), (656, 395, 119, 10, 1), (674, 393, 121, 9, 0), (690, 393, 125, 10, 1)]      # boulders in the brim of the second peak
ROCKY, SLIDES, BREAK, SNOW_FINE = False, 1.05, 12, 150
MOUNTAIN = [(306, 182, 112, 27, 25, 30, 36, 0, 0, True), (572, 268, 101, 17, 24, 18, 21, 0, 0, True), (676, 262, 128, 34, 40, 26, 40, 0, 0, True)]
FACING = [(x, y, z) for x in (300, 500) for y in (620, 840) for z in (160, 470)]      # between these places the camera moves: what turns its back on all of them is left out
MATES = [{'bridge', 'rocks'}, {'bridge', 'rock faces'}, {'town', 'trestles'}, {'town', 'rock wall'}, {'trestles', 'rock wall'}, {'town', 'rocks'}, {'trestles', 'rocks'}, {'rock wall', 'rocks'}]      # what may touch: struts let into the rock, sheds built against each other
THIN = .30                                                                    # and slivers narrower than this over there: from that far away they are less than half a dot on the screen
MOONLIGHT = (-.80, -.42, .50)                                                 # from the side, so that the wall of rock has shape
PITCH, TALL = 9., 236.
PRINTS = [(534, 326, 1, -.03, 11), (636, 322, 1, .02, 8), (640, 331, -1, .03, 11)]      # somebody has crossed the bridge
CAST = [('terra_up', 20, 15, 0, 0), ('locke_up', 18, 16, 0, 0), ('locke_front', 21, 17, 0, 0)]
def puffs(pot, top): return []
