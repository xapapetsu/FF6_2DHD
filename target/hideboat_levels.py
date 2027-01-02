"""The way down to the river (Map_20081_6, map 72), see hide_ground.py.  A narrow passage winds down through the rock to the water that runs under the mountain.  There is a small jetty, and a raft is always ready."""
from hide_ground import *
HIGH, RIVER, BED = 30., -9., -24.
def way(c, r): return HIGH*(1-ease((r-45.)/12.5))
JETTY = (7.9, 57.9, 9.1, 61.4)
globals().update(room('Map_20081_6', 0, 40, 18, 23, [way, BED], water=RIVER, inner={'study': (7.5, 43.1, 24, 40, 46)}, hidden=[(7, 42)], planks={(8, 58): 0., (8, 59): 0., (8, 60): 0.}, nook=[(-5, 58.6, 24, 64.2, 1), (7., 57., 9., 58.5, 0)], deep=[], bottom=-60,
    furniture=[('jetty', *JETTY), ('raft', 10.75, 60.1), ('casks', 9.5, 57.55), ('coil', 9.55, 56.5), ('lantern post', 7.55, 59.4, 2.2e4)], sky=[(23., 61., 80., 4.2e5), (17.5, 59.5, 64., 1.0e5)], swept=[(6.5, 57.5, 10, 62)], spikes=[(5.6, 46.6, 2, 20), (9.3, 50.4, 2, 18), (5.7, 54.3, 3, 22), (9.5, 46.2, 2, 16)],
    cast=[('terra_front', 7, 46), ('locke_front', 8, 55), ('terra_front', 8, 59)]))
