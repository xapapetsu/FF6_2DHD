"""Writes what the mod needs beside a room: how high people stand, and which movable parts belong to which door.  room_heights.py <plan, for example arvis_plan> <worlds folder>"""
import importlib, numpy as np, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); plan = importlib.import_module(sys.argv[1]); dst = sys.argv[2]+'/'+plan.MAP; T = np.array(sorted(plan.SET), int); out = np.zeros((2, plan.COLS, plan.ROWS*16), np.float32); far = out.copy()
for c in range(plan.COLS):
    for r in range(plan.ROWS):
        at = [r*16+j+.5 for j in range(16)]; q = (c, r)
        if q not in plan.SET and q not in plan.LIES: a, b = (int(v) for v in T[np.argmin((T[:, 0]-c)**2+(T[:, 1]-r)**2)]); q = (a, b); at = [min(max(v, b*16+.5), b*16+15.5) for v in at]
        low = next((z for c0, c1, r0, r1, z in getattr(plan, 'PITS', ()) if c0 <= c <= c1 and r0 <= r <= r1 and (c, r) not in plan.SET), None)      # nobody walks there, but something may rise from the ground of it
        if low is not None: out[:, c, r*16:r*16+16] = low; continue
        out[:, c, r*16:r*16+16] = [float(plan.lane(*q)[1](v)) for v in at]; far[:, c, r*16:r*16+16] = [float((plan.lane(*q)+(lambda y: 0.,))[2](v)) for v in at]      # far: how much further to the north than in the original
for x, y, v, z in getattr(plan, 'ARMS', ()):                                      # things that the game places somewhere on the map and that stand elsewhere in the room
    for c in {int((x-1)//16), int((x+1)//16)}: out[:, c, y-4:y+4], far[:, c, y-4:y+4] = z, y-v
for c, r, v in (q for q in (getattr(plan, 'SEATS', ()),) if not isinstance(q, dict) for q in q): far[:, c, r*16:r*16+16] -= np.clip((np.arange(16)+.5)/8, 0, 1)*v                 # who stands on the tile of a chair sits in it, in front of its back: column, row, how far forward
with open(dst+'.heights', 'wb') as f: f.write((b'F6H2' if far.any() else b'F6H1')+struct.pack('<2i', plan.COLS, plan.ROWS)); f.write(np.round(out*100).astype('<i2').tobytes()); f.write(np.round(far*100).astype('<i2').tobytes() if far.any() else b'')
with open(dst+'.parts', 'w', newline='\n') as f: f.write('# what  x y (place on the original map)  part shown before  part shown after\n'); f.write('from %d %d      # the first tile of the sheet that the game uses\n' % plan.FROM) if hasattr(plan, 'FROM') else None; [f.write('%s %d %d %d %d\n' % (n, c*16+8, r*16+(8 if n == 'chest' else 16), a, b)) for n, c, r, a, b in plan.DOORS]; [f.write('%s %d %d %d %d %g %g %g      # who lies in it: where the feet are (y, height), how steeply the back leans\n' % (q[0], q[1]*16+8, q[2]*16+8, *q[3:])) for q in (lambda a: a if isinstance(a, list) else [a])(getattr(plan, 'ASLEEP', None)) if q]; [f.write(q+'\n') for q in getattr(plan, 'MOVES', ())]
if plan.SMOKE:
    with open(dst+'.smoke', 'w', newline='\n') as f: [f.write('%g %g %s   # %s\n' % (*a, '-' if b is None else '%g %g %g' % b, t)) for a, b, t in plan.SMOKE]
print('heights from %.1f to %.1f' % (out.min(), out.max())); print(open(dst+'.parts').read())
