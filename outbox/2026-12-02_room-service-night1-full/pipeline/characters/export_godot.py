"""Room Service: export Hope and Dani to game-ready GLB (baked shape, simple PBR, mixamo rig)."""
import bpy, sys, importlib, addon_utils, os, json, math
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
def imp(p, k):
    for m in list(sys.modules):
        if m.endswith(p): return getattr(importlib.import_module(m), k)
TS = imp("mpfb.services.targetservice", "TargetService")
OUT = "/home/claude/rs-chars/out"; EYE = "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data/eyes/materials/brown.png"
EYE_DIR = os.path.dirname(EYE)
bpy.ops.wm.open_mainfile(filepath=OUT + "/hope_dani_outfits.blend")
eye_png = "/home/claude/rs-chars/textures/eye_dark_brown.png"

def simple_eye(o):
    """Drop the clear cornea shells (they export opaque and turn the eyes white); keep a glossy eyeball."""
    import bmesh
    from mathutils import Vector
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    seen, islands = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, isl = [v], []; seen.add(v.index)
        while st:
            x = st.pop(); isl.append(x)
            for e in x.link_edges:
                y = e.other_vert(x)
                if y.index not in seen: seen.add(y.index); st.append(y)
        c = sum((q.co for q in isl), Vector()) / len(isl)
        islands.append((max((q.co - c).length for q in isl), c, isl))
    dead = []
    for r, c, isl in islands:
        twin = [i for i in islands if i[2] is not isl and (i[1] - c).length < 0.01]
        if twin and r > twin[0][0]: dead += isl
    bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(o.data); bm.free()
    m = bpy.data.materials.new(o.name + " eye"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(eye_png, check_existing=True)
    m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.32; b.inputs["Specular IOR Level"].default_value = 0.35
    o.data.materials.clear(); o.data.materials.append(m)

report = {}
ARM_DOWN = 36

def make_actions(nm, rig):
    """idle (both): breathing, weight shift, slow head; stir (Hope): right hand stirring a pan in front of her."""
    from mathutils import Matrix, Vector
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    pbs = rig.pose.bones
    for pb in pbs: pb.rotation_mode = 'QUATERNION'
    def rot(name, axis, deg):
        pb = pbs.get("mixamorig:" + name)
        if not pb: return None
        R = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
        pb.matrix = Matrix.Translation(pb.head) @ R @ Matrix.Translation(-pb.head) @ pb.matrix
        bpy.context.view_layer.update()
        return pb
    def reset():
        for pb in pbs:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
        bpy.context.view_layer.update()
    def key_all():
        for pb in pbs:
            pb.keyframe_insert("rotation_quaternion"); pb.keyframe_insert("location")
    sw = 1 if nm == "Hope" else -1
    rig.animation_data_create()
    # idle: 120 frames at 30 fps, loops
    act = bpy.data.actions.new(nm + "_idle"); rig.animation_data.action = act
    for f in range(0, 121, 10):
        t = f / 120 * 2 * math.pi
        bpy.context.scene.frame_set(f); reset()
        hips = pbs["mixamorig:Hips"]; hips.location = (0.008 * math.sin(t) * sw, 0, 0)
        bpy.context.view_layer.update()
        rot("Spine1", (1, 0, 0), 1.2 * math.sin(t * 2))
        rot("Spine2", (1, 0, 0), 1.0 * math.sin(t * 2 + 0.4))
        rot("Neck", (0, 0, 1), 3.0 * math.sin(t))
        rot("Head", (0, 0, 1), 4.0 * math.sin(t + 0.6))
        rot("Head", (1, 0, 0), -1.5 * math.sin(t * 2))
        rot("LeftArm", (0, 1, 0), 1.5 * math.sin(t + 1.0))
        rot("RightArm", (0, 1, 0), -1.5 * math.sin(t + 1.3))
        key_all()
    acts = [act]
    if nm == "Hope":
        act2 = bpy.data.actions.new(nm + "_stir"); rig.animation_data.action = act2
        for f in range(0, 61, 5):
            t = f / 60 * 2 * math.pi
            bpy.context.scene.frame_set(f); reset()
            rot("Spine1", (1, 0, 0), -6)
            rot("Spine2", (1, 0, 0), -4)
            rot("Head", (1, 0, 0), -14)
            rot("RightArm", (1, 0, 0), -12 + 3 * math.sin(t))
            rot("RightArm", (0, 1, 0), 8)
            rot("RightForeArm", (1, 0, 0), -34 + 5 * math.cos(t))
            rot("RightForeArm", (0, 0, 1), 18 + 8 * math.sin(t))
            rot("RightHand", (1, 0, 0), 10 * math.sin(t))
            rot("LeftArm", (1, 0, 0), -8)
            rot("LeftForeArm", (1, 0, 0), -30)
            key_all()
        acts.append(act2)
    for a in acts:
        tr = rig.animation_data.nla_tracks.new(); tr.name = a.name
        tr.strips.new(a.name, 0, a); tr.mute = True
    rig.animation_data.action = None
    reset()
    bpy.ops.object.mode_set(mode='OBJECT')

for nm in ("Hope", "Dani"):
    body = bpy.data.objects[nm + " body"]; rig = bpy.data.objects[nm + " rig"]
    TS.bake_targets(body)                      # shape keys into the mesh
    kids = [o for o in bpy.data.objects if o.type == 'MESH' and (o.parent in (body, rig) or o == body)]
    for o in kids:
        if o.data.shape_keys:
            o.shape_key_clear()
        if o.name.endswith("high-poly"): simple_eye(o)
        # collapse subdivision modifiers MPFB adds to proxies; keep armature
        for md in list(o.modifiers):
            if md.type == 'SUBSURF': o.modifiers.remove(md)
    # garments that shouldn't follow the arms
    for o in kids:
        if o.name.startswith((nm + " waistcoat", nm + " apron", nm + " headwrap", nm + " phone", nm + " jacket buttons", nm + " waistcoat buttons")):
            for vg in list(o.vertex_groups):
                if any(k in vg.name for k in ("Arm", "Hand")): o.vertex_groups.remove(vg)
            bpy.context.view_layer.objects.active = o
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    # relaxed arms: rotate each upper arm 52 degrees down in world space, bake it as the rest pose
    from mathutils import Matrix, Vector
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE')
    for side in ("Left", "Right"):
        pb = rig.pose.bones["mixamorig:" + side + "Arm"]
        d = (pb.tail - pb.head).normalized()
        axis = d.cross(Vector((0, 0, -1))).normalized()
        R = Matrix.Rotation(math.radians(ARM_DOWN), 4, axis)
        pb.matrix = Matrix.Translation(pb.head) @ R @ Matrix.Translation(-pb.head) @ pb.matrix
        bpy.context.view_layer.update()
        fb = rig.pose.bones["mixamorig:" + side + "ForeArm"]
        d2 = (fb.tail - fb.head).normalized(); ax2 = d2.cross(Vector((0, -1, 0))).normalized()
        fb.matrix = Matrix.Translation(fb.head) @ Matrix.Rotation(math.radians(0), 4, ax2) @ Matrix.Translation(-fb.head) @ fb.matrix
        bpy.context.view_layer.update()
    for side, sg in (("Left", 1), ("Right", -1)):
        for fing, angs in (("Index", (16, 24, 16)), ("Middle", (18, 26, 18)), ("Ring", (20, 28, 18)), ("Pinky", (22, 30, 20)), ("Thumb", (6, 10, 8))):
            for seg, a in zip((1, 2, 3), angs):
                fb = rig.pose.bones.get(f"mixamorig:{side}Hand{fing}{seg}")
                if not fb: continue
                R = Matrix.Rotation(math.radians(a * sg), 4, Vector((0, 1, 0)))
                fb.matrix = Matrix.Translation(fb.head) @ R @ Matrix.Translation(-fb.head) @ fb.matrix
                bpy.context.view_layer.update()
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in kids:
        am = next((m for m in o.modifiers if m.type == 'ARMATURE'), None)
        if am:
            bpy.context.view_layer.objects.active = o
            with bpy.context.temp_override(object=o, active_object=o):
                bpy.ops.object.modifier_apply(modifier=am.name)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
    for o in kids:
        md = o.modifiers.new("Armature", 'ARMATURE'); md.object = rig
    import bmesh
    for o in kids:
        if o.hide_render: continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        dead = [v for v in bm.verts if abs((o.matrix_world @ v.co).x - rig.location.x) > 0.3 and 0.7 < (o.matrix_world @ v.co).z < 1.15]
        if dead:
            print("CLEANED", o.name, len(dead)); bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(o.data)
        bm.free()
    # leftover shirt cuffs at the wrists
    for o in kids:
        if not o.name.endswith("shirt and trousers"): continue
        bm = bmesh.new(); bm.from_mesh(o.data)
        hands = [rig.matrix_world @ rig.pose.bones["mixamorig:" + sd + "Hand"].head for sd in ("Left", "Right")]
        dead = [v for v in bm.verts if min(((o.matrix_world @ v.co) - h).length for h in hands) < 0.075]
        if dead: print("CUFFS", o.name, len(dead)); bmesh.ops.delete(bm, geom=dead, context='VERTS'); bm.to_mesh(o.data)
        bm.free()
    make_actions(nm, rig)
    dg0 = bpy.context.evaluated_depsgraph_get()
    for o in kids:
        ev = o.evaluated_get(dg0); me = ev.to_mesh()
        far = sum(1 for v in me.vertices if abs((o.matrix_world @ v.co).x - rig.location.x) > 0.42)
        ev.to_mesh_clear()
        if far: print("STRAY", o.name, far)
    for o in bpy.data.objects: o.select_set(False)
    keep = [o for o in kids if not o.hide_render] + [rig]
    for o in keep: o.hide_viewport = False; o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    path = f"{OUT}/{nm.lower()}_game.glb"
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True, export_skins=True,
                              export_animations=True, export_animation_mode='NLA_TRACKS', export_morph=False, export_yup=True,
                              export_image_format='AUTO')
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in keep:
        if o.type == 'MESH':
            me = o.evaluated_get(dg).to_mesh(); tris += sum(len(p.vertices) - 2 for p in me.polygons); o.evaluated_get(dg).to_mesh_clear()
    report[nm] = dict(mb=round(os.path.getsize(path) / 1e6, 1), tris=tris, objects=len(keep))
print("EXPORT_DONE", json.dumps(report))

# preview of the relaxed pose
sc = bpy.context.scene; cam = sc.camera; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.6
cam.location = (0, -8, 0.95); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x = 700; sc.render.resolution_y = 700; sc.cycles.samples = 24
sc.render.filepath = OUT + "/relaxed_pose.png"; bpy.ops.render.render(write_still=True)

for nm in ("Hope",):
    rig = bpy.data.objects[nm + " rig"]
    rig.animation_data.action = bpy.data.actions.get(nm + "_stir")
    sc.frame_set(15)
    sc.render.filepath = OUT + "/stir_pose.png"; bpy.ops.render.render(write_still=True)
