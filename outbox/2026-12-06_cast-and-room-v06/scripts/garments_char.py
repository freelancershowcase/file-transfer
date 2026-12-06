"""Shahrazad v04 garments on the Ara 3D Gen body.

One-piece kaftan (pre-sewn tube + bell sleeves) draped by cloth simulation, waist sash,
slippers fitted to the feet, and the shawl (simulated hood + one soft wrap).
Gold bands are a vertex mask ('Trim') so they move with the cloth and export to Godot.

Usage: blender -b -P garments_v04.py -- <in.blend> <out.blend> <frames_robe> <frames_hood> <frames_wrap> [textures_dir]
"""
import bpy, bmesh, sys, math, numpy as np, mathutils
from math import sin, cos, pi
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = a[0], a[1]
FR_ROBE = int(a[2]) if len(a) > 2 else 50
FR_HOOD = int(a[3]) if len(a) > 3 else 45
FR_WRAP = int(a[4]) if len(a) > 4 else 40
TEX = a[5] if len(a) > 5 else '/home/claude/res'
import json
CFG = json.load(open(a[6])) if len(a) > 6 else {}
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene
ARM = bpy.data.objects[CFG.get('rig', 'Shahrazad_Rig')]
BODY = bpy.data.objects[CFG.get('body', 'Shahrazad | body')]
HEAD = bpy.data.objects.get(CFG.get('head', 'Shahrazad | portrait sculpt'))
_ht = ARM.data.bones.get('HeadTop_End')
H_BODY = CFG.get('height') or ((ARM.matrix_world @ _ht.head_local).z if _ht else max((BODY.matrix_world @ v.co).z for v in BODY.data.vertices))
def Z(v): return v * H_BODY / 1.68          # constants were set on the 168 cm Shahrazad
OPEN = CFG.get('open_front', False)
PANEL = CFG.get('front_panel', 0.0)   # closed robe whose front strip reads as an inner tunic
PFX = CFG.get('prefix', 'Kaftan')
TILE = 0.30

def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 if x / 255 > 0.04045 else x / 255 / 12.92 for x in c)

def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name); sc.collection.children.link(c)
    return c

# ---------------------------------------------------------------- helpers
def weights_of(obj, names):
    idx = {g.index for g in obj.vertex_groups if g.name in names}
    allg = {g.index for g in obj.vertex_groups if ARM.data.bones.get(g.name)}
    w = np.zeros(len(obj.data.vertices)); t = np.zeros(len(obj.data.vertices))
    for v in obj.data.vertices:
        for g in v.groups:
            if g.group in allg: t[v.index] += g.weight
            if g.group in idx: w[v.index] += g.weight
    return np.where(t > 0, w / np.maximum(t, 1e-9), 0)

BCO = np.array([v.co for v in BODY.data.vertices])
ARMS = weights_of(BODY, {b.name for b in ARM.data.bones if any(k in b.name for k in ('Arm', 'Hand', 'ForeArm'))})
def torso_bvh():
    keep = ARMS < 0.3
    bm = bmesh.new(); bm.from_mesh(BODY.data); bm.verts.ensure_lookup_table()
    kill = [f for f in bm.faces if not all(keep[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    t = BVHTree.FromBMesh(bm); bm.free(); return t
TORSO = torso_bvh()
bmf = bmesh.new(); bmf.from_mesh(BODY.data); FULL = BVHTree.FromBMesh(bmf); bmf.free()

def radial(z, ang, bvh, axis_y=0.0):
    """Outermost hit from the vertical axis at height z in direction ang (0 = +x, -pi/2 = front)."""
    c = mathutils.Vector((0, axis_y, z)); d = mathutils.Vector((cos(ang), sin(ang), 0)); far = 0.0; o = c.copy()
    for _ in range(6):
        hit = bvh.ray_cast(o, d, 1.0)
        if hit[0] is None: break
        far = (hit[0] - c).length; o = hit[0] + d * 0.0005
    return far

def make_obj(name, verts, faces, uvs, collection):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(uvs, dtype='f').ravel())
    for p in me.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)  # normals must face out, or colliding cloth gets pushed inside
    c0 = sum((v.co for v in bm.verts), mathutils.Vector()) / max(1, len(bm.verts))
    if bm.faces and sum((f.calc_center_median() - c0).dot(f.normal) for f in bm.faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); collection.objects.link(o); return o

def add_trim(o, mask):
    at = o.data.color_attributes.new('Trim', 'FLOAT_COLOR', 'POINT')
    for i, m in enumerate(mask): at.data[i].color = (m, m, m, 1)

def skin_to(o, fn):
    for v in o.data.vertices:
        ws = fn(np.array(v.co)); tot = sum(ws.values())
        for b, w in ws.items():
            g = o.vertex_groups.get(b) or o.vertex_groups.new(name=b); g.add([v.index], w / tot, 'REPLACE')
    o.parent = ARM; o.matrix_parent_inverse = ARM.matrix_world.inverted()
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = ARM
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_move_to_index(modifier='Armature', index=0)

def transfer_from_body(o):
    for g in BODY.vertex_groups:
        if g.name not in o.vertex_groups: o.vertex_groups.new(name=g.name)
    m = o.modifiers.new('WT', 'DATA_TRANSFER'); m.object = BODY; m.use_vert_data = True
    m.data_types_verts = {'VGROUP_WEIGHTS'}; m.vert_mapping = 'POLYINTERP_NEAREST'
    m.layers_vgroup_select_src = 'ALL'; m.layers_vgroup_select_dst = 'NAME'
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='WT')
    for g in list(o.vertex_groups):  # keep deform bones only
        if not ARM.data.bones.get(g.name): o.vertex_groups.remove(g)
    o.parent = ARM; o.matrix_parent_inverse = ARM.matrix_world.inverted()
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = ARM
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_move_to_index(modifier='Armature', index=0)

