"""Export the storytelling chamber + cast for Godot.
- Shahryar's reaction poses and the sisters' kneeling poses become NLA tracks (Godot animations).
- Character garments with layered materials are baked to plain colour textures.
- Every other material is described in materials.json (image, tint, tiling, colour) for Godot to rebuild.
Usage: blender -b -P export_game.py -- in.blend out_dir [bake_size]
"""
import bpy, sys, os, json, math, shutil
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
BAKE = int(a[2]) if len(a) > 2 else 1024
os.makedirs(OUT + '/textures', exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; O = bpy.data.objects

# ------------------------------------------------------------------ poses as NLA tracks
def world_rot(rig, pb, axis_world, deg):
    bpy.context.view_layer.update()
    ax = (rig.matrix_world.inverted().to_3x3() @ Vector(axis_world)).normalized()
    R = Matrix.Rotation(math.radians(deg), 4, ax); h = pb.matrix.translation.copy()
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def snapshot(rig):
    return {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}


def restore(rig, snap):
    for pb in rig.pose.bones: pb.matrix_basis = snap[pb.name]
    bpy.context.view_layer.update()


def key_pose(rig, name):
    act = bpy.data.actions.new(name)
    rig.animation_data_create(); rig.animation_data.action = act
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        for f in (1, 2):
            pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
    rig.animation_data.action = None
    tr = rig.animation_data.nla_tracks.new(); tr.name = name; tr.strips.new(name, 1, act)
    return act


def facing(rig):
    pe = rig.parent
    yaw = (pe.matrix_world.to_euler().z if pe else 0.0)
    side = Matrix.Rotation(yaw, 3, 'Z') @ Vector((1, 0, 0)); up = Vector((0, 0, 1))
    return side, up


poses = {}
for who in ('Shahryar', 'Shahrazad', 'Dunyazad'):
    rig = O[f'{who}_Rig']
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    base = snapshot(rig); side, up = facing(rig); P = rig.pose.bones
    if who == 'Shahryar':
        key_pose(rig, 'Shahryar_Listen')
        world_rot(rig, P['Spine1'], side, 9); world_rot(rig, P['Spine2'], side, 6); world_rot(rig, P['Head'], side, 6)
        key_pose(rig, 'Shahryar_LeanIn'); restore(rig, base)
        world_rot(rig, P['Spine'], side, -9); world_rot(rig, P['Head'], side, -6); world_rot(rig, P['Head'], up, 12)
        key_pose(rig, 'Shahryar_LeanBack'); restore(rig, base)
        world_rot(rig, P['Spine1'], up, 18); world_rot(rig, P['Neck'], up, 14); world_rot(rig, P['Head'], up, 16)
        key_pose(rig, 'Shahryar_TurnAway'); restore(rig, base)
        world_rot(rig, P['Spine'], side, -3); world_rot(rig, P['Spine2'], side, -4); world_rot(rig, P['Head'], side, -8)
        key_pose(rig, 'Shahryar_SitUp'); restore(rig, base)
    else:
        key_pose(rig, f'{who}_Kneel')
        if who == 'Shahrazad':
            world_rot(rig, P['RightArm'], side, 55); world_rot(rig, P['RightForeArm'], side, -25)
            world_rot(rig, P['Spine1'], side, 6)
            key_pose(rig, 'Shahrazad_Point'); restore(rig, base)
        else:
            world_rot(rig, P['Head'], side, -10); world_rot(rig, P['Head'], up, 10)
            key_pose(rig, 'Dunyazad_Ask'); restore(rig, base)
pt = O.get('Page turn rig')
if pt and pt.animation_data:
    for t in pt.animation_data.nla_tracks: t.mute = False
for o in O:
    if o.type == 'ARMATURE' and o.animation_data: o.animation_data.action = None

# ------------------------------------------------------------------ materials Godot cannot read
def bsdf(m):
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'] if m and m.use_nodes else []
    return b[0] if b else None


def plain(m):
    b = bsdf(m)
    if not b: return True
    s = b.inputs['Base Color']
    return (not s.is_linked) or s.links[0].from_node.type == 'TEX_IMAGE'


char_cols = [c for c in bpy.data.collections if c.name in ('Shahrazad', 'Dunyazad', 'Shahryar')]
char_objs = {o for c in char_cols for o in c.all_objects if o.type == 'MESH'}
GARMENT = ('Kaftan', 'Coat', 'Tunic', 'Madder shawl', 'Indigo shawl', 'Slipper')
to_bake = [o for o in char_objs if o.name.startswith(GARMENT) and any(not plain(m) for m in o.data.materials if m)]
print('baking', len(to_bake), flush=True)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU' if os.environ.get('GPU') else 'CPU'
sc.cycles.samples = 1; sc.cycles.bake_type = 'EMIT'
if os.environ.get('GPU'):
    pr = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = t; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]; break
        except Exception: pass
