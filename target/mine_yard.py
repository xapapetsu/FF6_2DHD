"""What the miners' yards and stores share (maps 323 and 325 to 327): turn plates, galleries on posts, chutes, shelves, sacks, barrows, a workbench, and doorways that the snow blows into."""
from mine_ways import *; from mine_place import *
BRICK, LINEN, STUFF = 12, 14, PLASTER                                                               # sackcloth

def plate(x, y, r=9.6):                                                                                              # a turn plate: the tub is pushed onto it and swung round by hand
    c = P(x, y, here(x, y)); lathe(c, [(r+.6, -1.), (r+.6, .42), (r, .5), (r, .2), (r-.5, .2)], IRON, 36, tone=.35); lathe(c, [(r-.5, .1), (r-.5, .55), (0, .62)], IRON, 36, tone=.75)
    for a in (0, math.pi/2): ax = flat_ax(a); [boxes(c+ax[1]*sd*o+(0, 0, .78), ax, (r-1.1 if o < 4 else r-2.1, .26, .2), STEEL, .08, .3) for o in (3.7, 5.3) for sd in (-1, 1)]
    lathe(c, [(1.5, .6), (1.5, 1.), (0, 1.05)], STEEL, 14, tone=.4); [boxes(c+(math.cos(t)*(r-2.2), math.sin(t)*(r-2.2), .72), I3, (.4, .4, .16), STEEL, .08, .5) for t in np.arange(8)*math.pi/4+.39]
def gallery(x0, x1, y0, y1, z, posts, rails=()):                                                                     # boards on two beams and posts; rails = where its front edge has a hand rail
    for x, y in posts:
        zf = here(x, y); beam(P(x+R.uniform(-.5, .5), y, zf-2), P(x, y, z-3.6), 3.4, 3.4, up=(0, 1, 0), tone=R.uniform(.4, .6)); boxes(P(x, y, zf+.5), I3, (2.8, 2.7, 1.3), COBBLE, .4)
        for sd in (-1, 1):
            if x0 < x+sd*9 < x1: beam(P(x+sd*1.4, y, z-12), P(x+sd*8.6, y, z-3.9), 1.8, 2.1, up=(0, 1, 0), tone=.4)
    for y in (y0+2.5, y1-2.6): beam(P(x0-1.5, y, z-2.4), P(x1+1.5, y, z-2.4+R.uniform(-.2, .2)), 2.8, 3., tone=.45)
    x = x0
    while x < x1-.1: b = R.uniform(3.7, 5.1); b = x1-x if x1-x-b < 2.5 else b; boxes(P(x+b/2, (y0+y1)/2+R.uniform(-.5, .8), z-.05+R.uniform(-.1, .1)), I3, (b/2-.17, (y1-y0)/2+.6, .6), WOOD, .22, R.uniform(.4, .95)); [boxes(P(x+b/2, y, z+.6), I3, (.28, .28, .1), IRON, .05, .8) for y in (y0+2.5, y1-2.6)]; x += b
    for a, b in rails:
        n = max(1, round((b-a)/20)); q = [P(a+(b-a)*i/n, y1-.6, z) for i in range(n+1)]; [beam(p-(0, 0, 3), p+(0, 0, 14.6), 1.8, 1.8, up=(0, 1, 0), tone=R.uniform(.4, .6)) for p in q]
        for h in (7.2, 13.6): beam(P(a-1.6, y1+.5, z+h), P(b+1.6, y1+.5, z+h+R.uniform(-.4, .4)), 1.1, 1.7, tone=.65)
def arm(x, y, z, side, power, h=27):                                                                                 # a post on a gallery with a lantern on its arm
    beam(P(x, y, z-4), P(x, y, z+h), 2.3, 2.3, up=(0, 1, 0), tone=.5); beam(P(x-side*2, y, z+h-2.4), P(x+side*11, y, z+h-1.9), 1.7, 1.9, tone=.55); beam(P(x, y, z+h-9.6), P(x+side*6.6, y, z+h-3), 1.3, 1.3, tone=.35); hang(P(x+side*9, y, z+h-9.7), power, 3.4)
