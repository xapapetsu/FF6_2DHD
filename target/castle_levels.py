"""Figaro Castle: which sections it is made of, where they stand and how they move.  Everything else about the castle reads its places and heights from here.

Places are in the units of the game's map 21 (1 unit = 1 original pixel, a tile is 16): x to the right, y = row * 16 downwards on the map, z up from the sand.
Map 587, where the castle dives, shows the same castle SHIFT units further down.

The castle is built in sections that never share a triangle, because in the dive they move on their own.  Each has a number, the "part" of its triangles:
    1 core      the gatehouse, the courtyard, both halls, the stairs, the upper terrace and the keep: one rigid block
    2, 3 wings  the two towers at the sides.  They stand on treads and drive up to the core.  The covered bridge belongs to its wing and slides into the core like a drawer
    4 posts     the eight small towers around the castle
    5, 6, 7     the left and the right leaves of the gates, and the small doors.  In the dive they ride along with their section
    0 sand      stays, but gives way: it slides down around whatever sinks, see DESERT in world.hlsl
There is a fan in every round tower.  They turn all the time and ride along with their section.
"""
import numpy as np
SHIFT = 96                                              # map 587 is six rows taller at the top
CORE, WING_W, WING_E, POSTS_, LEFT, RIGHT, SMALL = range(1, 8)
MIDDLE = 456; MIRROR = lambda x: 2*MIDDLE-x             # west and east are the same, mirrored

# heights of the floors
SAND, YARD, TERRACE = 0, 72, 112                        # the desert, the courtyard, the terrace in front of the keep
GATE_SILL, SIDE_SILL, WING_SILL = 20, 14, 20            # the thresholds that are reached from the sand by steps
PASSAGE = 58                                            # the way from the courtyard down into the gatehouse
WING_ROOF, WING_FRONT, GATE_ROOF, HALL_ROOF, KEEP_ROOF = 136, 110, 96, 140, 208
GALLERY = (84, 118)                                     # underside and deck of the covered bridges
DEEP = 60                                               # how far the walls go on below the sand, so that nothing shows from below while it sinks

# boxes: section, name, x0, y0, x1, y1, z of the top.  y0 = the far side, y1 = the side that faces us
BLOCKS = [
    ('core', 'terrace', 320, 224, 592, 344, TERRACE), ('core', 'yard', 320, 344, 592, 470, YARD), ('core', 'front west', 320, 470, 392, 526, YARD), ('core', 'front east', 520, 470, 592, 526, YARD),
    ('core', 'keep', 400, 56, 512, 238, KEEP_ROOF), ('core', 'keep shoulders', 384, 168, 528, 240, TERRACE),
    ('core', 'hall west', 320, 340, 432, 410, HALL_ROOF), ('core', 'hall east', 480, 340, 592, 410, HALL_ROOF),
    ('core', 'gatehouse', 400, 530, 512, 638, GATE_ROOF), ('core', 'gate way', 392, 470, 520, 530, YARD),
    ('wing', 'tower', 144, 280, 256, 356, WING_ROOF), ('wing', 'tower front', 144, 356, 256, 446, WING_FRONT)]

# round towers: section, x, y of the middle, radius, top, with a fan
ROUND = [('core', MIDDLE+s*x, y, r, z, fan) for s in (-1, 1) for x, y, r, z, fan in (
    (40, 648, 18, GATE_ROOF+32, 1), (40, 542, 17, GATE_ROOF+24, 1), (104, 534, 18, YARD+32, 1), (120, 412, 17, HALL_ROOF+25, 0), (40, 412, 17, HALL_ROOF+25, 0), (104, 236, 17, TERRACE+46, 1), (40, 246, 18, KEEP_ROOF+20, 1), (40, 70, 18, KEEP_ROOF+34, 1))]
ROUND += [('wing', x, y, 18, z, 1) for x in (160, 240) for y, z in ((292, WING_ROOF+36), (458, WING_FRONT+34))]

# steps: section, x0, x1, y at the top, y at the foot, height at the top, height at the foot
STAIRS = [('core', 432, 480, 336, 392, TERRACE, YARD), ('core', 432, 480, 638, 688, GATE_SILL, SAND), ('core', 368, 384, 526, 556, SIDE_SILL, SAND), ('core', 528, 544, 526, 556, SIDE_SILL, SAND), ('core', 434, 478, 492, 524, YARD, PASSAGE), ('wing', 192, 208, 446, 484, WING_SILL, SAND)]

