"""The bedroom in the hideout of the Returners (Map_20081_2, map 68), see hide_ground.py.  One bed on a floor of boards, a chair and a table: this is where they bring whoever has to rest."""
from hide_ground import *
globals().update(room('Map_20081_2', 17, 43, 15, 13, [0.], boards=[(20, 47, 23.95, 50.95, 0)], outs={'hall': (22, 53.94, 0., .60, 0.)}, indoors=['hall'], hidden=[(22, 54)], chests=[(28, 49)], beds=[(21, 48, 1.)],
    nook=[(23., 46., 24., 47., 0), (24., 46.2, 26.2, 47.2, 0)], fires=[(26.75, 46.55, 25, -3.6e4)], flames=[(26, 45)],
    furniture=[('chair', 23.5, 46.55, 's'), ('round', 24.55, 47.35), ('pot', 25.5, 46.3), ('casks', 29.7, 48.1), ('sacks', 19.2, 48.6, 1)], swept=[(23, 46, 26.5, 48)], spikes=[(19.3, 50.9, 2, 16), (28.9, 50.9, 2, 14)],
    cast=[('locke_front', 27, 48), ('terra_front', 24, 49), ('terra_up', 22, 52)]))
