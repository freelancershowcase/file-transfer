import bpy, sys, math, mathutils, os
args = sys.argv[sys.argv.index('--')+1:]
blend, outdir, engine, mode = args[0], args[1], args[2], args[3]   # mode: body | head
samples = int(args[4]) if len(args)>4 else 16
views = args[5].split(',') if len(args)>5 else ['front','profile','back','threeq']
bpy.ops.wm.open_mainfile(filepath=blend)
if os.environ.get('SCARF_OFF'):
    c=bpy.data.collections.get('05_Removable_Scarf')
    if c: c.hide_render=True
    r=bpy.data.objects['Shahrazad_Rig']; r['Scarf_Fit']=0.0; r.update_tag(); bpy.context.view_layer.update()
sc = bpy.context.scene
sc.render.engine = {'eevee':'BLENDER_EEVEE_NEXT','cycles':'CYCLES','wb':'BLENDER_WORKBENCH'}[engine]
if engine=='cycles':
    sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device='CPU'
    try: sc.cycles.denoiser='OPENIMAGEDENOISE'
    except: pass
if engine=='wb':
    sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
sc.render.film_transparent=False
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
w = sc.world or bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value=(0.48,0.43,0.42,1); bg.inputs[1].default_value=0.9
# lights
for o in [o for o in bpy.data.objects if o.type in ('LIGHT','CAMERA')]: bpy.data.objects.remove(o)
def light(name, typ, energy, loc, size=2, color=(1,0.95,0.9)):
    l = bpy.data.lights.new(name, typ); l.energy=energy; l.color=color
    if typ=='AREA': l.size=size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location=loc
    d = mathutils.Vector((0,0,1.1 if mode=='body' else 1.55)) - mathutils.Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z','Y').to_euler(); return o
light('Key','AREA',260 if mode=='body' else 70,(-1.8,-2.6,2.6),2.5)
light('Fill','AREA',90 if mode=='body' else 30,(2.4,-2.0,1.4),3,(0.9,0.92,1))
light('Rim','AREA',160 if mode=='body' else 50,(0.5,2.8,2.4),2)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam
if mode=='body':
    cam.data.lens=85; target=mathutils.Vector((0,0,0.87)); dist=5.4; sc.render.resolution_x=400; sc.render.resolution_y=1000
elif mode=='feet':
    cam.data.lens=85; target=mathutils.Vector((0,-0.05,0.08)); dist=1.3; sc.render.resolution_x=600; sc.render.resolution_y=360
elif mode=='chest':
    cam.data.lens=85; target=mathutils.Vector((0,0,1.32)); dist=1.6; sc.render.resolution_x=600; sc.render.resolution_y=600
else:
    cam.data.lens=85; target=mathutils.Vector((0,0,1.45)); dist=2.1; sc.render.resolution_x=600; sc.render.resolution_y=600
sc.render.resolution_percentage=100
# front of character is -Y; angle = rotation of camera around Z from front
ang = {'front':0,'profile':90,'back':180,'threeq':35,'left34':-35,'right34':-35,'rightprof':-90}
os.makedirs(outdir, exist_ok=True)
for v in views:
    a = math.radians(ang[v])
    cam.location = target + mathutils.Vector((math.sin(a)*dist, -math.cos(a)*dist, 0))
    d = target - cam.location; cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath = os.path.join(outdir, f'{mode}_{v}.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', v)
