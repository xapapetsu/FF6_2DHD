"""Joins the sections of Figaro Castle and the desert around it into the .world files of map 21 and of map 587, where it dives, and writes how high people stand there and which doors move.  castle_write.py <work folder> <out folder>      See castle_build.sh"""
import math, numpy as np, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import castle_levels as C
work, dst = sys.argv[1:3]; OX = OY = 512; PITCH, FOV, TALL = 42, 24, 240; SUN, SUNPOWER, SKYPOWER = (-.66, -.46, .60), 1.0, .34; SHADOW = (428, 340, 55, 421); FAR = 4200      # the middle of the castle, how far the shadows reach, and how far the dunes go on
unit = lambda v: np.asarray(v, float)/np.linalg.norm(v); SAND, GLASS = 5, 4

# ---- where people stand: columns are tiles, along the way north it is exact to the pixel
gx, gy = np.meshgrid(np.arange(64)*16+8., np.arange(1024)+.5, indexing='ij'); off = np.array([[C.north(c*16+8, j+.5) for j in range(1024)] for c in range(64)]); lie = C.ground(gx, gy-off)
low, up = [np.array([[C.floor_at(c*16+8, j+.5, u, lie[c, j]) for j in range(1024)] for c in range(64)]) for u in (False, True)]; back = [np.array([[off[c, j] if C.floor_at(c*16+8, j+.5, u, -999.) == -999 else 0. for j in range(1024)] for c in range(64)]) for u in (False, True)]
m = C.sand(gx, gy); bare = [m[0]-m[1]]*2                                                                             # and when the castle is gone
def heights(name, shift, rows, *tables):                                                                               # how high, and how far to the north (see src/Heights.cs)
    with open(f'{dst}/{name}.heights', 'wb') as f:
        f.write(b'F6H%d'%len(tables)+struct.pack('<2i', 64, rows))
        for t in tables: f.write(np.round(np.stack([np.pad(q, ((0, 0), (shift, 0)), mode='edge')[:, :rows*16] for q in t])*100).astype('<i2').tobytes())
def parts(name, shift):
    q = ['# see src/Parts.cs.  swing part, x y of the door, hinge x y z, degrees, seconds, reach']
    for s, n, x, y, z, w, h, face in C.DOORS:
        for X in ((x,) if s == 'core' else (x, C.MIRROR(x))):
            if face < 0: continue
            if w > 20: q += [f'swing {p} {X:g} {y+shift:g} {X+e*w/2:g} {y+shift+2.8:g} {z+h/2:g} {-e*82:g} 0.7 30' for p, e in ((C.LEFT, -1), (C.RIGHT, 1))]
            else: q.append(f'swing {C.SMALL} {X:g} {y+shift:g} {X-w/2:g} {y+shift+3:g} {z+h/2:g} 80 0.6 26')
    open(f'{dst}/{name}.parts', 'w', newline='\n').write('\n'.join(q)+'\n')

def castle(name, shift, dive):                                                                                         # see src/Castle.cs
    q = ['# see src/Castle.cs.  fire, tile of the drawing in the middle, x y z, half its width']; X, Y, Z, H = next((d[2], d[3], d[4], d[6]) for d in C.DOORS if d[0] == 'wing')
    if dive: q += ['hide '+' '.join(map(str, [*range(2, 8), *range(14, 22), 42, 43, 'player'])), f'drive 2 16 {C.DOCK}', f'door {X} {Y+shift} {Z+H/2:g} 26 west', f'door {C.MIRROR(X)} {Y+shift} {Z+H/2:g} 26 east', f'sink {C.SINK}', 'look %g %g %g %g %g'%(C.LOOK[0], C.LOOK[1]+shift, *C.LOOK[2:])]
    else: q += ['gone 1:24 !1:138 !2:41']+['leap '+' '.join(f'{v:g}' for v in k) for k in C.LEAPS]+[f'wall {a:g} {b:g} {c:g} {d:g} {z:g}' for s, n, x0, b, x1, d, z in C.BLOCKS for a, c in (((x0, x1),) if s == 'core' else ((x0, x1), (912-x1, 912-x0)))]+[f'wall {a-r*.8:g} {b-r*.8:g} {a+r*.8:g} {b+r*.8:g} {z+10:g}' for s, x, b, r, z, _ in C.ROUND for a in ((x,) if s == 'core' else (x, 912-x))]+[f'wall {a:g} {C.BRIDGE[1]:g} {b:g} {C.BRIDGE[3]:g} {C.GALLERY[1]+12:g} {C.GALLERY[0]:g}' for a, b in ((C.BRIDGE[0], C.BRIDGE[2]), (C.MIRROR(C.BRIDGE[2]), C.MIRROR(C.BRIDGE[0])))]
    q += [f'fire {a*16+8:g} {b*16-8+shift:g} {x:g} {y+shift:g} {z:g} {h:g}' for a, b, x, y, z, h in C.FIRES]; open(f'{dst}/{name}.castle', 'w', newline='\n').write('\n'.join(q)+'\n')

# ---- the desert: fine near the castle, coarse far away.  Every corner knows which way the sand faces there, so it is round
def sheet(xs, ys, keep=None, z=C.ground, sink=0.):
    x, y = np.meshgrid(xs, ys); h = z(x, y)-sink; e = 1.; n = np.stack([-(z(x+e, y)-z(x-e, y))/2/e, (z(x, y+e)-z(x, y-e))/2/e, np.ones(x.shape)], 2); n /= np.linalg.norm(n, axis=2)[..., None]; p = np.stack([x-OX, OY-y, h], 2); q = lambda a: np.concatenate([np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:]], 2), np.stack([a[:-1, :-1], a[1:, 1:], a[:-1, 1:]], 2)], 0).reshape(-1, 3, 3)
    t, m = q(p), q(n); k = np.ones(len(t), bool) if keep is None else keep(t.mean(1)[:, 0]+OX, OY-t.mean(1)[:, 1]); return t[k], m[k]
