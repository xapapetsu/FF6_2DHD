"""Small read-only reader for the game's Unity 2019.4 asset bundles. Standard library only."""
import lzma, struct

def _lz4(src, n):
    out = bytearray(); i = 0; L = len(src)
    while i < L:
        t = src[i]; i += 1; l = t >> 4
        if l == 15:
            while True:
                b = src[i]; i += 1; l += b
                if b != 255: break
        out += src[i:i+l]; i += l
        if i >= L: break
        off = src[i] | src[i+1] << 8; i += 2; m = t & 15
        if m == 15:
            while True:
                b = src[i]; i += 1; m += b
                if b != 255: break
        m += 4; s = len(out) - off
        if off >= m: out += out[s:s+m]
        else:
            pat = bytes(out[s:]); out += (pat * (m // off + 1))[:m]
    return bytes(out)

def _dec(b, n, flags):
    f = flags & 63
    if f == 0: return b
    if f == 1:
        p = b[0]; lc = p % 9; p //= 9
        return lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA1, 'dict_size': struct.unpack('<I', b[1:5])[0], 'lc': lc, 'lp': p % 5, 'pb': p // 5}]).decompress(b[5:], n)
    return _lz4(b, n)

def files(path):
    """Return {inner file name: bytes} for one bundle."""
    d = open(path, 'rb').read(); o = 12
    for _ in range(2): o = d.index(b'\0', o) + 1
    _, c, u, fl = struct.unpack('>QIII', d[o:o+20]); o += 20
    if struct.unpack('>I', d[8:12])[0] >= 7: o = (o + 15) & ~15
    if fl & 0x80: info = d[-c:]
    else: info = d[o:o+c]; o += c
    info = _dec(info, u, fl); q = 16
    n, = struct.unpack('>I', info[q:q+4]); q += 4; out = []
    for _ in range(n):
        uu, cc, ff = struct.unpack('>IIH', info[q:q+10]); q += 10
        out.append(_dec(d[o:o+cc], uu, ff)); o += cc
    data = b''.join(out); n, = struct.unpack('>I', info[q:q+4]); q += 4; res = {}
    for _ in range(n):
        off, size, _f = struct.unpack('>QQI', info[q:q+20]); q += 20
        e = info.index(b'\0', q); res[info[q:e].decode()] = data[off:off+size]; q = e + 1
    return res

class Reader:
    def __init__(s, d, o=0): s.d, s.o = d, o
    def u(s, f):
        n = struct.calcsize('<' + f); v = struct.unpack_from('<' + f, s.d, s.o); s.o += n
        return v[0] if len(v) == 1 else v
    def align(s): s.o = (s.o + 3) & ~3
    def raw(s): n = s.u('i'); v = s.d[s.o:s.o+n]; s.o += n; s.align(); return v
    def text(s): return s.raw().decode('utf-8', 'replace')

def objects(d):
    """Return {path id: (class id, bytes)} for one serialized file."""
    _, _, ver, base = struct.unpack('>IIII', d[:16]); r = Reader(d, 20)
    r.o = d.index(b'\0', r.o) + 1; r.u('i'); tree = r.u('B'); types = []
    for _ in range(r.u('i')):
        cid = r.u('i'); r.o += 3
        if cid == 114: r.o += 16
        r.o += 16
        if tree:
            n, s = r.u('ii'); r.o += n * (32 if ver >= 19 else 24) + s
            if ver >= 21: n = r.u('i'); r.o += 4 * n
        types.append(cid)
    res = {}
    for _ in range(r.u('i')):
        r.align(); pid, st, sz, t = r.u('qIIi'); res[pid] = (types[t], d[base+st:base+st+sz])
    return res

def container(objs):
    """Return {asset path: path id}."""
    for cid, b in objs.values():
        if cid != 142: continue
        r = Reader(b); r.text(); n = r.u('i'); r.o += 12 * n; res = {}
        for _ in range(r.u('i')):
            k = r.text(); r.u('ii'); r.u('i'); res[k] = r.u('q')
        return res
    return {}

def texts(path):
    """Yield (asset path, content) for every text file in a bundle."""
    for name, d in files(path).items():
        if name.endswith('.resS') or name.endswith('.resource'): continue
        o = objects(d)
        for k, pid in container(o).items():
            if pid in o and o[pid][0] == 49:
                r = Reader(o[pid][1]); r.text(); yield k, r.raw()
