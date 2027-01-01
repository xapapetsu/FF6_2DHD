"""Draw a battlefield with the add-on, outside the game, cut out what the game shows of it, and stand fighters on it.  try_battle.py <work folder> <out.png>     fight.json in the work folder: [[picture, x, y of the feet, width of the body], ...] in the game's own battle units, 0, 0 = middle, y up"""
import cv2, json, math, numpy as np, os, re, struct, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); work, dst = sys.argv[1:3]; tmp = os.path.splitext(dst)[0]; fight = json.load(open(work+'/fight.json')) if os.path.exists(work+'/fight.json') else []; flames = json.loads(os.environ.get('FLAMES', '[]'))      # FLAMES=[[x, y, height, strength], ...]: somebody flares up there
pitch, fov, tall = struct.unpack('<3f', open(work+'/battle.world', 'rb').read(48)[28:40]); D = tall/2/math.tan(math.radians(fov/2)); r = math.radians(pitch); E = np.array((0, -D*math.cos(r), D*math.sin(r))); F, U = np.array((0, math.cos(r), -math.sin(r))), np.array((0, math.sin(r), math.cos(r)))
def foot(x, y): d = F*D+U*y+np.array((x, 0, 0)); return E+d*(-E[2]/d[2])                                     # the place on the floor that is seen at this point
with open(tmp+'.cast', 'wb') as f:
    f.write(struct.pack('<i', len(fight)+len(flames)))
    for n, x, y, w in fight: p = foot(x, y); k = 1 if pitch > 14.5 else min(max((p-E)@F/D, .5), 2); a, b = int(w*2.2*k), int(24*k); f.write(struct.pack('<2i4fi', a, b, p[0], -p[1], -.5, 0, 0)+bytes(a*b*4))      # see Lens.Larger in src/Battle.cs
    for x, y, z, power in flames: p = foot(x, y); f.write(struct.pack('<2i4fi', 1, 1, p[0], 6-p[1], z, 0, power)+bytes(4))
env = dict(os.environ, BATTLE='1'); p = subprocess.run([here+'/bin/try_world.exe', os.environ.get('ADDON', here+'/bin/ff6fx.dll'), work+'/battle.world', tmp+'.cast', tmp+'.raw', '0', '0', '0'], capture_output=True, text=True, env=env); s = p.stdout+p.stderr
print(' '.join(re.findall(r'loaded \d+ triangles|average [\d.]+ ms, slowest [\d.]+ ms|driver complaints: \d+|RESULT \w+', s)) or s[-500:])
if os.path.exists(tmp+'.raw'):
    o = np.fromfile(tmp+'.raw', np.uint8)[:1280*2560*4].reshape(1280, 2560, 4)[100:1180, 320:2240, :3][..., ::-1].copy(); os.remove(tmp+'.raw'); os.remove(tmp+'.cast'); y = o[..., ::-1]/255@np.array([.2126, .7152, .0722]); print('mean %.3f dark %.0f%% bright %.1f%%'%(y.mean(), (y < .06).mean()*100, (y > .6).mean()*100)); cv2.imwrite(dst, o)
    for n, x, yy, w in sorted(fight, key=lambda q: -q[2]):
        im = cv2.imread(n, -1); im = cv2.resize(im, None, fx=5, fy=5, interpolation=cv2.INTER_NEAREST); h, b = im.shape[:2]; x0, y0 = int(960+x*5-b/2), int(540-yy*5-h); a = im[..., 3:]/255.; o[y0:y0+h, x0:x0+b] = o[y0:y0+h, x0:x0+b]*(1-a)+im[..., :3]*a
    if fight: q = o[800:1022, 100:1820]; q[:] = (110, 45, 40); cv2.rectangle(o, (100, 800), (1820, 1022), (230, 235, 235), 5); cv2.imwrite(tmp+'_fight.png', o)
sys.exit(p.returncode)
