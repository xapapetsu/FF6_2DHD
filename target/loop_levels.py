"""The repair yard in the mine (Map_30021_5, map 327), a short way between two doors of the upper end of Narshe: how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre)."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30021_5', 1, 102, 22, 2, 19
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ground(k, x, y): return 0.
STAIRS, BRIDGES, CHESTS, EXITS = [], [], [], []
def region(c, r): return 0
def lane(c, r): return 0, lambda y: 0.
SHUT, HIDDEN = set(), {(107, 10), (117, 10)}                                # already under the timber of the doorways
# ways into the rock: middle of the opening, how far it is turned (0 looks straight at us, 90 degrees to the right), width and height inside, how deep it is
MOUTHS = {'left': (85.5, 163.5, math.radians(31), 38, 42, 56), 'right': (250.5, 163.5, math.radians(-31), 38, 42, 56)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return 0.                                                # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(58, 176, 88, 198, 0), (80, 172, 114, 200, 0), (248, 176, 278, 198, 0), (222, 172, 256, 208, 0), (112, 140, 130, 162, 0), (206, 138, 226, 162, 0), (150, 112, 206, 162, 0), (56, 204, 114, 236, 0), (190, 254, 224, 274, 0), (126, 222, 162, 240, 0)]
TUNNELS = [(*[f(*[mouth_xy(m, u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], 0) for m in MOUTHS for d in range(4, 56, 9)]
SEEN, SKIRT = NOOK[:], 26                                                   # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(28, 66, 140, 164, 46), (196, 66, 308, 164, 46), (130, 50, 226, 122, 44)]
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []                                  # solid ground everywhere
PLATES = [(150., 186.), (206., 186.), (150., 219.)]; PLATE_R = 9.
RAILS = {'across': [(160, 186), (180, 186), (196, 186)], 'to the wall': [(216, 186), (226, 186), (238, 186)], 'down': [(150, 196), (150, 202), (150, 209)], 'siding': [(140, 219), (120, 219), (90, 219), (64, 219)], 'to the front': [(206, 196), (206, 220), (206, 240), (206, 264)]}
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines(): return []
SMOKE = ['%d %d -   # the game\'s own fire: ours burns in an iron basket' % q for q in ((120, 145), (216, 145))]
