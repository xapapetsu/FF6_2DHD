"""What the plans of the six rooms of the Returners' hideout share (Map_20081_1 to _6, maps 67 to 72): the caves of kolts_ground.py, lived in.  One call of room() more than there: floors of boards, doorways to other rooms, doors that swing, beds, furniture.
All places are tiles of the original map file, with fractions, as in kolts_ground.py."""
import kolts_ground as _K
from kolts_ground import *
_K.SHOWN.update({'Map_20081_1': (0, 2), 'Map_20081_2': (14, 38), 'Map_20081_3': (32, 1), 'Map_20081_4': (27, 40), 'Map_20081_5': (36, 31), 'Map_20081_6': (1, 36)})
LEAF, WIDTH = 15, 15.6                                                        # the part number of the first door, and how wide a door is
def slate(r, g, b): return (g > r+1.5) & (g > 22) & (b > r-9)                # what the original draws as floor: grey-green stone

def room(map_, left, top, cols, rows, floors, boards=(), inner={}, doors={}, indoors=(), stony=(), furniture=(), fires=(), beds=(), swept=(), water=None, flames=(), planks={}, sky=(), long={}, **k):
    # boards: (c0, r0, c1, r1, floor, which edges one sees: 'ws' when left out) lie a hand's breadth over the stone.  planks: how high somebody stands on a jetty, for its tiles.  sky: lamps of daylight, (c, r, z, power).  water: how high it stands.  long: how much further out the rock closes over a way out.  inner: openings to another room, doors: the same with a door, (c, r) = the lower one of the game's two door tiles.  indoors: which ways out lead to another room and not into the open.  stony: which stairs are of stone.  fires: (c, r, height over the floor, power).  flames: where the game draws its own fires
    X, V = (lambda c: (c-left)*16.), (lambda r: (r-top)*16.); B = [(X(a), V(b), X(c), V(d), f) for a, b, c, d, f, *_ in boards]; on = lambda i, x, y: any(f == i and a <= x <= c and b <= y <= d for a, b, c, d, f in B)
    lift = lambda i, f: (lambda c, r: (f(c, r) if callable(f) else float(f))+on(i, X(c), V(r))); gates = {n: (c+.5, r+1, 20., 37., deep) for n, (c, r, deep) in doors.items()}
    g = _K.room(map_, left, top, cols, rows, [lift(i, f) for i, f in enumerate(floors)], holes={**inner, **gates}, **k)
    def mend(zs, xx, yy):                                                    # under the boards the stone lies deeper, so that none of it comes through
        for a, b, c, d, f in B: zs[f][(xx > a+3) & (xx < c-3) & (yy > b+3) & (yy < d-3)] -= 3.4
    plain, n0 = g['lane'], 2*len(beds); lying = {(c, q-top): z+9.2 for c, r, z in beds for q in (r-1, r)}
    def lane(c, r):                                                          # in bed one lies as high as the blanket, on a jetty one stands on its boards
        if (c, r+top) in planks: return 'bridge', lambda y: planks[c, r+top]
        if (c, r) in lying: return plain(c, r)[0], lambda y: lying[c, r]
        return plain(c, r)
    def part_lines():
        L = ['bed %d %d %d %d %d %.1f 18' % (X(c)+8, V(r)+8, 2*i+1, 2*i+2, V(r)+5, z+6.6) for i, (c, r, z) in enumerate(beds)]
        L += ['chest %d %d %d %d' % (X(c)+8, V(r)+8, n0+2*i+1, n0+2*i+2) for i, (c, r) in enumerate(k.get('chests', ()))]
        return L+['swing %d %g %g %g %g %g 84 0.7 30' % (LEAF-i, X(c)+8, V(r)+16, X(c)+8-WIDTH/2, V(r)+16-5.6, g['mouth_z'](n, V(r+1)-3)) for i, (n, (c, r, _)) in enumerate(doors.items())]
    g.update(lane=lane, LONG=long, BUILT_BY='hide', SLABS=True, EDGES=[(*q[5:], 'ws')[0] for q in boards], SKY=[(X(c), V(r), z, w) for c, r, z, w in sky], CRATED=g['CHESTS'], floor_like=slate, mend=mend, BOARDS=B, INNER=list(inner), DOORS=[(n, X(c)+8, V(r)+16) for n, (c, r, _) in doors.items()], HOLES=[], INDOORS=set(indoors), STONY=set(stony), FIRES=[(X(c), V(r), *q) for c, r, *q in fires], BEDS=[(X(c), V(r), z) for c, r, z in beds], part_lines=part_lines, SWEPT=[(a-2, b-2, c+2, d+2) for a, b, c, d, _ in B]+[(X(a), V(b), X(c), V(d)) for a, b, c, d in swept], LEVEL=water,
        FURNITURE=[(n, X(c), V(r), *q) for n, c, r, *q in furniture], SMOKE=['%d %d -   # the fire the game draws here: ours burns in a bowl of iron' % ((c-left)*16+8, (r-top)*16+18) for c, r in flames], KNOBS=n0)
    return g
