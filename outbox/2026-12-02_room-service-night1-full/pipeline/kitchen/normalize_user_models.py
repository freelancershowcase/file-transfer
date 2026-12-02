"""Bring user models to real-world size, fix materials, export one GLB each with the origin at the bottom centre.
MODEL_DIR=<root> OUT_DIR=<godot assets/props>"""
import bpy, os, glob, math, json
from mathutils import Vector, Matrix
ROOT, OUT = os.environ["MODEL_DIR"], os.environ["OUT_DIR"]
os.makedirs(OUT, exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def load(path):
    e = os.path.splitext(path)[1].lower()
    if e == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst): dst.objects = src.objects
        for o in dst.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    elif e == ".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif e == ".obj": bpy.ops.wm.obj_import(filepath=path)
def meshes(): return [o for o in bpy.data.objects if o.type == 'MESH']
def bounds(objs):
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx
def pbr(name, col, rough=0.5, metal=0.0, alpha=1.0, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in col], 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: m.blend_method = 'BLEND'
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True)
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m
def set_mat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

def finish(name, objs, target, axis="max", rot=None, decimate=None):
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o not in objs: bpy.data.objects.remove(o)
    objs = meshes()
    # apply object transforms, optional rotation
    for o in objs:
        if o.parent:
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        o.data = o.data.copy()
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
        if rot: o.data.transform(Matrix.Rotation(math.radians(rot[1]), 4, rot[0]))
    if decimate:
        for o in objs:
            if len(o.data.polygons) > 3000:
                d = o.modifiers.new("dec", 'DECIMATE'); d.ratio = decimate
                bpy.context.view_layer.objects.active = o
                with bpy.context.temp_override(object=o, active_object=o): bpy.ops.object.modifier_apply(modifier="dec")
    mn, mx = bounds(objs)
    size = mx - mn
    cur = {"max": max(size), "height": size.z, "width": max(size.x, size.y)}[axis]
    s = (target / 100.0) / cur
    c = Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z))
    M = Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-c)
    for o in objs:
        o.data.transform(M)
        for p in o.data.polygons: p.use_smooth = True
    mn, mx = bounds(objs)
    for o in bpy.data.objects: o.select_set(o in objs)
    path = f"{OUT}/{name}.glb"
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_yup=True, export_image_format='AUTO')
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
    return dict(size_cm=[round(v * 100, 1) for v in (mx - mn)], tris=tris, mb=round(os.path.getsize(path) / 1e6, 2))

R = {}
# plate: white glazed porcelain, 26 cm
reset(); load(f"{ROOT}/plate/Plate/plate.blend")
for o in meshes(): set_mat(o, pbr("porcelain", (0.93, 0.91, 0.87), 0.18))
R["plate"] = finish("plate", meshes(), 26, "width")
# fork: stainless, 19 cm
reset(); load(f"{ROOT}/fork/Fork/Fork.blend")
for o in meshes(): set_mat(o, pbr("stainless", (0.78, 0.78, 0.77), 0.28, 1.0))
R["fork"] = finish("fork", meshes(), 19, "max")
# donut: drop the ground plane, relink its texture, 9.5 cm across
reset(); load(f"{ROOT}/34-donut/Donut/Donut.blend")
for img in bpy.data.images:
    if img.filepath and "donat" in img.filepath.lower():
        img.filepath = f"{ROOT}/34-donut/Donut/Tekstur_donat.png"; img.reload()
keep = [o for o in meshes() if not o.name.startswith(("Plane", "Es.001", "Donat.001"))]
cols = [(0.85, 0.15, 0.2), (0.95, 0.85, 0.3), (0.3, 0.6, 0.9), (0.95, 0.95, 0.9), (0.4, 0.75, 0.35)]
for i, o in enumerate([o for o in keep if o.name.startswith("Sphere")]):
    set_mat(o, pbr("sprinkle %d" % i, cols[i % len(cols)], 0.4))
for o in keep:
    if o.name == "Es": set_mat(o, pbr("chocolate icing", (0.27, 0.13, 0.07), 0.22))
    if o.name == "Donat": set_mat(o, pbr("fried dough", (1, 1, 1), 0.7, tex=f"{ROOT}/34-donut/Donut/Tekstur_donat.png"))
