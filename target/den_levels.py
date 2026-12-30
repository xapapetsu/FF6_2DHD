"""The moogles' home (Map_30011_3, map 319): how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The hall with the straw beds rises gently towards its back wall (0 to 14).  Behind the rock on its left a low passage leads to the treasure cave: a corridor (14), a few steps, the cave itself (0), and steps up to a small room (20) with a way into the mine."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30011_3', 4, 91, 41, 36, 30
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
HALL, PASS, WEST, ROOM = range(4)
Z_BACK, Z_ROOM = 14, 20
# steps cut into the stone: first and last column, upper and lower end, height at both, how many
FLIGHTS = [(99, 99, Y(14)+1, Y(16)-1, Z_BACK, 0, 4), (104, 104, Y(21)+.5, Y(23)-.5, Z_ROOM, 0, 6)]
def ground(k, x, y): return Z_BACK*ease((Y(22)-y)/(Y(22)-Y(11))) if k == HALL else (0, Z_BACK, 0, Z_ROOM)[k]
STAIRS = [(c, a, b, zt, zb) for c0, c1, a, b, zt, zb, _ in FLIGHTS for c in range(c0, c1+1)]
BRIDGES = []
OUT_X, OUT_Y, SLOPE_OUT, OUT_WIDE = X(121)+8, Y(25)-1, .62, 4.              # the steps that lead down and out, towards us: middle, where they begin, how steep, how much wider than one person
def region(c, r): return HALL if c > 108 else PASS if r < 14 else ROOM if 102 < c < 107 and r < 21 else WEST
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    if r > 24 and c == 121: return 'steps', lambda y: 1.4*max(0, min(1, (y-OUT_Y)/3))-SLOPE_OUT*max(y-OUT_Y, 0)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
CHESTS, EXITS = [(98, 17)], [(121, (OUT_Y-1)/16, 0, OUT_WIDE)]
SHUT, HIDDEN = set(CHESTS), {(106, 19)}|{(c, 10) for c in range(101, 109)}  # already under the timber of the doorway; the passage behind the rock, which the original hides, too
# ways into the rock: middle of the opening, how far it is turned (0 looks straight at us, 90 degrees to the right), width and height inside, how deep it is
MOUTHS = {'back': (248., 311.5, math.radians(-38), 38, 40, 40), 'secret': (282., 168., math.radians(90), 22, 34, 118)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_ROOM if m == 'back' else Z_BACK                 # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(292, 138, 352, 162, HALL), (338, 134, 368, 162, HALL), (401, 134, 482, 162, HALL), (414, 134, 466, 178, HALL), (508, 142, 548, 178, HALL), (545, 178, 567, 246, HALL), (510, 270, 546, 312, HALL), (328, 238, 351, 300, HALL), (430, 350, 466, 368, HALL),
        (90, 262, 112, 300, WEST), (174, 296, 194, 316, ROOM), (183, 316, 194, 334, ROOM), (108, 340, 126, 372, WEST), (238, 366, 258, 392, WEST)]
TUNNELS = [(*[f(*[mouth_xy('back', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], ROOM) for d in range(4, 40, 9)]
SEEN, SKIRT = NOOK+[(238, 318, 274, 338, ROOM)], 26                                                   # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(286, 50, 566, 146, 46), (170, 210, 300, 300, 56), (OUT_X-34, OUT_Y+62, OUT_X+34, OUT_Y+174, 26)]
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []                                  # solid ground everywhere
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)
def part_lines(): return ['chest %d %d %d %d' % (X(c)+8, Y(r)+8, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CHESTS)]
SMOKE = []
