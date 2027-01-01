"""What stands in the rooms of the South Figaro cave (maps 329 to 333): doorways and ways out framed in cut sandstone by the masons of Figaro, bowls of fire, dripstones, water.  Sizes are real, 15 units are one metre.
The rooms have colours of their own (EARTHEN in native/world.hlsl): STONE is violet-brown rock, COBBLE the slate underfoot, PAVING the yellow sandstone.  RIME says so to the renderer: -1, or less where there is water."""
from mine_ways import *; from mine_place import *
SAND, WATERY = PAVING, 15
def dyed(level=None): return -1. if level is None else -1-(level+100)/1000.                                            # for RIME: a cave in brown rock, and how high its water stands
def pillar(foot, ax, h, w=8.6, d=9.4, z=-3.):                                                                         # blocks of uneven height, every second one a little wider
    k = 0
    while z < h-.4:
        t = R.uniform(5.4, 7.6); t = h-z if h-z-t < 3.6 else t; e = (.45 if k % 2 else -.1)+R.uniform(-.15, .2); boxes(np.asarray(foot)+(0, 0, z+t/2), ax, (w/2+e, d/2+e*.8, t/2-.08), SAND, .6, R.uniform(.28, .8)); z += t; k += 1

class Portal(Way):                                                                                                   # a doorway in the back wall, see MOUTHS: two pillars, one heavy stone over them, and a passage lined with blocks
    def build(s, T=8.6):
        a, s.T = s.ax, T; lead = lambda v, z: s.q(0, v, z)
        for sd in (-1, 1): pillar(s.q(sd*(s.w+T/2), -1.6, 0), a, s.h, T); boxes(s.q(sd*(s.w+T/2+.2), -.9, .9), a, (T/2+1.5, 6.4, 2.), SAND, .8, R.uniform(.35, .6))
        L = s.w+T+2.4; boxes(lead(-1.6, s.h+4.7), a, (L, 5.9, 4.6), SAND, 1., .58); boxes(lead(-1., s.h+10.8), a, (L+1.7, 7.2, 1.5), SAND, .6, .78)
        for sd in (-1, 1): boxes(s.q(sd*(s.w-1.6), -1.8, s.h-2.2), a, (2.2, 4.3, 2.3), SAND, .7, .5)                          # corbels that carry it
        boxes(lead(1.2, -.35), a, (s.w+.6, 3.6, .85), SAND, .5, .7)                                                    # a worn threshold
        for sd in (-1, 1):
            for j, z in enumerate(np.arange(-4, s.h+2, 6.1)):
                v = -6.6+(j % 2)*3.5
                while v > -s.deep+2: l = R.uniform(8, 12.5); boxes(s.q(sd*(s.w+3.5), min(v, -6.3)-l/2, z+3.05), a, (3.2, l/2-.1, 2.96), SAND, .5, R.uniform(.12, .5)); v -= l
        for v in np.arange(-11, -s.deep, -8.8): boxes(lead(v, s.h+3.2), a, (s.w+6.6, 4.3, 2.7), SAND, .5, R.uniform(.1, .4))
    def glow(s, v, z, power): lamps.append((s.q(0, v, z), power))
def over(m, FAMS, low, n=80, wide=44):                                                                                # rock over a doorway, in one piece with the rock on both sides
    w = Way(m); tall = FAMS[0][1]+FAMS[1][1]; w.lay((-w.w-19, w.w+20), (-7, 1), w.h+17., 7, 9, low); w.lay((-w.w-22, w.w+23), (-w.deep, -6), w.h+13.5, 7.5, 9.5, low); w.lay((-w.w-24, w.w+25), (-w.deep+6, -9), w.h+21, 8, 10.5, tall)
    for _ in range(n): v = R.uniform(-w.deep*.8, -3); BIG.put(tall[R.integers(0, len(tall))] if R.random() < .45 else low[R.integers(0, len(low))], w.q(R.uniform(-wide, wide), v, w.h+14-v*.30+R.uniform(-3, 5)), R.uniform(5.5, 11), .12)
def in_portals(x, y, z):                                                                                             # the space inside all of them and where their pillars stand
    b = np.zeros(len(x), bool)
    for m, (_, _, _, w, h, deep) in MOUTHS.items(): u, v = mouth_uv(m, x, y); g = np.array([mouth_z(m, q) for q in y]); b |= (np.abs(u) < w/2+5.4) & (v < 7) & (v > -deep) & (z > g-.8) & (z < g+h+5) | (np.abs(u) < w/2+12) & (v < 9) & (v > -5) & (z > g-.8) & (z < g+h+12)
    return b

