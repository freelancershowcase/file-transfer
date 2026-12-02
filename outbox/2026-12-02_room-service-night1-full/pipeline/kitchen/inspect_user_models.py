"""Import each user model, report size (cm), triangles, materials and textures. MODEL_DIR=<root>"""
import bpy, os, json, glob
from mathutils import Vector
ROOT = os.environ["MODEL_DIR"]
PREF = [".blend", ".fbx", ".glb", ".gltf", ".obj", ".dae"]
def pick(folder):
    files = [f for f in glob.glob(folder + "/**/*", recursive=True) if os.path.isfile(f)]
    for ext in PREF:
        c = [f for f in files if f.lower().endswith(ext)]
        if c: return c[0]
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e = os.path.splitext(path)[1].lower()
    if e == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = src.objects
        for o in dst.objects:
            if o: bpy.context.scene.collection.objects.link(o)
    elif e == ".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif e in (".glb", ".gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif e == ".obj": bpy.ops.wm.obj_import(filepath=path)
    elif e == ".dae": bpy.ops.wm.collada_import(filepath=path)
out = {}
for d in sorted(os.listdir(ROOT)):
    p = pick(os.path.join(ROOT, d))
    if not p: out[d] = "no importable file"; continue
    try: load(p)
    except Exception as ex: out[d] = f"import failed: {ex}"; continue
    bpy.context.view_layer.update()
    ms = [o for o in bpy.data.objects if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
    if not pts: out[d] = "no meshes"; continue
    size = [round((max(q[i] for q in pts) - min(q[i] for q in pts)) * 100, 2) for i in range(3)]
    tris = sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in ms)
    imgs = sorted({os.path.basename(i.filepath) for i in bpy.data.images if i.filepath})
    missing = sorted({os.path.basename(i.filepath) for i in bpy.data.images if i.filepath and not os.path.exists(bpy.path.abspath(i.filepath)) and not i.packed_file})
    out[d] = dict(file=os.path.relpath(p, ROOT), size_cm_xyz=size, tris=tris, objects=len(ms), materials=sorted({m.name for o in ms for m in o.data.materials if m}), images=imgs[:12], missing_images=missing[:12], scene_unit=bpy.context.scene.unit_settings.scale_length)
print("MODELS", json.dumps(out, indent=1))
