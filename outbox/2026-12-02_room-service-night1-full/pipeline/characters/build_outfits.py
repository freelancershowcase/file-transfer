"""Room Service: dress Hope and Dani from their sheets. Opens hope_dani_looks.blend (from build_looks.py)."""
import bpy, bmesh, sys, importlib, addon_utils, math, os, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
def imp(p, k):
    for m in list(sys.modules):
        if m.endswith(p): return getattr(importlib.import_module(m), k)
HS = imp("mpfb.services.humanservice", "HumanService")
D = "/root/.config/blender/5.3/extensions/.user/user_default/mpfb/data/clothes"
TX = "/home/claude/rs-chars/textures"
OUT = "/home/claude/rs-chars/out"
bpy.ops.wm.open_mainfile(filepath=OUT + "/hope_dani_looks.blend")
sc = bpy.context.scene

def bone(rig, n): return rig.matrix_world @ rig.pose.bones["mixamorig:" + n].head
def mat(name, col, rough=0.8, metal=0.0, tex=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in col], 1); b.inputs["Roughness"].default_value = rough  # colours given in sRGB
    b.inputs["Metallic"].default_value = metal
    if tex:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex, check_existing=True)
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m
def link(o):
    sc.collection.objects.link(o); return o
def rig_to(obj, rig, body):
    """Parent to the armature and copy skin weights from the body."""
    obj.parent = rig; obj.matrix_parent_inverse = rig.matrix_world.inverted()
    for vg in body.vertex_groups:
        if vg.name not in obj.vertex_groups: obj.vertex_groups.new(name=vg.name)
    dt = obj.modifiers.new("w", 'DATA_TRANSFER'); dt.object = body
    dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'
    dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'
    bpy.context.view_layer.objects.active = obj; obj.select_set(True)
    with bpy.context.temp_override(object=obj, active_object=obj):
        bpy.ops.object.modifier_apply(modifier="w")
    am = obj.modifiers.new("Armature", 'ARMATURE'); am.object = rig
def body_bvh(body):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(body.matrix_world)
    t = BVHTree.FromBMesh(bm); ev.to_mesh_clear(); return t, bm
def surface_point(bvh, origin, direction):
    hit = bvh.ray_cast(Vector(origin), Vector(direction).normalized(), 2.0)
    return hit[0], hit[1]

def roll_sleeves(cloth, body, rig, keep=0.18):
    """Delete sleeve below the elbow (t > keep along the forearm), add a rolled cuff, unhide the forearms on the body."""
    for side in ("Left", "Right"):
        e, w = bone(rig, side + "ForeArm"), bone(rig, side + "Hand")
        axis = (w - e); L = axis.length; axis.normalize()
        def below(p, margin=0.0):
            t = (p - e).dot(axis) / L
            d = ((p - e) - axis * (p - e).dot(axis)).length
            return t > keep + margin and d < 0.11 and t < 1.6
        bm = bmesh.new(); bm.from_mesh(cloth.data)
        mw = cloth.matrix_world
        dead = [v for v in bm.verts if below(mw @ v.co)]
        bmesh.ops.delete(bm, geom=dead, context='VERTS')
        edge = [ed for ed in bm.edges if ed.is_boundary and all(abs((mw @ v.co - e).dot(axis) / L - keep) < 0.12 for v in ed.verts)
                and all(((mw @ v.co - e) - axis * (mw @ v.co - e).dot(axis)).length < 0.11 for v in ed.verts)]
        if edge:
            ex = bmesh.ops.extrude_edge_only(bm, edges=edge)
            nv = [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]
            c = sum((v.co for v in nv), Vector()) / len(nv)
            ax_local = (mw.inverted().to_3x3() @ axis).normalized()
            for v in nv:
                v.co = c + (v.co - c) * 1.18 - ax_local * 0.035
            ex2 = bmesh.ops.extrude_edge_only(bm, edges=[g for g in ex["geom"] if isinstance(g, bmesh.types.BMEdge)])
            nv2 = [g for g in ex2["geom"] if isinstance(g, bmesh.types.BMVert)]
            c2 = sum((v.co for v in nv2), Vector()) / len(nv2)
            for v in nv2:
                v.co = c2 + (v.co - c2) * 0.9 - ax_local * 0.008
        bm.to_mesh(cloth.data); bm.free()
        # forearms back on the body: zero them in any mask/delete group
        for md in body.modifiers:
            if md.type == 'MASK' and md.vertex_group in body.vertex_groups:
                vg = body.vertex_groups[md.vertex_group]
                ids = [v.index for v in body.data.vertices if below(body.matrix_world @ v.co, -0.06)]
                if md.invert_vertex_group: vg.remove(ids)
                else: vg.add(ids, 1.0, 'REPLACE')
    cloth.data.update()

