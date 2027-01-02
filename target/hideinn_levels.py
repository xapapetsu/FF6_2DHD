"""Where the Returners sleep (Map_20081_4, map 70), see hide_ground.py.  Four beds on a floor of boards, and somebody at the counter who keeps the books.  The only lamp is his: everybody else wants to sleep."""
from hide_ground import *
globals().update(room('Map_20081_4', 30, 45, 17, 17, [0.], boards=[(35, 51, 41.95, 57.95, 0)], inner={'hall': (42.5, 49.1, 24, 40, 46)}, hidden=[(42, 48)], beds=[(36, 52, 1.), (40, 52, 1.), (36, 56, 1.), (40, 56, 1.)],
    nook=[(34., 52., 35., 53., 0), (38., 49.4, 39., 50., 0), (42, 53.8, 45, 58, 0)],
    furniture=[('round', 34.45, 52.4, 2), ('pot', 38.5, 51.), ('desk', 42.52, 54.45, 44.9, 57.6), ('crates', 33.3, 54.6, 1, .08), ('sacks', 45.3, 52.2, 2), ('casks', 33.4, 50.2)], swept=[(42, 54, 45, 58), (34, 52, 35, 53)], spikes=[(33.4, 56.5, 2, 18), (39.9, 48.7, 2, 14)],
    cast=[('locke_front', 43, 55), ('terra_front', 42, 52), ('locke_up', 38, 54), ('terra_up', 37, 59)]))
