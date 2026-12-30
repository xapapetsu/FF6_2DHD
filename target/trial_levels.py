"""The hall of trial (Map_30011_4, map 320), the part of the mine above the shaft, where a wandering light shows the only safe way: how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The hall rises away from us in three terraces, so that every way through the maze can be seen: the low one (0) with the way in, the middle one (24) and the high one (36) with the door."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30011_4', 3, 97, 28, 3, 29
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
LOW, MID, HIGH = range(3)
Z_LOW, Z_MID, Z_HIGH = 0, 24, 36
# steps cut into the stone: first and last column, upper and lower end, height at both, how many
FLIGHTS = [(c, c, Y(11)+.5, Y(12)-.5, Z_HIGH, Z_MID, 3) for c in (109, 112, 116)]+[(c, c, Y(15)+1, Y(17)-1, Z_MID, Z_LOW, 6) for c in (106, 109, 112, 116)]
def ground(k, x, y): return (Z_LOW, Z_MID, Z_HIGH)[k]
STAIRS = [(c, a, b, zt, zb) for c0, c1, a, b, zt, zb, _ in FLIGHTS for c in range(c0, c1+1)]
BRIDGES = []
OUT_X, OUT_Y, SLOPE_OUT, OUT_WIDE = X(111)+8, 383., .62, 4.                 # the steps that lead down and out, towards us: middle, where they begin, how steep, how much wider than one person
def region(c, r): return HIGH if r < 12 and not (r == 11 and c not in (109, 112, 116)) else MID if r < 17 else LOW
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    if r > 23 and c == 111: return 'steps', lambda y: 1.4*max(0, min(1, (y-OUT_Y)/3))-SLOPE_OUT*max(y-OUT_Y, 0)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
CHESTS, EXITS = [], [(111, (OUT_Y-1)/16, 0, OUT_WIDE)]
SHUT, HIDDEN = set(), {(111, 7)}                                            # already under the timber of the doorway
# the doorway on top: middle of the opening, how far it is turned (0 looks straight at us), width and height inside, how deep it is
MOUTHS = {'door': (232., 143., 0., 25, 39, 58)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_HIGH                                            # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(202, 147, 224, 162, HIGH), (240, 147, 264, 162, HIGH), (300, 138, 340, 162, HIGH), (110, 214, 130, 242, MID), (334, 254, 364, 306, LOW), (188, 338, 212, 356, LOW), (256, 340, 274, 356, LOW)]
TUNNELS = [(*[f(*[mouth_xy('door', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], HIGH) for d in range(4, 58, 9)]
SEEN, SKIRT = NOOK[:], 26                                                   # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(150, 60, 314, 146, 66), (OUT_X-34, OUT_Y+62, OUT_X+34, OUT_Y+174, 26)]
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []                                  # solid ground everywhere
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)
def part_lines(): return ['door 232 128 1 2', 'light FF6_B065 1', 'light FF6_B066 2']      # the door opens when somebody uses it; the lights of the trial shine on everything around them, the golden one too
SMOKE = []
