"""Joins the two halves of Vector into one .world file, and writes how high people stand there and which doors move.  vector_write.py <work folder> <out folder> <name>      See vector_build.sh"""
import json, math, numpy as np, os, struct, sys
work, dst, name = sys.argv[1:4]; OX = OY = 512; PITCH, FOV, TALL = 42, 24, 240; B, T = 48, 110; SUN, SUNPOWER, SKYPOWER = (-.86, -.24, .40), .95, .34; SHADOW = (296, 300, -90, 430)      # the middle of the tower and how far the shadows reach
unit = lambda v: np.asarray(v, float)/np.linalg.norm(v); GLASS = 4

# ---- where people stand: columns are tiles, along the way north it is exact to the pixel
def ground(c, y):
    if c == 18 and 297 <= y <= 355: return B*(1-np.clip((y-298)/56, 0, 1))                                             # the stairs
    if 15 <= c <= 21 and y < 160: return T                                                                             # nobody gets up there, but the game's camera does
    if 12 <= c <= 24 and y < (297 if 16 <= c <= 20 else 281): return B
    return 0.
z = np.array([[ground(c, j+.5) for j in range(1024)] for c in range(64)]); z = np.stack([z, z])
with open(f'{dst}/{name}.heights', 'wb') as f: f.write(b'F6H1'+struct.pack('<2i', 64, 64)); f.write(np.round(z*100).astype('<i2').tobytes())
with open(f'{dst}/{name}.parts', 'w', newline='\n') as f: f.write('# what  x y (place on the original map)  part shown before  part shown after\ndoor 296 192 1 2\ndoor 216 320 3 4\ndoor 376 320 5 6\n')

# ---- all triangles, without those that no camera ever sees from the front
names, tri, kind, shade, own, lights, red, smoke = [], [], [], [], [], [], [], []
for p in ('tower', 'city'):
    q = np.load(f'{work}/part_{p}.npz'); n = q['names'].tolist(); own.append(q['own']+len(names)); names += n; tri.append(q['tri']); kind.append(q['kind']); shade.append(q['shade']); lights += q['lights'].tolist(); red += q['red'].tolist(); smoke += q['smoke'].tolist()
tri, kind, shade, own = map(np.concatenate, (tri, kind, shade, own)); n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, own, n = tri[ok], kind[ok], shade[ok], own[ok], n[ok]/ln[ok][:, None]; c = tri.mean(1)
def eye(x, y, z, pitch, tall): d = tall/2/math.tan(math.radians(FOV/2)); a = math.radians(pitch); return np.array((x-OX, OY-y-d*math.cos(a), z+d*math.sin(a)))
def views(line):                                                                                                       # the camera of the opening, as maps.txt has it
    k = np.array([[float(v) for v in w.split(':')] for w in line.split('|')[1].split()[1:]]); return lambda r: [np.interp(r, k[:, 0], k[:, i]) for i in range(1, 5)]
line = next(l for l in open(os.path.dirname(os.path.abspath(__file__))+'/../worlds/maps.txt', encoding='utf-8') if l.startswith('178=')); view = views(line); eyes = []
for col, rows in ((5, range(16, 28, 2)), (10, (12,)), (15, (8,)), (18, range(8, 20, 2))):
    for r in rows: p, h, t, north = view(r); eyes.append(eye(col*16+8, r*16+8-north, h, p, t))
for x, y in ((152, 190), (152, 280), (152, 344), (440, 190), (440, 344), (216, 200), (296, 90), (296, 170), (296, 240), (376, 200), (296, 330), (200, 380), (392, 380), (296, 384)): eyes.append(eye(x, y, float(ground(x//16, y)), PITCH, TALL))
seen = np.zeros(len(tri), bool)
for e in eyes: seen |= ((e-c)*n).sum(1) > 0
house = np.isin(own, [i for i, q in enumerate(names) if q in ('city', 'chimneys', 'streets', 'pipe bridges', 'furnaces')]); wests = n[:, 0] < -.3; seen |= ~house & wests & (c[:, 2] > -100); tri, kind, shade, own, n = tri[seen], kind[seen], shade[seen], own[seen], n[seen]      # faces towards the sun stay where they throw shadows on the floors
rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); m = np.column_stack([n*127, np.zeros(len(n))]).round().astype('i1'); m[:, 3] = kind.astype(np.uint8).view('i1'); rec['n'] = np.repeat(m, 3, 0); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, np.full(len(tri), 255)]).round().astype('u1'), 3, 0)
lamps = lights+red; assert 0 < len(lamps) <= 24, len(lamps); smoke = sorted(smoke, key=lambda q: q[1])[:14]; cx, cy, cz, far = SHADOW                # the furthest chimney first, so that nearer smoke covers it
with open(f'{dst}/{name}.world', 'wb') as f:
    f.write(b'F6W2'+struct.pack('<4i', len(rec), len(lamps), 1024, 1024)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, len(red), 1, -far)); [f.write(struct.pack('<4f', *q)) for q in lamps]; f.write(struct.pack('<8f', cx-OX, OY-cy, 900, 0, cx-OX, OY-cy, cz, .01)+struct.pack('<5f', *unit(SUN), SUNPOWER, SKYPOWER))
    for i in range(14): f.write(struct.pack('<4f', *((smoke[i][0]-OX, OY-smoke[i][1], smoke[i][2], smoke[i][3]) if i < len(smoke) else (0, 0, 0, 0))))
    f.write(rec.tobytes())
print('EXPORT triangles', len(tri), 'of', len(seen), 'lamps', len(lights), '+', len(red), 'red, chimneys', len(smoke), 'MB', round(len(rec)*20/1e6, 1))
