"""Narshe town (Map_20010): how high everything lies, and which houses stand where.  Used by town_prep.py and town_scene.py.
x and y are places on the original map (16 to a tile), heights are real (15 units are one metre).  People keep their place on the map and are lifted by the height of the ground."""
import math, numpy as np
PARTS = ('gate', 'west', 'east', 'things', 'ground', 'rocks', 'faces')                        # what town_scene.py builds at the same time
MAP, PAVED, SIZE, COVERS, AREA = 'Map_20010', True, None, 0, (-90, -90, 1114, 1114)                              # SIZE: where the drawing of the map ends, if that is before 1024; COVERS: how much of a tile the picture above it has to fill to hide somebody; AREA: from where to where the ground is built
STREET, TERRACE, WEST, EAST, LEDGE, CLIFF, TOP = range(7)                   # the seven grounds
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def street(x, y):                                                           # the main street climbs from the south gate to the mines in two flights of steps
    if y < 400 and (x <= 666 or y < 200): return ramp(y, 256, 20, 304, 10)
    if x < 546: return ramp(y, 576, 10, 656, 0)                             # the lane on the left has no steps, it just slopes
    return ramp(y, 528, 10, 560, 0) if x > 666 else ramp(y, 576, 10, 608, 0)
def ground(reg, x, y): return street(x, y) if reg == STREET else ramp(y, 752, 40, 800, 30) if reg == CLIFF else {TERRACE: 34, WEST: 66, EAST: 54, LEDGE: 38, TOP: 84}[reg]
# wooden stairs: column, first and last row, height at the top and at the bottom
STAIRS = [(23, 19, 26, 66, 10), (43, 13, 16, 54, 10), (48, 26, 28, 26, 10), (47, 23, 24, 38, 26), (50, 20, 23, 54, 38), (13, 43, 45, 64, 40), (12, 40, 41, 84, 64)]
STONE_STAIRS = [(31, 21, 24, 34, 10)]
# wooden decks: first and last column, first and last row, height, where it is
DECKS = [(22, 18, 23, 18, 66), (47, 22, 48, 22, 38), (47, 25, 48, 25, 26), (50, 19, 51, 19, 54), (49, 37, 49, 39, 54), (12, 42, 14, 42, 64), (11, 39, 13, 39, 84), (13, 36, 19, 36, 84)]
BRIDGE = (28, 8, 41, 8, 54)
SHELF = [(50, 29, 54), (49, 31, 54)]                                         # the high path sticks out over the street here: small wooden landings
DOORS = {(33, 54), (32, 16), (32, 17), (29, 25), (29, 26), (18, 22), (18, 23), (43, 11), (43, 12), (46, 10), (46, 11), (49, 12), (49, 13), (41, 22), (41, 23), (32, 30), (32, 31), (41, 36), (41, 37), (52, 37), (52, 38)}
def region(x, y, upper):
    if y >= 54: return STREET
    if y >= 35 and x < (22 if y <= 39 else 27): return TOP if y <= 39 else CLIFF
    if 13 <= x <= 21 and y <= 26: return WEST
    if 29 <= x <= 33 and 16 <= y <= 22: return TERRACE
    if x in (49, 50, 51) and 22 <= y <= 24 and not (x == 51 and y < 24): return LEDGE
    return EAST if upper or (y == 8 and x >= 42) or (x, y) in ((53, 9), (43, 11), (43, 12)) else STREET
def lane(x, y, upper):                                                      # what a person on this tile stands on: kind, and the height at any y of the tile
    for c, a, b, zt, zb in STAIRS+STONE_STAIRS:
        if x == c and a <= y <= b: return 'stairs', lambda py: ramp(py, a*16, zt, b*16+16, zb)+1.6*max(0, min(1, (py-a*16)/3, (b*16+16-py)/3))       # on the treads, not in them
    for x0, y0, x1, y1, z in DECKS+([BRIDGE]+[(a, b, a, b, c) for a, b, c in SHELF] if upper else []):
        if x0 <= x <= x1 and y0 <= y <= y1: return 'deck', lambda py: z
    r = region(x, y, upper); return r, lambda py: ground(r, x*16+8, py)
