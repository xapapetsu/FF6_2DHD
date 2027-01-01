"""What the plans of the South Figaro cave share (maps 329 to 333, see mine_place.py): slopes, doorways, and the steps that lead out of a room towards us."""
import math
import numpy as np
def ramp(v, a, za, b, zb): t = min(max((v-a)/(b-a), 0), 1); return za+(zb-za)*t
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
def floor_like(r, g, b): return (r > 22) & (r < 80) & (g > 27) & (g >= r-2) & (abs(b-r) < 15)      # the grey slate of this floor in the original picture
def stairway(y, a, b, zt, zb): return ramp(y, a, zt, b, zb)+1.6*max(0, min(1, (y-a)/3, (b-y)/3))      # feet on steps
# ways into the rock: middle of the opening, how far it is turned (0 looks straight at us, 90 degrees to the right), width and height inside, how deep it is
def ways(MOUTHS):
    def mouth_xy(m, u, v): x, y, a = MOUTHS[m][:3]; return x+u*math.cos(a)+v*math.sin(a), y-u*math.sin(a)+v*math.cos(a)      # u to the right along the opening, v forward out of it
    def mouth_uv(m, x, y): x0, y0, a = MOUTHS[m][:3]; return (x-x0)*math.cos(a)-(y-y0)*math.sin(a), (x-x0)*math.sin(a)+(y-y0)*math.cos(a)
    return mouth_xy, mouth_uv
def tunnels(MOUTHS, mouth_xy, names, k): return [(*[f(*[mouth_xy(m, u, v)[i] for u in (-9, 9) for v in (-d-6, -d+6)]) for f in (min, max) for i in (0, 1)], k) for m in names for d in range(4, MOUTHS[m][5], 9)]      # the floor goes on in there
# ways out towards us: column, y where the steps begin, height there, how steep, how much wider than one person on both sides
def exits(OUTS): return [(c, (y-1)/16, z, w) for c, y, z, s, w in OUTS.values()]
def outward(OUTS, c, y):                                                    # the height of the steps of a way out, or None
    for c0, y0, z, s, w in OUTS.values():
        if c == c0 and y+16 > y0 and y > y0-24: return lambda v, z=z, s=s, y0=y0: z-s*max(v-y0, 0)
def nothing(x, y, grow=0.): return np.zeros(np.shape(x), bool)              # no floor breaks here
