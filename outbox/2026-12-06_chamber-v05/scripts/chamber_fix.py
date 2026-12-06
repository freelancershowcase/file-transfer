"""Storytelling chamber v04 -> v05: fixes from the v04 review against the approved stills."""
import bpy, bmesh, sys, math, numpy as np
from math import pi, sin, cos
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
RES = '/home/claude/res'
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
O = bpy.data.objects
M = bpy.data.materials


def lin(c):
    return tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4 for x in c)


def bsdf(m):
    return [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]


def tint(m, rgb, fac=1.0, blend='MULTIPLY'):
    """Multiply whatever drives Base Color by a colour (keeps the texture)."""
    b = bsdf(m); nt = m.node_tree
    if b.inputs['Base Color'].is_linked:
        src = b.inputs['Base Color'].links[0].from_socket
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend; mx.inputs['Factor'].default_value = fac
        nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*lin(rgb), 1)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = (*lin(rgb), 1)


def keep_frames(o, frames_visible):
    """Show an object only on the listed frames (shots)."""
    for f in range(sc.frame_start, sc.frame_end + 1):
        o.hide_render = f not in frames_visible; o.hide_viewport = o.hide_render
        o.keyframe_insert('hide_render', frame=f); o.keyframe_insert('hide_viewport', frame=f)
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def box(name, lo, hi, mat, coll):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector([lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)])
    bm.to_mesh(me); bm.free()
    o = O.new(name, me); coll.objects.link(o); me.materials.append(M[mat] if isinstance(mat, str) else mat)
    return o


def wbbox(o):
    P = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); return P.min(0), P.max(0)


# ------------------------------------------------------------------ 1. doorway shot
cam = O['01 Doorway · wide view']
cam.location = (-0.3, -5.15, 2.3); cam.rotation_euler = (math.radians(76), 0, 0); cam.data.lens = 19
# the open leaves stay against the passage walls for shots 1, 2, 4 and close for the reverse shot
doorway_x = (-1.37, 0.75)
for pv in (O['Left hinge pivot'], O['Right hinge pivot']):
    leaf = [c for c in pv.children_recursive if c.name.startswith('Walnut door leaf')][0]
    open_rot = pv.rotation_euler.z; best = None
    for sgn in (1, -1):
        pv.rotation_euler.z = open_rot + sgn * pi / 2; bpy.context.view_layer.update()
        lo, hi = wbbox(leaf); cx = (lo[0] + hi[0]) / 2; span = hi[0] - lo[0]
        score = (doorway_x[0] - 0.05 < cx < doorway_x[1] + 0.05) * span
        if best is None or score > best[0]: best = (score, open_rot + sgn * pi / 2)
    for f in range(sc.frame_start, sc.frame_end + 1):
        pv.rotation_euler.z = best[1] if f == 3 else open_rot
        pv.keyframe_insert('rotation_euler', index=2, frame=f)
    for fc in pv.animation_data.action.fcurves:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_set(3)
L_leaf = [c for c in O['Left hinge pivot'].children_recursive if c.name.startswith('Walnut door leaf')][0]
lo, hi = wbbox(L_leaf); room_face = max(lo[1], hi[1])
dcoll = bpy.data.collections['05 Carved Double Door']
# rectangular head for the closed door: plaster over the arch, a walnut lintel, ring handles on the room side
fill = box('Closed-door plaster head', (-1.52, -3.61, 2.56), (0.90, -3.565, 3.08), 'plaster', dcoll)
lint = box('Closed-door walnut lintel', (-1.52, -3.62, 2.54), (0.90, -3.55, 2.66), 'wood dark', dcoll)
mid = sum(doorway_x) / 2
rings = []
for dx in (-0.11, 0.11):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.009, location=(mid + dx, room_face + 0.03, 1.08), rotation=(pi / 2, 0, 0))
    r = bpy.context.active_object; r.name = 'Closed-door ring handle'; r.data.materials.append(M['aged gold'])
    for c in r.users_collection: c.objects.unlink(r)
    dcoll.objects.link(r); rings.append(r)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.01, location=(mid + dx, room_face + 0.006, 1.135), rotation=(pi / 2, 0, 0))
    p_ = bpy.context.active_object; p_.name = 'Closed-door ring plate'; p_.data.materials.append(M['aged gold'])
    for c in p_.users_collection: c.objects.unlink(p_)
    dcoll.objects.link(p_); rings.append(p_)
for o in [fill, lint] + rings: keep_frames(o, {3})
for pv in (O['Left hinge pivot'], O['Right hinge pivot']):   # open leaves filled the doorway shot as dark slabs: show them only when closed
    for o in pv.children_recursive:
        if o.type in ('MESH', 'CURVE') and not o.name.startswith('Lunette above door leaf'): keep_frames(o, {3})