# places where the ground belongs to a level although nobody walks there: x0, y0, x1, y1, level
FORCE = [(510, 336, 541.5, 390, TERRACE), (496, 226, 548, 290, TERRACE), (646, 146, 737, 205, EAST), (676, 128, 737, 146, EAST), (737, 128, 900, 288, EAST), (786, 380, 852, 434, LEDGE), (740, 288, 786, 353, LEDGE), (238, 300, 322, 352, WEST), (270, 300, 322, 386, WEST), (800, 536, 866, 626, EAST), (786, 436, 818, 450, STREET), (640, 209, 720, 262, STREET)]
CRAG = [(208, 640, 240, 672), (652, -100, 720, 54), (720, -100, 737, 38)]                           # bare rock beside the stairs, and at the north end where the original has a house on stilts (rock fits the scenery better)
# the mountains over the ways into the mine: middle x, y of the foot, height of the foot, how far they reach to the left, to the right and to the back, how high they rise, over which length they rise from the front, and over which length the part to the left of the way in climbs in ledges, and whether they already rise over the timber of the door
MOUNTAIN = [(434, 100, 54, 150, 104, 220, 124, 0, 140, False), (122, 664, 84, 96, 112, 270, 112, 110, 0, False), (350, 700, 40, 92, 62, 104, 118, 0, 0, True)]        # the second one stands where the original has a flat shelf of snow: seen from the side that left only a thin arch of rock over the door
# ways into the mine. The original draws a timber frame around the tile where the way in begins, a barrel to the right of it and a lantern on the barrel: middle x, y of the opening and height of the ground
MOUTHS = [(421.5, 126.5, 54), (165.5, 574.5, 84), (357.5, 702.5, 40)]
SECRET = (248., 912., 15., 38., 66.)                                         # the hidden way out of the mine: middle and front of the opening, half its width, its height, how far it goes in.  A door of rock closes it (part 1), and sinks into the ground when Locke pulls the lever inside
GEAR = {'big': (8.7, 18.5), 'small': (3.6, 15.4), 'pitch': 3.2, 'turns': 3, 'runs': (5, 7), 'leaf': 9, 'speed': 135}      # the winding gear: radius of the chain and height of the axle at the big wheel and at the small one, how long two links of the chain are, which parts turn and run (the leaves of the doors are a part, too; the odd numbers are seen from the start), and how many degrees the big wheel turns in a second, counted in the original
# the seven winding gears: middle of the big wheel, middle of the small gear box, height of the ground there, how much lower the gear box stands, and whether they need a platform on the rock
MACHINES = [(571.9, 837., 597.9, 841.4, 0, 0, False), (446, 243, 473, 247.5, 97, 0, True), (320, 461, 347, 465.5, 98.5, 0, True), (284, 511, 311, 515.5, 104, 0, True), (774, 74, 747, 78.5, 123, 0, True), (898, 335, 872.5, 339, 107, 0, True), (795.5, 733.5, 772.5, 736.5, 57.6, 0, False)]
FANS = [(616, 794, 69, 8.), (616, 550, 54, 7.6), (712, 374, 54, 7.6)]        # the fans over the gates: middle x, y of the front, height of the axle, radius
LEAF, LEAF_H, LEAF_BACK = 13.5, 30, .4                                       # a door: how wide and how high, and how far behind the front of the house its hinge is
def strands(ub, vb, us, vs):                                                 # the two straight pieces of the chain: where each leaves the big wheel, which way it goes from there, and how long it is.  First the upper one
    r, s = GEAR['big'][0], GEAR['small'][0]; d = math.hypot(us-ub, vs-vb); e = ((us-ub)/d, (vs-vb)/d); c = (r-s)/d; k = math.sqrt(1-c*c); up = 1 if us > ub else -1; out = []
    for sd in (up, -up): n = (e[0]*c-e[1]*k*sd, e[1]*c+e[0]*k*sd); a = (ub+n[0]*r, vb+n[1]*r); b = (us+n[0]*s, vs+n[1]*s); L = math.dist(a, b); out.append((a, ((b[0]-a[0])/L, (b[1]-a[1])/L), L))
    return out