def collide(objs, outer=0.006, inner=0.002):
    for o in objs:
        if not any(m.type == 'COLLISION' for m in o.modifiers): o.modifiers.new('Collision', 'COLLISION')
        o.collision.thickness_outer = outer; o.collision.thickness_inner = inner; o.collision.cloth_friction = 6

def uncollide(objs):
    for o in objs:
        for m in list(o.modifiers):
            if m.type == 'COLLISION': o.modifiers.remove(m)

def cloth(o, pin=None, mass=0.3, tension=25, bending=2.0, shear=8, quality=8, air=2.0, dist=0.004, shrink=0.0):
    m = o.modifiers.new('Cloth', 'CLOTH'); s = m.settings
    s.quality = quality; s.mass = mass; s.tension_stiffness = tension; s.compression_stiffness = tension
    s.shear_stiffness = shear; s.bending_stiffness = bending; s.air_damping = air; s.shrink_min = shrink
    if pin: s.vertex_group_mass = pin; s.pin_stiffness = 1.0
    cs = m.collision_settings; cs.collision_quality = 4; cs.distance_min = dist; cs.use_self_collision = False
    return m

def run(objs, frames):
    sc.frame_start = 1; sc.frame_end = frames
    for o in objs:
        for m in o.modifiers:
            if m.type == 'CLOTH': m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f % 10 == 0: print('  frame', f, flush=True)
    for o in objs:
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_apply(modifier='Cloth')
    sc.frame_set(1)

# ---------------------------------------------------------------- kaftan body
gcoll = coll(CFG.get('collection', '06_Kaftan'))
for n in (('06_Wrap_Robe', '07_Underlayers', '08_Leather_Slippers', '05_Removable_Scarf') if CFG.get('clear', True) else ()):
    c = bpy.data.collections.get(n)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o)
Z_TOP = ARM.data.bones['Neck'].head_local.z - 0.02; Z_TIE = Z(CFG.get('z_tie', 1.15)); Z_HEM = Z(CFG.get('z_hem', 0.19))
COLS = 96
zs = np.r_[np.linspace(Z_TOP, Z_TIE, 18), np.linspace(Z_TIE - 0.012, Z_HEM, 70)]
ROWS = len(zs)
hips_w = max(radial(Z(0.90), 0.0, TORSO), radial(Z(0.90), pi, TORSO))
r_tie_x = radial(Z_TIE, 0.0, TORSO) + 0.02; r_tie_y = radial(Z_TIE, -pi / 2, TORSO) + 0.02; r_tie_b = radial(Z_TIE, pi / 2, TORSO) + 0.02
FLARE = CFG.get('flare_pow', 0.9)
verts = []; uvs_v = []
for i, z in enumerate(zs):
    below = z < Z_TIE
    t = (Z_TIE - z) / (Z_TIE - Z_HEM) if below else 0
    for j in range(COLS):
        ang = -pi / 2 + 2 * pi * j / COLS          # start at the front centre
        r_body = radial(z, ang, TORSO, axis_y=0.0)
        if z > Z(1.27) and abs(cos(ang)) > 0.55:      # cover the shoulder caps, not just the torso
            r_body = max(r_body, min(radial(z, ang, FULL, axis_y=0.0), 0.215))
        if r_body < 0.03: r_body = 0.06
        if not below:
            ease = (CFG.get('ease', 0.022) if z < Z(1.30) else 0.014 + 0.008 * (z - Z(1.30)) / 0.10) + CFG.get('ease_extra', 0.0)
            r = r_body + ease
        else:
            # front and back sized separately: the body is not centred on the axis
            cy0 = r_tie_y if sin(ang) < 0 else r_tie_b
            hy = CFG.get('hem_y', 0.27) if sin(ang) < 0 else CFG.get('hem_yb', CFG.get('hem_y', 0.27) * 0.85)
            cone_x = r_tie_x + (CFG.get('hem_x', 0.37) - r_tie_x) * t ** FLARE; cone_y = cy0 + (hy - cy0) * t ** FLARE
            r_cone = 1 / math.sqrt((cos(ang) / cone_x) ** 2 + (sin(ang) / cone_y) ** 2)
            r = max(r_cone, r_body + CFG.get('skirt_ease', 0.03))
            r *= 1 + 0.035 * t ** 1.2 * sin(13 * ang + 0.6)   # seeds for the folds
        verts.append((r * cos(ang), r * sin(ang), z))
        uvs_v.append((j / COLS, z))
    # bridge hollows (between the breasts, small of the back) so fabric spans them like real cloth
    row = np.array(verts[-COLS:]); rr = np.linalg.norm(row[:, :2], axis=1); th = np.arctan2(row[:, 1], row[:, 0])
    for _ in range(6): rr = np.maximum(rr, (np.roll(rr, 2) + np.roll(rr, -2)) / 2)
    verts[-COLS:] = [(r_ * cos(t_), r_ * sin(t_), z) for r_, t_ in zip(rr, th)]
faces = []; uvs = []
def uv_of(i, j):
    ang = 2 * pi * j / COLS
    return (ang * 0.25 / TILE, zs[i] / TILE)
for i in range(ROWS - 1):
    for j in range(COLS):
        k = (j + 1) % COLS
        # V neck: open the front centre at the top
        if OPEN:
            aj = min(j + 0.5, COLS - j - 0.5) / COLS * 2 * pi
            if aj < CFG.get('open_gap', 0.12): continue
        faces.append((i * COLS + j, i * COLS + k, (i + 1) * COLS + k, (i + 1) * COLS + j))
        u0 = uv_of(i, j); u1 = uv_of(i, j + 1); u2 = uv_of(i + 1, j + 1); u3 = uv_of(i + 1, j)
        uvs.extend([u0, u1, u2, u3])
