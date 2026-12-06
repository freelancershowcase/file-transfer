"""Blocking pass: put the three characters into the storytelling chamber, posed in their places."""
import bpy, sys, math, numpy as np
from mathutils import Vector, Matrix, Quaternion

a = sys.argv[sys.argv.index('--') + 1:]
ROOM, OUT = a[0], a[1]
CH = {
    'Shahrazad': dict(blend='/home/claude/work/Shahrazad_v07.blend', anim='/home/claude/ara/anim/shz_body/Shahrazad_body.glb', mode='kneel', at=(-0.42, -1.38), face=150, seat=None),
    'Dunyazad': dict(blend='/home/claude/work/Dunyazad_v04.blend', anim='/home/claude/ara/anim/dun_body/Dunyazad_body.glb', mode='kneel', at=(-0.52, 0.86), face=18, seat=None),
    'Shahryar': dict(blend='/home/claude/work/Shahryar_v03.blend', anim='/home/claude/ara/anim/shy_face/Shahryar_body.glb', mode='sit', at=(2.35, 2.42), face=-37, seat=0.68),
}
bpy.ops.wm.open_mainfile(filepath=ROOM)
sc = bpy.context.scene; O = bpy.data.objects
root = bpy.data.collections.new('30 Characters (blocking)'); sc.collection.children.link(root)

# floor cushions under the storyteller
cush = [o for o in bpy.data.collections['12 Shahrazad Floor Cushions'].objects if o.parent is None or o.parent.name.endswith('origin')]
org = O['12 Shahrazad Floor Cushions · origin']
d = Vector((-0.42, -1.38, 0)) - Vector((-0.64, -1.87, 0)); org.location += d


def world_rot(pb, axis, deg, rig):
    """Rotate a pose bone about a world axis through its head."""
    bpy.context.view_layer.update()
    M = rig.matrix_world.inverted() @ Matrix.Rotation(math.radians(deg), 4, rig.matrix_world.to_3x3() @ Vector(axis)) @ rig.matrix_world
    R = M.to_3x3().to_4x4(); h = pb.matrix.translation.copy()
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def side_axis(rig, deg_face):
    # the character's own left-right axis after the turn (rest pose faces -Y, so its side axis is X)
    return (1, 0, 0)


for name, c in CH.items():
    sub = bpy.data.collections.new(f'{name}'); root.children.link(sub)
    with bpy.data.libraries.load(c['blend'], link=False) as (src, dst):
        dst.objects = [n for n in src.objects]
    objs = [o for o in dst.objects if o is not None]
    keep = []
    for o in objs:
        if o.type in ('CAMERA', 'LIGHT') or o.name.startswith(('Body collision proxy', 'Head collision hull', 'Icosphere')):
            bpy.data.objects.remove(o); continue
        sub.objects.link(o); keep.append(o)
    rig = [o for o in keep if o.type == 'ARMATURE' and o.name.startswith(name)][0]
    # pose: the generator's seated clip, held at one frame and kept as a static pose
    before = set(bpy.data.actions); before_o = set(O)
    bpy.ops.import_scene.gltf(filepath=c['anim'])
    new_o = [o for o in O if o not in before_o]
    act = [x for x in bpy.data.actions if x not in before][0]
    for o in new_o: bpy.data.objects.remove(o)
    rig.animation_data_create(); rig.animation_data.action = act
    try:
        if act.slots: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    f0, f1 = act.frame_range; sc.frame_set(int(f0 + (f1 - f0) * 0.35)); bpy.context.view_layer.update()
    basis = {pb.name: pb.matrix_basis.copy() for pb in rig.pose.bones}
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.matrix_basis = basis[pb.name]
    bpy.context.view_layer.update()
    P = rig.pose.bones
    if c['mode'] == 'kneel':
        # sitting back on the heels: thighs slope down to the knees, shins and feet flat behind
        for s in ('Left', 'Right'):
            world_rot(P[s + 'UpLeg'], (1, 0, 0), 28, rig)
            world_rot(P[s + 'Leg'], (1, 0, 0), 62, rig)
            world_rot(P[s + 'Foot'], (1, 0, 0), 85, rig)
        world_rot(P['Spine'], (1, 0, 0), -6, rig)
    # placement empty carries the rig and every loose mesh together
    pe = O.new(f'{name} · placement', None); sub.objects.link(pe); pe.empty_display_size = 0.3
    for o in keep:
        if o.parent is None: o.parent = pe
    bpy.context.view_layer.update()
    body = O[f'{name} | body']
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh()
    V = np.array([body.matrix_world @ v.co for v in me.vertices]); ev.to_mesh_clear()
    hips = rig.matrix_world @ P['Hips'].head
    if c['seat'] is None:
        lift = 0.20 - V[:, 2].min()
        if name == 'Dunyazad': lift = 0.16 - V[:, 2].min()
    else:
        near = V[(np.abs(V[:, 0] - hips.x) < 0.14) & (np.abs(V[:, 1] - hips.y) < 0.18)]
        lift = c['seat'] - near[:, 2].min()
    # turn about the hips, then move the hips onto the spot
    pe.matrix_world = Matrix.Translation((c['at'][0], c['at'][1], lift)) @ Matrix.Rotation(math.radians(c['face']), 4, 'Z') @ Matrix.Translation((-hips.x, -hips.y, 0))
    print(name, 'placed, lift', round(lift, 3))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print('ok')
