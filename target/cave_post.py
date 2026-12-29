"""Haze, glow, lens blur, drifting dust and grading on top of cave_scene.py. Plain image maths, so the same steps can run as a shader in the game.
  post.py <work folder> <out.png>"""
import cv2, numpy as np, sys
d, dst = sys.argv[1:3]; c = np.load(d+'/light.npy')[:, :, :3].copy(); z = np.load(d+'/depth.npy')[:, :, 0].copy(); F = float(np.load(d+'/focus.npy')[0]); h, w = z.shape; z[z < 1] = 3000
B = lambda a, r: cv2.GaussianBlur(a, (0, 0), r) if r < 12 else cv2.resize(cv2.GaussianBlur(cv2.resize(a, (w//4, h//4), interpolation=cv2.INTER_AREA), (0, 0), r/4), (w, h))
far = 1-np.exp(-np.clip(z-F-10, 0, None)/210); fog = np.array([.003, .004, .008], np.float32); c = c*(1-far[..., None])+fog*far[..., None]          # haze thickens with distance
hot = np.clip(c-.55, 0, 6); glow = B(hot, 5)*.30+B(hot, 20)*.42+B(hot, 70)*.80
coc = np.where(z > F, np.clip((z-F-34)/130, 0, 1), np.clip((F-z-62)/95, 0, 1)); near = np.where(z < F, coc, 0).astype(np.float32); near = np.maximum(near, B(near, 14)*1.15).clip(0, 1); k = np.maximum(np.where(z > F, coc, 0), near).astype(np.float32)
L = [c, B(c, 2.2), B(c, 5), B(c, 10)]; q = k*3; o = np.zeros_like(c)
for i in range(4): o += L[i]*np.clip(1-np.abs(q-i), 0, 1)[..., None]
o += glow; rng = np.random.default_rng(3)
for cnt, size, soft, amp in ((90, .7, .9, .10), (26, 1.3, 1.8, .12), (7, 6, 6, .05)):                                                              # dust: far, middle, close to the lens
    a = np.zeros((h, w), np.float32)
    for x, y, r in zip(rng.uniform(0, w, cnt), rng.uniform(0, h, cnt), rng.uniform(.7, 1.3, cnt)): cv2.circle(a, (int(x*8), int(y*8)), int(size*r*8), 1, -1, cv2.LINE_AA, 3)
    o += B(a, soft)[..., None]*amp*(np.array([.55, .75, 1])*.55+B(o.astype(np.float32), 20)*1.6)
yy, xx = np.mgrid[0:h, 0:w]; v = np.hypot((xx/w-.5)*1.05, (yy/h-.48)*1.12); o *= (1-.72*np.clip((v-.28)/.46, 0, 1)**1.3)[..., None]
o = o*1.9; o = np.clip(o*(2.51*o+.03)/(o*(2.43*o+.59)+.14), 0, 1); y = o@np.array([.2126, .7152, .0722]); o = np.clip(y[..., None]+(o-y[..., None])*1.08, 0, 1)
o = np.where(o < .0031308, o*12.92, 1.055*np.maximum(o, 1e-6)**(1/2.4)-.055); cv2.imwrite(dst, (o[:, :, ::-1]*255+.5).astype(np.uint8))
y = o@np.array([.2126, .7152, .0722]); e = np.concatenate([y[:h//8].ravel(), y[-h//8:].ravel(), y[:, :w//8].ravel(), y[:, -w//8:].ravel()]).mean()
print('mean %.2f  dark %.0f%%  very bright %.1f%%  centre %.2f edge %.2f'%(y.mean(), (y < .1).mean()*100, (y > .6).mean()*100, y[h//3:2*h//3, w//3:2*w//3].mean(), e))
