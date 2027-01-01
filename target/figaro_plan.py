"""The fourteen rooms inside Figaro Castle (Map_20051_1 to 14, maps 22 to 35): where people walk, how high everything lies and what moves.  Used by figaro_scene.py and room_heights.py; the environment variable HOUSE says which room.
Where somebody can stand is read from the installed game's own map (tools/extract_maps.py writes it to FF6_MAPS), so nothing of it stands here.  Tiles are numbered as in the original map file, x and y are map units (16 to a tile), 15 units are one metre.
The flat game draws stairs along a wall as a slanted way up or down the picture.  Here they really run along the wall: whoever walks on them stays as far north as the floor they belong to, and only goes up or down (lane() says how far that is from the original)."""
import json, os
STEP = 7.; FLIGHT, RUN = 24., 26.                                          # two stone steps between two parts of a hall; a flight of stairs on two tiles: so high, so long
def tiles(*q): return {(c, r) for a, b, d, e in q for c in range(a, b+1) for r in range(d, e+1)}        # first and last column, first and last row
def up(c0, c1, r, z, to): return (c0, c1, r*16, r*16+16, z, to)             # a strip of steps that fills this row of tiles, from z in the north to `to` in the south
def flat(c0, c1, r0, r1, z): return (c0, c1, r0*16, r1*16+16, z, z)
ROOMS = {       # room: the part of the map that belongs to it (first column, first row, columns, rows); high: floors that are not at 0, the first that fits counts; slants: (tiles, y where they leave the floor, y where they end, height there, height here)
    'entrance': dict(n=1, room=(4, 35, 17, 20), high=[flat(12, 12, 41, 42, 7), flat(9, 15, 41, 43, 7) , up(12, 12, 43, 7, 0), up(9, 11, 44, 7, 0), up(13, 15, 44, 7, 0), up(11, 13, 46, 0, -7), flat(10, 14, 47, 50, -7)],
                     slants=[(tiles((9, 11, 47, 49)), 760, 792, -7, -7-FLIGHT), (tiles((13, 15, 47, 49)), 760, 792, -7, -7-FLIGHT)], doors=[(200, 688, 7, 15.6, 2)], narrow=tiles((12, 12, 41, 50), (11, 11, 43, 47), (13, 13, 43, 47))),
    'engine':   dict(n=2, room=(0, 22, 21, 22), high=[], posts=[(8, 32), (10, 32)], slants=[(tiles((13, 14, 32, 34), (12, 12, 33, 33)), 552, 520, 0, FLIGHT), (tiles((5, 6, 35, 37), (7, 7, 35, 36)), 568, 600, 0, -FLIGHT)], narrow=tiles((7, 7, 30, 33), (9, 9, 30, 33), (11, 11, 30, 33))),
    'prison':   dict(n=3, room=(17, 25, 25, 27), high=[flat(28, 30, 33, 35, 14), up(28, 30, 36, 14, 7), up(24, 35, 43, 7, 0), up(22, 23, 44, 7, 0), up(36, 36, 44, 7, 0), flat(22, 36, 37, 43, 7)],
                     slants=[(tiles((27, 29, 31, 33)), 536, 504, 14, 14+FLIGHT)], doors=[(c*16+8, 672, 7, 15.6, 1) for c in (23, 26, 32, 35)], posts=[(27, 41), (31, 41), (36, 42), (22, 45), (23, 46), (28, 38), (30, 39)], narrow=tiles((23, 23, 37, 41), (26, 26, 37, 41), (32, 32, 37, 41), (35, 35, 37, 41), (29, 30, 37, 40), (23, 26, 45, 47), (32, 34, 45, 47)), blocked=[(36, 42)]),
    'guests':   dict(n=4, room=(39, 36, 20, 30), high=[flat(44, 53, 45, 52, 30), (47, 47, 852, 884, 30, 0)], slants=[(tiles((48, 48, 58, 58), (49, 50, 58, 60), (48, 48, 59, 59)), 936, 968, 0, -FLIGHT)], asleep=[(45, 47, 758.4), (49, 47, 758.4), (45, 51, 823.2), (49, 51, 823.2)], posts=[(45, 56), (49, 56)], doors=[(760, 896, 0, 15.6, 1)], beds=tiles((45, 45, 47, 47), (49, 49, 47, 47), (45, 45, 50, 51), (49, 49, 50, 51)), narrow=tiles((47, 47, 53, 56), (44, 44, 46, 51), (46, 46, 46, 51), (48, 48, 46, 51), (50, 50, 46, 51))),
    'westwing': dict(n=5, room=(59, 36, 15, 19), high=[flat(64, 68, 41, 45, 7), up(64, 68, 46, 7, 0)], slants=[(tiles((64, 66, 41, 44)), 712, 680, 7, 7+FLIGHT)]),
    'royal':    dict(n=6, room=(51, 3, 22, 30), high=[flat(57, 59, 11, 19, 7), up(57, 59, 20, 7, 0), flat(62, 62, 15, 16, 7), up(62, 62, 17, 7, 0), flat(63, 67, 12, 20, 7), up(63, 67, 21, 7, 0)],
                     slants=[(tiles((63, 65, 12, 15)), 248, 216, 7, 7+FLIGHT), (tiles((64, 67, 24, 28)), 392, 424, 0, -FLIGHT)], beds=[(58, 13), (58, 14)], asleep=[(58, 14, 229.)], posts=[(56, 20), (60, 20)], narrow=tiles((57, 57, 12, 15), (59, 59, 12, 15), (67, 67, 26, 28), (62, 63, 24, 26))),
    'library':  dict(n=7, room=(91, 3, 24, 32), high=[flat(98, 98, 11, 15, 7), up(98, 98, 16, 7, 0), flat(108, 108, 11, 15, 7), up(108, 108, 16, 7, 0), flat(99, 107, 11, 17, 7), up(99, 107, 18, 7, 0), flat(97, 97, 11, 18, 7), up(97, 97, 19, 7, 0), flat(109, 109, 11, 18, 7), up(109, 109, 19, 7, 0), (102, 104, 396, 432, 0, -24), flat(102, 104, 27, 30, -24)],
                     slants=[(tiles((96, 98, 24, 26)), 392, 424, 0, -FLIGHT)], posts=tiles((99, 101, 20, 20), (105, 107, 20, 20), (99, 102, 15, 15), (104, 107, 15, 15), (102, 102, 23, 26), (104, 104, 23, 26)), blocked=tiles((99, 101, 20, 20), (105, 107, 20, 20)), narrow=tiles((103, 103, 11, 16), (98, 98, 11, 16), (108, 108, 11, 16), (103, 103, 23, 30))),
    'southwing': dict(n=8, room=(73, 5, 15, 18), high=[flat(78, 82, 10, 13, 7), up(78, 82, 14, 7, 0)], slants=[(tiles((80, 82, 10, 12)), 200, 168, 7, 7+FLIGHT)]),
    'guest':    dict(n=9, room=(74, 36, 17, 22), high=[flat(79, 85, 41, 46, 7), up(79, 85, 47, 7, 0)], slants=[(tiles((83, 85, 41, 44)), 712, 680, 7, 7+FLIGHT), (tiles((79, 82, 49, 53)), 792, 824, 0, -FLIGHT)], beds=[(80, 45)], asleep=[(80, 45, 726.4)], blocked=[(84, 48), (85, 48)], narrow=tiles((79, 79, 44, 46), (81, 81, 44, 46), (79, 79, 51, 53))),
    'greathall': dict(n=10, room=(17, 4, 21, 30), high=[(23, 23, 152, 216, 19, 7), (31, 31, 152, 216, 19, 7), flat(23, 23, 8, 9, 19), flat(31, 31, 8, 9, 19), flat(22, 32, 13, 15, 7), up(22, 32, 16, 7, 0)], doors=[(440, 240, 7, 15.6, 2), (360, 368, 0, 15.6, 1), (520, 368, 0, 15.6, 1)], posts=[(24, 14), (30, 14), (23, 22), (31, 22)]+[(c, r) for c in (25, 29) for r in (18, 21, 24)], narrow=tiles((23, 23, 9, 14), (31, 31, 9, 14), (27, 27, 13, 14))),
    'shopwest': dict(n=11, room=(4, 4, 13, 20), high=[], chests=[(11, 12)], narrow=[(10, 13)]),
    'shopeast': dict(n=12, room=(38, 4, 13, 20), high=[], chests=[(43, 12), (44, 12)]),
    'throne':   dict(n=13, room=(91, 32, 23, 29), high=[up(101, 103, 43, 10, 0), up(96, 100, 44, 10, 0), up(104, 108, 44, 10, 0), flat(101, 103, 40, 42, 10), flat(96, 100, 40, 43, 10), flat(104, 108, 40, 43, 10)], posts=[(c, r) for c in (96, 99, 105, 108) for r in (45, 50, 53)]+[(100, 40), (104, 40), (101, 41), (103, 41)], blocked=[(101, 41), (103, 41)], narrow=tiles((97, 98, 43, 45), (106, 107, 43, 45), (97, 98, 54, 55), (106, 107, 54, 55), (101, 103, 55, 56))),
    'landing':  dict(n=14, room=(115, 3, 17, 17), high=[(123, 123, 132, 176, 22, 0), flat(123, 123, 8, 8, 22), (120, 120, 212, 252, 0, -30), (126, 126, 212, 252, 0, -30)], chests=[(120, 11)], posts=[(121, 11), (125, 11)], narrow=tiles((120, 120, 12, 15), (126, 126, 12, 15), (123, 123, 8, 10)))}