robe = make_obj(f'{PFX} | body', verts, faces, uvs, gcoll)
# drop verts the V-neck left loose
bm = bmesh.new(); bm.from_mesh(robe.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.to_mesh(robe.data); bm.free()
co = np.array([v.co for v in robe.data.vertices])
# trim mask: hem band, neckline band
bmr = bmesh.new(); bmr.from_mesh(robe.data); bmr.verts.ensure_lookup_table()
neck_edge = np.array([v.co[:] for v in bmr.verts if v.is_boundary and v.co.z > 1.2])
bmr.free()
trim = np.zeros(len(co))
def band(d, half, soft=0.008): return float(np.clip(1 - (abs(d) - half) / soft, 0, 1))
TW = CFG.get('trim_scale', 1.0)
for i, p in enumerate(co):
    m = band(p[2] - (Z_HEM + 0.02 * TW), 0.018 * TW)
    aj = abs(math.atan2(p[0], -p[1]))
    if OPEN or PANEL:
        # wide gold bands down both front edges and round the back of the neck
        edge = PANEL or CFG.get('open_gap', 0.12)
        r_ = math.hypot(p[0], p[1]); d_arc = (aj - edge) * r_
        if -0.002 < d_arc < 0.05 * TW and p[1] < 0: m = max(m, float(np.clip(1 - (d_arc - 0.042 * TW) / 0.006, 0, 1)))
        if p[2] > Z_TOP - 0.05 and (not PANEL or abs(math.atan2(p[0], -p[1])) > PANEL): m = max(m, band(p[2] - Z_TOP, 0.04 * TW))
    else:
        z_line = Z(1.205) + (Z_TOP - Z(1.21)) * min(aj / 0.62, 1.0)
        if p[1] < 0 and aj < 0.72 and p[2] > Z(1.18): m = max(m, band(p[2] - z_line, CFG.get('v_band', 0.016) * TW))
        if p[2] > Z_TOP - 0.03: m = max(m, band(p[2] - Z_TOP, 0.012 * TW))
    trim[i] = m
add_trim(robe, trim)
pin = robe.vertex_groups.new(name='Pin')
for i, p in enumerate(co):
    z = p[2]
    w = 1.0 if z > Z(1.24) else (np.interp(z, [Z_TIE - 0.11, Z_TIE - 0.02, Z_TIE + 0.01, Z(1.24)], [0, 0.9, 0.9, 1.0]) if z > Z_TIE - 0.11 else 0)
    if w > 0: pin.add([i], float(w), 'REPLACE')

# ---------------------------------------------------------------- sleeves
def bone(n): return ARM.data.bones[n]
sleeves = []
for side in (('Left', 'Right') if CFG.get('sleeves', True) else ()):
    sh = bone(side + 'Arm'); fa = bone(side + 'ForeArm'); hd = bone(side + 'Hand')
    A = np.array(sh.head_local); B = np.array(fa.head_local); Cc = np.array(hd.head_local)
    axis_pts = [A + (B - A) * t for t in np.linspace(CFG.get('sleeve_start', 0.02), 1, 17)] + [B + (Cc - B) * t for t in np.linspace(0.06, 0.92, 16)]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(axis_pts, axis=0), axis=1))]
    R = 26; v = []; uvsl = []; fcs = []
    for i, p in enumerate(axis_pts):
        t = L[i] / L[-1]
        tgt = (axis_pts[min(i + 1, len(axis_pts) - 1)] - axis_pts[max(i - 1, 0)]); tgt /= np.linalg.norm(tgt)
        up = np.array([0, 0, 1.0]); s1 = np.cross(tgt, up); s1 /= np.linalg.norm(s1); s2 = np.cross(s1, tgt)
        r = (CFG.get('sleeve_r', 0.062) + CFG.get('sleeve_bell', 0.058) * t ** 1.7) * H_BODY / 1.68
        for k in range(R):
            an = 2 * pi * k / R
            sag = 1 + 0.18 * t ** 1.5 * max(0, -sin(an))  # fuller underneath, as a bell sleeve hangs
            v.append(p + (s1 * cos(an) + s2 * sin(an)) * r * sag)
    n = len(axis_pts)
    for i in range(n - 1):
        for k in range(R):
            k2 = (k + 1) % R
            fcs.append((i * R + k, i * R + k2, (i + 1) * R + k2, (i + 1) * R + k))
            for (ii, kk) in ((i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)):
                uvsl.append((kk / R * 2 * pi * 0.10 / TILE, L[ii] / TILE))
    o = make_obj(f'{PFX} | sleeve.{side[0]}', v, fcs, uvsl, gcoll)
    vt = np.array(v); tt = np.repeat(L / L[-1], R)
    cw = CFG.get('cuff', 0.06)
    add_trim(o, np.clip((tt - (1 - cw / L[-1])) / (0.012 / L[-1]), 0, 1))
    pg = o.vertex_groups.new(name='Pin')
    for i_, t_ in enumerate(tt):
        w = np.interp(t_, [0, 0.20, 0.32], [1, 0.9, 0])
        if w > 0: pg.add([i_], float(w), 'REPLACE')
    sleeves.append(o)

print('kaftan built; simulating', flush=True)
# light collision stand-in for the 64k-vertex body (same shape, about 10% of the faces)
PROXY = BODY.copy(); PROXY.data = BODY.data.copy(); PROXY.name = 'Body collision proxy'; sc.collection.objects.link(PROXY)
PROXY.shape_key_clear() if PROXY.data.shape_keys else None
for m in list(PROXY.modifiers): PROXY.modifiers.remove(m)
PROXY.parent = None; PROXY.matrix_world = BODY.matrix_world.copy()
dm = PROXY.modifiers.new('Decimate', 'DECIMATE'); dm.ratio = 0.10
with bpy.context.temp_override(object=PROXY, active_object=PROXY): bpy.ops.object.modifier_apply(modifier='Decimate')
PROXY.hide_render = True
collide([PROXY] + [bpy.data.objects[n] for n in CFG.get('extra_colliders', [])], outer=0.008, inner=0.003)
cloth(robe, 'Pin', mass=0.3, tension=35, bending=CFG.get('robe_bend', 3.0), shear=10, quality=6, air=2.5, dist=0.004)
for s_ in sleeves: cloth(s_, 'Pin', mass=0.3, tension=25, bending=0.4, shear=6, quality=6, air=2.5, dist=0.004)
run([robe] + sleeves, FR_ROBE)
print('kaftan draped', flush=True)
uncollide([bpy.data.objects[n] for n in CFG.get('extra_colliders', [])])

