"""The upper end of Narshe (Map_20020): how high everything lies, and what stands where.  The same names as in town_levels.py, so that town_prep.py and town_scene.py can build it too.
x and y are places on the original map (16 to a tile), heights are real (15 units are one metre).
A street climbs through a gorge to the gate of the mine in two flights of stairs.  High above it on both sides are snowy shelves, joined by a bridge, and above the gate a path leads north to the cliffs."""
import math, numpy as np
from town_levels import _house, ramp, hand, door_xy, door_uv, DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN, GEAR
BARREL_AT = (21.5, -4.)                                                     # nearer to the timber than in the town: the ways pass close by here
PARTS = ('gate', 'west', 'east', 'things', 'ground', 'rocks', 'faces')                        # what town_scene.py builds at the same time
MAP, PAVED, SIZE, COVERS, AREA = 'Map_20020', False, (848, 896), .6, (-90, -90, 990, 1010)
STREET, TERRACE, WEST, EAST, LEDGE, CLIFF, TOP, ROAD, RISE, HOLE = range(10)
LOW, MIDDLE, UPPER, SHELF_, HIGH, RAIL = 0, 16, 32, 68, 110, 48             # the street below the stairs, between them and at the gate; the shelves; the top; the railway
def north(y): return ramp(y, 40, HIGH+22, 128, HIGH)                         # the path to the cliffs climbs
def street(x, y): return UPPER if y < 500 else MIDDLE if y < 564 else LOW
def ground(reg, x, y): return north(y) if reg == CLIFF else {STREET: LOW, LEDGE: MIDDLE, TERRACE: UPPER, WEST: SHELF_, EAST: SHELF_, TOP: HIGH, ROAD: RAIL, HOLE: 84}[reg]
# wooden stairs: column, first and last row, height at the top and at the bottom
STAIRS = [(21, 15, 20, HIGH, SHELF_), (29, 32, 33, UPPER, MIDDLE), (30, 36, 37, MIDDLE, LOW)]
STONE_STAIRS = []
# wooden decks: first and last column, first and last row, height
DECKS = [(20, 14, 22, 14, HIGH), (24, 12, 26, 12, HIGH), (28, 12, 29, 12, HIGH), (39, 12, 41, 12, HIGH), (28, 31, 30, 31, UPPER), (29, 35, 31, 35, MIDDLE)]
LOOSE_DECKS = [(41, 31, 43, 31, SHELF_), (25, 35, 26, 36, 44), (17, 46, 62, 46, RAIL)]               # nobody walks on these: the end of the road in the east, the hoist of the winch house, the railway
DEEP = [(431, 187, 449, 214, HIGH-46), (272, 726, 396, 760, RAIL-7), (456, 726, 990, 760, RAIL-7)]     # the rock stays low in the gap of the broken bridge and around the trestle
BRIDGE = (25, 27, 35, 27, SHELF_)
SHELF, COVERED = [], set()
GATE_X, GATE_Y = 504, 350                                                    # middle of the gate of the mine, and where the rock begins
INSIDE = {(30, 20), (31, 20), (32, 20), (30, 21), (31, 21), (32, 21), (35, 16)}      # in the tunnels, where nobody ever stands
DOORS = INSIDE | {(24, 10), (31, 10), (37, 25), (35, 17)}
def region(x, y, upper):
    if not upper: return STREET if y >= 37 else LEDGE if y >= 33 else TERRACE
    if x == 35 and y in (16, 17): return HOLE
    return CLIFF if y <= 7 else TOP if y <= 14 else WEST if x <= 25 else EAST
def lane(x, y, upper):                                                      # what a person on this tile stands on: kind, and the height at any y of the tile
    for c, a, b, zt, zb in STAIRS:
        if x == c and a <= y <= b: return 'stairs', lambda py: ramp(py, a*16, zt, b*16+16, zb)+1.6*max(0, min(1, (py-a*16)/3, (b*16+16-py)/3))       # on the treads, not in them
    for x0, y0, x1, y1, z in DECKS+([BRIDGE] if upper else []):
        if x0 <= x <= x1 and y0 <= y <= y1: return 'deck', lambda py: z
    r = region(x, y, upper); return r, lambda py: ground(r, x*16+8, py)
# snow fields nobody reaches that still belong to a level (one point in each): the railway's roads west and east of the trestle, the road in the east, the field behind the last house, the shelf beside the gate
FIELDS = [(100, 750, ROAD), (600, 672, RISE), (800, 430, EAST), (800, 850, STREET), (410, 300, WEST)]
FORCE = [(400, 826, 450, 1124, STREET), (450, GATE_Y+1, 552, 390, TERRACE), (602, 170, 652, 190, TOP), (640, 690, 1024, 736, RISE), (236, 726, 276, 768, ROAD)]
def px(c0, r0, c1, r1): return c0*16, r0*16, c1*16, r1*16
# rock, where the original shows timber, a house or a lantern before it
CRAG = [px(28.4, 17.8, 35, 21), px(17, 13.5, 20, 21.6), px(23.8, 13, 30, 16), px(20, 15, 21, 20), px(22, 15, 23.4, 20), px(38.9, 13, 42.2, 15.2), px(16.8, 30.2, 27.2, 42.2), px(37.6, 29, 41.2, 40), px(40.8, 32, 44.4, 36), px(39.4, 19, 44, 29),
        px(24.6, 24.8, 28.4, 27), px(25, 28, 28.9, 30.2), px(32.2, 24.8, 35, 27), px(32.2, 28, 35.6, 30.2), px(17.4, 44, 24.4, 49), px(34.8, 46.2, 64, 48.8), px(26.8, 4.6, 28.2, 7.2), px(23, 7.5, 25.4, 9.8), px(30.6, 7.5, 33, 9.4), px(36, 23, 38.4, 24.8), px(28, 21, 29.6, 23.2)]