rewired = {}
for o in to_bake:
    for m in o.data.materials:
        if not m or m.name in rewired or plain(m): continue
        nt = m.node_tree; b = bsdf(m); src = b.inputs['Base Color'].links[0].from_socket
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(src, em.inputs['Color'])
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        rewired[m.name] = (out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].is_linked else None)
        nt.links.new(em.outputs[0], out.inputs['Surface'])
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.name = 'BAKE_TARGET'
for o in to_bake:
    bpy.ops.object.select_all(action='DESELECT') if bpy.context.mode == 'OBJECT' else None
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    uv = o.data.uv_layers.new(name='BakeUV'); o.data.uv_layers.active = uv
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    size = BAKE * 2 if ('body' in o.name.lower() or 'scarf' in o.name.lower()) else BAKE
    img = bpy.data.images.new(f'bake_{o.name}', size, size)
    for m in o.data.materials:
        if m and 'BAKE_TARGET' in m.node_tree.nodes:
            t = m.node_tree.nodes['BAKE_TARGET']; t.image = img
            for n in m.node_tree.nodes: n.select = False
            t.select = True; m.node_tree.nodes.active = t
    bpy.ops.object.bake(type='EMIT', margin=4)
    safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in o.name)
    path = f'{OUT}/textures/bake_{safe}.png'; img.filepath_raw = path; img.file_format = 'PNG'; img.save()
    nm = bpy.data.materials.new(f'{o.name} | baked'); nm.use_nodes = True; nb = bsdf(nm)
    it = nm.node_tree.nodes.new('ShaderNodeTexImage'); it.image = img
    nm.node_tree.links.new(it.outputs[0], nb.inputs['Base Color'])
    nb.inputs['Roughness'].default_value = 0.82; nb.inputs['Sheen Weight'].default_value = 0.2
    o.data.materials.clear(); o.data.materials.append(nm)
    for l in [l for l in o.data.uv_layers if l.name != 'BakeUV']: o.data.uv_layers.remove(l)
    o.select_set(False)
    print('baked', o.name, flush=True)

# ------------------------------------------------------------------ describe the rest for Godot
def upstream(sock, types, seen=None):
    seen = seen or set()
    for l in sock.links:
        n = l.from_node
        if n.name in seen: continue
        seen.add(n.name)
        if n.type in types: return n
        for i in n.inputs:
            if i.is_linked:
                r = upstream(i, types, seen)
                if r: return r
    return None


def const_tint(sock):
    """Product of constant colour/vector multipliers between the image and the BSDF."""
    t = [1.0, 1.0, 1.0]
    n = sock.links[0].from_node if sock.is_linked else None
    while n is not None and n.type in ('VECT_MATH', 'MIX', 'HUE_SAT', 'MIX_RGB'):
        nxt = None
        if n.type == 'VECT_MATH' and n.operation == 'MULTIPLY':
            for i in n.inputs[:2]:
                if i.is_linked: nxt = i.links[0].from_node
                else: t = [t[k] * i.default_value[k] for k in range(3)]
        elif n.type == 'MIX' and n.blend_type == 'MULTIPLY':
            for i in (n.inputs[6], n.inputs[7]):
                if i.is_linked: nxt = i.links[0].from_node
                else: t = [t[k] * i.default_value[k] for k in range(3)]
        else:
            for i in n.inputs:
                if i.is_linked: nxt = i.links[0].from_node; break
        n = nxt
    return t


