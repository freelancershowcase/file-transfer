"""Shahryar: replace the generator's hair cards with a stylised curly hair cap and a sculpted beard shell."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix, kdtree, noise

a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
ARM = bpy.data.objects['Shahryar_Rig']; BODY = bpy.data.objects['Shahryar | body']
mats = [m.name if m else '' for m in BODY.data.materials]
HI, BI, SI = mats.index('Hair'), mats.index('Beard'), mats.index('Skin')
rng = np.random.default_rng(7)
CFG_LOW = 0.125


def lin(c): return tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255) + 0.055) / 1.055) ** 2.4 for x in c)


def hair_mat(name, rgb, rough=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(rgb), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = 0.12; b.inputs['Coat Weight'].default_value = 0.0
    w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 140; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 6
    bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 0.5
    nt.links.new(w.outputs['Fac'], bu.inputs['Height']); nt.links.new(bu.outputs['Normal'], b.inputs['Normal'])
    return m


def bind(o, groups):
    o.parent = ARM; o.matrix_parent_inverse = ARM.matrix_world.inverted()
    md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ARM
    return o


coll = bpy.data.collections.get('02_Head_and_Face') or bpy.data.collections.new('02_Head_and_Face')
if coll.name not in sc.collection.children: sc.collection.children.link(coll)
mw = BODY.matrix_world
me = BODY.data
P = np.array([mw @ v.co for v in me.vertices])

# ---------------------------------------------------------------- beard shell
beard_v = sorted({v for f in me.polygons if f.material_index == BI for v in f.vertices})
kd = kdtree.KDTree(len(beard_v))
for i, vi in enumerate(beard_v): kd.insert(Vector(P[vi]), i)
kd.balance()
hb = ARM.matrix_world @ ARM.data.bones['Head'].head_local
TI = mats.index('Teeth'); tv = np.array([P[v] for f in me.polygons if f.material_index == TI for v in f.vertices])
mouth = Vector((0.0, tv[:, 1].min(), float(np.median(tv[:, 2]))))
skin_faces = []
for f in me.polygons:
    if f.material_index != SI: continue
    c = mw @ f.center
    if c.z < hb.z - CFG_LOW or c.z > hb.z + 0.03 or c.y > hb.y + 0.03: continue
    if ((c.x - mouth.x) / 0.030) ** 2 + ((c.z - mouth.z) / 0.011) ** 2 < 1 and c.y < mouth.y + 0.02: continue   # keep the lips clear
    if c.y > hb.y - 0.045 and c.z < hb.z - 0.07: continue                                                       # no beard down the side of the neck
    ax = abs(c.x); zl = np.interp(ax, [0.0, 0.026, 0.06, 0.09], [mouth.z + 0.016, mouth.z + 0.014, hb.z + 0.005, hb.z + 0.02])
    if c.z > zl: continue                                                                                          # trimmed cheek line
    n_ = (mw.to_3x3() @ f.normal).normalized()
    if (n_.z < -0.55 and c.z < mouth.z - 0.05) or c.z < mouth.z - 0.072: continue                                  # nothing under the jaw or down the neck
    co, idx, dist = kd.find(c)
    if dist < 0.009: skin_faces.append(f.index)
B = BODY.copy(); B.data = me.copy(); B.name = 'Shahryar | beard'; coll.objects.link(B)
if B.data.shape_keys: B.shape_key_clear()
for m_ in list(B.modifiers): B.modifiers.remove(m_)
bm = bmesh.new(); bm.from_mesh(B.data); bm.faces.ensure_lookup_table()
keep = set(skin_faces)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
for _ in range(2):   # soften the patch outline
    bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()
ring = {v: 0 for v in bm.verts if v.is_boundary}; front = list(ring)
for r in range(1, 4):
    nxt = []
    for v in front:
        for e in v.link_edges:
            o = e.other_vert(v)
            if o not in ring: ring[o] = r; nxt.append(o)
    front = nxt
for v in bm.verts:
    r = ring.get(v, 4); w = noise.noise(Vector(v.co) * 70.0)
    v.co += v.normal * ([0.0008, 0.003, 0.005, 0.0065, 0.0075][r] + 0.0035 * w * (r / 4))
bm.to_mesh(B.data); bm.free()
B.data.materials.clear(); beard_m = hair_mat('Shahryar | beard', (46, 29, 21), 0.75); B.data.materials.append(beard_m)
for p in B.data.polygons: p.use_smooth = True
sd = B.modifiers.new('Thickness', 'SOLIDIFY'); sd.thickness = 0.002; sd.offset = -1
B.parent = None; B.matrix_world = mw.copy(); bind(B, None)
B.modifiers.move(len(B.modifiers) - 1, 0)

# ---------------------------------------------------------------- curly hair cap
cap_faces = [f for f in me.polygons if f.material_index == HI]
tri = []
for f in cap_faces:
    vs = [P[i] for i in f.vertices]
    for k in range(1, len(vs) - 1): tri.append((vs[0], vs[k], vs[k + 1]))
tri = np.array(tri); area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
ctr = Vector((0, hb.y + 0.01, hb.z + 0.07))
N = 700
pick = rng.choice(len(tri), N, p=area / area.sum())
r1 = np.sqrt(rng.random(N)); r2 = rng.random(N)
pts = (1 - r1)[:, None] * tri[pick, 0] + (r1 * (1 - r2))[:, None] * tri[pick, 1] + (r1 * r2)[:, None] * tri[pick, 2]
# curl template: a small loose spiral tube
tmpl = bmesh.new()
bmesh.ops.create_circle(tmpl, segments=6, radius=0.0042)
prof = [v.co.copy() for v in tmpl.verts]; tmpl.free()
SEG = 22; turns = 1.35
cv, cf = [], []
for s in range(SEG):
    t = s / (SEG - 1); ang = t * turns * 2 * math.pi
    R = 0.010 * (1 - 0.25 * t)
    c = Vector((R * math.cos(ang), R * math.sin(ang), 0.006 * t))
    tan = Vector((-math.sin(ang), math.cos(ang), 0.006 / (R * turns * 2 * math.pi + 1e-6))).normalized()
    q = Vector((0, 0, 1)).rotation_difference(tan)
    taper = 1 - 0.6 * t
    for pv in prof: cv.append(c + q @ (pv * taper))
for s in range(SEG - 1):
    for k in range(6):
        k2 = (k + 1) % 6; cf.append((s * 6 + k, s * 6 + k2, (s + 1) * 6 + k2, (s + 1) * 6 + k))
cv = np.array(cv)
V, F = [], []
for i, p in enumerate(pts):
    n = Vector(p) - ctr; n.normalize()
    # curls lie on the surface and sweep back from the forehead
    back = Vector((0, 1, 0)); tang = (back - n * back.dot(n)).normalized() if abs(back.dot(n)) < 0.98 else Vector((1, 0, 0))
    side = n.cross(tang)
    rot = Matrix((tang, side, n)).transposed()
    spin = Matrix.Rotation(rng.uniform(0, 2 * math.pi), 3, 'Z')
    s_ = rng.uniform(0.8, 1.35) * (1.15 if p[2] > hb.z + 0.08 else 1.0)
    base = len(V)
    for v in cv:
        w = rot @ (spin @ Vector(v * s_))
        V.append(tuple(Vector(p) + n * 0.006 + w))
    F += [tuple(base + j for j in f) for f in cf]
hm = bpy.data.meshes.new('Shahryar | curly hair'); hm.from_pydata(V, [], F); hm.update()
for p in hm.polygons: p.use_smooth = True
H = bpy.data.objects.new('Shahryar | curly hair', hm); coll.objects.link(H)
hair_m = hair_mat('Shahryar | hair', (40, 26, 19), 0.55); hm.materials.append(hair_m)
g = H.vertex_groups.new(name='Head'); g.add(list(range(len(V))), 1.0, 'REPLACE'); bind(H, None)
# a dark base under the curls so no scalp shows between them
C = BODY.copy(); C.data = me.copy(); C.name = 'Shahryar | hair base'; coll.objects.link(C)
if C.data.shape_keys: C.shape_key_clear()
for m_ in list(C.modifiers): C.modifiers.remove(m_)
bm = bmesh.new(); bm.from_mesh(C.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != HI], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update()
for v in bm.verts: v.co += (Vector(v.co) - (mw.inverted() @ ctr)).normalized() * 0.002
bm.to_mesh(C.data); bm.free(); C.data.materials.clear(); C.data.materials.append(hair_m)
C.parent = None; C.matrix_world = mw.copy(); bind(C, None)
# ---------------------------------------------------------------- remove the generator's cards from the body
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in (HI, BI)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(me); bm.free()
# heavier, darker brows like the sheet
eb = bpy.data.materials.get('Eyebrows')
if eb:
    b = eb.node_tree.nodes.get('Principled BSDF')
    if b and not b.inputs['Base Color'].is_linked: b.inputs['Base Color'].default_value = (*lin((24, 16, 12)), 1)
print('beard faces', len(skin_faces), 'curls', N)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('ok')
