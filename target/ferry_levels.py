"""The pier of South Figaro with the ship that takes people across the sea (Map_20071_27, map 65): how high everything lies.  Used by ferry_scene.py, port_boats.py and port_write.py, like port_levels.py for the town.
x and y are pixels of the original map (16 to a tile, y grows to the south), heights are real (15 units are one metre)."""
import numpy as np
MAP, COLS, ROWS, SECTIONS, LAND = 'Map_20071_27', 28, 16, ('ferry',), False
WATER, CANAL_BED, SEA_BED, WALL, TERRACE = -24., -60., -60., 24., 0.
PIER, FURTHER = 24., 24.                                                                          # how high the pier lies above the landing, and how much further south people stand up there than the game says
AREA = (-300, -330, 1330, 1420); TOP, LANDING, GAPS, TUNNELS, HOUSES, HIGH_GREENS, DOORS, GAME_DOORS, PUMPS, PUMP_FOOT = [], [], {}, [], {}, [], [], [], [], 5.
MOUTHS, THIN = [], ('mast', 'rigging', 'boom', 'bowsprit', 'ropes', 'lantern', 'gangplank')
def stand(c, y, upper):                                                                            # column of the map, way down the map -> how high, and how far to the south of it
    if c == 15 and y > 48: t = float(np.clip((112-y)/64, 0, 1)); return PIER*t, FURTHER*t          # down the steps
    return (PIER, FURTHER) if y < 80 and c < 16 else (0., 0.)
def land(c, r): return r <= -14 or (13 <= c <= 15 and r <= 5) or (13 <= c <= 20 and 4 <= r <= 7)
def wet(c, r): return not land(c, r)
salt = wet
BOATS = [('row', 166., 20., 1.66, 66., 25., 11., 4.6, (211, -14)), ('sail', 330., -36., 2.95, 98., 34., 14., 6.5, (253, -30)), ('canvas', 452., 44., .24, 62., 24., 10.5, 4.4)]
# ---- the ship lies along the landing, its bow in the west
MIDDLE, HALF, BOW, FULL, AFT, STERN = 181., 50., 78., 250., 480., 640.                              # way down the map of its keel, half its width, and where it begins, is as wide as it gets, grows narrow again and ends
FORE, POOP, FORE_Z, POOP_Z, GATE = 182., 452., 14., 30., (287., 321.)                               # the deck in front ends, the one aft begins; their heights; the gap in the rail for the gangplank
def half(x): b, s = np.clip((FULL-np.asarray(x, float))/(FULL-BOW), 0, 1), np.clip((np.asarray(x, float)-AFT)/(STERN-AFT), 0, 1); return HALF*(1-b**2.7)**.78*(1-.30*s*s)
