"""What stands in the rooms of the Returners' hideout (maps 67 to 72, see hide_ground.py): the brown rock and the old timber of koltscave_parts.py, and everything people need who have lived in hiding for years: crates and sacks, tables, beds, books, a map for the council, fire in bowls of iron.
mine_scene.py loads this for all of them.  In these rooms wood is drawn as finely as in the houses, see LAIR in native/world.hlsl.  Material 15 is water here, so what is green in a house is blue."""
import koltscave_parts as C
from koltscave_parts import *
import haven_kit as K, furniture as U, room_kit as H
from haven_kit import At, Face, north, turned
from mine_place import *                                                      # the plan of the room has the last word about its names
BLUE, RED, BRICK, LINEN = SLATE, H.RED, H.BRICK, H.LINEN
for m in (K, U, H): m.GREEN = BLUE
def know(g): C.know(g); globals().update({k: v for k, v in g.items() if k not in globals()}); globals()['stairs'] = g['stairs']; C.stairs = flight

# ---- ways
def flight(c, a, b, zt, zb, foot=COBBLE):                                                                              # stairs of wood, or cut from the rock
    if [q[:3] for q in STAIRS].index((c, a, b)) not in STONY: return stairs(c, a, b, zt, zb, foot=foot)
    n = max(2, round((zt-zb)/4.4)); stone_steps(X(c)+8, a, b+.8, zt, zb, n, 8.8); boxes(P(X(c)+8, a-1.2, zt-1.4), I3, (8.6, 1.6, 1.5), COBBLE, .5, .6)
class Indoors(C.Down):                                                                                                # a way down to another room: what shines up from there is its fire, not the day
    def build(s): super().build(); lamps.append((P(s.x, s.gate+20, s.zz(s.gate+20)+20), 2.6e4)); return []
for n in INDOORS: C.WAYS[n] = Indoors(n)
def opening(n, seed):                                                                                                 # to another room: the same old timber as outside, and behind it the light of the next fire
    x, y, _, w, h, deep = MOUTHS[n]; z = float(mouth_z(n, y)); G.name('mouths'); C.frame(x, y, z, w/2, h, [-3.5, -25.]); C.bore(x, y, z, w/2+3.5, h+2, deep, seed, False); C.snug(x, y, z, w/2, h, 99, lambda a, b: float(at('allways', a, b)), group='mouth rock', keep=10); lamps.append((P(x+(w*.3 if seed % 2 else -w*.3), y-deep+8, z+h*.42), 3.4e3))      # deep inside: dark at the timber, warm at the far end
def flank(s, x, y, z, w, h):                                                                                          # the rock beside a door comes forward as far as its frame, so that there is no hollow next to it
    for u in (0., 7.5, 15., 22.5):
        if min(float(at('allways', x+s*(w+u+a), y-b)) for a in (0, 6, 12) for b in (0, 8)) < 9: return                 # somebody can stand there
        z0 = -4.-R.uniform(0, 3)
        while z0 < h-3:
            t, k, q = C.FAMILIES[0][1][R.integers(0, 16)]; tall = R.uniform(10, 15); r = R.uniform(5.2, 6.4); c = Pile(); c.put((t*(1, .8, tall/r/C.FAMILIES[0][0]), k, q), P(x, y, z+z0), r, .07); v = c.t[0]
            v[..., 0] += s*(w-.6+u-((v[..., 0]-(x-OX))*s).min()); v[..., 1] += OY-y+R.uniform(-.6, .9)-v[..., 1].min(); G.add(v, c.k[0], c.s[0]); z0 += tall*.8
def door(i, n, x, y):                                                                                                 # a door of thick boards in a frame of oak, let into the rock.  The game opens it
    yb = y-4.; z = float(mouth_z(n, y-3)); w = WIDTH; h = 32.4; G.name('doors'); f = north(x-w/2-.2, x+w/2+.2, yb, z); K.doorway(f, 0, w+.4, h+.4); C.bore(x, yb+2, z, w/2+4, h+5, MOUTHS[n][5]-4, 5+i, True)
    G.name('leaf'); G.part = LEAF-i; K.leaf((x-w/2+.1, y-5.6), 0., w-.2, h, z); G.part = 0; C.snug(x, yb+2.4, z, w/2+2.1, 40.5, 99, lambda a, b: float(at('allways', a, b)), group='mouth rock', keep=10); [flank(s, x, yb, z, w/2+2.1, 42.) for s in (-1, 1)]

