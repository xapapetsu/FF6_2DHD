"""The cabin in the woods (Map_20060, map 36): where everything stands.  Used by lodge_prep.py, lodge_scene.py, port_write.py and lodge_check.py, like port_levels.py for South Figaro.
x and y are pixels of the original map (16 to a tile, y grows to the south), heights are real (15 units are one metre).  The clearing is level, and the woods around it rise a little.
The flat original draws a house of five tiles and a turnip as wide as its door.  Here people still walk exactly where the game lets them, but the house has its real depth, and what grows in the bed has its real size."""
import numpy as np
MAP, COLS, ROWS, SECTIONS = 'Map_20060', 28, 16, ('house', 'yard', 'green')
WATER, CANAL_BED, SEA_BED, WALL = -99., -60., -60., 0.                                                 # no water anywhere: the renderer takes -99 for "a place in the woods", with roofs of clay (see WOODS in world.hlsl)
AREA, NEAR = (-330, -330, 790, 640), (-320, -320, 780, 632)
TOP, LANDING, HIGH_GREENS, MOUTHS, BOATS, PUMPS, PUMP_FOOT = [], [], [], [], [], [], 5.
def wet(c, r): return False
salt = wet
def stand(c, y, upper): return 0., 0.
START = [(13, 14), (13, 2)]                                                                           # everything one can reach from here is walked on

# ---- the house: its walls.  The game keeps the tiles 11 to 15 by 8 to 10 free for it; what stands in front of the wall (firewood, a bench) fills the rest
X0, X1, YB, YF, EAVES, RISE = 179., 253., 129., 160., 32., 43.
MID = (X0+X1)/2; CHIMNEY = (238., 141., 82.)                                                          # its middle, and how high its pot ends: smoke rises from there
DOORS, GAME_DOORS = [('cabin', MID, YF, 0)], [(13, 9)]
PORCH = (MID, 173.5, 17.)                                                                              # a round floor of field stones before the door
WELL = (166.2, 161., 9.5)                                                                             # middle and radius
BED = (281., 152., 24., 25.)                                                                          # the earth of the vegetable bed: middle, half its width, half its depth
CROPS = (267., 293., 144., 160.)                                                                    # its rows: from west to east, and the two lines that the game lets nobody cross.  One walks between them
POST = (121., 166.)                                                                                   # where somebody trains: three posts wrapped with rope
TRAILS = [([(213, 680), (220, 560), (212, 430), (218, 330), (215, 262), (219, 216), (216, 186)], 9.5), ([(214, 190), (190, 186), (160, 184), (146, 168), (149, 140), (160, 112), (184, 92), (208, 70), (217, 44), (215, 8), (224, -50), (252, -104), (300, -130), (360, -190), (380, -330)], 7.), ([(214, 196), (244, 190), (262, 180), (268, 170)], 4.5), ([(146, 168), (136, 168), (126, 173)], 4.5)]      # where the grass is worn away, and how wide
WORN = [(122, 173, 13, 7), (165, 176, 13, 7), (241, 174, 11, 5)]                                      # and places where somebody often stands: middle, half width, half depth
BARE = [(222, 300, 112, 78), (216, 420, 26, 90), (119, 166, 22, 24), (100, 186, 20, 16), (222, -20, 23, 56), (262, -104, 50, 32)]                # no tree here: middle, half width, half depth
LOW = [(160, -20, 56, 90, 58), (200, -100, 70, 60, 64), (150, 262, 60, 60, 70)]                              # younger trees, so that the sun gets to the ways out: middle, half width, half depth, height
SMOKE = [(168, 176, '-', "the game's own drawing of the well: ours stands there")]
MORE_PARTS = ['# the bucket hangs in the well frame and swings a little: sway part, x y z, axis x y z, degrees, seconds, reach', f'sway 5 {WELL[0]:g} {WELL[1]:g} 27 0 1 0 3.2 3.4 14']
