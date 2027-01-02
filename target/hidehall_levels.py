"""The great hall of the Returners (Map_20081_1, map 67), see hide_ground.py.  The way in from the valley comes up in the front on the left into the main cave.  Behind it wooden steps climb to the upper floor and the store.  On the right one goes down to where the council meets, with the shop, a ledge over it, and doors to everywhere."""
from hide_ground import *
MAIN, UP, LOW, LEDGE, SILL = 30., 60., 0., 20., 39.
globals().update(room('Map_20081_1', 4, 5, 30, 31, [MAIN, UP, LOW, LEDGE, SILL], where=[(1, 5, 2, 19, 13), (3, 20, 14, 29, 21), (4, 15, 14, 16, 19), (2, 14, 25, 36, 37), (2, 19, 21, 36, 37)],
    stairs=[(12, 12.85, 15.5, UP, MAIN), (15, 18., 18.95, SILL, MAIN), (16, 21.9, 24.7, MAIN, LOW), (23, 20.9, 22.8, LEDGE, LOW+1)], stony=[1, 2, 3],
    inner={'store': (12.5, 9.1, 24, 40, 46)}, doors={'bedroom': (15, 17, 34), 'study': (26, 15, 34)}, outs={'valley': (10, 25.94, MAIN, .30, 0.), 'inn': (23, 33.94, LOW, .60, 0.)}, indoors=['inn'], long={'valley': 36},
    hidden=[(12, 8), (15, 17), (26, 15), (10, 30), (23, 34)], boards=[(21, 22, 30.2, 28.94, 2)], nook=[(12.2, 23.15, 14.7, 24.9, 4), (26., 21., 28., 22., 2), (18., 21., 19., 22., 0), (8., 11.3, 10., 13.6, 1), (30., 25., 31., 29., 2), (25, 30, 30, 33, 2)],
    fires=[(14.55, 10.55, 30, -3.6e4), (9.2, 21.8, 30, -3.6e4), (28.6, 22.45, 30, -3.6e4)], flames=[(14, 10), (6, 21), (28, 20)],
    furniture=[('crates', 9.45, 11.35, 2, .1), ('crates', 8.42, 12.2, 2, -.06), ('crates', 8.5, 13.1, 1, .12), ('coffer', 10.5, 17.45), ('coffer', 11.5, 17.45), ('pot', 9.5, 23.), ('crates', 18.55, 21.4, 1, .05), ('crates', 16.5, 28.55, 1, .03, 11.),
        ('supplies', 13.4, 24.1), ('council', 26., 25.9), ('chair', 24.55, 26.55, 'e'), ('chair', 27.4, 24.55, 'w'), ('chair', 27.4, 27.5, 'w'), ('round', 22.55, 26.45), ('chair', 21.6, 26.5, 'e'), ('chair', 29.5, 28.45, 'e'), ('wall desk', 30.6, 27.), ('armour', 26.5, 21.55), ('pot', 27.5, 21.55), ('shop', 25.55, 30.45, 29.9, 32.85)],
    swept=[(25, 30, 30, 33), (26, 21, 28, 22)], spikes=[(19.6, 27.4, 2, 17), (11.6, 15.3, 2, 15), (29.6, 23.6, 2, 18), (16.9, 20.4, 2, 14)],
    cast=[('terra_front', 12, 19), ('locke_front', 12, 11), ('terra_front', 24, 24), ('locke_front', 27, 25), ('locke_up', 21, 29), ('terra_front', 26, 31), ('locke_front', 26, 16), ('terra_up', 10, 25)]))
