"""Crystals, shared by the caves of Narshe: broken shards and clusters that grow out of one spot."""
from mine_kit import *
ICE = 15                                                                     # see-through, see native/world.hlsl.  Shades: how milky, worn edge, a number of its own.  Every piece has to be closed all around, or its thickness comes out wrong

def _shard(sides, sharp):                                                    # one crystal of radius 1 and length 1, broken off unevenly
    bm = bmesh.new(); a0 = R.random()*6; f = [R.uniform(.80, 1.12) for _ in range(sides)]; a = [a0+(j+R.uniform(-.22, .22))*2*math.pi/sides for j in range(sides)]; tip = R.uniform(-.28, .28, 2)
    for z, r in ((0, .92), (.30, 1.), (sharp, .84)):
        for j in range(sides): bm.verts.new((math.cos(a[j])*f[j]*r, math.sin(a[j])*f[j]*r, z+(R.uniform(-.07, .07) if z > .3 else 0)))
    for j in range(2 if sides > 5 else 1): bm.verts.new((tip[0]+(j*.16), tip[1]-j*.10, 1-j*.03))
    h = bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=list({v for v in h['geom_interior']+h['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=.10, verts=bm.verts[:], edges=bm.edges[:])
    worn = set(bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.034, segments=1, affect='EDGES', clamp_overlap=True)['faces']); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); T, S = [], []
    for q in bm.faces: v = [np.array(p.co[:]) for p in q.verts]; [(T.append((v[0], v[i+1], v[i+2])), S.append(float(q in worn))) for i in range(len(v)-2)]
    bm.free(); return np.array(T), np.array(S)
SHARDS = [_shard(s, z) for s in (5, 6, 6, 7) for z in (.62, .72, .82)]
def shard(p, d, r, long, milky=.25, own=None):
    t, w = SHARDS[R.integers(0, len(SHARDS))] if own is None else own; z = unit(d); x = unit(np.cross(z, R.normal(size=3))) if own is None else unit(np.cross((0, 1, 0), z)); G.add((t*(r, r, long)) @ np.stack([x, np.cross(z, x), z])+np.asarray(p, float), ICE, np.column_stack([np.full(len(t), milky), w, np.full(len(t), R.random())]))
def cluster(x, y, z, size, n, lean=(0, 0), milky=.25, wide=1.):               # crystals that grow out of one spot, the longest in the middle
    for i in range(n):
        a = R.uniform(0, 6.3); s = size*(1 if i == 0 else R.uniform(.28, .74)); o = 0 if i == 0 else size*R.uniform(.12, .30)*wide; k = 0 if i == 0 else R.uniform(.25, .75); shard(P(x+math.cos(a)*o, y-math.sin(a)*o*.8, z-2-s*.12), (lean[0]+math.cos(a)*k, -lean[1]+math.sin(a)*k, 1), max(s*R.uniform(.13, .19), 1.1), s, milky)
