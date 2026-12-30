"""Where the game's own smoke belongs on the 3D town (or, with PLACE=upper, on its upper end):  python town_smoke.py <work folder> <out.smoke>
Each line: place on the original map (x y), then the place in the 3D town (x y height), or '-' for smoke that has nothing to come out of in 3D.
On the original map every puff sits on a chimney, on the cap of a boiler or on the end of a steam pipe."""
import importlib, math, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); PLACE = os.environ.get('PLACE', 'town'); L = importlib.import_module(PLACE+'_levels'); HOUSES = L.HOUSES
H = {h['name']: h for h in HOUSES}
def pot(name):                                                                # the mouth of the clay pot on a house's chimney (see house() and chimney() in town_scene.py and town_kit.py)
    h = H[name]; k = math.tan(math.radians(h['ang'])); top = h['floors'][-1]; assert h['roof'] == 'eaves'; x, y = h['chim'][0]
    return x, y, h['z']+top+(h['yf']-h['yb'])/2*k+9+7.4
def town(): return [
    ((652, 868), (656, 886, 33.8), 'cap of the boiler at the gate'),
    ((552, 662), (513, 771, 79+11+12+7.4), 'gate house'),
    ((696, 438), pot('ventilator house'), 'ventilator house'), ((520, 422), pot('weapon shop'), 'weapon shop'), ((312, 245), pot('elder house'), 'elder house'),
    ((536, 182), pot('terrace house'), 'terrace house'), ((728, 102), pot('shield shop'), 'shield shop'), ((824, 118), pot('hill house'), 'hill house'),
    ((632, 454), None, 'chimney behind the archway, not built in 3D'),
    ((715, 889), (716, 878.6, 9), 'end of the pipe at the gate'), ((555, 377), (552, 369.5, 10+9), 'end of the pipe at the smithy boiler'),
    ((731, 396), None, 'pipe under the stairs, not built in 3D'),
    ((501, 316), (488, 317, 34+10), 'pipe on the snow'), ((613, 220), (600.5, 221, 20+10), 'pipe by the tall house'), ((628, 252), (632, 262, 20+10), 'pipe by the lamp shop')]
if __name__ == '__main__':
    work, out = sys.argv[1:3]
    def top(x, y): return float(np.load(work+'/fields.npz')['surface'][round(y-L.AREA[1]), round(x-L.AREA[0])])       # how high the rock or the snow lies there
    PUFFS = town() if PLACE == 'town' else L.puffs(pot, top)
    with open(out, 'w', encoding='ascii', newline='\n') as f:
        f.write('# place on the original map, then the place in the 3D town and its height. Written by target/town_smoke.py\n')
        for (x, y), q, what in PUFFS: f.write('%g %g ' % (x, y)+('-' if q is None else '%.1f %.1f %.1f' % q)+'   # '+what+'\n')
    print(open(out).read())