# ---------------------------------------------------------------- sash
co = np.array([v.co for v in robe.data.vertices])
ring = co[np.abs(co[:, 2] - Z_TIE) < 0.01]
xc = np.median(ring[:, 0]); yc = np.median(ring[:, 1])
ra = np.arctan2(ring[:, 1] - yc, ring[:, 0] - xc); rr = np.hypot(ring[:, 0] - xc, ring[:, 1] - yc)
N = 96; rad = np.zeros(N)
for j in range(N):
    an = 2 * pi * j / N - pi; d = np.abs((ra - an + pi) % (2 * pi) - pi)
    near = rr[d < 0.12]; rad[j] = np.percentile(near, 70) if len(near) else np.median(rr)
rad = np.convolve(np.r_[rad[-3:], rad, rad[:3]], np.ones(7) / 7, 'valid') + 0.006
SW = CFG.get('sash_w', 0.016)
v = []; fcs = []; rows = [-SW, -SW / 2, 0, SW / 2, SW]
for r_, dz in enumerate(rows):
    b = 1 + 0.015 * cos(dz / SW * pi / 2)
    for j in range(N):
        an = 2 * pi * j / N - pi; v.append((xc + rad[j] * b * cos(an), yc + rad[j] * b * sin(an), Z_TIE + dz))
for r_ in range(len(rows) - 1):
    for j in range(N):
        k = (j + 1) % N; fcs.append((r_ * N + j, r_ * N + k, (r_ + 1) * N + k, (r_ + 1) * N + j))
sash = make_obj(f'{PFX} | sash', v, fcs, None, gcoll)
sol = sash.modifiers.new('Thickness', 'SOLIDIFY'); sol.thickness = 0.004; sol.offset = 1

scoll = coll('08_Leather_Slippers')