def chute(x, y0, z0, y1, z1, w):                                                                                     # a trough of boards with an iron bed, and what is on its way down in it
    a, b = P(x, y0, z0), P(x, y1, z1); d = unit(b-a); ax = np.stack([(1., 0, 0), d, np.cross((1., 0, 0), d)]); c = (a+b)/2; L = np.linalg.norm(b-a)/2
    boxes(c, ax, (w/2, L, .5), WOOD, .2, .35); boxes(c+ax[2]*.65, ax, (w/2-.4, L-.3, .16), STEEL, .05, .3)
    for sd in (-1, 1): boxes(c+ax[0]*sd*(w/2)+ax[2]*2.2, ax, (.5, L+.4, 2.4), WOOD, .2, R.uniform(.5, .8)); [boxes(c+ax[0]*sd*(w/2+.6)+ax[2]*2.2+d*q*L*.75, ax, (.22, .7, 2.5), IRON, .06, .7) for q in (-1, 1)]
    for _ in range(26): t = R.uniform(-.95, .9); COAL.put(BARE[R.integers(0, len(BARE))], c+d*L*t+ax[0]*R.uniform(-w/2+1.6, w/2-1.6)+ax[2]*R.uniform(.7, 1.5), R.uniform(.8, 1.6), .8, IRON)
def sack(x, y, z, r, h, tone=.4, lean=(0, 0)):                                                                       # full, and tied at its neck
    c = P(x, y, z); ax = unit((*lean, 1.)); lathe(c, [(0, 0), (r*.86, 0), (r*1.06, h*.16), (r*1.08, h*.38), (r*.94, h*.60), (r*.60, h*.76), (r*.27, h*.84), (r*.24, h*.87), (r*.46, h*.98), (r*.40, h*1.02), (0, h*.93)], STUFF, 15, ax, tone, R.uniform(.82, 1.)); lathe(c+ax*h*.83, [(r*.27, 0), (r*.36, h*.015), (r*.36, h*.045), (r*.27, h*.06)], BRICK, 13, ax, .4)
def sacks(x, y, n=3, z=None):
    z = here(x, y) if z is None else z; [sack(x+a, y+b, z+c, r, h, t, l) for a, b, c, r, h, t, l in ((-4.3, -1.2, 0, 4.2, 10.6, .35, (.05, 0)), (4.3, -.8, 0, 4.3, 9.8, .6, (-.07, .02)), (.2, 5.6, 0, 3.9, 9., .45, (.02, -.12)), (9.8, 5.2, 0, 3.7, 8.4, .5, (-.1, -.05)))[:n]]
def oil_can(p, r, h, kind=BRASS): p = np.asarray(p, float); lathe(p, [(0, 0), (r, 0), (r, h*.62), (r*.42, h*.86), (r*.34, h), (0, h)], kind, 14, tone=.5); beam(p+(r*.6, 0, h*.6), p+(r*1.9, 0, h*.98), .45, .45, kind, tone=.6)
def shelf(x, y, w, turn=0., h=27., rows=('cob', 'bco', 'ocb')):                                                       # two frames and three boards: c = small crates, o = oil and lamps, b = bundles
    ax = flat_ax(turn); z = here(x, y); q = lambda u, v, k: P(x, y, z)+u*ax[0]+v*ax[1]+(0, 0, k); [beam(q(sd*(w/2-1), v, -.6), q(sd*(w/2-1), v, h), 1.6, 1.6, tone=R.uniform(.35, .5)) for sd in (-1, 1) for v in (-3, 3)]; beam(q(-w/2+1, 3.1, h*.36), q(w/2-1, 3.1, h*.94), .9, 1.5, tone=.4)
    for i, row_ in enumerate(rows):
        k = h*(.10+.33*i); boxes(q(0, 0, k), ax, (w/2, 4., .55), WOOD, .2, R.uniform(.5, .8)); n = len(row_)
        for j, s in enumerate(row_):
            u = (j+.5)*(w-4)/n-(w-4)/2; e = (w-4)/n
            if s == 'c': a = min(e*.42, 4.); m = R.uniform(4.2, 5.6); boxes(q(u, 0, k+.6+m/2), flat_ax(turn+R.uniform(-.12, .12)), (a, 2.7, m/2), WOOD, .25, R.uniform(.25, .9)); boxes(q(u, 0, k+.6+m/2), flat_ax(turn), (a*.35, 2.95, m/2+.12), IRON, .08, .7)
            elif s == 'o': [oil_can(q(u+t*e, R.uniform(-.6, .6), k+.6), 1.25, R.uniform(4., 5.2), (BRASS, STEEL, IRON)[R.integers(0, 3)]) for t in ((-.28, .12) if e > 7 else (-.1,))]
            else: [lathe(q(u-e*.36, v, k+1.6+g), [(0, 0), (.95, 0), (.95, e*.72), (0, e*.72)], (LINEN, STUFF, BRICK)[R.integers(0, 3)], 10, ax[0], R.uniform(.3, .7)) for v, g in ((-1.1, 0), (1.1, 0), (0, 1.7))]
