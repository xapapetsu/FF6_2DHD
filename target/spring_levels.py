"""The spring in the cave of South Figaro (Map_30031_1, map 329): how high everything lies.  See mine_place.py.
Columns are numbered as in the original map file, rows from the first one the game shows (ROW).  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre).
The way in from the hollow comes up to the spring (0). Its basin is paved and a good metre deep; the water runs off to the left under the rock.  Steps on the right lead down into the deep hall."""
from south_ground import *
MAP, GROUNDS, COL, COLS, ROW, ROWS = 'Map_30031_1', 1, 38, 24, 17, 28
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
BANK = 0
OUTS = {'daylight': (47, Y(22)+9, 0., .56, 0.), 'down': (55, Y(14)+10, 0., .60, 0.)}
WATER, DEPTH = -3.2, 15.                                                    # how high the water stands, how deep the basin is
# the basin: x0, y0, x1, y1 of its parts.  Above 0 inside
BASIN = [(X(43)+10, Y(8)-4, X(51)-1, Y(11)+13), (X(44)+14, Y(11), X(46)-3, Y(14)+6), (X(45), Y(13)+4, X(46)+7, Y(15)-1), (X(49)-1.5, Y(11), X(50)+1.5, Y(13)+14)]
def pool(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); d = np.full(np.broadcast(x, y).shape, -99.)
    for x0, y0, x1, y1 in BASIN: d = np.maximum(d, np.minimum(np.minimum(x-x0, x1-x), np.minimum(y-y0, y1-y)))
    return d+1.3*np.sin(x*.23+1.2*np.sin(y*.17))+1.1*np.sin(y*.31+x*.07)
def bed(x, y): t = np.clip(pool(x, y)/5.5, 0, 1); return DEPTH*t*t*(3-2*t)
def ground(k, x, y): return 0.
def mend(zs, xx, yy): zs[BANK] -= bed(xx, yy).astype(np.float32)
def region(c, r): return BANK
TURTLE = (45, 10)
SMOKE = ['120 176 =   # the turtle does not shine']
def lane(c, r):
    if (c, r) == TURTLE: return 'swims', lambda y: WATER-1.6
    f = outward(OUTS, c, Y(r)); return ('steps', f) if f else (BANK, lambda y: 0.)
STAIRS, BRIDGES, CHESTS, EXITS = [], [], [], exits(OUTS)
SHUT, HIDDEN = set(), {(47, 7), (47, 23), (55, 15)}                         # already inside the doorways
# the doorway behind the water: nobody gets there yet
MOUTHS = {'behind the water': (X(47)+8, Y(8)+1, 0., 27, 41, 58)}
mouth_xy, mouth_uv = ways(MOUTHS)
def mouth_z(m, y): return 0.
NOOK = [(X(43)+8, Y(8)+2, X(51)-2, Y(11)+14, BANK), (X(44)+12, Y(11), X(46)+2, Y(15)-2, BANK), (X(49), Y(11), X(50), Y(14), BANK), (X(46)+8, Y(7), X(48)+8, Y(9), BANK), (X(50)+10, Y(8)+14, X(56)-2, Y(12), BANK), (X(48), Y(15), X(50)+4, Y(17)+2, BANK)]
SEEN, SKIRT, HINTS = [NOOK[0], NOOK[1], NOOK[2], NOOK[4]], 24, []
NOOK += tunnels(MOUTHS, mouth_xy, ['behind the water'], BANK)
LIGHTER = [(70, 50, 300, 150, 46)]                                          # the wall behind the spring stays visible further up
DEEP, BOTTOM, OPEN, SETS = [], -60, [], []
in_hole = nothing
def part_lines(): return []
