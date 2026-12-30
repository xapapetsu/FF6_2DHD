"""The storeroom in the mine (Map_30021_4, map 326): how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The floor rises gently (0 to 8) towards the shelves at the back.  A doorway on the left leads out to the upper end of Narshe, steps on the right lead down to the loading place."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30021_4', 1, 12, 23, 37, 26
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
Z_BACK, Z_DOOR = 8, 4
def ground(k, x, y): return Z_BACK*ease((276-y)/84)
STAIRS, BRIDGES, CHESTS = [], [], []
OUT_X, OUT_Y, SLOPE_OUT, OUT_WIDE = X(25)+8, Y(19)+1, .62, 4.                # the steps that lead down and out, towards us: middle, where they begin, how steep, how much wider than one person
def region(c, r): return 0
def lane(c, r):
    if r > 18 and c == 25: return 'steps', lambda y: 1.4*max(0, min(1, (y-OUT_Y)/3))-SLOPE_OUT*max(y-OUT_Y, 0)
    return 0, lambda y: ground(0, X(c)+8, y)
EXITS = [(25, (OUT_Y-1)/16, 0, OUT_WIDE)]
SHUT, HIDDEN = set(), {(18, 14)}                                            # already under the timber of the doorway
# the way into the rock: middle of the opening, how far it is turned (0 looks straight at us, 90 degrees to the right), width and height inside, how deep it is
MOUTHS = {'door': (101.5, 227.5, math.radians(31), 38, 42, 56)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return ground(0, 0, y)                                   # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(76, 240, 104, 262, 0), (96, 236, 134, 262, 0), (100, 254, 128, 290, 0), (126, 194, 156, 222, 0), (156, 164, 210, 224, 0), (206, 160, 268, 196, 0), (238, 188, 268, 226, 0), (148, 288, 192, 312, 0)]
TUNNELS = [(*[f(*[mouth_xy('door', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], 0) for d in range(4, 56, 9)]
SEEN, SKIRT = NOOK[:], 26                                                   # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(44, 130, 170, 226, 48), (156, 84, 292, 170, 84), (OUT_X-34, OUT_Y+62, OUT_X+34, OUT_Y+174, 26)]
DEEP, BOTTOM, OPEN = [], -60, []                                            # solid ground everywhere
SETS = [(208., 299., 44, 49)]                                               # the timber set over the steps: middle x, y, clear width, clear height
RAILS = {'to the lift': [(197.5, 160), (197.5, 180), (197.5, 206)]}
Z_DECK = 45
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines(): return []
SMOKE = []
