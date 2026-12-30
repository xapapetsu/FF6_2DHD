"""Floor and rock outline of the moogle cave (map 318), read from the installed game.  cave_prep.py <maps folder> <work folder>"""
import cv2, glob, json, numpy as np, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../tools'); import mapdata
src, out = sys.argv[1:3]; X0, Y0, X1, Y1 = 40, 20, 440, 700; os.makedirs(out, exist_ok=True); m = mapdata.Map('Map_30011_2')
a = np.array([np.frombuffer(bytes(r), np.uint8).reshape(-1, 4) for r in m.draw(['BottomLayer', 'GroundLayer', 'UpperLayer'])])[Y0:Y1, X0:X1, 2::-1].astype(np.float32); void = np.abs(a-a[0, 0]).max(2) < 5; b = cv2.GaussianBlur(a, (0, 0), 2.2)
stone = (a[:, :, 1] >= a[:, :, 2]-1) & (np.abs(a[:, :, 1]-a[:, :, 0]) < 9) & (a.max(2) > 27) & ~void; floor = cv2.blur(stone.astype(np.float32), (9, 9)) > .60; edge = cv2.blur(void.astype(np.float32), (13, 13)) > .12; floor &= ~(edge & (cv2.blur(stone.astype(np.float32), (13, 13)) < .55))
def tidy(m, least):
    m = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2) > .5).astype(np.uint8)
    for v in (1, 0):
        n, lab, st, _ = cv2.connectedComponentsWithStats((m == v).astype(np.uint8), connectivity=4)
        for i in range(1, n):
            if st[i, 4] < least: m[lab == i] = 1-v
    return m
floor = tidy(floor, 420); floor[104-Y0:146-Y0, 225-X0:240-X0] = 1                      # the doorway stays open
col = m.col['GroundCollision']; walk = [(x, y) for y in range(47) for x in range(29) if col[y*m.w+x] == 0]; json.dump(walk, open(out+'/walk.json', 'w')); walk = set(walk)      # wherever the game lets people walk there has to be floor, also on the stairs and in the dark corners
for x, y in walk: floor[max(y*16-Y0-1, 0):y*16+17-Y0, max(x*16-X0-1, 0):x*16+17-X0] = 1
floor = np.pad(floor, ((80, 180), (220, 220))); np.save(out+'/floor.npy', floor); np.save(out+'/dist.npy', cv2.distanceTransform(1-floor, cv2.DIST_L2, 5)); np.save(out+'/rockdist.npy', cv2.distanceTransform(floor, cv2.DIST_L2, 5))
north = np.full(floor.shape, 400, np.float32)                                          # how far north the next piece of path is: rock may not hide it
for y in range(1, floor.shape[0]): north[y] = np.where(floor[y] == 1, 0, np.minimum(north[y-1]+1, 400))
np.save(out+'/north.npy', north); cv2.imwrite(out+'/mask.png', cv2.resize(np.where(floor[80:-180, 220:-220, None] == 1, (200, 200, 200), a*2).clip(0, 255).astype(np.uint8), None, fx=2, fy=2, interpolation=0))
path = np.ones(floor.shape, np.uint8)
for x, y in walk:
    for dx, dy in ((0, 0), (1, 0), (0, 1)):
        if (x+dx, y+dy) in walk: cv2.line(path, (x*16+8+180, y*16+8+60), ((x+dx)*16+8+180, (y+dy)*16+8+60), 0, 1)
np.save(out+'/way.npy', cv2.distanceTransform(path, cv2.DIST_L2, 5))
print('floor share %.2f'%floor.mean(), 'tiles to walk on', len(walk))
S = {k: cv2.imread(f, -1) for k in ('11', '1', '2') for f in glob.glob(f'{src}/chars/{k}_*.png')[:1]}
if len(S) < 3: sys.exit()                                                             # drawings of the characters are only for the picture of cave_post.py.  The world in the game does not need them
def cut(name, k, x, y):
    im = S[k]; n, lab, st, c = cv2.connectedComponentsWithStats(cv2.dilate((im[:, :, 3] > 20).astype(np.uint8), np.ones((3, 3), np.uint8))); i = 1+np.argmin(np.hypot(c[1:, 0]-x, c[1:, 1]-y)); l, t, w, h = st[i, :4]
    q = im[t:t+h, l:l+w].copy(); q[lab[t:t+h, l:l+w] != i] = 0; ys, xs = np.nonzero(q[:, :, 3] > 20); q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; cv2.imwrite(f'{out}/{name}.png', q); print(name, q.shape[1], q.shape[0], end='; ')
cut('mogA', '11', 88, 64); cut('mogB', '11', 232, 100); cut('mogC', '11', 16, 173); cut('mogD', '11', 124, 208); cut('mogE', '11', 16, 136); cut('mogF', '11', 160, 140); cut('terra_down', '1', 125, 248); cut('lockeA', '2', 124, 64); cut('lockeB', '2', 88, 64)