class Out:                                                                                                           # steps down and out of the room, towards us: kerb walls of sandstone beside them, two pillars and a heavy stone across, and rock that closes over the passage behind
    def __init__(s, n): s.c, s.y, s.z, s.s, s.wide = OUTS[n]; s.x = X(s.c)+8; s.gate = s.y+58
    def zz(s, y): return s.z-s.s*max(y-s.y, 0)
    def build(s, power=0., deep=-5, up=29):
        x, W_, n, d = s.x, 11.+s.wide, 17, 8.4; h = s.s*d; stone_steps(x, s.y, s.y+n*d, s.z, s.z-n*h, n, W_); boxes(P(x, s.y-1.9, s.z-.5), I3, (W_+3, 2.1, 1.), SAND, .5, .7)
        for sd in (-1, 1):
            for j in range(7): y = s.y+3+j*8.3; t = 7.4-.35*j; boxes(P(x+sd*(W_+2.9), y+R.uniform(-.2, .2), s.zz(y)+t/2-3), I3, (2.5+R.uniform(-.15, .25), 4.05, t/2+3+R.uniform(-.3, .3)), SAND, .7, R.uniform(.3, .8))
            boxes(P(x+sd*(W_+5.2), s.y-3.4, s.z+4.6), I3, (3.5, 3.5, 5.2), SAND, .8, .55); boxes(P(x+sd*(W_+5.2), s.y-3.4, s.z+10.5), I3, (4.1, 4.1, .9), SAND, .5, .8)                # two short posts where the steps begin
            pillar(P(x+sd*(W_+4.6), s.gate, s.zz(s.gate)), I3, 34.5, 8.6, 8.8)
            for j, z in enumerate(np.arange(-4, 36, 6.1)):
                y = s.gate+5.+(j % 2)*3
                while y < s.gate+74: l = R.uniform(8, 12); boxes(P(x+sd*(W_+3.9), max(y, s.gate+4.8)+l/2, s.zz(y+l/2)+z+3), I3, (3.1, l/2-.1, 3.2), SAND, .5, R.uniform(.15, .5)); y += l
        zl = s.zz(s.gate)+39; boxes(P(x, s.gate, zl), I3, (W_+11.5, 5.5, 4.6), SAND, 1., .6); boxes(P(x, s.gate-.4, zl+6.1), I3, (W_+13.2, 6.7, 1.5), SAND, .6, .8)
        for y in np.arange(s.gate+9.6, s.gate+74, 8.6): boxes(P(x, y, s.zz(y)+38.6), I3, (W_+7, 4.25, 2.8), SAND, .5, R.uniform(.15, .45))
        if power: lamps.append((P(x, s.gate+deep, s.zz(s.gate+deep)+up), power))
    def inside(s, x, y, z):                                                                                          # the passage itself, and all that would hide its first steps from us
        f = np.array([s.zz(q) for q in y]); a = np.abs(x-s.x)-s.wide; return (a < 16.6) & (y > s.y-2) & (y < s.gate+72) & (z > f-1) & (z < f+np.where(y > s.gate-6, 42, 46)) | (a < 16.) & (y > s.y-2) & (y < s.gate+135) & (z > np.maximum(f, s.z+(.669*(y-s.gate+4))/.743))
    def cover(s, low):                                                                                               # rock over it, joined to the rock on both sides
        for sd in (-1, 1):                                                                                           # beside the steps, from where they begin
            for y in np.arange(s.y-3, s.gate+8, 6.2):
                for q in range(5):
                    z = -s.s*(y-s.y)*.35-3+q*9.5; r = R.uniform(5.4, 7.4)
                    if z < min(6+.45*(y-s.y+3), 30): BIG.put(low[R.integers(0, len(low))], P(s.x+sd*(s.wide+23.5+q*2.2+R.uniform(0, 2)), y+R.uniform(-1.2, 1.2)+q, s.z+z), r, .1)
                    if q < 4 and y > s.y+8: BIG.put(low[R.integers(0, len(low))], P(s.x+sd*(s.wide+22.8+R.uniform(0, 1.2)), y, s.zz(y)-3+q*8.5), r*.9, .1)
        for k in range(11):
            for y in np.arange(s.gate+13+k*6, s.gate+103, 7.5):
                for u in np.arange(-36-s.wide, 37+s.wide, 7.5):
                    z = -s.s*(y-s.y)+43.5+k*7
                    if z > 22 or z < -80: continue
                    BIG.put(low[R.integers(0, len(low))], P(s.x+u+R.uniform(-1.6, 1.6), y+R.uniform(-1.6, 1.6), s.z+z), R.uniform(5.2, 7.6), .1)
GATES = {n: Out(n) for n in globals().get('OUTS', {})}
def bare(x, y, z):                                                                                                   # where no rock may be: in doorways and on the ways out
    b = in_portals(x, y, z) if globals().get('MOUTHS') else np.zeros(len(x), bool)
    for g in GATES.values(): b |= g.inside(x, y, z)
    return b
