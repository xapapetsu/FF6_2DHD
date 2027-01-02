"""Writes what the mod needs beside the mine itself: how high people stand, and which movable parts belong to which chest or floor.  mine_heights.py <work folder> <worlds folder>/<map name>"""
import json, numpy as np, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mine_place import *
work, dst = sys.argv[1:3]; S = {(c, r) for c, r, *_ in json.load(open(work+'/lanes.json'))}; T = np.array(sorted(S), int); out = np.zeros((2, COLS, ROWS*16), np.float32)
for i in range(COLS):
    for r in range(ROWS):
        c = i+COL; at = [r*16+j+.5 for j in range(16)]
        if (c, r) not in S: a, b = (int(v) for v in T[np.argmin((T[:, 0]-c)**2+(T[:, 1]-r)**2)]); c, at = a, [min(max(v, b*16+.5), b*16+15.5) for v in at]; q = (a, b)
        else: q = (c, r)
        out[:, i, r*16:r*16+16] = [float(lane(*q)[1](v)) for v in at]
north = np.zeros_like(out)
for (c, r), (z, n) in globals().get('BELOW', {}).items():                       # where one way passes under another: how high and how far to the north somebody stands who is on the lower one
    for j in range(16): out[0, c-COL, r*16+j], north[0, c-COL, r*16+j] = z(r*16+j+.5), n(r*16+j+.5)
assert np.abs(out).max() < 300
with open(dst+'.heights', 'wb') as f: f.write((b'F6H2' if north.any() else b'F6H1')+struct.pack('<2i', COLS, ROWS)); [f.write(np.round(q*100).astype('<i2').tobytes()) for q in (out, north)[:1+bool(north.any())]]
with open(dst+'.parts', 'w', newline='\n') as f:
    f.write('# what  x y (place on the original map)  part shown before  part shown after\n'); 'FROM' in globals() and f.write('from %d %d      # the first tile of the sheet that the game uses\n' % FROM); [f.write(q+'\n') for q in part_lines()]
if 'SMOKE' in globals():                                                    # which of the game's own flames and smoke are not shown, see src/Smoke.cs
    with open(dst+'.smoke', 'w', newline='\n') as f: [f.write(q+'\n') for q in SMOKE]
print('heights', os.path.getsize(dst+'.heights'), 'bytes, from %.1f to %.1f' % (out.min(), out.max())); print(open(dst+'.parts').read())
