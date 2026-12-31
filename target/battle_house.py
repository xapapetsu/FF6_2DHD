"""The inside of a burning house as a place to fight in (the game's battle picture 26).  Used by battle_scene.py.  First seen in Terra's memory: the Empire tries out what she can do.  x to the right, b away from us, z up, 15 units are one metre.
Everything is charred: boards with broken places, beams that came down from the roof, coals.  The flames themselves are drawn by the renderer (flame() in world.hlsl); this file only says where they stand, and lights the place from there."""
from mine_kit import *
W = lambda x, b, z=0.: np.array((x, b, z), float); BOARD, CHARRED = 24, 25; reach = lambda b: (b+455)*.62+30; coals = Pile()      # two materials of their own, see burnt() in world.hlsl
FIRES = [(x, b, 0., w, h) for b, h, w, n, xs in ((262, 150, 78, 7, 118), (226, 112, 66, 7, 98), (190, 66, 50, 6, 104)) for i in range(n) for x in ((i-(n-1)/2)*xs,)]+[(-108, -206, -1., 24, 40), (-74, -214, -1., 17, 22), (84, -213, -1., 17, 24), (112, -204, -1., 24, 44)]
def fires():                                                                                                          # none of them stands in line with the next
    q = [(x+R.uniform(-24, 24), b+R.uniform(-20, 13), z, w*R.uniform(.85, 1.2), h*R.uniform(.62, 1.15), R.uniform(1, 90)) if b > 0 else (x, b, z, w, h, R.uniform(1, 90)) for x, b, z, w, h in FIRES]; return sorted(q, key=lambda f: -f[1])
def hot(where, most=1.):                                                                                              # what was built last still glows inside: along its edges more than on its faces
    t, s = G.t[-1], G.s[-1].copy(); c = t.mean(1); s[:, 1] = np.clip((.35+.65*s[:, 1])*where(c[:, 0], c[:, 1])*most, 0, 1); G.s[-1] = s
near = lambda x, b: np.clip(np.exp(-(np.maximum(168-b, 0)/34)**2)+.9*np.exp(-((b+214)/20)**2)*np.clip((np.abs(x)-62)/24, 0, 1), 0, 1)
HOLES_ = [(-104, 38, 15, 21), (-128, -18, 13, 12), (-34, -62, 7, 24), (98, -104, 12, 15), (196, 26, 10, 14), (150, -150, 11, 12), (-196, 96, 14, 16)]      # where the floor burnt through: middle, half width, half length
def boards():
    G.name('floor'); C, H, A, T = [], [], [], []; x = -380.
    while x < 380:
        w = R.uniform(7.5, 11.5); m = x+w/2; b = -262+R.uniform(-60, 0); b = max(b, abs(m)/.62-490)
        while b < 330:
            e = b+R.uniform(52, 128); cuts = sorted((hb-hl*math.sqrt(1-((m-hx)/hw)**2), hb+hl*math.sqrt(1-((m-hx)/hw)**2)) for hx, hb, hw, hl in HOLES_ if abs(m-hx) < hw); at_, r, t = b+.3, R.normal(0, .012, 2), np.clip(.5+R.normal(0, .2), 0, 1); z = R.normal(-1.1, .16)
            for c0, c1 in cuts+[(e-.3, e)]:
                c0 = min(c0, e-.3)
                if c0-at_ > 1:
                    if c1 != e and c0 < e-.4: k = 3; [(C.append(W(x+w*(j+.5)/k, (at_+c0+q)/2, z)), H.append((w/k/2-.05, (c0+q-at_)/2, .95)), A.append(I3), T.append(t)) for j in range(k) for q in (R.uniform(-6, 5),) if c0+q-at_ > 1]      # broken off, not sawn
                    else: C.append(W(m, (at_+c0)/2, z)); H.append((w/2-.2, (c0-at_)/2, .95)); A.append(np.array([(1, 0, r[0]), (0, 1, r[1]*.3), (-r[0], -r[1]*.3, 1)])); T.append(t)
                at_ = max(at_, c1+R.uniform(-5, 4)) if c1 < e else at_
            b = e
        x += w
    C, H, A, T = map(np.array, (C, H, A, T)); boxes(C, A, H, BOARD, .42, T); hot(near)
    q = np.arange(-250, 330, 42.); boxes(np.column_stack([0*q, q, 0*q-6.4]), I3, (400, 3.2, 4), CHARRED, .5, .4); G.s[-1][:, 1] = 0; sheet(np.stack([*np.meshgrid(np.arange(-420, 421, 30.), np.arange(-280, 340, 30.)), np.full((21, 29), -16.)], 2), CHARRED, tone=.1); G.s[-1][:, 1] = 0