lib = {}
used = set()
for o in O:
    if o.type in ('MESH', 'CURVE'):
        for m in o.data.materials:
            if m: used.add(m)
for m in used:
    b = bsdf(m)
    if not b: continue
    e = {'roughness': round(b.inputs['Roughness'].default_value, 3) if not b.inputs['Roughness'].is_linked else 0.6,
         'metallic': round(b.inputs['Metallic'].default_value, 3) if not b.inputs['Metallic'].is_linked else 0.0}
    s = b.inputs['Base Color']
    if not s.is_linked:
        e['color'] = [round(x, 4) for x in s.default_value[:3]]
    else:
        img = upstream(s, {'TEX_IMAGE'}); ramp = upstream(s, {'VALTORGB'})
        tint = const_tint(s)
        if img and img.image:
            fn = os.path.basename(bpy.path.abspath(img.image.filepath)) or (img.image.name + '.png')
            if not fn.lower().endswith(('.png', '.jpg', '.jpeg')): fn += '.png'
            dst = f'{OUT}/textures/{fn}'
            if not os.path.exists(dst):
                try:
                    if img.image.packed_file:
                        open(dst, 'wb').write(img.image.packed_file.data)
                    else:
                        shutil.copy(bpy.path.abspath(img.image.filepath), dst)
                except Exception as ex:
                    img.image.save_render(dst)
            e['texture'] = fn; e['tint'] = [round(x, 4) for x in tint]
            mp = upstream(s, {'MAPPING'}); tc = upstream(s, {'TEX_COORD'})
            if mp: e['scale'] = [round(x, 4) for x in mp.inputs['Scale'].default_value]
            if tc:
                lk = [l for l in tc.outputs if l.is_linked]
                e['coords'] = lk[0].name if lk else 'UV'
            if b.inputs['Alpha'].is_linked: e['alpha'] = True
        elif ramp:
            cs = [el.color[:3] for el in ramp.color_ramp.elements]
            avg = [sum(c[k] for c in cs) / len(cs) for k in range(3)]
            e['color'] = [round(avg[k] * tint[k], 4) for k in range(3)]
            e['color2'] = [round(c * t, 4) for c, t in zip(cs[0], tint)]
        else:
            e['color'] = [0.5, 0.5, 0.5]
    em = b.inputs.get('Emission Strength')
    if em and em.default_value > 0 and not b.inputs['Emission Color'].is_linked:
        e['emission'] = [round(x, 4) for x in b.inputs['Emission Color'].default_value[:3]]; e['emission_energy'] = round(em.default_value, 3)
    for n in m.node_tree.nodes:
        if n.type == 'EMISSION' and n.outputs[0].is_linked:
            e['emission'] = [round(x, 4) for x in n.inputs['Color'].default_value[:3]]; e['emission_energy'] = round(n.inputs['Strength'].default_value, 3)
    lib[m.name] = e
json.dump(lib, open(f'{OUT}/materials.json', 'w'), indent=1)
print('materials', len(lib), flush=True)

# ------------------------------------------------------------------ lights and cameras as data (Godot builds its own)
info = {'cameras': {}, 'lights': {}}
for o in O:
    if o.type == 'CAMERA':
        info['cameras'][o.name] = {'matrix': [list(r) for r in o.matrix_world], 'lens': o.data.lens, 'sensor': o.data.sensor_width}
    if o.type == 'LIGHT':
        info['lights'][o.name] = {'type': o.data.type, 'matrix': [list(r) for r in o.matrix_world], 'energy': o.data.energy,
                                  'color': list(o.data.color), 'size': getattr(o.data, 'size', 0.1)}
json.dump(info, open(f'{OUT}/scene_info.json', 'w'), indent=1)

# ------------------------------------------------------------------ export
for o in list(O):
    if o.type in ('CAMERA', 'LIGHT') or o.hide_render: o.hide_set(False)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/chamber_cast.glb', export_format='GLB', use_selection=False, export_apply=True,
                          export_animations=True, export_animation_mode='NLA_TRACKS', export_cameras=False, export_lights=False,
                          export_image_format='AUTO', export_yup=True)
print('ok', flush=True)
