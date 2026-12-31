"""The way out of the mines (Map_30011_6, map 322), a cave that climbs along a drop: how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file.  x and y in units are counted from its left and top edge, 16 to a tile.  Heights are real (15 units are one metre).
The room with the switch lies at 0, and steps lead down from it and out to the town. A path climbs from there along the drop (8 to 39), and a long stair cut into the cliff goes up to the room with the secret way in (76)."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROWS = 'Map_30011_6', 2, 0, 30, 38
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
LINE, TOP = range(2)
Z_TOP = 76
# steps cut into the stone: first and last column, upper and lower end, height at both, how many
FLIGHTS = [(15, 16, 448, 464, 8, 0, 3), (20, 21, 336, 352, 25, 16, 3), (20, 21, 304, 320, 34, 25, 3), (20, 22, 272, 288, 39, 34, 2), (21, 21, 217, 262, Z_TOP, 39, 12)]
def climb(y): return sum(ramp(y, a, zt-zb, b, 0) for _, _, a, b, zt, zb, _ in FLIGHTS[:4])+8*ease((448-y)/96)
def ground(k, x, y): return Z_TOP if k == TOP else 0. if x < 232 and y > 420 else climb(y)
STAIRS = [(c, a, b, zt, zb) for c0, c1, a, b, zt, zb, _ in FLIGHTS for c in range(c0, c1+1)]
OUT_X, OUT_Y, SLOPE_OUT, OUT_WIDE = X(11)+8, 526., .62, 5.                  # the steps that lead down and out, towards us: middle, where they begin, how steep, how much wider than one person
def region(c, r): return TOP if r < 14 else LINE
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    if r > 32: return 'steps', lambda y: 1.4*max(0, min(1, (y-OUT_Y)/3))-SLOPE_OUT*max(y-OUT_Y, 0)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
BRIDGES, CHESTS, EXITS = [], [], [(11, (OUT_Y-1)/16, 0, OUT_WIDE)]
SHUT = {(c, r) for c in (9, 10, 12, 13) for r in (33, 34)}                  # black in the original, too: rock beside the steps
HIDDEN = {(25, 9)}                                                          # already under the timber of the upper way
# the upper way into the rock: middle of the opening, how far it is turned (0 looks straight at us), width and height inside, how deep it is
MOUTHS = {'upper': (405., 153.5, math.radians(-38), 38, 42, 64)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_TOP                                             # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(172, 459, 198, 481, LINE), (142, 451, 163, 466, LINE), (106, 464, 130, 500, LINE), (198, 463, 237, 482, LINE), (248, 378, 284, 417, LINE), (298, 250, 337, 273, LINE), (351, 262, 368, 273, LINE), (366, 250, 391, 274, LINE), (355, 236, 380, 273, LINE), (346, 127, 374, 146, TOP), (316, 150, 337, 178, TOP), (384, 154, 417, 173, TOP)]
TUNNELS = [(*[f(*[mouth_xy('upper', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], TOP) for d in range(4, 64, 9)]
SEEN, SKIRT = NOOK+[(353, 296, 366, 354, LINE), (337, 354, 360, 398, LINE), (321, 398, 346, 424, LINE), (305, 424, 332, 446, LINE), (289, 446, 318, 466, LINE)], 26                                         # nothing may cover these, the last ones are the rim of the drop; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(108, 400, 250, 470, 34), (296, 190, 396, 262, 72), (318, 70, 430, 148, 108), (244, 330, 300, 384, 46), (150, 588, 218, 700, 26)]
# the drop beside the path
DEEP = [[(23.3, 18.5), (25.4, 17.4), (28.6, 17.0), (33.0, 20.0), (33.0, 34.0), (26.0, 35.0), (20.0, 33.6), (19.4, 32.4), (19.2, 30.4), (20.0, 28.6), (20.7, 27.0), (21.5, 25.8), (22.4, 24.3), (22.7, 22.4), (22.9, 20.4)]]
BOTTOM = -118
OPEN, SETS = [], []
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines():                                                             # the lever in the wall comes down with its chain when Locke, who stands in front of it, lifts his hands
    from mine_place import lane; z = float(lane(9, 28)[1](456.6))+23.4; who = '152 472 HandsUpB'
    return ['pull 1 152.6 458.6 %.2f 1 0 0 60 0 0 0 %s' % (z, who), 'pull 3 152.6 458.6 %.2f 1 0 0 0 0 0 -6.2 %s' % (z, who)]
SMOKE = ['%d %d -   # the game\'s own fire: ours burns in an iron basket' % q for q in ((184, 449), (312, 241), (376, 241), (360, 113))]
