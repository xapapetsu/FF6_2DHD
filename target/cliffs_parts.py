"""What only stands on the Narshe Cliffs.  town_scene.py loads this when PLACE=cliffs."""
from town_kit import *
from mine_kit import I3, hang
from wilds import *
import snow_ways, wilds
def know(g): wilds.know(g); globals().update({k: v for k, v in g.items() if not k.startswith('__') and getattr(globals().get(k), '__module__', '') != __name__})                                                                # everything town_scene.py can do
gate = None
def ways(): return np.array([(x*16+8, y*16+8, snow_ways.height(q, y, y*16+8)) for (x, y), q in snow_ways.load(FILE).items()], float)
def wood(seed=7):                                                                                                    # firs in loose groups, bigger ones in the middle of a group
    reseed(seed); W = ways(); X0, Y0, X1, Y1 = AREA; put = []; n = 0
    for _ in range(9000):
        x, y = R.uniform(X0+20, X1-20), R.uniform(Y0+40, Y1-20); far, rock = float(at('offall', x, y)), float(at('inrock', x, y))
        if far < 17 or at('rock', x, y): continue
        thick = float(fbm(np.array(x*.011), np.array(y*.013), 210)); near = min(1, (far-17)/70)
        if thick < .50-.05*near or R.random() > (thick-.40)*1.5: continue
        h = (34+88*R.random()**1.3)*(.55+.45*near)*(.8+.7*(thick-.45)); r = h*.2
        if any((x-a)**2+(y-b)**2 < (r*.62+c*.62)**2 for a, b, c in put): continue
        if any(at('rock', x+math.cos(a)*r*k, y+math.sin(a)*r*k) for k in (.35, .7, 1.05, 1.4, 1.75) for a in np.arange(16)*math.pi/8) or min(abs(surf_(x+a, y+b)-surf_(x, y)) for a, b in ((7, 0), (-7, 0), (0, 7), (0, -7))) > 7: continue
        if any(float(at('offall', x+math.cos(a)*r*1.15, y+math.sin(a)*r*1.15)) < 13 for a in np.arange(12)*math.pi/6) or hides(x, y, h, W): continue
        put.append((x, y, r)); fir(P(x, y, surf_(x, y)-1), h, R.uniform(.45, .75)); n += 1
    planted(); print('firs', n)
def reseed(n): R.bit_generator.state = np.random.default_rng(n).bit_generator.state
def things():
    G.name('lantern'); reseed(11); x, y = 402, 60; z = surf_(x, y); beam(P(x, y, z-4), P(x, y, z+34), 2.3, 2.3, tone=.45); beam(P(x+2, y+.1, z+31), P(x-11, y+.1, z+31.6), 1.7, 1.9, tone=.5); beam(P(x, y, z+23), P(x-7, y, z+30.4), 1.3, 1.3, tone=.35); lantern(P(x-9, y, z+23.8), 2.4e4, 3.4); pad(P(x, y, z-.4), 3.6, 3.2, 1.8, .2)
    G.name('bucket'); x, y = 392, 93; z = surf_(x, y); lathe(P(x, y, z-1.5), [(6.6, 0), (6.8, 2.2), (6.3, 3.0), (0, 3.1)], COBBLE, 9, (.03, .02, 1), .55, .82); wooden_bucket(x-.6, y-.2, z+1.55); G.name('ladle'); beam(P(x+3.6, y+3.2, z+1.75), P(x+5.9, y-2.2, z+1.75), .4, .3, tone=.7); lathe(P(x+3.3, y+3.9, z+1.55), [(0, 0), (.8, 0), (.95, .75), (.8, .75), (.7, .15), (0, .15)], WOOD, 12, tone=.6)
    G.name('branch'); branch(287, 160); G.name('dead tree'); reseed(23); bare_tree(P(298, 124, surf_(298, 124)-1), 60, 2.2, .6); pad(P(298, 124.5, surf_(298, 124)-.6), 6, 4.6, 2.4, .2)
    for k, (x, y) in enumerate(POLES): G.name('pole %d' % k); reseed(31+k); pole(x, y, 29+2*(k % 3))
    for k, (x, y) in enumerate(CAIRNS): G.name('cairn %d' % k); reseed(51+k); cairn(x, y, .95)
    for c, a, b in STEEP: G.name('stairs %d %d' % (c, a)); reseed(40+c*64+a); q = snow_ways.load(FILE); rough_steps(c*16+1, c*16+15, a*16+1, b*16+15, lambda y: snow_ways.height(q[c, min(int(y//16), b)], min(int(y//16), b), y))
    G.name('firs'); wood()
