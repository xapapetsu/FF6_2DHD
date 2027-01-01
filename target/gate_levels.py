"""The last hall of the cave before South Figaro (Map_30031_5, map 333): how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
Steps come down from the bend into the hall (0), and broad ones lead on into the daylight."""
from south_ground import *
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30031_5', 1, 9, 14, 31, 14
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
FLOOR = 0
OUTS = {'daylight': (16, Y(12)-1, 0., .56, 4.)}
FLIGHTS = {'from the bend': (14, 28., 100., 44., 0., 11)}
STAIRS = [q[:5] for q in FLIGHTS.values()]
def ground(k, x, y): return 0.
def mend(zs, xx, yy): pass
def region(c, r): return FLOOR
def lane(c, r):
    for s, a, b, zt, zb in STAIRS:
        if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: stairway(y, a, b, zt, zb)
    f = outward(OUTS, c, Y(r)); return ('steps', f) if f else (FLOOR, lambda y: 0.)
BRIDGES, CHESTS, EXITS = [], [], exits(OUTS)
SHUT, HIDDEN = set(), {(14, 2), (14, 3), (16, 12)}
MOUTHS = {'from the bend': (X(14)+8, 62., 0., 27, 41, 56)}
mouth_xy, mouth_uv = ways(MOUTHS)
def mouth_z(m, y): return ramp(y, *(FLIGHTS[m][k] for k in (1, 3, 2, 4)))
NOOK = [(X(16)+2, Y(4)+8, X(19)+14, Y(7), FLOOR), (X(10)+4, Y(5)-2, X(13), Y(7), FLOOR), (X(18), Y(6)+14, X(20)+17, Y(9)+2, FLOOR)]
SEEN, SKIRT, HINTS = NOOK[:], 24, []
LIGHTER = [(20, 0, 210, 90, 50)]
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []
in_hole = nothing
def part_lines(): return []
