"""Room Service: make the Hotel Levante kitchen Godot-ready (night 1 slice).
Blend look (Yas, 29 Nov): green tile and steel kept, terrazzo floor replaced by worn concrete,
beech wood on the raised service shelf plus a beech spice shelf under the 1987 menu, warmer stove light.
Then: apply modifiers, join static meshes by material, bake node materials to tileable textures, export GLB.
"""
import bpy, bmesh, os, math, json, mathutils
SRC = os.environ["BLEND"]; OUT = os.environ["OUT"]
os.makedirs(OUT + "/textures", exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
log = {}

# ---------- movable parts stay separate ----------
hinges = ["Cupboard hinge -2.42", "Cupboard hinge -3.08", "Cutlery drawer slide control", "Lift rise and fall shutter",
          "Locker door hinge", "Oven door hinge -0.35", "Oven door hinge 0.75", "Port door hinge", "Refrigerator hinge",
          "Lift car controller"]
movable = set()
for n in hinges:
    o = bpy.data.objects.get(n)
    if o:
        movable |= {o, *o.children_recursive}
log["movable_objects"] = len(movable)

# ---------- 1. floor: terrazzo tiles -> one worn concrete slab ----------
tiles = list(bpy.data.collections["03 Terrazzo floor"].objects)
xs, ys, zs = [], [], []
for o in tiles:
    for c in o.bound_box:
        w = o.matrix_world @ mathutils.Vector(c); xs.append(w.x); ys.append(w.y); zs.append(w.z)
x0, x1, y0, y1, ztop = min(xs), max(xs), min(ys), max(ys), max(zs)
for o in tiles:
    bpy.data.objects.remove(o, do_unlink=True)
me = bpy.data.meshes.new("Worn concrete floor")
bm = bmesh.new()
v = [bm.verts.new((x0, y0, ztop)), bm.verts.new((x1, y0, ztop)), bm.verts.new((x1, y1, ztop)), bm.verts.new((x0, y1, ztop))]
f = bm.faces.new(v); uv = bm.loops.layers.uv.new()
for loop, (u, w) in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
    loop[uv].uv = ((x1 - x0) * u / 2.0, (y1 - y0) * w / 2.0)   # one texture repeat per 2 m
bm.to_mesh(me); bm.free()
floor = bpy.data.objects.new("Worn concrete floor", me)
bpy.data.collections["01 Architecture"].objects.link(floor)
log["floor"] = dict(x=(round(x0, 2), round(x1, 2)), y=(round(y0, 2), round(y1, 2)), z=round(ztop, 3), tiles_removed=len(tiles))

def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m

# worn concrete, procedural (baked below)
conc = node_mat("Worn concrete")
nt = conc.node_tree; N = nt.nodes; L = nt.links
bsdf = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 1)
L.new(tc.outputs["Generated"], mp.inputs["Vector"])
n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 6; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.62
n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 1.6; n2.inputs["Detail"].default_value = 4
vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 90
for n in (n1, n2, vor): L.new(mp.outputs["Vector"], n.inputs["Vector"])
ramp = N.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[0].color = (0.17, 0.16, 0.148, 1)
ramp.color_ramp.elements[1].position = 0.70; ramp.color_ramp.elements[1].color = (0.32, 0.30, 0.28, 1)
L.new(n1.outputs["Fac"], ramp.inputs["Fac"])
stain = N.new("ShaderNodeMix"); stain.data_type = 'RGBA'; stain.blend_type = 'MULTIPLY'
L.new(n2.outputs["Fac"], stain.inputs["Factor"]); L.new(ramp.outputs["Color"], stain.inputs[6]); stain.inputs[7].default_value = (0.78, 0.74, 0.68, 1)
pits = N.new("ShaderNodeMix"); pits.data_type = 'RGBA'; pits.blend_type = 'DARKEN'
mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.08
L.new(vor.outputs["Distance"], mr.inputs["Value"])
inv = N.new("ShaderNodeMath"); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(mr.outputs["Result"], inv.inputs[1])
L.new(inv.outputs["Value"], pits.inputs["Factor"]); L.new(stain.outputs[2], pits.inputs[6]); pits.inputs[7].default_value = (0.2, 0.19, 0.18, 1)
L.new(pits.outputs[2], bsdf.inputs["Base Color"])
rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.55; rr.inputs["To Max"].default_value = 0.9
L.new(n2.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs["Result"], bsdf.inputs["Roughness"])
bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
L.new(n1.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
floor.data.materials.append(conc)

# ---------- 2. beech: raised service shelf + new spice shelf under the menu ----------
beech = bpy.data.materials["End grain and worn beech board"]
rs = bpy.data.objects.get("Raised service shelf")
if rs:
    rs.data.materials.clear(); rs.data.materials.append(beech)
menu = next((o for o in sc.objects if o.type == 'MESH' and o.material_slots and o.material_slots[0].material and
             o.material_slots[0].material.name.startswith("Original 1987 room service menu")), None)
if menu:
    c = menu.matrix_world.translation.copy()
    nrm = (menu.matrix_world.to_3x3() @ mathutils.Vector((0, 0, 1))).normalized()
    # the card faces out from the wall; the shelf sits 18 cm below its centre, 22 cm deep, 90 cm wide
    out = mathutils.Vector((nrm.x, nrm.y, 0)).normalized() if abs(nrm.z) < 0.9 else mathutils.Vector((0, -1, 0))
    side = out.cross(mathutils.Vector((0, 0, 1))).normalized()
    centre = c - mathutils.Vector((0, 0, 0.30)) + out * 0.11
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    sh = bpy.context.object; sh.name = "Beech spice shelf"
    sh.rotation_euler = (0, 0, math.atan2(side.y, side.x)); sh.scale = (0.9, 0.22, 0.028)
    bpy.ops.object.transform_apply(scale=True)
    bev = sh.modifiers.new("Bevel", 'BEVEL'); bev.width = 0.004; bev.segments = 2
    sh.data.materials.append(beech)
    for s in (-0.38, 0.38):
        bpy.ops.mesh.primitive_cube_add(size=1, location=centre + side * s - mathutils.Vector((0, 0, 0.07)) - out * 0.03)
        br = bpy.context.object; br.name = "Beech spice shelf bracket"
        br.rotation_euler = sh.rotation_euler; br.scale = (0.02, 0.14, 0.12); bpy.ops.object.transform_apply(scale=True)
        br.data.materials.append(bpy.data.materials["Oxidised steel in joints"])
    log["spice_shelf"] = dict(at=[round(x, 2) for x in centre], under="1987 menu card")

# ---------- 3. warmer stove light (Godot gets its own lights; kept for the Blender file) ----------
for o in sc.objects:
    if o.type == 'LIGHT' and o.name.startswith("Burner warm contribution"):
        o.data.energy = 30.0

# ---------- 4. apply modifiers ----------
bpy.ops.object.select_all(action='DESELECT')
meshes = [o for o in sc.objects if o.type == 'MESH' and o.visible_get()]
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.convert(target='MESH')
log["tris_after_modifiers"] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.visible_get())