def gear_face(m): (xb, yb, xs, ys, *_) = m; l, r = ((xb, yb), (xs, ys)) if xs > xb else ((xs, ys), (xb, yb)); d = math.dist(l, r); u = ((r[0]-l[0])/d, (r[1]-l[1])/d); return l, u, (0., d) if xs > xb else (d, 0.)      # the left end, the way to the right, and where the big and the small wheel are along it
def swaps():                                                                 # what moves on this map, see src/Parts.cs
    out = ['slide 1 248 888 0 0 -47 0.7']                                    # the rock before the hidden way out: the part, the middle of the game's own drawing of it, how far it goes east, south and up, in how many seconds
    for x, y, z, r in FANS: out.append(f"spin {GEAR['turns']} {x} {y} {z} 0 -1 0 -112 {r+1:g}")
    for m in MACHINES:
        (x, y), (a, b), (ub, us) = gear_face(m); z, low = m[4:6]; (rb, vb), (rs, vs) = GEAR['big'], GEAR['small']; vs -= low; way = 1 if us > ub else -1; at = lambda u, v, d=0: f'{x+a*u-b*d:.2f} {y+b*u+a*d:.2f} {z+v:.2f}'      # d: in front of it
        out += [f"spin {GEAR['turns']} {at(ub, vb)} {-b:.4f} {-a:.4f} 0 {way*GEAR['speed']} 12.6", f"spin {GEAR['turns']} {at(us, vs)} {-b:.4f} {-a:.4f} 0 {way*GEAR['speed']*rb/rs:.1f} 5.6"]
        for k, (p, d, L) in enumerate(strands(ub, vb, us, vs)): s = (-1, 1)[k]*GEAR['pitch']; out.append(f"chain {GEAR['runs'][k]} {at(p[0]+d[0]*L/2, p[1]+d[1]*L/2)} {a*d[0]*s:.4f} {-b*d[0]*s:.4f} {d[1]*s:.4f} {math.radians(GEAR['speed'])*rb:.2f} {L/2+4:.1f}")
    for tx, ty in REGIONS: x, y, z = min(((h['x0']+u, h['yf'], h['z']) for h in HOUSES for t, u, v in h['holes'] if t == 'door'), key=lambda q: abs(q[0]-tx*16-8)+abs(q[1]-ty*16-20)) if (tx, ty) != (33, 54) else (536, 876, 0); assert abs(x-tx*16-8) < 9 and abs(y-ty*16-16) < 24, (tx, ty, x, y); out.append(f"swing {GEAR['leaf']} {tx*16+8} {ty*16+16} {x-LEAF/2:g} {y-LEAF_BACK:g} {z:g} 88 0.45 36")
    return out