# doors: section, name, x, y of the wall they stand in, height of the threshold, width, height, which way they face (1 = towards us)
DOORS = [('core', 'gate', 456, 638, GATE_SILL, 32, 34, 1), ('core', 'gate yard', 456, 530, PASSAGE, 30, 32, -1), ('core', 'hall west', 376, 410, YARD, 32, 32, 1), ('core', 'hall east', 536, 410, YARD, 32, 32, 1), ('core', 'keep', 456, 238, TERRACE, 32, 32, 1),
         ('core', 'side west', 376, 526, SIDE_SILL, 16, 30, 1), ('core', 'side east', 536, 526, SIDE_SILL, 16, 30, 1), ('wing', 'wing', 200, 446, WING_SILL, 16, 30, 1)]
HATCHES = [('wing', 200, 328, WING_ROOF), ('core', 456, 136, KEEP_ROOF)]

BRIDGE = (250, 348, 322, 392)                           # the gallery of the west wing: x0, y0, x1, y1.  All of the wing is mirrored at MIDDLE for the east
NORTH = 185                                             # the flat original draws the desert behind the castle right beside its high roofs.  Really that sand lies far behind the walls, and so do all who walk there
def north(x, y):                                        # how far: nothing in front of the castle, all of it behind, and in between it grows evenly
    if y > 336 and (144 <= x <= 256 or 656 <= x <= 768): return 0.
    return NORTH*sum(min(max((500-y)/276+u/40, 0), 1) for u in range(-4, 5))/9
POSTS = [(x, y-north(x, y)) for x, y in ((240, 186), (80, 346), (128, 554), (288, 666), (688, 186), (848, 346), (800, 554), (624, 666))]; POST_TOP = 44      # the small towers around the castle

# the dive, in the order of the game's own scene (sc_e_0036_1).  The sections do not run on a clock of their own: they follow the pieces the game moves
DOCK = 64                                               # how far a wing drives until it touches the core: exactly as long as its gallery
SINK = KEEP_ROOF+34+20                                  # how far down everything has to go until nothing is left
LEAPS = [(577, 328, 264, TERRACE, 296, 248, 0), (578, 632, 376, GALLERY[1], 632, 440, 44), (579, 600, 376, GALLERY[1], 600, 456, 60)]      # who jumps in the scene of the attack: the number the game gives them, x y and height of the start, x y of the landing, how far around the start they already stand up there
OUTLINE = [(208, 274, 704, 478), (384, 52, 528, 300), (318, 470, 594, 540), (396, 530, 516, 672)]      # the docked castle seen from above, for the sand that gives way and for the dust

# Kefka's fires: the tile where the game has each of them on map 21, where it burns in 3D, and half its width
FIRES = [(27, 32, 440, 566, GATE_ROOF, 5.5), (23, 28, 376, 512, YARD, 10), (20, 23, 336, 412, HALL_ROOF+22, 11), (20, 20, 328, 374, HALL_ROOF, 5.5), (24, 18, 392, 366, HALL_ROOF, 5.5), (26, 22.5, 420, 431, 108, 5), (32, 26, 522, 424, YARD, 8), (30, 23, 496, 431, 106, 8), (35.25, 23.38, 574, 431, 104, 5),
         (30.5, 15, 497, 267, TERRACE, 6), (29.25, 37.75, 477, 642, 20, 9), (33, 32, 545, 533, 12, 5.5), (20, 18.5, 330, 350, HALL_ROOF, 10), (20, 21.5, 330, 396, HALL_ROOF, 5.5), (27, 41, 441, 668, 6, 10), (23, 31, 368, 533, 12, 5.5)]
LOOK = (456, 500, 50, 25, 600)                          # where the camera looks at when it goes down (x, y, z), how steeply, and how much fits into the picture

# ---- the desert: how high the sand lies.  Flat where people walk close to the walls, dunes further out
def _value(x, y, seed):
    xi, yi = np.floor(x), np.floor(y); f, g = x-xi, y-yi; u, v = f*f*f*(f*(f*6-15)+10), g*g*g*(g*(g*6-15)+10); h = lambda a, b: (np.sin(a*127.1+b*311.7+seed*74.7)*43758.5453) % 1
    return (h(xi, yi)*(1-u)+h(xi+1, yi)*u)*(1-v)+(h(xi, yi+1)*(1-u)+h(xi+1, yi+1)*u)*v
