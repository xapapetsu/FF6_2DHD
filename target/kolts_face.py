"""What the four open places of Mount Kolts have in common (kolts, koltspeak, koltsbowl and koltsgate _levels.py): the light, how a height is found for every step, the rock around the mouths of the caves, and the shape of the mountain between the ways.
Every plan only says where its terraces, caves, gorges and paths lie and calls place().  It gets back the names that town_prep.py and town_scene.py ask for."""
import json, math, numpy as np, os
import snow_ways
from town_levels import hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT
MEADOW, ICY, EVENING = True, -1, 1                                            # green instead of white (the renderer reads the -1), and it is day
SUNLIGHT = (-.56, -.42, .70, .62, .42)                                        # where the sun stands, how bright it is, how bright the sky is
PAVED, WILD, SIZE, COVERS, PARTS, BUILT_BY = False, True, None, 2, ('things', 'ground', 'rocks', 'faces'), 'kolts'
def cover_like(b, g, r): return g-r > 4                                       # where the original is green
STREET, WAYS, LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 0, 1, 2, [0, 0], (), ()
STAIRS, STONE_STAIRS, DECKS, LOOSE_DECKS, DEEP, SHELF, FIELDS, FORCE, CRAG, MOUTHS, HOUSES, GONE, REDO, ARCHES, BOILERS, WALLS, STEPS, SHOWN, STAIR_FEET, FREE, GRATES, GRATINGS, RUTS = [[] for _ in range(23)]
BRIDGES, RIMSTONES = [], []; COVERED, INSIDE, DOORS, LOOSE = set(), set(), set(), set(); FOOT = [(5000, 5000, 5010, 5010, 0)]; ROADS = [(5000, 5000, 5010, 5010)]
BELOW = 9e9                                                                   # small bits and backs are never seen, because the camera always looks north: they are left out
def broad(x, y, up): return True
SNOW_FINE, BREAK, TERRACES, PRINTS, STEEP, TRODDEN, ROCKY, SLIDES = 160, 12, [], [], [], [], False, .98      # ROCKY: not where the original draws rock, but wherever it is steep; SLIDES: how steep
CAVE_DEEP = 56.
def along(pts, x, y):                                                         # how far away a line is, and its height there if it has one
    d, z = np.full(np.broadcast(x, y).shape, 1e9), np.zeros(np.broadcast(x, y).shape)
    for a, b in zip(pts, pts[1:]): t = np.clip(((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2), 0, 1); q = np.hypot(x-a[0]-t*(b[0]-a[0]), y-a[1]-t*(b[1]-a[1])); near = q < d; d = np.where(near, q, d); z = np.where(near, a[2]+t*(b[2]-a[2]) if len(a) > 2 else 0, z)
    return d, z
def flood(free, starts):                                                      # the tiles one can reach on foot
    ok = set(); todo = [*starts]
    while todo:
        x, y = todo.pop()
        if (x, y) in free and (x, y) not in ok: ok.add((x, y)); todo += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
    return ok

def place(folder, map_, area, starts, drop, pins, caves, body, far=(), sink=0., storeys=None, round_=(), deck=None, more=lambda: {}, valley=-58., peaks=(), river=((-9e3, -9e3), (-8.9e3, -9e3)), trails=(), boxes=(), flowers=None, boulders=(), posies=(), rims=(), grow=None, cast=()):
    """starts: one tile of every terrace that can be reached (the other green ledges are only green ledges).  drop and pins: see snow_ways.solve.  storeys: where the two storeys of the game lie apart: the tiles on which one walks from one to the other, then drop and pins of the lower one.  deck(x, y): height of a tile of a bridge, or None.  more: ground that goes on where the game's map ends.
    caves: name, middle, where the front stands, height of the ground, half the clear width, height inside, what hangs there (1 = the way goes on here, so somebody has left a lantern; 0 = it comes out here, or only leads to a dead end), and if need be how deep it is and how high the rock over it may go.  rims: see level_heights."""
    D = {}; file = [os.environ.get('FF6_MAPS', '')+'/'+folder+'/ways%s.json' % q for q in ('', '2')]; lanes = [{}, {}]; pins = {k: v+sink for k, v in pins.items()}; hangs = deck or (lambda x, y: None); deep_of = lambda q: q[7] if len(q) > 7 and q[7] else CAVE_DEEP
    caves = [(*q[:3], q[3]+sink, *q[4:]) for q in caves]; far, round_ = [[(x, y, z+sink) for x, y, z in q] for q in (far, round_)]; river_z = valley-34.+sink
    def collision(m):                                                         # as a rule the second storey only lets people pass in front of something: both are one then
        a, b = [{(x, y) for y in range(m.h) for x in range(m.w) if k in m.col and m.col[k][y*m.w+x] in ok} for k, ok in (('GroundCollision', (0, 4)), ('UpperCollision', (0,)))]; D['both'] = [a, b]; way = flood(a | b, starts); return [0 if (x, y) in way else 1 for y in range(m.h) for x in range(m.w)]
    def prepare(walk):
        walk = [q for q in walk if hangs(*q) is None]; a, b = D['both']
        if not storeys: lanes[0].update(snow_ways.solve(walk, drop, pins)); snow_ways.save(lanes[0], file[0]); return
        up, low = [q for q in walk if q in b], [q for q in walk if q in a]; lanes[1].update(snow_ways.solve(up, drop, pins)); join = {(x, y+i): lanes[1][x, y][i] for x, y in storeys[0] for i in (0, 1) if (x, y+i) in low}
        lanes[0].update(snow_ways.solve(low, storeys[1], {**join, **{k: v+sink for k, v in storeys[2].items()}})); [snow_ways.save(lanes[k], file[k]) for k in (0, 1)]
    def load():
        if not lanes[0]: [lanes[k].update(snow_ways.load(file[k])) for k in range(2 if storeys else 1)]
    def tile(x, y, upper=False):
        load(); q = lanes[1] if (upper and storeys and (x, y) in lanes[1]) or (x, y) not in lanes[0] and (x, y) in lanes[1] else lanes[0]
        return q[x, y] if (x, y) in q else q[min(q, key=lambda p: (p[1] != y, abs(p[0]-x)))]                                        # a few tiles belong to neither storey: the grass there is as high as beside it
    def lane(x, y, upper):
        if hangs(x, y) is not None: z = hangs(x, y)+sink; return 'deck', lambda py: z
        q = tile(x, y, upper); return WAYS, lambda py: snow_ways.height(q, y, py)
    HOLLOWS, PICTURE, STONES_MORE, MOUNTAIN = [], [], [], []
    for q in caves:
        _n, _x, _y, _z, _w, _h, _l = q[:7]; dp = deep_of(q); lid = q[8] if len(q) > 8 else 9e9; _t = _z+_h; st = []
        HOLLOWS += [(_x-_w-4.5, _x+_w+4.5, _y-dp-4, _y+1, _z-4, _z+_h-1), (_x-_w-2, _x+_w+2, _y-3.5, _y+30, _z-5, _z+_h+5)]; PICTURE.append((_x-_w-32, _y-min(66, dp+10), _x+_w+32, _y-1))
        st += [(_x+s*(_w+15+k % 2*2.5), _y-5-k*2.2, _z+13+k*12.5, 10.5-k*.3, 1+k % 2) for s in (-1, 1) for k in range(5)]+[(_x+s*(_w+29), _y-3-k*3, _z+11+k*13, 11, 1+k % 2) for s in (-1, 1) for k in range(5)]                      # rock beside the mouth and over it, in one piece: x, y, height of its top, size, how slender
        st += [(_x+u, _y-14-abs(u)*.08, _t+12.5+(2 if k % 2 else 0), 10.5, 0) for k, u in enumerate(np.linspace(-_w-9, _w+9, max(4, int(_w*.36))))]+[(_x+u, _y-11.5-abs(u)*.10, _t+27+(4 if k % 2 else 0), 11., 1) for k, u in enumerate(np.linspace(-_w-14, _w+14, max(4, int(_w*.38))))]
        st += [(_x+u, _y-19-abs(u)*.10, _t+48+(k % 2)*5, 12.5, 2) for k, u in enumerate(np.linspace(-_w-17, _w+17, max(4, int(_w*.34))))]+[(_x+u, _y-30, _t+64+(k % 2)*6, 13.5, 2) for k, u in enumerate(np.linspace(-_w-20, _w+20, 4))]
        STONES_MORE += [s for s in st if s[2] < _z+lid]; MOUNTAIN.append((_x, _y-4, _z, _w+46, _w+46, 90, min(_h+78, lid), 0, 0, True))
    def level_heights(xx, yy, one, like):
        import cv2
        load(); s_ = lambda t: (lambda q: q*q*(3-2*q))(np.clip(t, 0, 1)); n = lambda a, b, s, d=3: snow_ways.fbm(xx*a, yy*b, s, d); x0, y0 = int(xx[0, 0]), int(yy[0, 0]); solid = {**lanes[0], **lanes[1], **{k: tuple(v+sink for v in q[:2])+tuple(q[2:]) for k, q in more().items()}}
        M = snow_ways.field(solid, xx, yy, far+round_).astype(np.float64); own, on = np.zeros(xx.shape, np.float32), np.zeros(xx.shape, bool)
        for (x, y), q in solid.items():
            for j in range(16): own[y*16+j-y0, x*16-x0:x*16+16-x0] = snow_ways.height(q, y, y*16+j+.5)
            on[y*16-y0:y*16+16-y0, x*16-x0:x*16+16-x0] = True
        for p in rims:                                                        # the upper storey goes on a little further than its tiles, so that its edge is not a row of steps
            a = np.zeros(xx.shape, np.uint8); cv2.fillPoly(a, [np.round(np.array(p)-(x0, y0)).astype(np.int32)], 1); up = np.zeros(xx.shape, bool)
            for x, y in lanes[1]: up[y*16-y0:y*16+16-y0, x*16-x0:x*16+16-x0] = True
            a = (a == 1) & ~up; own[a] = snow_ways.beside(up, own)[1][a]; on |= a
        import cv2
        k = np.ones((21, 21), np.uint8); v = own.copy(); hi, lo = cv2.dilate(np.where(on, v, -999).astype(np.float32), k), cv2.erode(np.where(on, v, 999).astype(np.float32), k); a = (cv2.GaussianBlur(on.astype(np.float32), (0, 0), 7) > .41+.10*(n(.09, .09, 41)-.5)) & ~on & (hi-lo < 16); own[a] = snow_ways.beside(on, own)[1][a]; on |= a; D['wide'] = on.copy()      # the edge of a way runs across the corners of its tiles instead of along them
        if round_: d, z = along(round_, xx, yy); q = (d < 11+3*(n(.07, .07, 9)-.5)) & ~on; own[q] = z[q]; on |= q
        d, side = snow_ways.beside(on, own)
        away = s_((d-8)/40); gy, gx = np.gradient(cv2.GaussianBlur(M, (0, 0), 9)); lean = s_((np.hypot(gx, gy)-.22)/.5); away = away*(.12+.88*lean); M = M+away*(46*(n(.021, .0055, 21)-.5)+20*(n(.055, .015, 22)-.5)+20*(n(.012, .012, 23)-.5))                       # ribs and gullies that run down the face
        S = 62.; u = M/S+1.1*(n(.0065, .0065, 24)-.5); k = np.floor(u); f = u-k; b = .16+.34*n(.02, .012, 25); g = s_((f-b)/(1-b)*1.05); bench = S*(k+g)-1.1*S*(n(.0065, .0065, 24)-.5); w = s_((n(.011, .009, 26)-.36)/.2)*away; M = M+(bench-M)*w                    # tall steps, here and there with a bench of grass
        m = 5+15*s_((n(.04, .04, 27)-.32)/.36); a = np.maximum(d-m, 0); z = np.clip(M, side-4.6*a-1.5*s_(d/9), side+3.6*a+1.5*s_(d/9)); z = np.where(on, own, z)
        foot = np.zeros(xx.shape, np.uint8); [cv2.fillPoly(foot, [np.round(np.array(p)-(x0, y0)).astype(np.int32)], 1) for p in body]; wob = 20*(n(.03, .03, 31)-.5)+9*(n(.09, .09, 32)-.5); out = cv2.distanceTransform(1-foot, cv2.DIST_L2, 5); inn = cv2.distanceTransform(foot, cv2.DIST_L2, 5) if not foot.all() else np.full(xx.shape, 999, np.float32); rim = out-inn+wob*s_((d-4)/14); free = rim > 0; free &= ~on & (d > 3)
        if free.any():                                                        # beyond its foot the mountain breaks off into the valley
            edge = snow_ways.beside(~free, z.astype(np.float32))[1]; a = cv2.distanceTransform(free.astype(np.uint8), cv2.DIST_L2, 5)*(.80+.42*n(.016, .016, 33)); fall = np.interp(a, (0, 6, 22, 32, 58, 84, 128, 220, 420), (0, 34, 150, 166, 300, 356, 430, 520, 640)); z = np.where(free, edge-fall, z)
            floor = sink+valley+44*(n(.006, .006, 34)-.5)+14*(n(.02, .02, 35)-.5)+.10*np.maximum(-yy-60, 0)
            for cx, cy, wide, high in peaks: u = np.hypot(xx-cx, (yy-cy)*1.2)/wide; floor = floor+high*np.clip(1-u, 0, 1)**1.35*(.66+.68*n(.012, .012, 36))
            r, _ = along(river, xx+22*(n(.02, .02, 37)-.5), yy); t = s_((r-13)/46); floor = np.where(r < 60, (river_z-7)*(1-t)+floor*t, floor); soft = np.exp(-((z-floor)/24)**2)*8; z = np.where(free, np.maximum(z, floor)+soft, z)
        return [z.astype(np.float32)]*2
    def wider(tiles): return D['wide'] & ~tiles
    def trail(x, y):                                                          # how much of the grass is gone: 1 in the middle of the track, 0 away from it
        x, y = np.asarray(x, float), np.asarray(y, float); t = np.zeros(np.broadcast(x, y).shape)
        for pts, wide in trails: t = np.maximum(t, 1.05-along(pts, x, y)[0]/(wide+3*np.sin(x*.05+y*.037)))
        return np.clip(t, 0, 1)
    solid = [(c*16, r*16+5, c*16+16, r*16+17, 0) for c, r in boxes]+[(x-r, y-r*.8, x+r, y+r*.8, 0) for x, y, r in boulders]+([(flowers[0]-7, flowers[1]-4, flowers[0]+7, flowers[1]+4, 0)] if flowers else []); clear = [(c*16-4, r*16-5, c*16+22, r*16+26) for c, r in boxes]+[(x-r*2.1, y-r*3, x+r*2.3, y+r*1.9) for x, y, r in boulders]
    return dict(MAP=map_, AREA=area, MARGIN=max(-area[0], -area[1], area[2]-1024, area[3]-1024)+20, collision=collision, prepare=prepare, tile=tile, lane=lane, level_heights=level_heights, trail=trail, wider=wider, CAVES=[(*q[:7], deep_of(q), q[8] if len(q) > 8 else 9e9) for q in caves], HOLLOWS=HOLLOWS, PICTURE=PICTURE, STONES_MORE=STONES_MORE, MOUNTAIN=MOUNTAIN, SINK=sink, RIVER=list(river), RIVER_Z=river_z, TRAILS=list(trails),
        BOXES=list(boxes), FLOWERS=flowers, BOULDERS=list(boulders), POSIES=list(posies), GROW=grow or (area[0]+40, area[1]+40, area[2]-40, area[3]-40), SOLID_MORE=solid, CLEARED=clear, SWAPS=[f'chest {c*16+8} {r*16+8} {2*i+1} {2*i+2}' for i, (c, r) in enumerate(boxes)], CAST=[(*q, 0, 0) for q in cast],
        MATES=[{'rocks', n} for n in ('bushes', 'mouths', 'ivy', 'bridge', 'valley', 'flowers', 'boulders', 'rim')]+[{'rock faces', 'bridge'}, {'mouths', 'ivy'}, {'mouths', 'lantern'}, {'valley', 'bushes'}, {'rocks', 'river'}, {'ivy', 'bushes'}])      # these may touch: bushes and trees lean on the rock, the timber is let into it
def puffs(pot, top): return []