def build_khimar():
    """One seamless scarf: covers the head, frames the face, falls over the shoulders."""
    shawl = coll('05_Removable_Scarf')
    dg = bpy.context.evaluated_depsgraph_get()
    hair = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(tuple(CFG.get('hair_prefix', ['Loose waves', 'Loose temple'])))]
    ears = [o for o in bpy.data.objects if o.name.startswith('Ear |')]
    HPt = np.array([HEAD.matrix_world @ v.co for v in HEAD.data.vertices])
    top_h, bot_h = HPt[:, 2].max(), HPt[:, 2].min(); hh_ = top_h - bot_h
    cx, cy = (HPt[:, 0].max() + HPt[:, 0].min()) / 2, (HPt[:, 1].max() + HPt[:, 1].min()) / 2
    hairline = top_h - CFG.get('open_top', 0.17) * hh_; chin = bot_h + 0.03 * hh_
    # smooth collider: convex hull of head, hair and ears above the jaw
    pts = []
    for o in [HEAD] + hair + ears:
        ev = o.evaluated_get(dg); me = ev.to_mesh(); pts += [tuple(o.matrix_world @ v.co) for v in me.vertices]; ev.to_mesh_clear()
    cut = Z(CFG.get('trim_hair_below', 1.38))
    for o in hair:     # hair under the scarf ends at the shoulders so nothing pokes through
        bm_ = bmesh.new(); bm_.from_mesh(o.data); mw_ = o.matrix_world
        bmesh.ops.delete(bm_, geom=[v for v in bm_.verts if (mw_ @ v.co).z < cut and (mw_ @ v.co).y > cy + CFG.get('keep_front_y', 0.0)], context='VERTS'); bm_.to_mesh(o.data); bm_.free()
    pts = [p_ for p_ in pts if p_[2] > max(cut, chin - 0.06) or (p_[1] > cy and p_[2] > chin - 0.1)]
    bm = bmesh.new()
    for p_ in pts: bm.verts.new(p_)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new('Head collision hull'); bm.to_mesh(me); bm.free()
    HP = bpy.data.objects.new('Head collision hull', me); sc.collection.objects.link(HP); HP.hide_render = True
    bm = bmesh.new(); ev = None
    for ob in [HP, PROXY, robe]:
        e_ = ob.evaluated_get(dg); m_ = e_.to_mesh(); m_.transform(ob.matrix_world) if ob is not HP else None; bm.from_mesh(m_); e_.to_mesh_clear()
    OB = BVHTree.FromBMesh(bm); bm.free()
    top_z = max(p_[2] for p_ in pts) + 0.014
    RR, CC = 84, 128
    P = np.zeros((RR, CC, 3))
    for j in range(CC):
        an = -pi / 2 + 2 * pi * j / CC; front = max(0, -sin(an)); back = max(0, sin(an))
        side = abs(cos(an))
        z_hem = Z(CFG.get('scarf_hem', 1.12)) + CFG.get('scarf_side_up', 0.14) * side ** 2 * (1 - back) - CFG.get('scarf_back', 0.14) * back ** 1.5
        d = mathutils.Vector((cos(an), sin(an), 0))
        for i in range(RR):
            s_ = i / (RR - 1); z = top_z - (top_z - z_hem) * s_ ** 1.15
            c = mathutils.Vector((cx, cy, z)); o_ = c.copy(); rr = 0.0
            for _ in range(10):
                h_ = OB.ray_cast(o_, d, 1.0)
                if h_[0] is None: break
                rr = (h_[0] - c).length; o_ = h_[0] + d * 0.0005
            OFF = CFG.get('scarf_off', 0.016)
            off = OFF if z > chin else OFF + 0.02 * min(1, (chin - z) / 0.12)
            P[i, j] = (rr + off, an, z)
    R_ = P[:, :, 0].copy()
    zz_ = P[:, :, 2]
    for i in range(RR):     # above the head nothing is hit: close the crown as a dome
        miss = R_[i] < 0.03
        if miss.any(): R_[i][miss] = np.nan
    for j in range(CC):
        col = R_[:, j]; ok = ~np.isnan(col)
        if not ok.any(): col[:] = 0.05; continue
        first = np.argmax(ok); col[:first] = np.linspace(0.02, col[first], first + 1)[:-1]
        col[np.isnan(col)] = np.interp(np.where(np.isnan(col))[0], np.where(~np.isnan(col))[0], col[~np.isnan(col)])
    neck = zz_ < chin + 0.01
    for _ in range(8):   # span the neck hollow from jaw to shoulders (no wrap-around), and gaps between locks
        pad = np.vstack([R_[:1].repeat(3, 0), R_, R_[-1:].repeat(3, 0)])
        avg = (pad[:-6] + pad[6:]) / 2 * 0.995
        R_ = np.where(neck, np.maximum(R_, avg), R_)
        R_ = np.maximum(R_, (np.roll(R_, 2, axis=1) + np.roll(R_, -2, axis=1)) / 2 * 0.995)
    V = [(cx, cy, top_z - 0.002)]
    for i in range(RR):
        for j in range(CC):
            r_, an, z = R_[i, j], P[i, j, 1], P[i, j, 2]; V.append((cx + r_ * cos(an), cy + r_ * sin(an), z))
    def vid(i, j): return 1 + i * CC + (j % CC)
    phi0 = CFG.get('face_open', 0.78); zc_o = (hairline + chin) / 2; hz = (hairline - chin) / 2
    OPENF = CFG.get('open_front', False)
    phi_c = CFG.get('chest_open', 1.15)
    def in_face(z, an):
        if sin(an) > -0.05: return False
        dz = (z - zc_o) / hz
        dth = abs(((an + pi / 2) + pi) % (2 * pi) - pi)
        if OPENF and dz < 0:     # open all the way down: the scarf hangs loose either side of the neck and chest
            t = min(1.0, -dz / 1.6)
            return dth < phi0 + (phi_c - phi0) * t
        if abs(dz) >= 1: return False
        return dth < phi0 * math.sqrt(1 - dz * dz)
    F = []; UV = []; open_v = set()
    for j in range(CC):
        F.append((0, vid(0, j), vid(0, j + 1))); UV += [(0.5, 0), (j / CC, 0.02), ((j + 1) / CC, 0.02)]
    circ = 2 * pi * 0.16
    for i in range(RR - 1):
        for j in range(CC):
            zc_ = (P[i, j, 2] + P[i + 1, j, 2]) / 2; ac = -pi / 2 + 2 * pi * (j + 0.5) / CC
            q = (vid(i, j), vid(i, j + 1), vid(i + 1, j + 1), vid(i + 1, j))
            if in_face(zc_, ac): open_v.update(q); continue
            F.append(q)
            for (ii, jj) in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)): UV.append((jj / CC * circ / 0.28, (top_z - P[ii, jj % CC, 2]) / 0.28))
    used = {v for f in F for v in f}; edge = open_v & used
    o = bpy.data.meshes.new('scarf'); o.from_pydata(V, [], F); o.update()
    uv = o.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array(UV, dtype='f').ravel())
    ob = bpy.data.objects.new(f"{CFG.get('shawl_name', 'Madder shawl')} | scarf", o); shawl.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(o)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # smooth the face opening into a clean curve (it starts as a stair-step of skipped quads)
    bnd = [v for v in bm.verts if v.is_boundary and v.co.z > chin - 0.06]
    for _ in range(25):
        new = {}
        for v in bnd:
            nb = [e.other_vert(v) for e in v.link_edges if e.is_boundary]
            if len(nb) == 2: new[v] = v.co * 0.4 + (nb[0].co + nb[1].co) * 0.3
        for v, c_ in new.items(): v.co = c_
    ctr_ = mathutils.Vector((cx, cy, (top_z + Z(1.1)) / 2)); out_ = sum(((f.calc_center_median() - ctr_).dot(f.normal) for f in bm.faces))
    if out_ < 0:
        for f in bm.faces: f.normal_flip()
    bm.to_mesh(o); bm.free()
    for p in o.polygons: p.use_smooth = True
    pg = ob.vertex_groups.new(name='Pin')
    for vi, v in enumerate(o.vertices):
        z = v.co.z; w = 0.0
        if z > hairline - 0.005: w = 1.0
        elif z > chin: w = CFG.get('side_pin', 0.55) + (1 - CFG.get('side_pin', 0.55)) * (z - chin) / (hairline - chin)
        elif z > chin - 0.05: w = CFG.get('side_pin', 0.55) * (z - (chin - 0.05)) / 0.05
        if vi in edge and (v.co.z > chin or not CFG.get('open_front', False)): w = max(w, 1.0 if v.co.z > zc_o else 0.6)
        if w > 0.01: pg.add([vi], float(w), 'REPLACE')
    collide([HP], outer=0.010, inner=0.004); collide([robe] + sleeves, outer=0.010, inner=0.003)
    cloth(ob, 'Pin', mass=CFG.get('scarf_mass', 0.3), tension=25, bending=CFG.get('scarf_bend', 0.9), shear=8, quality=9, air=3, dist=0.005)
    run([ob], FR_HOOD)
    print('scarf draped', flush=True)
    uncollide([BODY, HEAD, robe, HP] + hair + ears + sleeves)
    bpy.data.objects.remove(PROXY); bpy.data.objects.remove(HP)
    return ob

DO_SHAWL = CFG.get('shawl', True) and HEAD is not None
KHIMAR = CFG.get('khimar', False)
hood = wrap = None
PROXY_KEEP = PROXY
if DO_SHAWL and KHIMAR:
    hood = build_khimar()