# The prison after the end of the world: the wall behind the fourth cell is broken open, people come and go through it, and its door is not locked
ROOMS['breach'] = dict(ROOMS['prison'], map='Map_20371_3', hole=35, high=[flat(35, 35, 34, 36, 7)]+ROOMS['prison']['high'], narrow=ROOMS['prison']['narrow'] | tiles((35, 35, 35, 36)))
# The seven cellar rooms behind the engine room (Map_30621_1 to 7, maps 435 to 441).  Two galleries with a deep corridor between them, and everything that is reached from there: figaro_scene.py is joined by cellar_scene.py.
# doors with the pattern of the old kings: key=True.  pits: where nobody walks but something may stand lower than the floor around it (first and last column, first and last row, height)
DEEP, VAULT, PIT = 2*FLIGHT, 28., 6.
ROOMS.update({
    'gallery':  dict(n=1, map='Map_30621_1', key=True, room=(0, 0, 23, 26), high=[flat(11, 11, 9, 21, -DEEP)], doors=[(120, 176, 0, 7.8, 2), (184, 176, -DEEP, 7.8, 2)],
                     slants=[(tiles((5, 8, 13, 16)), 216, 248, 0, -FLIGHT), (tiles((14, 15, 8, 10), (16, 17, 9, 12)), 136, 168, 0, -FLIGHT), (tiles((14, 16, 15, 17))-{(14, 15)}, 280, 248, 0, FLIGHT)], narrow=tiles((9, 9, 8, 20), (13, 13, 8, 20), (11, 11, 9, 21), (7, 7, 9, 11))),
    'office':   dict(n=2, map='Map_30621_2', room=(48, 0, 14, 23), high=[], slants=[(tiles((53, 55, 8, 10)), 168, 136, 0, FLIGHT)], seats=[(54, 13, 4.)], blocked=[(54, 13), (53, 14), (54, 14), (55, 14)], posts=[(54, 13)], narrow=tiles((56, 56, 8, 18))),
    'vaults':   dict(n=3, map='Map_30621_3', key=True, room=(75, 0, 19, 25), high=[(81, 81, 208, 256, 0, -VAULT), (87, 87, 208, 256, 0, -VAULT), flat(80, 82, 16, 20, -VAULT), flat(86, 88, 16, 20, -VAULT)], doors=[(1352, 128, 0, 7.8, 2), (1304, 160, 0, 7.8, 2), (1400, 160, 0, 7.8, 2)],
                     chests=[(80, 17), (82, 17), (86, 17), (88, 17)], posts=[(c, 10) for c in (80, 82, 86, 88)], narrow=tiles((81, 81, 8, 16), (87, 87, 8, 16), (83, 85, 6, 9), (80, 82, 16, 16), (86, 88, 16, 16))),
    'backstairs': dict(n=4, map='Map_30621_4', room=(39, 0, 14, 20), high=[], slants=[(tiles((45, 47, 8, 10)), 168, 136, 0, FLIGHT)], posts=[(47, 13)], narrow=tiles((44, 44, 8, 15))),
    'strongroom': dict(n=5, map='Map_30621_5', room=(0, 43, 13, 18), high=[up(6, 6, 51, 7, 0), flat(5, 5, 51, 51, 7), flat(7, 7, 51, 51, 7), up(5, 5, 52, 7, 0), up(7, 7, 52, 7, 0)], chests=[(6, 53)], narrow=tiles((5, 7, 51, 53), (6, 6, 56, 56))),
    'machines': dict(n=6, map='Map_30621_6', key=True, room=(18, 0, 23, 29), high=[flat(29, 29, 8, 17, 7), flat(25, 33, 9, 10, 7), up(29, 29, 18, 7, 0)], doors=[(472, 160, 7, 7.8, 2)], pits=[(24, 28, 10, 17, -PIT), (30, 34, 10, 17, -PIT)], narrow=tiles((25, 33, 9, 10), (29, 29, 8, 18), (24, 34, 19, 19))),
    'treasury': dict(n=7, map='Map_30621_7', room=(60, 0, 17, 25), high=[flat(64, 72, 8, 11, 7), up(67, 69, 12, 7, 0), flat(65, 66, 12, 13, 7), flat(70, 71, 12, 13, 7), up(65, 66, 14, 7, 0), up(70, 71, 14, 7, 0)], blocked=[(68, 13)],
                     posts=[(68, 9), (66, 10), (70, 10), (65, 13), (71, 13), (66, 16), (70, 16), (68, 17), (68, 13)], narrow=tiles((65, 71, 8, 9), (66, 70, 19, 19)))})
