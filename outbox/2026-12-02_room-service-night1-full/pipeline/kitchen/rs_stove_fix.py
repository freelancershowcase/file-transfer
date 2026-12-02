"""Room Service: shorten the 2.3 m range to a believable ~1.45 m four-burner hotel range, keep burners round, add a steel worktop in the freed space.
BLEND=<source.blend> OUT=<new source.blend>"""
import bpy, os, json, re
from mathutils import Matrix, Vector
bpy.ops.wm.open_mainfile(filepath=os.environ["BLEND"])
Y0, F = -0.55, 0.62                      # pivot at the sink end of the range, keep 62 % of the length
BOX = dict(x=(-2.98, -1.70), y=(-0.75, 2.05), z=(0.0, 2.75))
SKIP = ("wall", "tile", "floor", "ceiling", "grout", "skirting", "pipe run")
def inside(p): return BOX["x"][0] <= p.x <= BOX["x"][1] and BOX["y"][0] <= p.y <= BOX["y"][1] and BOX["z"][0] <= p.z <= BOX["z"][1]
moved, scaled = [], []
for o in [o for o in bpy.data.objects if o.parent is None and o.type in ('MESH', 'LIGHT', 'EMPTY')]:
    if any(s in o.name.lower() for s in SKIP): continue
    if o.type == 'MESH':
        if o.dimensions.y > 3.3 or o.dimensions.x > 1.6: continue
        c = o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
    else:
        c = o.matrix_world.translation
    if not inside(c): continue
    ROUND = ("pot", "well", "pan", "lid", "ring", "burner", "grate", "knob", "flame", "vapour", "cap", "trivet")
    if o.type == 'MESH' and o.dimensions.y > 0.35 and not any(re.search(r'\b' + r + r's?\b', o.name.lower()) for r in ROUND):
        S = Matrix.Translation((0, Y0, 0)) @ Matrix.Diagonal((1, F, 1, 1)) @ Matrix.Translation((0, -Y0, 0))
        o.matrix_world = S @ o.matrix_world; scaled.append(o.name)
    else:
        dy = (Y0 + (c.y - Y0) * F) - c.y
        o.matrix_world = Matrix.Translation((0, dy, 0)) @ o.matrix_world; moved.append(o.name)
# oven doors hang from hinge empties, so they were moved but not narrowed: narrow each to its oven
def wcenter(o): return o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)
rt0 = bpy.data.objects.get('Range pressed top')
ys = [(rt0.matrix_world @ v.co).y for v in rt0.data.vertices]
ymin, ymax = min(ys) + 0.02, max(ys) - 0.02
w = (ymax - ymin - 0.04) / 2
centres = (ymin + w / 2, ymax - w / 2)
for (hn, bn), cy_new in zip((("Oven door hinge -0.35", "Oven back"), ("Oven door hinge 0.75", "Oven back.001")), centres):
    h, back = bpy.data.objects.get(hn), bpy.data.objects.get(bn)
    if not h: continue
    door = next((c for c in h.children if c.name.startswith("Oven insulated door")), None)
    if not door: continue
    cy_old = wcenter(door).y; f = w / door.dimensions.y
    S = Matrix.Translation((0, cy_new, 0)) @ Matrix.Diagonal((1, f, 1, 1)) @ Matrix.Translation((0, -cy_old, 0))
    for c in h.children_recursive:
        c.matrix_world = S @ c.matrix_world
    if back:
        cb = wcenter(back).y; fb = (w - 0.02) / back.dimensions.y
        back.matrix_world = Matrix.Translation((0, cy_new, 0)) @ Matrix.Diagonal((1, fb, 1, 1)) @ Matrix.Translation((0, -cb, 0)) @ back.matrix_world
    h.rotation_euler = (0, 0, 0)
print("DOORS", round(ymin, 3), round(ymax, 3), round(w, 3))
# the stock pot left on the cutting board goes onto the range-side worktop
pot = bpy.data.objects.get("Stock pot hollow stainless body.002")
if pot:
    pc = wcenter(pot)
    group = [o for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.parent is None and (wcenter(o) - pc).length < 0.35 and ("pot" in o.name.lower() or "lid" in o.name.lower())]
    target = Vector((-2.30, 1.62, 0.925 + (pc.z - min((pot.matrix_world @ Vector(b)).z for b in pot.bound_box))))
    for o in group:
        o.matrix_world = Matrix.Translation(target - pc) @ o.matrix_world
    print("POT_MOVED", [o.name for o in group])
# steel worktop cabinet in the gap the range left
rt = bpy.data.objects.get('Range pressed top')
end_y = max((rt.matrix_world @ v.co).y for v in rt.data.vertices) + 0.005 if rt else Y0 + (1.85 - Y0) * F + 0.02
length = 1.85 - end_y
steel = next((m for m in bpy.data.materials if m.name.lower().startswith("brushed stainless")), None)
def box(name, size, loc, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.object; b.name = name
    b.scale = size; bpy.ops.object.transform_apply(scale=True)
    bv = b.modifiers.new("bev", 'BEVEL'); bv.width = 0.004; bv.segments = 2
    if mat: b.data.materials.append(mat)
    col = bpy.data.collections.get('04 Range and extraction')
    if col:
        for c in list(b.users_collection): c.objects.unlink(b)
        col.objects.link(b)
    return b
box("Range side worktop", (0.76, length, 0.04), (-2.34, end_y + length / 2, 0.905), steel)
box("Range side cabinet body", (0.72, length - 0.04, 0.82), (-2.36, end_y + length / 2, 0.47), steel)
box("Range side cabinet kick", (0.70, length - 0.06, 0.08), (-2.38, end_y + length / 2, 0.04), next((m for m in bpy.data.materials if m.name.lower().startswith("charcoal rubber")), steel))
burners = sorted({(round(o.location.x, 2), round(o.location.y, 2)) for o in bpy.data.objects if o.name.startswith("Burner gas port")})
bpy.ops.wm.save_as_mainfile(filepath=os.environ["OUT"], compress=True)
kids = [o.name for o in bpy.data.objects if o.parent and o.parent.name in scaled + moved]
print("KIDS", kids[:30])
print("STOVE_FIX", json.dumps(dict(scaled=len(scaled), moved=len(moved), worktop_y=[round(end_y, 2), 1.85], scaled_names=scaled)))
