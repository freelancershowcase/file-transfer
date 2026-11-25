# Build 4 room pass: Claire's suitcase moves to the south-east corner, with a few things stored after the birthday.
import bpy, sys, math
from mathutils import Vector
D = bpy.data
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
col = D.collections.get('Story Objects') or bpy.context.scene.collection

def mat(name, rgb, rough=0.7, metal=0.0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m

def box(name, size, loc, m, parent, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new('bevel', 'BEVEL'); bev.width = min(size) * 0.06; bev.segments = 2
    bpy.ops.object.modifier_apply(modifier='bevel')
    o.location = loc; o.rotation_euler.z = rot
    o.data.materials.append(m)
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); o.parent = parent
    return o

def cyl(name, r, depth, loc, m, parent, axis='Z', rot=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=32)
    o = bpy.context.object; o.name = name
    if axis == 'X': o.rotation_euler = (0, math.pi / 2, rot)
    elif axis == 'Y': o.rotation_euler = (math.pi / 2, 0, rot)
    o.location = loc
    o.data.materials.append(m)
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); o.parent = parent
    bpy.ops.object.shade_smooth()
    return o

# 1. The suitcase, standing on its side in the corner.
s = D.objects['Prop_ClaireSuitcase']
bpy.context.view_layer.update()
cx, cy = 2.98, -4.78                       # Blender x east, y north; this is Godot (2.98, 4.78)
s.location = (cx, cy, 0.0)
# lay it flat: try the orientations and keep the lowest one
best = None
for rot in [(0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0), (math.pi / 2, 0, math.pi / 2), (0, math.pi / 2, math.pi / 2)]:
    s.rotation_euler = rot
    bpy.context.view_layer.update()
    zs = [(c.matrix_world @ Vector(v)).z for c in [s] + list(s.children_recursive) if c.type == 'MESH' for v in c.bound_box]
    h = max(zs) - min(zs)
    if best is None or h < best[0]:
        best = (h, rot)
s.rotation_euler = best[1]
bpy.context.view_layer.update()
zs = [(c.matrix_world @ Vector(v)).z for c in [s] + list(s.children_recursive) if c.type == 'MESH' for v in c.bound_box]
s.location.z -= min(zs)
print('suitcase lying flat, height', round(best[0], 3))
bpy.context.view_layer.update()
p = [c.matrix_world @ Vector(v) for c in [s] + list(s.children_recursive) if c.type == 'MESH' for v in c.bound_box]
lo = Vector((min(v.x for v in p), min(v.y for v in p), min(v.z for v in p)))
hi = Vector((max(v.x for v in p), max(v.y for v in p), max(v.z for v in p)))
# keep it 4 cm off both walls (east wall x 3.30, south wall y -5.14)
s.location.x += (3.26 - hi.x); s.location.y += (-5.10 - lo.y)
bpy.context.view_layer.update()
p = [c.matrix_world @ Vector(v) for c in [s] + list(s.children_recursive) if c.type == 'MESH' for v in c.bound_box]
lo = Vector((min(v.x for v in p), min(v.y for v in p), min(v.z for v in p)))
hi = Vector((max(v.x for v in p), max(v.y for v in p), max(v.z for v in p)))
print('suitcase', lo[:], hi[:])
s['note'] = ('South-east corner, under the things put away after the birthday. Locked; the initials C.D.S. '
             'on the clasp. The key is under the reel tin.')

# 2. Stored birthday things, an empty parent so the game can treat them as one dressing group.
root = D.objects.new('Dressing_BirthdayStore', None); col.objects.link(root)
root.location = (0, 0, 0)
card = mat('Archive cardboard', (0.42, 0.30, 0.18), 0.9)
paper = mat('Gift paper cream', (0.80, 0.74, 0.60), 0.55)
ribbon = mat('Gift ribbon crimson', (0.40, 0.03, 0.04), 0.35)
banner = mat('Banner linen', (0.85, 0.80, 0.68), 0.8)
candle = mat('Candle box card', (0.18, 0.26, 0.20), 0.6)
gold = mat('Old gold foil', (0.70, 0.52, 0.22), 0.35, 0.8)

top = hi.z
bx = (lo.x + hi.x) / 2
# a lidded archive box on top of the suitcase, lid set a little askew
b = box('Birthday archive box', (0.40, 0.30, 0.24), (bx, (lo.y + hi.y) / 2, top + 0.12), card, root, math.radians(4))
lid = box('Birthday archive box lid', (0.42, 0.32, 0.04), (bx + 0.02, (lo.y + hi.y) / 2 + 0.01, top + 0.26), card, root, math.radians(-6))
# a rolled banner leaning out of the box
r = cyl('Rolled birthday banner', 0.035, 0.46, (bx - 0.08, (lo.y + hi.y) / 2 + 0.05, top + 0.30), banner, root, 'Z')
r.rotation_euler = (math.radians(32), math.radians(14), 0)
# a wrapped present on the floor beside the suitcase, never opened
g = box('Unopened birthday present', (0.26, 0.20, 0.14), (lo.x - 0.20, hi.y - 0.18, 0.07), paper, root, math.radians(-14))
box('Present ribbon a', (0.27, 0.035, 0.145), g.location.copy(), ribbon, root, math.radians(-14))
box('Present ribbon b', (0.035, 0.21, 0.145), g.location.copy(), ribbon, root, math.radians(-14))
# a candle box on the present
cb = box('Birthday candle box', (0.14, 0.06, 0.03), (lo.x - 0.18, hi.y - 0.17, 0.155), candle, root, math.radians(20))
box('Candle box foil band', (0.142, 0.062, 0.008), cb.location.copy(), gold, root, math.radians(20))
root['story_id'] = 'birthday_store'
root['owner'] = 'Colette'
root['clickable'] = True
root['note'] = ('Put away after the birthday: the banner, the candles, a present nobody opened. '
                'Claire\'s suitcase is underneath.')

# 3. Collision for the corner, so Camille walks around it.
bpy.context.view_layer.update()
pts = [c.matrix_world @ Vector(v) for c in [s] + list(s.children_recursive) + list(root.children_recursive) if c.type == 'MESH' for v in c.bound_box]
lo2 = Vector((min(v.x for v in pts), min(v.y for v in pts), 0.0))
hi2 = Vector((max(v.x for v in pts), max(v.y for v in pts), 0.9))
old = D.objects.get('Collision_ClaireSuitcase-colonly')
if old: D.objects.remove(old, do_unlink=True)
bpy.ops.mesh.primitive_cube_add(size=1)
c = bpy.context.object; c.name = 'Collision_BirthdayCorner-colonly'
c.scale = (hi2 - lo2); c.location = (lo2 + hi2) / 2
bpy.ops.object.transform_apply(scale=True)
c.hide_render = True
print('corner collision', lo2[:], hi2[:])

bpy.ops.wm.save_as_mainfile(filepath=argv[1], compress=True)
print('saved', argv[1])
