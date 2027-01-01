"""South Figaro, the harbour town (Map_20070, map 38): how high everything lies and what the ground is made of.  Used by port_scene.py, port_write.py and port_check.py.
x and y are pixels of the original map (16 to a tile, y grows to the south), heights are real (15 units are one metre).
The flat original draws whatever lies higher up further up the picture, and a wall below it.  Seen through our camera (42 degrees down) a real wall of height h covers 1.11 h of the picture, so the walks on the town wall lie
further south here than the game has them: then the foot of every wall, and every street behind one, is exactly where the game lets people walk.  stand() knows that, for people; everything else in here are real places."""
import math, numpy as np
MAP, COLS, ROWS = 'Map_20070', 64, 64
WATER, CANAL_BED, SEA_BED = -15., -36., -60.                                                       # the harbour lies one metre below the streets
WALL, TERRACE = 50., 25.                                                                           # the walk on the town wall, and the landing halfway down in the south
UP, HALF = 48., 24.                                                                                # how much further south people are up there than the game says
AREA = (-300, -330, 1330, 1420)

# ---- where people stand
LADDER = (648., 279.)                                                                              # its middle, and the wall it leans on
def _way(y, *k): return float(np.interp(y, [a for a, b in k], [b for a, b in k]))
def stand(c, y, upper):                                                                            # column of the map, way down the map -> how high, and how far to the south of it
    if c == 40 and 200 <= y < 290 and (upper or y > 222):                                          # up the ladder
        return _way(y, (222, WALL), (285, 0.)), _way(y, (200, 200+UP), (221, LADDER[1]-10), (226, LADDER[1]+3.4), (284, LADDER[1]+10.2), (290, 291))-y      # just in front of the rungs
    if 40 <= c <= 42 and 616 <= y < 680 and upper: return _way(y, (623, WALL), (632, 44.), (648, 36.2), (664, 28.4), (672, TERRACE)), _way(y, (616, 616+UP), (630, 685), (666, 685), (680, 704))-y      # the flight from the wall down to the landing runs west along the wall: people take it slantwise, one tile west for each tile south
    if 36 <= c <= 38 and 704 <= y < 760 and (upper or c != 38): return _way(y, (704, TERRACE), (712, 17.8), (728, 8.7), (743, 0.)), _way(y, (704, 729), (711, 745), (745, 745), (760, 760))-y      # and the one from the landing to the street
    if upper: return (TERRACE, HALF) if y >= 640 or (c < 39 and y > 620) else (WALL, UP)
    return 0., 0.

# ---- the town wall: what one can walk on, and the landing in the south
TOP = [(148, 188, 204, 448), (116, 392, 204, 448), (148, 188, 312, 208), (276, 136, 636, 200), (596, 136, 636, 276), (596, 204, 764, 276), (724, 204, 764, 400), (628, 380, 764, 596), (596, 412, 764, 532), (628, 532, 716, 676)]
LANDING = [(560, 684, 720, 736), (560, 640, 576, 736), (624, 676, 720, 736)]
GAPS = {'S': [(638, 276, 658), (668, 676, 694), (612, 736, 633)], 'E': [(204, 210, 270)], 'W': [], 'N': [(700, 412, 701), (576, 684, 624)]}              # where there is no rail: at the ladder, at the stairs, where a house stands.  side: (from, where, to)
TUNNELS = [(416, 448)]                                                                              # the river goes under the north wall here

