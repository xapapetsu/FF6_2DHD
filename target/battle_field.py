"""The snow field under the mountains as a place to fight in (the game's battle picture 19, used on the Narshe Cliffs).  Used by battle_scene.py.  x to the right, b away from us, z up.
The sky above the horizon would lie outside the picture, so the field ends at an edge, the land behind it lies lower, and the bright haze over it looks like the sky at dawn."""
from mine_kit import *
from battle_street import W, tracks
import wilds
from wilds import Many, fir, planted, bare_tree
unit_ = lambda *q: tuple(unit(q))
edge_of = lambda x: 236+46*(fbm(np.asarray(x)*.0075+5, np.zeros(np.shape(x)), 81)-.5)+.00022*np.asarray(x)**2          # where the field ends
def land(x, b):                                                                                                       # the great shapes: level where the fighters stand, drifts on both sides, a slope behind
    x, b = np.asarray(x, float), np.asarray(b, float); side = smooth((np.abs(x+10)-190-40*fbm(b*.012, x*0, 82))/170)
    z = 2.6*(fbm(x*.010+3, b*.013, 41)-.5)*(.4+.6*smooth((np.hypot(x, b*1.3)-90)/120))+side*(10+30*fbm(x*.012, b*.014, 83)); far = np.maximum(b-edge_of(x), 0)
    return z-smooth(far/150)*(50+z*.7)-smooth((far-120)/520)*74+smooth((far-60)/300)*46*(fbm(x*.0065, b*.0065, 84, 4)-.45)
def snow():
    G.name('floor'); x, y = np.meshgrid(np.arange(-480, 481, 1.15), np.r_[np.arange(-250, 60, 1.), np.arange(60, 372, 1.6)]); z = land(x, y); bend = 26*fbm(x*.008, y*.012, 85)
    wave = fbm(x*.013+.02*bend, y*.052+bend*.10, 86, 3); z = z+2.6*smooth((wave-.42)/.20)*(.35+.65*smooth((np.hypot(x, y*1.2)-70)/110))*(.4+.9*fbm(x*.013, y*.017, 87))                      # the wind has left low steps, all along the same way
    z = z+.55*(fbm(x*.05, y*.22+bend*.05, 88, 2)-.5)+.35*(fbm(x*.31, y*.31, 89, 2)-.5)
    for q in WALKS: z = tracks(z, x, y, *q)
    for sx, sb, r in FEET_OF: d = np.hypot(x-sx, (y-sb)*1.15); z = z+np.exp(-((d-r)/(r*.45))**2)*r*.16-np.exp(-(np.hypot(x-sx-r*1.5, y-sb+r*.3)/(r*.9))**2)*r*.14                                             # snow piled up around what stands in it, hollow in the lee
    keep = (np.abs(x) < (y+470)*.62+34)[:-1, :-1]; sheet(np.stack([x, y, z], 2), SNOW, keep, .55)
WALKS = [(-330, -40, -150, -78), (-150, -78, -40, -190), (60, 250, 96, 120), (96, 120, 330, 40)]
ROCKS = [(-236, 96, 17, 1.0), (-262, 74, 12, .8), (-216, 78, 7, .7), (236, 58, 15, .9), (258, 84, 21, 1.1), (222, 78, 7, .8), (276, 48, 10, .8), (-148, 206, 9, .8), (-134, 214, 5.5, .7), (172, 202, 12, .9), (190, 212, 7, .8), (24, 226, 6.5, .8), (-300, 10, 15, 1.), (306, -34, 14, .9), (40, 222, 4, .7)]
FEET_OF = [(x, b, r) for x, b, r, _ in ROCKS if r > 5]+[(206, 150, 6), (-96, 168, 4)]
def rocks():
    fam = {k: [stone(k, True) for _ in range(6)] for k in (.8, 1., 1.2)}; low = [stone(t, True) for t in (.5, .65) for _ in range(6)]
    for x, b, r, k in ROCKS: q = fam[min(fam, key=lambda v: abs(v-k))]; BIG.put(q[R.integers(0, len(q))], W(x, b, float(land(x, b))+r*.18), r, .10)
    for _ in range(70):
        x, b, r, _k = ROCKS[R.integers(0, len(ROCKS))]; a = R.uniform(0, 6.3); d = r*R.uniform(1.1, 2.6); s = R.uniform(.9, 2.6); q = W(x+math.cos(a)*d, b+math.sin(a)*d*.8, 0); BIG.put(low[R.integers(0, len(low))], (q[0], q[1], float(land(q[0], q[1]))+.2), s, .3)