elif DO_SHAWL:
    # ---------------------------------------------------------------- shawl: hood + one soft wrap
    shawl = coll('05_Removable_Scarf')
    s_g = float(ARM['GraftS']); po = np.array(ARM['GraftPo']); pg = np.array(ARM['GraftPg'])
    def fit(p): return pg + (np.array(p) - po) * s_g      # the hood blank was drawn for the v03 head
    hair = [o for o in bpy.data.objects if o.name.startswith(('Loose waves', 'Loose temple'))]
    ears = [o for o in bpy.data.objects if o.name.startswith('Ear |')]
    P = []; R, C = 56, 42
    vs = [0, .12, .25, .39, .50, .60, .75, 1]
    zz = [1.690, 1.715, 1.718, 1.692, 1.636, 1.545, 1.392, 1.162]
    yy = [-.076, -.032, .028, .083, .125, .151, .171, .178]
    ws = [.119, .143, .155, .160, .156, .149, .158, .175]
    dr = [.291, .265, .235, .204, .159, .106, .054, .010]
    for i in range(R):
        t = i / (R - 1); zc = np.interp(t, vs, zz); yc_ = np.interp(t, vs, yy); wd = np.interp(t, vs, ws); dp = np.interp(t, vs, dr)
        for j in range(C):
            u = j / (C - 1) * 2 - 1; an = u * pi * .62; k = abs(u)
            x = wd * sin(an) * (1 + .20 * k ** 3 * (1 - t)); y = yc_ - (.016 + .108 * t ** .8) * k ** 1.55
            z = zc - dp * (1 - cos(an)) - .016 * k ** 3 * (1 - t) + .014 * k * k * t ** 4
            P.append(fit((x, y, z)))
    fcs = []; uvh = []
    for r_ in range(R - 1):
        for j in range(C - 1):
            fcs.append((r_ * C + j, r_ * C + j + 1, (r_ + 1) * C + j + 1, (r_ + 1) * C + j))
            for (rr, jj) in ((r_, j), (r_, j + 1), (r_ + 1, j + 1), (r_ + 1, j)): uvh.append((jj / (C - 1) * 1.85, rr / (R - 1) * 2.45))
    bmo = bmesh.new()
    for ob in [BODY, robe] + sleeves:
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); bmo.from_mesh(me); ev.to_mesh_clear()
    OBS = BVHTree.FromBMesh(bmo); bmo.free()
    P = np.array(P)
    for i_, p_ in enumerate(P):
        if p_[2] > Z(1.47): continue
        c = mathutils.Vector((0, 0.0, p_[2])); d = mathutils.Vector((p_[0], p_[1], 0))
        if d.length < 1e-6: continue
        d.normalize(); o_ = c.copy(); far = 0
        for _ in range(8):
            h_ = OBS.ray_cast(o_, d, 1.0)
            if h_[0] is None: break
            far = (h_[0] - c).length; o_ = h_[0] + d * 0.0005
        have = math.hypot(p_[0], p_[1])
        if have < far + 0.018: P[i_][:2] = np.array(d[:2]) * (far + 0.018)
    hood = make_obj('Madder shawl | hood and back fall', P, fcs, uvh, shawl)
    pinh = hood.vertex_groups.new(name='Pin')
    for i in range(R):
        t = i / (R - 1)
        for j in range(C):
            u = abs(2 * j / (C - 1) - 1); w = 0.
            if i <= 2 and u <= .70: w = [1, .77, .38][i]
            if t < .42: w = max(w, .45 * max(0, 1 - u / .63) * sin(pi * t / .42) ** 2)
            if w: pinh.add([i * C + j], w, 'REPLACE')
    for s_ in sleeves + [robe]: pass
    hh = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in [HEAD] + hair + ears])
    hh = hh[hh[:, 2] > Z(1.47)]
    lo, hi = hh.min(0), hh.max(0); ctr = (lo + hi) / 2; rad = (hi - lo) / 2 + 0.012
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, location=tuple(ctr)); HP = bpy.context.active_object
    HP.name = 'Head collision stand-in'; HP.scale = tuple(rad); HP.hide_render = True
    bpy.ops.object.transform_apply(scale=True)
    collide([HP, robe] + sleeves, outer=0.012, inner=0.004)
    cloth(hood, 'Pin', mass=.25, tension=25, bending=.8, shear=8, quality=9, air=2, dist=.005)
    run([hood], FR_HOOD)
    print('hood draped', flush=True)
    # one soft wrap, dropped onto the shoulders over the hood
    collide([hood], outer=0.007, inner=0.003)
    allb = bmesh.new()
    for ob in [BODY, HP, robe, hood] + sleeves:
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); allb.from_mesh(me); ev.to_mesh_clear()
    OB = BVHTree.FromBMesh(allb); allb.free()
    RR, CC = CFG.get('wrap_rows', 18), 72; P = []; H = CFG.get('wrap_h', 0.34); WZ = Z(CFG.get('wrap_z', 1.36)); TAIL = CFG.get('wrap_tail', 0.0)
    for i in range(RR):
        t = i / (RR - 1)
        for j in range(CC):
            an = 2 * pi * j / CC; front = max(0, -sin(an)); back = max(0, sin(an))
            z_lo = WZ - 0.07 * front ** 1.6 + 0.02 * back + 0.03 - TAIL * back ** 2.5
            z = z_lo + (WZ + H + 0.03 - z_lo) * t
            rr = 0.0
            c = mathutils.Vector((0, 0.01, z)); d = mathutils.Vector((cos(an), sin(an), 0)); o_ = c.copy()
            for _ in range(8):
                h_ = OB.ray_cast(o_, d, 1.0)
                if h_[0] is None: break
                rr = (h_[0] - c).length; o_ = h_[0] + d * 0.0005
            rr = max(rr, 0.09) + 0.06
            P.append((rr * cos(an), 0.01 + rr * sin(an), z))
    P = np.array(P).reshape(RR, CC, 3)
    for i in range(RR):  # soften each ring so it is a loose loop, not a cast of the body
        ring_ = P[i]; d = ring_[:, :2] - np.array([0, 0.01]); r_ = np.linalg.norm(d, axis=1); th = np.arctan2(d[:, 1], d[:, 0])
        for _ in range(4): r_ = np.maximum(r_, (np.roll(r_, 1) + np.roll(r_, -1) + r_) / 3)
        ring_[:, 0] = r_ * np.cos(th); ring_[:, 1] = 0.01 + r_ * np.sin(th)
    P = P.reshape(-1, 3)
    circ = np.sum(np.linalg.norm(np.diff(np.vstack([P[:CC], P[:1]]), axis=0), axis=1))
    fcs = []; uvw = []
    for i in range(RR - 1):
        for j in range(CC):
            k = (j + 1) % CC; fcs.append((i * CC + j, i * CC + k, (i + 1) * CC + k, (i + 1) * CC + j))
            for (ii, jj) in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)): uvw.append((jj / CC * circ / 0.28, ii / (RR - 1) * (H + TAIL) / 0.28))
    wrap = make_obj('Madder shawl | soft wrap', P, fcs, uvw, shawl)
    pw = wrap.vertex_groups.new(name='Pin')
    for i in range(RR):
        t = i / (RR - 1)
        for j in range(CC):
            back = max(0, sin(2 * pi * j / CC)); side = abs(cos(2 * pi * j / CC)); w = max(0, 1 - abs(t - CFG.get('wrap_pin_t', 0.0)) / 0.35) * (0.45 * back + 0.15 * side)
            if w > 0.02: pw.add([i * CC + j], w, 'REPLACE')
    cloth(wrap, 'Pin', mass=CFG.get('wrap_mass', .35), tension=30, bending=CFG.get('wrap_bend', 2.5), shear=10, quality=10, air=4, dist=.006)
    run([wrap], FR_WRAP)
    print('wrap draped', flush=True)
    uncollide([BODY, HEAD, robe, hood] + hair + ears + sleeves)
    bpy.data.objects.remove(PROXY); bpy.data.objects.remove(HP)