# ways into the mine: middle x, y of the opening, height of the ground, and on which side the barrel with the lantern stands
MOUTHS = [(392, 161, HIGH, -1), (504, 161, HIGH, 1), (601.5, 401, SHELF_, -1)]
# the mountains over the ways into the mine (see town_levels.py)
MOUNTAIN = [(446, 152, HIGH, 150, 80, 230, 118, 0, 0, True), (606, 392, SHELF_, 42, 34, 130, 92, 0, 0, True), (568, 270, 84, 34, 30, 40, 40, 0, 0, True), (GATE_X, GATE_Y, UPPER, 82, 86, 120, 88, 0, 0, True)]
PICTURE = [(368, 100, 418, 158), (480, 100, 530, 158), (576, 350, 626, 398), (456, 280, 552, GATE_Y), (552, 236, 584, 268)]
HOLLOWS = [(GATE_X-28, GATE_X+28, 270, 392, UPPER+.6, UPPER+45), (GATE_X-58, GATE_X+58, GATE_Y-5, 392, UPPER+38, UPPER+104), (559, 578, 250, 292, 84.6, 84+23)]       # the gate of the mine, the timber over it, and a black hole high up in the rock
# ---- houses (see town_levels.py). ledge: height of the rock below a house on posts
HOUSES = [
    _house('hut', 78, 272, 303, 272, 334, (31,), ang=43, holes=[('dark', 15.5, 9)], posts=[(275, 332), (300, 332)], floor=True, plinth=False, ledge=56),
    _house('winch house', 44, 274, 320, 556, 606, (26, 50), ang=47, holes=[('small', 13, 33), ('small', 33, 33)], posts=[(277, 604), (297, 604), (317, 604)], floor=True, plinth=False, ledge=12),
    _house('winch tower', 44, 369, 400, 586, 638, (25, 48), ang=43, holes=[('lit', 23, 5.5), ('dark', 8, 5.5)], posts=[(372, 636), (397, 636)], floor=True, plinth=False, ledge=8),
    _house('small house', 40, 546, 573, 536, 576, (30,), ang=47, holes=[('tools', 8, 17)]),
    _house('tall house', 44, 609, 642, 544, 608, (26, 51), ang=45, holes=[('small', 16.5, 34)], posts=[(612, 606), (639, 606)], floor=True, plinth=False, ledge=14),
    _house('corner house', 0, 456, 500, 680, 726, (28,), ang=42, holes=[('small', 15, 12)]),
    _house('corner wing', 0, 501.5, 562, 640, 681, (28,), 'eaves', 41, [('dark', 14, 9), ('dark', 43, 9)], [(512, 666)]),
    _house('pump house', 78, 641, 703, 358, 400, (37,), 'eaves', 37, [('dark', 21, 13), ('tools', 45, 20)], [(664, 370)], posts=[(644, 398), (663, 398), (682, 398), (700, 398)], floor=True, plinth=False, ledge=44),
    _house('last house', 0, 484, 544, 850, 905, (40,), ang=46, holes=[('small', 30, 28), ('door', 18, 0)]),
    _house('last house wing', 0, 468, 544, 812, 862, (34,), 'eaves', 40, [('small', 8, 16)])]
GONE, REDO, ARCHES = [], [], [(344.5, 602, 574, 44, (321, 368.4), 22, 37)]
SWAPS = [f"spin {GEAR['turns']} 344.5 602 72 0 -1 0 -112 8.6", f"spin {GEAR['turns']} 418 582 64 0 -1 0 -45 17.8"]      # the fan over that gateway and the hoist's big wheel turn, see swaps() in town_levels.py
BOILERS = [(320, 212, HIGH), (592, 180, HIGH), (401, 829, LOW)]
RACKS = [(309, 385, SHELF_), (449, 175, HIGH), (362, 848, LOW)]              # boards with the miners' tools on two posts
YARDS = [(x-10, y-10, x+10, y+10, z) for x, y, z in BOILERS]+[(x-8, y-4, x+8, y+3, z) for x, y, z in RACKS]
FOOT = [(h['x0']-1, h['yb']-1, h['x1']+1, h['yf']+2, h['z']) for h in HOUSES]+YARDS
LOOSE = {tuple(q[:4]) for q in YARDS}
WALLS, STEPS = [], []
LAYERS, SOFTNESS, ORDER, GROUND_LEVELS = 10, [0, 1.4, 2.4, 2, 1.6, 1.5, 3, 1.8, 1.8, 2], (TOP, WEST, EAST, ROAD, LEDGE, CLIFF, TERRACE), (MIDDLE, UPPER, SHELF_, HIGH, 40)
def level_heights(xx, yy, one, like):                                       # the height each of the grounds would have everywhere
    flat = {STREET: LOW, TERRACE: UPPER, WEST: SHELF_, EAST: SHELF_, LEDGE: MIDDLE, TOP: HIGH, ROAD: RAIL, HOLE: 84}
    return [one(north)+0*xx if k == CLIFF else (6+(RAIL-6)*np.clip((xx-566)/84, 0, 1)).astype(np.float32) if k == RISE else np.full(like, flat[k], np.float32) for k in range(LAYERS)]