HALL = 20                                                                    # how deep the little hall behind such a door is
def halls(): return [(536, 876, 20)]+[(h['x0']+u, h['yf'], 14.5 if h['name'] == 'shield shop front' else 18 if h['name'] == 'east house front' else HALL) for h in HOUSES for t, u, v in h['holes'] if t == 'door']      # middle x, y of the front, depth
REGIONS = [(33, 54), (41, 36), (32, 30), (29, 25), (41, 22), (43, 11), (46, 10), (49, 12), (32, 16), (18, 22), (52, 37)]      # the doors that can be opened: where the game has its moving picture of them, in tiles
SWAPS = swaps
MATES = [{'secret door', q} for q in ('rocks', 'secret barrel', 'secret drifts')]+[{'secret drifts', 'secret barrel'}, {'secret drifts', 'rocks'}, {'secret barrel', 'rocks'}]
DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, BARREL_AT = 24, 34, 64, math.radians(30), (24.5, -1.5)      # clear width and height, depth of the tunnel, turned this much to the right as in the original, place of the barrel (to the right, forward)
def hand(m): return m[3] if len(m) > 3 else 1                                                       # 1: barrel on the right, way in turned to the right, -1: the other way round
def door_xy(m, u, v): t = DOOR_TURN*hand(m); return m[0]+u*math.cos(t)+v*math.sin(t), m[1]-u*math.sin(t)+v*math.cos(t)      # u to the right along the opening, v forward out of it
def door_uv(m, x, y): t = DOOR_TURN*hand(m); return (x-m[0])*math.cos(t)-(y-m[1])*math.sin(t), (x-m[0])*math.sin(t)+(y-m[1])*math.cos(t)
INSIDE = {(10, 35)}                                                                             # a tile behind a mine door, where nobody ever stands
PICTURE = [(c*16-2, r*16-32, c*16+32, r*16-1) for c, r in ((26, 8), (10, 36), (22, 44))]         # there the picture shows the frame and the barrel before the rock, not snow
COVERED = {(40, 8), (40, 9), (40, 10), (40, 11), (41, 9)}                       # tiles below the shield shop: the original shows a wall there
# ---- houses: name, height, x0, x1, back, front, storeys, which way the roof faces, roof angle, what is on the front (kind, along, up), chimneys, other
_house = lambda name, z, x0, x1, yb, yf, floors, roof='gable', ang=47, holes=(), chim=(), **o: dict(name=name, z=z, x0=x0, x1=x1, yb=yb, yf=yf, floors=floors, roof=roof, ang=ang, holes=holes, chim=chim, **o)
HOUSES = [
    _house('elder house', 66, 245.5, 351, 308, 346.5, (37,), 'eaves', 44, [('tools', 7.2, 22), ('lit', 22, 16)], [(312, 318)], dormers=[(264, False), (333, False)]),
    _house('elder house front', 66, 277, 318, 314, 379.5, (38,), holes=[('door', 19, 0)]),
    _house('smithy', 10, 392, 489.5, 348, 396, (41,), 'eaves', 38, [], dormers=[(440, False)], verge=1.4),
    _house('smithy left', 10, 392, 427.5, 358, 427.5, (41,), holes=[('dark', 12, 17), ('tools', 29.4, 22)]),
    _house('smithy right', 10, 452.5, 490.5, 358, 427.5, (41,), holes=[('door', 18, 0), ('pouch', 32.7, 22)]),
    _house('terrace house', 34, 501.5, 541.5, 230, 283.5, (39,), 'eaves', 42, [('door', 18.5, 0)], [(527, 244)], dormers=[(511, False), (532, True)]),
    _house('tall house', 10, 549.5, 587, 254, 347.5, (39, 71), holes=[('tools', 31.5, 22), ('bay', 18.7, 53)]),
    _house('north house', 20, 546, 586.5, 80, 121.5, (36, 63), holes=[('lit', 20.2, 42)]),
    _house('shield shop', 54, 658, 767, 151, 187.5, (39,), 'eaves', 44, [('door', 86, 0)], [(730, 160)]),
    _house('shield shop front', 54, 674, 719, 156, 203.5, (39,), holes=[('door', 22, 0), ('shield', 6.4, 22)]),
    _house('hill house', 54, 773, 824, 152, 219.5, (39,), 'eaves', 38, [('door', 19, 0)], [(808, 170)], dormers=[(792, False)]),
    _house('hill house front', 54, 821, 893, 174, 266.5, (40,), ang=40, holes=[('tools', 7, 22), ('dark', 24, 17)]),
    _house('lamp shop', 10, 645.5, 682, 256, 379.5, (39, 63), holes=[('door', 20.5, 0), ('tools', 5.9, 22.5)]),
    _house('bridge house', 38, 743.5, 783, 294, 347.5, (41,), holes=[('dark', 19.5, 17)]),
    _house('weapon shop', 10, 501.5, 542.5, 468, 507.5, (39,), 'eaves', 44, [('door', 18.5, 0), ('small', 34, 20)], [(526, 478)]),
    _house('arch house left', 10, 549, 586.5, 509, 545, (34, 52), ang=43, holes=[('small', 18.7, 38)]),
    _house('lane house right', 0, 549, 586.5, 574, 651.5, (42, 65), holes=[('small', 18.7, 48)]),
    _house('lane house left', 0, 485, 523.5, 586, 683, (38, 62)),
    _house('passage room', 42.5, 528.4, 545.4, 594, 607, (12.5,), 'eaves', 34, [('small', 8.5, 3)], plinth=False, floor=True, verge=-.3),
    _house('house on posts', 43, 417, 478, 572, 620, (33,), ang=38, holes=[('small', 12, 13), ('lit', 30.5, 10), ('small', 49, 13)], plinth=False, floor=True, posts=[(419, 618), (419, 584)]),
    _house('inn', 0, 646.5, 683, 507, 603.5, (41, 65), holes=[('door', 21, 0), ('bed', 6, 22.5), ('lit', 8, 47), ('dark', 28.5, 47)]),
    _house('ventilator house', 10, 690, 731, 478, 515, (34,), 'eaves', 36, [('bay', 23, 15)], [(697, 486)]),
    _house('shed', 0, 724, 766, 644, 674, (34,), 'eaves', 36, [('dark', 24, 15), ('tools', 7, 20)]),
    _house('east house', 54, 805.4, 862, 562, 600, (35,), 'eaves', 36, [('tools', 7.6, 21)], [(811, 574)]),
    _house('east house front', 54, 820.5, 862, 588, 619.5, (35,), ang=40, holes=[('door', 19.5, 0), ('small', 34.5, 18)]),
    _house('far house', 58, 913, 958, 345, 414, (40,), holes=[('dark', 22, 17)], posts=[(916, 412), (935, 412), (955, 412)], floor=True, plinth=False),
    _house('lonely house', 36, 817, 862, 692, 734, (36,), 'eaves', 42, [('dark', 15, 15)], posts=[(820, 732), (839, 732), (859, 732)], floor=True, plinth=False)]
