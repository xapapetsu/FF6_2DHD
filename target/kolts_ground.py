"""What the plans of the seven caves of Mount Kolts share (Map_30041_1 to _7, maps 335 to 341, see mine_place.py): one call of room() turns a short list of floors, steps, plank ways and openings into everything the cave builder asks for.
All places in those lists are tiles of the original map file, with fractions: (7.5, 15) is the middle of the upper edge of tile 7, 15.  Heights are real (15 units are one metre)."""
from south_ground import *
SHOWN = {'Map_30041_1': (2, 0), 'Map_30041_2': (27, 0), 'Map_30041_3': (18, 19), 'Map_30041_4': (0, 19), 'Map_30041_5': (23, 38), 'Map_30041_6': (47, 1), 'Map_30041_7': (1, 40)}      # the first tile of each sheet that the game shows: it lays the middle of what it shows at 0, 0

def room(map_, left, top, cols, rows, floors, where=(), stairs=(), walks=(), days={}, holes={}, outs={}, chests=(), shut=(), hidden=(), roofed=(), nook=(), seen=(), deep=(), bottom=-60, lighter=(), hints=(), lights=(), spikes=(), cast=(), beam=None, smoke=(), broken=(), lids={}, gangs=(), ledges=(), more=None):
    # four rows more than the map has, and FRONT: the rock in front must not end where one can see it.  ledges: where the game lets nobody from one tile to the next although both are floor, there a row of stones stands, so and so high above the higher side
    X, V = (lambda c: (c-left)*16.), (lambda r: (r-top)*16.); Y = lambda r: r*16.                                       # the builder counts rows from the first one the game shows
    box = lambda q: (X(q[0]), V(q[1]), X(q[2]), V(q[3]), *q[4:]); tile = lambda q: (q[0], q[1]-top); F = [f if callable(f) else (lambda x, y, z=f: float(z)) for f in floors]
    GANGS = [(X(a)+8, V(b)+8, X(c)+8, V(d)+8, za, zb) for a, b, c, d, za, zb in gangs]; gang_ = lambda y: next(ramp(y, y0+4, za, y1-4, zb) for x0, y0, x1, y1, za, zb in GANGS if y0-8 <= y <= y1+8)      # boards that lie slantwise from one plank way to the next one: the way goes from tile to tile over their corners
    ST = [(c, V(a), V(b), zt, zb) for c, a, b, zt, zb in stairs]; WALKS = [(X(a), V(b), X(c), V(d), 'x', z, z) for a, b, c, d, z in walks]; OUTS = {n: (c, V(r), z, s, w) for n, (c, r, z, s, w) in outs.items()}
    MOUTHS = {n: (X(c), V(r)-3, 0., w, h, d) for n, (c, r, w, h, d) in {**days, **holes}.items()}; mouth_xy, mouth_uv = ways(MOUTHS)
    def ground(k, x, y): return F[k](x/16+left, y/16+top)
    def region(c, r):
        for k, a, b, d, e in where:
            if a <= c < d and b <= r+top < e: return k
        return 0
    def lane(c, r):
        for a, b, c1, d, *_ in gangs:
            if a <= c <= c1 and r+top == b+(c-a): return 'bridge', gang_
        for s, a, b, zt, zb in ST:
            if c == s and a < Y(r)+16 and Y(r) < b: return 'stairs', lambda y: stairway(y, a, b, zt, zb)
        for x0, y0, x1, y1, _, z, _ in WALKS:
            if x0 <= X(c)+8 < x1 and y0 <= Y(r)+8 < y1: return 'bridge', lambda y: z
        f = outward(OUTS, c, Y(r))
        if f: return 'steps', f
        k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
    FLOOR_OF = {n: region(int(c), int(r+.01)-top) for n, (c, r, *_) in {**days, **holes}.items()}; FLOOR_OF.update({n: k for n, k in (more or {}).items()})
    def mouth_z(m, y): x, y0 = MOUTHS[m][:2]; return ground(FLOOR_OF[m], x, min(y, y0))
    dark = []
    for n in MOUTHS: dark += tunnels(MOUTHS, mouth_xy, [n], FLOOR_OF[n])
    SEEN = [box(q) for q in nook if q[4] >= 0]+[box(q) for q in seen]; CH = [tile(q) for q in chests]
    return dict(MAP=map_, FROM=(SHOWN[map_][0]-left, SHOWN[map_][1]-top), GROUNDS=len(F), COL=left, COLS=cols, ROW=top, ROWS=rows+4, X=X, Y=Y, V=V, ground=ground, region=region, lane=lane, mend=lambda zs, xx, yy: None, STAIRS=ST, BRIDGES=WALKS, OUTS=OUTS, CHESTS=CH, EXITS=exits(OUTS), SHUT=set(CH) | {tile(q) for q in shut} | {tile((c, r)) for a, b, c1, d, *_ in gangs for c in range(a, c1+1) for r in range(b, d+1) if r-b != c-a}, HIDDEN={tile(q) for q in (*hidden, *roofed)}, ROOFED=[tile(q) for q in roofed],
        MOUTHS=MOUTHS, DAYS=list(days), HOLES=list(holes), mouth_xy=mouth_xy, mouth_uv=mouth_uv, mouth_z=mouth_z, NOOK=SEEN[:len([q for q in nook if q[4] >= 0])]+dark, SEEN=SEEN, SKIRT=24, HINTS=[box(q) for q in hints], LIGHTER=[box(q) for q in lighter], DEEP=[[(c, r-top) for c, r in q] for q in deep], BOTTOM=bottom, OPEN=[], SETS=[], in_hole=nothing,
        part_lines=lambda: ['chest %d %d %d %d' % (X(c)+8, Y(r)+8, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CH)], SMOKE=['%d %d -   # the light the game paints here: ours falls through a crack in the rock' % ((c-left)*16+8, (r-top)*16+32) for c, r in smoke],
        LIGHTS=[(how, X(c), V(r), *q) for how, c, r, *q in lights], SPIKES=[(X(c), V(r), *q) for c, r, *q in spikes], BROKEN=[box(q) for q in broken], GANGS=GANGS, LEDGES=[(X(a), V(b), X(c), V(d), *q) for a, b, c, d, *q in ledges], FRONT=70, LIDS=lids, PEOPLE=[(n, c, r-top, 0) for n, c, r in cast], BEAM=beam and (X(beam[0]), V(beam[1]), beam[2], X(beam[3]), V(beam[4]), beam[5], beam[6]), BUILT_BY='koltscave', EARTHY=True, floor_like=lambda r, g, b: r < -1)