LIE = {'guests': 30, 'royal': 7, 'guest': 7}.get(os.environ.get('HOUSE', 'figaro_entrance').split('_')[1], 0)+6.6
STYLE = 1; DAY = 1                                                          # the castle's own stone and cloth, see REGAL in world.hlsl; and it is day outside
NAME = os.environ.get('HOUSE', 'figaro_entrance').split('_')[1]; H = ROOMS[NAME]; MAP = H.get('map', 'Map_20051_%d' % H['n'])
def _layers(n):
    for l in n.get('layers', []):
        if l.get('data'): yield l['name'], l['data']
        yield from _layers(l)
_read = lambda f: json.load(open(os.path.join(os.environ['FF6_MAPS'], MAP, f), encoding='utf-8-sig')); _t = _read('tilemap.json'); COLS, ROWS = _t['width'], _t['height']; _col = [d for _, d in _layers(_read('collision.json'))]; _x, _y, _w, _h = H['room']; FROM = (_x, _y)
FREE = {(c, r) for r in range(_y, _y+_h) for c in range(_x, _x+_w) if any(k[r*COLS+c] != 1 for k in _col)}; HALF = {q for q in FREE if any(k[q[1]*COLS+q[0]] in (8, 9, 10, 11) for k in _col)}        # a room can have two storeys of its own in the game, so both count
CHESTS = H.get('chests', []); PITS = H.get('pits', []); SEATS = H.get('seats', []); BEDS = set(H.get('beds', ())); SLANTS = H.get('slants', []); ASLEEP = [('bed', c, r, 2*i+1, 2*i+2, y, LIE, 18.) for i, (c, r, y) in enumerate(H.get('asleep', []))]
TREAD = 4.2; LIES = BEDS | HALF; SET = FREE-LIES-set(CHESTS)-set(H.get('blocked', ())); NARROW = set(H.get('narrow', ())) | {(c+d, r) for c, r in CHESTS for d in (-1, 1)} | {(c+d, r+e) for c, r in H.get('posts', ()) for d in (-1, 0, 1) for e in (-1, 0, 1)}      # posts: columns and other things one passes closely
DOORS = [('chest', c, r, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CHESTS)]
LEFT, RIGHT = 13, 15                                                     # the leaves of the doors: those that hang on the left and those that hang on the right.  The game's own door opens them.
MOVES = [q for x, y, z, w, n in H.get('doors', []) for q in (('swing %d %g %g %g %g %g 84 0.7 30' % (LEFT, x, y, x-w if n > 1 else x-w/2, y-4.8, z),)+(('swing %d %g %g %g %g %g -84 0.7 30' % (RIGHT, x, y, x+w, y-4.8, z),) if n > 1 else ()))]
SMOKE = [((x, y), None, "the game's own fire: ours burns inside the fireplace") for x, y in {'guests': [(840, 722)], 'royal': [(1064, 322)]}.get(NAME, [])]; STYLE = 2 if NAME == 'landing' else STYLE                       # 2: daylight falls in through an open doorway, without the shadow of window bars
# The engine room stands still in the original.  Here it works: wheels that fit into each other, two pumps, a governor, fans under the gratings, gauges and the lever that the old engineer pulls.  (part, x, y, z, ...)
import math
COG = 25/32                                                                 # all wheels have teeth of the same size: radius = teeth * COG
WHEELS = [(1, 139., 436., 12., 32, 11.), (2, 139.+37.5*math.cos(.38), 436., 12.+37.5*math.sin(.38), 16, -22.)]; WHEELS.append((3, WHEELS[1][1]+31.25*math.cos(-1.02), 436., WHEELS[1][3]+31.25*math.sin(-1.02), 24, 22*16/24.))      # part, middle, teeth, degrees a second
PUMPS = [(4, 118., 455., 6., 9., 1.9, 0.), (5, 131., 455., 6., 9., 1.9, .5)]                 # part, place, how far up, seconds for one stroke, where in the stroke it begins
GOVERNOR = (6, 185., 458., 12., 170.); FANS_ = [(7, c*16+8., r*16+8., -7., 75.) for c, r in ((8, 34), (10, 34), (10, 36), (12, 36))]; GAUGES = [(9, 145.4, 477.2, 20.2, 28., 2.3), (9, 152., 477.2, 22.2, 18., 3.1), (9, 158.6, 477.2, 20.2, 24., 1.7)]; LEVER = (10, 152., 478.4, 12.)
if NAME == 'engine':
    MOVES += ['spin %d %g %g %g 0 -1 0 %g 60' % (p, x, y, z, w) for p, x, y, z, n, w in WHEELS]+['pump %d %g %g %g 0 0 %g %g %g 14' % q for q in PUMPS]+['spin %d %g %g %g 0 0 1 %g 24' % GOVERNOR]+['spin %d %g %g %g 0 0 1 %g 10' % q for q in FANS_]
    MOVES += ['sway %d %g %g %g 0 -1 0 %g %g 2.6' % q for q in GAUGES]+['pull %d %g %g %g 1 0 0 10 0 0 -4 152 488 *      # the old engineer walks up to it' % LEVER, 'rush 152 488 152 552 5      # and everything runs faster, also when he has just brought the castle up again', 'rest 2:41 !2:80      # after the end of the world the castle is stuck under the sand', 'rest 2:169      # and later it gets stuck once more, if one wants it to']
