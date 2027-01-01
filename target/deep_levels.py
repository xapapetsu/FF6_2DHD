"""The deep hall in the cave of South Figaro (Map_30031_2, map 330): how high everything lies.  See mine_place.py.
Tiles are numbered as in the original map file.  x and y in units are counted from its left and top edge, 16 to a tile.  Heights are real (15 units are one metre).
From the spring one comes down into the upper hall (24). Steps lead from there to the chasm. On the right a passage falls to the low hall (0), with steps to the bend and others to the shelf (34), which lies over everything else on the left."""
from south_ground import *
MAP, GROUNDS, COL, COLS, ROWS = 'Map_30031_2', 3, 0, 42, 31
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
HALL, SHELF, LEDGE = range(3); Z_HALL, Z_SHELF, Z_LEDGE = 24, 34, 58
def hall(x, y):
    if x >= 400 and y > 310: return 7*ease((x-400)/150)                       # the arm to the right climbs a little
    if y > 380: return 0.
    if x >= 336 and y > 190: return Z_HALL*(1-ease((y-192)/150))      # the passage down
    if 168 <= x < 232 and y > 208: return Z_HALL-12*ease((y-212)/76)        # the passage that ends below the edge of the shelf: a drop one cannot climb
    if 168 <= x < 232 and y < 146: return Z_HALL+16*ease((146-y)/76)        # up to the spring
    return float(Z_HALL)
def shelf(x, y): return Z_SHELF-6*ease((190-x)/60)*ease((y-310)/80)
def ground(k, x, y): return hall(x, y) if k == HALL else shelf(x, y) if k == SHELF else Z_LEDGE
# steps cut into the stone, two of them go on inside the rock: column, upper and lower end, height at both, how many
FLIGHTS = {'to the chasm': (6, 62., 140., 72., 24., 11), 'to the bend': (19, 318., 405., 52., 0., 12), 'to the shelf': (15, 374., 419., 34., 0., 9)}
STAIRS = [q[:5] for q in FLIGHTS.values()]
def region(c, r): return SHELF if r >= 18 and (c <= 10 or 19 <= r <= 23 and c <= 16 or 19 <= r <= 25 and c <= 12) else HALL
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: stairway(y, a, b, zt, zb)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
# the passage in the middle goes on under the shelf in the original. Here it ends before its edge: whoever walks on is held there
BELOW = {(12, 19): (lambda y: 12., lambda y: y-Y(19)+16), **{(c, 18): (lambda y: hall(200, y), lambda y: max(0., y-Y(19)+16)) for c in (11, 12, 13)}}
OUTS, BRIDGES, CHESTS, EXITS = {}, [], [(35, 23), (5, 18)], []
SHUT = set(CHESTS); HIDDEN = {(6, 4), (6, 5), (12, 2), (12, 3), (19, 20), (19, 21)}      # already inside the doorways
MOUTHS = {'to the spring': (X(12)+8, 68., 0., 27, 41, 60), 'to the chasm': (X(6)+8, 96., 0., 27, 41, 56), 'to the bend': (X(19)+8, 357., 0., 27, 41, 58)}
mouth_xy, mouth_uv = ways(MOUTHS)
def mouth_z(m, y): return hall(200, y) if m == 'to the spring' else ramp(y, *(FLIGHTS[m][k] for k in (1, 3, 2, 4)))
BOWLS = [(X(8)+8, 137., -5.2e4), (X(21)+14, 86., -5.2e4), (X(8)+8, 394., -4.6e4)]      # where the game has its fires: a little further forward, so that they stand on the floor
NOOK = [(X(7)+4, 128, X(10), 146, HALL), (X(20)+6, 74, X(23), 98, HALL), (X(7)+2, 384, X(10)-2, 402, SHELF), (X(33), Y(21)+10, X(36)+2, Y(24), HALL), (X(4), Y(17)+8, X(6)+2, Y(19), SHELF), (X(10), Y(28), X(10)+1, Y(28)+1, SHELF)]
SEEN, SKIRT, HINTS = NOOK[:5], 24, []
NOOK += [(X(14)+14, Y(5)+2, X(17)+2, Y(8)-4, LEDGE)]+tunnels(MOUTHS, mouth_xy, ['to the spring'], HALL)
LIGHTER = [(150, 0, 260, 66, 62), (50, 30, 180, 128, 66), (250, 290, 370, 352, 62), (296, 30, 420, 84, 46), (96, 340, 180, 384, 52)]
def mend(zs, xx, yy): pass
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []
in_hole = nothing
def part_lines(): return ['chest %d %d %d %d' % (X(c)+8, Y(r)+8, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CHESTS)]
SMOKE = ['%d %d -   # the game\'s own fire: ours burns in a bowl of stone' % q for q in ((136, 137), (344, 73), (136, 393))]