for o in dcoll.objects:   # the arched lunettes above the leaves read as a second door
    if o.name.startswith('Lunette above door leaf'): keep_frames(o, set())
sc.frame_set(1)

# ------------------------------------------------------------------ 2. lighting
sun = O['Evening light through lattice']
d = Vector((-0.62, -0.60, -0.50)).normalized()        # low evening sun coming in through the north window
sun.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
sun.data.energy = 12.0; sun.data.angle = math.radians(0.6); sun.data.color = (1.0, 0.66, 0.36)
for o in bpy.data.collections['26 Dusk Window Backdrop'].objects:
    if o.type == 'MESH': o.visible_shadow = False
O['Low evening sun at lattice'].data.energy = 160
for n, e in (('Wall wash from out-of-frame fixtures', 34), ('Soft doorway bounce', 30), ('Low amber fill facing book', 30),
             ('Reflected light on the reader', 16), ('Blue twilight from window', 45)):
    if n in O: O[n].data.energy = e
for n in ('Warm lantern point', 'Warm lantern point.001'): O[n].data.energy = 120
O['Oil lamp warmth'].data.energy = 85; O['Alcove amber spill'].data.energy = 60
lm = M.get('lantern emitter')
if lm:
    for n in lm.node_tree.nodes:
        if n.type == 'EMISSION': n.inputs['Strength'].default_value *= 1.8
        if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs: n.inputs['Emission Strength'].default_value *= 1.8
w = sc.world
if w and w.use_nodes:
    bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']
    if bg: bg[0].inputs['Strength'].default_value *= 0.6          # darker corners

# ------------------------------------------------------------------ 3. polished limestone floor
for n in ('stone', 'stone warm', 'stone ash', 'stone alt'):
    m = M.get(n)
    if not m: continue
    b = bsdf(m)
    if not b.inputs['Roughness'].is_linked: b.inputs['Roughness'].default_value = 0.2
    else:
        mt = m.node_tree.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.5
        m.node_tree.links.new(b.inputs['Roughness'].links[0].from_socket, mt.inputs[0]); m.node_tree.links.new(mt.outputs[0], b.inputs['Roughness'])
    b.inputs['Coat Weight'].default_value = 0.45; b.inputs['Coat Roughness'].default_value = 0.06

# ------------------------------------------------------------------ 4. daybed: low carved back with small arches, plum mattress
bcoll = bpy.data.collections['09 Royal Walnut Daybed']
for o in list(bcoll.objects):
    if o.name.startswith(('Inset tall carved back panel', 'Raised back crest', 'Backrest incised vines', 'Stepped daybed back')): O.remove(o)
for n in ('Daybed corner post.002', 'Daybed corner post.003'):
    p_ = O[n]
    for v in p_.data.vertices:
        if (p_.matrix_world @ v.co).z > 0.93: v.co = p_.matrix_world.inverted() @ Vector((*(p_.matrix_world @ v.co).xy, 0.93))
for n in ('Carved brass post finial.002', 'Carved brass post finial.003'):
    O[n].location.z -= (1.17 - 0.90) if O[n].parent is None else 0
    if O[n].parent is not None:
        mw = O[n].matrix_world.copy(); mw.translation.z -= 0.27; O[n].matrix_world = mw
X0, X1, YB = 0.83, 3.47, 2.99
box('Low carved back panel', (X0, YB, 0.54), (X1, YB + 0.08, 1.00), 'wood', bcoll)
box('Low back top rail', (X0 - 0.02, YB - 0.015, 1.00), (X1 + 0.02, YB + 0.095, 1.05), 'wood edge', bcoll)
NA = 9; cell = (X1 - X0) / NA; aw = cell * 0.66; r_ = aw / 2; zb, zs = 0.62, 0.80
for k in range(NA):
    cx = X0 + cell * (k + 0.5)
    pts = [(cx - r_, zb), (cx + r_, zb), (cx + r_, zs)] + [(cx + r_ * cos(t), zs + r_ * sin(t)) for t in np.linspace(0, pi, 12)[1:-1]] + [(cx - r_, zs)]
    for nm, inset, dy, mat in (('Back panel arch rim', 0.0, 0.006, 'wood edge'), ('Back panel arch recess', 0.012, 0.012, 'wood dark')):
        bm = bmesh.new()
        sc_ = 1 - inset / r_
        vs = [bm.verts.new((cx + (x - cx) * sc_, YB - dy, zb + (z - zb) * (1 - inset / (zs + r_ - zb)) + inset * 0.5)) for x, z in pts]
        f = bm.faces.new(vs); res = bmesh.ops.extrude_face_region(bm, geom=[f])
        for v in [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]: v.co.y += dy
        me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
        o = O.new(nm, me); bcoll.objects.link(o); me.materials.append(M[mat])
