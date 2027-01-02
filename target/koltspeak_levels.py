"""The path below the summit of Mount Kolts (Map_30350, map 342): how high everything lies, and what stands where.  See kolts_face.py.
In the original a single trunk of rock stands in front of nothing.  Here it is the last peak of the mountain: a narrow green path winds around its foot with an abyss beside it, two caves lead into it, and far below lies the valley one has climbed out of.
A bridge of ropes leaves a ledge lower down for another peak.  Nobody gets there from here, but it is the sort of bridge one will have to cross later."""
from kolts_face import *
CAVES = [('treasure', 688, 800, 208., 16., 39, 0), ('way on', 568, 800, 206., 12.5, 38, 1)]
PINS = {(51, 46): 234., (51, 48): 222., (51, 50): 210., (42, 50): 208., (34, 50): 206., (42, 53): 195., (41, 55): 186.}
def drop(y, a, b): return 5., .3
BRIDGES = [dict(mid=370, y=896, z=150.)]
FAR = [(540, 760, 284), (600, 740, 330), (660, 730, 350), (720, 740, 330), (766, 736, 290), (784, 700, 290), (560, 690, 360), (620, 660, 460), (690, 640, 520), (740, 620, 480), (776, 640, 340), (690, 560, 580), (600, 580, 470), (760, 560, 440), (566, 600, 350), (520, 700, 270), (504, 790, 224),
       (480, 880, 150), (480, 920, 148), (504, 904, 151), (446, 896, 150), (230, 880, 150), (230, 912, 149), (290, 896, 150), (840, 904, 122), (866, 916, 120), (820, 924, 118)]
BODY = [[(500, 860), (488, 800), (498, 748), (524, 700), (548, 640), (572, 560), (620, 500), (700, 470), (780, 500), (826, 580), (846, 640), (860, 690), (876, 712), (890, 740), (898, 800), (886, 836), (846, 860), (800, 880), (760, 906), (690, 914), (620, 906), (560, 884), (530, 872)],
        [(423, 870), (444, 850), (476, 842), (530, 852), (540, 890), (530, 950), (480, 964), (440, 948), (423, 922)], [(170, 850), (230, 832), (290, 846), (317, 870), (317, 922), (292, 956), (220, 970), (168, 936)], [(780, 866), (880, 840), (904, 886), (892, 942), (826, 952), (786, 926)]]      # the peak, the ledge with the bridge, the next peak, and a green ledge below the path
ROUND = [(824, 740, 234), (830, 716, 239), (824, 694, 244), (810, 672, 250), (790, 654, 256)]                                                     # the path one comes on leads round the corner of the peak
PEAKS = [(300, -380, 280, 330), (720, -480, 300, 390), (1160, -340, 280, 360), (60, 140, 220, 190), (1330, 300, 240, 260)]
RIVER = [(40, 800), (190, 620), (330, 430), (520, 300), (760, 250), (980, 330), (1120, 490), (1180, 700), (1330, 860)]
TRAILS = [([(790, 654), (824, 694), (830, 716), (826, 744), (842, 780), (822, 810), (770, 830), (720, 848), (660, 858), (610, 842), (582, 824), (568, 792)], 8), ([(700, 850), (690, 826), (688, 792)], 8)]
POSIES = [(606, 850, .9, 6), (742, 846, .8, 7), (850, 800, .9, 6), (540, 830, .8, 6), (478, 894, .9, 6)]
globals().update(place('kolts_peak', 'Map_30350', (60, -420, 1340, 1100), [(51, 47)], drop, PINS, CAVES, BODY, FAR, round_=ROUND, valley=-70., peaks=PEAKS, river=RIVER, trails=TRAILS, flowers=(808, 711), boulders=[(683, 871, 7.4)], posies=POSIES, grow=(180, 540, 920, 980),
    cast=[('terra_front', 51, 47), ('locke_front', 48, 51), ('terra_up', 42, 51), ('locke_front', 40, 53), ('terra_up', 35, 51)]))
CLEARED += [(x-10, y-9, x+10, y+9) for q in BRIDGES for x in (q['mid']-73, q['mid']+73) for y in (q['y']-32, q['y']+18)]+[(792, 690, 846, 746)]
MIST = 222.         # so high the clouds drift past
FROM = (19, 37)      # the first tile of the sheet that the game shows
def puffs(pot, top): return [((696, 880), None, 'the boulder the game draws here: ours is of stone')]