near = (-360, -420, 1272, 1060); a, na = sheet(np.arange(near[0], near[2]+1, 3.), np.arange(near[1], near[3]+1, 3.)); g = np.unique(np.concatenate([np.linspace(-FAR, near[0], 60), np.linspace(near[0], near[2], 40), np.linspace(near[2], FAR+900, 60)])); h = np.unique(np.concatenate([-420-(np.linspace(0, 1, 90)**1.8)*FAR, np.linspace(near[1], near[3], 40), np.linspace(near[3], 1700, 12)])); b, nb = sheet(g, h, lambda x, y: ~((x > near[0]) & (x < near[2]) & (y > near[1]) & (y < near[3])), sink=.0)

# ---- all triangles of the castle, without those that no camera ever sees.  The camera always looks north, so what faces north is only kept if it lies flat enough, or if it stands towards the sun and throws a shadow
tri, kind, shade, extra, lights, fans = [], [], [], [], [], []
for p in ('core', 'wings'):
    q = np.load(f'{work}/part_{p}.npz'); names = q['names'].tolist(); own = q['own']; e = np.full(len(own), 255, np.uint8)
    for i, n in enumerate(names):
        if n.startswith('fan '): e[own == i] = len(fans)+int(n[4:])
    tri.append(q['tri']); kind.append(q['kind']); shade.append(q['shade']); extra.append(e); lights += q['lights'].tolist(); fans += [(x-OX, OY-y, z, t) for x, y, z, t in q['fans']]
tri, kind, shade, extra = map(np.concatenate, (tri, kind, shade, extra)); n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, extra, n = tri[ok], kind[ok], shade[ok], extra[ok], n[ok]/ln[ok][:, None]; seen = (n@unit(SUN) > .05)|(extra < 255)|(kind >= 80)
for turn in (-24, -12, 0, 12, 24):
    for pitch in (4, 16, 30, 42, 56, 70): p, t = math.radians(pitch), math.radians(turn); seen |= n@np.array((math.sin(t)*math.cos(p), -math.cos(t)*math.cos(p), math.sin(p))) > 0
was = len(tri); tri, kind, shade, extra, n = tri[seen], kind[seen], shade[seen], extra[seen], n[seen]
soft = np.concatenate([na, nb]); T = np.concatenate([tri, a, b]); N = np.concatenate([np.repeat(n, 3, 0).reshape(-1, 3, 3), soft]); K = np.concatenate([kind, np.full(len(soft), SAND, np.uint8)]); S = np.concatenate([shade, np.zeros((len(soft), 3))]); X = np.concatenate([extra, np.full(len(soft), 255, np.uint8)])
r = np.empty(len(T)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); r['p'] = T.reshape(-1, 3); r['n'][:, :3] = np.round(N.reshape(-1, 3)*127); r['n'][:, 3] = np.repeat(K, 3).view('i1'); r['s'][:, :3] = np.repeat(np.round(np.clip(S, 0, 1)*255), 3, 0); r['s'][:, 3] = np.repeat(X, 3)
v, m = r[-len(soft)*3:], C.sand(r['p'][-len(soft)*3:, 0]+OX, OY-r['p'][-len(soft)*3:, 1]); v['s'][:, 0] = 128; v['s'][:, 1] = np.round(np.clip(m[1]/10, 0, 1)*255); v['s'][:, 2] = np.round(m[2]*255)      # see give() in world.hlsl
assert 0 < len(lights)+9 <= 24 and len(fans) <= 28, (len(lights), len(fans)); cx, cy, cz, far = SHADOW; fans += [(0, 0, 0, 0)]*(28-len(fans)); body = r.tobytes()
inside = [(x-OX, OY-(y-s*(9 if w < 20 else 12)), z+h-5, 4e3 if w < 20 else 1.3e4) for _, n, X, y, z, w, h, s in C.DOORS for x in ((X, C.MIRROR(X)) if n == 'wing' else (X,))]      # a lamp behind every door, but only where doors open
def world(name, shift, rows):                                                                                          # shift: how much further down the map the castle stands there
    lit = lights+(inside if not shift else [])
    with open(f'{dst}/{name}.world', 'wb') as f:
        f.write(b'F6W2'+struct.pack('<4i', len(r), len(lit), 1024, rows*16)+struct.pack('<8f', OX, OY+shift, PITCH, FOV, TALL, 0, -1, -far)); [f.write(struct.pack('<4f', *q)) for q in lit]; f.write(struct.pack('<8f', cx-OX, OY-cy, 900, 0, cx-OX, OY-cy, cz, .01)+struct.pack('<5f', *unit(SUN), SUNPOWER, SKYPOWER)+bytes(14*16)); [f.write(struct.pack('<4f', *q)) for q in fans]
        for x0, y0, x1, y1 in C.OUTLINE: f.write(struct.pack('<4f', x0-OX, OY-y1, x1-OX, OY-y0))
        f.write(body)
for name, shift, rows in (('Map_20050', 0, 64), ('Map_40015', C.SHIFT, 70)): heights(name, shift, rows, (low, up), back); castle(name, shift, shift > 0); world(name, shift, rows)
parts('Map_20050', 0); heights('Map_20050_bare', 0, 64, bare)
print('EXPORT triangles', len(T), 'castle', len(tri), 'of', was, 'sand', len(soft), 'fans', sum(1 for q in fans if q[3]), 'lamps', len(lights), 'MB', round(len(body)/1e6, 1))
