"""The cave of the frozen esper (Map_30021_2, map 324): how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file; the part the game shows begins at column 73.  x and y in units are counted from its left and top edge, 16 to a tile.  Heights are real (15 units are one metre).
Steps come up out of the rock into the lower cave (0 to 8). A gorge climbs from there to the hall (22), and stairs lead up to the ledge (56) where the esper stands in its ice.
One frozen river runs through all of it: from the fall behind the esper over the ledge, through the hall and down the gorge."""
import math
import numpy as np
MAP, GROUNDS, COL, COLS, ROWS = 'Map_30021_2', 2, 73, 25, 35
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
LINE, SHELF = range(2)
Z_LOW, Z_HALL, Z_SHELF = 8, 22, 56
def climb(y): return Z_LOW*ease((498-y)/94)+(Z_HALL-Z_LOW)*ease((402-y)/98)
def ground(k, x, y): return Z_SHELF if k == SHELF else climb(y)
STAIRS = [(87, Y(12), Y(14.5), Z_SHELF, Z_HALL)]
OUT_X, OUT_Y, SLOPE_OUT = X(86)+8, 492., .62                                # the steps that lead down and out, towards us: middle, where they begin, how steep
def region(c, r): return SHELF if r < 14 else LINE
def lane(c, r):
    for i, (s, a, b, zt, zb) in enumerate(STAIRS):
        if c == s and a <= Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))
    if c == 86 and r == 31: return 'steps', lambda y: -SLOPE_OUT*max(y-OUT_Y, 0)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
BRIDGES, CHESTS, EXITS = [], [], [(86, (OUT_Y-1)/16, 0)]
SHUT, HIDDEN = set(), set()
# more floor than the original shows, for things that stand beside the way and for the corner that people cut: x0, y0, x1, y1, which ground
NOOK = [(168, 464, 194, 490, LINE), (254, 408, 282, 438, LINE), (142, 238, 162, 262, LINE), (134, 384, 160, 408, LINE)]
SEEN, SKIRT, HINTS = NOOK[:3], 20, []
LIGHTER = [(150, 30, 314, 134, 96), (160, 190, 300, 224, 44)]               # the fall behind the esper and the face of the ledge stay visible further up
DEEP, OPEN, BOTTOM = [], [], -118
def in_hole(x, y, grow=0.): return np.zeros(np.shape(x), bool)
# the frozen river: points along its middle with half its width there
RIVER = [[(202, 224, 17), (208, 246, 28), (222, 262, 35), (244, 268, 33), (264, 272, 22)], [(226, 272, 30), (230, 296, 19), (224, 320, 13), (217, 344, 12), (212, 372, 14), (214, 396, 20), (220, 414, 23), (224, 432, 15), (222, 448, 6)]]
def river(x, y):                                                            # how far inside the river a place lies, below 0 outside
    x, y = np.asarray(x, float), np.asarray(y, float); best = np.full(np.broadcast(x, y).shape, -99.)
    for line in RIVER:
        for (ax, ay, aw), (bx, by, bw) in zip(line, line[1:]): dx, dy = bx-ax, by-ay; t = np.clip(((x-ax)*dx+(y-ay)*dy)/(dx*dx+dy*dy), 0, 1); best = np.maximum(best, aw+(bw-aw)*t-np.hypot(x-ax-dx*t, y-ay-dy*t))
    return best+2.2*np.sin(x*.21+1.3*np.sin(y*.13))+1.6*np.sin(y*.27+x*.09)
DEPTH = 9.                                                                  # how deep the bed of the river is under the ice people walk on
def bed(x, y): t = np.clip(river(x, y)/11, 0, 1); return DEPTH*t*t*(3-2*t)*(np.asarray(y) > 224)
def mend(zs, xx, yy): zs[LINE] -= bed(xx, yy).astype(np.float32)
SETS, SMOKE = [], []
ESPER = (X(87)+8, Y(10)+8)
def part_lines(): return ['gate %d %d 1 2 64x66' % ESPER, 'glow %d %d 32x32' % ESPER]      # the game's flat drawing of the ice: as long as it is there, the block of ice stands. The esper itself glows a little
