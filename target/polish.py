"""The last step of every build: polish.py file.world ...      Works on finished world files; doing it twice changes nothing.
1. Whatever is round gets a smooth surface: where two faces of one piece meet at a flat angle, the light runs across the edge.
2. Every piece of wood learns how it was cut from its tree: which way its grain runs, and where its middle is.  grain() in native/world.hlsl draws year rings, fibres and knots from that.
A piece is whatever hangs together and has the same shade.  Its grain runs along its longest side.
What wood keeps in its shade numbers: 3rd = way (3 bits: 0 none, 1 to 3 along x, y, z, 4 and 5 rising and falling from west to east, 6 and 7 from south to north) + 8 * middle across (5 bits, in units, modulo 32);
2nd = middle across, the other way (5 bits) + 32 * paint (0 bare, 1 red, 2 cream, 3 blue; only boats and the like) + 128 * worn edge."""
import struct, sys, numpy as np
WAYS = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.7071, 0, .7071), (.7071, 0, -.7071), (0, .7071, .7071), (0, .7071, -.7071)]); SIDE = np.array([(0, 1, 0), (1, 0, 0), (1, 0, 0), (0, 1, 0), (0, 1, 0), (1, 0, 0), (1, 0, 0)], float); OTHER = np.cross(WAYS, SIDE); FLAT = np.cos(np.radians(41))
def same(*keys):                                                            # a number for every row: equal rows, equal numbers
    k = np.zeros(len(keys[0]), np.uint64)
    for v in keys: k = (k ^ np.asarray(v).astype(np.int64).astype(np.uint64))*np.uint64(0x9E3779B97F4A7C15); k ^= k >> np.uint64(29)
    return k
def joined(corner, n):                                                      # which triangles hang together: the smallest number wins until nothing changes any more
    own = np.arange(len(corner)//3)
    while True:
        low = np.full(n, len(own)); np.minimum.at(low, corner, np.repeat(own, 3)); new = low[corner].reshape(-1, 3).min(1); new = new[new]
        if (new == own).all(): return own
        own = new
def smooth(r, code, kind, rock):
    p = r['p'].astype(float); face = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]); size = np.linalg.norm(face, axis=1); stored = r['n'][:, 0, :3].astype(float); flat = (r['n'][:, :1, :3] == r['n'][:, :, :3]).all((1, 2)); m = np.flatnonzero(flat & (size > 1e-7) & ~np.isin(kind, rock))
    if not len(m): return 0
    face = face[m]*np.where((face[m]*stored[m]).sum(1) < 0, -1, 1)[:, None]; one = face/size[m][:, None]; q = np.round(p[m].reshape(-1, 3)*40).astype(np.int64); key = same(q[:, 0], q[:, 1], q[:, 2], np.repeat(code[m], 3), np.repeat(r['s'][m, 0, 0], 3)); o = np.argsort(key, kind='stable'); key = key[o]; t = o//3; total = face[t].copy(); w = one[t]; f = face[t]
    for step in range(1, 24):
        a = key[step:] == key[:-step]
        if not a.any(): break
        i = np.flatnonzero(a); near = i[(w[i]*w[i+step]).sum(1) > FLAT]; np.add.at(total, near, f[near+step]); np.add.at(total, near+step, f[near])
    n = np.empty_like(total); n[o] = total; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; new = np.array(r['n'][m]); old = new.copy(); new[:, :, :3] = np.round(n*127).reshape(-1, 3, 3); r['n'][m] = new; return int((new != old).any((1, 2)).sum())
def polish(path):
    with open(path, 'rb') as f: b = bytearray(f.read())
    name, count = bytes(b[:4]), struct.unpack('<i', b[4:8])[0]; at = len(b)-count*20; r = np.frombuffer(b, [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)], offset=at).reshape(-1, 3).copy(); code = r['n'][:, 0, 3].view('u1').copy()
    fight = name in (b'F6W4', b'F6W5'); kind = code if fight else code & 15; head = struct.unpack('<8f', b[20:52]); harbour = name == b'F6W2' and head[5] < -2; told = odd = 0; iron = name == b'F6W2' and (head[7] < 0 or head[7] > 100) or name == b'F6W1' and head[7] < 0      # places of sand or iron: what is called 2 there is no wood
    rounds = smooth(r, code, kind, (0, 15) if name == b'F6W3' else (0, 5, 15) if not fight else (0, 1, 5, 15, 16, 17, 18, 19, 20, 21))
    for k in () if iron else (2, 13) if harbour else (2,):
        m = np.flatnonzero(kind == k)
        if not len(m): continue
        p = r['p'][m].reshape(-1, 3).astype(float); q = np.round(p*40).astype(np.int64); _, corner = np.unique(same(q[:, 0], q[:, 1], q[:, 2], np.repeat(code[m], 3), np.repeat(r['s'][m, 0, 0], 3)), return_inverse=True); corner = corner.ravel(); own = joined(corner, corner.max()+1); _, own = np.unique(own, return_inverse=True); own = own.ravel(); n = own.max()+1; each = np.repeat(own, 3)
        mean = np.stack([np.bincount(each, p[:, i], n) for i in range(3)], 1)/np.bincount(each, minlength=n)[:, None]; d = p-mean[each]; spread = np.zeros((n, 3, 3))
        for i in range(3):
            for j in range(i, 3): spread[:, i, j] = spread[:, j, i] = np.bincount(each, d[:, i]*d[:, j], n)
        size, axis = np.linalg.eigh(spread); way = np.abs(axis[:, :, 2] @ WAYS.T).argmax(1); flat = size[:, 2] < 1.25*size[:, 1]      # as wide as it is long: along the wider of its straight sides, or along x
        if flat.any(): way[flat] = (np.stack([np.bincount(each, d[:, i]**2, n) for i in range(3)], 1)*(1.1, 1, 1))[flat].argmax(1)
        a, c = [np.round((mean*v[way]).sum(1)).astype(int) % 32 for v in (SIDE, OTHER)]; s = np.array(r['s'][m]); third = (way+1+8*a)[own]
        if (s[:, 0, 2] == third).mean() > .97: continue                     # this was done before
        z, worn = s[:, 0, 2]/255, s[:, 0, 1] > 127; odd += int(((s[:, 0, 1] > 3) & (s[:, 0, 1] < 252)).sum()); paint = np.where(z > .97, 3, np.where(z > .94, 2, np.where(z > .91, 1, 0))) if k == 13 else np.zeros(len(m), int)
        s[:, :, 2] = third[:, None]; s[:, :, 1] = (c[own]+32*paint+128*worn)[:, None]; r['s'][m] = s; told += n
    b[at:] = r.tobytes()
    with open(path, 'r+b') as f: f.write(b)
    print('polished', path.replace('\\', '/').split('/')[-1], 'rounded', rounds, 'of', len(r), 'faces,', told, 'pieces of wood', *(('half worn', odd) if odd else ()))
if __name__ == '__main__':
    for path in sys.argv[1:]: polish(path)
