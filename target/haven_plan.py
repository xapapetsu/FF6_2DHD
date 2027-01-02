"""The rooms behind the doors of South Figaro (Map_20071_1 to 26, maps 39 to 64), and the cabin in the woods (Map_20061_1, map 37), which is made of the same things: where people walk, how high everything lies and what moves.  Used by haven_scene.py and room_heights.py; the environment variable HOUSE says which room.
Where somebody can stand is read from the installed game's own map (tools/extract_maps.py writes it to FF6_MAPS), so nothing of it stands here.  Tiles are numbered as in the original map file, x and y are map units (16 to a tile), 15 units are one metre.
The flat game draws stairs along a wall as a slanted way up or down the picture.  Here they really run along the wall: whoever walks on them stays as far north as the floor they belong to, and only goes up or down (lane() says how far that is from the original)."""
import json, os
UP = 24.                                                                    # a room behind another one lies 1.6 m higher, so nobody is hidden behind the wall in front of it
def tiles(*q): return {(c, r) for a, b, d, e in q for c in range(a, b+1) for r in range(d, e+1)}        # first and last column, first and last row
def flat(c0, c1, r0, r1, z): return (c0, c1, r0*16, r1*16+16, z, z)
def door(c, r, z=0.): return (c*16+8, r*16+16, z, 15.6, 1)                 # r: the lower one of the two tiles that the game's door has
# high: floors that are not at 0, the first that fits counts.  slants: (tiles, y where the stairs leave the floor, y where they end, height there, height here, how far north that floor lies already)
# day: how much daylight fills the room.  posts: what one passes closely.  A tile that the game marks as furniture (4) is never walked on, except beds
ROOMS = {
    'stable':   dict(n=1, day=.55, narrow=tiles((5, 5, 15, 17), (4, 4, 15, 16), (6, 6, 11, 17), (8, 8, 11, 13))),
    'relics':   dict(n=2, day=.40, slants=[(tiles((8, 10, 7, 9), (7, 7, 7, 7)), 152, 120, 0, 18), (tiles((4, 6, 5, 7)), 120, 88, 18, 36, -32)], narrow=tiles((6, 7, 10, 11), (9, 9, 11, 13), (11, 11, 9, 13))),
    'inn':      dict(n=3, day=.45, cut=(2, 0), high=[(17, 17, 256, 300, UP, 0), (27, 27, 256, 300, UP, 0), flat(13, 24, 8, 15, UP), flat(26, 31, 8, 15, UP)], slants=[(tiles((8, 10, 11, 13)), 184, 216, 0, -24)], doors=[door(17, 18), door(27, 18)],
                     beds=tiles((19, 19, 9, 9), (23, 23, 9, 9), (19, 19, 12, 13), (23, 23, 12, 13), (28, 29, 9, 9)), asleep=[(19, 9, 149), (23, 9, 149), (19, 13, 216), (23, 13, 216)], narrow=tiles((18, 18, 8, 13), (20, 20, 8, 13), (22, 22, 8, 13), (24, 24, 8, 13), (27, 27, 8, 10), (30, 30, 8, 10), (17, 17, 11, 12), (13, 13, 11, 12), (20, 22, 19, 19), (17, 17, 15, 19), (27, 27, 13, 19), (31, 31, 12, 13), (6, 8, 11, 13))),
    'pub':      dict(n=4, day=.30, cut=(1, 0), slants=[(tiles((6, 9, 14, 17))-{(6, 13)}, 232, 280, 0, -34), (tiles((16, 18, 14, 16)), 232, 264, 0, -24), (tiles((10, 11, 17, 18), (7, 11, 19, 22), (9, 9, 23, 23)), 0, 0, -34, -34, 48)], doors=[door(11, 7)],
                     narrow=tiles((12, 12, 9, 13), (14, 14, 9, 13), (18, 19, 10, 13), (21, 21, 10, 11), (7, 7, 9, 11), (10, 10, 9, 11), (9, 9, 11, 12), (5, 5, 13, 16), (11, 11, 6, 9), (7, 17, 13, 13), (12, 12, 12, 13), (18, 19, 14, 16), (10, 11, 16, 18))),
    'vintner':  dict(n=5, day=.15, high=[(5, 5, 240, 284, UP, 0), flat(4, 11, 8, 14, UP)], slants=[(tiles((7, 10, 15, 18)), 296, 248, 0, 34)], doors=[door(5, 17)], beds=[(9, 9)], asleep=[(9, 9, 149)], toggles=[('door', 6, 10)], narrow=tiles((8, 8, 8, 11), (10, 10, 8, 11), (5, 5, 8, 8), (5, 5, 10, 18), (7, 7, 10, 12), (6, 9, 20, 23), (5, 5, 19, 23), (7, 9, 22, 25))),
    'mansion':  dict(n=6, day=.55, slants=[(tiles((5, 9, 5, 10)), 168, 104, 0, 48)], narrow=tiles((10, 12, 10, 10), (14, 17, 10, 10), (9, 9, 11, 16), (6, 6, 14, 15), (12, 12, 14, 21), (14, 14, 14, 21))),
    'gallery':  dict(n=7, day=.50, slants=[(tiles((5, 7, 11, 13)), 184, 216, 0, -24)], doors=[door(14, 10), door(20, 10)], narrow=tiles((14, 14, 10, 12), (20, 20, 10, 12), (4, 4, 9, 13), (5, 8, 9, 10), (9, 9, 10, 12))),
    'bedroom':  dict(n=8, day=.40, slants=[({(4, 10), (4, 11), (5, 11)}, 168, 184, 0, -12)], beds=[(8, 11), (9, 11)], narrow=tiles((5, 7, 10, 14), (10, 10, 10, 12), (13, 13, 11, 13), (16, 17, 11, 13), (16, 16, 17, 19), (4, 4, 10, 11))),
    'stairwell': dict(n=9, slants=[(tiles((6, 8, 5, 7)), 120, 88, 0, 24), (tiles((6, 8, 11, 13)), 184, 216, 0, -24)], narrow=tiles((4, 8, 7, 11))),
    'archive':  dict(n=10, slants=[(tiles((4, 7, 4, 8)), 136, 88, 0, 34)], high=[(16, 16, 272, 304, 0, -12)], doors=[door(c, 14) for c in (22, 27, 32)], narrow=tiles((16, 16, 9, 18), (22, 22, 13, 15), (27, 27, 13, 15), (32, 32, 13, 15))),
    'prison':   dict(n=11, old=True, cut=(100, 41), slants=[(tiles((105, 107, 53, 55)), 888, 856, 0, 24)], chests=[(110, 49), (120, 53)], narrow=tiles((111, 111, 53, 55), (118, 118, 53, 55), (110, 113, 53, 53), (117, 120, 53, 53), (108, 108, 55, 55), (115, 115, 55, 55))),
    'cell':     dict(n=12, narrow=tiles((6, 6, 8, 10), (4, 4, 9, 9), (7, 7, 10, 12), (6, 6, 13, 15))),
    'hideout':  dict(n=13, narrow=tiles((6, 6, 10, 12))),
    'clocks':   dict(n=14, chests=[(6, 12), (11, 15), (20, 16), (21, 15)], doors=[door(14, 12)], scripted=[(21, 15)], slides=[(1, 216, 152, -16.4, 0, 0, 1.6)], narrow=tiles((7, 7, 11, 18), (4, 4, 12, 14), (9, 10, 11, 17), (12, 12, 13, 15), (14, 15, 11, 18), (17, 19, 9, 18), (18, 19, 10, 13), (4, 6, 14, 14), (16, 17, 14, 18), (6, 6, 15, 16), (8, 8, 14, 15))),
    'maze':     dict(n=15, slants=[(tiles((18, 20, 31, 33)), 504, 536, 0, -24), (tiles((40, 42, 30, 32)), 520, 488, 0, 24)], chests=[(17, 24), (32, 15), (33, 15), (18, 38)], narrow=None),
    'oldway':   dict(n=16, old=True, cut=(87, 27), slants=[(tiles((95, 97, 41, 43)), 696, 664, 0, 24)], chests=[(92, 53), (101, 43), (101, 39)], narrow=tiles((94, 94, 37, 41), (94, 94, 45, 52), (94, 94, 55, 57), (93, 96, 52, 54))),
    'quaystairs': dict(n=17, slants=[(tiles((4, 6, 8, 11)), 152, 184, 0, -24)], doors=[door(8, 7)], narrow=tiles((8, 8, 6, 8), (7, 7, 8, 11))),
    'parlour':  dict(n=18, day=.55, narrow=tiles((6, 6, 10, 16), (7, 7, 10, 12), (4, 5, 10, 12), (10, 11, 11, 15), (9, 9, 11, 12))),
    'storeroom': dict(n=19, slants=[(tiles((4, 8, 7, 10)), 120, 168, 34, 0, -48), (tiles((8, 10, 7, 7), (9, 9, 5, 6)), 0, 0, 34, 34, -48)], doors=[(152, 158.4, 34, 15.6, 1)], moved=46.4, narrow=tiles((4, 10, 11, 18), (9, 10, 5, 7))),
    'kitchenstairs': dict(n=20, slants=[(tiles((4, 6, 8, 10)), 136, 168, 0, -24)], doors=[door(8, 7)], narrow=tiles((8, 8, 6, 8), (7, 7, 8, 10))),
    'arms':     dict(n=21, day=.45, slants=[(tiles((16, 18, 6, 8)), 136, 104, 0, 24)], narrow=tiles((5, 6, 10, 10), (8, 10, 11, 12), (9, 13, 12, 14), (15, 19, 11, 11), (19, 19, 8, 11), (17, 18, 10, 11))),
    'widow':    dict(n=22, day=.45, toggles=[('door', 6, 15)], slants=[(tiles((9, 12, 9, 12)), 200, 152, 0, 34)], doors=[door(6, 7)], narrow=tiles((6, 6, 6, 9), (5, 7, 9, 10), (8, 9, 12, 13), (6, 6, 16, 17), (15, 16, 13, 14), (17, 18, 14, 14))),
    'merchant': dict(n=23, day=.45, high=[(14, 14, 240, 316, UP, 0), (6, 6, 252, 292, UP, 0), flat(4, 15, 9, 17, UP)], slants=[(tiles((10, 12, 12, 14)), 200, 232, UP, 0)], doors=[door(14, 20)], narrow=tiles((4, 4, 9, 24), (8, 9, 9, 12), (5, 7, 12, 14), (6, 6, 15, 19), (9, 13, 10, 10), (13, 13, 11, 14), (14, 14, 11, 21), (5, 7, 19, 21), (8, 8, 20, 24))),
    'items':    dict(n=24, day=.50, narrow=tiles((5, 6, 8, 11), (8, 9, 8, 9), (4, 9, 11, 11), (6, 6, 13, 15))),
    'quayhouse': dict(n=25, day=.55, slants=[(tiles((13, 15, 14, 16)), 232, 264, 0, -24)], narrow=tiles((9, 11, 9, 11), (12, 13, 10, 13), (5, 5, 13, 14), (16, 16, 12, 15), (13, 14, 13, 13))),
    'cabin':    dict(n=27, map='Map_20061_1', cut=(68, 19), day=.55, lodge=True, narrow=tiles((72, 73, 28, 29), (72, 72, 30, 31), (74, 74, 30, 31), (77, 77, 28, 28), (80, 80, 28, 29), (82, 83, 28, 29), (85, 85, 28, 29), (75, 79, 31, 31), (76, 78, 30, 32), (81, 81, 33, 36), (75, 78, 35, 37))),
    'quaycellar': dict(n=26, slants=[(tiles((7, 9, 6, 8)), 136, 104, 0, 24)], narrow=tiles((4, 7, 8, 9)))}
