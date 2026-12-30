"""The shaft (Map_30011_5, map 321), the part of the mine behind the third door in the town: how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The doorway to the next part of the mine lies on top (70). Two flights of steps lead down over a landing (42) to the room beside the shaft (14), a bridge crosses the shaft, and on its other side a path goes down to the way out to the town (0)."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30011_5', 4, 71, 25, 2, 36
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
TOP, MID, HALL, EAST = range(4)
Z_TOP, Z_MID, Z_HALL = 70, 42, 14
# steps cut into the stone: first and last column, upper and lower end, height at both, how many
FLIGHTS = [(82, 82, 172, 208, Z_TOP, Z_MID, 7), (83, 83, 236, 272, Z_MID, Z_HALL, 7)]
def ground(k, x, y): return Z_HALL*ease((420-y)/72) if k == EAST else (Z_TOP, Z_MID, Z_HALL)[k]
STAIRS = [(c, a, b, zt, zb) for c0, c1, a, b, zt, zb, _ in FLIGHTS for c in range(c0, c1+1)]
BRIDGES = [(X(85), Y(20), X(88), Y(21), 'x', Z_HALL, Z_HALL)]
OUT_X, OUT_Y, SLOPE_OUT, OUT_WIDE = X(87)+8, 463., .62, 4.                  # the steps that lead down and out, towards us: middle, where they begin, how steep, how much wider than one person
def region(c, r): return EAST if c > 85 or r > 22 else TOP if r < 13 and not (c == 82 and r == 12) else MID if r < 16 else HALL
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    for x0, y0, x1, y1, _, z, _ in BRIDGES:
        if x0 <= X(c) < x1 and y0 <= Y(r) < y1: return 'bridge', lambda y: z
    if r > 28 and c == 87: return 'steps', lambda y: 1.4*max(0, min(1, (y-OUT_Y)/3))-SLOPE_OUT*max(y-OUT_Y, 0)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
CHESTS, EXITS = [], [(87, (OUT_Y-1)/16, 0, OUT_WIDE)]
SHUT, HIDDEN = set(), {(79, 7)}                                             # already under the timber of the doorway
# the doorway on top: middle of the opening, how far it is turned (0 looks straight at us), width and height inside, how deep it is
MOUTHS = {'upper': (136., 139., 0., 38, 42, 64)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_TOP                                             # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(92, 128, 116, 150, TOP), (156, 126, 184, 146, TOP), (96, 156, 128, 178, TOP), (190, 158, 208, 172, TOP), (158, 224, 178, 252, MID), (220, 266, 238, 290, HALL), (160, 284, 192, 306, HALL), (288, 268, 310, 312, EAST), (287, 384, 303, 408, EAST), (162, 422, 196, 464, EAST)]
TUNNELS = [(*[f(*[mouth_xy('upper', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], TOP) for d in range(4, 64, 9)]
SEEN, SKIRT = NOOK+[(176, 336, 226, 356, HALL), (222, 296, 236, 318, HALL), (266, 336, 276, 366, EAST), (246, 372, 260, 394, EAST), (200, 406, 244, 420, EAST)], 26      # nothing may cover these, the last ones are the rim of the shaft; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = [(X(85), Y(17), X(86), Y(20), HALL), (X(81), Y(21), X(85), Y(23), HALL)]
def mend(zs, xx, yy): pass
LIGHTER = [(70, 60, 214, 146, 102), (222, 210, 312, 278, 66), (OUT_X-34, OUT_Y+62, OUT_X+34, OUT_Y+174, 26)]
# the shaft
DEEP = [[(85.7, 17.3), (87.7, 17.0), (88.0, 19.0), (88.0, 21.6), (87.6, 22.6), (86.8, 23.5), (86.0, 24.4), (85.8, 25.4), (84.0, 26.0), (82.8, 26.9), (81.6, 26.4), (81.2, 24.4), (81.6, 22.6), (84.2, 22.0), (85.0, 21.2), (85.3, 19.4)]]
BOTTOM = -118
OPEN, SETS = [(231, 314, 266, 347)], []                                      # the shaft is open on both sides of the bridge
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines(): return []
SMOKE = ['%d %d -   # the game\'s own fire: ours burns in an iron basket' % q for q in ((120, 129), (152, 129))]