def inside(rects, x, y): return any(a <= x < c and b <= y < d for a, b, c, d in rects)
def edges(rects, step=4):                                                                          # the outline of some rectangles together: side, where, from, to
    x0, y0, x1, y1 = min(r[0] for r in rects)-step, min(r[1] for r in rects)-step, max(r[2] for r in rects)+step, max(r[3] for r in rects)+step; nx, ny = (x1-x0)//step, (y1-y0)//step
    m = np.array([[inside(rects, x0+(i+.5)*step, y0+(j+.5)*step) for i in range(nx)] for j in range(ny)]); out = []
    for name, a, b in (('S', m[:-1] & ~m[1:], 0), ('N', ~m[:-1] & m[1:], 0), ('E', m[:, :-1] & ~m[:, 1:], 1), ('W', ~m[:, :-1] & m[:, 1:], 1)):
        a = a.T if b else a
        for k in range(a.shape[0]):
            i = 0
            while i < a.shape[1]:
                if not a[k, i]: i += 1; continue
                j = i
                while j < a.shape[1] and a[k, j]: j += 1
                out.append((name, (x0 if b else y0)+(k+1)*step, (y0 if b else x0)+i*step, (y0 if b else x0)+j*step)); i = j
    return out

# ---- water, by tiles: column from, column to, row from, row to (both included)
CANALS = [(25, 27, -21, 2), (26, 28, 3, 8), (26, 27, 9, 21), (23, 25, 20, 20), (22, 25, 21, 21), (22, 23, 22, 23), (16, 23, 26, 27), (22, 27, 28, 29), (30, 34, 20, 23), (32, 34, 26, 27), (30, 34, 28, 29), (25, 26, 30, 34), (25, 26, 37, 45), (44, 45, -21, 12)]
SEA = [(-20, 7, 44, 90), (8, 12, 49, 90), (13, 17, 51, 90), (18, 20, 78, 90), (21, 24, 51, 90), (25, 26, 46, 90), (27, 32, 47, 90), (33, 46, 50, 90), (47, 52, 45, 90), (53, 84, 36, 90)]
def wet(c, r): return any(a <= c <= b and p <= r <= q for a, b, p, q in CANALS+SEA)
def salt(c, r): return any(a <= c <= b and p <= r <= q for a, b, p, q in SEA)
MOUTHS = [(352, 384, 416, 11), (416, 448, 200, 0), (400, 432, 640, 7), (480, 512, 448, 11), (432, 448, 448, 11)]      # where water comes out from under something, seen from the south: x from, to, the bank it comes out of, how high its vault begins over the water (0: see the wall)
PAVED = [(-20, 8, 43, 43), (8, 8, 43, 48), (8, 13, 48, 48), (13, 13, 48, 50), (13, 24, 50, 50), (18, 20, 51, 77), (24, 24, 45, 50), (27, 27, 42, 46), (27, 33, 46, 46), (33, 33, 46, 49), (33, 46, 49, 49), (46, 46, 44, 49), (46, 52, 44, 44), (52, 52, 35, 44), (48, 84, 33, 35)]      # big grey slabs along the water
def slab(c, r): return any(a <= c <= b and p <= r <= q for a, b, p, q in PAVED)
STREET = [(70, 400, 480, 590), (112, 448, 480, 720), (128, 560, 760, 800), (208, 300, 640, 480), (344, 204, 640, 640), (480, 480, 592, 800), (716, 590, 800, 720), (128, 704, 400, 800)]      # cobbles, roughly; whatever is water, slab, house or garden is taken out of it
ROADS = [([(0, 470), (60, 466), (110, 470)], 30), ([(376, -330), (376, 40), (384, 96), (352, 116), (300, 120), (230, 118), (170, 140), (128, 190), (126, 290), (104, 350), (84, 400), (72, 450)], 21), ([(480, -330), (474, 40), (484, 130)], 20), ([(688, -330), (690, 60), (664, 120), (668, 190)], 20), ([(756, -330), (760, 120), (784, 190), (792, 330), (800, 470), (812, 540)], 20), ([(780, 520), (900, 556), (1330, 556)], 26)]      # worn by feet and wheels: points, half width
GREENS = [('a', 208, 307, 240, 384, 'ES'), ('b', 256, 336, 336, 384, 'WSE'), ('c', 384, 352, 456, 392, 'NWSE'), ('d', 384, 404, 456, 448, 'NWE'), ('e', 476, 416, 512, 448, 'WE'), ('f', 512, 512, 544, 560, 'NWE'), ('g', 562, 496, 592, 560, 'NW'), ('h', 752, 643, 784, 700, 'WS')]      # gardens with a kerb of cut stone: which sides have one
HIGH_GREENS = [('i', 640, 464, 704, 576, 'WS')]                                                      # and the one on the town wall
BEDS = [(216, 318, 0), (296, 344, 0), (312, 344, 0), (424, 376, 0), (440, 376, 0), (408, 424, 0), (440, 424, 0), (488, 424, 0), (760, 654, 0)]      # flower beds: their middles
SHRUBS = [(217, 340, 7), (217, 358, 7), (280, 345, 7), (280, 361, 7), (56, 554, 7), (56, 570, 7)]                     # clipped round bushes: place, radius

