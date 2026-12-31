"""The snow plain that three armours cross at the beginning of the story, with the first names in the sky above it (map 572).  blender -b --factory-startup --python march_scene.py -- <work folder>   See march_build.sh
The original slides a flat picture of snow under figures that walk on the spot.  Here the plain is as long as the walk, so they really get somewhere: firs and rocks come past, the mountains grow, and in the end there are the lights of Narshe.
x to the right, b ahead (0 = where the first armour starts), z up.  15 units are one metre.  The camera stays behind them, see March.cs and the line of map 572 in worlds/maps.txt."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mine_kit
from mine_kit import *
import wilds
from wilds import Many, fir, planted, bare_tree, pole
W = lambda x, b, z=0.: np.array((x, b, z), float); PITCH, FOV, TALL = 7, 30, 133; CLEAR = 2600.                       # CLEAR: how deep the air is before everything is lost in it
WAY, FREE = 3760., 74                                                                                                 # how far they walk, and how far to both sides nothing stands
def smooth_max(a, b, k): h = np.clip(.5+.5*(a-b)/k, 0, 1); return b+(a-b)*h+k*h*(1-h)
def land(x, b):                                                                                                       # the great shapes.  It climbs all the way, a little: so the tracks of one stretch can never show up on the next (see snow.h)
    x, b = np.asarray(x, float), np.asarray(b, float); a = np.abs(x+16*np.sin(b*.0021)); side = smooth((a-FREE*.9)/150); out = smooth((a-300)/900)
    z = .02*np.clip(b, -400, 5200)+side*(4+30*(fbm(x*.0075, b*.0066, 83)-.36))+out*(150*fbm(x*.0024, b*.0019, 84)-26)+1.6*(fbm(x*.012, b*.012, 41)-.5)
    return z+smooth((b-4500)/900)*(26+40*(fbm(x*.004, b*.004, 85)-.5))
def snow():
    for name, xs, ys, fine in (('floor', np.arange(-150, 150.1, 1.7), np.arange(-250, WAY+420, 2.1), 1.), ('fields', None, np.arange(-250, 5000, 5.), .8), ('far fields', None, np.arange(-250, 5000, 13.), .5), ('last field', np.arange(-160, 160.1, 5.), np.arange(WAY+400, 5000, 5.), .8)):
        G.name(name)
        for s in ((-1, 1) if xs is None else (0,)):
            u = xs if s == 0 else np.sort(s*(np.arange(142, 475, 4.) if name == 'fields' else np.arange(458, 2001, 12.))); x, y = np.meshgrid(u, ys); z = land(x, y); bend = 26*fbm(x*.008, y*.012, 85); wave = fbm(x*.013+.02*bend, y*.052+bend*.10, 86, 3); calm = .35+.65*smooth((np.abs(x)-40)/90)
            z = z+fine*(2.4*smooth((wave-.42)/.20)*calm*(.4+.9*fbm(x*.013, y*.017, 87))+.60*(fbm(x*.05, y*.22+bend*.05, 88, 2)-.5)+.34*(fbm(x*.31, y*.31, 89, 2)-.5))          # the wind has left low steps, all along the same way
            z = z-.9*(np.abs(x) < 150)*(name == 'fields')-1.6*(np.abs(x) < 470)*(name == 'far fields')-.9*(name == 'last field')*(y < WAY+425)                                                       # where two sheets meet, the coarser one dives under the finer one
            z = .02*np.clip(y, -400, 5200)+(z-.02*np.clip(y, -400, 5200))*(.10+.90*smooth((np.abs(x)-42)/45)) if name == 'floor' else z                                            # where the armours walk it is level, so their feet never hang in the air: March.cs knows only the slope
            for sx, sb, r in FEET: k = np.s_[max(np.searchsorted(ys, sb-r*3)-1, 0):np.searchsorted(ys, sb+r*3)+1]; X, Y = x[k], y[k]; z[k] = z[k]+np.exp(-((np.hypot(X-sx, (Y-sb)*1.15)-r)/(r*.45))**2)*r*.16-np.exp(-(np.hypot(X-sx-r*1.5, Y-sb+r*.3)/(r*.9))**2)*r*.14
            sheet(np.stack([x, y, z], 2), SNOW, (np.abs(x) < (y+470)*.62+34)[:-1, :-1] if name == 'floor' else None, .55)
FEET = []
def rocks():                                                                                                          # rock that breaks through the snow in long bows, as on the original's ground
    fam = {k: [stone(k, True) for _ in range(6)] for k in (.8, 1., 1.25)}; low = [stone(t, True) for t in (.5, .65) for _ in range(6)]; b = 40.; side = 1
    while b < 4600:
        b += R.uniform(60, 150); side = -side if R.random() < .7 else side; r0 = R.uniform(24, 70); cx = side*(FREE+20+r0*.6+abs(R.normal(0, 130))); a0 = R.uniform(0, 6.3); n = int(r0*.2)+3
        for i in range(n):
            a = a0+i*R.uniform(.16, .24)*26/r0*1.5; x, y, r = cx+math.cos(a)*r0, b+math.sin(a)*r0*.7, R.uniform(5, 15)*(1-.6*abs(i/n-.45)*2*.8)
            if abs(x) < FREE+r+4: continue
            q = fam[(.8, 1., 1.25)[R.integers(0, 3)]]; BIG.put(q[R.integers(0, 6)], W(x, y, float(land(x, y))-r*.22), r, .16); FEET.append((x, y, r)) if r > 6 else None
            for _ in range(2): d, e, s = r*R.uniform(1.1, 2.4), R.uniform(0, 6.3), R.uniform(1., 2.8); q2 = W(x+math.cos(e)*d, y+math.sin(e)*d, 0); BIG.put(low[R.integers(0, 12)], (q2[0], q2[1], float(land(q2[0], q2[1]))+.1), s, .3)
def growth():
    put = []
    def stand(n, x0, x1, b0, b1, h0, h1, thick, snowy, seed, side=1):
        for _ in range(n):
            x, b, h = side*R.uniform(x0, x1), R.uniform(b0, b1), R.uniform(h0, h1); r = h*.19
            if fbm(np.array(x*.008), np.array(b*.0045), seed) < thick or any((x-a)**2+(b-c)**2 < ((r+q)*.66)**2 for a, c, q in put) or any((x-a)**2+(b-c)**2 < (r*.5+q)**2 for a, c, q in FEET): continue
            put.append((x, b, r)); fir(W(x, b, float(land(x, b))-1.5), h, snowy)
    G.name('firs')
    for s in (-1, 1): stand(60, 170, 520, 300, 1700, 58, 104, .56, .8, 93, s); stand(170, 150, 560, 1700, 4300, 56, 108, .50, .75, 94, s); stand(90, 560, 1300, 1500, 4600, 60, 100, .5, .6, 95, s)
    stand(260, -900, 900, 4560, 5080, 40, 70, .42, .6, 96); planted(); print('firs', len(put)); G.name('dead trees')
    for i, b in enumerate((150, 520, 800, 1220, 1650, 2080, 2620, 3150, 3700)): x = (-1 if i % 2 else 1)*R.uniform(104, 190); bare_tree(W(x, b, float(land(x, b))), R.uniform(52, 84), R.uniform(0, 6.3), .7)
    G.name('poles'); wilds.surf_ = lambda x, y: float(land(x, -y))                                                    # they show the way to the town when everything is snowed in
    for i, b in enumerate(range(170, 4400, 330)): pole((88 if i % 2 else -90)+R.uniform(-4, 4), -(b+R.uniform(-30, 30)), 34)
    G.name('grass'); blades = Many()
    for _ in range(900):
        x, b = R.choice((-1, 1))*(FREE*.8+abs(R.normal(0, 90))), R.uniform(-60, 4000)
        if fbm(np.array(x*.013), np.array(b*.018), 92) < .53: continue
        z = float(land(x, b))+.6
        for _ in range(R.integers(5, 13)): a, l = R.uniform(0, 6.3), R.uniform(3, 7.5); o = np.array((R.normal(0, 1.6), R.normal(0, 1.2), 0)); d = np.array((math.cos(a)*.35+.28, math.sin(a)*.3, 1.)); p = W(x, b, z)+o; s = np.array((.30, 0, 0)); m = p+d*l*.55; t = p+d*l+np.array((.9, 0, -.9)); blades.add([(p-s, p+s, m+s*.7), (p-s, m+s*.7, m-s*.7), (m-s*.7, m+s*.7, t)], R.uniform(.35, .8))
    blades.done(PLASTER)
MESAS = [(-1010, 6050, 170, 250), (-690, 5960, 130, 206), (-420, 6060, 150, 268), (-170, 5990, 96, 190), (60, 6080, 150, 262), (330, 5980, 128, 214), (610, 6060, 160, 280), (900, 5970, 120, 200), (1180, 6050, 170, 262),
         (-1400, 6170, 180, 196), (-1800, 6240, 190, 244), (-2230, 6330, 210, 176), (-2660, 6420, 200, 214), (1580, 6160, 170, 204), (1960, 6250, 200, 248), (2400, 6350, 210, 180), (2800, 6420, 200, 216)]      # x, b, radius, height: the table mountains Narshe leans against
PEAKS = [(-1500, 7300, 560, 620, .3), (-900, 7150, 470, 560, 1.1), (-420, 7420, 610, 640, .7), (120, 7200, 500, 560, 1.9), (560, 7400, 640, 650, .2), (1080, 7180, 480, 560, 1.4), (1560, 7340, 600, 640, .8)]          # x, b, height of the top, how far its foot reaches, how it is turned
def ledges(x, b): z = land(x, np.minimum(b, 5000))+smooth((b-4980)/620)*96; return z
def mountains():
    G.name('table mountains'); x, y = np.meshgrid(np.arange(-2900, 2901, 8.), np.arange(4980, 6600, 8.)); z0 = ledges(x, y); z = z0.copy()
    for px, pb, r, top in MESAS: dx, dy = x-px, y-pb; an = np.arctan2(dy, dx); d = np.hypot(dx, dy)+34*(fbm(np.cos(an)*3+px, np.sin(an)*3, 71, 4)-.5)+22*(fbm(x*.03, y*.03, 72)-.5); z = np.maximum(z, z0+top*(1-smooth((d-r)/44))*(1-.10*(d/r)**2)+9*(fbm(x*.03, y*.03, 73)-.5))
    q = np.stack([x, y, z], 2); gy, gx = np.gradient(z, 8.); steep = np.hypot(gx, gy)+.7*(fbm(x*.02, z*.05, 79)-.5) > 1.05; sheet(q, SNOW, ~steep[:-1, :-1], .5); sheet(q, STONE, steep[:-1, :-1], .8)
    G.name('mountains'); x, y = np.meshgrid(np.arange(-2700, 2701, 15.), np.arange(6400, 8000, 15.)); z = np.full(x.shape, 90.)+60*fbm(x*.004, y*.004, 78)
    for px, pb, top, wide, turn in PEAKS:                                                                             # straight flanks between a few sharp ridges that run down from the top
        dx, dy = x-px+60*(fbm(x*.005, y*.005, 76)-.5), (y-pb)*1.1+60*(fbm(x*.005, y*.005, 77)-.5); d = np.hypot(dx, dy); an = np.arctan2(dy, dx)+turn; rib = np.abs(((an*5/(2*math.pi)) % 1)-.5)*2; z = np.maximum(z, 90+top-(d/wide)**.92*top*(1+.42*(1-rib)*np.minimum(d/120, 1)))
    z = z+34*(fbm(x*.011, y*.011, 74, 4)-.5)*np.clip((z-110)/90, 0, 1); q = np.stack([x, y, z], 2); gy, gx = np.gradient(z, 15.); steep = np.hypot(gx, gy)+.9*(fbm(x*.009, y*.009, 79)-.5) > 1.02; sheet(q, SNOW, ~steep[:-1, :-1], .5); sheet(q, SLATE, steep[:-1, :-1], .4)
def town():                                                                                                           # Narshe, still far away: simple houses, but their lights are real
    G.name('town'); quad = lambda a, b, c, d: [(a, b, c), (a, c, d)]; lit = 0
    for row, b in enumerate(range(5130, 5760, 46)):
        x = -430+R.uniform(0, 40)
        while x < 520:
            w, d, h = R.uniform(34, 52), R.uniform(28, 34), R.uniform(24, 40); y = b+R.uniform(-7, 7); z = float(ledges(np.array(x+w/2), np.array(y))); x0, x1, y0, y1 = x, x+w, y-d/2, y+d/2; x += w+R.choice((5, 8, 26))
            if R.random() < .16 or abs(x0+w/2-40) > 330+60*math.sin(row): continue
            c = [(W(x0, y0, z-14), W(x1, y0, z-14), W(x1, y0, z+h), W(x0, y0, z+h)), (W(x1, y0, z-14), W(x1, y1, z-14), W(x1, y1, z+h), W(x1, y0, z+h)), (W(x0, y1, z-14), W(x0, y0, z-14), W(x0, y0, z+h), W(x0, y1, z+h))]; [G.add(np.array(quad(*q)), WOOD, (R.uniform(.3, .6), 0, .5)) for q in c]; o = 3.4
            if R.random() < .55: m, t = (x0+x1)/2, z+h+w*.5; G.add(np.array([(W(x0, y0, z+h), W(x1, y0, z+h), W(m, y0, t))]), WOOD, (.4, 0, .5)); roof = [(W(x0-o, y0-o, z+h-o), W(m, y0-o, t+1), W(m, y1+o, t+1), W(x0-o, y1+o, z+h-o)), (W(m, y0-o, t+1), W(x1+o, y0-o, z+h-o), W(x1+o, y1+o, z+h-o), W(m, y1+o, t+1))]
            else: m, t = (y0+y1)/2, z+h+d*.46; roof = [(W(x0-o, y0-o, z+h-o), W(x1+o, y0-o, z+h-o), W(x1+o, m, t), W(x0-o, m, t)), (W(x0-o, m, t), W(x1+o, m, t), W(x1+o, y1+o, z+h-o), W(x0-o, y1+o, z+h-o))]
            for r_ in roof: G.add(np.array(quad(*r_)), SNOW, (.6, 0, .5)), G.add(np.array(quad(*[p-(0, 0, 1.6) for p in r_])), WOOD, (.3, 0, .5))
            for k in range(2 if w < 44 else 3):
                for f in ((9,) if h < 32 else (8, 24)):
                    u = x0+(k+.5)*w/(2 if w < 44 else 3); on = R.random() < .42; lit += on; G.add(np.array(quad(W(u-2.6, y0-.6, z+f), W(u+2.6, y0-.6, z+f), W(u+2.6, y0-.6, z+f+7), W(u-2.6, y0-.6, z+f+7))), GLASS, (.85, .6, .1) if on else (.3, .5, .3))
    print('lit windows', lit); L = []
    for x, b, p in ((-210, 5200, 1.1e5), (40, 5160, 1.3e5), (270, 5220, 1.1e5), (-60, 5350, 1.2e5), (180, 5400, 1.2e5), (-280, 5420, 1.0e5), (330, 5480, 1.0e5), (30, 5540, 1.2e5), (-170, 5800, 2.0e5), (190, 5830, 2.0e5), (440, 5800, 1.6e5)): L.append((W(x, b, float(ledges(np.array(x), np.array(b)))+34), p))
    return L
def write(lights, moon, moon_power, sky_power):
    t, k, s, o = G.all(); n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); ln = np.linalg.norm(n, axis=1); c = t.mean(1); snowy = (k == SNOW) & (n[:, 2] < 0) & np.isin(o, [G.names.index(q) for q in ('floor', 'fields', 'far fields', 'last field', 'table mountains', 'mountains')]); n[snowy] *= -1
    ground = np.isin(o, [G.names.index(q) for q in ('table mountains', 'mountains')]) & (n[:, 2] < 0); n[ground] *= -1; ok = np.zeros(len(t), bool)
    for y in np.r_[np.arange(-260, WAY, 260), WAY]:                                                                   # what turns its back on every place the camera comes to is left out, and what has gone past
        for h in (80, 160): e = W(0, y, .02*y+h); w = c-e; ok |= ((n*w).sum(1) < 0) & (w[:, 1] > -30) & (np.abs(w[:, 0]) < np.maximum(w[:, 1], 0)*.56+160)
    ok &= ln > 1e-6; t, k, s, o, ln = t[ok], k[ok], s[ok], o[ok], ln[ok]; n = n[ok]/ln[:, None]; rec = np.empty(len(t)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = t.reshape(-1, 3); N = np.repeat(n, 3, 0); soft = k == SNOW; q = np.repeat(soft, 3)      # snow is soft: its triangles share their corners' directions
    _, same = np.unique(np.round(rec['p'][q].astype(float)*50).astype(np.int64) @ np.array((1, 1 << 21, 1 << 42)), return_inverse=True); size = np.repeat(ln[soft], 3); v = np.column_stack([np.bincount(same, N[q][:, i]*size) for i in range(3)]); v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]; v = v[same]; N[q] = np.where(((v*N[q]).sum(1) > .35)[:, None], v, N[q])
    rec['n'] = np.column_stack([N*127, np.repeat(k, 3)]).round().astype('i1'); rec['s'] = np.repeat(np.column_stack([np.clip(s, 0, 1)*255, np.full(len(t), 255)]).round().astype('u1'), 3, 0)
    with open(out+'/march.world', 'wb') as f:
        f.write(b'F6W2'+struct.pack('<4i', len(rec), len(lights), 1024, 1024)+struct.pack('<8f', 0, 0, PITCH, FOV, TALL, 0, 0, CLEAR)); [f.write(struct.pack('<4f', *p, w)) for p, w in lights]; f.write(struct.pack('<8f', 0, 0, 900, 0, 0, 0, 0, .01)); f.write(struct.pack('<5f', *unit(moon), moon_power, sky_power)); f.write(rec.tobytes())
    print('EXPORT triangles', len(t), 'lamps', len(lights), 'MB', round(len(rec)*20/1e6, 1), {q: int((o == i).sum()) for i, q in enumerate(G.names)})
reseed(72); rocks(); snow(); wilds.know(dict(snow_line=__import__('battle_field').snow_line)); growth(); mountains(); lights = town(); G.name('rocks'); [G.add(a, b, c) for a, b, c in zip(BIG.t, BIG.k, BIG.s)]; write(lights, (-.74, -.30, .42), .098, .072)
