"""One finished corner of Narshe, drawn by Blender's real-time renderer. This is the look the mod has to reach.
  blender -b --factory-startup --python scene.py -- <file.terrain> <work folder>      then post.py adds fog, blur and glow"""
import bpy, math, struct, sys, random
import numpy as np
from mathutils import Vector
src, out = sys.argv[sys.argv.index('--')+1:][:2]; random.seed(4)
LOOK, PITCH, FOV, TALL = (372, 128), 38, 25, 235                       # map pixel in the middle, camera angle, lens, units visible top to bottom
f = open(src, 'rb'); assert f.read(4) == b'F6T2'
tw, th, nv, nt, rw, rh, pad, step, sw, sh = struct.unpack('<10i', f.read(40)); rd = lambda t, n: np.frombuffer(f.read(n*4), t)
v = rd('<f4', nv*3).reshape(-1, 3).copy(); uv = rd('<f4', nv*2).reshape(-1, 2); t = rd('<i4', nt); f.read(sw*sh); px = np.frombuffer(f.read(tw*th*4), np.uint8); v[:, 2] *= -1
s = bpy.context.scene; [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]
def add(name, data): o = bpy.data.objects.new(name, data); s.collection.objects.link(o); return o
def nodes(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
me = bpy.data.meshes.new('land'); me.vertices.add(nv); me.vertices.foreach_set('co', v.ravel()); me.loops.add(nt); me.loops.foreach_set('vertex_index', t)
me.polygons.add(nt//3); me.polygons.foreach_set('loop_start', np.arange(0, nt, 3)); me.update(calc_edges=True); me.uv_layers.new(name='uv').data.foreach_set('uv', uv[t].ravel())
im = bpy.data.images.new('tex', tw, th, alpha=False); im.pixels.foreach_set((px/255.).astype(np.float32)); im.update()
m, n, l, b = nodes('land'); i = n.new('ShaderNodeTexImage'); i.image = im; i.interpolation = 'Closest'; l.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1
me.materials.append(m); land = add('land', me); bpy.context.view_layer.update()
W = lambda x, y: (x-rw/2, rh/2-y)
def ground(x, y):
    X, Y = W(x, y); ok, p, _, _ = land.ray_cast(Vector((X, Y, 400)), Vector((0, 0, -1))); return Vector((X, Y, p.z if ok else 0))
m, n, l, b = nodes('paint'); a = n.new('ShaderNodeAttribute'); a.attribute_name = 'col'; l.new(a.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; PAINT = m
class Geo:                                                              # coloured quads and triangles, gathered into one object
    def __init__(g): g.v, g.f, g.c = [], [], []
    def face(g, pts, col): k = len(g.v); g.v += [tuple(p) for p in pts]; g.f.append(tuple(range(k, k+len(pts)))); g.c += [(*col, 1)]*len(pts)
    def box(g, c, sz, col, turn=0, tilt=0):
        c = Vector(c); r = lambda p: Vector((p.x*math.cos(turn)-p.y*math.sin(turn), p.x*math.sin(turn)+p.y*math.cos(turn), p.z+p.x*tilt))
        q = [c+r(Vector((sx*sz[0]/2, sy*sz[1]/2, sz_*sz[2]/2))) for sx in (-1, 1) for sy in (-1, 1) for sz_ in (-1, 1)]
        for k, ids in enumerate(((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (1, 5, 7, 3), (0, 2, 6, 4))): d = .85+.3*random.random(); g.face([q[j] for j in ids], [e*d for e in col])
    def done(g, name, mat=None):
        me = bpy.data.meshes.new(name); me.from_pydata(g.v, [], g.f); me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array(g.c, np.float32).ravel()); me.materials.append(mat or PAINT); return add(name, me)
def pine(g, p, h, snow=.5):                                             # drooping boughs made of small needle clumps, snow lying in patches
    g.box(p+Vector((0, 0, h*.1)), (h*.045, h*.045, h*.3), (.09, .055, .04)); tiers = max(9, int(h/4.6)); patch = random.random()*9
    for k in range(tiers):
        q = k/tiers; z = h*(.10+.86*q); R = h*.25*(1-q)**.9+h*.012; cnt = int(7+R*.75); off = random.random()*6
        for j in range(cnt):
            an = off+j*2*math.pi/cnt+random.uniform(-.2, .2); r = R*random.uniform(.62, 1.15); d = Vector((math.cos(an), math.sin(an), 0)); sd = Vector((-d.y, d.x, 0)); tone = random.uniform(.6, 1.35)
            white = math.sin(an*2+patch+q*7)+math.sin(q*23+an)*.6 > 1.15-snow*2; m_ = max(2, int(r/3.0))
            for e in range(m_):                                         # clumps along the bough, wide in the middle and ragged at the tip
                u0, u1 = e/m_, (e+1.35)/m_; w0 = R*(1.5/cnt)*(1.2-u0*.75)*random.uniform(.8, 1.3); dz = lambda u: z+h*.055*(1-u)-h*.055*u*u
                a0, a1 = p+d*r*u0+Vector((0, 0, dz(u0)+.25)), p+d*r*u1+Vector((0, 0, dz(u1)-.5)); mid = a0*.45+a1*.55; gr = (.022*tone, .058*tone, .050*tone)
                g.face([a0, mid-sd*w0, a1-sd*w0*.45, a1+d*.8, a1+sd*w0*.45, mid+sd*w0], gr)
                if white and random.random() < .85: up = Vector((0, 0, .35)); k_ = random.uniform(.5, .95); g.face([a0+up, mid-sd*w0*k_+up, a1-sd*w0*.3*k_-d*.5+up, a1+sd*w0*.3*k_-d*.5+up, mid+sd*w0*k_+up], (.50, .58, .70))
def scatter(g):                                                         # broken stone at the cliff feet, dry grass pushing through the snow
    for _ in range(5200):
        x, y = random.uniform(150, 580), random.uniform(-20, 290); p = ground(x, y)
        if p.z > 2.5: continue
        q = max(ground(x+a_, y+b_).z for a_, b_ in ((7, 0), (-7, 0), (0, 7), (0, -7)))
        if q > 6 and random.random() < .42:
            z_ = random.uniform(.7, 2.6); c_ = random.uniform(.6, 1.2); g.box(p+Vector((0, 0, z_*.25)), (z_*1.3, z_, z_*.9), (.13*c_, .15*c_, .17*c_), random.random()*3, random.uniform(-.4, .4))
            if z_ > 1.5: g.box(p+Vector((0, 0, z_*.72)), (z_*1.1, z_*.85, .4), (.62, .70, .82), random.random()*3)
        elif q > 4 and random.random() < .22 or random.random() < .010:
            for _ in range(random.randint(5, 11)):
                an, hh = random.random()*6.3, random.uniform(2.2, 5.2); o_ = Vector((random.uniform(-1.6, 1.6), random.uniform(-1, 1), 0)); d = Vector((math.cos(an), math.sin(an)*.6, 0)); c_ = random.uniform(.7, 1.3)
                g.face([p+o_-Vector((.22, 0, 0)), p+o_+Vector((.22, 0, 0)), p+o_+d*hh*.42+Vector((0, 0, hh))], (.30*c_, .21*c_, .105*c_))
WOOD, IRON = (.16, .095, .055), (.05, .055, .065); lamps = []
g = Geo()
def lantern(x, y, side=1, power=5.2e4):
    p = ground(x, y); g.box(p+Vector((0, 0, 14)), (1.7, 1.7, 30), WOOD, .3); g.box(p+Vector((side*3.4, 0, 27.6)), (9, 1.2, 1.3), WOOD); g.box(p+Vector((side*1.9, 0, 25)), (5, .8, .8), WOOD, 0, -side*.9)
    q = p+Vector((side*7, 0, 22.8)); g.box(q+Vector((0, 0, 2.6)), (3.6, 3.6, .7), IRON); g.box(q-Vector((0, 0, 2.4)), (3.2, 3.2, .6), IRON); g.box(q+Vector((0, 0, 3.9)), (.4, .4, 2), IRON)
    for a_ in (-1, 1):
        for b_ in (-1, 1): g.box(q+Vector((a_*1.35, b_*1.35, 0)), (.35, .35, 4.6), IRON)
    g.box(p+Vector((0, 0, 29.4)), (2.3, 2.3, .8), (.62, .70, .82)); lamps.append((q, power))
def fence(pts):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0); k = max(2, int(L/7)); P = [ground(x0+(x1-x0)*j/k, y0+(y1-y0)*j/k) for j in range(k+1)]; an = math.atan2(P[-1].y-P[0].y, P[-1].x-P[0].x)
        for p in P: h = random.uniform(9.5, 13); g.box(p+Vector((0, 0, h/2-1)), (1.6, 1.3, h), WOOD, an+random.uniform(-.2, .2), random.uniform(-.06, .06)); g.box(p+Vector((0, 0, h-.7)), (1.9, 1.6, .6), (.62, .70, .82), an)
        for hz in (4.2, 8.2):
            for p, q in zip(P, P[1:]): c = (p+q)/2; g.box(c+Vector((0, 0, hz+random.uniform(-.4, .4))), ((q-p).length+1.5, .7, 1.3), WOOD, an, (q.z-p.z)/max(1, (q-p).length))
lantern(352, 112, 1); lantern(424, 78, -1, 4.2e4); lantern(300, 196, 1, 4.6e4); lantern(396, 26, 1, 3.6e4)
fence([(338, 172), (356, 166), (376, 168), (392, 176)])
for x, y, h in ((268, 92, 78), (244, 118, 62), (286, 52, 70), (232, 60, 84), (316, 14, 74), (462, 122, 66), (488, 104, 82), (482, 164, 54), (506, 146, 74), (440, 14, 70), (478, 40, 84), (512, 62, 70), (256, 164, 60), (222, 190, 80), (350, -18, 80), (400, -26, 74)): pine(g, ground(x, y)-Vector((0, 0, 2)), h)
for x, y, h in ((262, 262, 96), (500, 262, 104), (540, 232, 84)): pine(g, ground(x, y)-Vector((0, 0, 4)), h, .4)
for x, y, h in ((338, 214, 30), (352, 222, 21), (372, 216, 26), (428, 212, 34), (444, 222, 24), (466, 214, 30), (404, 262, 40), (384, 270, 30)): pine(g, ground(x, y)-Vector((0, 0, 1.5)), h, .55)
scatter(g); g.done('props')
m, n, l, b = nodes('glass'); b.inputs['Base Color'].default_value = (1, .5, .15, 1); b.inputs['Emission Color'].default_value = (1, .36, .075, 1); b.inputs['Emission Strength'].default_value = 11; GLASS = m
for q, power in lamps:
    k = Geo(); k.box(q, (2.3, 2.3, 4), (1, .5, .15)); k.done('glass', GLASS).visible_shadow = False
    d = bpy.data.lights.new('lamp', 'POINT'); d.energy = power; d.color = (1, .40, .105); d.shadow_soft_size = 1.2; add('lamp', d).location = q
d = bpy.data.lights.new('moon', 'SUN'); d.energy = .62; d.color = (.36, .58, 1); d.angle = .03; o = add('moon', d); o.rotation_euler = Vector((-.70, .30, .62)).to_track_quat('Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.10, .22, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .16
def person(name, x, y, tall=24):
    im = bpy.data.images.load(f'{out}/{name}.png'); wd = tall*im.size[0]/im.size[1]; p = ground(x, y); lean = math.radians(16); up = Vector((0, math.sin(lean), math.cos(lean)))*tall
    me = bpy.data.meshes.new(name); me.from_pydata([p-Vector((wd/2, 0, 0)), p+Vector((wd/2, 0, 0)), p+Vector((wd/2, 0, 0))+up, p-Vector((wd/2, 0, 0))+up], [], [(0, 1, 2, 3)]); me.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    m, n, l, b = nodes(name); i = n.new('ShaderNodeTexImage'); i.image = im; i.interpolation = 'Closest'; l.new(i.outputs[0], b.inputs['Base Color']); l.new(i.outputs[1], b.inputs['Alpha']); l.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .07; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    me.materials.append(m); add(name, me); return p
hero = person('terra', 378, 122); person('locke', 402, 112); person('celes', 356, 134); person('edgar', 336, 144); person('sabin', 318, 158)
c = add('cam', bpy.data.cameras.new('cam')); s.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(FOV); c.data.clip_start = 5; c.data.clip_end = 4000; D = TALL/2/math.tan(math.radians(FOV/2)); r = math.radians(PITCH)
X, Y = W(*LOOK); c.location = (X, Y-D*math.cos(r), D*math.sin(r)); c.rotation_euler = (math.pi/2-r, 0, 0)
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 96; s.render.filter_size = .8; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'
def shot(name):
    s.render.filepath = f'{out}/{name}.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(s.render.filepath); q = np.empty(1920*1080*4, np.float32); im.pixels.foreach_get(q); np.save(f'{out}/{name}.npy', q.reshape(1080, 1920, 4)[::-1])
shot('light')
m = bpy.data.materials.new('z'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); a, e, o = n.new('ShaderNodeCameraData'), n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial'); l.new(a.outputs['View Z Depth'], e.inputs[0]); l.new(e.outputs[0], o.inputs[0])
bpy.context.view_layer.material_override = m; s.eevee.taa_render_samples = 1; shot('depth')
np.save(f'{out}/focus.npy', np.array([(c.matrix_world.inverted() @ (hero+Vector((0, 0, 8)))).z*-1])); print('SCENE OK focus', D)
