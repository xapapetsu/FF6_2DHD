"""The first Narshe mine (Map_30011_1): how high everything lies.  Used by mine_prep.py, mine_scene.py and mine_heights.py through mine_place.py.
Tiles are numbered as in the original map file; the part that is used starts at column 30.  x and y in units are counted from the left and top edge of that part, 16 to a tile.  Heights are real (15 units are one metre)."""
import numpy as np
import math
COL, COLS, ROWS = 30, 57, 66                                                # first column, size of the part the game shows
X = lambda c: (c-COL)*16.; Y = lambda r: r*16.
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
ENTRY, SAVE, HALL, NICHE, WEST, ROOM, CLIMB, TOP = range(8)                 # the eight grounds: way in, cave with the save point, landing between the bridges, both chests, room with the long wall, path up, the big cave on top
NAMES = ('entry', 'save', 'hall', 'niche', 'west', 'room', 'climb', 'top')
Z_SAVE, Z_HALL, Z_NICHE, Z_ROOM, Z_CLIMB, Z_TOP, Z_EXIT = 36, 44, 70, 54, 80, 92, 72
def ground(k, x, y):                                                        # height of a ground at any place, also a little beyond its edge
    if k == ENTRY: return 10*ease((X(71.5)-x)/(6*16))*ease((Y(56.5)-y)/40)
    if k == CLIMB: return ramp(y, Y(14), Z_TOP, Y(19), Z_CLIMB)
    if k == TOP: return ramp(y, Y(16), Z_TOP, Y(25), Z_EXIT) if x < X(47) else Z_TOP
    return {SAVE: Z_SAVE, HALL: Z_HALL, NICHE: Z_NICHE, WEST: Z_HALL, ROOM: Z_ROOM}[k]
# stairs: column, upper and lower end, height at both
STAIRS = [(63, Y(46), Y(48.5), Z_SAVE, 10), (67, Y(35), Y(37.5), Z_NICHE, Z_HALL), (59, Y(21), Y(23.5), Z_CLIMB, Z_ROOM)]
# wooden bridges: x0, y0, x1, y1, which way they run, height at the start (left or top) and at the end
BRIDGES = [(X(62), Y(37), X(63), Y(42), 'y', Z_HALL, Z_SAVE), (X(55), Y(33), X(60), Y(34), 'x', Z_HALL, Z_HALL), (X(56), Y(29), X(57), Y(33), 'y', Z_ROOM, Z_HALL)]
CHESTS = [(65, 30), (52, 35)]                                               # nobody can step on these
EXITS = [(49, 14, Z_TOP), (37, 27, Z_EXIT)]                                 # steps that lead down and out of the map, to the south: column, row where they begin, height
def region(c, r):
    if r >= 48: return ENTRY
    if 42 <= r <= 45: return SAVE
    if c >= 65 and 30 <= r <= 34: return NICHE
    if 30 <= r <= 38: return HALL if c >= 60 else WEST
    if 23 <= r <= 29 and c >= 47: return ROOM
    return CLIMB if c >= 55 and r >= 14 else TOP
def lane(c, r):                                                             # what a person on this tile stands on: kind, and the height at any y of the tile
    for i, (s, a, b, zt, zb) in enumerate(STAIRS):
        if c == s and a <= Y(r) < b: return 'stairs', lambda y: ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))       # on the treads, not in them
    for x0, y0, x1, y1, way, za, zb in BRIDGES:
        if x0 <= X(c) < x1 and y0 <= Y(r) < y1: return 'bridge', lambda y: za if way == 'x' else ramp(y, y0, za, y1, zb)
    k = region(c, r); return k, lambda y: ground(k, X(c)+8, y)
