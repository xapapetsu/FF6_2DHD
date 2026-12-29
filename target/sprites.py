"""Cut characters out of our own F9 captures, only to stand them in the target picture. usage: sprites.py <out folder>"""
import cv2, numpy as np, os, sys
C = os.path.dirname(os.path.abspath(__file__))+'/../captures/'; K = 2560/1456
for name, f, box in (('terra', '20261229_145112.png', (684, 258, 772, 408)), ('locke', '20261229_145116.png', (593, 530, 676, 678)), ('celes', '20261229_145116.png', (678, 530, 778, 678)),
                     ('edgar', '20261229_145116.png', (868, 530, 968, 678)), ('sabin', '20261229_145116.png', (966, 530, 1062, 678))):
    x0, y0, x1, y1 = [int(v*K) for v in box]; a = cv2.imread(C+f)[y0:y1, x0:x1]; h, w = a.shape[:2]
    line = cv2.morphologyEx((a.max(2) < 40).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); m = np.zeros((h+2, w+2), np.uint8); m[1:-1, 1:-1] = line
    for x in range(w):
        for y in (0, h-1):
            if not m[y+1, x+1]: cv2.floodFill(line.copy(), m, (x, y), 2, flags=4 | (2 << 8) | cv2.FLOODFILL_MASK_ONLY)
    for y in range(h):
        for x in (0, w-1):
            if not m[y+1, x+1]: cv2.floodFill(line.copy(), m, (x, y), 2, flags=4 | (2 << 8) | cv2.FLOODFILL_MASK_ONLY)
    fg = cv2.morphologyEx((m[1:-1, 1:-1] != 2).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg); k = 1+np.argmax(st[1:, 4]); fg = lab == k; edge = cv2.erode(fg.astype(np.uint8), np.ones((3, 3), np.uint8)) == 0; snow = (a[:, :, 0].astype(int) > 150) & (a[:, :, 0].astype(int)-a[:, :, 2] > 18) & (a[:, :, 1].astype(int)-a[:, :, 2] > 8); m2 = np.zeros((h+2, w+2), np.uint8); m2[1:-1, 1:-1] = ~(snow | ~fg); m2 = m2.copy(); cv2.floodFill(np.zeros((h, w), np.uint8), m2, (0, 0), 2, flags=4 | (2 << 8) | cv2.FLOODFILL_MASK_ONLY); fg &= m2[1:-1, 1:-1] != 2; x, y, bw, bh = st[k, :4]
    cv2.imwrite(f'{sys.argv[1]}/{name}.png', np.dstack([a, fg*255]).astype(np.uint8)[y:y+bh, x:x+bw]); print(name, bw, bh, end='; ')
print()