R["donut"] = finish("donut", keep, 9.5, "width", decimate=0.35)
# pumpkin: already textured, 26 cm across
reset(); load(f"{ROOT}/pumpkin/pumpkin/pumpkin_.obj")
for m in bpy.data.materials:
    if m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Roughness"].default_value = 0.62; n.inputs["Specular IOR Level"].default_value = 0.3
R["pumpkin"] = finish("pumpkin", meshes(), 26, "width")
# wine bottles: green glass, pale labels, natural cork foil; 30 cm tall
reset(); load(f"{ROOT}/wine_bottle_obj/Wine_bottle.obj")
for o in meshes():
    n = o.name
    if n in ("Line001", "Line038"): set_mat(o, pbr("bottle glass", (0.16, 0.30, 0.12), 0.06, 0.0, 0.75))
    elif n in ("Line037", "Line040"): set_mat(o, pbr("label paper", (0.86, 0.82, 0.70), 0.8))
    elif n in ("Line002", "Line039"): set_mat(o, pbr("capsule foil", (0.42, 0.20, 0.12), 0.4, 0.6))
    else: set_mat(o, pbr("label paper", (0.86, 0.82, 0.70), 0.8))
R["wine_bottles"] = finish("wine_bottles", meshes(), 30, "max", decimate=0.22)
# coffee cup: keep the standing cup only, sleeve texture, 12.5 cm tall
reset(); load(f"{ROOT}/coffee-cup/Coffee cup/obj/coffee cup.obj")
ms = meshes()
cent = {o: (lambda b: (b[0] + b[1]) / 2)(bounds([o])) for o in ms}
anchor = max(ms, key=lambda o: o.dimensions.y * (1 if "000" in o.name else 0.5))
group = [o for o in ms if (cent[o] - cent[anchor]).length < 4.5]
tex = f"{ROOT}/coffee-cup/Coffee cup/tex/coffee cup.jpg"
for o in group:
    mats = [m.name for m in o.data.materials if m]
    if any("black" in m for m in mats): set_mat(o, pbr("lid plastic", (0.06, 0.06, 0.06), 0.35))
    elif any("card" in m for m in mats): set_mat(o, pbr("sleeve card", (1, 1, 1), 0.85, tex=tex))
    else: set_mat(o, pbr("cup paper", (0.93, 0.92, 0.89), 0.55))
R["coffee_cup"] = finish("coffee_cup", group, 12.5, "max")
# whiskey glass: glass, amber whisky, the ice inside at the surface; 9.5 cm tall
reset(); load(f"{ROOT}/glass-of-whiskey/Glass of Whiskey/Glass_of_Whiskey-Obj.obj")
ms = meshes()
glass = max(ms, key=lambda o: len(o.data.polygons))
ice = next((o for o in ms if o.name.lower().startswith("gelo")), None)
for o in ms:
    if o == glass: set_mat(o, pbr("glass", (0.85, 0.87, 0.88), 0.04, 0.0, 0.22))
    elif o == ice: set_mat(o, pbr("ice", (0.92, 0.95, 0.97), 0.12, 0.0, 0.55))
    else: set_mat(o, pbr("whisky", (0.48, 0.2, 0.04), 0.05, 0.0, 0.9))
liquid = [o for o in ms if o not in (glass, ice)]
if ice and liquid:
    top = bounds(liquid)[1].z; ib = bounds([ice]); h = ib[1].z - ib[0].z
    gb = bounds([glass]); gc = (gb[0] + gb[1]) / 2; icc = (ib[0] + ib[1]) / 2
    ice.matrix_world = Matrix.Translation(Vector((gc.x - icc.x + 0.4, gc.y - icc.y - 0.3, (top - 0.35 * h) - icc.z))) @ ice.matrix_world
R["whiskey_glass"] = finish("whiskey_glass", ms, 8.8, "max")
# apple: bake a red-and-yellow skin onto it, 8 cm
reset(); load(f"{ROOT}/apple/apple/apple.obj")
ms = meshes()
for o in ms:
    if True:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.03); bpy.ops.object.mode_set(mode='OBJECT')
for o in ms: set_mat(o, pbr("apple skin", (0.55, 0.07, 0.05), 0.38))
R["apple"] = finish("apple", ms, 8, "width", decimate=0.3)
json.dump(R, open("/tmp/normalize_report.json", "w"), indent=1)
print("NORMALIZED", json.dumps(R))
