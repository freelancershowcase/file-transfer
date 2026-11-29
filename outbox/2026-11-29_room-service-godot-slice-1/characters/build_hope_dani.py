"""Room Service: first MPFB 2 bodies for Hope and Dani, shaped to their sheets.
Skin, eyes, hair and clothes wait for the MPFB asset packs; preview uses plain colours."""
import bpy, sys, importlib, addon_utils, math, json, os
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
def imp(p, k):
    for m in list(sys.modules):
        if m.endswith(p): return getattr(importlib.import_module(m), k)
HS = imp("mpfb.services.humanservice", "HumanService")
HOP = imp("mpfb.entities.objectproperties", "HumanObjectProperties")
TS = imp("mpfb.services.targetservice", "TargetService")
OUT = "/home/claude/rs-chars/out"; os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

people = {
    # age: 0.5 = 25 years, 1.0 = 90 years in MakeHuman's scale
    "Hope": dict(macro=dict(gender=0.0, age=0.57, african=1.0, asian=0.0, caucasian=0.0, muscle=0.62, weight=0.55, height=0.70, proportions=0.6),
                 skin=(0.16, 0.09, 0.06), x=-0.55),
    "Dani": dict(macro=dict(gender=1.0, age=0.515, african=0.05, asian=0.05, caucasian=0.9, muscle=0.5, weight=0.42, height=0.5, proportions=0.55),
                 skin=(0.62, 0.43, 0.32), x=0.55),
}
report = {}
for name, p in people.items():
    h = HS.create_human()
    h.name = name + " body"
    for k, v in p["macro"].items():
        HOP.set_value(k, v, entity_reference=h)
    TS.reapply_macro_details(h)
    rig = HS.add_builtin_rig(h, "mixamo")
    rig.name = name + " rig"; rig.location.x = p["x"]
    m = bpy.data.materials.new(name + " preview skin"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*p["skin"], 1); b.inputs["Roughness"].default_value = 0.55
    h.data.materials.clear(); h.data.materials.append(m)
    bpy.context.view_layer.update()
    dims = h.dimensions
    report[name] = dict(height_m=round(max(dims) , 3), vertices=len(h.data.vertices), bones=len(rig.data.bones))

# preview render: front, orthographic, grey ground
sc = bpy.context.scene
cam_data = bpy.data.cameras.new("cam"); cam_data.type = 'ORTHO'; cam_data.ortho_scale = 2.3
cam = bpy.data.objects.new("cam", cam_data); sc.collection.objects.link(cam)
cam.location = (0, -6, 0.95); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
for loc, en in [((-2, -4, 3), 900), ((3, -3, 2), 400), ((0, 3, 3), 300)]:
    ld = bpy.data.lights.new("l", 'AREA'); ld.energy = en; ld.size = 3
    lo = bpy.data.objects.new("l", ld); lo.location = loc; sc.collection.objects.link(lo)
    lo.rotation_euler = (math.atan2(math.hypot(loc[0], loc[1]), loc[2]), 0, math.atan2(loc[0], -loc[1]) if loc[1] < 0 else math.pi)
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.42, 0.41, 0.40, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24
sc.render.resolution_x = 900; sc.render.resolution_y = 900
sc.render.filepath = OUT + "/hope_dani_bodies_preview.png"
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/hope_dani_bodies.blend", compress=True)
print("CHARS_DONE", json.dumps(report))
