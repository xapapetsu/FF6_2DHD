"""The inside of Arvis's house in Narshe (Map_20011_14, map 17): where people walk and how high everything lies.  Used by arvis_scene.py and room_heights.py.
The flat game draws three rooms one above the other.  Here the bedroom at the back lies 1.6 m higher, so the wall of the big room gets the height of a real chimney without hiding anybody behind it; the way through the door becomes a flight of steps.
Tiles are numbered as in the original map file, x and y are map units (16 to a tile), heights are units above the floor of the big room (15 units are one metre)."""
MAP, COLS, ROWS = 'Map_20011_14', 26, 26
Z_BED = 24.; STAIR = (288, 304, 208., 236.)                                 # the steps behind the door: x0, x1, upper end, lower end
BED = (207., 139.8, 225.4, 175.6)                                           # x0, y0, x1, y1
LIES = {(13, 9), (13, 10)}                                                  # tiles that are on the bed
ASLEEP = ('bed', 13, 10, 5, 6, 164.8, Z_BED+6.6, 18.)                          # whoever rests here lies down under the blanket: tile, part of the empty bed, part of the bed with somebody in it, where the feet lie (y, height), how steeply the back leans
DOORS = [('door', 18, 14, 1, 2), ('door', 19, 7, 3, 4)]                     # what, tile of the game's moving door, part that is shown while it is shut, part once it is open
SMOKE = [((232, 274), None, "the game's own fire: ours burns inside the fireplace")]      # the game's drawings of fire and smoke: place on the original map, place here or None
# every tile the game lets somebody stand on, row by row
_ROWS = {9: [12, 14, 15, 18, 19, 20], 10: range(12, 21), 11: [7, 8, *range(12, 21)], 12: [*range(5, 10), *range(12, 20)], 13: [*range(5, 11), 18], 14: [*range(5, 11), 18], 15: [*range(5, 11), 18], 16: [7, 10, 18], 17: range(10, 20), 18: range(10, 20), 19: range(10, 20), 20: range(10, 20), 21: range(12, 18), 6: [19], 7: [19], 8: [19]}
SET = {(c, r) for r, q in _ROWS.items() for c in q}-{(7, 11)}               # the clock stands on 7, 11
NARROW = {(18, 13), (18, 14), (18, 15), (18, 16), (19, 6), (19, 7), (19, 8), (7, 16), (12, 9), (12, 10), (14, 9), (14, 10)}      # through doors and beside the bed people keep to the middle
TOGETHER = [{'newels', 'steps'}, {'newels', 'sills'}, {'walls', 'timber'}, {'walls', 'sills'}, {'walls', 'doors'}, {'walls', 'fireplace'}, {'walls', 'windows'}, {'sills', 'steps'}, {'walls', 'steps'}, {'sills', 'doors'}, {'fireplace', 'fire'}, {'walls', 'lights'}, {'walls', 'outside'}, {'doors', 'outside'}]      # these belong together
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def upper(c, r): return c >= 12 and r <= 12
def lane(c, r):
    if (c, r) in LIES: return 'bed', lambda y: Z_BED+9.2
    if upper(c, r): return 'floor', lambda y: Z_BED
    if c == 18 and r in (13, 14, 15): return 'steps', lambda y: ramp(y, STAIR[2], Z_BED, STAIR[3], 0)+1.7*max(0, min(1, (y-STAIR[2])/3, (STAIR[3]+3-y)/3))      # on the treads, not in them
    return 'floor', lambda y: 0.
def floor(x, y): return Z_BED if x > 184 and y < 210 else 0.