def retex(obj, path, rough=0.85):
    for ms in obj.material_slots:
        m = ms.material
        if not (m and m.use_nodes): continue
        for n in m.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and "diffuse" in n.image.name.lower():
                n.image = bpy.data.images.load(path, check_existing=True)
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Roughness"].default_value = rough

def apron(body, rig, name, top_z, bottom_z, front_arc=200, col=(0.17, 0.165, 0.155), cloth=None):
    """Apron hanging straight from the waist, wrapped round the front of the hips, with a waist band and front tie."""
    pts = [body.matrix_world @ v.co for v in body.data.vertices]
    hc = bone(rig, 'Hips')
    hip = [p for p in pts if abs(p.z - (top_z - 0.08)) < 0.02 and abs(p.x - hc.x) < 0.22 and abs(p.y - hc.y) < 0.18]
    cx = sum(p.x for p in hip) / len(hip); cy = sum(p.y for p in hip) / len(hip)
    rx = max(abs(p.x - cx) for p in hip) + 0.03; ry = max(abs(p.y - cy) for p in hip) + 0.03
    src = cloth if cloth is not None else body
    wpts = [src.matrix_world @ v.co for v in src.data.vertices]
    waist = [p for p in wpts if abs(p.z - top_z) < 0.015 and abs(p.x - hc.x) < 0.22 and abs(p.y - hc.y) < 0.18]
    wx = max(abs(p.x - cx) for p in waist) + 0.006 if waist else rx - 0.02
    wy = max(abs(p.y - cy) for p in waist) + 0.006 if waist else ry - 0.02
    bm = bmesh.new(); cols, rows = 28, 18
    a0 = math.radians(-90 - front_arc / 2); a1 = math.radians(-90 + front_arc / 2)
    grid = []
    for j in range(rows + 1):
        z = top_z - (top_z - bottom_z) * j / rows
        t = j / rows
        ex = wx + (rx - wx) * min(1.0, t * 3.0); ey = wy + (ry - wy) * min(1.0, t * 3.0)
        flare = 1 + 0.08 * t ** 1.5
        row = []
        for i in range(cols + 1):
            a = a0 + (a1 - a0) * i / cols
            fold = 0.006 * math.sin(i * 1.7 + j * 0.3) * (j / rows)
            row.append(bm.verts.new((cx + (ex * flare + fold) * math.cos(a), cy + (ey * flare + fold) * math.sin(a), z)))
        grid.append(row)
    for j in range(rows):
        for i in range(cols):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    # waist band all round
    band = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        band.append([bm.verts.new((cx + (wx + 0.003) * math.cos(a), cy + (wy + 0.003) * math.sin(a), top_z + dz)) for dz in (0.0, 0.03)])
    for k in range(48):
        a, b = band[k], band[(k + 1) % 48]
        bm.faces.new((a[0], b[0], b[1], a[1]))
    # front tie: two hanging tails slightly off-centre
    for off, ang in ((-0.025, -8), (0.02, 6)):
        x0 = cx + off; y0 = cy - wy - 0.008
        q = [bm.verts.new((x0 + dx + math.sin(math.radians(ang)) * dz, y0, top_z - dz)) for dz in (0.0, 0.22) for dx in (-0.012, 0.012)]
        bm.faces.new((q[0], q[1], q[3], q[2]))
    # front pocket outline as a thin raised patch
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    sol = o.modifiers.new("thick", 'SOLIDIFY'); sol.thickness = 0.003
    o.data.materials.append(mat(name + " canvas", col, 0.9))
    for p in o.data.polygons: p.use_smooth = True
    rig_to(o, rig, body)
    return o