# The hall of the great engines.  They stand still as long as the castle is stuck: something holds them.  Afterwards they run.  (x of the middle, from y to y, how tall, mirrored or not, with a fire)
if NAME == 'machines':
    ENGINES = [(420, 194, 209, 46, 1, False), (524, 194, 209, 46, -1, False), (420, 257, 288, 36, 1, True), (524, 257, 288, 36, -1, True)]
    FLY = [(1, x+m*19.6, yf-4.6, -PIT+h*.50, 9.5 if h > 40 else 12.5, m*(100. if h > 40 else 76.)) for x, yb, yf, h, m, f in ENGINES]; PULLEY = [(2, x-m*10.4, yf-4.6, -PIT+h*.34, 4.6, m*(210. if h > 40 else 150.)) for x, yb, yf, h, m, f in ENGINES]      # part, place, radius, degrees a second
    PISTON = [(3, x+m*3.5, yb+7.6, -PIT+14., 9., 360/(100. if h > 40 else 76.), .37*i) for i, (x, yb, yf, h, m, f) in enumerate(ENGINES)]      # part, place, how far up, seconds for one stroke, where in the stroke it begins
    ARMS = [(400, 184, 190.5, 12.), (432, 184, 216, -8.), (416, 216, 227, -8.), (432, 240, 253.5, 14.), (416, 248, 253, 7.), (512, 240, 253.5, 14.), (504, 184, 216, -8.), (544, 176, 190.5, 12.), (528, 216, 227, -8.), (544, 232, 253, 5.)]      # the ten arms of the beast.  In the flat game they are drawn over the engines; here they reach over them from behind and come up in front of them: x, y in the original, y here, height
    BURROWS = [(x, v, h) for (x, y, v, z), h in zip(ARMS, (0, 1, 1, 0, 0, 0, 0, 0, 1, 0)) if z < 0]      # where those in front have broken through the floor; 1: a thick one
    MOVES += ['spin %d %g %g %g 0 -1 0 %g 17' % (p, x, y, z, w) for p, x, y, z, r, w in FLY+PULLEY]+['pump %d %g %g %g 0 0 %g %.3f %.2f 18' % (p, x, y, z+6, u, s, ph) for p, x, y, z, u, s, ph in PISTON]+['sway 4 %g 136.4 %g 0 -1 0 24 %g 5' % (x, 7+26.6, s) for x, s in ((424, 2.3), (520, 3.1))]+['rest 2:41 !2:80      # after the end of the world the castle is stuck under the sand', 'rest 2:169']
