"""The bend in the cave of South Figaro (Map_30031_4, map 332): how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The highest point of the way: steps lead down on both sides, on the right back into the deep hall, on the left to the last hall before South Figaro."""
from south_ground import *
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30031_4', 1, 51, 13, 46, 13
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
FLOOR = 0
OUTS = {'to the gate': (55, Y(10)+9, 0., .60, 0.), 'to the deep hall': (61, Y(10)+9, 0., .60, 0.)}
def ground(k, x, y): return 0.
def mend(zs, xx, yy): pass
def region(c, r): return FLOOR
def lane(c, r): f = outward(OUTS, c, Y(r)); return ('steps', f) if f else (FLOOR, lambda y: 0.)
STAIRS, BRIDGES, CHESTS, EXITS = [], [], [], exits(OUTS)
SHUT, HIDDEN = set(), {(55, 11), (61, 11)}
MOUTHS = {}; mouth_xy, mouth_uv = ways(MOUTHS)
def mouth_z(m, y): return 0.
NOOK = [(X(57)+2, Y(6)+2, X(60), Y(7)+4, FLOOR), (X(53)+10, Y(6), X(55)+4, Y(7)+4, FLOOR)]
SEEN, SKIRT, HINTS = NOOK[:], 24, []
LIGHTER = [(20, 20, 200, 104, 34)]
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []
in_hole = nothing
def part_lines(): return []