def headwrap(body, hair, rig, name, col=(0.17, 0.18, 0.20)):
    """Cotton headwrap built over the hair volume: fold bands, flat front edge, knot at the nape."""
    hp = bone(rig, "Head"); top = rig.matrix_world @ rig.pose.bones["mixamorig:Head"].tail
    hv = [hair.matrix_world @ v.co for v in hair.data.vertices]
    cz = (hp.z + top.z) / 2 + 0.02
    rx = max(abs(p.x - hp.x) for p in hv) * 0.92; ry = max(abs(p.y - hp.y) for p in hv) * 0.95
    rz = (max(p.z for p in hv) - cz) * 0.95
    cy = (max(p.y for p in hv) + min(p.y for p in hv)) / 2
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        band = 0.004 * math.sin((z * 9 + 0.3 * math.sin(math.atan2(y, x) * 2)) * math.pi)
        v.co = Vector((hp.x + x * (rx + band), cy + y * (ry + band), cz + z * (rz + band * 0.5)))
    # clean planar cut: high at the forehead, low at the nape
    F = Vector((hp.x, cy - ry, cz + 0.28 * rz)); B = Vector((hp.x, cy + ry, cz - 0.62 * rz))
    nrm = (B - F).cross(Vector((1, 0, 0))).normalized()
    if nrm.z < 0: nrm = -nrm
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=F, plane_no=nrm, clear_inner=True)
    # nape knot
    k = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.035)
    for v in k["verts"]:
        v.co = Vector((v.co.x * 1.3, v.co.y, v.co.z * 0.8)) + Vector((hp.x, cy + ry * 0.92, cz - rz * 0.25))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.modifiers.new("thick", 'SOLIDIFY').thickness = 0.004
    o.data.materials.append(mat(name + " cotton", col, 0.95))
    for p in o.data.polygons: p.use_smooth = True
    rig_to(o, rig, body)
    hair.hide_render = True; hair.hide_viewport = True
    return o

def waistcoat(shirt, body, rig, name, col=(0.25, 0.065, 0.07)):
    """Waistcoat from the shirt's torso, cut with clean planes: no sleeves, V front, hem below the waist, a size too big."""
    o = shirt.copy(); o.data = shirt.data.copy(); o.name = name; link(o)
    o.modifiers.clear(); o.parent = None; o.matrix_world = shirt.matrix_world.copy()
    mw = o.matrix_world; inv = mw.inverted()
    sh_l = bone(rig, "LeftArm"); hips, neck = bone(rig, "Hips"), bone(rig, "Neck")
    bm = bmesh.new(); bm.from_mesh(o.data)
    uv = bm.loops.layers.uv.active
    # drop the trousers: their islands sit in the top-left of the texture (v > 0.38, u < 0.82)
    jeans = [f for f in bm.faces if all(l[uv].uv.y > 0.38 and l[uv].uv.x < 0.82 for l in f.loops)]
    bmesh.ops.delete(bm, geom=jeans, context='FACES')
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    def cut(co, no, faces=None):
        geom = (faces if faces is not None else bm.faces[:])
        g = list({v for f in geom for v in f.verts}) + list({e for f in geom for e in f.edges}) + list(geom)
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=inv @ Vector(co), plane_no=(inv.to_3x3() @ Vector(no)).normalized(), clear_outer=True)
    half = abs(sh_l.x - hips.x) - 0.035
    cut((hips.x + half, 0, 0), (1, 0, 0)); cut((hips.x - half, 0, 0), (-1, 0, 0))   # armholes
    cut((0, 0, hips.z - 0.13), (0, 0, -1))                                          # hem
    cut((0, 0, neck.z - 0.045), (0, 0, 1))                                          # collar off, below the ragged shirt collar
    vb = Vector((hips.x, hips.y - 0.2, neck.z - 0.30))                               # V bottom
    for sx in (1, -1):
        top = Vector((hips.x + sx * 0.085, hips.y - 0.2, neck.z))
        d = (top - vb).normalized(); nrm = d.cross(Vector((0, 1, 0))).normalized()
        if nrm.x * sx > 0: nrm = -nrm
        front = [f for f in bm.faces if (mw @ f.calc_center_median()).y < hips.y - 0.02 and (mw @ f.calc_center_median()).x * sx >= hips.x * sx - 0.001]
        cut(vb, nrm, front)
    bm.normal_update()
    c = Vector((hips.x, hips.y, 0))
    for v in bm.verts:
        p = mw @ v.co
        q = Vector((c.x + (p.x - c.x) * 1.06, c.y + (p.y - c.y) * 1.06, p.z))
        v.co = inv @ q + v.normal * 0.008
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear()
    m = mat(name + " corduroy", col, 0.85)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = 'BANDS'; wave.bands_direction = 'X'; wave.inputs["Scale"].default_value = 260
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    o.data.materials.append(m)
    for p_ in o.data.polygons: p_.material_index = 0; p_.use_smooth = True
    o.modifiers.new("thick", 'SOLIDIFY').thickness = 0.004
    rig_to(o, rig, body)
    return o

