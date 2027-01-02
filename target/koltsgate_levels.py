"""The way out at the foot of Mount Kolts (Map_30370, map 344): how high everything lies, and what stands where.  See kolts_face.py.
Two walls of rock step back from a meadow that runs out to the south.  In the north the cave comes out that leads through from the other side."""
from kolts_face import *
CAVES = [('way out', 240, 768, 24., 19., 42, 0)]
PINS = {(14, 48): 24., (12, 56): 2.4}
def drop(y, a, b): return 2.6, 1
FAR = [(60, 760, 118), (100, 700, 190), (40, 640, 300), (-260, 800, 260), (-100, 760, 240), (120, 900, 72), (96, 960, 44), (90, 1040, 20), (-60, 1000, 90), (-260, 1160, 60), (130, 1160, -8),
       (110, 780, 78), (90, 820, 70), (140, 750, 84), (350, 728, 112), (366, 742, 110), (372, 790, 74), (420, 800, 96), (460, 770, 104), (500, 740, 106), (440, 800, 98), (490, 810, 98), (480, 860, 76), (520, 920, 56), (512, 980, 26), (540, 1060, 4), (860, 900, 150), (860, 1160, 60),
       (240, 690, 190), (240, 600, 290), (400, 620, 290), (100, 560, 330), (-260, 420, 400), (860, 420, 400), (600, 640, 270), (700, 760, 190)]
def more(): return {(c, r): (-(r-57)*1.1, -(r-56)*1.1, -.07, -.07) for r in range(57, 74) for c in range(11, 27+min(r-57, 4))}                   # the meadow goes on to the south, out of the picture
TRAILS = [([(240, 760), (244, 792), (256, 836), (272, 880), (272, 940), (284, 1010), (280, 1190)], 11)]
POSIES = [(200, 870, .9, 9), (330, 872, .8, 8), (376, 898, .9, 7), (190, 900, .8, 6), (304, 800, .9, 6), (236, 930, .9, 7)]
globals().update(place('kolts_gate', 'Map_30370', (-260, 380, 860, 1180), [(14, 50)], drop, PINS, CAVES, [[(-2000, -2000), (3000, -2000), (3000, 3000), (-2000, 3000)]], FAR, more=more, trails=TRAILS, boulders=[(202, 823, 7.6), (282, 839, 7.2)], posies=POSIES, grow=(-60, 620, 640, 1080),
    cast=[('terra_front', 14, 49), ('locke_front', 16, 52), ('terra_up', 19, 55)]))
CLEARED += [(168, 908, 430, 1180)]                                            # the way out is open
FROM = (0, 41)      # the first tile of the sheet that the game shows
def puffs(pot, top): return [((216, 832), None, 'the boulder the game draws here: ours is of stone'), ((296, 848), None, 'and the other one')]
