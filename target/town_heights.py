"""Writes the height table the mod reads: how high people stand anywhere on the map, on both of the game's levels.  town_heights.py <work folder> <out.heights>"""
import json, numpy as np, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); L = __import__(os.environ.get('PLACE', 'town')+'_levels'); lane = L.lane
work, dst = sys.argv[1:3]; W = H = 64; S = {(x, y, bool(u)) for x, y, u, *_ in json.load(open(work+'/lanes.json'))}
own = lambda x, y, u, at: [float(lane(x, y, u)[1](v)) for v in at]; out = np.zeros((2, W, H*16), np.float32)
for u in (False, True):
    P = np.array(sorted(S), int)
    for x in range(W):
        for y in range(H):
            at = [y*16+j+.5 for j in range(16)]
            if (x, y, u) in S: z = own(x, y, u, at)
            elif (x, y, not u) in S: z = own(x, y, not u, at)                 # only the other level exists here
            elif (x, y) in getattr(L, 'LEAPS', ()): z = [L.LEAPS[x, y]]*16      # nobody walks here, but in a scene somebody jumps across it
            else:                                                             # nobody walks here: go by the nearest tile somebody can walk on, and rather on the same level
                a, b, c = P[np.argmin((P[:, 0]-x)**2+(P[:, 1]-y)**2+.5*(P[:, 2] != u))]; z = own(int(a), int(b), bool(c), [min(max(v, b*16+.5), b*16+15.5) for v in at])
            out[int(u), x, y*16:y*16+16] = z if not hasattr(L, 'people') else [L.people(x, v, h) for v, h in zip(at, z)]      # a place may let people sink where the ground is hidden from the camera
assert np.abs(out).max() < 300
with open(dst, 'wb') as f: f.write(b'F6H1'+struct.pack('<2i', W, H)); f.write(np.round(out*100).astype('<i2').tobytes())
if hasattr(L, 'SWAPS'):                                                       # which of the game's own drawings give way to a 3D piece, see src/Parts.cs
    with open(os.path.splitext(dst)[0]+'.parts', 'w', newline='\n') as f: f.write('# what  x y (place on the original map)  part shown before  part shown after\n'); hasattr(L, 'FROM') and f.write('from %d %d      # the first tile of the sheet that the game uses\n' % L.FROM); [f.write(q+'\n') for q in (L.SWAPS() if callable(L.SWAPS) else L.SWAPS)]
print('heights', dst, os.path.getsize(dst), 'bytes, from %.1f to %.1f'%(out.min(), out.max()))