else:
    uncollide([BODY, PROXY]); bpy.data.objects.remove(PROXY)
# ---------------------------------------------------------------- skinning + finishing
if not CFG.get('sash', True): bpy.data.objects.remove(sash); sash = None
for o in [robe] + sleeves + ([sash] if sash else []):
    if 'Pin' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['Pin'])
    transfer_from_body(o)
def shawl_w(p):
    x, y, z = p; side = 'Left' if x > 0 else 'Right'
    hz_ = (ARM.matrix_world @ ARM.data.bones['Head'].head_local).z
    head = float(np.clip((z - (hz_ - 0.089)) / 0.07, 0, 1)); neck = float(np.clip(1 - abs(z - (hz_ - 0.119)) / 0.07, 0, 1)) * 0.5
    sp = 1 - head
    return {'Head': head + 1e-4, 'Neck': neck + 1e-4, 'Spine2': sp + 1e-4, side + 'Shoulder': float(np.clip((abs(x) - 0.10) / 0.1, 0, 1)) * 0.4 + 1e-4}
for o in [x for x in (hood, wrap) if x]:
    o.vertex_groups.remove(o.vertex_groups['Pin']); skin_to(o, shawl_w)
for o in [robe] + sleeves + [x for x in (hood, wrap) if x]:
    m = o.modifiers.new('Fabric thickness', 'SOLIDIFY'); m.thickness = (CFG.get('wrap_thick', 0.006) if o is wrap else 0.006) if o in (hood, wrap) else 0.004; m.offset = 0
    m = o.modifiers.new('Smooth', 'SUBSURF'); m.levels = 1; m.render_levels = 1

if CFG.get('hair_scale'):
    hi = [i for i, m_ in enumerate(BODY.data.materials) if m_ and m_.name == 'Hair']
    if hi:
        hv = sorted({v for f in BODY.data.polygons if f.material_index == hi[0] for v in f.vertices})
        hb = ARM.matrix_world @ ARM.data.bones['Head'].head_local; ctr = np.array([0, hb.y, hb.z + 0.09])
        for vi in hv:
            co_ = np.array(BODY.data.vertices[vi].co); d_ = (ctr + (co_ - ctr) * CFG['hair_scale']) - co_
            BODY.data.vertices[vi].co = tuple(co_ + d_)
            if BODY.data.shape_keys:
                for kb in BODY.data.shape_keys.key_blocks: kb.data[vi].co = tuple(np.array(kb.data[vi].co) + d_)
# ---------------------------------------------------------------- materials
def img(path, color):
    im = bpy.data.images.load(path, check_existing=True); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; return im