def lowstones(): return [stone(t, False) for t in (.8, 1., 1.2) for _ in range(12)]

def bowl(x, y, power, z=None, h=15.5):                                                                                # a bowl of sandstone on a foot, hip high, with a fire in it
    z = here(x, y) if z is None else z; c = P(x, y, z); G.name('fire bowls'); boxes(c+(0, 0, 1.), I3, (5.6, 5.6, 1.5), SAND, .6, .45); boxes(c+(0, 0, 3.2), flat_ax(.02), (4.3, 4.3, .95), SAND, .5, .7)
    lathe(c, [(0, 3.9), (3.5, 3.9), (2.7, 5.2), (2.3, 7.), (2.5, 8.6), (3.6, 9.8), (6.2, 11.2), (7.6, 13.), (8.1, h-.5), (8.0, h), (6.9, h), (6.5, 13.9), (4., 12.6), (0, 12.2)], SAND, 26, tone=.5)
    for a in np.arange(10)*.628: COAL.put(BARE[R.integers(0, len(BARE))], c+(math.cos(a)*4.9, math.sin(a)*4.9, h-2.2), R.uniform(1.3, 2.1), .8, IRON)
    flames(c, h-1.2, power)
def drip_stone(x, y, z, h, r, tone=None):                                                                              # a dripstone that grew up from the floor: ring upon ring, never quite straight, each bulge a little slimmer
    n = max(7, int(h/2.1)); t = np.linspace(0, 1, n); w = r*((1-t)**.62*.80+.20*(1-t))*(1+.16*np.sin(t*h*.55+R.uniform(0, 6)))+.25; ax = unit((R.normal(0, .05), R.normal(0, .05), 1.)); lathe(P(x, y, z-2), [(r*1.25, 0), *zip(w, 1.5+t*h), (0, h+1.9)], STONE, 13, ax, R.uniform(.2, .8) if tone is None else tone, R.uniform(.86, 1.))
def drip_stones(x, y, n, size, wide=9.):                                                                              # a few that stand together
    for i in range(n):
        a = R.uniform(0, 6.3); o = 0 if not i else wide*R.uniform(.45, 1.); u, v = x+math.cos(a)*o, y+math.sin(a)*o*.7; h = size*(1 if not i else R.uniform(.25, .7))
        if float(at('allways', u, v)) > 13.5+h*.15: drip_stone(u, v, float(at('surface', u, v)) if at('inrock', u, v) > 2 else here(u, v), h, h*R.uniform(.12, .17)+.9)
def lantern_on(x, y, z, power, dx=0., dy=8., dz=13.): storm_lantern(P(x, y, z)); lamps.append((P(x+dx, y+dy, z+dz), power))      # one that somebody has put down; its light is counted from a little in front of it
def sand_kerbs(x, y0, y1, zt, zb, half=8.):                                                                            # low walls of sandstone beside a flight of steps, with a post at their foot
    n = max(2, round((y1-y0)/8.)); d = (y1-y0)/n; s = (zt-zb)/(y1-y0)
    for sd in (-1, 1):
        for j in range(n): y = y0+(j+.5)*d; z = zt-(y-y0)*s; boxes(P(x+sd*(half+4.9), y, z+1.2), I3, (2.4+R.uniform(-.15, .2), d/2-.08, 5.6+R.uniform(-.35, .35)), SAND, .7, R.uniform(.3, .8))
        boxes(P(x+sd*(half+6.2), y1+2.6, zb+3.9), I3, (3.4, 3.4, 5.2), SAND, .8, .5); boxes(P(x+sd*(half+6.2), y1+2.6, zb+9.8), I3, (4., 4., .9), SAND, .5, .8)
def flight(m, half=8.4):                                                                                               # one of FLIGHTS: its kerbs end at the doorway it leads into
    c, a, b, zt, zb, n = FLIGHTS[m]; x = X(c)+8; stone_steps(x, a, b, zt, zb, n, half); y0 = MOUTHS[m][1]+7 if m in MOUTHS else a+2; sand_kerbs(x, y0, b-1, zt-(zt-zb)*(y0-a)/(b-a), zb+(zt-zb)/(b-a), half)
def fire_wood(x, y, n=9, long=13., turn=.05):                                                                          # split logs in a stack, for the next guard who comes by
    ax = flat_ax(turn); z = here(x, y); k = 0
    for row, m in enumerate((4, 3, 2)):
        for j in range(m):
            if k < n: k += 1; c = P(x, y, z+1.5+row*2.5)+ax[1]*((j-(m-1)/2)*2.95); lathe(c-ax[0]*long/2+ax[0]*R.uniform(-.8, .8), [(0, 0), (1.42, 0), (1.5, .3), (1.5, long-.3), (1.42, long), (0, long)], WOOD, 8, ax[0], R.uniform(.25, .75), R.uniform(.85, 1.))