def wheel(p, ax, r=3.6): lathe(p, [(0, -.5), (r*.32, -.5), (r*.34, -.2), (r*.72, -.2), (r*.74, -.7), (r, -.7), (r, .5), (r*1.14, .5), (r*1.14, .95), (r*.7, .95), (r*.68, .3), (r*.3, .3), (r*.28, .9), (0, .9)], IRON, 20, ax, .7)        # with its rim, as the tubs run on them
def wheels(x, y, n=3):                                                                                               # spare ones, one flat stack and one that leans on it
    z = here(x, y); [wheel(P(x+R.uniform(-.4, .4), y+R.uniform(-.4, .4), z+.75+i*1.75), (0, 0, 1)) for i in range(n)]; wheel(P(x+6.2, y+1.6, z+3.8), unit((-.92, -.1, .36)))
def barrow(x, y, turn, z=None, full=True):                                                                           # one wheel in front, two legs, two handles
    ax = flat_ax(turn); z = here(x, y) if z is None else z; q = lambda u, v, h: P(x, y, z)+u*ax[0]+v*ax[1]+(0, 0, h)
    for sd in (-1, 1): beam(q(-11.4, sd*3.4, 8.6), q(8.6, sd*1.5, 3.2), 1.05, 1.25, tone=.55); beam(q(-4.6, sd*2.9, 6.6), q(-5.4, sd*3.9, 0), 1., 1., tone=.4); boxes(q(-.6, sd*4.1, 8.6), ax@np.eye(3), (5.6, .4, 2.3), WOOD, .15, R.uniform(.5, .8))
    boxes(q(-.6, 0, 6.6), ax, (5.4, 3.8, .4), WOOD, .15, .5); boxes(q(-6., 0, 8.4), ax, (.4, 4., 2.1), WOOD, .15, .7); boxes(q(5., 0, 8.4), ax, (.4, 4., 2.1), WOOD, .15, .6); lathe(q(8.6, 0, 3.1)-ax[1]*.6, [(0, 0), (2.2, 0), (2.2, .1), (3., .1), (3., 1.1), (0, 1.1)], WOOD, 16, ax[1], .35); lathe(q(8.6, 0, 3.1)-ax[1]*.7, [(2.7, 0), (3.15, 0), (3.15, 1.3), (2.7, 1.3)], IRON, 16, ax[1], .6)
    if full: [COAL.put(BARE[R.integers(0, len(BARE))], q(-.6+R.uniform(-4.6, 4.6), R.uniform(-3, 3), 9.2+R.uniform(0, 1.7)), R.uniform(.9, 1.9), .8, IRON) for _ in range(38)]
def workbench(x, y, w, turn=0.):                                                                                     # thick boards on legs, a vice, a hammer, a saw, a wheel that waits to be mended, and tools on the board behind it
    ax = flat_ax(turn); z = here(x, y); q = lambda u, v, h: P(x, y, z)+u*ax[0]+v*ax[1]+(0, 0, h)
    for su in (-1, 1): [beam(q(su*(w/2-2.2), sv*3.4, -.5), q(su*(w/2-2.2), sv*3.4, 11.4), 2., 2., tone=.4) for sv in (-1, 1)]; beam(q(su*(w/2-2.2), -4.4, 3.6), q(su*(w/2-2.2), 4.4, 3.6), 1.2, 1.7, tone=.45)
    beam(q(-w/2+2, 0, 3.6), q(w/2-2, 0, 3.6), 1.5, 1.7, tone=.5); [boxes(q(0, v, 12.1), ax, (w/2, 1.62, .8), WOOD, .22, R.uniform(.5, .85)) for v in (-3.6, 0, 3.6)]
    u = -w/2+5.2; boxes(q(u, -4.4, 14.2), ax, (1.9, .7, 1.7), IRON, .2, .7); boxes(q(u, -6.6, 14.2), ax, (1.9, .7, 1.7), IRON, .2, .6); lathe(q(u, -9.4, 13.8), [(0, 0), (.45, 0), (.45, 5), (0, 5)], STEEL, 10, ax[1], .4); beam(q(u-1.9, -9., 13.8), q(u+1.9, -9., 13.8), .45, .45, STEEL)
    beam(q(-2., -2.6, 13.4), q(4.6, -1.2, 13.4), .75, .75, tone=.75); boxes(q(-2.6, -2.7, 13.7), flat_ax(turn+.2), (.8, 1.9, .8), STEEL, .15, .4); wheel(q(w/2-6.6, .4, 13.7), (0, 0, 1)); oil_can(q(2.4, 2.6, 12.9), 1.3, 4.6)
    for su in (-1, 1): beam(q(su*(w/2-3), 5.6, 2), q(su*(w/2-3), 5.6, 34), 1.8, 1.8, tone=.4)
    for i in range(3): boxes(q(0, 5.4, 20.2+i*4.7), ax, (w/2-1.2, .5, 2.2), WOOD, .2, R.uniform(.3, .7))
    p = lambda u, h: q(u, 4.4, h); beam(p(-w*.30, 31), p(-w*.30, 21.5), .8, .8, tone=.7); boxes(p(-w*.30, 30.4), ax, (2.1, .7, .8), STEEL, .15, .4); boxes(p(-w*.02, 25.4), ax, (4.4, .16, 1.3), STEEL, .05, .35); boxes(p(w*.02+4.6, 25.8), ax, (1.2, .4, 1.6), WOOD, .2, .75)
    for k, (r, t) in enumerate(((2.4, .3), (2.4, .5))): c = [p(w*.32, 27.6)+ax[0]*math.cos(a)*r+(0, 0, math.sin(a)*r*1.25)-ax[1]*k*.6 for a in np.linspace(0, 2*math.pi, 13)]; [beam(a, b, .7, .7, STUFF, tone=t) for a, b in zip(c, c[1:])]
