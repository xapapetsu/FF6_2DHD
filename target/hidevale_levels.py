"""The valley before the hideout of the Returners (Map_20080, map 66): how high everything lies, and what stands where.  See kolts_face.py.
A meadow that runs up into the rock and ends at a hole in the wall.  Nobody is meant to find it: no lantern hangs outside, creepers have grown over the timber, and only who stands before it sees that a fire burns somewhere inside."""
from kolts_face import *
CAVES = [('hideout', 208, 114, 30., 15.5, 38, 2)]
PINS = {(12, 7): 30., (12, 16): 3.}
def drop(y, a, b): return 2.9, 1
FAR = [(36, 104, 122), (76, 44, 190), (16, -16, 300), (-284, 144, 260), (-124, 104, 240), (40, 150, 96), (70, 160, 92), (110, 110, 104), (124, 92, 112), (56, 196, 78), (40, 250, 54), (84, 236, 52), (112, 262, 26), (70, 330, 24), (-84, 344, 84), (-284, 500, 60), (104, 420, 0),
       (150, 84, 104), (134, 130, 64), (286, 74, 116), (306, 96, 104), (326, 150, 62), (316, 80, 126), (340, 186, 54), (366, 210, 46), (392, 96, 112), (430, 130, 108), (420, 70, 120), (400, 206, 76), (452, 200, 96), (440, 260, 52), (470, 330, 34), (540, 420, 30), (860, 244, 170), (860, 500, 60),
       (208, 34, 190), (208, -56, 296), (368, -36, 296), (68, -96, 336), (-292, -236, 400), (860, -236, 400), (568, -16, 290), (668, 44, 230)]
def more(): return {(c, r): (-2.75-(r-18)*1.1, -2.75-(r-17)*1.1, -.07, -.07) for r in range(18, 34) for c in range(8, 26+min(r-18, 4))}                     # the meadow goes on to the south, out of the picture
TRAILS = [([(208, 108), (212, 138), (206, 176), (236, 214), (262, 250), (268, 330), (276, 520)], 7)]                                              # a narrow one: few know the way
POSIES = [(168, 236, .9, 9), (318, 226, .8, 8), (344, 250, .9, 7), (160, 214, .8, 6), (262, 148, .9, 6), (222, 262, .9, 7)]
globals().update(place('hide_vale', 'Map_20080', (-300, -300, 860, 520), [(12, 9)], drop, PINS, CAVES, [[(-2000, -2000), (3000, -2000), (3000, 3000), (-2000, 3000)]], FAR, more=more, trails=TRAILS, boulders=[(169, 167, 8.8), (250.5, 183, 8.8), (233, 135.5, 5.4)], posies=POSIES, grow=(-100, -40, 620, 420),
    cast=[('terra_up', 12, 8), ('locke_up', 15, 10), ('terra_front', 11, 13), ('locke_front', 19, 15)]))
CLEARED += [(132, 268, 420, 520)]                                            # the way out is open
VEILS = [0]                                                                   # which cave has creepers hanging down before it
def puffs(pot, top): return [((168, 176), None, 'the boulder the game draws here: ours is of stone'), ((248, 192), None, 'and the other one')]