def buttons(target, rig, name, xs, zs, front_y_dir=-1, col=(0.62, 0.58, 0.50), r=0.0075):
    dg = bpy.context.evaluated_depsgraph_get(); ev = target.evaluated_get(dg); me = ev.to_mesh()
    bm = bmesh.new(); bm.from_mesh(me); bm.transform(target.matrix_world); t = BVHTree.FromBMesh(bm)
    out = bmesh.new()
    for x in xs:
        for z in zs:
            loc, nrm = surface_point(t, (x, -1.0, z), (0, 1, 0))
            if loc is None: continue
            g = bmesh.ops.create_cone(out, cap_ends=True, segments=12, radius1=r, radius2=r * 0.8, depth=0.003)
            rot = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            bmesh.ops.transform(out, matrix=Matrix.Translation(loc + nrm * 0.002) @ rot, verts=g["verts"])
    ev.to_mesh_clear(); bm.free()
    m2 = bpy.data.meshes.new(name); out.to_mesh(m2); out.free()
    o = link(bpy.data.objects.new(name, m2)); o.data.materials.append(mat(name, col, 0.4))
    return o

report = {}
for nm in ("Hope", "Dani"):
    body = bpy.data.objects[nm + " body"]; rig = bpy.data.objects[nm + " rig"]
    suit = HS.add_mhclo_asset(f"{D}/male_casualsuit03/male_casualsuit03.mhclo", body, asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
    suit.name = nm + " shirt and trousers"
    retex(suit, f"{TX}/{nm.lower()}_suit_diffuse.png")
    shoe = HS.add_mhclo_asset(f"{D}/{'shoes04' if nm == 'Hope' else 'shoes02'}/{'shoes04' if nm == 'Hope' else 'shoes02'}.mhclo", body, asset_type="Clothes", subdiv_levels=1, material_type="MAKESKIN")
    shoe.name = nm + " shoes"
    roll_sleeves(suit, body, rig, keep=0.12 if nm == "Hope" else 0.3)
    hips = bone(rig, "Hips"); spine2 = bone(rig, "Spine2"); neck = bone(rig, "Neck")
    hair = next(o for o in bpy.data.objects if o.parent in (body, rig) and o.name.endswith(("afro01", "culturalibre_hair_05")))
    if nm == "Hope":
        ap = apron(body, rig, "Hope apron", top_z=hips.z + 0.06, bottom_z=hips.z - 0.48, cloth=suit)
        hw = headwrap(body, hair, rig, "Hope headwrap")
        bt = buttons(suit, rig, "Hope jacket buttons", xs=(hips.x - 0.07, hips.x + 0.07), zs=[neck.z - 0.08 - 0.07 * i for i in range(4)])
        rig_to(bt, rig, body)
        # watch on the left wrist, earrings
        w = bone(rig, "LeftHand"); fa = bone(rig, "LeftForeArm"); ax = (w - fa).normalized()
        bmw = bmesh.new(); bmesh.ops.create_cone(bmw, cap_ends=True, segments=24, radius1=0.031, radius2=0.031, depth=0.018)
        q = ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.transform(bmw, matrix=Matrix.Translation(w - ax * 0.035) @ q, verts=bmw.verts)
        mw_ = bpy.data.meshes.new("Hope watch"); bmw.to_mesh(mw_); bmw.free()
        watch = link(bpy.data.objects.new("Hope watch", mw_)); watch.data.materials.append(mat("watch resin", (0.03, 0.03, 0.03), 0.5))
        rig_to(watch, rig, body)
        pts = [body.matrix_world @ v.co for v in body.data.vertices]
        hp = bone(rig, "Head")
        ear = []
        for sgn in (1, -1):
            cand = [p for p in pts if abs(p.z - (hp.z + 0.005)) < 0.012 and (p.x - hp.x) * sgn > 0]
            ear.append(max(cand, key=lambda p: abs(p.x - hp.x)))
        bme = bmesh.new()
        for p in ear:
            g = bmesh.ops.create_uvsphere(bme, u_segments=10, v_segments=8, radius=0.0035)
            bmesh.ops.translate(bme, vec=p + Vector((0, -0.004, -0.004)), verts=g["verts"])
        me_ = bpy.data.meshes.new("Hope earrings"); bme.to_mesh(me_); bme.free()
        er = link(bpy.data.objects.new("Hope earrings", me_)); er.data.materials.append(mat("gold", (0.85, 0.62, 0.30), 0.3, 1.0))
        rig_to(er, rig, body)
    else:
        wc = waistcoat(suit, body, rig, "Dani waistcoat")
        bt = buttons(wc, rig, "Dani waistcoat buttons", xs=(hips.x - 0.012,), zs=[spine2.z - 0.05 - 0.07 * i for i in range(5)], col=(0.55, 0.45, 0.30), r=0.006)
        rig_to(bt, rig, body)
    bpy.context.view_layer.update()
    tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and (o.parent in (body, rig) or o.name.startswith(nm)))
    report[nm] = dict(objects=sorted(o.name for o in bpy.data.objects if o.type == 'MESH' and (o.parent in (body, rig))), faces=tris)

