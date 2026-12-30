"""The loading place in the mine (Map_30021_3, map 325): how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file.  x and y in units are counted from the left and top edge of the part the game shows, 16 to a tile.  Heights are real (15 units are one metre).
The track comes out of the rail mine's side tunnel into the upper place (20), where ore slides from a gallery into the tubs, and runs down through a timbered cut to the lower place (0).  Steps lead up from there to the storeroom."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROWS = 'Map_30021_3', 1, 50, 25, 30
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
LINE = 0; Z_UP = 20
def climb(y): return Z_UP*ease((378-y)/150)
def ground(k, x, y): return climb(y)
# steps cut into the stone, they go on inside the rock: first and last column, upper and lower end, height at both, how many
FLIGHTS = [(57, 57, 290., 399., 48., 0., 11)]
STAIRS = [(c, a, b, zt, zb) for c0, c1, a, b, zt, zb, _ in FLIGHTS for c in range(c0, c1+1)]
def region(c, r): return LINE
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    return LINE, climb
BRIDGES, CHESTS, EXITS = [], [], []
SHUT, HIDDEN = set(), {(57, 11), (57, 21)}                                  # already under the timber of the doorways
# ways into the rock: middle of the opening, how far it is turned (0 looks straight at us, 90 degrees to the right), width and height inside, how deep it is
MOUTHS = {'west': (118.5, 179.5, math.radians(31), 40, 42, 56), 'steps': (120., 351., 0., 27, 43, 56)}
def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)                 # u to the right along the opening, v forward out of it
def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
def mouth_z(m, y): return Z_UP if m == 'west' else ramp(y, *(FLIGHTS[0][k] for k in (2, 4, 3, 5)))                                    # how high its floor lies
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(150, 104, 264, 162, LINE), (222, 158, 262, 212, LINE), (92, 194, 118, 214, LINE), (112, 188, 150, 210, LINE), (152, 374, 188, 402, LINE), (240, 370, 278, 402, LINE), (226, 336, 264, 372, LINE), (198, 430, 236, 486, LINE)]
TUNNELS = [(*[f(*[mouth_xy('west', u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], LINE) for d in range(4, 56, 9)]
SEEN, SKIRT = NOOK[:], 26                                                   # nothing may cover these; how far the ground goes on under the rock
NOOK += TUNNELS
HINTS = []
def mend(zs, xx, yy): pass
LIGHTER = [(56, 84, 190, 180, 62), (140, 44, 282, 124, 92), (64, 290, 176, 350, 88)]
DEEP, BOTTOM, OPEN = [], -60, []                                            # solid ground everywhere
# timber sets that hold the roof up: middle x, y, clear width, clear height
SETS = [(208., 277., 43, 49), (216., 323., 36, 47)]
PLATES = [(216., 184.)]
RAILS = {'from the rail mine': [(90, 131), (103, 153), (116, 172.5), (134, 182.6), (160, 184), (190, 184), (205.5, 184)], 'under the chute': [(216, 173.5), (216, 160), (216, 140), (216, 121)], 'to the lower place': [(216, 194.5), (216, 230), (216, 280), (216, 330), (216, 380), (216, 430), (216, 477)]}
Z_DECK = Z_UP+37
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
def part_lines(): return []
SMOKE = ['168 353 -   # the game\'s own fire: ours burns in an iron basket']
