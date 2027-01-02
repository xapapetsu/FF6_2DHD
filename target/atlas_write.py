"""Joins the parts of the world map and writes the .world file of map 1 and how high people stand there.  atlas_write.py <work folder> <out folder>     See atlas_build.sh"""
import struct, sys; from atlas_kit import *
work, dst = sys.argv[1:3]; NAME = 'Map_10010'; parts = [np.load(f'{work}/part_{k}.npy') for k in ('land', 'trees', 'places')]; lamps = np.load(work+'/places.npz')['lamps']; sea = np.load(work+'/part_sea.npy')
woods = blur(np.kron(np.load(work+'/land.npz')['attr'] == 9, np.ones((T//F, T//F))), 3); q = parts[0]; q['s'][:, 3] = np.round(255*(1-at(woods, q['p'][:, 0]+OX, OY-q['p'][:, 1])))      # the ground remembers whether it lies under trees: see GLADE in world.hlsl
def round_(r):                                                                                                           # the world is round: what lies near one edge is shown once more past the other one
    p = r['p'].reshape(-1, 3, 3); mid = p.mean(1); out = [r]
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if not (i or j): continue
            x, y = mid[:, 0]+i*SIZE, mid[:, 1]+j*SIZE; k = (x > -OX-BEYOND[0]*T) & (x < OX+BEYOND[2]*T) & (y < OY+BEYOND[1]*T) & (y > -OY-BEYOND[3]*T)
            if k.any(): q = r.reshape(-1, 3)[k].copy(); q['p'] += np.float32((i*SIZE, j*SIZE, 0)); out.append(q.reshape(-1))
    return np.concatenate(out)
all_ = np.concatenate([parts[0]]+[round_(p) for p in parts[1:]]+[sea]); sun = unit(SUN)
with open(f'{dst}/{NAME}.world', 'wb') as f:
    f.write(b'F6W2'+struct.pack('<4i', len(all_), len(lamps), SIZE, SIZE)+struct.pack('<8f', OX, OY, PITCH, FOV, TALL, -(2+(WATER+100)/1000), 1, 0)); f.write(np.asarray(lamps, '<f4').tobytes()); f.write(struct.pack('<8f', 0, 0, 900, 0, 0, 0, 0, .01)+struct.pack('<5f', *sun, SUNPOWER, SKYPOWER)); f.write(all_.tobytes())
stand = np.load(work+'/places.npz')['stand']; step = 4; q = stand[::2, ::2]                                                # a net of points 4 units apart, columns from west to east, each from south to north
with open(f'{dst}/{NAME}.heights', 'wb') as f: f.write(b'F6H3'+struct.pack('<2i', *q.shape[::-1])+struct.pack('<4f', 0, SIZE-step, step, 0)+np.round(q[::-1].T*100).astype('<i2').tobytes())
k = parts[2]['n'][:, 3].view('u1') >> 4; text = '# Figaro Castle stands on the side of the mountains where the game has its small drawing, and goes down into the sand with it: see src/Parts.cs\n'
for i, (c, r) in enumerate(((65, 76), (31, 48))): deep = np.ptp(parts[2]['p'][k == i+1, 2])+1; text += f'gate {c*T} {r*T+8} {i+1} 3 B061\nsink {i+1} {c*T} {r*T+8} {deep:.0f} 26 Hidding\n'
open(f'{dst}/{NAME}.parts', 'w', newline='\n').write(text)
print(len(all_)//3, 'triangles', round(len(all_)*20/1e6), 'MB,', len(lamps), 'lamps')
