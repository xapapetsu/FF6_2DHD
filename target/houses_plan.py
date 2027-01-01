"""The shops, the inn and the homes of Narshe (Map_20011_1 to 13, maps 4 to 16): where people walk and how high everything lies.  Used by houses_scene.py and room_heights.py; the environment variable HOUSE says which one.
Where somebody can stand is read from the installed game's own map (tools/extract_maps.py writes it to FF6_MAPS), so nothing of it stands here.  Tiles are numbered as in the original map file, x and y are map units (16 to a tile), 15 units are one metre."""
import json, os
UP = 24.; DOWN = -32.; BEHIND = 48.                                                       # a room behind another room lies 1.6 m higher, so nobody is hidden behind the wall in front of it; the old man sleeps half a floor lower.  The original draws that room three tiles further down, here it begins right below the wall (BEHIND)
def tiles(*q): return {(c, r) for a, b, d, e in q for c in range(a, b+1) for r in range(d, e+1)}        # first and last column, first and last row
def lesson(n): return dict(n=n, chests=[(6, 9)], blocked=[(13, 9)], seats={(12, 9): 8.}, narrow=[(5, 9)])
HOUSES = {
    'school':   dict(n=1, doors=[(22, 7), (13, 7), (7, 7)], narrow=tiles((22, 22, 7, 8), (13, 13, 7, 8), (7, 7, 7, 8))),
    'lesson1':  lesson(2), 'lesson2': lesson(3), 'lesson3': lesson(4),
    'inn':      dict(n=5, doors=[(6, 18)], fires=[(16, 11)], asleep=[(8, 10, 165), (12, 10, 165), (8, 14, 232), (12, 14, 232)], up=tiles((5, 17, 9, 16)), stairs=[(96, 112, 272., 300.)], beds=tiles((8, 8, 10, 10), (12, 12, 10, 10), (8, 8, 13, 14), (12, 12, 13, 14)), narrow=tiles((6, 6, 17, 20), (7, 7, 9, 10), (9, 9, 9, 10), (11, 11, 9, 10), (13, 13, 9, 10), (7, 7, 13, 14), (9, 9, 13, 14), (11, 11, 13, 14), (13, 13, 13, 14))),
    'weapons':  dict(n=6), 'relics': dict(n=8), 'items': dict(n=9), 'armour': dict(n=10, fires=[(11, 10)]),
    'smith':    dict(n=7, doors=[(8, 7)], beds={(7, 12), (7, 13)}, blocked=[(9, 11)], narrow=[(8, 7), (8, 8), (6, 12), (6, 13), (8, 12), (8, 13)]),
    'elder':    dict(n=11, doors=[(16, 14)], fires=[(11, 9)], up=tiles((15, 19, 10, 12)), stairs=[(256, 272, 208., 234.)], blocked=[(7, 10)], narrow=tiles((16, 16, 13, 16))),
    'oldman':   dict(n=12, fires=[(13, 9)], down=tiles((10, 15, 18, 25)), beds={(14, 22), (14, 23)}, blocked=[(14, 14)], narrow=[(13, 22), (13, 23), (15, 22), (15, 23)], slant=(256., 296.)),       # slant: his stairs run down to the left along the wall; in the original that is also one tile south for every tile west
    'treasure': dict(n=13, chests=[(7, 9), (8, 9), (9, 9), (7, 11), (8, 11), (9, 13)], locked=[(6, 10)], blocked=[(5, 11), (5, 13)])}      # locked: looks like a chest, but the story opens it
NAME = os.environ.get('HOUSE', 'school'); H = HOUSES[NAME]; MAP = 'Map_20011_%d' % H['n']
def _layers(n):
    for l in n.get('layers', []):
        if l.get('data'): yield l['data']
        yield from _layers(l)
