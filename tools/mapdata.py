"""Load one FF6 map (layers, collision, tile sheet) and write simple PNG pictures. Standard library only."""
import glob, json, os, re, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitybundle as ub
if not os.environ.get('FF6_GAME'): sys.exit('Set FF6_GAME to your game folder first.')
SA = os.environ['FF6_GAME'] + '/FINAL FANTASY VI_Data/StreamingAssets/aa'

def png(path, w, h, rows):
    ch = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(r) for r in rows), 6)) + ch(b'IEND', b''))

def flat(node):
    out = {}
    for l in node.get('layers', []):
        if l.get('data'): out[l['name']] = l['data']
        out.update(flat(l))
    return out

class Map:
    def __init__(s, name):
        s.name = name; area = '_'.join(name.split('_')[:2]).lower()
        path = [p for p in glob.glob(SA + '/**/' + area + '_assets*.bundle', recursive=True)][0]
        s.files = {}; sheets = {}
        inner = ub.files(path)
        for n, d in inner.items():
            if n.endswith('.resS'): continue
            objs = ub.objects(d)
            for k, pid in ub.container(objs).items():
                cid, b = objs[pid]
                if cid == 49 and k.split('/')[-2:-1] == [name]: r = ub.Reader(b); r.text(); s.files[k.split('/')[-1]] = r.raw()
                if cid == 28: sheets[os.path.basename(k)[:-4]] = s._tex(b, inner)
        t = json.loads(s.files['tilemap.json'].decode('utf-8-sig')); s.w, s.h = t['width'], t['height']
        s.layers = flat(t); s.sets = t['tilesets']; s.sheet = sheets.get(t['tilesets'][0]['name']) or sheets[os.path.splitext(t['tilesets'][0]['image'])[0]]
        s.col = flat(json.loads(s.files['collision.json'].decode('utf-8-sig')))
    @staticmethod
    def _tex(b, inner):
        r = ub.Reader(b); r.text(); r.o += 4; r.o += 4          # name, fallback format, flags
        w, h, size, fmt = r.u('iiii')
        res = b[-0:]; m = re.search(rb'archive:/[^\0]+/([^/\0]+\.resS)', b)
        e = m.end(); r2 = ub.Reader(b, m.start() - 4 - 8); off, sz = r2.u('II')
        return w, h, fmt, inner[m[1].decode()][off:off + sz]
    def tile_rows(s, gid):
        """16 rows of RGBA for one tile. The sheet is stored top row first."""
        w, _, _, px = s.sheet; i = (gid & 0x1FFFFFFF) - 1; x, y = i % (w // 16) * 16, i // (w // 16) * 16
        return [px[((y + k) * w + x) * 4:((y + k) * w + x + 16) * 4] for k in range(16)]
    def draw(s, names):
        img = [bytearray(b'\x10\x08\x08\xff' * (s.w * 16)) for _ in range(s.h * 16)]; cache = {}
        for n in names:
            for i, g in enumerate(s.layers.get(n, [])):
                if not g: continue
                if g not in cache: cache[g] = s.tile_rows(g)
                x, y = i % s.w * 64, i // s.w * 16
                for k, row in enumerate(cache[g]):
                    a = row[3::4]
                    if a.count(255) == 16: img[y + k][x:x + 64] = row
                    else:
                        for q in range(16):
                            if a[q] > 127: img[y + k][x + q * 4:x + q * 4 + 4] = row[q * 4:q * 4 + 3] + b'\xff'
        return img
