"""Draw a .terrain file exactly as the game camera sees it, without starting the game. Run by Blender:
  blender -b --factory-startup --python preview.py -- <file.terrain> <out folder> name:x,y[:zoom] ...
x, y are map pixels from the top-left corner of the map. person=x,y stands a plain figure as tall as a character there, to judge sizes."""
import bpy, math, struct, sys
import numpy as np
a = sys.argv[sys.argv.index('--')+1:]; f = open(a[0], 'rb'); assert f.read(4) == b'F6T2'
tw, th, nv, nt, rw, rh, pad, step, sw, sh = struct.unpack('<10i', f.read(40)); rd = lambda t, n: np.frombuffer(f.read(n*4), t)
v = rd('<f4', nv*3).reshape(-1, 3).copy(); uv = rd('<f4', nv*2).reshape(-1, 2); t = rd('<i4', nt); f.read(sw*sh); px = np.frombuffer(f.read(tw*th*4), np.uint8)
v[:, 2] *= -1; me = bpy.data.meshes.new('land'); me.vertices.add(nv); me.vertices.foreach_set('co', v.ravel()); me.loops.add(nt); me.loops.foreach_set('vertex_index', t)
me.polygons.add(nt//3); me.polygons.foreach_set('loop_start', np.arange(0, nt, 3)); me.update(calc_edges=True); me.uv_layers.new(name='uv').data.foreach_set('uv', uv[t].ravel())
im = bpy.data.images.new('tex', tw, th, alpha=False); im.pixels.foreach_set((px/255.).astype(np.float32)); im.update()
m = bpy.data.materials.new('m'); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); i, e, o = n.new('ShaderNodeTexImage'), n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial'); i.image = im; i.interpolation = 'Closest'
m.node_tree.links.new(i.outputs[0], e.inputs[0]); m.node_tree.links.new(e.outputs[0], o.inputs[0]); me.materials.append(m)
s = bpy.context.scene; [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]; s.collection.objects.link(bpy.data.objects.new('land', me))
s.render.engine = 'BLENDER_EEVEE'; s.eevee.taa_render_samples = 4; s.render.filter_size = .5; s.view_settings.view_transform = 'Standard'; s.render.resolution_x, s.render.resolution_y = 1600, 900
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.sensor_fit = 'VERTICAL'; c.data.angle = math.radians(20); c.data.clip_end = 3000; c.rotation_euler = (math.radians(45), 0, 0)
for q in [q for q in a[2:] if q.startswith('person=')]:
    a.remove(q); x, y = [float(k) for k in q[7:].split(',')]; x -= rw/2; y = rh/2-y
    for x0, x1, z0, z1, col in ((-5, 5, 0, 5, (.35,.05,.05,1)), (-7, 7, 5, 13, (.45,.06,.08,1)), (-7, 7, 13, 24, (.12,.40,.22,1))):
        fm = bpy.data.meshes.new('p'); fm.from_pydata([(x+x0, y+z0*.34, z0*.94), (x+x1, y+z0*.34, z0*.94), (x+x1, y+z1*.34, z1*.94), (x+x0, y+z1*.34, z1*.94)], [], [(0, 1, 2, 3)]); pm = bpy.data.materials.new('p'); pm.use_nodes = True; k = pm.node_tree.nodes; k.clear()
        e2, o2 = k.new('ShaderNodeEmission'), k.new('ShaderNodeOutputMaterial'); e2.inputs[0].default_value = col; pm.node_tree.links.new(e2.outputs[0], o2.inputs[0]); fm.materials.append(pm); s.collection.objects.link(bpy.data.objects.new('p', fm))
for q in a[2:]:
    p = q.split(':'); x, y = [float(k) for k in p[1].split(',')]; d = 90/(float(p[2]) if len(p) > 2 else 1.15)/math.tan(math.radians(10))
    c.location = (x-rw/2, rh/2-y-d*math.sin(math.radians(45)), d*math.cos(math.radians(45))); s.render.filepath = a[1]+'/'+p[0]+'.png'; bpy.ops.render.render(write_still=True)
