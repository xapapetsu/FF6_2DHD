"""Draw a rebuilt map with the add-on, outside the game, and measure it. The work folder holds one .world file and, for anything but the cave, a cast.json.  try_world.py <work folder> <out.png> [centre x] [centre y] [flip] [height of the ground there]"""
import cv2, glob, json, numpy as np, os, re, struct, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); work, dst = sys.argv[1:3]; cx, cy = (sys.argv[3:5]+['222', '236'])[:2] if len(sys.argv) > 4 else ('222', '236'); flip = [v for v in sys.argv[5:] if v == 'flip']; cz = ([v for v in sys.argv[5:] if v != 'flip']+['0'])[0]
spots = json.load(open(work+'/cast.json')) if os.path.exists(work+'/cast.json') else eval(re.search(r'SPOTS = (\[.*?\]) ', open(here+'/../target/cave_scene.py', encoding='utf-8').read()).group(1)); spots = spots if os.path.exists(work+'/cast.json') else [(q[0], q[1]-1, *q[2:]) for q in spots]; tmp = os.path.splitext(dst)[0]; spots = [q for q in spots if os.path.exists(f'{work}/{q[0]}.png')]; extra = [(k, *map(float, v.split(','))) for k, v in (q.split(':') for q in os.environ.get('EXTRA', '').split())]                                   # EXTRA="puff:x,y,z smoke:x,y,z sign:x,y,z door:x,y,z": a round puff, the game's own smoke over a chimney, one of the game's signs that nobody sees, and the light in an open door
with open(tmp+'.cast', 'wb') as f:
    f.write(struct.pack('<i', len(spots)+len(extra))); g = np.stack(np.meshgrid(*[np.linspace(-1, 1, 64)]*2), -1); soft = np.dstack([np.full((64, 64, 3), (52, 130, 138), np.uint8), (np.clip(1.15-np.linalg.norm(g, axis=2), 0, .7)*255).astype(np.uint8)])
    for n, x, y, fl, *z in spots:   # the people from the target picture
        im = cv2.cvtColor(cv2.imread(f'{work}/{n}.png', -1), cv2.COLOR_BGRA2RGBA); f.write(struct.pack('<2i4fi', im.shape[1], im.shape[0], x*16+8, y*16+8, z[0] if z else 0, 72 if 'down' in n else 16, fl)+im.tobytes())
    for k, x, y, z in extra:
        if k == 'smoke': f.write(struct.pack('<2i4fi', 512, 512, x, y, z, 0, 902)+open(os.environ['SMOKE'], 'rb').read()); continue                              # SMOKE: a picture of the game's smoke, 512 x 512 RGBA, saved with F8 and made half as large
        f.write(struct.pack('<2i4fi', 64, 64, x, y, z, 48, {'sign': 900, 'door': 903}.get(k, 901))+soft.tobytes())
p = subprocess.run([here+'/bin/try_world.exe', os.environ.get('ADDON', here+'/bin/ff6fx.dll'), glob.glob(work+'/*.world')[0], tmp+'.cast', tmp+'.raw', cx, cy, cz]+flip, capture_output=True, text=True); print(p.stdout, p.stderr)
if os.path.exists(tmp+'.raw'):
    o = np.fromfile(tmp+'.raw', np.uint8); film = o[1080*1920*4:]; o = o[:1080*1920*4].reshape(1080, 1920, 4); film.tofile(tmp+'.film') if len(film) else None; cv2.imwrite(dst, cv2.cvtColor(o, cv2.COLOR_RGBA2BGR)); y = o[:, :, :3]/255@np.array([.2126, .7152, .0722]); h, w = y.shape
    print('mean %.2f  dark %.0f%%  very bright %.1f%%  centre %.2f  alpha %d-%d'%(y.mean(), (y < .1).mean()*100, (y > .6).mean()*100, y[h//3:2*h//3, w//3:2*w//3].mean(), o[:, :, 3].min(), o[:, :, 3].max())); os.remove(tmp+'.raw'); os.remove(tmp+'.cast')
sys.exit(p.returncode)