def ties(x, y, turn, rows=((0, 1, 2, 3), (0, 1, 2)), half=11.6):                                                      # sleepers in a stack
    ax = flat_ax(turn); z = here(x, y)
    for k, row_ in enumerate(rows): [boxes(P(x, y, z+1.1+k*2.25)+ax[1]*((j-(len(row_)-1)/2)*3.3)+ax[0]*R.uniform(-.6, .6), flat_ax(turn+R.uniform(-.03, .03)), (half, 1.5, 1.05), WOOD, .25, R.uniform(.2, .65)) for j in row_]
def snowy(m, vs, power, seed=0):                                                                                      # a timbered way that leads outside: snow has blown in, icicles hang from the cap, and pale light falls in from the far end
    w = Way(m); [w.frame(v, 4.6 if not v else 3.4, (.62, .5, .42, .35, .3)[k], not v) for k, v in enumerate(vs)]; w.lining([1.4, *vs[1:-1], vs[-1]-3]); boxes(w.q(0, -3., .1), w.ax, (w.w, 3.6, .9), COBBLE, .35, .6); name = G.names[G.now]; G.name('drift')
    for u, v, r, h in ((-.86, -7, 5., .8), (-.55, -17, 8, 1.), (.72, -12, 6, .9), (.95, -4, 3.4, .7), (.1, -27, 11, 1.), (-.4, -38, 13, 1.3), (.5, -41, 12, 1.3)):
        if -v < w.deep-4: pad(w.q(u*w.w*.86, v, -.1), r, r*.62, h, .16)
    for u in np.r_[R.uniform(-w.w+3, -w.w*.35, 5), R.uniform(w.w*.4, w.w-3, 4)]: l = R.uniform(1.4, 5.4); lathe(w.q(u, 2.4+R.uniform(-.4, .3), w.h-.3), [(.05, -l), (.36, -l*.45), (.58, 0)], SNOW, 7, tone=.8)
    G.name(name); COLD_.append((w.q(0, -w.deep*.62, 24), power))
def cover_steps(m, FAMS, low):                                                                                       # like Way.cover, for a way whose floor climbs: its roof climbs, too, so its rock ends sooner, or it would hide what lies behind it
    w = Way(m); tall = FAMS[0][1]+FAMS[1][1]; w.lay((-w.w-15, w.w+16), (-1, 5), w.h+9, 6, 8, low); w.lay((-w.w-17, w.w+18), (-7, 3), w.h+16.5, 7, 9, low); w.lay((-w.w-20, w.w+21), (-36, -5), w.h+14, 7.5, 9.5, low); w.lay((-w.w-22, w.w+23), (-32, -8), w.h+20, 8, 10, tall)
COLD_ = []                                                                                                           # these have to be the last lamps, see COLD
def boulders(FAMS, low, m, n=90, wide=46, climb=.82):                                                                            # over a doorway, so that its rock does not lie in rows
    tall = FAMS[0][1]+FAMS[1][1]; w = Way(m)
    for _ in range(n): v = R.uniform(-w.deep*.8, -1); BIG.put(tall[R.integers(0, len(tall))] if R.random() < .4 else low[R.integers(0, 30)], w.q(R.uniform(-wide, wide), v, w.h+9-min(v, 0)*climb+R.uniform(-3, 4)), R.uniform(5.5, 11), .12)