# ---------- 5. bake node materials to tileable 2K textures ----------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8
procedural = ["Worn concrete", "Brushed stainless steel with restrained directional wear", "End grain and worn beech board"]
baked = {}
for mname in procedural:
    m = bpy.data.materials.get(mname)
    if not m: continue
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(50, 50, 0))
    pl = bpy.context.object; pl.data.materials.append(m)
    nodes = m.node_tree.nodes
    imgs = {}
    # metals have no diffuse colour, so bake the base colour with metallic switched off (fix: steel came out black)
    for nd in nodes:
        if nd.type == 'BSDF_PRINCIPLED':
            mi = nd.inputs["Metallic"]
            for lk in list(mi.links): m.node_tree.links.remove(lk)
            mi.default_value = 0.0
    for kind in ("albedo", "roughness", "normal"):
        img = bpy.data.images.new(f"{mname[:24]}_{kind}", 2048, 2048, alpha=False, float_buffer=False)
        img.colorspace_settings.name = 'sRGB' if kind == "albedo" else 'Non-Color'
        tn = nodes.new("ShaderNodeTexImage"); tn.image = img
        for n in nodes: n.select = False
        tn.select = True; nodes.active = tn
        bpy.ops.object.select_all(action='DESELECT'); pl.select_set(True); bpy.context.view_layer.objects.active = pl
        if kind == "albedo":
            sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
            bpy.ops.object.bake(type='DIFFUSE')
        elif kind == "roughness":
            bpy.ops.object.bake(type='ROUGHNESS')
        else:
            bpy.ops.object.bake(type='NORMAL')
        safe = mname.split(" ")[0].lower() + "_" + mname.split(" ")[1].lower() if " " in mname else mname.lower()
        path = f"{OUT}/textures/{safe}_{kind}.png"
        img.filepath_raw = path; img.file_format = 'PNG'; img.save()
        imgs[kind] = path; nodes.remove(tn)
    bpy.data.objects.remove(pl, do_unlink=True)
    # rebuild the material as plain image textures (exports to glTF; Godot sets triplanar by name)
    new = bpy.data.materials.new(mname + " _triplanar"); new.use_nodes = True
    n2 = new.node_tree.nodes; l2 = new.node_tree.links; b2 = n2["Principled BSDF"]
    ta = n2.new("ShaderNodeTexImage"); ta.image = bpy.data.images.load(imgs["albedo"]); l2.new(ta.outputs["Color"], b2.inputs["Base Color"])
    tr = n2.new("ShaderNodeTexImage"); tr.image = bpy.data.images.load(imgs["roughness"]); tr.image.colorspace_settings.name = 'Non-Color'; l2.new(tr.outputs["Color"], b2.inputs["Roughness"])
    tnn = n2.new("ShaderNodeTexImage"); tnn.image = bpy.data.images.load(imgs["normal"]); tnn.image.colorspace_settings.name = 'Non-Color'
    nm = n2.new("ShaderNodeNormalMap"); l2.new(tnn.outputs["Color"], nm.inputs["Color"]); l2.new(nm.outputs["Normal"], b2.inputs["Normal"])
    if "steel" in mname.lower(): b2.inputs["Metallic"].default_value = 1.0
    m.user_remap(new)
    baked[mname] = imgs