_read = lambda f: json.load(open(os.path.join(os.environ['FF6_MAPS'], MAP, f), encoding='utf-8-sig')); _t = _read('tilemap.json'); COLS, ROWS = _t['width'], _t['height']; _col = next(_layers(_read('collision.json')))
FREE = {(c, r) for r in range(ROWS) for c in range(COLS) if _col[r*COLS+c] != 1}; HALF = {q for q in FREE if _col[q[1]*COLS+q[0]] in (8, 10)}
CHESTS = H.get('chests', []); LOCKED = H.get('locked', []); BEDS = set(H.get('beds', ())); SEATS = H.get('seats', {}); UPPER, LOWER_ = H.get('up', set()), H.get('down', set()); STAIRS = H.get('stairs', []); SLANT = H.get('slant')
SLOPE_ = {(14, 15), (13, 16), (12, 17), (11, 18)} if SLANT else set()
LIES = (BEDS | HALF | (set(SEATS) & FREE))                                  # on a bed or a chair, or only touched in passing on the slanting stairs
SET = FREE-LIES-set(CHESTS)-set(LOCKED)-set(H.get('blocked', ())); NARROW = set(H.get('narrow', ())) | {(c+d, r) for c, r in CHESTS+LOCKED for d in (-1, 1)}
_n = iter(range(1, 16, 2)); DOORS = [('door', c, r, k, k+1) for c, r in H.get('doors', []) for k in (next(_n),)]+[('chest', c, r, k, k+1) for c, r in CHESTS for k in (next(_n),)]+[('door', c, r-.5, k, k+1) for c, r in LOCKED for k in (next(_n),)]
SMOKE = [((c*16+8, r*16+18), None, "the game's own fire: ours burns inside the fireplace") for c, r in H.get('fires', [])]
ASLEEP = [('bed', c, r, 3+2*i, 4+2*i, y, UP+6.6, 18.) for i, (c, r, y) in enumerate(H.get('asleep', []))]      # guests who rest lie under the blanket: see arvis_plan.py
_WALL = 'sills steps newels doors outside fireplace windows lights signs shelves boards timber stove cabinet arms'.split()+['stove 2']     # what hangs on a wall or is built into it
TOGETHER = [{'walls', n} for n in _WALL]+[{'newels', 'steps'}, {'newels', 'sills'}, {'newels', 'landing'}, {'steps', 'landing'}, {'walls', 'landing'}, {'sills', 'landing'}, {'sills', 'steps'}, {'sills', 'doors'}, {'doors', 'outside'}, {'fireplace', 'fire'}, {'fireplace', 'mantel'}, {'fireplace', 'arms'}, {'fireplace', 'boards'}, {'desk', 'ontop'}, {'table 2', 'ontop'}, {'counter', 'wares'}, {'counter', 'roses'}, {'shelves', 'wares'}, {'timber', 'lights'}, {'timber', 'signs'}, {'timber', 'boards'}, {'timber', 'shelves'}, {'sills', 'mats'}, {'crates', 'lamp'}]
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def level(c, r): return UP if (c, r) in UPPER else DOWN if (c, r) in LOWER_ else 0.
def lane(c, r):
    if SLANT and ((c, r) in SLOPE_ or (c, r) in HALF): return 'steps', lambda y: ramp(y, SLANT[0], 0, SLANT[1], DOWN)+3.4*max(0, min(1, (y-SLANT[0])/3, (SLANT[1]+2-y)/3)), lambda y: ramp(y, 248, 0, 296, BEHIND)
    if (c, r) in BEDS: return 'bed', lambda y: level(c, r)+9.2, lambda y: BEHIND if (c, r) in LOWER_ else 0.
    if (c, r) in LOWER_: return 'floor', lambda y: DOWN, lambda y: BEHIND
    if (c, r) in SEATS: return 'seat', lambda y: level(c, r)+SEATS[c, r]
    for x0, x1, a, b in STAIRS:
        if x0 <= c*16+8 <= x1 and a <= r*16+8 <= b+18: return 'steps', lambda y: ramp(y, a, UP, b, 0)+1.7*max(0, min(1, (y-a)/3, (b+3-y)/3))      # on the treads, not in them
    return 'floor', lambda y: level(c, r)
def floor(x, y):                                                            # how high the floor of the room is that this place belongs to
    if UPPER: a = {q[0] for q in UPPER}; b = max(q[1] for q in UPPER); return UP if (min(a)*16-12 < x < max(a)*16+34 or NAME == 'inn') and y < b*16+20 else 0.
    if LOWER_ and y > 236 and x > 150 and not (y < 257.5 and x > 222): return DOWN
    return 0.