# ---- what stands on the ground: the houses as boxes (see port_scene.py), for the ground under them and for the plants that keep away: x0, y0, x1, y1
HOUSES = dict(mansion=(208, 223, 400, 259), side=(208, 259, 272, 307), hall=(272, 250, 352, 336), armour=(448, 208, 512, 291), arms=(528, 208, 592, 291), between=(512, 208, 528, 256), mill=(480, 384, 576, 416), recess=(656, 304, 720, 364), stable=(112, 486, 192, 544), barn=(192, 476, 224, 512),
              inn=(224, 562, 384, 611), pub=(320, 562, 384, 691), wing=(384, 592, 480, 640), lean=(432, 640, 480, 672), corner=(384, 640, 400, 656), bay_house=(496, 566, 544, 662), middle=(544, 566, 576, 640), terrace_house=(576, 566, 624, 683),
              store=(32, 640, 128, 688), old_a=(160, 640, 208, 742), old_back=(144, 628, 208, 672), old_b=(208, 676, 256, 706), old_c=(256, 672, 304, 784), quay_a=(720, 592, 784, 643), quay_b=(784, 590, 832, 704))
OPEN_UNDER = {'inn': (288, 562, 320, 611), 'stable': (112, 486, 192, 544)}                            # the alley below the upper floor of the inn, and the stable with its wide gate: the street goes on in there
def built(x, y, more=0.): return any(a-more <= x < c+more and b-more <= y < d+more for n, (a, b, c, d) in HOUSES.items() if not (n in OPEN_UNDER and OPEN_UNDER[n][0]+more <= x < OPEN_UNDER[n][2]-more))
DOORS = [('mansion', 248, 307, 0), ('mansion east', 376, 259, 0), ('armour', 472, 291, 0), ('arms', 568, 291, 0), ('inn', 248, 611, 0), ('pub', 360, 691, 0), ('quay', 744, 643, 0), ('terrace', 600, 683, TERRACE), ('items', 712, 547, WALL)]      # middle, front of the wall it is in, height of its sill.  The game opens a door for whoever stands on the last tile in front of it, so the wall is just north of that tile
GAME_DOORS = [(15, 18), (23, 15), (29, 17), (35, 17), (15, 37), (22, 42), (46, 39), (37, 40), (44, 30)]                  # where the game's own doors are, in the same order
BOATS = [('row', 470., 806., -1.95, 66., 25., 11., 4.6, (456, 749.6)), ('sail', 592., 842., 3.06, 98., 34., 14., 6.5, (568, 797.6), (616, 797.6)), ('canvas', 74., 748., .28, 62., 24., 10.5, 4.4, None, (56, 701.6)), ('net', 262., 912., 1.50, 68., 26., 11., 4.6, None, (290.4, 844))]      # kind, middle, which way the bow points (0 east, 1.57 south), length, width, height of its side, how deep it lies, and what its bow and its stern are tied to
PUMPS, PUMP_FOOT = [(432., 262.), (528., 424.)], 5.                                                                # the bucket chains that lift water out of the canal
HIDDEN = [(2, 43), (6, 31), (15, 45), (15, 47), (14, 28), (22, 18), (32, 16)]                        # something the game lets one search: a barrel or a crate stands there