# the deep: everything in here that is no ground falls away into the dark
DEEP = [[(51.2, 28.6), (54.4, 27.9), (57.6, 28.0), (59.6, 26.2), (63.4, 26.0), (63.0, 30.2), (61.0, 31.4), (60.6, 36.4), (62.2, 36.9), (64.3, 38.2), (67.0, 39.2), (70.6, 38.4), (73.6, 41.4), (69.4, 42.8), (60.6, 42.2), (60.6, 45.6), (61.6, 46.6), (61.2, 50.6), (63.6, 53.0), (63.8, 58.0), (58.0, 63.0), (44.0, 63.0), (41.0, 54.0), (42.0, 41.0), (46.6, 38.4), (50.0, 37.2), (51.6, 34.0), (51.0, 31.6)]]
BOTTOM = -118
# the way in from the town: middle of the opening, height, and how far it is turned (it looks to the left and towards us)
MOUTH = (802., 957., 0.); DOOR_W, DOOR_H, DOOR_DEEP, DOOR_TURN = 26, 35, 66, math.radians(-35)
def door_xy(u, v): return MOUTH[0]+u*math.cos(DOOR_TURN)+v*math.sin(DOOR_TURN), MOUTH[1]-u*math.sin(DOOR_TURN)+v*math.cos(DOOR_TURN)      # u to the right along the opening, v forward out of it
def door_uv(x, y): return (x-MOUTH[0])*math.cos(DOOR_TURN)-(y-MOUTH[1])*math.sin(DOOR_TURN), (x-MOUTH[0])*math.sin(DOOR_TURN)+(y-MOUTH[1])*math.cos(DOOR_TURN)
# timber sets that hold the roof up where the way is narrow: middle x, y, clear width, clear height
SETS = [(X(71.5), Y(54.4), 27, 35), (X(58.5), Y(17.9), 27, 35), (X(37.5), Y(21.2), 27, 35)]
# the rails of the tubs, from the door to the place where they are loaded
RAILS = [(827.8, 920), (814, 940), (802, 957), (787, 970), (768, 973), (750, 964), (738, 948), (728, 924), (712, 902), (686, 893), (668, 878), (663, 858), (661, 838), (653, 820), (640, 809.5), (624, 806), (603, 805.5)]
CART = (621.5, 805.8)
# more floor than the original shows, for things that stand beside the way: x0, y0, x1, y1, which ground
NOOK = [(590, 794, 650, 815, ENTRY), (578, 762, 602, 786, ENTRY), (674, 858, 714, 882, ENTRY), (606, 684, 630, 708, SAVE), (504, 507, 528, 526, HALL), (352, 396, 426, 416, ROOM), (298, 128, 348, 146, TOP)]
HOLE = (430., 138., 27., 19.)                       # where the floor breaks open in the story: middle and size
def in_hole(x, y, grow=0.): a = np.arctan2((y-HOLE[1])/HOLE[3], (x-HOLE[0])/HOLE[2]); return np.hypot((x-HOLE[0])/(HOLE[2]+grow), (y-HOLE[1])/(HOLE[3]+grow)) < 1+.12*np.sin(3*a+1)+.08*np.sin(7*a)
# what the builder asks every mine
MAP, GROUNDS = 'Map_30011_1', 8
HINTS = [(X(65), Y(30), X(66), Y(31), NICHE), (X(52), Y(35), X(53), Y(36), WEST)]     # places without anybody that belong to a ground all the same
SHUT, HIDDEN, LIGHTER = set(CHESTS), set(), []       # tiles nobody steps on, tiles where rock may hide people for a moment, rock that stays lighter further up: x0, y0, x1, y1, height from which it is counted
def mend(zs, xx, yy): zs[TOP] = np.where(np.abs(xx-X(47)) < 40, np.where(yy < Y(16), Z_TOP, zs[TOP]), zs[TOP])
OPEN, SEEN, SKIRT = [], [], 0                         # more places where boards lie and there is no ground: x0, y0, x1, y1; places beside the way that no rock may cover; how far the ground goes on under the rock
def part_lines(): return ['chest %d %d %d %d' % (X(c)+8, Y(r)+8, 2*i+1, 2*i+2) for i, (c, r) in enumerate(CHESTS)]+['floor %d %d 5 6' % (X(57), Y(8)+8)]
