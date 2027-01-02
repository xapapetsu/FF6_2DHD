"""The short way through the rock between the peak and the shoulder of Mount Kolts (Map_30041_4, map 338), see kolts_ground.py."""
from kolts_ground import *
def floor_(c, r): return 9*(1-ease((r-31.)/5.))
globals().update(room('Map_30041_4', 4, 26, 13, 13, [floor_], days={'peak': (9.5, 29., 27, 41, 42)}, outs={'shoulder': (11, 36.94, 0., .60, 0.)}, hidden=[(11, 37)], nook=[(6., 29.9, 8., 31.2, 0)], lighter=[(6, 26, 13, 29, 46), (12, 28, 16, 33, 34)],
    spikes=[(6.6, 30.3, 3, 24), (12.4, 31.4, 2, 20), (13.6, 34.6, 2, 17), (7.6, 35.2, 2, 15), (11.4, 29.9, 2, 14)], cast=[('terra_front', 9, 30), ('locke_up', 11, 35), ('terra_front', 9, 33), ('locke_front', 12, 34)]))
