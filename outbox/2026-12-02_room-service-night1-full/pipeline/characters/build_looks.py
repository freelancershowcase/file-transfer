"""Room Service: Hope and Dani with the MakeHuman packs applied. Builds look options side by side for Yas to pick."""
import bpy, sys, importlib, addon_utils, math, json, os
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
def imp(p, k):
    for m in list(sys.modules):
        if m.endswith(p): return getattr(importlib.import_module(m), k)
HS = imp("mpfb.services.humanservice", "HumanService")
HOP = imp("mpfb.entities.objectproperties", "HumanObjectProperties")
TS = imp("mpfb.services.targetservice", "TargetService")
D = "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data"
OUT = "/home/claude/rs-chars/out"; os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

HOPE = dict(gender=0.0, age=0.57, african=1.0, asian=0.0, caucasian=0.0, muscle=0.62, weight=0.42, height=0.58, proportions=0.62)
DANI = dict(gender=1.0, age=0.515, african=0.05, asian=0.05, caucasian=0.9, muscle=0.42, weight=0.3, height=0.42, proportions=0.55)
looks = [
    ("Hope", HOPE, "young_african_female", "afro01", "eyebrow012", "eyelashes01", -0.5),
    ("Dani", DANI, "toigo_light_skin_male_bronze", "culturalibre_hair_05", "eyebrow009", "eyelashes02", 0.5),
]
# face and body shaping read from the sheets (hope_turnaround/expressions, C02_Dani)
SHAPE = {
    "Hope": {"head/head-oval": 0.5, "head/head-scale-vert-incr": 0.25, "head/head-scale-horiz-decr": 0.15,
             "cheek/l-cheek-bones-incr": 0.6, "cheek/r-cheek-bones-incr": 0.6, "cheek/l-cheek-volume-decr": 0.4, "cheek/r-cheek-volume-decr": 0.4,
             "chin/chin-height-incr": 0.2, "chin/chin-width-decr": 0.2, "neck/neck-scale-horiz-decr": 0.3, "neck/neck-scale-vert-incr": 0.3,
             "eyes/l-eye-bag-incr": 0.5, "eyes/r-eye-bag-incr": 0.5, "eyes/l-eye-height2-decr": 0.25, "eyes/r-eye-height2-decr": 0.25,
             "mouth/mouth-angles-down": 0.25, "mouth/mouth-lowerlip-volume-incr": 0.2, "nose/nose-scale-horiz-incr": 0.15,
             "torso/measure-shoulder-dist-incr": 0.45, "torso/measure-bust-circ-decr": 0.3, "torso/measure-hips-circ-decr": 0.3,
             "head/head-age-incr": 0.3},
    "Dani": {"head/head-oval": 0.4, "head/head-scale-vert-incr": 0.35, "head/head-scale-horiz-decr": 0.3,
             "cheek/l-cheek-volume-decr": 0.6, "cheek/r-cheek-volume-decr": 0.6, "cheek/l-cheek-bones-incr": 0.3, "cheek/r-cheek-bones-incr": 0.3,
             "nose/nose-scale-vert-incr": 0.4, "nose/nose-hump-incr": 0.4, "nose/nose-point-down": 0.2,
             "eyes/l-eye-bag-incr": 0.8, "eyes/r-eye-bag-incr": 0.8, "eyes/l-eye-height2-decr": 0.3, "eyes/r-eye-height2-decr": 0.3,
             "eyebrows/eyebrows-trans-down": 0.3, "chin/chin-prominent-incr": 0.3, "chin/chin-width-decr": 0.3,
             "neck/neck-scale-horiz-decr": 0.4, "neck/neck-scale-vert-incr": 0.4, "mouth/mouth-scale-horiz-incr": 0.2,
             "torso/measure-shoulder-dist-decr": 0.15, "torso/torso-scale-horiz-decr": 0.25},
}
TDIR = "/root/.config/blender/5.3/extensions/user_default/mpfb/data/targets"
SKIN_OVERRIDE = {"Hope": "/home/claude/rs-chars/textures/hope_skin_diffuse.png", "Dani": "/home/claude/rs-chars/textures/dani_skin_diffuse.png"}
def mhclo(sub, name):
    for r, _, fs in os.walk(os.path.join(D, sub, name)):
        for f in fs:
            if f.endswith(".mhclo"): return os.path.join(r, f)
def mhmat(sub, name):
    for r, _, fs in os.walk(os.path.join(D, sub, name)):
        for f in fs:
            if f.endswith(".mhmat"): return os.path.join(r, f)

