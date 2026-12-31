"""Writes the machine hall as one .world file, and how high people stand there.  hall_write.py <work folder> <out folder> <name>      See hall_build.sh"""
import math, numpy as np, os, struct, sys
work, dst, name = sys.argv[1:4]; COLS, ROWS, TOP = 15, 26, 16; COL0, ROW0 = 105, 41; MID, OX, OY = 1800-COL0*16, COLS*8, ROWS*8      # the game cuts this room out of the map of the whole palace and counts from the corner of the piece: tile 105, 41
PITCH, FOV, TALL = 42, 24, 240
BEAM = (MID, 868-ROW0*16, 420), (MID, 843-ROW0*16, 0), 7.5e5, 7.5, .35                     # the light that falls on the chair: from where to where, how strong, how wide, how much of its haze is left out

# ---- where people stand: columns are tiles, along the way north it is exact to the pixel
def ground(c, y):                                                                                                    # both count from the corner of the whole palace, as hall_scene.py does
    if c == 112: return TOP*(1-np.clip((y-799)/20, 0, 1)) if y < 827 else 2.55*min(np.clip((y-829)/3, 0, 1), np.clip((853-y)/3, 0, 1))      # the steps, and the disc before the chair
    return TOP if c in (111, 113) and y < 808 else 0.
z = np.array([[ground(COL0+c, ROW0*16+j+.5) for j in range(ROWS*16)] for c in range(COLS)]); z = np.stack([z, z])
with open(f'{dst}/{name}.heights', 'wb') as f: f.write(b'F6H1'+struct.pack('<2i', COLS, ROWS)); f.write(np.round(z*100).astype('<i2').tobytes())
with open(f'{dst}/{name}.parts', 'w', newline='\n') as f: f.write('# what  x y (place on the original map)  part shown before  part shown after\n')

# ---- all triangles, without those that the camera of this scene never sees from the front
q = np.load(work+'/hall.npz'); move = np.array((1024-COL0*16-OX, OY+ROW0*16-536, 0)); tri, kind, shade = q['tri']+move, q['kind'], q['shade']; n = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-6; tri, kind, shade, n = tri[ok], kind[ok], shade[ok], n[ok]/ln[ok][:, None]; c = tri.mean(1); seen = np.zeros(len(tri), bool)
def eye(x, y, z, pitch, tall): d = tall/2/math.tan(math.radians(FOV/2)); a = math.radians(pitch); return np.array((x-OX, OY-y-d*math.cos(a), z+d*math.sin(a)))
line = next(l for l in open(os.path.dirname(os.path.abspath(__file__))+'/../worlds/maps.txt', encoding='utf-8') if l.startswith('179=')); keys = [[float(v) for v in w.split(':')] for p in line.split('|')[1:] if p.split()[0] == 'view' for w in p.split()[1:]]
for x in (MID-90, MID, MID+90):
    for y, h, p, t in [(r*16+8-north, h, p, t) for r, p, h, t, north in keys]+[(800-ROW0*16, 8, PITCH, TALL), (850-ROW0*16, 0, PITCH, TALL)]: seen |= ((eye(x, y, h, p, t)-c)*n).sum(1) > 0
tri, kind, shade, n = tri[seen], kind[seen], shade[seen], n[seen]; rec = np.empty(len(tri)*3, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'] = tri.reshape(-1, 3); rec['n'] = np.repeat(np.column_stack([n*127, kind]).round().astype('i1'), 3, 0); rec['s'] = np.repeat(np.column_stack([np.clip(shade, 0, 1)*255, np.full(len(tri), 255)]).round().astype('u1'), 3, 0)
lamps = np.concatenate([q['lights'], q['red']]); lamps[:, :3] += move; assert 0 < len(lamps) <= 24, len(lamps); a, b, power, wide, clear = BEAM
with open(f'{dst}/{name}.world', 'wb') as f:
    f.write(b'F6W1'+struct.pack('<4i', len(rec), len(lamps), COLS*16, ROWS*16)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, len(q['red']), clear, -1)); f.write(lamps.astype('<f4').tobytes()); f.write(struct.pack('<8f', a[0]-OX, OY-a[1], a[2], power, b[0]-OX, OY-b[1], b[2], math.radians(wide))); f.write(rec.tobytes())
print('EXPORT triangles', len(tri), 'of', len(seen), 'lamps', len(lamps), 'MB', round(len(rec)*20/1e6, 1))