def splinter(x, b, L, w, turn, h=.6, z=0.): d = np.array((math.cos(turn), math.sin(turn), R.normal(0, .03))); s = unit(np.cross((0, 0, 1), d)); boxes(W(x, b, z+h), np.stack([unit(d), s, np.cross(unit(d), s)]), (L/2, w/2, h), CHARRED, .3, R.uniform(.2, .8)); hot(lambda x, b: .15+.85*near(x, b), .8)
def rubble():
    G.name('rubble')
    for _ in range(64): b = R.uniform(-190, 170); x = R.uniform(-1, 1)*reach(b)*.94; splinter(x, b, R.uniform(8, 30), R.uniform(1.2, 3.4), R.normal(0, .5)+(math.pi/2 if R.random() < .2 else 0), R.uniform(.4, 1.1))
    for _ in range(150):                                                                                              # along the foot of the fire it lies in heaps
        b = 172+R.normal(0, 13); splinter(R.uniform(-1, 1)*reach(b), b, R.uniform(10, 40), R.uniform(2, 5), R.uniform(0, 3.1), R.uniform(.8, 2.4), abs(R.normal(0, 2.4)))
    def lump(x, b, r, z=0.): coals.put(BARE[R.integers(0, len(BARE))], W(x, b, z-r*.25), r, .7)
    for _ in range(620): b = 176+R.normal(0, 13); lump(R.uniform(-1, 1)*reach(b), b, R.uniform(1., 4.2), abs(R.normal(0, 1.6)))
    for x, b, n, s in ((-26, 156, 70, 26), (58, 160, 60, 22), (-170, 150, 34, 18), (196, 152, 40, 20), (-60, 88, 12, 12), (150, 60, 12, 14), (-150, -60, 10, 10), (60, -20, 8, 9), (-104, -200, 26, 12), (106, -198, 26, 12)): [lump(x+R.normal(0, s), b+R.normal(0, s*.38), R.uniform(.7, 3.0)) for _ in range(n)]
    t = np.concatenate(coals.t); G.add(t, CHARRED, np.concatenate(coals.s)); G.s[-1][:, 1] = 1; hot(lambda x, b: .25+.75*near(x, b))
def log(a, b, w, h, heat=.6, bits=5):                                                                                 # a beam that came down: burnt thinner in some places, never quite straight
    a, b = np.asarray(a, float), np.asarray(b, float); q = [a+(b-a)*t+R.normal(0, .5, 3)*(0 < t < 1) for t in np.linspace(0, 1, bits+1)]
    for u, v in zip(q, q[1:]): k = R.uniform(.78, 1.04); beam(u-unit(v-u)*.7, v+unit(v-u)*.7, w*k, h*k, CHARRED, tone=R.uniform(.35, .7), bevel=1.); hot(lambda x, b: heat+0*x)
def beams():
    G.name('beams'); log(W(-212, 244, 150), W(-52, 214, 74), 12, 13, .8, 7); log(W(128, 238, 156), W(178, 206, 34), 12, 13, .9, 6); log(W(-300, 236, 96), W(-236, 190, 4), 10, 11, .9)
    log(W(-24, -199, 4.4), W(66, -208, 4.), 10, 8, .42, 8); log(W(-40, 164, 7), W(40, 142, 4), 9, 9, .9); log(W(28, 170, 14), W(10, 138, 3.4), 8, 8, .8, 4); log(W(152, 158, 9), W(196, 130, 3.4), 8, 8, .9); log(W(-214, 150, 5), W(-150, 138, 4), 9, 8, .7); log(W(212, 96, 3), W(262, 84, 3), 7, 6, .5)
def wall():                                                                                                           # behind the flames: what is left of the house
    G.name('wall'); x = -470.
    while x < 470:
        w = R.uniform(7, 12); gone = [(-316, -262, 40, 104), (-92, -40, 40, 104), (232, 292, 40, 104)]; z1 = 178 if R.random() < .84 else R.uniform(60, 150); parts = [(0., z1)]
        for a, b, lo, hi in gone:
            if x+w > a and x < b: parts = [(0., lo-R.uniform(0, 5)), (hi+R.uniform(0, 7), z1)]
        for lo, hi in parts:
            if hi-lo > 3: boxes(W(x+w/2, 300+R.uniform(-.8, .8), (lo+hi)/2), I3, (w/2-.4, 1.4, (hi-lo)/2), CHARRED, .4, R.uniform(.3, .75)); hot(lambda x, b: .45+0*x)
        x += w
    for x in np.arange(-440, 441, 88.): log(W(x, 294, 0), W(x+R.uniform(-4, 4), 294, 176), 9, 9, .6, 6)
    for z in (38, 108): log(W(-460, 293, z), W(460, 293, z+R.uniform(-3, 3)), 6, 7, .6, 12)
def house():
    boards(); rubble(); beams(); wall(); F = fires(); warm = [(W(x, 176+4*math.sin(x), 36), -1.55e5) for x in np.arange(-315, 316, 105.)]+[(W(x, -206, 20), -1.7e4) for x in (-104, 106)]
    return warm, [], dict(keys=0, shaft=(W(9000, 200, 400), 0, W(9000, 200, 0), 1), around=.62, lens=(150, 520, 190, 560), haze=(.120, .032, .010), dark=900, sky=(.34, .125, .080, 1, 0), fires=F)