# ---- floors and light
def floor_at(x, y): return float(ground(region(int(x//16)+COL, int(y//16)), x, y)) if any(a < x < c and b < y < d for a, b, c, d, _ in BOARDS) else here(x, y)      # on the boards, not on the stone under them
def deck(x0, y0, x1, y1, z, edges='ws'):                                                                                          # boards on joists, a squared beam along every edge one can see
    G.name('boards'); K.planks(x0+1.2*('w' in edges), y0, x1, y1-1.2*('s' in edges), z); 'w' in edges and beam(P(x0+.6, y0, z-1.6), P(x0+.6, y1, z-1.6), 2.4, 3.3, tone=.35); 's' in edges and beam(P(x0, y1-.6, z-1.6), P(x1, y1-.6, z-1.6), 2.4, 3.3, tone=.35)
def fire_bowl(x, y, h, power):                                                                                        # a dish of iron on an arm that goes deep into the rock
    z = here(x, y+16)+h; G.name('fire bowls'); c = P(x, y, z); beam(P(x, y-26, z-1.2), P(x, y+.5, z-1.2), 1.9, 2.2, IRON, tone=.55); beam(P(x, y-13, z-11), P(x, y-1.5, z-2.4), 1.5, 1.7, IRON, tone=.5)
    lathe(c, [(0, -.6), (2.2, -.5), (4.6, .6), (6.1, 2.3), (6.7, 4.2), (6.9, 4.3), (6.9, 5.), (6.2, 5.), (5.4, 3.), (3.6, 1.8), (0, 1.5)], IRON, 24, tone=.75); [boxes(c+(math.cos(t)*6.9, math.sin(t)*6.9, 4.6), turned(t), (.5, .7, .9), IRON, .15, .9) for t in np.arange(8)*.785]
    for a in np.arange(9)*.7: COAL.put(BARE[R.integers(0, len(BARE))], c+(math.cos(a)*3.9, math.sin(a)*3.9, 1.9), R.uniform(1.1, 1.8), .8, IRON)
    flames(c, 2.6, power)

# ---- cloth
def lattice(u, v, W, H_, mid=0.):                                                                                      # the cloth of this house: ochre, a net of red brown threads, a plain hem; mid: how wide the strip along its middle is
    e = np.minimum(W/2-np.abs(u), H_/2-np.abs(v)); k = np.full(u.shape, PAINT); t = np.full(u.shape, .02); a = np.abs(((u+v)/6.4) % 1-.5); b = np.abs(((u-v)/6.4) % 1-.5); n = (a < .075) | (b < .075); k[n] = BRICK; t[n] = .75; n = (a < .11) & (b < .11); k[n] = RED; t[n] = .5
    n = (e < 2.4) | (np.abs(u) < mid) & (e > 7); k[n] = PAINT; t[n] = .22; n = (np.abs(e-2.8) < .45) | (np.abs(np.abs(u)-mid) < .45) & (e > 7); k[n] = BRICK; t[n] = .6; return k, t
def cloth(x0, y0, x1, y1, z, drops=(4.5, 4.5, 4.5, 4.5), mid=0., fringe=False):                                          # lies on a table and hangs down: west, north, east, south
    H.rug(x0, y0, x1, y1, z, lambda u, v, W, H_: lattice(u, v, W, H_, mid), .8)
    for side, d in zip('wnes', drops):
        if not d: continue
        L = x1-x0 if side in 'ns' else y1-y0; gu, gv = np.linspace(0, L, int(L/.8)+1), np.linspace(0, 1, 7); u, v = np.meshgrid(gu, gv); o = .25+.9*v**.7+.55*v*np.sin(u*.55+2*np.sin(u*.13)); h = z+.35-v*d*(1+.05*np.sin(u*.31)); q = {'s': (x0+u, y1+o), 'n': (x1-u, y0-o), 'w': (x0-o, y0+u), 'e': (x1+o, y1-u)}[side]
        q = np.stack([q[0]-OX, OY-q[1], h], 2); a, b, c, e = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; t = np.concatenate([np.stack([a, e, c], 2).reshape(-1, 3, 3), np.stack([a, c, b], 2).reshape(-1, 3, 3)]); uu, vv = (u[:-1, :-1]+u[1:, 1:])/2, (v[:-1, :-1]+v[1:, 1:])/2; k, tone = lattice(uu-L/2, 30-vv*d*1.2, L, 60.); k = np.asarray(k, np.uint8).ravel(); s = np.column_stack([(tone+R.uniform(-.1, .1, tone.shape)).ravel(), np.zeros(k.size), R.random(k.size)]); G.add(t, np.r_[k, k], np.r_[s, s])
        if fringe: n = int(L/1.2); g = (np.arange(n)+.5)*L/n; w = np.interp(g, gu, o[-1]); p = {'s': lambda i: P(x0+g[i], y1+w[i], 0), 'n': lambda i: P(x1-g[i], y0-w[i], 0), 'w': lambda i: P(x0-w[i], y0+g[i], 0), 'e': lambda i: P(x1+w[i], y1-g[i], 0)}[side]; boxes(np.array([p(i)+(0, 0, z+.35-d-1.2) for i in range(n)]), I3, (.3, .3, 1.3), BRICK, .08, None, .3)
def parchment(x, y, z, w, h, turn, seed=3):                                                                             # a map of the land: coast, mountains, ways, the corners curl up
    a = turned(turn); nx, ny = int(w/.55), int(h/.55); u, v = np.meshgrid(np.linspace(-w/2, w/2, nx+1), np.linspace(-h/2, h/2, ny+1)); e = np.maximum(np.abs(u)/(w/2), np.abs(v)/(h/2)); up = .22+1.6*np.clip(np.abs(u)/(w/2)*np.abs(v)/(h/2)-.72, 0, 1)*3; c = P(x, y, z); q = c+u[..., None]*a[0]+v[..., None]*a[1]+up[..., None]*a[2]
    A, B_, D, E = q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]; t = np.concatenate([np.stack([A, B_, D], 2).reshape(-1, 3, 3), np.stack([A, D, E], 2).reshape(-1, 3, 3)]); uu, vv = (u[:-1, :-1]+u[1:, 1:])/2, (v[:-1, :-1]+v[1:, 1:])/2; f = fbm(uu*.13+seed*7, vv*.13+seed, 500); k = np.full(uu.shape, LINEN); s = np.full(uu.shape, .62); land = f > .5; k[land] = PAINT; s[land] = .55; n = np.abs(f-.5) < .018; k[n] = WOOD; s[n] = .2; g = fbm(uu*.5+seed, vv*.5, 520); n = land & (f > .56) & (g > .60); k[n] = WOOD; s[n] = .55
    n = (np.abs(vv-3*np.sin(uu*.3)) < .3) & (np.floor(uu/1.2) % 2 == 0) & land; k[n] = RED; s[n] = .9; n = np.maximum(np.abs(uu)-w/2, np.abs(vv)-h/2) > -1; k[n] = LINEN; s[n] = .35; k = k.astype(np.uint8).ravel(); s = np.column_stack([s.ravel(), np.zeros(k.size), R.random(k.size)]); G.add(t, np.r_[k, k], np.r_[s, s])
def letters(x, y, z, n=3): [boxes(P(x+R.uniform(-1.6, 1.6), y+R.uniform(-1.4, 1.4), z+.12+.16*i), turned(R.uniform(-.6, .6)), (2.1, 2.9, .07), LINEN, .02, R.uniform(.5, .95)) for i in range(n)]
def scroll(x, y, z, turn, l=7.): d = np.array((math.cos(turn), math.sin(turn), 0.)); lathe(P(x, y, z+.9)-d*l/2, [(0, 0), (.35, .05), (.85, .1), (.85, l-.1), (.35, l-.05), (0, l)], LINEN, 10, d, .6); lathe(P(x, y, z+.9)-d*.5, [(.86, 0), (1., .1), (1., .9), (.86, 1.)], RED, 10, d, .6)

# ---- furniture, by the names the plans use
EAST, WEST, SOUTH, NORTH = math.pi/2, -math.pi/2, 0., math.pi
def chair(x, y, z, way): G.name('chairs'); U.chair(x, y, z, {'e': EAST, 'w': WEST, 's': SOUTH, 'n': NORTH}[way], BLUE, 23.)
def crates(x, y, z, n, turn=0., w=13.6):                                                                              # n high: boards with gaps between them, tin on the corners
    G.name('crates')
    for i in range(n): K.open_crate(x+(R.uniform(-.8, .8) if i else 0), y-(.6 if i else 0), z+i*8.5, w-.9*i, min(w*.82, 11.2)-.7*i, 8.4, turn*(1-2.6*i))
def coffer(x, y, z):                                                                                                  # a strong box for what nobody may find: a pale rim with studs, slats over red iron
    G.name('coffers'); a = At(x, y, z); W, D, H_ = 13.8, 10.6, 11.2
    a.box(-W/2+.6, W/2-.6, -D/2+.6, D/2-.6, .4, H_-1., RED, .2, .12); [a.box(s*(W/2-.9)-.9, s*(W/2-.9)+.9, t*(D/2-.9)-.9, t*(D/2-.9)+.9, 0, H_-.6, IRON, .25, .8) for s in (-1, 1) for t in (-1, 1)]; [a.box(-W/2+1.6, W/2-1.6, -D/2+.1, -D/2+.8, v, v+1.1, WOOD, .2, .25) for v in (2.2, 4.4, 6.6)]; a.box(-W/2, W/2, -D/2, D/2, H_-2.6, H_-1.1, IRON, .25, .7)
    for s in (-1, 1): a.box(-W/2, W/2, s*(D/2-.9)-.9, s*(D/2-.9)+.9, H_-1.2, H_+.2, PLASTER, .3, .75); a.box(s*(W/2-1.)-1., s*(W/2-1.)+1., -D/2+1.8, D/2-1.8, H_-1.2, H_+.2, PLASTER, .3, .7)
    for i in range(5): u = -W/2+2+(i+.5)*(W-4)/5; a.box(u-.75, u+.75, -D/2+1.8, D/2-1.8, H_-1.2, H_-.2, WOOD, .22, R.uniform(.8, 1.))
    for u in np.linspace(-W/2+.9, W/2-.9, 6): [lathe(a.p(u, s*(D/2-.9), H_+.1), [(.42, 0), (.3, .35), (0, .42)], IRON, 8, tone=.9) for s in (-1, 1)]
    lathe(a.p(0, -D/2-.2, 5.6), [(0, 0), (1.3, 0), (1.3, .5), (.7, .8), (0, .8)], BRASS, 14, (0, -1, 0), .8)
def pot(x, y, z, s=1.05): G.name('pots'); U.pot(x, y, z, s)
def tub(x, y, z): G.name('pots'); K.pail(x, y, z, 5.6, 9.6, False)
def sacks(x, y, z, n=2): G.name('sacks'); [K.sack(x+u, y+v, z, s) for u, v, s in ((0, 0, 4.6), (8.2, 1.2, 4.1), (3.8, 6.4, 3.9))[:n]]
def casks(x, y, z): G.name('barrels'); U.cask(x, y, z)
def armour(x, y, z): G.name('armour'); U.suit_of_armour(x, y, z)
def round_(x, y, z, laid=1): G.name('tables'); U.table(x, y, z, 6.3, 11.6, laid=laid)
def supplies(x, y, z):                                                                                                # what a hidden house needs for a winter
    G.name('crates'); K.open_crate(x-11, y+6, z, 14, 11, 8.4, .08); K.open_crate(x+5, y+9, z, 13, 10.5, 8.4, -.1); K.open_crate(x-10.5, y+6.5, z+8.5, 12.4, 10, 8, -.14); G.name('barrels'); U.cask(x+17, y-1.5, z); G.name('sacks'); K.sack(x+1, y-3, z, 4.4); K.sack(x-7.5, y-5.5, z, 4.)
def council(x, y, z):                                                                                                  # a long table of boards under a woven cloth, with the map of the land on it, and the lamp by which they plan
    w, l, h = 25., 55., 12.; G.name('council table')
    for t in (-1, 0, 1): [beam(P(x+s*(w/2-4.2), y+t*(l/2-6), z), P(x+s*(w/2-3.6), y+t*(l/2-6), z+h-1.4), 2.2, 2.2, tone=.45) for s in (-1, 1)]; beam(P(x-w/2+2.6, y+t*(l/2-6), z+h-2.4), P(x+w/2-2.6, y+t*(l/2-6), z+h-2.4), 1.9, 2.2, tone=.4); beam(P(x-w/2+4.5, y+t*(l/2-6), z+3.4), P(x+w/2-4.5, y+t*(l/2-6), z+3.4), 1.4, 1.8, tone=.35)
    beam(P(x, y-l/2+5, z+3.4), P(x, y+l/2-5, z+3.4), 1.6, 2., tone=.35); k = 5; [boxes(P(x-w/2+(i+.5)*w/k, y, z+h-.75), I3, (w/k/2-.07, l/2, .7), WOOD, .2, R.uniform(.5, .85)) for i in range(k)]
    cloth(x-w/2-.1, y-l/2-.1, x+w/2+.1, y+l/2+.1, z+h, (3.4, 3.4, 3.4, 5.2), 2.6, True); t = z+h+.75; G.name('papers'); parchment(x+.5, y+3., t, 21., 16., .07); letters(x-7, y-15, t, 4); scroll(x+6.5, y-10.5, t, .5); scroll(x+7.5, y-8.6, t, .25, 6.); scroll(x-6., y+17.5, t, -.3)
    p = Pile(); [p.put(BARE[j], P(x+2.4+d, y-23.4+e, t+.8), r, 1.2, LINEN) for j, d, e, r in ((3, 0, 0, 1.5), (9, .5, .5, 1.25))]; [G.add(*q) for q in zip(p.t, p.k, p.s)]      # somebody has crumpled up a letter: one can read it there
    G.name('council table'); U.ink(P(x-3.2, y-17, t)); U.book(P(x+6.5, y-20, t), .35, .9); U.mug(P(x-8.6, y+12.6, t)); U.mug(P(x+9., y-1.5-4, t)); U.mug(P(x+8.6, y+20, t)); U.candle(P(x-8.5, y-5.5, t), 3.4, .6); H.oil_lamp(P(x+.5, y-9.5, t), 1.4e4, .95, 6.)
def wall_desk(x, y, z):                                                                                                # along the rock: what they have written down and what they still have to read
    w, l, h = 14., 58., 12.; G.name('wall desk'); [beam(P(x+s*(w/2-1.6), y+t, z), P(x+s*(w/2-1.6), y+t, z+h-1.4), 2., 2., tone=.45) for s in (-1, 1) for t in (-l/2+3, 0, l/2-3)]; [beam(P(x+s*(w/2-1.6), y-l/2+2, z+h-2.3), P(x+s*(w/2-1.6), y+l/2-2, z+h-2.3), 1.3, 2., tone=.4) for s in (-1, 1)]; [boxes(P(x-w/2+(i+.5)*w/3, y, z+h-.75), I3, (w/6-.07, l/2, .7), WOOD, .2, R.uniform(.5, .85)) for i in range(3)]
    cloth(x-w/2-.1, y-l/2-.1, x+w/2+.1, y+l/2+.1, z+h, (4.2, 0, 0, 4.2)); t = z+h+.75; G.name('papers'); letters(x-2, y+17, t, 5); scroll(x+2., y+8, t, 1.2); scroll(x+3.6, y+5, t, 1.45, 6.5); scroll(x+1.6, y+3.4, t, 1.1, 6.5); letters(x-2, y-2, t, 3)
    G.name('wall desk'); U.ink(P(x-.5, y+22.5, t)); U.book(P(x-1.6, y+11, t), math.pi/2, .95)
    for i, (k, s) in enumerate(((RED, .5), (WOOD, .6), (BLUE, .6), (BRICK, .7), (PAINT, .3))): boxes(P(x+1+R.uniform(-.5, .5), y-11, t+.75+i*1.45), turned(R.uniform(-.25, .25)), (2.9, 3.9, .68), k, .15, s)      # a pile of books
    U.jug(x+1.5, y-20, t, .62) if hasattr(U, 'jug') else K.jug(x+1.5, y-20, t, .62); U.mug(P(x-2, y-16, t))
def corner(x0, y0, z, x1, y1):                                                                                         # a counter around a corner, with the cloth of the house
    G.name('counter'); t = K.counter([(x1, y0), (x0, y0), (x0, y1)], z, 13.2, 9.6, 11., IRON); G.name('counter cloth'); cloth(x0+5.6, y0-5.4, x1-.6, y0+5.4, t-.35, (0, 3.6, 0, 3.6)); cloth(x0-5.4, y0-5.4, x0+5.4, y1-.4, t-.3, (3.6, 3.6, 0, 0)); G.name('goods'); return t+.45
def desk(x0, y0, z, x1, y1):                                                                                          # where the one who keeps the beds sits up at night: the book of guests, the keys, his lamp
    t = corner(x0, y0, z, x1, y1); U.book(P(x0+13, y0, t), .1, 1.1); U.ink(P(x0+18.5, y0-2.4, t)); letters(x0+24, y0+.5, t, 3); H.oil_lamp(P(x0-.5, y0+1.5, t), 2.3e4, .95, 7.); U.mug(P(x0+1.5, y0+15, t)); K.jug(x0-1, y0+23, t, .62); U.candle(P(x0+30.5, y0-1, t), 2.8, .6)
    lathe(P(x0+.5, y0+36, t), [(0, 0), (2.5, 0), (2.5, .5), (2.1, .6), (1.9, 1.7), (1.1, 2.5), (.3, 2.7), (.35, 3.3), (0, 3.4)], BRASS, 18, tone=.8)
    for i in range(3): a = P(x0-2.5+i*2.1, y0+30.4, t+.35); lathe(a, [(.5, 0), (.95, 0), (.95, .35), (.5, .35)], BRASS, 10, tone=.9); beam(a+(0, -.8, .15), a+(.2, -3.3, .15), .4, .35, BRASS, tone=.8)
def shop(x0, y0, z, x1, y1):                                                                                          # what one can get here
    t = corner(x0, y0, z, x1, y1)
    for u, s, k in ((9, 1.3, BLUE), (12.4, 1.1, RED), (15.4, 1.25, BLUE), (18.6, 1.05, BRICK)): U.bottle(P(x0+u, y0-1.5-(u % 3)*.4, t), s, k, .7)
    boxes(P(x0+31, y0-1, t+1.6), turned(.12), (4.6, 3.1, 1.6), WOOD, .3, .7); [lathe(P(x0+28.6+i*2.3, y0-1.4+(i % 2)*1.6, t+3.2), [(0, 0), (1.05, .1), (1.3, 1.), (.9, 1.9), (0, 2.1)], (RED, PAINT)[i % 2], 10, tone=.6) for i in range(3)]; K.jug(x0+43, y0+.5, t, .7); letters(x0+52, y0+1, t, 2); K.sack(x0, y0+17, t, 2.6); U.candle(P(x0-.5, y0+30, t), 3.2, .6)
    lathe(P(x0+1.5, y0+24, t), [(0, 0), (2.6, 0), (2.7, .4), (.6, 1.), (.5, 5.2), (0, 5.4)], BRASS, 16, tone=.7); beam(P(x0-3.6, y0+24, t+5.), P(x0+6.6, y0+24, t+5.3), .5, .6, BRASS, tone=.8); [lathe(P(x0+1.5+s*4.9, y0+24, t+2.+s*.15), [(0, .1), (1.9, .5), (2.1, .9), (1.8, .8), (0, .4)], BRASS, 14, tone=.8) for s in (-1, 1)]; [beam(P(x0+1.5+s*4.9+q, y0+24, t+2.8), P(x0+1.5+s*4.9, y0+24, t+5.1), .18, .18, BRASS, tone=.6) for s in (-1, 1) for q in (-1.8, 1.8)]      # a pair of scales
def reading_table(x, y, z):                                                                                            # where their leader sits half the night
    round_(x, y, z, 0); t = z+11.65; H.oil_lamp(P(x+1.8, y-2.2, t), 1.9e4, .9, 6.); U.book(P(x-1.4, y+2.1, t), .25, 1.); U.ink(P(x+4.4, y+1.4, t)); letters(x-3.6, y-2.6, t, 3)
def bookcase(x0, y, z, x1): G.name('bookcases'); H.bookcase(north(x0, x1, y-9., z), .8, x1-x0-.8, 38., 8.4, 5)
def scrolls(x, y, z):                                                                                                 # maps and letters that stand in a basket of wood
    G.name('papers'); K.pail(x, y, z, 4.4, 8., False)
    for i in range(7): a = i*.9; b = P(x+math.cos(a)*2.1, y+math.sin(a)*1.9, z+1.6); d = unit((math.cos(a)*.16, -math.sin(a)*.12, 1.)); l = R.uniform(10, 14.5); lathe(b, [(0, 0), (.95, 0), (.95, l), (.5, l), (.45, l-.8), (0, l-.9)], LINEN, 10, d, R.uniform(.45, .9))
def storm_lamp(x, y, z, up, power): G.name('lantern'); U.storm_lantern(P(x, y, z+up)); lamps.append((P(x, y+7, z+up+9), power))
# ---- the river and what lies on it
def water(x0, y0, x1, y1, z, deep):                                                                                    # one closed body: its upper side is what one sees, its lower side lies under the bed
    st = 2.; gx, gy = np.meshgrid(np.arange(x0, x1+.1, st), np.arange(y0, y1+.1, st)); a = np.stack([gx-OX, OY-gy, np.full(gx.shape, z)], 2); b = a-(0, 0, deep); T = []; G.name('water')
    def quad(p, q, r, s): T.extend([np.stack([p, q, r], -2).reshape(-1, 3, 3), np.stack([p, r, s], -2).reshape(-1, 3, 3)])
    quad(a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]); quad(b[:-1, 1:], b[1:, 1:], b[1:, :-1], b[:-1, :-1])
    for u, l in ((a[0], b[0]), (a[-1][::-1], b[-1][::-1]), (a[::-1, 0], b[::-1, 0]), (a[:, -1], b[:, -1])): quad(u[:-1], u[1:], l[1:], l[:-1])
    G.add(np.concatenate(T), WATERY, (.1, 0, .4))
def jetty(x0, y0, z, x1, y1):                                                                                         # old boards on piles that stand in the river
    G.name('jetty'); w = x1-x0; cx = (x0+x1)/2; y = y0
    while y < y1-1: d = min(R.uniform(3.6, 4.9), y1-y); boxes(P(cx+R.uniform(-.4, .4), y+d/2, -.75+R.uniform(-.12, .05)), turned(R.uniform(-.025, .025)), (w/2+R.uniform(-.2, .9), d/2-.14, .7), WOOD, .2, R.uniform(.35, .85)); y += d
    for s in (-1, 1): beam(P(cx+s*(w/2-2.2), y0-2, -3.1), P(cx+s*(w/2-2.2), y1-1, -3.1), 2.2, 3.2, tone=.3)
    for i, v in enumerate((y0+19, y1-3.5)): beam(P(cx-w/2-1.4, v, -5.6), P(cx+w/2+1.4, v, -5.6), 2., 2.4, tone=.35); [C.log(P(cx+s*(w/2+1.2), v, -34), P(cx+s*(w/2+.7), v, 5.5+R.uniform(-.5, 1.5)), 1.75, R.uniform(.2, .5)) for s in (-1, 1)]
    a = P(cx+w/2+.9, y1-3.5, 2.); C.coil(a, np.array((0, 0, 1.)), 1.95, 4); globals()['MOOR'] = a
def raft(x, y, z):                                                                                                    # trunks tied side by side, big enough for a handful of people, with a pole to push it off
    G.name('raft'); z = LEVEL; n = 7; l = 44.
    for i in range(n): u = (i-(n-1)/2)*4.5; e = R.uniform(-2., 2.); C.log(P(x+u, y+l/2+e, z+.5), P(x+u+R.uniform(-.4, .4), y-l/2+e, z+.5), 2.3, R.uniform(.25, .7))
    for v in (-l/2+6, 0, l/2-6): beam(P(x-n*2.25-.6, y+v, z+3.3), P(x+n*2.25+.6, y+v, z+3.3), 2., 1.8, tone=.4); [boxes(P(x+(i-(n-1)/2)*4.5, y+v, z+4.35), I3, (.5, 1.5, .32), PLASTER, .12, .5) for i in range(n)]
    C.log(P(x+9.5, y+20, z+4.9), P(x+11.5, y-24, z+5.3), .8, .8); G.name('jetty'); rope(MOOR, P(x-n*2.25, y+l/2-7, z+3.6), 2.5); G.name('raft'); crate_at(x-5, y-13.5, z+4.3, 9, 7.5, 6.5, .12); K.sack(x+4, y-13.5, z+4.3, 3.6)
def coil_of_rope(x, y, z): G.name('sacks'); rope_coil(x, y)
def lantern_post(x, y, z, power): G.name('posts'); a, b = P(x, y, -34), P(x+.4, y, 31); C.log(a, b, 1.6, .4); C.log(P(x-3, y+.3, 27.6), P(x+8.5, y+.3, 28.4), 1., .5); C.log(P(x, y, 21.5), P(x+5, y, 27.2), .75, .3); C.coil(P(x+.3, y, 26.4), np.array((0, 0, 1.)), 1.9, 4); hang(P(x+6.8, y+.3, 20.2), power, 3.8)
PUT = {'chair': chair, 'crates': crates, 'coffer': coffer, 'pot': pot, 'tub': tub, 'sacks': sacks, 'casks': casks, 'reading table': reading_table, 'bookcase': bookcase, 'scrolls': scrolls, 'storm lamp': storm_lamp, 'jetty': jetty, 'raft': raft, 'coil': coil_of_rope, 'lantern post': lantern_post, 'armour': armour, 'round': round_, 'supplies': supplies, 'council': council, 'wall desk': wall_desk, 'shop': shop, 'desk': desk}
ROOM = {'chair': (6, 6), 'crates': (8, 7), 'coffer': (8, 7), 'pot': (6.5, 6.5), 'tub': (7, 7), 'sacks': (9, 8), 'casks': (7, 7), 'reading table': (8, 8), 'scrolls': (5, 5), 'coil': (5, 5), 'armour': (9, 8), 'round': (8, 8), 'supplies': (21, 15), 'council': (15, 30), 'wall desk': (9, 31)}                       # so much of the floor each of them takes, to every side

def things():
    for (a, b, c, d, f), e in zip(BOARDS, EDGES): deck(a, b, c, d, float(ground(f, (a+c)/2, (b+d)/2)), e)
    if LEVEL is not None: water(NOOK[0][0], NOOK[0][1]-20, NOOK[0][2], NOOK[0][3]+44, LEVEL, 34.)
    for i, n in enumerate(INNER): opening(n, 21+i)
    for i, q in enumerate(DOORS): door(i, *q)
    for x, y, h, power in FIRES: fire_bowl(x, y, h, power)
    for i, (x, y, z) in enumerate(BEDS): G.name('bed %d' % (i+1)); b = (x-1.2, y-20.2, x+17.2, y+15.6, z); H.bed(*b, 2*i+1); H.tucked(*b, 2*i+2)
    for i, (c, r) in enumerate(CRATED): G.name('chest %d' % (i+1)); x, y = X(c)+8, Y(r)+7; strongbox(x, y, floor_at(x, y), KNOBS+2*i+1, KNOBS+2*i+2)
    for n, x, y, *q in FURNITURE:                                                                                     # what reaches from one corner to another has both of them in tiles
        if n in ('shop', 'desk', 'jetty'): q = [X(q[0]), V(q[1])]
        elif n == 'bookcase': q = [X(q[0])]
        PUT[n](x, y, floor_at(x, y), *q)
    C.CHESTS = []; C.things(); lamps.extend((P(x, y, z), w) for x, y, z, w in SKY)
SOLID = C.SOLID+[(x-ROOM[n][0], y-ROOM[n][1], x+ROOM[n][0], y+ROOM[n][1]) for n, x, y, *_ in FURNITURE if n in ROOM]
_goods = ('chairs', 'crates', 'coffers', 'pots', 'sacks', 'barrels', 'armour', 'tables', 'council table', 'papers', 'wall desk', 'counter', 'counter cloth', 'goods', 'bookcases', 'jetty', 'raft', 'posts', 'lantern', *('bed %d' % (i+1) for i in range(len(BEDS))), *('chest %d' % (i+1) for i in range(len(CRATED))), 'fire bowls', 'fire', 'coal')
MATES = C.MATES+[{a, 'boards'} for a in _goods+C._rock+('mouths', 'doors', 'way out', *('stairs %d' % (i+1) for i in range(len(STAIRS))))]+[{'doors', 'leaf'}, {'doors', 'mouth rock'}, {'doors', 'rocks'}, {'leaf', 'mouth rock'}, {'doors', 'floor'}, {'fire bowls', 'fire'}, {'fire bowls', 'coal'}, {'fire', 'coal'}, {'fire bowls', 'footing'}, {'council table', 'papers'}, {'wall desk', 'papers'}, {'counter', 'counter cloth'}, {'goods', 'counter cloth'}]+[{'fire bowls', n} for n in C._rock]
MATES += [{a, 'water'} for a in _goods+C._rock+('boards',)]+[{'jetty', 'raft'}, {'jetty', 'posts'}, {'stairs 2', 'doors'}, {'stairs 3', 'doors'}]
MOVES, EASY = {'leaf', 'water'}, C.EASY | {'boards', 'fire bowls', 'water'}
RIME = -3.-((LEVEL+100)/1000. if LEVEL is not None else 0.)                                                            # the same rock, but people live here: see LAIR in native/world.hlsl
COLD = 2*len([n for n in OUTS if n not in INDOORS])+bool(BEAM)+len(SKY)