NAME = os.environ.get('HOUSE', 'haven_stable').split('_')[1]; H = ROOMS[NAME]; MAP = H.get('map', 'Map_20071_%d' % H['n']); OLD = H.get('old', False)
STYLE = -3. if OLD else -(2. if 'lodge' in H else 1.)-.16*H.get('day', 0.); DAY = 1                       # the colours of the harbour town, see HAVEN in world.hlsl; and it is day outside
def _layers(n):
    for l in n.get('layers', []):
        if l.get('data'): yield l['name'], l['data']
        yield from _layers(l)
_read = lambda f: json.load(open(os.path.join(os.environ['FF6_MAPS'], MAP, f), encoding='utf-8-sig')); _t = _read('tilemap.json'); COLS, ROWS = _t['width'], _t['height']; _col = [d for _, d in _layers(_read('collision.json'))]
if 'cut' in H: FROM = H['cut']                                              # the game cuts these maps out of a larger sheet
_is = lambda q, codes: any(k[q[1]*COLS+q[0]] in codes for k in _col); FREE = {(c, r) for r in range(ROWS) for c in range(COLS) if any(k[r*COLS+c] != 1 for k in _col)}; HALF = {q for q in FREE if _is(q, (8, 9, 10, 11))}
CHESTS = H.get('chests', []); BEDS = set(H.get('beds', ())); FURNITURE = {q for q in FREE if _is(q, (4, 6))}-BEDS; SLANTS = [q+(0.,) if len(q) < 6 else q for q in H.get('slants', [])]; LIE = (UP if NAME in ('inn', 'vintner') else 0)+6.6
ASLEEP = [('bed', c, r, 2*i+1, 2*i+2, y, LIE, 18.) for i, (c, r, y) in enumerate(H.get('asleep', []))]; TREAD = 4.2; LIES = BEDS | HALF; SET = FREE-LIES-FURNITURE-set(CHESTS)
NARROW = (SET if H.get('narrow') is None else set(H['narrow'])) | {(c+d, r) for c, r in CHESTS for d in (-1, 1)} | {(c+d, r+e) for c, r in H.get('posts', ()) for d in (-1, 0, 1) for e in (-1, 0, 1)}
DOORS = [('door' if (c, r) in H.get('scripted', ()) else 'chest', c, r, 2*i+3, 2*i+4) for i, (c, r) in enumerate(CHESTS)]+[(w, c, r, 9, 10) for w, c, r in H.get('toggles', [])]; LEFT = 13     # every leaf hangs on the left; the game's own door opens it
MOVES = ['swing %d %g %g %g %g %g 84 0.7 30' % (LEFT, x, y-H.get('moved', 0), x-w/2, y-3.4, z) for x, y, z, w, n in H.get('doors', [])]+['slide %d %g %g %g %g %g %g      # a cupboard that hides a door' % q for q in H.get('slides', [])]      # x, y: where the game keeps its moving tiles, two rows above their middle.  scripted: a chest that a script opens, the game has no chest there, only changing tiles
SMOKE = [((x, y), None, "the game's own fire: ours burns inside the fireplace") for x, y in {'inn': [(264, 146)], 'pub': [(264, 162)], 'mansion': [(216, 162)], 'bedroom': [(216, 162)], 'arms': [(168, 178)], 'merchant': [(104, 146)]}.get(NAME, [])]
_WALL = 'kerbs sills steps stairs newels doors outside fireplace windows lights signs shelves boards timber columns cloth pipes arms hall under curtains beams lamp'.split()
_ON = 'sills steps stairs newels doors outside under landing beams'.split(); TOGETHER = [{'walls', n} for n in _WALL]+[{a, b} for a in _ON for b in _ON if a < b]+[{'timber', n} for n in _WALL if n != 'timber']+[{'kerbs', n} for n in ('steps', 'stairs', 'newels', 'doors', 'columns', 'outside')]
TOGETHER += [{'fireplace', n} for n in ('fire', 'mantel', 'arms', 'boards', 'curtains')]+[{'walls', n} for n in ('fire', 'bed 0', 'bed 1', 'bed 9', 'clock', 'stand', 'cabinet', 'boards 2', 'boards 3', 'counter', 'armour', 'bookcase', 'pipes')]+[{'hall', n} for n in ('sills', 'doors', 'steps', 'walls', 'floor', 'landing', 'stairs')]+[{a, 'ontop'} for a in ('desk', 'table', 'table 2', 'table 3', 'bench', 'crates', 'counter')]+[{'counter', n} for n in ('wares', 'roses', 'lamp')]+[{'shelves', 'wares'}, {'stairs', 'boards'}, {'stairs', 'shelves'}, {'stairs', 'signs'}, {'under', 'signs'}, {'under', 'lights'}, {'under', 'shelves'}, {'under', 'boards'}, {'landing', 'walls'}, {'landing', 'lights'}, {'landing', 'signs'}, {'landing', 'shelves'}, {'columns', 'lights'}, {'columns', 'outside'}, {'rails', 'columns'}, {'rails', 'walls'}, {'rails', 'kerbs'}, {'straw', 'walls'}, {'straw', 'crates'}, {'sacks', 'crates'}, {'crates', 'lamp'}, {'stove', 'pipes'}, {'stove', 'under'}, {'pipes', 'under'}, {'pipes', 'stairs'}, {'pipes', 'landing'}, {'curtains', 'windows'}, {'sills', 'mats'}, {'sills', 'crates'}, {'stand', 'roses'}, {'table', 'lamp'}, {'chains', 'walls'}, {'stove', 'walls'}, {'tub', 'walls'}, {'bloom', 'counter'}, {'bloom', 'windows'}, {'bloom', 'walls'}]
SOUTH = {}
for _q in SLANTS:
    _m = sorted((r, c) for c, r in _q[0] if (c, r) in SET)
    if _m and _q[1] != _q[2]: SOUTH.update({(c, r): 1 if _m[-1][1] > _m[0][1] else -1 for r, c in _m})