def fabric(name, base, nrm, rou, tint, gold=None, plain=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nd = nt.nodes; L = nt.links
    nd.clear(); out = nd.new('ShaderNodeOutputMaterial'); bs = nd.new('ShaderNodeBsdfPrincipled'); L.new(bs.outputs[0], out.inputs[0])
    uv = nd.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def tex(p, color):
        n = nd.new('ShaderNodeTexImage'); n.image = img(p, color); L.new(uv.outputs[0], n.inputs[0]); return n
    c = tex(base, True); mul = nd.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    L.new(c.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1); col = mul.outputs[2]
    if plain:   # solid colour with only a whisper of the weave
        mp = nd.new('ShaderNodeMix'); mp.data_type = 'RGBA'; mp.blend_type = 'OVERLAY'; mp.inputs['Factor'].default_value = 0.15
        mp.inputs[6].default_value = (*lin(tuple(plain)), 1); L.new(c.outputs[0], mp.inputs[7]); col = mp.outputs[2]
    nmap = nd.new('ShaderNodeNormalMap'); nmap.inputs['Strength'].default_value = 0.7; L.new(tex(nrm, False).outputs[0], nmap.inputs['Color'])
    r = tex(rou, False); rough = r.outputs[0]
    if '_arm_' in rou:
        sp = nd.new('ShaderNodeSeparateColor'); L.new(r.outputs[0], sp.inputs[0]); rough = sp.outputs['Green']
    if gold:
        at = nd.new('ShaderNodeAttribute'); at.attribute_name = 'Trim'; at.attribute_type = 'GEOMETRY'
        guv = nd.new('ShaderNodeMapping'); guv.inputs['Scale'].default_value = (6.0, 6.0, 1.0); L.new(uv.outputs[0], guv.inputs['Vector'])
        g = nd.new('ShaderNodeTexImage'); g.image = img(gold, True); L.new(guv.outputs[0], g.inputs[0])
        gw = nd.new('ShaderNodeMix'); gw.data_type = 'RGBA'; gw.blend_type = 'MULTIPLY'; gw.inputs['Factor'].default_value = 1
        L.new(g.outputs[0], gw.inputs[6]); gw.inputs[7].default_value = (1.25, 1.05, 0.70, 1); g = gw
        mix = nd.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        L.new(at.outputs['Fac'], mix.inputs['Factor']); L.new(col, mix.inputs[6]); L.new(g.outputs[2], mix.inputs[7]); col = mix.outputs[2]
        mt = nd.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.6; L.new(at.outputs['Fac'], mt.inputs[0]); L.new(mt.outputs[0], bs.inputs['Metallic'])
    hs = nd.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.25; hs.inputs['Value'].default_value = 0.92
    L.new(col, hs.inputs['Color']); col = hs.outputs[0]
    L.new(col, bs.inputs['Base Color']); L.new(nmap.outputs[0], bs.inputs['Normal']); L.new(rough, bs.inputs['Roughness'])
    bs.inputs['Sheen Weight'].default_value = 0.06; bs.inputs['Sheen Tint'].default_value = (0.5, 0.35, 0.35, 1)
    return m
J = TEX + '/floral_jacquard_2k.gltf/textures/floral_jacquard_'
K = TEX + '/Fabric016_2K-JPG/Fabric016_2K-JPG_'
LE = TEX + '/leather_red_03_2k.gltf/textures/leather_red_03_'
gold_img = None
for im in bpy.data.images:
    if im.name.startswith('Brocade'): gold_img = im.filepath or None
brocade = bpy.data.images.get('Brocade.png')
gold_path = '/home/claude/work/tex/Brocade.png'
kaftan_m = fabric(CFG.get('robe_name', 'Kaftan | smoked plum jacquard'), J + 'diff_2k.jpg', J + 'nor_gl_2k.jpg', J + 'arm_2k.jpg', tuple(CFG.get('robe_tint', (1.05, 0.52, 0.50))), gold=None if CFG.get('no_trim') else gold_path, plain=CFG.get('plain_rgb'))
knit_m = fabric(CFG.get('knit_name', 'Madder shawl | Fabric016 knit'), K + 'Color.jpg', K + 'NormalGL.jpg', K + 'Roughness.jpg', tuple(CFG.get('knit_tint', (0.95, 1.20, 0.80))))
leather_m = fabric('Slipper | walnut leather', LE + 'coll1_2k.jpg', LE + 'nor_gl_2k.jpg', LE + 'rough_2k.jpg', tuple(CFG.get('leather_tint', (1.04, 2.6, 3.0))))
sole_m = bpy.data.materials.new('Slipper | layered sole'); sole_m.use_nodes = True; sole_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin((52, 34, 26)), 1)
sash_m = bpy.data.materials.new(f'{PFX} | sash'); sash_m.use_nodes = True; sash_m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(tuple(CFG.get('sash_rgb', (60, 36, 40)))), 1)
sash_m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
sash_m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.15
for o in [robe] + sleeves: o.data.materials.append(kaftan_m)
if PANEL:
    pm = fabric(CFG.get('panel_name', 'Tunic | cream linen'), J + 'diff_2k.jpg', J + 'nor_gl_2k.jpg', J + 'arm_2k.jpg', (1, 1, 1), plain=CFG.get('panel_rgb', (214, 196, 168)))
    robe.data.materials.append(pm)
    if 'panel_low_rgb' in CFG:
        pl = fabric('Under-robe | plum wool', J + 'diff_2k.jpg', J + 'nor_gl_2k.jpg', J + 'arm_2k.jpg', (1, 1, 1), plain=CFG['panel_low_rgb']); robe.data.materials.append(pl)
    for f in robe.data.polygons:
        c = robe.matrix_world @ f.center
        if c.y < 0 and abs(math.atan2(c.x, -c.y)) < PANEL and c.z < Z_TOP - 0.01: f.material_index = 1 if (c.z > Z_TIE or 'panel_low_rgb' not in CFG) else 2
sash.data.materials.append(sash_m) if sash else None
for o in [x for x in (hood, wrap) if x]: o.data.materials.append(knit_m)
for i_, m_ in enumerate(BODY.data.materials):
    if m_ and m_.name == 'Shoes': BODY.data.materials[i_] = leather_m
    if m_ and m_.name == 'Trousers':
        tr = bpy.data.materials.new('Trousers | charcoal plum wool'); tr.use_nodes = True
        b_ = tr.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (*lin(tuple(CFG.get('trouser_rgb', (52, 38, 36)))), 1); b_.inputs['Roughness'].default_value = 0.85
        b_.inputs['Sheen Weight'].default_value = 0.2
        BODY.data.materials[i_] = tr
if 'Scarf_Fit' in ARM.keys(): ARM['Scarf_Fit'] = 1.0
import os
for im_ in list(bpy.data.images):
    if not im_.packed_file and im_.source == 'FILE' and not os.path.exists(bpy.path.abspath(im_.filepath)): bpy.data.images.remove(im_)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=DST, compress=True)
print('ok', flush=True)