GONE = [_house('mine house', 60, 658, 702, 0, 50, (39,), holes=[('dark', 22, 17)], posts=[(661, 48), (680, 48), (699, 48)], feet=[-41.5, -41.5, -41.5], floor=True, plinth=False)]                                                                   # houses taken out again. They are still made and then dropped, so that the chance numbers of everything else stay the same
REDO = [(278, -100, 542, 128), (14, 344, 250, 636), (14, 636, 150, 672), (236, 572, 414, 712), (203, 868, 297, 924)]                                                                   # x0, y0, x1, y1: corners whose stones are laid anew; all other stones come from town_stones.npz
ARCHES = [(616, 550, 511, 10), (712, 374, 338, 10)]                         # middle, front, back, height of the street
GATE_FOOT = [(436, 804, 559, 880, 0), (498, 742, 588, 804, 0), (644, 742, 746, 804, 0), (560, 792, 590, 832, 0), (642, 792, 698, 814, 0), (640, 872, 722, 906, 0), (570, 832, 596, 850, 0), (722, 846, 782, 866, 0)]
BOILERS = [(656, 886, 0), (592, 373.5, 10), (400, 500.5, 10), (700, 568, 0), (747, 619.5, 0)]
YARDS = [(x-10, y-10, x+10, y+10, z) for x, y, z in BOILERS[1:]]+[(737, 354, 752, 412, 10), (592, 160, 608, 176, 20), (560, 380, 592, 402, 10), (686, 578, 702, 592, 0)]                          # only level ground
FOOT = GATE_FOOT+[(h['x0']-1, h['yb']-1, h['x1']+1, h['yf']+2, h['z']) for h in HOUSES]+YARDS
LOOSE = {tuple(q[:4]) for q in YARDS}|{(640, 872, 722, 906), (570, 832, 596, 850)}                                    # no walls here, so no snow drifts against them
# brick walls that hold a level up: x0, x1, y of the face, height at the foot and at the top
WALLS = [(513, 540.5, 391, 10, 34), (647, 685.6, 207.5, 9, 54), (706.4, 737, 207.5, 9, 54), (739.6, 751, 350.6, 9, 38), (787.4, 850, 435, 9, 38)]
# the stone steps in the street: x0, x1, top y, bottom y, height at the top and at the bottom
STEPS = [(590.6, 643, 576, 608, 10, 0), (590.6, 643, 256, 304, 20, 10), (687, 768, 528, 560, 10, 0), (495.5, 513, 336, 400, 34, 10)]

# ---- what town_prep.py and town_scene.py have to know about this place
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 7, [0, 1.4, 2.4, 2, 1.6, 1.5, 3], (TOP, WEST, EAST, LEDGE, CLIFF, TERRACE), (10, 34, 38, 54, 66)
def level_heights(xx, yy, one, like):                                       # the height each of the grounds would have everywhere
    flat = {TERRACE: 34, WEST: 66, EAST: 54, LEDGE: 38, TOP: 84}
    return [np.where(xx < 546, one(lambda v: street(500, v)), np.where((xx > 666) | ((xx > 645) & (yy > 205) & (yy < 400)), one(lambda v: street(700, v)), one(lambda v: street(616, v))))]+[one(lambda v: ground(CLIFF, 0, v))+0*xx if k == CLIFF else np.full(like, flat[k], np.float32) for k in range(1, 7)]