def grass():                                                                                                          # frozen blades that stick out of the snow
    blades = Many()
    for _ in range(105):
        x, b = R.uniform(-300, 300), R.uniform(-60, 236)
        if fbm(np.array(x*.013), np.array(b*.018), 92) < .53 or (abs(x) < 130 and b < 90): continue
        z = float(land(x, b))+.6
        for _ in range(R.integers(5, 13)): a, l = R.uniform(0, 6.3), R.uniform(3, 7.5); o = np.array((R.normal(0, 1.6), R.normal(0, 1.2), 0)); d = np.array((math.cos(a)*.35+.28, math.sin(a)*.3, 1.)); p = W(x, b, z)+o; s = np.array((.30, 0, 0)); m = p+d*l*.55; t = p+d*l+np.array((.9, 0, -.9)); blades.add([(p-s, p+s, m+s*.7), (p-s, m+s*.7, m-s*.7), (m-s*.7, m+s*.7, t)], R.uniform(.35, .8))
    blades.done(PLASTER)
def forest():
    put = []
    def stand(n, x0, x1, b0, b1, h0, h1, thick, snowy, seed):
        for _ in range(n):
            x, b, h = R.uniform(x0, x1), R.uniform(b0, b1), R.uniform(h0, h1); r = h*.19
            if fbm(np.array(x*.012), np.array(b*.012), seed) < thick or any((x-a)**2+(b-c)**2 < ((r+q)*.62)**2 for a, c, q in put): continue
            put.append((x, b, r)); fir(W(x, b, float(land(x, b))-1.5), h, snowy)
    stand(70, -340, -52, 232, 350, 54, 88, .30, .85, 93); stand(50, 128, 380, 292, 420, 58, 92, .32, .45, 94); stand(520, -640, 640, 400, 900, 46, 84, .50, .5, 95); planted(); print('firs', len(put))
def mountains():                                                                                                      # hills with bare flanks, then a white range with rock where it is too steep for snow
    G.name('hills'); x, y = np.meshgrid(np.arange(-820, 821, 6.), np.arange(366, 960, 6.)); z = land(x, y)+2*(fbm(x*.05, y*.05, 75)-.5); sheet(np.stack([x, y, z], 2), SNOW, tone=.45)
    G.name('mountains'); x, y = np.meshgrid(np.arange(-1500, 1501, 8.), np.arange(940, 2100, 8.)); z = np.full(x.shape, -240.)+30*fbm(x*.004, y*.004, 78)
    for px, pb, top, wide, turn in PEAKS:                                                                             # a peak: straight flanks between a few sharp ridges that run down from the top
        dx, dy = x-px+26*(fbm(x*.010, y*.010, 76)-.5), (y-pb)*1.1+26*(fbm(x*.010, y*.010, 77)-.5); d = np.hypot(dx, dy); an = np.arctan2(dy, dx)+turn
        rib = np.abs(((an*5/(2*math.pi)) % 1)-.5)*2; z = np.maximum(z, top-(d/wide)**.92*(top+240)*(1+.42*(1-rib)*np.minimum(d/60, 1)))
    z = z+15*(fbm(x*.022, y*.022, 74, 4)-.5)*np.clip((z+235)/60, 0, 1); q = np.stack([x, y, z], 2); gy, gx = np.gradient(z, 8.); steep = np.hypot(gx, gy)+.9*(fbm(x*.018, y*.018, 79)-.5) > 1.12; sheet(q, SNOW, ~steep[:-1, :-1], .5); sheet(q, SLATE, steep[:-1, :-1], .4)
PEAKS = [(-1010, 1500, -30, 330, .3), (-640, 1440, -66, 300, 1.1), (-300, 1560, -38, 330, .7), (40, 1470, -50, 330, 1.9), (300, 1560, -62, 300, .2), (600, 1480, -40, 310, 1.4), (910, 1560, -8, 360, .8), (-90, 1330, -128, 220, .5), (420, 1300, -132, 230, 2.2)]      # x, b, height of the top, how far its foot reaches, how it is turned
def snow_line(a, b, w0, w1, h=.8, *_):                                                                                # snow that lies along a branch
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); x = d/max(L, 1e-6); y = unit(np.cross((0, 0, 1.), x)); pad((a+b)/2, L/2, (w0+w1)/2, h, .1, np.stack([x, y, np.cross(x, y)]))
def field():
    wilds.know(globals()); snow(); rocks(); G.name('grass'); grass(); G.name('dead tree'); bare_tree(W(206, 150, float(land(206, 150))), 74, 2.2, .7)
    G.name('firs'); forest(); mountains()
    return [(W(0, 900, 900), 1.)], [], dict(keys=0, shaft=(W(0, 0, 900), 0, W(0, 0, 0), .57), around=1., lens=(230, 3000, 260, 2300), haze=(.090, .125, .235), dark=900, sky=(*unit_(-.78, .06, .40), .40, .21), dawn=(1., .74, .60), deep=-700)
