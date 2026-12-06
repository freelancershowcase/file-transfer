"""Story book: scale to manuscript size, fix content markers, add a page-turn rig (right-to-left book, page turns left to right)."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
SRC, OUT = a[0], a[1]
S = float(a[2]) if len(a) > 2 else 0.62
bpy.ops.wm.open_mainfile(filepath=SRC)
sc = bpy.context.scene; O = bpy.data.objects

book_c = bpy.data.collections['15 Open Story Book']; stand_c = bpy.data.collections['14 Walnut Folding Book Stand']
pivot = O['14 Walnut Folding Book Stand · origin'].matrix_world.translation.copy()
# ---------------------------------------------------------------- 1. manuscript size: scale book and stand together about the stand's foot
Msc = Matrix.Translation(pivot) @ Matrix.Scale(S, 4) @ Matrix.Translation(-pivot)
roots = [o for o in list(book_c.objects) + list(stand_c.objects) if o.parent is None or (o.parent.name not in book_c.objects and o.parent.name not in stand_c.objects)]
for o in roots: o.matrix_world = Msc @ o.matrix_world
bpy.context.view_layer.update()

# ---------------------------------------------------------------- 2. page plane, and markers that sit on it
def plane_of(o):
    P = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = P.mean(0)
    u, s, vt = np.linalg.svd(P - c); n = Vector(vt[2]).normalized()
    if n.z < 0: n = -n
    return Vector(c), n, P
Lp = O['Left page · equal ivory leaf']; Rp = O['Right page · equal ivory leaf']
cL, nL, PL = plane_of(Lp); cR, nR, PR = plane_of(Rp)
up = Vector((0, 1, 0)); up = (up - nL * up.dot(nL)).normalized()   # up-slope direction on the page
for nm, c, n in (('Left_Rect', cL, nL), ('Right_Rect', cR, nR)):
    e = O.get(nm)
    if e:
        x = Vector((1, 0, 0)); y = n.cross(x).normalized() * -1; x = y.cross(n).normalized()
        R = Matrix((x, y, n)).transposed().to_4x4(); R.translation = c + n * 0.003
        e.parent = None; e.matrix_world = R

# ---------------------------------------------------------------- 3. turning page with a bone chain
spine_x = (PL[:, 0].max() + PR[:, 0].min()) / 2
xs = PL[:, 0]; w = spine_x - xs.min()                 # left page: from its outer edge to the spine
proj = (PL - np.array(cL)) @ np.array(up); h0, h1 = proj.min(), proj.max()
NX, NY = 16, 10
spine_c = Vector((spine_x, cL.y, cL.z)) + nL * 0.004
spine_c = spine_c - Vector((1, 0, 0)) * 0 + (Vector((spine_x, 0, 0)) - Vector((cL.x, 0, 0))) * 0
xdir = Vector((-1, 0, 0)); xdir = (xdir - nL * xdir.dot(nL)).normalized()
origin = Vector(cL) + xdir * (Vector(cL) - Vector((spine_x, cL.y, cL.z))).dot(-xdir) * -1
origin = Vector((spine_x, 0, 0)) + Vector((0, cL.y, cL.z)) + nL * 0.008
origin = origin - up * 0                              # spine line through the page centre height
V, F, UV = [], [], []
for j in range(NY + 1):
    for i in range(NX + 1):
        u_ = i / NX; v_ = j / NY
        p = origin + xdir * (u_ * w) + up * (h0 + (h1 - h0) * v_)
        V.append(tuple(p)); UV.append((1 - u_, v_))
for j in range(NY):
    for i in range(NX):
        k = j * (NX + 1) + i; F.append((k, k + 1, k + NX + 2, k + NX + 1))
me = bpy.data.meshes.new('Turning page'); me.from_pydata(V, [], F); me.update()
uvl = me.uv_layers.new(name='UVMap')
for poly in me.polygons:
    for li in poly.loop_indices: uvl.data[li].uv = UV[me.loops[li].vertex_index]
page = O.new('Turning page', me); book_c.objects.link(page)
page.data.materials.append(bpy.data.materials['paper'])
sd = page.modifiers.new('Leaf', 'SOLIDIFY'); sd.thickness = 0.0015
# armature: 4 bones from the spine to the outer edge, lying in the page
ad = bpy.data.armatures.new('Page turn rig'); rig = O.new('Page turn rig', ad); book_c.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
NB = 4; prev = None; mid = origin + up * ((h0 + h1) / 2)
for b in range(NB):
    eb = ad.edit_bones.new(f'Page.{b + 1:02d}')
    eb.head = mid + xdir * (w * b / NB); eb.tail = mid + xdir * (w * (b + 1) / NB)
    eb.align_roll(nL)
    if prev: eb.parent = prev; eb.use_connect = True
    prev = eb
bpy.ops.object.mode_set(mode='OBJECT')
for b in range(NB): page.vertex_groups.new(name=f'Page.{b + 1:02d}')
for vi, v in enumerate(me.vertices):
    t = (Vector(v.co) - origin).dot(xdir) / w * NB
    for b in range(NB):
        wt = max(0.0, 1 - abs(t - (b + 0.5)))
        if b == 0 and t < 0.5: wt = 1.0
        if b == NB - 1 and t > NB - 0.5: wt = 1.0
        if wt > 0: page.vertex_groups[b].add([vi], wt, 'REPLACE')
md = page.modifiers.new('Armature', 'ARMATURE'); md.object = rig; page.modifiers.move(1, 0)
page.parent = rig; page.matrix_parent_inverse = rig.matrix_world.inverted()
# action: the page lifts at its outer edge, curls, and lays over onto the right page (1 s at 24 fps)
act = bpy.data.actions.new('PageTurn_LeftToRight'); rig.animation_data_create(); rig.animation_data.action = act
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE')
# bone Y runs across the page, Z is the page normal (roll), so X is the spine axis
keys = {0: [0, 0, 0, 0], 4: [12, 18, 14, 8], 10: [70, 20, 18, 10], 14: [110, 8, 0, -10], 20: [168, -6, -8, -6], 24: [180, 0, 0, 0]}
for f, angs in keys.items():
    for b, ang in enumerate(angs):
        pb = rig.pose.bones[f'Page.{b + 1:02d}']; pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (math.radians(ang), 0, 0)   # local X lies in the page along the spine: lifts the leaf
        pb.keyframe_insert('rotation_euler', frame=f)
bpy.ops.object.mode_set(mode='OBJECT')
for fc in act.fcurves:
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
rig.animation_data.action = None          # stays flat in the shots; the game plays the action
for pb in rig.pose.bones: pb.rotation_euler = (0, 0, 0)   # rest: the leaf lies on the left page
nla = rig.animation_data.nla_tracks.new(); nla.name = 'PageTurn_LeftToRight'; st = nla.strips.new('PageTurn_LeftToRight', 1, act); nla.mute = True
# grab point for Shahrazad's hand (IK target in Godot): the top outer corner of the leaf, following the tip bone
g = O.new('Page grab · hand target', None); g.empty_display_type = 'SPHERE'; g.empty_display_size = 0.02; book_c.objects.link(g)
g.parent = rig; g.parent_type = 'BONE'; g.parent_bone = f'Page.{NB:02d}'
g.matrix_world = Matrix.Translation(origin + xdir * w * 0.97 + up * (h1 - 0.02) + nL * 0.006)
print('book scaled', S, 'page width', round(w, 3), 'height', round(h1 - h0, 3), 'slope deg', round(math.degrees(math.acos(nL.z)), 1))

# ---------------------------------------------------------------- 4. shots: keep the book the same size in frame
c2 = O['02 Book · gameplay view']; c2.data.lens = c2.data.lens / S * 0.92
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('ok')
