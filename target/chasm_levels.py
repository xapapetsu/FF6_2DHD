"""The chasm in the cave of South Figaro (Map_30031_3, map 331): how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
A crack splits the mountain here. A bridge of boards leads over it to a niche with a chest."""
from south_ground import *
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30031_3', 1, 38, 17, 4, 14
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
FLOOR = 0
OUTS = {'down': (41, Y(9)+9, 0., .60, 0.)}
def ground(k, x, y): return 0.
def mend(zs, xx, yy): pass
def region(c, r): return FLOOR
STAIRS, CHESTS, EXITS = [], [(52, 10)], exits(OUTS)
BRIDGES = [(X(48)-3, Y(9), X(51)+3, Y(10), 'x', 0, 0)]
def lane(c, r):
    if 48 <= c <= 50: return 'bridge', lambda y: 0.
    f = outward(OUTS, c, Y(r)); return ('steps', f) if f else (FLOOR, lambda y: 0.)
SHUT, HIDDEN = set(CHESTS), {(41, 10)}
MOUTHS = {}; mouth_xy, mouth_uv = ways(MOUTHS)
def mouth_z(m, y): return 0.
NOOK = [(X(51)+4, Y(8)+6, X(54)+4, Y(11)+10, FLOOR), (X(46), Y(8), X(48)-2, Y(10)+12, FLOOR)]
SEEN, SKIRT, HINTS = NOOK[:], 24, []
LIGHTER = [(30, 20, 250, 110, 40)]
DEEP = [[(47.7, 4.6), (49.0, 3.0), (51.0, 5.0), (51.3, 8.0), (51.2, 10.6), (51.0, 12.5), (52.0, 15.0), (52.4, 19.0), (47.2, 19.0), (47.0, 15.0), (47.9, 12.4), (47.6, 10.0), (47.9, 8.0)]]      # the crack, in tiles
BOTTOM, OPEN, SETS = -120, [], []
in_hole = nothing
def part_lines(): return ['chest %d %d %d %d' % (X(c)+8, Y(r)+8, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CHESTS)]