def broad(x, y, up): return (y == 8 and up) or (y == 36 and x > 12)          # below these bridges the rock stays further down, for their timber
SHOWN, FIELDS, LOOSE_DECKS, HOLLOWS, STAIR_FEET, FREE = [(DECKS[-1][0]*16-4, DECKS[-1][3]*16+17, DECKS[-1][2]*16+24, DECKS[-1][3]*16+20, DECKS[-1][4]-15)], [], [], [(232.5, 263.5, 846, 917, .6, 38.)], (0, 10, 40), [(440, 118, 684, 132)]
DEEP, SNOW_FINE = [], 100                                 # places where the rock stays low; single big stones; how far from the ways the snow is modelled finely
# snow fields with a level of their own; decks nobody walks on; holes in the rock; heights where stairs end on the ground; no stones in the wall there: the railing of the high bridge
GRATES = [(38, r) for r in (7, *range(9, 15), *range(19, 25), *range(26, 35), *range(38, 42))]+[(37, 12), (39, 12)]+[(c, 25) for c in range(31, 46)]+[(c, 28) for c in range(25, 31)]+[(27, 27), (31, 32), (33, 32)]
GRATINGS = [(608, 754, 624, 834), (592, 864, 640, 912)]                      # the big gratings at the gate
ROADS = [(589, 100, 643, 838), (556, 846, 702, 914), (527, 874, 568, 906), (497, 396, 742, 420), (398, 440, 500, 466), (690, 340, 738, 420)]
RUTS = [(602, 2.5), (626, 2.5)]                                              # wheel ruts of the ore carts
STONES_MORE = [(221, 906, 45, 10.6, 2), (220, 912, 20, 9.4, 1), (206, 901, 53, 12, 2), (204, 909, 27, 10.5, 1), (275, 906, 47, 10.6, 2), (276, 912, 19, 9.4, 1), (290, 901, 56, 12, 2), (292, 910, 28, 10.5, 1),      # both sides of the hidden way out
    (239, 906, 60.5, 11.8, 0), (257, 907, 62, 12.2, 0), (248, 893, 68, 14, 0), (222, 893, 64, 12.5, 1), (274, 893, 66, 12.5, 1), (233, 884, 73, 14, 0), (263, 884, 74, 14, 0), (248, 878, 78, 14, 0), (210, 886, 62, 12, 1), (288, 886, 64, 12, 1)]       # and the brow of rock over it
PRINTS = [(607, 1036, .06, -1, 12), (642, 1030, -.12, -1, 10), (560, 985, -.22, -1, 11), (520, 1010, 1, -.35, 9), (520, 384, -.05, -1, 9), (232, 352, .5, 1, 5), (262, 400, .3, -.6, 3), (150, 590, 1, .1, 5), (376, 744, -1, .25, 5), (330, 780, -.3, 1, 5), (818, 400, 0, -1, 2), (846, 380, -.25, -1, 6), (806, 470, .3, -1, 5), (800, 560, .05, -1, 6)]
SOLID_MORE = [(462, 313, 490, 321, 34), (470, 246, 497, 254, 34), (750, 611, 768, 621, 0), (662, 120, 684, 132, 54)]                    # pipes and the like
CAST = [('terra_up', 38, 58, 0, 0), ('locke_up', 37, 60, 0, 0), ('locke_front', 33, 57, 0, 0), ('terra_front', 38, 51, 0, 0), ('locke_front', 38, 39, 0, 0), ('terra_up', 37, 26, 0, 0), ('locke_front', 40, 28, 0, 0), ('terra_front', 32, 20, 0, 0), ('locke_up', 23, 22, 0, 0), ('terra_front', 18, 25, 0, 0), ('locke_front', 49, 15, 0, 1), ('terra_up', 43, 15, 0, 0), ('locke_front', 34, 8, 0, 1), ('terra_front', 38, 12, 0, 0), ('locke_front', 53, 27, 0, 1), ('terra_front', 47, 22, 0, 0), ('locke_front', 27, 31, 0, 0), ('terra_front', 12, 38, 0, 0), ('locke_front', 16, 36, 0, 0), ('terra_front', 19, 45, 0, 0), ('locke_front', 44, 38, 0, 0), ('terra_front', 51, 39, 0, 1)]                    # who stands where in the test pictures