report = {}
for name, macro, skin, hair, brow, lash, x in looks:
    h = HS.create_human(); h.name = name + " body"
    for k, v in macro.items(): HOP.set_value(k, v, entity_reference=h)
    TS.reapply_macro_details(h)
    for t, w in SHAPE.get(name, {}).items():
        TS.load_target(h, f"{TDIR}/{t}.target.gz", weight=w)
    rig = HS.add_builtin_rig(h, "mixamo"); rig.name = name + " rig"; rig.location.x = x
    HS.set_character_skin(mhmat("skins", skin), h, skin_type="GAMEENGINE")
    added = []
    for sub, asset, mat in [("eyes", "high-poly", "PROCEDURAL_EYES"), ("eyebrows", brow, "MAKESKIN"),
                            ("eyelashes", lash, "MAKESKIN"), ("teeth", "teeth_base", "MAKESKIN"), ("hair", hair, "MAKESKIN")]:
        f = mhclo(sub, asset)
        try:
            HS.add_mhclo_asset(f, h, asset_type=sub, subdiv_levels=1, material_type=mat); added.append(asset)
        except Exception as e:
            added.append(f"{asset} FAILED {e}")
    # dark brown irises, dark hair, and drop object-space normal maps that MPFB wires as tangent maps
    for ms in h.material_slots:
        m = ms.material
        if not (m and m.use_nodes): continue
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Roughness"].default_value = 0.62
            if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower() and name in SKIN_OVERRIDE:
                n.image = bpy.data.images.load(SKIN_OVERRIDE[name], check_existing=True)
    kids = [o for o in bpy.data.objects if o.parent in (h, rig)]
    for o in kids:
        for ms in o.material_slots:
            m = ms.material
            if not (m and m.use_nodes): continue
            nt = m.node_tree
            for n in nt.nodes:
                if n.type == 'GROUP' and "IrisMajorColor" in n.inputs:
                    n.inputs["IrisMajorColor"].default_value = (0.05, 0.025, 0.012, 1)
                    n.inputs["IrisMinorColor"].default_value = (0.11, 0.055, 0.025, 1)
                    n.inputs["IrisSection4Color"].default_value = (0.03, 0.015, 0.008, 1)
                    n.inputs["EyeWhiteColor"].default_value = (0.80, 0.76, 0.71, 1)
                if n.type == 'TEX_IMAGE' and n.image and "objnorm" in n.image.name:
                    for l in list(n.outputs[0].links): nt.links.remove(l)
            if o.name.endswith(hair):
                bsdf = nt.nodes.get("Principled BSDF")
                link = next((l for l in nt.links if l.to_node == bsdf and l.to_socket.name == "Base Color"), None)
                if link:
                    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
                    mix.inputs[0].default_value = 1.0
                    mix.inputs[7].default_value = (0.16, 0.12, 0.10, 1)
                    nt.links.new(link.from_socket, mix.inputs[6]); nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    bpy.context.view_layer.update()
    report[name] = dict(height_m=round(h.dimensions.z, 3), assets=added)

sc = bpy.context.scene
for loc, en in [((-2.5, -4, 3), 1100), ((3, -3, 2), 450), ((0, 3, 3), 500)]:
    ld = bpy.data.lights.new("l", 'AREA'); ld.energy = en; ld.size = 3
    lo = bpy.data.objects.new("l", ld); lo.location = loc; sc.collection.objects.link(lo)
    c = lo.constraints.new('TRACK_TO'); e = bpy.data.objects.new("t", None); sc.collection.objects.link(e)
    e.location = (0, 0, 1.2); c.target = e; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.36, 0.35, 0.34, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 32
sc.view_settings.view_transform = 'AgX'
cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x = 900; sc.render.resolution_y = 900
cd.type = 'ORTHO'; cd.ortho_scale = 2.6; cam.location = (0, -8, 0.95)
sc.render.filepath = f"{OUT}/looks_full.png"; bpy.ops.render.render(write_still=True)
cd.type = 'PERSP'; cd.lens = 85; sc.cycles.samples = 48
sc.render.resolution_x = 600; sc.render.resolution_y = 600
for nm in ("Hope", "Dani"):
    rig = bpy.data.objects[nm + " rig"]; hp = rig.matrix_world @ rig.pose.bones["mixamorig:Head"].head
    cam.location = (hp.x, hp.y - 1.15, hp.z + 0.09)
    sc.render.filepath = f"{OUT}/{nm.lower()}_head.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/hope_dani_looks.blend", compress=True)
print("LOOKS_DONE", json.dumps(report))
