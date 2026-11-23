"""Naturalize the Buddies filming sets. Usage: python naturalize.py <set.blend> <out.blend>"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector
SRC,OUT=sys.argv[1],sys.argv[2]; LAB='/home/claude/sets/labels'
bpy.ops.wm.open_mainfile(filepath=SRC); S=bpy.context.scene; NAME=os.path.basename(SRC)
BAGS={'front_sour','back_sour','base_sour','front_berry','back_berry','base_berry'}
def is_bag(o): return o.name.split('.')[0] in BAGS

# ---------- 1. colour pipeline and sampling ----------
S.view_settings.view_transform='Standard'; S.view_settings.look='None'
S.cycles.samples=128; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=0.02
S.render.film_transparent=False

# ---------- 2. soften every hard 8-vertex box ----------
SOFT=('sofa','cushion','pillow','arm','plinth','throw')
for o in S.objects:
    if o.type!='MESH' or is_bag(o) or len(o.data.vertices)!=8: continue
    if any(m.type=='BEVEL' for m in o.modifiers): continue
    dmin=min(d for d in o.dimensions if d>1e-4) if any(d>1e-4 for d in o.dimensions) else 0
    if dmin==0: continue
    soft=any(k in o.name.lower() for k in SOFT)
    b=o.modifiers.new('Natural bevel','BEVEL')
    b.width=min(0.35*dmin, 0.06) if soft else min(0.18*dmin, 0.006); b.segments=5 if soft else 3
    b.limit_method='NONE'; b.harden_normals=not soft
    if soft:
        sub=o.modifiers.new('Soft','SUBSURF'); sub.levels=sub.render_levels=2
        tex=bpy.data.textures.new(o.name+'_lump','CLOUDS'); tex.noise_scale=0.25
        dm=o.modifiers.new('Lumps','DISPLACE'); dm.texture=tex; dm.strength=0.008
    for p in o.data.polygons: p.use_smooth=True

def fabric_bump(mat, scale=180, strength=0.25):
    if not mat or not mat.use_nodes: return
    N=mat.node_tree.nodes; L=mat.node_tree.links; bs=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None)
    if not bs or bs.inputs['Normal'].is_linked: return
    t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=10
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=0.0005
    L.new(t.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value=max(bs.inputs['Roughness'].default_value,0.7)

def set_light(name, **kw):
    for o in S.objects:
        if o.type=='LIGHT' and o.name.split('.')[0]==name:
            for k,v in kw.items(): setattr(o.data,k,v)

def world(col,strength):
    w=S.world; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(*col,1); bg.inputs[1].default_value=strength

def focus_cam(cam, target, fstop):
    c=S.objects.get(cam); t=S.objects.get(target) if isinstance(target,str) else None
    if not c: return
    c.data.dof.use_dof=True; c.data.dof.aperture_fstop=fstop
    if t: c.data.dof.focus_object=t
    elif target is not None: c.data.dof.focus_distance=target


HDR='/home/claude/sets/assets/blue_photo_studio_2k.hdr'
def hdri(strength, bg_col, bg_strength, rot=0.0):
    """HDRI lights and reflects; the camera still sees the set's own background colour."""
    w=S.world; nt=w.node_tree; N=nt.nodes; L=nt.links
    for n in list(N):
        if n.type!='OUTPUT_WORLD': N.remove(n)
    out=next(n for n in N if n.type=='OUTPUT_WORLD')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot
    env=N.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(HDR); env.image.pack()
    b1=N.new('ShaderNodeBackground'); b1.inputs[1].default_value=strength
    b2=N.new('ShaderNodeBackground'); b2.inputs[0].default_value=(*bg_col,1); b2.inputs[1].default_value=bg_strength
    lp=N.new('ShaderNodeLightPath'); mix=N.new('ShaderNodeMixShader')
    L.new(tc.outputs['Generated'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],env.inputs['Vector']); L.new(env.outputs['Color'],b1.inputs['Color'])
    L.new(lp.outputs['Is Camera Ray'],mix.inputs['Fac']); L.new(b1.outputs[0],mix.inputs[1]); L.new(b2.outputs[0],mix.inputs[2]); L.new(mix.outputs[0],out.inputs['Surface'])