def broad(x, y, up): return False
SHOWN, STAIR_FEET, FREE = [(396, 449, 600, 452, SHELF_-15), (272, 757, 396, 760, RAIL-12), (456, 757, 990, 760, RAIL-12)], (LOW, MIDDLE, SHELF_), [(396, 420, 600, 456)]
GRATES, GRATINGS = [(26, r) for r in range(52, 60)], [(473, GATE_Y-8, 535, GATE_Y+21)]                       # the gratings of the street; the boards before the gate of the mine
ROADS = [(415, 838, 433, 1200), (409, 852, 440, 1200), (403, 884, 447, 1200)]                                              # the street of the town begins here: the warm gratings keep it free of snow
RUTS = []
PRINTS = [(424, 812, .05, -1, 9), (438, 722, -.02, -1, 8), (450, 800, .1, 1, 7), (462, 626, .3, -1, 3), (496, 482, .12, -1, 9), (488, 380, -.05, 1, 6), (348, 350, .12, 1, 7), (372, 428, .8, .35, 4), (596, 452, -.2, -1, 3), (344, 210, .9, -.35, 4), (540, 200, .3, -1, 9), (572, 110, .02, -1, 9), (600, 214, -1, .1, 6)]
SOLID_MORE = [(278, 204, 312, 216, HIGH), (600, 172, 650, 184, HIGH), (366, 818, 394, 830, 0), (704, 388, 1110, 398, SHELF_), (GATE_X-60, GATE_Y, GATE_X+60, GATE_Y+24, UPPER)]        # pipes, and the timber of the gate
CAST = [('terra_up', 26, 51, 0, 0), ('locke_up', 26, 47, 0, 0), ('terra_front', 27, 41, 0, 0), ('locke_front', 30, 39, 0, 0), ('terra_up', 30, 37, 0, 0), ('locke_front', 29, 34, 0, 0), ('terra_up', 29, 32, 0, 0), ('terra_front', 30, 29, 0, 0), ('locke_up', 31, 23, 0, 0), ('terra_front', 30, 27, 0, 1), ('locke_front', 22, 24, 0, 1), ('terra_up', 21, 18, 0, 1), ('locke_front', 24, 11, 0, 1), ('terra_front', 28, 12, 0, 1), ('locke_front', 33, 10, 0, 1), ('terra_front', 40, 12, 0, 1), ('locke_front', 36, 5, 0, 1), ('terra_front', 37, 27, 0, 1), ('locke_front', 36, 25, 0, 1)]
def puffs(pot, top): return [                                                # where the game's smoke belongs (see town_smoke.py)
    ((504, 613), pot('corner wing'), 'corner house'), ((664, 309), pot('pump house'), 'pump house'), ((440, 85), (440, 98, top(440, 98)+15+7.4), 'air shaft over the mine'),
    ((651, 185), (641, 178, HIGH+4), 'end of the pipe at the eastern boiler'), ((661, 172), (621, 178, HIGH+12), 'hand wheel of the eastern boiler'), ((713, 363), (713, 393, SHELF_+13+9), 'valve of the pipeline'), ((373, 684), (370, 690, top(355, 690)+10), 'pipe on the snow'),
    ((424, 846), None, 'glow of the fire, made by the light of the boiler in 3D'), ((598, 158), None, 'glow of the fire, made by the light of the boiler in 3D')]
SNOW_FINE = 160
STONES_MORE = [(x, y, z, r, f) for x, y, z, r, f in (
    (356, 150, HIGH+13, 9, 1), (350, 157, HIGH+7, 6.5, 0), (357, 143, HIGH+27, 10, 1), (364, 137, HIGH+40, 10.5, 1), (353, 136, HIGH+38, 10, 1), (572, 377, SHELF_+24, 8, 1), (564, 381, SHELF_+12, 7, 1), (566, 370, SHELF_+36, 9, 1),
    (551, 268, 84+12, 8, 1), (550, 262, 84+25, 9, 1), (586, 268, 84+13, 8, 1), (587, 261, 84+27, 9, 1), (560, 256, 84+36, 9.5, 0), (570, 258, 84+38, 10, 0), (579, 256, 84+35, 9.5, 0), (548, 277, 84+3, 5, 0), (589, 278, 84+4, 5.5, 0))]             # the rock beside the lanterns of the mine doors, and round the black hole
