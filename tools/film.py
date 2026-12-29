"""Reads a film made with F10 and finds frames that jump out.
  python film.py <film.raw> <sheet.png> [first frame] [number of frames] [every nth]   -> a sheet of frames
  python film.py <film.raw>                                                             -> list of sudden changes"""
import sys, struct, numpy as np, cv2
b = np.memmap(sys.argv[1], np.uint8, 'r'); w, h = struct.unpack('<2i', bytes(b[:8])); n = w*h*3+4; N = (len(b)-8)//n
get = lambda i: b[8+i*n+4:8+(i+1)*n].reshape(h, w, 3)[..., ::-1]; at = lambda i: struct.unpack('<f', bytes(b[8+i*n:8+i*n+4]))[0]; t0 = at(0)
if len(sys.argv) < 3:
    F = [cv2.resize(np.ascontiguousarray(get(i)), (120, 68), interpolation=cv2.INTER_AREA).astype(np.float32) for i in range(N)]
    print(N, 'frames,', round(at(N-1)-t0, 2), 'seconds')
    for i in range(1, N-1):
        d = np.abs(F[i]-F[i-1]).max(2); alone = np.minimum(d, np.abs(F[i+1]-F[i]).max(2)); k = min(6, N-1-i); back = np.abs(F[i-1]-F[min(i+k, N-1)]).max(2)
        if d.mean() > 1.2 or (alone > 40).mean() > .002: print(f'{i:4d} {at(i)-t0:6.2f}s change {d.mean():5.1f}  places that jump and jump back {(alone > 40).sum():4d}  brightness {F[i].mean():5.1f}  after {k} frames different by {back.mean():.1f}')
else:
    a, c, e = [int(v) for v in (sys.argv[3:]+['0', '16', '1'][len(sys.argv)-3:])][:3]; T = []
    for i in range(a, min(N, a+c*e), e): im = np.ascontiguousarray(get(i)).copy(); cv2.putText(im, f'{i}  {at(i)-t0:.2f}s', (6, 16), 0, .5, (255, 255, 255), 1); T.append(im)
    while len(T) % 4: T.append(np.zeros_like(T[0]))
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(T[i:i+4]) for i in range(0, len(T), 4)])); print(sys.argv[2])