tint(M['plum'], (118, 46, 92), blend='COLOR')

# ------------------------------------------------------------------ 5. floor cushions: plum and indigo jacquard with tassels
J = RES + '/floral_jacquard_2k.gltf/textures/floral_jacquard_'


def jacquard(name, rgb, scale=7.0):
    m = M.new(name); m.use_nodes = True; nt = m.node_tree; b = bsdf(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(J + 'diff_2k.jpg', check_existing=True); im.projection = 'BOX'; im.projection_blend = 0.3
    nt.links.new(mp.outputs[0], im.inputs[0])
    gm = nt.nodes.new('ShaderNodeMix'); gm.data_type = 'RGBA'; gm.blend_type = 'MULTIPLY'; gm.inputs['Factor'].default_value = 1
    nt.links.new(im.outputs[0], gm.inputs[6]); gm.inputs[7].default_value = (*[c / 0.055 for c in lin(rgb)], 1)   # texture averages ~0.055 linear
    nt.links.new(gm.outputs[2], b.inputs['Base Color'])
    nm_ = nt.nodes.new('ShaderNodeTexImage'); nm_.image = bpy.data.images.load(J + 'nor_gl_2k.jpg', check_existing=True); nm_.image.colorspace_settings.name = 'Non-Color'; nm_.projection = 'BOX'
    nt.links.new(mp.outputs[0], nm_.inputs[0]); nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 0.6
    nt.links.new(nm_.outputs[0], nmap.inputs['Color']); nt.links.new(nmap.outputs[0], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.78; b.inputs['Sheen Weight'].default_value = 0.35
    return m


plum_j = jacquard('Cushion | plum jacquard', (86, 40, 64)); indigo_j = jacquard('Cushion | indigo jacquard', (58, 62, 124))
main = O['Storyteller main floor cushion']; main.data.materials.clear(); main.data.materials.append(plum_j)
roll = O['Small rolled cushion']; roll.data.materials.clear(); roll.data.materials.append(indigo_j)
dun = O['Dunyazad floor cushion']; dun.data.materials.clear(); dun.data.materials.append(indigo_j)
# tassels for Dunyazad's cushion, copied from the storyteller cushion's corners
mlo, mhi = wbbox(main); dlo, dhi = wbbox(dun)
for t in [o for o in bpy.data.collections['12 Shahrazad Floor Cushions'].objects if o.name.startswith('Story cushion corner tassel')]:
    tlo, thi = wbbox(t); tc_ = (tlo + thi) / 2
    cx = mlo[0] if abs(tc_[0] - mlo[0]) < abs(tc_[0] - mhi[0]) else mhi[0]; cy = mlo[1] if abs(tc_[1] - mlo[1]) < abs(tc_[1] - mhi[1]) else mhi[1]
    nx = dlo[0] if cx == mlo[0] else dhi[0]; ny = dlo[1] if cy == mlo[1] else dhi[1]
    t2 = t.copy(); t2.data = t.data.copy(); t2.name = 'Listener cushion corner tassel'
    bpy.data.collections['13 Listener Floor Cushion'].objects.link(t2)
    mw = t.matrix_world.copy(); mw.translation += Vector((nx - cx, ny - cy, (dlo[2] - mlo[2]))); t2.parent = None; t2.matrix_world = mw

# ------------------------------------------------------------------ 6. bookcase: rounded arch
arch = O['Walnut case arch']; sp = arch.data.splines[0]
pts = [tuple(p.co) for p in sp.points]; y0 = pts[0][1]; w_ = abs(pts[1][0]); zsp = 1.702
newp = [(-w_, y0, pts[0][2]), (w_, y0, pts[0][2]), (w_, y0, zsp)] + [(w_ * cos(t), y0, zsp + w_ * sin(t)) for t in np.linspace(0, pi, 41)[1:-1]] + [(-w_, y0, zsp), (-w_, y0, pts[0][2])]
arch.data.splines.remove(sp); s2 = arch.data.splines.new('POLY'); s2.points.add(len(newp) - 1)
for p, c in zip(s2.points, newp): p.co = (*c, 1.0)
s2.use_cyclic_u = False

# ------------------------------------------------------------------ 7. reverse shot: door centred
c3 = O['03 Daybed · reverse angle']; tgt = Vector((mid, -3.6, 1.25)); dv = tgt - c3.location
c3.rotation_euler = (math.radians(86), 0, math.atan2(-dv.x, dv.y)); c3.data.lens = 30

for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file:
        try: im.pack()
        except Exception as e: print('pack skip', im.name, e)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('ok')