_WALL = 'kerbs steps stairs newels doors outside fireplace windows lights signs shelves boards columns cloth pipes arms hall'.split()
TOGETHER = [{'walls', n} for n in _WALL]+[{'kerbs', n} for n in ('steps', 'stairs', 'newels', 'doors', 'columns', 'outside')]+[{'steps', 'stairs'}, {'steps', 'newels'}, {'steps', 'columns'}, {'stairs', 'newels'}, {'stairs', 'outside'}, {'doors', 'outside'}, {'columns', 'cloth'}, {'columns', 'lights'}, {'fireplace', 'fire'}, {'fireplace', 'mantel'}, {'newels', 'lights'}, {'desk', 'ontop'}, {'table', 'ontop'}, {'counter', 'wares'}, {'shelves', 'wares'}, {'pipes', 'hall'}, {'machines', 'hall'}, {'machines', 'pipes'}, {'cloth', 'boards'}, {'columns', 'outside'}, {'straw', 'walls'}, {'burrow', 'walls'}, {'rubble', 'walls'}, {'rubble', 'burrow'}, {'chains', 'walls'}, {'rails', 'columns'}, {'rails', 'console'}, {'stairs', 'doors'}, {'steps', 'doors'}, {'steps', 'outside'}, {'columns', 'doors'}, {'candle', 'table'}]+[{'under', n} for n in ('walls', 'steps', 'stairs', 'doors', 'newels', 'kerbs', 'columns', 'outside')]+[{'columns', 'cell %d' % c} for c in (26, 32)]+[{a+'bookcase %d' % x, b} for x in (1584, 1616, 1664, 1696) for a, b in (('', 'walls'), ('low ', 'globe'), ('low ', 'books'))]+[{'arms', 'columns'}, {'sand', 'under'}, {'sand', 'walls'}, {'sand', 'machines'}, {'fittings', 'box'}, {'windows', 'walls'}, {'windows', 'doors'}, {'cloth', 'lights'}]
SOUTH = {}
for _q in SLANTS: _m = sorted((r, c) for c, r in _q[0] if (c, r) in SET); SOUTH.update({(c, r): 1 if _m[-1][1] > _m[0][1] else -1 for r, c in _m})
def level(c, r, y):
    for c0, c1, y0, y1, a, b in H['high']:
        if c0 <= c <= c1 and y0 <= y < y1: return a+(b-a)*(y-y0)/(y1-y0)+(1.5*max(0, min(1, (y-y0)/3, (y1+2-y)/3)) if a != b else 0)
    for c0, c1, y0, y1, a, b in H['high']:                                  # the last half tile beside a strip of steps
        if c0 <= c <= c1 and r*16 <= y1 <= r*16+16 and y >= y1 and a != b and not any(q[0] <= c <= q[1] and q[2] <= y < q[3] for q in H['high']): return b
    return 0.
def lane(c, r):
    for t, ya, yb, za, zb in SLANTS:
        if (c, r) in t:
            s = 1 if yb > ya else -1; k = lambda y: min(max((y-ya)/(s*RUN), 0), 1)
            return 'steps', lambda y: za+(zb-za)*k(y)+1.7*max(0, min(1, k(y)*8, (1-k(y))*8)), lambda y: min(max(y, min(ya, yb)), max(ya, yb))-ya
    if (c, r) in BEDS: return 'bed', lambda y: level(c, r, y)+9.2
    return 'floor', lambda y: level(c, r, y)
_at = {}
def floor(x, y):                                                            # how high the floor nearby is: nearest place where somebody can stand
    q = (int(x//8), int(y//8))
    if q not in _at:
        if not _at: _at[None] = [(c*16+8., r*16+8.-(lane(c, r)+(lambda y: 0.,))[2](r*16+8), lane(c, r)[1](r*16+8)) for c, r in SET | LIES]
        _at[q] = min(_at[None], key=lambda p: (p[0]-q[0]*8-4)**2+(p[1]-q[1]*8-4)**2)[2]
    return _at[q]