def _smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
FEET = [(s, x0, y0, x1, y1) for s, n, x0, y0, x1, y1, z in BLOCKS]
def _walls(x, y):                                       # how far a place lies from the nearest wall or tower, and nearly nothing where a way out begins
    d = np.full(np.shape(x), 1e9)
    for s, x0, y0, x1, y1 in FEET+[('wing', 912-x1, y0, 912-x0, y1) for s, x0, y0, x1, y1 in FEET if s == 'wing']: d = np.minimum(d, np.hypot(np.maximum(np.maximum(x0-x, x-x1), 0), np.maximum(np.maximum(y0-y, y-y1), 0)))
    for s, cx, cy, r, z, f in ROUND:
        for c in ((cx,) if s == 'core' else (cx, 912-cx)): d = np.minimum(d, np.maximum(np.hypot(x-c, y-cy)-r, 0))
    return d
PITS = [(330, 60, 13), (258, 512, 9), (560, 700, 10), (520, 735, 15), (60, 470, 12), (756, 120, 14), (884, 470, 11), (180, 640, 13), (700, 560, 9), (420, 760, 9), (30, 200, 14), (640, 250, 8)]      # shallow hollows, as in the original
def ground(x, y, castle=True): return sand(x, y, castle)[0]
def sand(x, y, castle=True):                            # how high it lies, how much of that the wind has heaped against a wall, and against which one: a quarter = the west wing, a half = the east wing, 0 = all the others
    x, y = np.asarray(x, float), np.asarray(y, float); out = np.hypot(np.maximum(np.maximum(-60-x, x-970), 0), np.maximum(np.maximum(-40-y, y-730), 0)); far = _smooth(out/420); heap = np.zeros(out.shape)
    a, b = x*.8+y*.6, -x*.6+y*.8                        # the wind comes from the south-west
    z = 2.6*(_value(a*.010+3, b*.022, 5)-.5)*2+1.1*(_value(a*.03, b*.06+9, 6)-.5)*2
    ridge = 1-np.abs(2*_value(a*.0042+.3*_value(a*.004, b*.01, 9), b*.0019+4, 8)-1); z = z+far*(74*ridge**1.7+22*(_value(a*.011, b*.005, 10)-.5)-6)
    for px, py, r in PITS: q = np.hypot(x-px, (y-py)*1.25)/r; z = z-2.4*np.exp(-q*q*1.6)+1.1*np.exp(-((q-1.25)/.32)**2)
    if castle:
        d = _walls(x, y); lee = .55+.45*_smooth((_value(x*.021, y*.021, 14)-.25)*1.6); heap = 7.5*lee*np.exp(-d/9.)*(1-np.exp(-(d+1.5)/1.5)*.0)
        for s, x0, x1, y0, y1, z0, z1 in STAIRS:        # the wind has swept the steps, and everybody who uses them
            if z1: continue
            for c0, c1 in (((x0, x1),) if s == 'core' else ((x0, x1), (912-x1, 912-x0))): heap = heap*_smooth((np.hypot(np.maximum(np.maximum(c0-4-x, x-c1-4), 0), np.maximum(np.maximum(y0-y, y-y1-26), 0))-1)/13)
        for px, py in POSTS: q = np.maximum(np.hypot(x-px, y-py)-17, 0); heap = np.maximum(heap, 6*np.exp(-q/8))
        z = z*_smooth(d/40)+heap
    e = np.abs(x-456); wing = (e > 180) & (e < 372) & (y > 250) & (y < 500) & (heap > .02); return z, heap, np.where(wing, np.where(x < 456, .25, .5), 0.)

def floor_at(x, y, upper=False, sand_=None):            # how high somebody stands at one place of map 21.  sand_: how high the sand lies there, if that is known already
    if sand_ is None: sand_ = float(ground(x, y))
    if upper:                                           # the roofs, which the game calls its upper level
        if 384 <= x <= 528 and y < 200: return KEEP_ROOF
        if (144 <= x <= 256 or 656 <= x <= 768) and 270 <= y < 372: return WING_ROOF
    for s, x0, x1, y0, y1, z0, z1 in STAIRS:
        for c0, c1 in (((x0, x1),) if s == 'core' else ((x0, x1), (912-x1, 912-x0))):
            if c0 <= x <= c1 and y0 <= y <= y1:
                v = z0+(z1-z0)*(y-y0)/(y1-y0); return v if z1 else max(v, sand_)
    if 432 <= x <= 480 and 524 < y <= 546: return PASSAGE
    if 432 <= x <= 480 and 606 <= y < 638: return GATE_SILL
    if (368 <= x <= 384 or 528 <= x <= 544) and 496 <= y < 526: return SIDE_SILL
    if (192 <= x <= 208 or 704 <= x <= 720) and 416 <= y < 446: return WING_SILL
    if 320 <= x <= 592 and 208 <= y < 344 and (y >= 224 or 400 <= x <= 512): return TERRACE
    if 320 <= x <= 592 and 344 <= y < 526: return YARD
    return sand_
