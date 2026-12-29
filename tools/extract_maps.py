"""Copy the readable map files out of the game into a cache folder. Game data: keep it out of the repo."""
import json, os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unitybundle as ub
def one(a):
    p, out = a; rows = []
    try:
        for k, b in ub.texts(p):
            m = re.search(r'/Map/(Map_\w+)/(Map_\w+)/([\w.]+)$', k, re.I)
            if not m: continue
            d = os.path.join(out, m[2]); os.makedirs(d, exist_ok=True); open(os.path.join(d, m[3]), 'wb').write(b)
            if m[3].startswith('tilemap'):
                j = json.loads(b.decode('utf-8-sig')); rows.append((m[2], j.get('width'), j.get('height'), len(j.get('layers', []))))
    except Exception as e: rows.append((os.path.basename(p), 'ERR', repr(e)[:90], 0))
    return rows
if __name__ == '__main__':
    aa, out = sys.argv[1:3]; t = time.time()
    ps = [os.path.join(d, f) for d, _, fs in os.walk(aa) for f in fs if re.match(r'map_\d+_assets', f)]
    with ProcessPoolExecutor(8) as ex: rows = [r for x in ex.map(one, [(p, out) for p in ps], chunksize=4) for r in x]
    json.dump(rows, open(os.path.join(out, '_index.json'), 'w'))
    bad = [r for r in rows if r[1] == 'ERR']
    print(len(ps), 'bundles,', len(rows) - len(bad), 'tilemaps,', len(bad), 'errors,', round(time.time() - t), 's'); print(bad[:4])