# ---------- 3. per-set fixes ----------
if NAME.startswith('01'):
    # real crinkled pillow chip bags instead of satin blobs
    def pillow(seed):
        r=random.Random(seed); W,H,D=0.128,0.21,0.040; NU,NV=36,56; verts=[];faces=[];uvs=[]
        ph=[r.uniform(0,6.28) for _ in range(6)]
        for side in (-1,1):
            base=len(verts)
            for j in range(NV+1):
                v=j/NV
                for i in range(NU+1):
                    u=i/NU; x=(u-0.5)*W
                    edge=min(v,1-v); seal=0.065
                    puff=0 if edge<seal else D*(math.sin(math.pi*(v-seal)/(1-2*seal))**0.6)*(math.sin(math.pi*u)**0.5)
                    wr=0.0016*math.sin(x*180+ph[0]+v*9)*math.sin(v*60+ph[1]) + 0.0011*math.sin(x*420+ph[2])*math.cos(v*140+ph[3])
                    pleat=0.0012*math.sin(x/0.004+ph[4])*max(0,1-edge/0.12) if edge>=seal*0.5 else 0.0004*math.sin(x/0.003)
                    y=side*(puff+wr*(puff/D if D else 0)+pleat+0.0004)
                    xs=x*(1-0.06*(puff/D))   # sides pull in when the bag inflates
                    verts.append((xs,y,v*H)); uvs.append((u if side<0 else 1-u, v))
            for j in range(NV):
                for i in range(NU):
                    a=base+j*(NU+1)+i; f=(a,a+1,a+NU+2,a+NU+1); faces.append(f if side<0 else f[::-1])
        me=bpy.data.meshes.new(f'Crinkled crisp pouch {seed}'); me.from_pydata(verts,[],faces); me.update()
        uvl=me.uv_layers.new()
        for p in me.polygons:
            p.use_smooth=True
            for li in p.loop_indices: uvl.data[li].uv=uvs[me.loops[li].vertex_index]
        return me
    meshes=[pillow(k) for k in range(4)]
    for me in meshes: me.materials.append(None)
    mats={}
    def shelf_mat(i):
        if i in mats: return mats[i]
        m=bpy.data.materials.new(f'Muted shelf foil {i}'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; bs=N['Principled BSDF']
        im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(f'{LAB}/shelf-{i}.png'); im.image.pack()
        L.new(im.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Metallic'].default_value=0.55; bs.inputs['Roughness'].default_value=0.32
        bs.inputs['Coat Weight'].default_value=0.3; bs.inputs['Coat Roughness'].default_value=0.12
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=90; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.12
        L.new(n.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],bs.inputs['Normal'])
        mats[i]=m; return m
    r=random.Random(7)
    for o in S.objects:
        if o.name.startswith('Blank crisp pouch'):
            h=o.dimensions.z; o.data=meshes[r.randrange(4)]
            o.material_slots[0].link='OBJECT'; o.material_slots[0].material=shelf_mat(r.randrange(6))
            o.scale=(1,1,1); o.dimensions=(0.128*r.uniform(0.96,1.04),0.08,h)
            o.rotation_euler.z+=math.radians(r.uniform(-5,5)); o.rotation_euler.x+=math.radians(r.uniform(-3,6))
            o.location.z-=0.004
    for m in bpy.data.materials:
        if m.name.startswith('Perforated'): fabric_bump(m,400,0.15)
    world((0.05,0.05,0.07),0.25)
    set_light('Overhead fluorescent', energy=46)
    set_light('Fridge spill', energy=14)
    set_light('Label bounce', energy=7)
    S.view_settings.exposure=-0.35
    focus_cam('CAM_hand_reach','Aisle camera focus | product centre',2.8)
    focus_cam('CAM_hook_push','Aisle camera focus | product centre',4.0)

elif NAME.startswith('02'):
    # one hard overhead special = real interrogation shadows; green cast stays
    for o in list(S.objects):
        if o.type=='LIGHT' and o.name.startswith('Overhead interrogation'):
            o.data.size=0.08; o.data.energy=11
    set_light('Green bounce', energy=5)
    for m in bpy.data.materials:
        if m.name.startswith('Painted plaster'): fabric_bump(m,60,0.12); 
        if m.name.startswith('Painted plaster') and m.use_nodes:
            bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value=(0.36,0.37,0.35,1)
        if m.name.startswith('Grey vinyl'): fabric_bump(m,250,0.1)
    hdri(0.3,(0.04,0.045,0.04),0.25)
    S.view_settings.exposure=-1.6
    for m in bpy.data.materials:
        if m.name.startswith('Grey vinyl') and m.use_nodes:
            next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(0.22,0.22,0.21,1)
    focus_cam('CAM_lineup_wide',1.0,8.0); focus_cam('CAM_turntable','BAG_SLOT_turntable',8.0)

elif NAME.startswith('03'):
    # night: TV does the work, the lamp is a small warm pool; real fabric
    set_light('Television reflected light', energy=26, color=(0.55,0.62,1.0))
    set_light('Warm lamp pool', energy=14)
    for m in bpy.data.materials:
        if m.name.startswith(('Sofa woven velvet','Linen pillow','Wool throw')): fabric_bump(m,260,0.35)
        if m.name.startswith('Linen lampshade') and m.use_nodes:
            bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
            bs.inputs['Emission Color'].default_value=(1,0.62,0.32,1); bs.inputs['Emission Strength'].default_value=2.5
    world((0.02,0.022,0.04),0.3)
    S.view_settings.exposure=-0.15
    # real freeze-dried florets: tight bead clusters on a pale branching stem
    def floret(seed, frost=True):
        r=random.Random(seed); bm=bmesh.new()
        domes=[(0,0,0.024,0.012)]+[(0.0095*math.cos(a),0.0095*math.sin(a),0.020+r.uniform(-0.002,0.002),0.008+r.uniform(-0.001,0.001)) for a in [k*2*math.pi/5+r.random()*0.4 for k in range(5)]]
        bud_pts=[]
        for cx,cy,cz,rad in domes:
            n=int(rad*rad*1.6e6)
            for _ in range(n):
                th=r.uniform(0,2*math.pi); ph=math.acos(r.uniform(0.15,1))
                bud_pts.append((cx+rad*math.sin(ph)*math.cos(th), cy+rad*math.sin(ph)*math.sin(th), cz+rad*math.cos(ph)*0.85, r.uniform(0.0009,0.0014)))
        for x,y,z,br in bud_pts:
            bmesh.ops.create_icosphere(bm, subdivisions=1, radius=br, matrix=__import__('mathutils').Matrix.Translation((x,y,z)))
        for cx,cy,cz,rad in domes:   # inner fill so gaps read as shadow, not holes
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad*0.92, matrix=__import__('mathutils').Matrix.Translation((cx,cy,cz-0.001)))
        bud_faces=len(bm.faces)
        # stem and branches
        def cyl(p0,p1,r0,r1):
            p0=Vector(p0); p1=Vector(p1); d=p1-p0; res=bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=r0,radius2=r1,depth=d.length)
            q=d.to_track_quat('Z','Y'); M=__import__('mathutils').Matrix.Translation((p0+p1)/2)@q.to_matrix().to_4x4()
            bmesh.ops.transform(bm,matrix=M,verts=res['verts'])
        cyl((0,0,0),(0,0,0.016),0.0042,0.0036)
        for cx,cy,cz,rad in domes[1:]: cyl((0,0,0.012),(cx*0.8,cy*0.8,cz-rad*0.6),0.0018,0.0014)
        me=bpy.data.meshes.new(f'Freeze-dried floret {seed}'); bm.to_mesh(me); bm.free()
        for i,p in enumerate(me.polygons): p.material_index=0 if i<bud_faces else 1; p.use_smooth=True
        return me
    def bud_mat():
        m=bpy.data.materials.new('Freeze-dried bud'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; bs=N['Principled BSDF']
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=400; ramp=N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color=(0.015,0.09,0.01,1); ramp.color_ramp.elements[1].color=(0.07,0.26,0.03,1)
        L.new(n.outputs['Fac'],ramp.inputs['Fac']); L.new(ramp.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=0.75; bs.inputs['Subsurface Weight'].default_value=0.15; bs.inputs['Subsurface Radius'].default_value=(0.002,0.004,0.001)
        return m
    def stem_mat():
        m=bpy.data.materials.new('Freeze-dried stem'); m.use_nodes=True; bs=m.node_tree.nodes['Principled BSDF']
        bs.inputs['Base Color'].default_value=(0.36,0.50,0.17,1); bs.inputs['Roughness'].default_value=0.85; return m
    bm_=bud_mat(); sm_=stem_mat()
    fl_meshes=[floret(k) for k in range(4)]
    for me in fl_meshes: me.materials.append(bm_); me.materials.append(sm_)
    # sour frost: tiny white crystals scattered over the crowns
    crystal=bpy.data.meshes.new('Sour crystal'); bmc=bmesh.new(); bmesh.ops.create_cube(bmc,size=0.0007); bmc.to_mesh(crystal); bmc.free()
    cm=bpy.data.materials.new('Sour frost'); cm.use_nodes=True; p=cm.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(0.93,0.95,0.9,1); p.inputs['Roughness'].default_value=0.3; p.inputs['Transmission Weight'].default_value=0.3; crystal.materials.append(cm)
    r=random.Random(3)
    for o in [o for o in S.objects if o.name.startswith('Floret 01')]:
        dims=o.dimensions.copy(); o.modifiers.clear(); o.data=fl_meshes[r.randrange(4)]
        o.scale=(1,1,1); s=max(dims)/0.036; o.scale=(s,s,s)
        ps=o.modifiers.new('Sour frost','PARTICLE_SYSTEM'); st=ps.particle_system.settings
        st.type='HAIR'; st.count=70; st.use_advanced_hair=True; st.render_type='OBJECT'
        if 'Sour crystal obj' not in bpy.data.objects:
            co=bpy.data.objects.new('Sour crystal obj',crystal); bpy.data.collections['PROPS'].objects.link(co); co.hide_render=True; co.hide_viewport=True; co.location=(0,0,-5)
        st.instance_object=bpy.data.objects['Sour crystal obj']; st.particle_size=0.55; st.size_random=0.7
        st.use_rotations=True; st.rotation_mode='GLOB_X'; st.phase_factor_random=2.0; st.rotation_factor_random=1.0
        st.use_modifier_stack=True; ps.particle_system.seed=r.randrange(999)
        vg=o.vertex_groups.new(name='crown')
        crown=[v.index for v in o.data.vertices if v.co.z>0.019]; vg.add(crown,1.0,'REPLACE'); ps.particle_system.vertex_group_density='crown'
    focus_cam('CAM_crunch_macro',None,5.6)

elif NAME.startswith('04'):
    set_light('Frost background wash', energy=5)
    S.view_settings.exposure=-1.75
    hdri(0.6,(0.03,0.025,0.045),0.2,rot=0.6)
    # real studio light stands (CC-BY 4.0, "Simple Studio Light" by AleixoAlonso) for a behind-the-scenes shot
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath='/home/claude/sets/assets/studio_light/scene.gltf')
    new=[o for o in bpy.data.objects if o not in before]
    root=[o for o in new if o.parent is None][0]
    coll=bpy.data.collections.get('BTS') or bpy.data.collections.new('BTS')
    if coll.name not in S.collection.children: S.collection.children.link(coll)
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
    bpy.context.view_layer.update()
    import mathutils
    pts=[v for o in new if o.type=='MESH' for v in [o.matrix_world@mathutils.Vector(c) for c in o.bound_box]]
    h=max(p.z for p in pts)-min(p.z for p in pts); k=1.75/h if h>0 else 1
    root.scale=(root.scale[0]*k,)*3
    stand2=root.copy(); coll.objects.link(stand2)
    for ch in [o for o in new if o.parent==root]:
        pass
    def dup_tree(src, parent):
        d=src.copy(); coll.objects.link(d); d.parent=parent
        for ch in src.children: dup_tree(ch, d)
        return d
    bpy.data.objects.remove(stand2)
    stand2=dup_tree(root, None)
    t=S.objects.get('BAG_SLOT_studio'); tp=t.location if t else mathutils.Vector((0,0,0))
    for st,(dx,dy) in ((root,(-0.75,-0.55)),(stand2,(0.8,-0.35))):
        st.location=(tp.x+dx, tp.y+dy, 0)
        d=mathutils.Vector((tp.x,tp.y))-mathutils.Vector((st.location.x,st.location.y))
        st.rotation_mode="XYZ"; st.rotation_euler=(st.rotation_euler.x, st.rotation_euler.y, math.atan2(d.y,d.x)+math.pi/2)
    cam=bpy.data.cameras.new('CAM_bts_wide'); co=bpy.data.objects.new('CAM_bts_wide',cam); bpy.data.collections['CAMERAS'].objects.link(co)
    cam.lens=24; co.location=(tp.x+0.2, tp.y-2.6, 1.05)
    co.rotation_euler=(mathutils.Vector((tp.x,tp.y,0.45))-co.location).to_track_quat('-Z','Y').to_euler()
    cam.dof.use_dof=True; cam.dof.focus_distance=2.6; cam.dof.aperture_fstop=5.6

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SAVED',OUT)
