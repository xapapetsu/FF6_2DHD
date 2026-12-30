"""The rail mine (Map_30021_1, map 323), where the first boss waits behind the gate: how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file.  x and y in units are counted from its left and top edge, 16 to a tile.  Heights are real (15 units are one metre).
The track climbs from the way in (0) through a short tunnel to the crossing (10) and on to the hall before the gate (26).  The corner with the save point lies two steps lower."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROWS = 'Map_30021_1', 3, 0, 31, 42
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
LINE, NOOK_, STEP = range(3)                                                # along the track, the corner with the save point, the step between them
Z_MID, Z_HALL, Z_NOOK, Z_STEP = 10, 26, 2, 6
def climb(y): return Z_MID*ease((502-y)/82)+(Z_HALL-Z_MID)*ease((352-y)/118)
def ground(k, x, y): return climb(y) if k == LINE else Z_NOOK if k == NOOK_ else Z_STEP
def region(c, r): return LINE if c > 13 or r < 22 else STEP if c == 13 else NOOK_
def lane(c, r): k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
STAIRS, BRIDGES, CHESTS, EXITS = [], [], [], []
SHUT = {(19, 24)}                                                           # sleepers are stacked there
HIDDEN = {(c, r) for c in range(15, 19) for r in (27, 28, 29)}              # in and right behind the short tunnel
# ways into the rock: middle of the opening, how far it is turned (0 looks straight at us), width and height inside, how deep it is
MOUTHS = {'tunnel': (272., 498., 0., 66, 46, 24), 'side': (344., 371., math.radians(-30), 30, 41, 66), 'north': (328., 125., 0., 51, 48, 74)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_MID if m == 'side' else climb(y)                # how high its floor lies
GATE_Y = 164.                                                               # the wooden gate, across all three tiles in front of the boss
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(264, 158, 296, 180, LINE), (360, 158, 392, 180, LINE), (303, 48, 353, 114, LINE), (218, 322, 241, 368, LINE), (235, 284, 257, 306, LINE), (304, 384, 334, 404, LINE), (172, 344, 200, 370, NOOK_), (304, 494, 330, 518, LINE), (254, 180, 271, 208, LINE), (369, 184, 387, 212, LINE), (146, 350, 172, 370, NOOK_)]
TUNNELS = [(*[f(*[mouth_xy('side', u, v)[i] for u in (-7, 7) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], LINE) for d in range(4, 66, 9)]
SEEN, SKIRT = [q for q in NOOK if q[1] > 100]+[(328, 358, 366, 384, LINE), (222, 640, 290, 770, LINE)], 26      # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(222, 462, 322, 512, 24), (120, 610, 392, 772, 52), (264, 84, 392, 168, 46), (322, 318, 392, 378, 30)]
# no chasm in here
DEEP = []
BOTTOM = -118
# timber sets that hold the roof up: middle x, y, clear width, clear height
SETS = [(264., 262., 54, 50), (264., 324., 54, 50), (264., 531., 54, 50)]
PLATES = [(229.5, 376.), (264., 376.)]; PLATE_R = 9.6                        # iron turn plates where two tracks cross
RAILS = {'to the hall': [(264, 366), (264, 340), (264, 300), (264, 262), (264, 236), (264, 227)], 'to the way in': [(264, 386), (264, 420), (264, 470), (264, 520), (264, 556), (264, 574)], 'between the plates': [(239.5, 376), (247, 376), (254, 376)],
         'into the side tunnel': [(274, 376), (296, 376), (318, 376), (332, 374), (343, 367.5), (351, 355), (359, 341), (374, 315)], 'to the tub': [(229.5, 366), (229.5, 356), (229.5, 346), (229.5, 330)]}
TUB = (229.5, 345.)
OPEN = [(222, 577, 290, 900)]                                               # the boards at the way in, and the snow that lies there
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines(): return ['gate %d %d 1 2 48x48' % (X(20)+8, Y(10)+8)]     # the game's drawing that stands for the gate has no name of its own, but its picture is 48 by 48
SMOKE = ['%d %d -   # the game\'s own fire: ours burns in an iron basket' % q for q in ((184, 337), (280, 145), (376, 145), (312, 497))]
