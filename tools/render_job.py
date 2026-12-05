"""Turnaround renders on Colab's GPU. Run by render() in colab_transfer.py:

    blender -b scene.blend -P render_job.py -- <out_dir> [views]

views: comma list of body_front, body_profile, body_back, body_threeq,
head_front, head_left34, head_leftprofile, head_right34, head_rightprofile, head_back
(default: all ten). Writes PNGs on a warm grey studio background like the character sheets.
"""
import bpy, sys, os, math
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:]
OUT = args[0]
ALL = ['body_front', 'body_profile', 'body_back', 'body_threeq', 'head_front', 'head_left34',
       'head_leftprofile', 'head_right34', 'head_rightprofile', 'head_back']
VIEWS = args[1].split(',') if len(args) > 1 and args[1] else ALL
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

# GPU if there is one
sc.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for kind in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = kind; prefs.get_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; print('GPU:', kind, flush=True); break
    except Exception:
        pass
sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'

for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
    bpy.data.objects.remove(o)
w = bpy.data.worlds.new('Sheet grey'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.48, 0.43, 0.42, 1); bg.inputs[1].default_value = 0.9

def light(name, energy, loc, size, color, target):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = color
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 85
# frame each character by its own height and head position
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
HEADZ = 1.54; TOP = 1.68
if arms:
    a_ = arms[0]; b_ = a_.data.bones.get('Head') or a_.data.bones.get('head')
    if b_: HEADZ = (a_.matrix_world @ b_.head_local).z
    t_ = a_.data.bones.get('HeadTop_End')
    TOP = (a_.matrix_world @ t_.head_local).z if t_ else HEADZ + 0.15
K = TOP / 1.68
ANG = {'front': 0, 'profile': 90, 'back': 180, 'threeq': 35, 'left34': 35, 'leftprofile': 90,
       'right34': -35, 'rightprofile': -90}
lights = []
for v in VIEWS:
    mode, name = v.split('_', 1)
    for l in lights: bpy.data.objects.remove(l)
    if mode == 'body':
        target = Vector((0, 0, 0.86 * K)); dist = 5.4 * K; sc.render.resolution_x, sc.render.resolution_y = 800, 2000
        lights = [light('Key', 260, (-1.8, -2.6, 2.6), 2.5, (1, .95, .9), (0, 0, 1.1)),
                  light('Fill', 90, (2.4, -2.0, 1.4), 3, (.9, .92, 1), (0, 0, 1.1)),
                  light('Rim', 160, (.5, 2.8, 2.4), 2, (1, .95, .9), (0, 0, 1.1))]
    else:
        target = Vector((0, 0, HEADZ - 0.02)); dist = 1.9; sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
        lights = [light('Key', 70, (-1.8, -2.6, 2.6), 2.5, (1, .95, .9), (0, 0, 1.55)),
                  light('Fill', 30, (2.4, -2.0, 1.4), 3, (.9, .92, 1), (0, 0, 1.55)),
                  light('Rim', 50, (.5, 2.8, 2.4), 2, (1, .95, .9), (0, 0, 1.55))]
    a = math.radians(ANG[name])
    cam.location = target + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, v + '.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', v, flush=True)