def level(c, r, y):
    h = H.get('high', [])
    for c0, c1, y0, y1, a, b in h:
        if c0 <= c <= c1 and y0 <= y < y1: return a+(b-a)*(y-y0)/(y1-y0)+(1.5*max(0, min(1, (y-y0)/3, (y1+2-y)/3)) if a != b else 0)
    for c0, c1, y0, y1, a, b in h:                                          # the last half tile beside a strip of steps
        if c0 <= c <= c1 and r*16 <= y1 <= r*16+16 and y >= y1 and a != b and not any(q[0] <= c <= q[1] and q[2] <= y < q[3] for q in h): return b
    return 0.
def lane(c, r):
    for t, ya, yb, za, zb, off in SLANTS:
        if (c, r) in t:
            if ya == yb: return 'floor', lambda y: za, lambda y: off        # a floor at the end of stairs
            s = 1 if yb > ya else -1; run = abs(yb-ya)-6; k = lambda y: min(max((y-ya)/(s*run), 0), 1)
            return 'steps', lambda y: za+(zb-za)*k(y)+1.7*max(0, min(1, k(y)*8, (1-k(y))*8)), lambda y: min(max(y, min(ya, yb)), max(ya, yb))-ya+off
    if (c, r) in BEDS: return 'bed', lambda y: level(c, r, y)+9.2
    return 'floor', lambda y: level(c, r, y)
_at = {}
def floor(x, y):                                                            # how high the floor nearby is: nearest place where somebody can stand
    q = (int(x//8), int(y//8))
    if q not in _at:
        if not _at: _at[None] = [(c*16+8., r*16+8.-(lane(c, r)+(lambda y: 0.,))[2](r*16+8), lane(c, r)[1](r*16+8)) for c, r in SET | LIES]
        _at[q] = min(_at[None], key=lambda p: (p[0]-q[0]*8-4)**2+(p[1]-q[1]*8-4)**2)[2]
    return _at[q]