log["baked_materials"] = list(baked)

# ---------- 6. join static meshes by material ----------
static = [o for o in sc.objects if o.type == 'MESH' and o.visible_get() and o not in movable and not o.hide_render]
groups = {}
for o in static:
    key = o.material_slots[0].material.name if o.material_slots and o.material_slots[0].material else "none"
    groups.setdefault(key, []).append(o)
joined = 0
for key, objs in groups.items():
    if len(objs) < 2: continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); objs[0].name = "Static | " + key[:50]; joined += 1
log["joined_groups"] = joined
log["mesh_objects_after"] = sum(1 for o in sc.objects if o.type == 'MESH' and o.visible_get())
log["tris_final"] = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sc.objects if o.type == 'MESH' and o.visible_get())

# ---------- 7. save + export ----------
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/kitchen_game.blend", compress=True)
bpy.ops.export_scene.gltf(filepath=OUT + "/kitchen_game.glb", export_format='GLB', export_apply=True, use_visible=True,
                          export_lights=False, export_cameras=False, export_image_format='AUTO')
log["glb_mb"] = round(os.path.getsize(OUT + "/kitchen_game.glb") / 1e6, 1)
json.dump(log, open(OUT + "/kitchen_optimisation_log.json", "w"), indent=2)
print("KITCHEN_DONE", json.dumps(log))
