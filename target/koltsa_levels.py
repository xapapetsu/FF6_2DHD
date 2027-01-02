"""The first cave of Mount Kolts (Map_30041_1, map 335), see kolts_ground.py.  One comes in from the foot of the mountain in the front on the right, climbs to the upper floor, goes down wooden steps on the left and out into the daylight, one ledge higher up."""
from kolts_ground import *
UP, LEFT = 36., 6.
EXIT = 18.                                                                    # the way out lies higher than the left part: there is a ledge between them that the game lets nobody cross
def right(c, r): return UP-(UP-EXIT)*ease((r-10.8)/5.4)                       # the whole right side is a slope
def left(c, r): return LEFT*(1-ease((r-15.5)/2.))
globals().update(room('Map_30041_1', 5, 5, 18, 16, [right, left], where=[(1, 6, 13, 16, 21)], stairs=[(12, 10.95, 13.75, UP, LEFT)], days={'first ledge': (7.5, 15., 27, 41, 42)}, outs={'foot': (19, 18.94, EXIT, .60, 0.)}, ledges=[(16.1, 13.5, 16.1, 18.4, 7., 17.)], hidden=[(7, 14), (19, 19)], shut=[(14, 18), (15, 18)],
    nook=[(11.2, 7.3, 15.8, 8.2, 0), (13.3, 10.8, 14.5, 11.5, 0), (9., 13.6, 11.2, 14.2, 1)], seen=[(13., 10.9, 16., 11.1, 0)], lights=[('post', 13.95, 11.18, -1, 3.8e4, 33)], lighter=[(5, 11, 12, 15, 50), (8, 5, 20, 8, 62)],
    spikes=[(9.6, 8.9, 3, 26), (16.9, 9.3, 2, 18), (21.3, 12.1, 3, 24), (15.4, 13.2, 2, 22), (10.9, 13.5, 2, 15), (21.9, 16.2, 2, 18)],
    cast=[('terra_front', 19, 17), ('locke_up', 18, 13), ('terra_front', 13, 9), ('locke_front', 12, 12), ('terra_up', 9, 16), ('locke_front', 11, 17)]))
