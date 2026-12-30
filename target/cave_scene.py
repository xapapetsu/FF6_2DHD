"""The moogle cave under Narshe, lit and built as the look the mod has to reach.  blender -b --factory-startup --python cave_scene.py -- <work folder>   then cave_post.py"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
out = sys.argv[sys.argv.index('--')+1]; EXPORT = 'export' in sys.argv; R = np.random.default_rng(7); X0, Y0, OX, OY = -180, -60, 232, 220
LOOK, PITCH, FOV, TALL = (238, 236), 42, 24, 240
floor, dist, rockd, north = [np.load(f'{out}/{n}.npy') for n in ('floor', 'dist', 'rockdist', 'north')]; FH, FW = floor.shape
at = lambda m, x, y: m[np.clip((y-Y0).astype(int), 0, FH-1), np.clip((x-X0).astype(int), 0, FW-1)]; P = lambda x, y, z=0: Vector((x-OX, OY-y, z))
STEPS = (328, 625, 545, 30)                                              # the steps to the lower way out: middle, foot, top (places on the original map) and how high they go
CLIMB = STEPS[3]/(STEPS[1]-STEPS[2])
DOORS = [(232, 142, 0, 52, 0), (328, 580, 17, 32, CLIMB)]                # the two ways out: middle, front, height of the floor, how deep the tunnel is built, how steeply its floor goes on climbing
def sight(x, y): return 200 if y < 300 else (y-(504-48*min(max((x-284)/38, 0), 1) if x < 322 else 424))*.9+7.5                          # nothing may stand higher here, or it hides more of the paths behind the lower door than meant
HIDDEN = {(18, 30), (18, 31), (19, 29), (19, 30)}                        # there the path runs behind the mountain the lower tunnel goes into: people vanish for a few steps
def behind(x, y): return x >= 14 and 28 <= y <= 32                                                                                       # and around those places the rock may hide them up to the hips
def lift(x, y): return min(max((STEPS[1]-y)/(STEPS[1]-STEPS[2]), 0), 1)*STEPS[3] if abs(x-STEPS[0]) < 12 and y > 545 else 0.                # how high people stand: only on the steps, the paths further north are level again
s = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
def add(name, d): o = bpy.data.objects.new(name, d); s.collection.objects.link(o); return o
# ---- broken stones: a few dozen different ones, each with worn, lighter edges
def stone(ratio, flat):
    bm = bmesh.new(); k = R.integers(4, 7); a0 = R.random()*6; sq = R.uniform(.72, 1)
    for z, r in (((0, 1), (.75, 1), (1, .84)) if flat else ((0, 1), (.5, 1.0), (.90, .93), (1, .80))):
        tilt = R.uniform(-.17, .17, 2) if z == 1 else (0, 0)
        for j in range(k): an = a0+(j+R.uniform(-.28, .28))*2*math.pi/k; q = r*R.uniform(.84, 1.1); x, y = math.cos(an)*q, math.sin(an)*q*sq; bm.verts.new((x, y, (z+x*tilt[0]+y*tilt[1])*ratio))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.16, verts=bm.verts[:], edges=bm.edges[:]); e = bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.055, segments=1, affect='EDGES', clamp_overlap=True); bm.faces.index_update(); worn = {f.index for f in e['faces']}
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.verts.index_update(); v = np.array([v.co[:] for v in bm.verts], np.float32); f = [[w.index for w in q.verts] for q in bm.faces]
    r = (v, np.concatenate(f), np.array([len(q) for q in f]), np.array([i in worn for i in range(len(f))], np.float32)); bm.free(); return r
TALLS, FLATS = [(t, [stone(t, False) for _ in range(12)]) for t in (1.5, 2.1, 2.8)], [stone(q, True) for q in (.35, .45, .6) for _ in range(10)]
class Pile:
    def __init__(p): p.v, p.l, p.n, p.c, p.b, p.k = [], [], [], [], [], 0
    def put(p, st, pos, r, tilt=.1, tone=None):
        v, l, n, w = st; m = Matrix.Rotation(R.random()*6.3, 3, 'Z'); m = Matrix.Rotation(R.uniform(-tilt, tilt), 3, 'X') @ Matrix.Rotation(R.uniform(-tilt, tilt), 3, 'Y') @ m
        p.v.append(v*r @ np.array(m).T.astype(np.float32)+np.array(pos, np.float32)); p.l.append(l+p.k); p.b.append(p.k); p.n.append(n); c = np.zeros((len(n), 4), np.float32); c[:, 0] = R.random() if tone is None else tone; c[:, 1] = w; c[:, 2] = R.random(len(n)); c[:, 3] = 1; p.c.append(c); p.k += len(v)
    def clear(p, room):                                                 # push stones out of the space people need; drop the few that will not fit
        moved = set()
        for turn in range(14):
            near = [j for j, v in enumerate(p.v) if v[:, 2].max() > .25 and v[:, 2].min() < TOP+4 and at(way, (v[:, 0].mean()+OX)[None], (OY-v[:, 1].mean())[None])[0] < 34]
            hit = {near[j] for j in touching([(p.v[j], p.l[j]-p.b[j], p.n[j]) for j in near], room)}
            if not hit: break
            for j in hit:
                c = p.v[j].mean(0); x, y = c[0]+OX, OY-c[1]; g = np.array([at(way, np.array([x+3]), np.array([y]))[0]-at(way, np.array([x-3]), np.array([y]))[0], at(way, np.array([x]), np.array([y+3]))[0]-at(way, np.array([x]), np.array([y-3]))[0]]); g = g/(np.linalg.norm(g)+1e-6)
                if turn >= 9 or p.v[j][:, 2].max() < 6: p.v[j][:, 2] -= 200                                     # small rubble in the way is simply not there
                else: p.v[j][:, 0] += g[0]*2.4; p.v[j][:, 1] -= g[1]*2.4
            moved |= hit
        print('CLEAR moved', len(moved), 'removed', sum(v[:, 2].max() < -50 for v in p.v), 'left touching', len(hit)); return hit
    def reveal(p, eyes):                                                # lower the stones that hide a walking person from the camera
        cut = set()
        for turn in range(20):
            near = [j for j, v in enumerate(p.v) if v[:, 2].max() > 1.1 and at(way, (v[:, 0].mean()+OX)[None], (OY-v[:, 1].mean())[None])[0] < 110]; own_ = np.repeat(near, [len(p.n[j]) for j in near]); vs, fs, k = [], [], 0
            for j in near: vs += p.v[j].tolist(); e = np.cumsum(p.n[j]); fs += [tuple((p.l[j][b-c_:b]-p.b[j]+k).tolist()) for b, c_ in zip(e, p.n[j])]; k += len(p.v[j])
            t, low = BVHTree.FromPolygons(vs, fs), set()
            for x, y in walk:
                up = lift(x*16+8, y*16+8); pts = [P(x*16+8+u, y*16+8-z*SLOPE, z+up) for u in (-9.5, -9, -5, -3, 0, 3, 5, 9, 9.5) for z in (1.3, 4, 5, 9, 10, 15, 16, 23) if (x, y) not in HIDDEN and (z > 9 or not behind(x, y))]
                for eye in eyes(x, y):
                    got = [own_[f] for q in pts for f in [t.ray_cast(eye, (q-eye).normalized(), (q-eye).length-.5)[2]] if f is not None]
                    low |= set(got)                                      # nobody's feet may disappear behind a rock
            for x, y, z, deep, climb in DOORS:                           # and the ways out have to be seen
                for q in [P(x+u, y+2.5, z+h) for u in (-15, -12, 12, 15) for h in (3, 9, 16, 24, 31)]+[P(x+u, y+2.5, z+35) for u in (-15, -5, 5, 15)]+[P(x+20+u, y+7.5, z+h) for u in (-3, 0, 3) for h in (26, 31, 37)]:
                    for eye in eyes(x//16, y//16+1)+eyes(x//16, y//16+4): f = t.ray_cast(eye, (q-eye).normalized(), (q-eye).length-.5)[2]; low |= {own_[f]} if f is not None else set()
            if not low: break
            for j in low: p.v[j][:, 2] -= 7
            cut |= low
        print('REVEAL lowered', len(cut), 'still hiding', len(low)); return cut
    def done(p, name, mat):
        v, l, n = np.concatenate(p.v), np.concatenate(p.l), np.concatenate(p.n); me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(l)); me.loops.foreach_set('vertex_index', l.astype(np.int32)); me.polygons.add(len(n)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(n)[:-1]].astype(np.int32)); me.update(calc_edges=True)
        me.attributes.new('st', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', np.concatenate(p.c).ravel()); me.polygons.foreach_set('use_smooth', np.zeros(len(n), bool)); me.materials.append(mat); return add(name, me)
# ---- room for people: wherever the game lets a character walk, nothing may enter a person-sized space
from mathutils.bvhtree import BVHTree
import json
LOW, TOP, HALF, SLOPE = 1.1, 28.5, 10, math.tan(math.radians(16)); walk = {tuple(q) for q in json.load(open(out+'/walk.json'))}; way = np.load(out+'/way.npy')
BOX = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4)]
def lane(x0, x1, y0, y1, z0=LOW, z1=TOP, lean=SLOPE, foot=0): return [tuple(P(x, y-(z-foot)*lean, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
people = [lane(x*16+8-HALF, (x+dx)*16+8+HALF, y*16+8-1.5, (y+dy)*16+8+1.5) for x, y in sorted(walk) for dx, dy in ((0, 0), (1, 0), (0, 1)) if (x+dx, y+dy) in walk and not lift(x*16+8, y*16+8)]
people += [lane(STEPS[0]-HALF, STEPS[0]+HALF, y, y+3, lift(STEPS[0], y)+LOW+1.9, lift(STEPS[0], y)+TOP, SLOPE, lift(STEPS[0], y)) for y in range(566, 630, 3)]            # on the steps the room climbs with them
def tree(blocks): return BVHTree.FromPolygons([v for b in blocks for v in b], [tuple(k*8+j for j in f) for k in range(len(blocks)) for f in BOX])
def touching(shapes, room):                                            # which shapes cross or sit inside the given boxes
    if not shapes: return set()
    vs, fs, own, k = [], [], [], 0
    for j, (v, l, n) in enumerate(shapes):
        vs += v.tolist(); e = np.cumsum(n); fs += [tuple((l[b-c:b]+k).tolist()) for b, c in zip(e, n)]; own += [j]*len(n); k += len(v)
    hit = {own[q] for q, _ in BVHTree.FromPolygons(vs, fs).overlap(tree(room))}
    v = np.array(vs); who = np.concatenate([np.full(len(q[0]), j) for j, q in enumerate(shapes)])
    for b in room:
        b = np.array(b); z0, z1 = b[0, 2], b[1, 2]; f = (v[:, 2]-z0)/(z1-z0); s_ = b[1]-b[0]; lo, hi = b.min(0), b.max(0); y0, y1 = b[[0, 2], 1].min(), b[[0, 2], 1].max()
        hit |= set(who[(f > 0) & (f < 1) & (v[:, 0] > lo[0]) & (v[:, 0] < hi[0]) & (v[:, 1]-f*s_[1] > y0) & (v[:, 1]-f*s_[1] < y1)].tolist())
    return hit
def spread(step, x0=X0+4, y0=Y0+4, x1=X0+FW-4, y1=Y0+FH-4):
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step*.88)); gx = gx+(np.arange(gx.shape[0])%2)[:, None]*step/2; return (gx+R.uniform(-.3, .3, gx.shape)*step).ravel(), (gy+R.uniform(-.3, .3, gy.shape)*step).ravel()
# ---- pixel-sized shades, worked out in 3D so nothing stretches
def material(name, ramp, fleck=None, rough=.9, fade=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25
    g, sn = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeVectorMath'); sn.operation = 'SNAP'; sn.inputs[1].default_value = (.5, .5, .5); l.new(g.outputs['Position'], sn.inputs[0])
    def noise(sc, det): q = n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; l.new(sn.outputs[0], q.inputs['Vector']); return q.outputs['Fac'] if 'Fac' in q.outputs else q.outputs[0]
    def mth(op, a, c): q = n.new('ShaderNodeMath'); q.operation = op; [l.new(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, c))]; return q.outputs[0]
    at_ = n.new('ShaderNodeAttribute'); at_.attribute_name = 'st'; sp = n.new('ShaderNodeSeparateColor'); l.new(at_.outputs['Color'], sp.inputs[0])
    v = mth('ADD', mth('ADD', mth('MULTIPLY', noise(.42, 3), .62), mth('MULTIPLY', noise(.07, 2), .34)), mth('ADD', mth('MULTIPLY', sp.outputs[0], .20), mth('ADD', mth('MULTIPLY', sp.outputs[1], .07), mth('MULTIPLY', sp.outputs[2], .13))))
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements; e[0].position, e[0].color = 0, (*ramp[0], 1); e[1].position, e[1].color = .44, (*ramp[1], 1)
    for i, c in enumerate(ramp[2:]): q = e.new(.44+.085*(i+1)); q.color = (*c, 1)
    l.new(v, r.inputs[0]); col = r.outputs[0]
    if fleck:
        k = mth('GREATER_THAN', mth('MULTIPLY', noise(.9, 0), noise(.12, 1)), .47); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(k, mx.inputs[0]); l.new(col, mx.inputs[6]); mx.inputs[7].default_value = (*fleck, 1); col = mx.outputs[2]
    if fade:                                                                                                     # the rock sinks into darkness above head height, so the cave has no visible end
        z = n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], z.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 24, 66, 1, .04; l.new(z.outputs[2], mr.inputs[0]); dk = n.new('ShaderNodeVectorMath'); dk.operation = 'SCALE'; l.new(col, dk.inputs[0]); l.new(mr.outputs[0], dk.inputs[3]); col = dk.outputs[0]
    l.new(col, b.inputs['Base Color']); return m
ROCK = material('rock', [(.030, .022, .034), (.055, .040, .056), (.090, .064, .078), (.140, .098, .102), (.205, .145, .132), (.30, .215, .175)], (.40, .19, .07), fade=True); COB = material('cobble', [(.034, .035, .042), (.056, .057, .068), (.084, .085, .098), (.118, .118, .132), (.160, .160, .172), (.22, .22, .23)], None, .62)
# ---- walls: courses of tall broken stones, each course set back a little, never so high that a path behind is hidden
pile = Pile(); H, BACK = 13, 3.6
for k in range(5):
    x, y = spread(7.0-.2*k); far = at(dist, x, y) > 62; keep = ~far | (R.random(len(x)) < .42); x, y = x[keep], y[keep]; d, nn = at(dist, x, y), at(north, x, y); room = np.minimum(nn*math.tan(math.radians(PITCH))-3, 400); ok = (d > 2.6+k*BACK+R.uniform(-1.5, 2.5, len(x))) & (d < 400) & ((k+1)*H < room+3) & ((d < 24+k*BACK) | ((k+2)*H > room) | (k == 4))
    ok &= (k < 2) | (nn > 90)
    for a, b, dd in zip(x[ok], y[ok], d[ok]):
        r = R.choice([R.uniform(4.5, 7), R.uniform(7, 11.5)]); r = min(r, 2.6+dd*.85) if dd < 62 else R.uniform(11, 16); t, fam = TALLS[R.integers(0, 3)]; top = (k+1)*H+R.uniform(-4, 4.5); pile.put(fam[R.integers(0, 12)], P(a, b, top-r*t), r, .10)
x, y = spread(3.4); d, q = at(rockd, x, y), at(floor, x, y)                                                    # rubble gathered at the wall feet
for a, b, e in zip(x, y, d):
    if e > .5 and R.random() < .62*math.exp(-e/4.2)+.012: r = R.uniform(.7, 2.7)*(1 if e < 7 else .6); pile.put(FLATS[R.integers(0, 30)] if R.random() < .5 else TALLS[0][1][R.integers(0, 12)], P(a, b, -.3), r, .5)
for _ in range(46): a, b = R.normal(236, 17), R.normal(182, 9); pile.put(FLATS[R.integers(0, 30)], P(a, b, -.2), R.uniform(.8, 3.0), .6) if at(floor, np.array([a]), np.array([b]))[0] and abs(a-232) > 11 else None   # what came down with her
def own(seed): global R; old = R; R = np.random.default_rng(seed); return old                                      # the doorways draw their own chances, so the rest of the cave stays as it is
def dusk(floor, back, start, run=9): return (floor-66*min(max((back-start)/run, 0), 1)+120)/255                   # what lies deeper in a tunnel gets darker, down to black (the add-on darkens bare rock high above its floor, so the floor is said to be lower there)
old = own(31)
for x, y, z, deep, climb in DOORS:
    for j, v in enumerate(pile.v):                                      # room for the tunnel and the steps
        a, b = v[:, 0]+OX-x, OY-v[:, 1]-y; inside = (np.abs(a) < 18) & (b < 5) & (b > -deep-3) & (v[:, 2] > z-1) & (v[:, 2] < z+(42 if z else 46)+climb*np.maximum(-b, 0)); c = v.mean(0); c = (c[0]+OX-x, OY-c[1]-y)
        if inside.any() or (abs(c[0]) < 18 and -deep < c[1] < 4 and v[:, 2].max() > z) or (z and abs(c[0]) < 13 and 0 < c[1] < 50 and v[:, 2].max() > 1): v[:, 2] -= 200
    gx, gy = spread(7.4, *((x-50, y-42, x+50, y+4) if not z else (274, 516, 398, 622))); far = at(way, gx, gy)                     # the mountain the tunnel goes into: rock beside the door, over it and up into the dark
    for a, b, d in zip(gx, gy, far):
        r = R.uniform(5.5, 10); t, fam = TALLS[R.integers(0, 3)]; u, back = abs(a-x), y-b; over = u < 18+r*.8 and back > -4
        if back > 0: d = max(d, 12+back*1.7)
        if over: b = min(b, y-r*.75-R.uniform(0, 1.5)); back = y-b
        if a > x and u < 27+r and -9 < back < 16+r and not over: continue                                                        # air around the lantern
        if (u < 13+r*1.05 and not over) or (not over and d < 2.4+r*.8) or (not z and not over and back < 3): continue
        if z: top = min(76+back*2.6-max(x-36-a, 0)*1.1 if back > 0 else min(14+2.4*d, 64+back*.9), sight(a-r*.4, b)+4, 100 if a < x or back < 14 else 128)+R.uniform(-6, 2)
        else: top = min(14+2.4*d+R.uniform(-5, 5)+(24 if over else 0), 86+R.uniform(-7, 3) if back < 18 else 128)
        low = z+(42.5+climb*(back+r) if z else 46.5) if over else -4
        for k in range(4 if over else 3):
            if top-low < (5 if over else 9): break
            q = min(r, (top-low)/t) if over else r; pile.put(fam[R.integers(0, 12)], P(a, b-k*.8, top-q*t), q, .09); top -= q*t*.72
    for v, c in zip(pile.v, pile.c):                                    # near the door the lantern shows more of the rock face; further up and to the sides it is as black as everywhere else
        q = v.mean(0); e = max(q[0]+OX-x-24, 0)*.8+max(OY-q[1]-642, 0) if z and q[0]+OX > 262 and OY-q[1] > 505 else math.hypot(max(abs(q[0]+OX-x)-20, 0), max(abs(OY-q[1]-y+6)-16, 0)); top = v[:, 2].max(); g = min(max(top-20, 0), 46)*min(max(1-(e-12)/40, 0), 1)
        if (z and 262 < q[0]+OX < x+24 and 505 < OY-q[1] < 600) or (not z and abs(q[0]+OX-x) < 54 and OY-q[1] < 172): g = max(g, top-48)     # no stone may be a black hole in front of lit rock or of the paths behind
        if g > 2 and top-g < 50: c[:, 3] = (g+120)/255
R = old
cob = Pile(); x, y = spread(4.7)
for a, b, q in zip(x, y, at(dist, x, y)):
    if q < 5: r = R.uniform(2.7, 3.8); cob.put(FLATS[R.integers(0, 30)], P(a, b, R.uniform(-.35, .22)-r*.42), r, .05)
cob.v = [np.column_stack([v[:, :2], np.minimum(v[:, 2], .42)]).astype(np.float32) for v in cob.v]
old, tunnel = own(32), Pile()
for x, y, z, deep, climb in DOORS:                                      # the floor of the tunnels
    for v, c in zip(cob.v, cob.c):
        q = v.mean(0); back = y-(OY-q[1])
        if abs(q[0]+OX-x) < 17 and 1 < back < deep+4 or z and abs(q[0]+OX-x) < 11 and -46 < back < 2: v[:, 2] -= 50     # the tunnel has a floor of its own, and nothing is needed under the steps
    for b in np.arange(1.2, deep, 4.2) if not climb else ():
        for u in np.arange(-14, 14.1, 4.6): r = R.uniform(2.9, 3.9); tunnel.put(FLATS[R.integers(0, 30)], P(x+u+R.uniform(-.8, .8), y-b+R.uniform(-.7, .7), z+R.uniform(-.3, .2)-r*.42), r, .05); tunnel.v[-1][:, 2] = np.minimum(tunnel.v[-1][:, 2], z+.42); tunnel.c[-1][:, 3] = dusk(z, b, 30)
tunnel.done('tunnel', ROCK)
R = old
cob.done('cobbles', COB); me = bpy.data.meshes.new('ground'); me.from_pydata([(-420, -700, -1.1), (420, -700, -1.1), (420, 400, -1.1), (-420, 400, -1.1)], [], [(0, 1, 2, 3)]); me.materials.append(COB); add('ground', me)
# ---- timber, lanterns
WOOD = material('wood', [(.040, .022, .012), (.075, .042, .022), (.115, .066, .034), (.165, .098, .050), (.225, .140, .075), (.30, .20, .11)]); IRON = material('iron', [(.02, .02, .022), (.03, .03, .034), (.045, .046, .05), (.06, .06, .066), (.08, .08, .085), (.11, .11, .11)], None, .5); boxes = {}
def beam(mat, a, b, w, h=None, dark=1, name='b'):
    a, b = Vector(a), Vector(b); d = (b-a); ln = d.length; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector((v.co.x*w, v.co.y*(h or w), v.co.z*ln))) for v in bm.verts]; bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(w, h or w)*.12, segments=1, affect='EDGES')
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.materials.append(mat); c = np.zeros((len(me.polygons), 4), np.float32); c[:, 0] = R.random(); c[:, 2] = R.random(len(c)); c[:, 3] = dark; me.attributes.new('st', 'FLOAT_COLOR', 'FACE').data.foreach_set('color', c.ravel()); o = add(name, me); o.location = (a+b)/2; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o
lamps = []
def lantern(p, power):
    for dz, w, h in ((2.7, 3.4, .7), (-2.5, 3.1, .6)): beam(IRON, p+Vector((0, 0, dz-h/2)), p+Vector((0, 0, dz+h/2)), w)
    beam(IRON, p+Vector((0, 0, 3)), p+Vector((0, 0, 5.2)), .4)
    for a in (-1.25, 1.25):
        for b in (-1.25, 1.25): beam(IRON, p+Vector((a, b, -2.3)), p+Vector((a, b, 2.5)), .32)
    lamps.append((p, power))
def doorway(x, y, z, deep, climb, power, glow):                                                                    # sets of timber with boards behind them and a roof of planks, going on into the dark; a light further in shows that there is a way
    up, start = 3 if climb else 7, deep-10 if climb else 30; floor = lambda b: z+climb*max(b, 0); roof = lambda b: min(floor(b)+38.3+up, sight(x-8, y-b)); look = lambda b: dict(mat=WOOD, dark=1) if b < start else dict(mat=ROCK, dark=dusk(floor(b), b, start))
    for back, half, th in ((0, 13.6, 4.2), (13, 13.3, 3.4), (26, 13.3, 3.4), (39, 13.3, 3.4)):
        if back > deep: continue
        q = lambda u, h: P(x+u, y-back, h); f, h, k = floor(back), roof(back), look(back); e = 6.4 if not back else 2
        for sd in (-1, 1): beam(a=q(sd*half, f-3), b=q(sd*(half-.3), h-4.9), w=th, **k); beam(a=q(sd*(half-1), h-11.3), b=q(sd*8.2, h-5.3), w=1.9, **k)
        beam(a=q(-half-e, h-3.1), b=q(half+e, h-3.1+R.uniform(-.4, .5)), w=th+.3, **k)
    for sd in (-1, 1): beam(COB, P(x+sd*13.6, y, z-(14 if climb else .6)), P(x+sd*13.6, y, z+1.3), 6.2)              # a stone under each post
    for sd in (-1, 1):
        for a, b in zip([-1.5, *np.arange(6, deep, 6.5)], [*np.arange(6, deep, 6.5), deep]):
            for h in np.arange(floor(a)+2.6-(5.3 if climb else 0), roof((a+b)/2)-.5, 5.3): t = R.uniform(-.3, .3); beam(a=P(x+sd*(16.1+t), y-a, h), b=P(x+sd*(16.1+t), y-b, h+R.uniform(-.3, .3)), w=1.1, h=5.5, **look((a+b)/2))
    for back in np.arange(-3.4, deep, 5.6): t = R.uniform(-1.2, 1.2); beam(a=P(x-19.5+t, y-back, roof(back)), b=P(x+19.5+t, y-back, roof(back)+R.uniform(-.4, .4)), w=5.9, h=3.6 if climb else 1.3, **look(back))
    beam(ROCK, P(x-18, y-deep, (floor(deep)+roof(deep))/2), P(x+18, y-deep, (floor(deep)+roof(deep))/2), 2, roof(deep)-floor(deep)+4, dark=dusk(floor(deep), 99, 1))
    beam(WOOD, P(x+20.2, y-1, z+38+up), P(x+20.2, y+7.4, z+37.6+up), 1.7); lantern(P(x+20.2, y+5.6, z+29.6+up), power); b = 9 if climb else 20; lamps.append((P(x+9, y-b, roof(b)-4.5), glow))
def steps(x, foot, top):                                                                                           # a timber edge and trodden stones behind it, step by step, also through the door and up the tunnel
    d = 3/CLIMB
    for i in range(int((foot-top)/d)):
        y, t = foot-d*i, 3*(i+1); beam(WOOD, P(x-11.6+R.uniform(-.5, .5), y-1.2, t-1.5), P(x+11.6+R.uniform(-.5, .5), y-1.2, t-1.45), 2.5, 3.1, name='step'); e = -11.4
        while e < 11.4-.5: w = e+R.uniform(5, 10); w = 11.4 if w > 7.6 else w; beam(COB, P(x+(e+w)/2, y-1.7-d/2, t-6), P(x+(e+w)/2+R.uniform(-.1, .1), y-1.7-d/2, t-.25+R.uniform(-.25, .1)), w-e-.25, d-.5, name='step'); e = w
def post(x, y, side, power, h=39.5):
    p = P(x, y); beam(WOOD, p-Vector((0, 0, 1)), p+Vector((0, 0, h)), 1.9); beam(WOOD, p+Vector((-side*2, 0, h-1.8)), p+Vector((side*8.4, 0, h-1.4)), 1.3); beam(WOOD, p+Vector((0, 0, h-7)), p+Vector((side*5.4, 0, h-2)), 1); lantern(p+Vector((side*7, 0, h-7.6)), power)
old = own(33); [doorway(*q, *p) for q, p in zip(DOORS, ((4.6e4, 3e4), (4.6e4, 3.4e4)))]; steps(328, 622, 549); R = old
post(265, 283, -1, 7.0e4)            # few lamps on purpose: there should be dark stretches between them
def near(x, y, side, power):                                            # a lantern post beside the path, as close to the wanted spot as the walkway allows
    gy, gx = np.mgrid[y-34:y+35, x-34:x+35]; gx, gy = gx.ravel(), gy.ravel(); ok = (at(way, gx, gy) > 14.5) & (at(way, gx, gy) < 24) & (at(way, gx+side*7, gy) < at(way, gx, gy)+1); j = np.argmin(np.where(ok, np.hypot(gx-x, gy-y), 1e9)); assert ok[j], (x, y); post(int(gx[j]), int(gy[j]), side, power); return int(gx[j]), int(gy[j])
print('LAMPS', [near(*q) for q in ((166, 452, 1, 6.0e4),)])
for a, b, c, d, z in ((203, 157, 217, 152, .8), (249, 157, 261, 151, .8), (202, 152, 214, 156, 1.6), (277, 192, 281, 178, 1)): beam(WOOD, P(a, b, z), P(c, d, z+R.uniform(-.6, 3)), 2.4, .8)   # broken planks from the floor above
m = bpy.data.materials.new('glass'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .4, .1, 1); b.inputs['Emission Color'].default_value = (1, .36, .075, 1); b.inputs['Emission Strength'].default_value = 7
for p, power in lamps:
    o = beam(m, p-Vector((0, 0, 2)), p+Vector((0, 0, 2.2)), 2.1); o.visible_shadow = False; d = bpy.data.lights.new('lamp', 'POINT'); d.energy = power; d.color = (1, .50, .20); d.shadow_soft_size = 1.2; add('lamp', d).location = p
# ---- the hole she fell through: cold light from above
d = bpy.data.lights.new('shaft', 'SPOT'); d.energy = 1.15e6; d.color = (.55, .78, 1); d.spot_size = math.radians(17); d.spot_blend = .55; d.shadow_soft_size = 5; o = add('shaft', d); top, foot = P(210, 146, 210), P(228, 178, 0); o.location = top; o.rotation_euler = (top-foot).to_track_quat('Z', 'Y').to_euler()
bm = bmesh.new(); bmesh.ops.create_cone(bm, segments=48, radius1=27, radius2=9, depth=(top-foot).length, cap_ends=False); me = bpy.data.meshes.new('ray'); bm.to_mesh(me); bm.free(); ray = add('ray', me); ray.location = (top+foot)/2; ray.rotation_euler = (top-foot).to_track_quat('Z', 'Y').to_euler(); ray.visible_shadow = False; me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
m = bpy.data.materials.new('ray'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); lw, pw, em, tr, ad, mo = [n.new('ShaderNode'+q) for q in ('LayerWeight', 'Math', 'Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]; lw.inputs[0].default_value = .5; pw.operation = 'POWER'
iv = n.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; l.new(lw.outputs['Facing'], iv.inputs[1]); l.new(iv.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 2.2; ml = n.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .035; l.new(pw.outputs[0], ml.inputs[0]); em.inputs[0].default_value = (.50, .76, 1, 1); l.new(ml.outputs[0], em.inputs[1]); l.new(em.outputs[0], ad.inputs[0]); l.new(tr.outputs[0], ad.inputs[1]); l.new(ad.outputs[0], mo.inputs[0]); m.surface_render_method = 'BLENDED'; me.materials.append(m)
d = bpy.data.lights.new('fill', 'SUN'); d.energy = .42; d.color = (.40, .50, 1); d.angle = .2; add('fill', d).rotation_euler = Vector((-.45, .55, .70)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.16, .17, .34, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .22
def person(name, x, y, flip=False, z=0, lying=False):                                                            # one sprite pixel is one unit, the same as in the game
    im = bpy.data.images.load(f'{out}/{name}.png') if os.path.exists(f'{out}/{name}.png') else bpy.data.images.new(name, *((26, 17) if lying else (18, 27))); wd, tall = im.size; p = P(x, y, .5+z); lean = math.radians(72 if lying else 16); up = Vector((0, math.sin(lean), math.cos(lean)))*tall; h = Vector((wd/2, 0, 0)); me = bpy.data.meshes.new(name); me.from_pydata([p-h, p+h, p+h+up, p-h+up], [], [(0, 1, 2, 3)]); me.uv_layers.new().data.foreach_set('uv', [1, 0, 0, 0, 0, 1, 1, 1] if flip else [0, 0, 1, 0, 1, 1, 0, 1])
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; i = n.new('ShaderNodeTexImage'); i.image = im; i.interpolation = 'Closest'; sc = n.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = .62; l.new(i.outputs[0], sc.inputs[0]); l.new(sc.outputs[0], b.inputs['Base Color']); l.new(i.outputs[1], b.inputs['Alpha']); l.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .10; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m); add(name, me)
SPOTS = [('terra_down', 13, 11, 0), ('lockeA', 15, 13, 0), ('mogA', 11, 12, 1), ('mogC', 13, 13, 0), ('mogE', 16, 12, 0), ('mogA', 15, 10, 1), ('mogD', 14, 15, 0), ('mogF', 15, 17, 1), ('mogA', 12, 19, 0), ('mogC', 17, 18, 1), ('mogE', 20, 19, 0)]   # tiles, as the game would place them
assert all((x, y) in walk for _, x, y, _ in SPOTS), 'somebody stands where the game does not let them'
cast = []
for n_, x_, y_, f_ in SPOTS: person(n_, x_*16+8, y_*16+8, bool(f_), z=.1, lying='down' in n_); cast.append((n_, bpy.context.scene.collection.objects[-1]))
def shape(o): me = o.data; q = np.array([o.matrix_world @ v.co for v in me.vertices], np.float32); return q, np.array([j for f in me.polygons for j in f.vertices]), np.array([len(f.vertices) for f in me.polygons])
bpy.context.view_layer.update(); props = [o for o in s.objects if o.name.split('.')[0] == 'b']
keep = [lane(p.x+OX-3.2, p.x+OX+3.2, OY-p.y-3.2, OY-p.y+3.2, p.z-4, p.z+6, 0) for p, _ in lamps]                    # lanterns need air around them too
keep += [lane(x*16+8-14, x*16+8+14, y*16+8-19, y*16+10, .3, 8, 0) for n_, x, y, _ in SPOTS if 'down' in n_]; D = TALL/2/math.tan(math.radians(FOV/2)); r = math.radians(PITCH); off = Vector((0, -D*math.cos(r), D*math.sin(r)))
keep += [lane(x-17.5, x+17.5, y-deep, y+2, z+.9, z+31, 0) for x, y, z, deep, climb in DOORS]                 # and no stone may stand in the tunnels
pile.clear(people+keep)
for again in range(5):                                                  # moving a stone out of the way can put it in front of somebody, so repeat until neither happens
    if not pile.reveal(lambda x, y: [P(x*16+8, y*16+8, lift(x*16+8, y*16+8))+off, P(min(max(x*16+8, 176), 320), min(max(y*16+8, 90), 662), lift(x*16+8, y*16+8))+off]+([P(*LOOK)+off] if 9 <= y <= 23 else [])): break
    pile.clear(people+keep)
rock = pile.done('rock', ROCK); bpy.context.view_layer.update()
bad = touching([shape(o) for o in props], people); print('CHECK timber and lanterns in the walkway:', len(bad), [tuple(round(k) for k in (props[j].location.x+OX, OY-props[j].location.y, props[j].location.z)) for j in sorted(bad)][:8])
solid = [rock, s.objects['cobbles']]+props; T = [BVHTree.FromPolygons(q.tolist(), [tuple(f) for f in np.split(l, np.cumsum(n)[:-1])]) for q, l, n in map(shape, solid)]
met = []
for n_, o in cast:
    q, l, n = shape(o); t = BVHTree.FromPolygons(q.tolist(), [(0, 1, 2, 3)]); hits = [solid[j].name for j, k in enumerate(T) if k.overlap(t)]; met += [(n_, hits)] if hits else []
print('CHECK people who touch something:', met or 'none')
c = add('cam', bpy.data.cameras.new('cam')); s.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(FOV); c.data.clip_start = 5; c.data.clip_end = 4000; D = TALL/2/math.tan(math.radians(FOV/2)); r = math.radians(PITCH); c.location = P(*LOOK)+Vector((0, -D*math.cos(r), D*math.sin(r))); c.rotation_euler = (math.pi/2-r, 0, 0)
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 64; s.render.filter_size = .8; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1920, 1080; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'
def shot(name):
    s.render.filepath = f'{out}/{name}.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s.render.filepath); q = np.empty(1920*1080*4, np.float32); im.pixels.foreach_get(q); np.save(f'{out}/{name}.npy', q.reshape(1080, 1920, 4)[::-1])
bpy.context.view_layer.update(); eye = c.matrix_world.translation; seen = {}
for x_, y_ in sorted(walk):                                             # how much of a person can be seen from the camera on each tile
    up = lift(x_*16+8, y_*16+8); eye = P(x_*16+8, y_*16+8, up)+off                                        # the game's camera follows whoever is walking
    pts = [P(x_*16+8+u, y_*16+8-z*SLOPE, z+up) for u in (-9, -3, 3, 9) for z in (1.3, 4, 9, 15, 23)]; seen[x_, y_] = sum(all(t.ray_cast(eye, (p-eye).normalized(), (p-eye).length-.5)[0] is None for t in T) for p in pts)/len(pts)
print('SIGHT tiles', len(seen), 'fully seen', sum(v > .99 for v in seen.values()), 'partly hidden', {k: round(v, 2) for k, v in seen.items() if v < .99})
if EXPORT:                                                              # everything the add-on needs to draw the cave inside the game
    import struct
    V, N, S = [], [], []
    for o, kind in [(rock, 0), (s.objects['cobbles'], 1), (s.objects['ground'], 1)]+[(o, {'wood': 2, 'iron': 3, 'glass': 4, 'cobble': 1, 'rock': 0}[o.data.materials[0].name]) for o in props+[o for o in s.objects if o.name.split('.')[0] in ('step', 'tunnel')]]:
        q, l, n = shape(o); q = q.astype(np.float32); e = np.cumsum(n); b0 = e-n; st = np.zeros((len(n), 4), np.float32)
        if 'st' in o.data.attributes: tmp = np.empty(len(n)*4, np.float32); o.data.attributes['st'].data.foreach_get('color', tmp); st = tmp.reshape(-1, 4)
        i = np.concatenate([np.arange(c_-2) for c_ in n]) if n.max() > 3 else np.zeros(len(n), int); f = np.repeat(np.arange(len(n)), n-2); a_, b_, c_ = q[l[b0[f]]], q[l[b0[f]+i+1]], q[l[b0[f]+i+2]]
        nr = np.cross(b_-a_, c_-a_); ln = np.linalg.norm(nr, axis=1); fn = np.zeros((len(n), 3)); np.add.at(fn, f, nr); fn /= np.linalg.norm(fn, axis=1)[:, None]+1e-9; top = np.maximum(np.maximum(a_[:, 2], b_[:, 2]), c_[:, 2])
        ok = (ln > 1e-4) & (top > -1.15) & ~((fn[f, 2] < -.6) & (top < 3)); V.append(np.stack([a_, b_, c_], 1)[ok].reshape(-1, 3)); N.append(np.repeat(np.column_stack([fn[f][ok]*127, np.full(ok.sum(), kind)]), 3, 0)); S.append(np.repeat(np.clip(st[f][ok], 0, 1)*255, 3, 0))
    V, N, S = np.concatenate(V).astype('<f4'), np.concatenate(N).round().astype('i1'), np.concatenate(S).round().astype('u1'); rec = np.empty(len(V), [('p', '<f4', 3), ('n', 'i1', 4), ('s', 'u1', 4)]); rec['p'], rec['n'], rec['s'] = V, N, S
    with open(out+'/cave.world', 'wb') as f:                                             # places in the file count from where the game starts to show this map: column 1 of the original
        f.write(b'F6W1'+struct.pack('<4i', len(V), len(lamps), 464, 752)+struct.pack('<4f', OX-16, OY, PITCH, FOV)+struct.pack('<4f', TALL, 0, 0, 0))
        for p, power in lamps: f.write(struct.pack('<4f', *p, power))
        f.write(struct.pack('<8f', *P(210, 146, 210), 1.15e6, *P(228, 178, 0), math.radians(17))); f.write(rec.tobytes())
    with open(out+'/cave.heights', 'wb') as f:                                              # how high people stand on every tile the game shows (29 by 47, from column 1 on), for both of the game's levels
        f.write(b'F6H1'+struct.pack('<2i', 29, 47)); f.write(np.round(np.array([[[lift(c*16+24, y+.5) for y in range(47*16)] for c in range(29)]]*2)*100).astype('<i2').tobytes())
    print('EXPORT triangles', len(V)//3, 'lamps', len(lamps), 'MB', round((len(rec)*20)/1e6, 1), 'SCENE OK stones', len(pile.n), 'cobbles', len(cob.n)); sys.exit()
shot('light'); ray.hide_render = True; m = bpy.data.materials.new('z'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); a, e, o = n.new('ShaderNodeCameraData'), n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial'); l.new(a.outputs['View Z Depth'], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
bpy.context.view_layer.material_override = m; s.eevee.taa_render_samples = 1; shot('depth'); bpy.context.view_layer.update(); np.save(f'{out}/focus.npy', np.array([-(c.matrix_world.inverted() @ P(238, 214, 8)).z])); print('SCENE OK stones', len(pile.n), 'cobbles', len(cob.n))