# renders: front full, three-quarter, heads
cam = sc.camera; cd = cam.data
cd.type = 'ORTHO'; cd.ortho_scale = 2.6; cam.location = (0, -8, 0.95); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.resolution_x = 900; sc.render.resolution_y = 900; sc.cycles.samples = 40
sc.render.filepath = OUT + "/outfits_front.png"; bpy.ops.render.render(write_still=True)
cam.location = (5.6, -5.6, 0.95); cam.rotation_euler = (math.radians(90), 0, math.radians(45))
sc.render.filepath = OUT + "/outfits_three_quarter.png"; bpy.ops.render.render(write_still=True)
cd.type = 'PERSP'; cd.lens = 70; cam.rotation_euler = (math.radians(90), 0, 0); sc.render.resolution_x = 600; sc.render.resolution_y = 600
for nm in ("Hope", "Dani"):
    rig = bpy.data.objects[nm + " rig"]; hp = bone(rig, "Head")
    cam.location = (hp.x, hp.y - 1.5, hp.z - 0.05)
    sc.render.filepath = f"{OUT}/{nm.lower()}_outfit_head.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/hope_dani_outfits.blend", compress=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(("Hope apron", "Hope headwrap", "Dani waistcoat", "Hope watch")):
        print("MATDBG", o.name, [ (ms.material.name if ms.material else None) for ms in o.material_slots], set(p.material_index for p in o.data.polygons))
print("OUTFITS_DONE", json.dumps(report))
