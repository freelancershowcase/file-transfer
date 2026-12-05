"""Fixes for Shahrazad v02. Each fix_XX works on whatever objects of that part exist in the open file."""
import bpy, bmesh, math, numpy as np, mathutils

def O(n): return bpy.data.objects.get(n)
def lin(c): return tuple(((x/255+0.055)/1.055)**2.4 if x/255>0.04045 else x/255/12.92 for x in c)

def get_co(o):
    return np.array([v.co for v in o.data.vertices])
def set_co(o, co):
    me=o.data
    if me.shape_keys:
        # move every key block by the same delta as the basis
        old=get_co(o); d=co-old
        for kb in me.shape_keys.key_blocks:
            arr=np.array([p.co for p in kb.data])+d
            for p,c in zip(kb.data,arr): p.co=c
    for v,c in zip(me.vertices,co): v.co=c
    me.update()

def merge_dup_materials():
    for m in list(bpy.data.materials):
        if len(m.name)>4 and m.name[-4]=='.' and m.name[-3:].isdigit():
            base=bpy.data.materials.get(m.name[:-4])
            if base: m.user_remap(base); bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.users==0: bpy.data.images.remove(im)

def tint_material(name, mult=(1,1,1), sheen=None, sheen_tint=None, rough=None, base=None):
    m=bpy.data.materials.get(name)
    if not m: return
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if base is not None:
        for l in list(nt.links):
            if l.to_node==b and l.to_socket.name=='Base Color': nt.links.remove(l)
        b.inputs['Base Color'].default_value=(*base,1)
    elif mult!=(1,1,1):
        link=[l for l in nt.links if l.to_node==b and l.to_socket.name=='Base Color']
        if link:
            src=link[0].from_socket
            mix=nt.nodes.get('FixTint') or nt.nodes.new('ShaderNodeMix'); mix.name='FixTint'; mix.label='Reference tint'
            mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1.0
            mix.inputs[7].default_value=(*mult,1); mix.location=(b.location.x-250,b.location.y+200)
            nt.links.new(src, mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    if sheen is not None: b.inputs['Sheen Weight'].default_value=sheen
    if sheen_tint is not None: b.inputs['Sheen Tint'].default_value=(*sheen_tint,1)
    if rough is not None: b.inputs['Roughness'].default_value=rough

def transfer_weights(src, dst):
    """Copy armature vertex groups from src to dst by nearest surface."""
    for g in src.vertex_groups:
        if g.name not in dst.vertex_groups: dst.vertex_groups.new(name=g.name)
    m=dst.modifiers.new('WT','DATA_TRANSFER'); m.object=src; m.use_vert_data=True
    m.data_types_verts={'VGROUP_WEIGHTS'}; m.vert_mapping='POLYINTERP_NEAREST'
    m.layers_vgroup_select_src='ALL'; m.layers_vgroup_select_dst='NAME'
    bpy.context.view_layer.objects.active=dst
    with bpy.context.temp_override(object=dst, active_object=dst):
        bpy.ops.object.modifier_move_to_index(modifier='WT', index=0)
        bpy.ops.object.modifier_apply(modifier='WT')

def add_armature(o, rig):
    o.parent=rig
    if not any(m.type=='ARMATURE' for m in o.modifiers):
        m=o.modifiers.new('Armature','ARMATURE'); m.object=rig
        with bpy.context.temp_override(object=o, active_object=o):
            bpy.ops.object.modifier_move_to_index(modifier='Armature', index=0)

# ---------------- 06 robe ----------------
ROBE_FLARE = ['Robe | wrap bodice and skirt','Robe | outer wrap panel','Robe | wrap selvedge','Robe | hem piping','Wrap | embroidered hem']
Z_TIE, Z_HEM = 1.16, 0.19

def robe_profile():
    co=get_co(O('Robe | wrap bodice and skirt'))
    zs=np.linspace(Z_HEM-0.01, Z_TIE+0.02, 60); hx=[]; hy=[]; yc=[]
    for z in zs:
        s=co[np.abs(co[:,2]-z)<0.012]
        hx.append((s[:,0].max()-s[:,0].min())/2); hy.append((s[:,1].max()-s[:,1].min())/2); yc.append((s[:,1].max()+s[:,1].min())/2)
    return zs, np.array(hx), np.array(hy), np.array(yc)

def fix_robe_silhouette(hem_x=0.355, hem_y=0.245, folds=15, fold_amp=0.075):
    if not O('Robe | wrap bodice and skirt'): return
    zs,hx,hy,yc=robe_profile()
    tie_x=np.interp(Z_TIE,zs,hx); tie_y=np.interp(Z_TIE,zs,hy)
    for n in ROBE_FLARE:
        o=O(n); co=get_co(o)
        z=co[:,2]; t=np.clip((Z_TIE-z)/(Z_TIE-Z_HEM),0,1)
        ease=t**0.85
        tx=tie_x+(hem_x-tie_x)*ease; ty=tie_y+(hem_y-tie_y)*ease
        cx=np.interp(z,zs,hx); cy=np.interp(z,zs,hy); c0=np.interp(z,zs,yc)
        fx=np.where(z<Z_TIE, np.maximum(1.0, tx/cx), 1.0)
        fy=np.where(z<Z_TIE, np.maximum(1.0, ty/cy), 1.0)
        # soft blend just under the tie so the bodice keeps its line
        blend=np.clip((1.0-z)/0.12,0,1); fx=1+(fx-1)*blend; fy=1+(fy-1)*blend
        x=co[:,0]; y=co[:,1]-c0
        th=np.arctan2(y,x)
        rip=1+fold_amp*(t**1.3)*np.sin(folds*th+0.7)*np.where(z<Z_TIE,1,0)
        co[:,0]=x*fx*rip; co[:,1]=c0+y*fy*rip
        set_co(o,co)

def make_sash(rig, coll):
    if O('Robe | waist tie'): return
    zs,hx,hy,yc=robe_profile()
    z0=Z_TIE-0.005; ax=np.interp(z0,zs,hx)+0.006; ay=np.interp(z0,zs,hy)+0.006; c0=np.interp(z0,zs,yc)
    bm=bmesh.new(); N=96; H=0.028; rows=[]
    for k,dz in enumerate([-H/2,-H/4,0,H/4,H/2]):
        bulge=1+0.012*math.cos(dz/(H/2)*math.pi/2)
        rows.append([bm.verts.new((ax*bulge*math.cos(2*math.pi*i/N), c0+ay*bulge*math.sin(2*math.pi*i/N), z0+dz)) for i in range(N)])
    for r in range(len(rows)-1):
        for i in range(N): bm.faces.new((rows[r][i],rows[r][(i+1)%N],rows[r+1][(i+1)%N],rows[r+1][i]))
    me=bpy.data.meshes.new('Robe | waist tie'); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new('Robe | waist tie', me); coll.objects.link(o)
    me.materials.append(bpy.data.materials['Robe | smoked plum'])
    for p in me.polygons: p.use_smooth=True
    sol=o.modifiers.new('Solidify','SOLIDIFY'); sol.thickness=0.004; sol.offset=1
    transfer_weights(O('Robe | wrap bodice and skirt'), o); add_armature(o, rig)
    # two short tie ends hanging at her left front
    bm=bmesh.new()
    for side,(dx,ang) in enumerate([(0.0,0.12),(0.022,-0.08)]):
        x0=ax*math.cos(math.radians(-62))+dx; y0=c0+ay*math.sin(math.radians(-62))-0.004
        L=0.17; W=0.026; prev=None
        for j in range(9):
            s=j/8; z=z0-0.01-L*s; x=x0+math.sin(ang)*L*s; y=y0-0.004*math.sin(s*3)
            a=bm.verts.new((x-W/2,y,z)); b=bm.verts.new((x+W/2,y,z))
            if prev: bm.faces.new((prev[0],prev[1],b,a))
            prev=(a,b)
    me2=bpy.data.meshes.new('Robe | waist tie ends'); bm.to_mesh(me2); bm.free()
    o2=bpy.data.objects.new('Robe | waist tie ends', me2); coll.objects.link(o2)
    me2.materials.append(bpy.data.materials['Robe | smoked plum'])
    sol=o2.modifiers.new('Solidify','SOLIDIFY'); sol.thickness=0.003
    transfer_weights(O('Robe | wrap bodice and skirt'), o2); add_armature(o2, rig)

def fix_sleeves(flare=0.32):
    for side in 'LR':
        rig=O('Shahrazad_Rig'); fa=rig.data.bones['forearm.'+side]
        h=np.array(fa.head_local); tl=np.array(fa.tail_local); ax=(tl-h)/np.linalg.norm(tl-h); L=np.linalg.norm(tl-h)
        for n in [f'Robe | bell sleeve.{side}', f'Robe | gold cuff.{side}']:
            o=O(n)
            if not o: continue
            co=get_co(o); rel=co-h; s=rel@ax
            t=np.clip((s/L-0.25)/0.75,0,1.2)
            radial=rel-np.outer(s,ax)
            f=1+flare*t**1.4
            co=h+np.outer(s,ax)+radial*f[:,None]; set_co(o,co)

# ---------------- 08 slippers ----------------
def fix_slippers():
    for side,sx in (('L',1),('R',-1)):
        parts=[O(f'Slipper {p}.{side}') for p in ('layered sole','leather vamp','heel counter','bound opening')]
        parts=[p for p in parts if p]
        if not parts: continue
        allco=np.vstack([get_co(p) for p in parts])
        cx=(allco[:,0].min()+allco[:,0].max())/2; cy=(allco[:,1].min()+allco[:,1].max())/2
        for p in parts:
            co=get_co(p)
            co[:,0]=cx+(co[:,0]-cx)*0.8
            co[:,1]=cy+(co[:,1]-cy)*0.9
            co[:,2]=co[:,2]*np.where(co[:,2]>0.02,0.78,1.0)+np.where(co[:,2]>0.02,0.02*0.22,0)
            set_co(p,co)

def damask_contrast(name, contrast=0.55, bright=-0.02):
    m=bpy.data.materials.get(name); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tex=[n for n in nt.nodes if n.type=='TEX_IMAGE'][0]
    bc=nt.nodes.get('FixContrast') or nt.nodes.new('ShaderNodeBrightContrast'); bc.name='FixContrast'
    bc.inputs['Contrast'].default_value=contrast; bc.inputs['Bright'].default_value=bright
    mix=nt.nodes.get('FixTint')
    nt.links.new(tex.outputs['Color'], bc.inputs['Color'])
    if mix: nt.links.new(bc.outputs['Color'], mix.inputs[6])
    else: nt.links.new(bc.outputs['Color'], b.inputs['Base Color'])

def fix_materials():
    merge_dup_materials()
    tint_material('Robe | smoked plum', mult=(0.62,0.57,0.49), sheen=0.06, sheen_tint=(0.5,0.38,0.38))
    tint_material('Trousers | charcoal plum', base=lin((58,41,38)), sheen=0.05, sheen_tint=(0.5,0.4,0.4))
    for n in ['Madder scarf | wrapped shoulder folds | painted fibre','Madder veil | crown to shoulder.L | painted fibre','Madder veil | crown to shoulder.R | painted fibre']:
        tint_material(n, mult=(1.4,1.5,1.5), sheen=0.12, sheen_tint=(0.8,0.45,0.4))
    tint_material('Slippers | dyed walnut leather', base=lin((96,62,48)), rough=0.5)
    tint_material('Slippers | layered sole', base=lin((52,34,26)), rough=0.7)
    tint_material('Skin | warm olive', base=lin((184,126,100)))
    tint_material('Hair | chestnut ribbon', base=lin((52,33,24)))
    for s in ('back fall.L','back fall.R','front sweep.L','front sweep.R'):
        tint_material(f'Loose waves | {s} | hair pigment', mult=(0.85,0.8,0.78))

# ---------------- proportion: head scale (all parts) ----------------
HEAD_BONES=None
def head_bone_names(rig):
    out=[]
    def walk(b):
        out.append(b.name); [walk(c) for c in b.children]
    walk(rig.data.bones['head']); return out

HEAD_S=0.9
def head_pivot(rig):
    b=rig.data.bones['head']; return np.array(b.head_local)

def scale_head_meshes(rig, s=HEAD_S):
    names=set(head_bone_names(rig)); piv=head_pivot(rig)
    for o in bpy.data.objects:
        if o.type!='MESH' or o.parent!=rig: continue
        idx={g.index for g in o.vertex_groups if g.name in names}
        armgroups={g.index for g in o.vertex_groups if g.name in rig.data.bones}
        if not idx: continue
        co=get_co(o); w=np.zeros(len(co))
        tot=np.zeros(len(co))
        for v in o.data.vertices:
            for g in v.groups:
                if g.group in armgroups: tot[v.index]+=g.weight
                if g.group in idx: w[v.index]+=g.weight
        w=np.where(tot>0, w/np.maximum(tot,1e-9), 0)
        target=piv+(co-piv)*s
        set_co(o, co+(target-co)*w[:,None])

def scale_head_bones(rig, s=HEAD_S):
    names=head_bone_names(rig); piv=mathutils.Vector(head_pivot(rig))
    bpy.context.view_layer.objects.active=rig
    for o in bpy.context.view_layer.objects: o.select_set(o==rig)
    bpy.ops.object.mode_set(mode='EDIT')
    for n in names:
        eb=rig.data.edit_bones[n]
        if n!='head': eb.head=piv+(eb.head-piv)*s
        eb.tail=piv+(eb.tail-piv)*s
    bpy.ops.object.mode_set(mode='OBJECT')

# ---------------- 05 scarf rebuild ----------------
from mathutils.bvhtree import BVHTree

def obstacle_bvh(names):
    dg=bpy.context.evaluated_depsgraph_get(); verts=[]; polys=[]; off=0
    for n in names:
        o=O(n)
        if not o: continue
        ev=o.evaluated_get(dg); me=ev.to_mesh()
        mw=o.matrix_world
        verts+= [mw@v.co for v in me.vertices]
        polys+= [[i+off for i in p.vertices] for p in me.polygons]
        off+=len(me.vertices); ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)

def push_out(co, bvh, axis_y=0.02, clearance=0.012, zmin_axis=None):
    """Push points radially (from the vertical body axis) until they clear the obstacles."""
    out=co.copy()
    for i,p in enumerate(co):
        c=mathutils.Vector((0,axis_y,p[2])); d=mathutils.Vector(p)-c
        if d.length<1e-6: continue
        d.normalize()
        far=None; origin=c.copy()
        for _ in range(6):
            hit=bvh.ray_cast(origin, d, 1.0)
            if hit[0] is None: break
            far=hit[0]; origin=hit[0]+d*0.0005
        if far is not None:
            need=(far-c).length+clearance; have=(mathutils.Vector(p)-c).length
            if have<need: out[i]=np.array(c+d*need)
    return out

def push_nearest(co, bvh, clearance=0.012, axis_y=0.02, iters=3):
    out=co.copy()
    for _ in range(iters):
        for i,p in enumerate(out):
            q=mathutils.Vector(p); loc,nor,_,_=bvh.find_nearest(q)
            if loc is None: continue
            radial=mathutils.Vector((q.x,q.y-axis_y,0))
            if nor.dot(q-loc)<0 and (q-loc).length<0.03: nor=-nor
            if nor.dot(radial)<0 and nor.z<0.3: nor=-nor
            d=(q-loc).dot(nor)
            if d<clearance: out[i]=np.array(q+nor*(clearance-d))
    return out

def smooth_mesh(me, iters=6, factor=0.5):
    bm=bmesh.new(); bm.from_mesh(me)
    inner=[v for v in bm.verts if not v.is_boundary]
    for _ in range(iters): bmesh.ops.smooth_vert(bm, verts=inner, factor=factor, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    edge=[v for v in bm.verts if v.is_boundary]
    for _ in range(2): bmesh.ops.smooth_vert(bm, verts=edge, factor=0.3, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free()

def tube_mesh(name, curve, radii_a, radii_b, ring=14, closed=False):
    """Sweep an ellipse along a polyline. a = radial (outward) radius, b = vertical radius."""
    bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap'); rings=[]
    n=len(curve)
    for i in range(n):
        p=mathutils.Vector(curve[i])
        t=(mathutils.Vector(curve[(i+1)%n])-mathutils.Vector(curve[i-1])) if (closed or 0<i<n-1) else (mathutils.Vector(curve[min(i+1,n-1)])-mathutils.Vector(curve[max(i-1,0)]))
        t.normalize(); up=mathutils.Vector((0,0,1)); side=t.cross(up).normalized(); upn=side.cross(t).normalized()
        out=mathutils.Vector((p.x,p.y-0.02,0)).normalized()
        if side.dot(out)<0: side=-side
        r=[]
        for k in range(ring):
            a=2*math.pi*k/ring
            r.append(bm.verts.new(p+side*math.cos(a)*radii_a[i]+upn*math.sin(a)*radii_b[i]))
        rings.append(r)
    segs=n if closed else n-1
    for i in range(segs):
        A=rings[i]; B=rings[(i+1)%n]
        for k in range(ring):
            f=bm.faces.new((A[k],A[(k+1)%ring],B[(k+1)%ring],B[k]))
            for l,(uu,vv) in zip(f.loops,[(i/segs*4,k/ring),(i/segs*4,(k+1)/ring),((i+1)/segs*4,(k+1)/ring),((i+1)/segs*4,k/ring)]):
                l[uv].uv=(uu,vv)
    if not closed:
        for r in (rings[0],rings[-1]):
            bm.faces.new(r if r is rings[-1] else list(reversed(r)))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return me

def set_weights(o, fn, rig):
    """fn(co)->dict bone:weight"""
    for v in o.data.vertices:
        ws=fn(np.array(v.co))
        tot=sum(ws.values())
        for b,w in ws.items():
            g=o.vertex_groups.get(b) or o.vertex_groups.new(name=b)
            g.add([v.index], w/tot, 'REPLACE')

def scarf_weight(co):
    x,y,z=co
    side='L' if x>0 else 'R'
    head=np.clip((z-1.42)/0.08,0,1)*0.6
    neck=np.clip(1-abs(z-1.40)/0.08,0,1)*0.5
    chest=1.0-head
    clav=np.clip((abs(x)-0.10)/0.1,0,1)*0.4
    ws={'head':head+1e-4,'neck':neck+1e-4,'chest':chest+1e-4,f'clavicle.{side}':clav+1e-4}
    if z<1.22: ws[f'scarf.tail.{side}']=np.clip((1.22-z)/0.15,0,1)*0.8+1e-4
    return ws

def build_scarf(rig, coll, mat):
    obst=['Body | torso, clavicles and throat','Inner gown | raised wrap collar','Robe | wrap bodice and skirt','Robe | bell sleeve.L','Robe | bell sleeve.R','Shahrazad | portrait sculpt','Wrap | embroidered neckline.L','Wrap | embroidered neckline.R']
    bvh=obstacle_bvh(obst)
    old=O('Madder scarf | wrapped shoulder folds')
    made=[]
    if old: old.name='OLD_scarf'
    o=build_cowl(rig, coll, mat, bvh); made.append(o)
    # back drape
    R,C=34,26; bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); grid=[]
    for r in range(R):
        v=r/(R-1); row=[]
        for c in range(C):
            u=c/(C-1)*2-1
            vmax=1-0.38*u*u
            vv=v*vmax
            th=u*(1.25+0.45*vv)
            rx=0.12+0.15*vv; ry=0.115+0.05*vv
            z=1.50-0.42*vv
            bulge=0.016*math.sin(vv*math.pi*5)*(0.6+0.4*math.cos(u*math.pi/2))
            row.append((math.sin(th)*(rx+bulge), 0.03+math.cos(th)*(ry+bulge), z-0.015*math.sin(vv*math.pi*6)*0.4))
        grid.append(row)
    flat=np.array([p for row in grid for p in row])
    flat=push_out(flat,bvh,clearance=0.014); flat=push_nearest(flat,bvh,clearance=0.016)
    vs=[bm.verts.new(p) for p in flat]
    for r in range(R-1):
        for c in range(C-1):
            f=bm.faces.new((vs[r*C+c],vs[r*C+c+1],vs[(r+1)*C+c+1],vs[(r+1)*C+c]))
            for l,(cc,rr) in zip(f.loops,[(c,r),(c+1,r),(c+1,r+1),(c,r+1)]): l[uvl].uv=(cc/(C-1)*2, rr/(R-1)*2)
    me=bpy.data.meshes.new('Madder scarf | back drape'); bm.to_mesh(me); bm.free(); smooth_mesh(me, iters=4)
    for p in me.polygons: p.use_smooth=True
    od=bpy.data.objects.new('Madder scarf | back drape', me); coll.objects.link(od); me.materials.append(mat); made.append(od)
    sol=od.modifiers.new('Solidify','SOLIDIFY'); sol.thickness=0.010; sol.offset=1
    # side tail on her right, behind the arm
    N=26; pts=[]
    for i in range(N):
        s=i/(N-1)
        pts.append((-0.20-0.02*s, 0.07+0.02*math.sin(s*2), 1.36-0.40*s))
    pts=push_out(np.array(pts),bvh,clearance=0.03)
    me=tube_mesh('Madder scarf | hanging end.R',pts,np.linspace(0.05,0.035,N),np.linspace(0.016,0.008,N),ring=14)
    ot=bpy.data.objects.new('Madder scarf | hanging end.R', me); coll.objects.link(ot); me.materials.append(mat); made.append(ot)
    for x in made:
        set_weights(x, scarf_weight, rig); add_armature(x, rig)
    if old: bpy.data.objects.remove(old)
    return made

def fix_hood(s=1.07, thick=0.007):
    piv=np.array((0,0.0,1.55))
    for side in 'LR':
        o=O(f'Madder veil | crown to shoulder.{side}')
        if not o: continue
        co=get_co(o); d=co-piv
        # inflate around the head, more toward the back/top
        f=s+0.05*np.clip(d[:,1]/0.2,0,1)
        co=piv+d*f[:,None]; set_co(o,co)
        for m in o.modifiers:
            if m.type=='SOLIDIFY': m.thickness=thick

def build_cowl(rig, coll, mat, bvh):
    """Continuous wrapped cowl: stacked roll bands from under the chin to the shoulders, V opening at front."""
    R,C=48,120
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); vs=[]
    k=3.0   # number of roll bands
    for r in range(R):
        v=r/(R-1)
        gap=0.10+0.38*v**1.4          # half-gap angle at the front
        z_back=1.462-0.135*v
        drop=0.03+0.065*v
        rx=0.078+0.150*v**0.85; ry=0.076+0.08*v
        for c in range(C):
            u=c/(C-1); ph=-math.pi/2+gap+u*(2*math.pi-2*gap)
            s=math.sin(ph)
            fr=((1-s)/2)**1.6
            sidew=abs(math.cos(ph))
            f=(v*k+0.22*math.cos(ph)+0.1*math.sin(2*ph))%1.0
            band=math.sin(f*math.pi)**1.5
            z=z_back-drop*fr - 0.075*v**2.2*sidew + 0.010*math.sin(ph*2+v*5)*v
            bulge=0.038*band*(0.7+0.5*v)
            rr=1+0.035*math.sin(ph*4+v*7)
            vs.append(bm.verts.new(((rx+bulge)*math.cos(ph)*rr, 0.02+(ry+bulge*0.8)*s*rr, z)))
    co=np.array([v.co for v in vs]); co=push_out(co,bvh,clearance=0.022)
    for v,c in zip(vs,co): v.co=c
    for r in range(R-1):
        for c in range(C-1):
            f=bm.faces.new((vs[r*C+c],vs[r*C+c+1],vs[(r+1)*C+c+1],vs[(r+1)*C+c]))
            for l,(cc,rr) in zip(f.loops,[(c,r),(c+1,r),(c+1,r+1),(c,r+1)]): l[uvl].uv=(cc/(C-1)*4, rr/(R-1)*1.5)
    me=bpy.data.meshes.new('Madder scarf | wrapped shoulder folds'); bm.to_mesh(me); bm.free()
    smooth_mesh(me, iters=5)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('Madder scarf | wrapped shoulder folds', me); coll.objects.link(o); me.materials.append(mat)
    sol=o.modifiers.new('Solidify','SOLIDIFY'); sol.thickness=0.016; sol.offset=-1; sol.use_rim=True
    # rolled front edges: a tube along each V edge
    return o

def madder_weave(mat, dark=(82,27,21), light=(108,40,31), scale=30.0):
    """Procedural diagonal diamond weave so the scarf reads like the sheet's chunky woven wool until the real texture arrives."""
    nt=mat.node_tree; b=nt.nodes['Principled BSDF']
    for n in [n for n in nt.nodes if n.name.startswith('Weave')]: nt.nodes.remove(n)
    tc=nt.nodes.new('ShaderNodeTexCoord'); tc.name='Weave coord'
    mp=nt.nodes.new('ShaderNodeMapping'); mp.name='Weave map'; mp.inputs['Scale'].default_value=(scale,scale,scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    w1=nt.nodes.new('ShaderNodeTexWave'); w1.name='Weave a'; w1.wave_type='BANDS'; w1.bands_direction='DIAGONAL'; w1.inputs['Scale'].default_value=1.0; w1.inputs['Distortion'].default_value=0.0
    w2=nt.nodes.new('ShaderNodeTexWave'); w2.name='Weave b'; w2.wave_type='BANDS'; w2.bands_direction='DIAGONAL'; w2.inputs['Scale'].default_value=1.0; w2.inputs['Distortion'].default_value=0.0
    rot=nt.nodes.new('ShaderNodeMapping'); rot.name='Weave rot'; rot.inputs['Rotation'].default_value=(0,0,math.pi/2)
    nt.links.new(mp.outputs['Vector'], w1.inputs['Vector']); nt.links.new(mp.outputs['Vector'], rot.inputs['Vector']); nt.links.new(rot.outputs['Vector'], w2.inputs['Vector'])
    mul=nt.nodes.new('ShaderNodeMath'); mul.name='Weave mul'; mul.operation='MULTIPLY'
    nt.links.new(w1.outputs['Fac'], mul.inputs[0]); nt.links.new(w2.outputs['Fac'], mul.inputs[1])
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.name='Weave noise'; nz.inputs['Scale'].default_value=40.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nzs=nt.nodes.new('ShaderNodeMath'); nzs.name='Weave nz'; nzs.operation='MULTIPLY'; nzs.inputs[1].default_value=0.75
    nt.links.new(nz.outputs['Fac'], nzs.inputs[0])
    mix=nt.nodes.new('ShaderNodeMath'); mix.name='Weave add'; mix.operation='MULTIPLY_ADD'; mix.inputs[1].default_value=0.25
    nt.links.new(mul.outputs[0], mix.inputs[0]); nt.links.new(nzs.outputs[0], mix.inputs[2])
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.name='Weave ramp'
    ramp.color_ramp.elements[0].color=(*lin(dark),1); ramp.color_ramp.elements[1].color=(*lin(light),1)
    ramp.color_ramp.elements[0].position=0.25; ramp.color_ramp.elements[1].position=0.85
    nt.links.new(mix.outputs[0], ramp.inputs['Fac'])
    for l in list(nt.links):
        if l.to_node==b and l.to_socket.name=='Base Color': nt.links.remove(l)
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump=nt.nodes.new('ShaderNodeBump'); bump.name='Weave bump'; bump.inputs['Strength'].default_value=0.35; bump.inputs['Distance'].default_value=0.002
    nt.links.new(mix.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value=0.25; b.inputs['Sheen Tint'].default_value=(1,0.6,0.5,1); b.inputs['Roughness'].default_value=0.9

def tuck_veil_bottom(z0=1.43, z1=1.31, pull=0.45):
    """Draw the veil's lower edge in toward the neck so the cowl and back drape cover it (no hard ledge)."""
    for side in 'LR':
        o=O(f'Madder veil | crown to shoulder.{side}')
        if not o: continue
        co=get_co(o); z=co[:,2]
        t=np.clip((z0-z)/(z0-z1),0,1)**1.2
        c=np.array([0,0.03])
        xy=co[:,:2]-c; co[:,:2]=c+xy*(1-pull*t)[:,None]
        set_co(o,co)

def strip_on_surface(name, path, width, target_names, offset=0.003, n=60):
    """Build a flat band along a 3D path, conform it to the target surfaces."""
    path=np.array(path); seg=np.cumsum(np.r_[0,np.linalg.norm(np.diff(path,axis=0),axis=1)])
    ts=np.linspace(0,seg[-1],n); P=np.array([np.interp(ts,seg,path[:,k]) for k in range(3)]).T
    bvh=obstacle_bvh(target_names)
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); rows=[]
    for i,p in enumerate(P):
        t=P[min(i+1,n-1)]-P[max(i-1,0)]; t/=np.linalg.norm(t)
        out=np.array([p[0],p[1]-0.02,0]); out/=np.linalg.norm(out)+1e-9
        side=np.cross(t,out); side/=np.linalg.norm(side)
        row=[]
        for k in (-1,-0.33,0.33,1):
            q=p+side*k*width/2
            q=push_out(np.array([q*np.array([0.6,0.6,1])]),bvh,clearance=offset)[0]
            row.append(bm.verts.new(q))
        rows.append(row)
    for i in range(n-1):
        for k in range(3):
            f=bm.faces.new((rows[i][k],rows[i][k+1],rows[i+1][k+1],rows[i+1][k]))
            for l,(a,b) in zip(f.loops,[(k/3,i),( (k+1)/3,i),((k+1)/3,i+1),(k/3,i+1)]): l[uvl].uv=(b/(n-1)*seg[-1]/width*0.25, a)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    return me

def rebuild_lapels(rig, width=0.046):
    for side,sx in (('L',1),('R',-1)):
        old=O(f'Wrap | embroidered neckline.{side}')
        if not old: continue
        mats=list(old.data.materials)
        path=[(sx*0.060,0.045,1.405),(sx*0.082,0.0,1.392),(sx*0.090,-0.050,1.360),(sx*0.072,-0.075,1.300),(sx*0.035,-0.088,1.225),(sx*-0.004,-0.092,1.168)]
        me=strip_on_surface(f'Wrap | embroidered neckline.{side}',path,width,['Robe | wrap bodice and skirt','Inner gown | raised wrap collar','Robe | outer wrap panel'],offset=0.0055 if side=='L' else 0.0045)
        oldme=old.data; old.data=me
        for m in mats: me.materials.append(m)
        bpy.data.meshes.remove(oldme)
        for g in list(old.vertex_groups): old.vertex_groups.remove(g)
        mods=[(m.type) for m in old.modifiers]
        for m in list(old.modifiers):
            if m.type=='SOLIDIFY': m.thickness=0.002
        # weights from the robe bodice
        arm=[m for m in old.modifiers if m.type=='ARMATURE']
        transfer_weights(O('Robe | wrap bodice and skirt'), old)

def rebuild_slippers(rig, coll):
    """Low-cut flats built from the foot surface so they fit the foot exactly (sheet: slim walnut leather flats)."""
    leather=bpy.data.materials['Slippers | dyed walnut leather']; solem=bpy.data.materials['Slippers | layered sole']
    for side in 'LR':
        foot=O(f'Foot.{side}')
        if not foot: continue
        for n in (f'Slipper heel counter.{side}',):
            if O(n): bpy.data.objects.remove(O(n))
        bm=bmesh.new(); bm.from_mesh(foot.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for v in bm.verts: v.co+=v.normal*0.0045
        ys=[v.co.y for v in bm.verts]; ytoe=min(ys); yheel=max(ys); zmin=min(v.co.z for v in bm.verts)
        for v in bm.verts: v.co.z=zmin+(v.co.z-zmin)*0.88
        def h(y):
            t=(y-ytoe)/(yheel-ytoe)  # 0 toe .. 1 heel
            return 1.0 if t<0.45 else zmin+0.030+0.008*max(0,(t-0.75)/0.25)
        kill=[f for f in bm.faces if any(v.co.z>h(v.co.y) for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm, geom=loose, context='VERTS')
        # opening edge loop for the bound rim
        edges=[e for e in bm.edges if e.is_boundary]
        rim_pts=[]
        me=bpy.data.meshes.new(f'Slipper leather vamp.{side}'); bm.to_mesh(me)
        # sole from the bottom-facing faces
        bm2=bm.copy(); bottom=[f for f in bm2.faces if f.normal.z<-0.5 or f.calc_center_median().z<0.012]
        bmesh.ops.delete(bm2, geom=[f for f in bm2.faces if f not in bottom], context='FACES')
        loose=[v for v in bm2.verts if not v.link_faces]; bmesh.ops.delete(bm2, geom=loose, context='VERTS')
        c=sum((v.co for v in bm2.verts), mathutils.Vector())/max(1,len(bm2.verts))
        for v in bm2.verts: v.co=c+(v.co-c)*1.04; v.co.z=zmin+0.001
        ret=bmesh.ops.extrude_face_region(bm2, geom=bm2.faces[:])
        for g in ret['geom']:
            if isinstance(g,bmesh.types.BMVert): g.co.z=max(0.0,zmin-0.012)
        me2=bpy.data.meshes.new(f'Slipper layered sole.{side}'); bm2.to_mesh(me2); bm2.free()
        # rim: tube along boundary edges (chain them)
        bverts={}
        for e in edges:
            for v in e.verts: bverts.setdefault(v.index,[]).append(e)
        chain=[]; 
        if edges:
            e0=edges[0]; v=e0.verts[0]; prev=None; seen=set()
            while True:
                chain.append(v.co.copy()); seen.add(v.index)
                nxt=[e.other_vert(v) for e in v.link_edges if e.is_boundary and e.other_vert(v).index not in seen]
                if not nxt: break
                v=nxt[0]
        bm.free()
        for name,mesh,mat in ((f'Slipper leather vamp.{side}',me,leather),(f'Slipper layered sole.{side}',me2,solem)):
            o=O(name)
            if o:
                oldme=o.data; o.data=mesh; bpy.data.meshes.remove(oldme)
                for g in list(o.vertex_groups): o.vertex_groups.remove(g)
                for m in list(o.modifiers):
                    if m.type=='SOLIDIFY': m.thickness=0.0025
            else:
                o=bpy.data.objects.new(name,mesh); coll.objects.link(o)
            mesh.materials.clear(); mesh.materials.append(mat)
            for p in mesh.polygons: p.use_smooth=True
            transfer_weights(foot,o); add_armature(o,rig)
        if len(chain)>8:
            pts=np.array(chain); pts=np.vstack([pts,pts[:1]])
            rme=tube_mesh(f'Slipper bound opening.{side}',pts[:-1],np.full(len(pts)-1,0.0028),np.full(len(pts)-1,0.0028),ring=8,closed=True)
            o=O(f'Slipper bound opening.{side}')
            if o:
                oldme=o.data; o.data=rme; bpy.data.meshes.remove(oldme)
                for g in list(o.vertex_groups): o.vertex_groups.remove(g)
            else:
                o=bpy.data.objects.new(f'Slipper bound opening.{side}',rme); coll.objects.link(o)
            rme.materials.clear(); rme.materials.append(solem)
            transfer_weights(foot,o); add_armature(o,rig)

def slipper_procedural(rig, coll):
    leather=bpy.data.materials['Slippers | dyed walnut leather']; solem=bpy.data.materials['Slippers | layered sole']
    for side,sx in (('L',1),('R',-1)):
        foot=O(f'Foot.{side}'); fc=get_co(foot)
        cx=(fc[:,0].min()+fc[:,0].max())/2; y0=fc[:,1].min()-0.012; y1=fc[:,1].max()+0.010; zb=fc[:,2].min()
        L=y1-y0; N=40; M=28
        def half_w(t):  # t 0 toe tip .. 1 heel
            return 0.004+0.040*math.sin(min(t/0.28,1)*math.pi/2)**0.8 - 0.010*max(0,(t-0.55)/0.45)
        def height(t):
            return 0.030+0.026*math.sin(min(t/0.45,1)*math.pi/2)
        def keep(t,a):  # a: 0 bottom..1 top along cross-section; opening on top behind t>0.42
            return t<0.42 or a<0.55
        def inset(t):  # slight inward tilt at the toe for a soft point
            return cx+sx*0.004*(1-t)
        # shell: cross sections are half-ellipses over the footprint
        bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); grid=[]
        for i in range(N):
            t=i/(N-1); y=y0+L*t; w=half_w(t); hh=height(t); row=[]
            for j in range(M):
                a=j/(M-1)  # 0 = right sole edge, 0.5 = top, 1 = left sole edge
                ang=math.pi*a
                x=inset(t)-math.cos(ang)*w; z=zb+0.003+math.sin(ang)*hh
                row.append(bm.verts.new((x,y,z)))
            grid.append(row)
        for i in range(N-1):
            for j in range(M-1):
                t=(i+0.5)/(N-1); a=abs(((j+0.5)/(M-1))-0.5)*2   # 0 top .. 1 edge
                if t>0.42 and a<0.62: continue    # instep opening
                f=bm.faces.new((grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]))
                for l,(u,v) in zip(f.loops,[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]): l[uvl].uv=(u/(N-1)*3,v/(M-1))
        # heel wall closing the back
        loose=[v for v in bm.verts if not v.link_faces]; bmesh.ops.delete(bm,geom=loose,context='VERTS')
        me=bpy.data.meshes.new(f'Slipper leather vamp.{side}'); bm.to_mesh(me)
        boundary=[e for e in bm.edges if e.is_boundary]
        bm.free()
        # sole: footprint outline extruded
        bm=bmesh.new(); outline=[]
        for i in range(N):
            t=i/(N-1); outline.append((inset(t)-half_w(t)*1.06, y0+L*t))
        for i in reversed(range(N)):
            t=i/(N-1); outline.append((inset(t)+half_w(t)*1.06, y0+L*t))
        top=[bm.verts.new((x,y,zb+0.003)) for x,y in outline]; bot=[bm.verts.new((x,y,max(0.0,zb-0.010))) for x,y in outline]
        bm.faces.new(top); bm.faces.new(list(reversed(bot)))
        K=len(top)
        for i in range(K): bm.faces.new((top[i],top[(i+1)%K],bot[(i+1)%K],bot[i]))
        me2=bpy.data.meshes.new(f'Slipper layered sole.{side}'); bm.to_mesh(me2); bm.free()
        for name,mesh,mat,thick in ((f'Slipper leather vamp.{side}',me,leather,0.0025),(f'Slipper layered sole.{side}',me2,solem,None)):
            o=O(name)
            oldme=o.data; o.data=mesh; bpy.data.meshes.remove(oldme)
            for g in list(o.vertex_groups): o.vertex_groups.remove(g)
            for m in list(o.modifiers):
                if m.type=='SOLIDIFY':
                    if thick: m.thickness=thick
                    else: o.modifiers.remove(m)
            mesh.materials.clear(); mesh.materials.append(mat)
            if mat is leather:
                for p in mesh.polygons: p.use_smooth=True
            transfer_weights(foot,o)
        # bound opening: trace the opening edge as a thin cord
        o=O(f'Slipper bound opening.{side}')
        pts=[]
        for i in range(N):
            t=i/(N-1)
            if t<0.42: continue
            w=half_w(t); hh=height(t); ang=math.acos(0.62) if False else math.pi*(0.5-0.31)
            pts.append((inset(t)-math.cos(ang)*w, y0+L*t, zb+0.003+math.sin(ang)*hh))
        pts=pts+[(2*inset(1.0)-p[0],p[1],p[2]) for p in reversed(pts)]
        rme=tube_mesh(f'Slipper bound opening.{side}',np.array(pts),np.full(len(pts),0.0022),np.full(len(pts),0.0022),ring=8,closed=False)
        oldme=o.data; o.data=rme; bpy.data.meshes.remove(oldme)
        for g in list(o.vertex_groups): o.vertex_groups.remove(g)
        rme.materials.append(leather); transfer_weights(foot,o)
        for m in list(o.modifiers):
            if m.type=='SOLIDIFY': o.modifiers.remove(m)
        if O(f'Slipper heel counter.{side}'): bpy.data.objects.remove(O(f'Slipper heel counter.{side}'))

def scale_hands(rig, s=0.92):
    for side in 'LR':
        names=[]
        def walk(b): names.append(b.name); [walk(c) for c in b.children]
        walk(rig.data.bones['hand.'+side]); piv=np.array(rig.data.bones['hand.'+side].head_local)
        for o in bpy.data.objects:
            if o.type!='MESH' or o.parent!=rig: continue
            idx={g.index for g in o.vertex_groups if g.name in names}
            armg={g.index for g in o.vertex_groups if g.name in rig.data.bones}
            if not idx: continue
            co=get_co(o); w=np.zeros(len(co)); tot=np.zeros(len(co))
            for v in o.data.vertices:
                for g in v.groups:
                    if g.group in armg: tot[v.index]+=g.weight
                    if g.group in idx: w[v.index]+=g.weight
            w=np.where(tot>0,w/np.maximum(tot,1e-9),0)
            set_co(o, co+((piv+(co-piv)*s)-co)*w[:,None])
        bpy.context.view_layer.objects.active=rig
        bpy.ops.object.mode_set(mode='EDIT'); pv=mathutils.Vector(piv)
        for n in names:
            eb=rig.data.edit_bones[n]
            if n!='hand.'+side: eb.head=pv+(eb.head-pv)*s
            eb.tail=pv+(eb.tail-pv)*s
        bpy.ops.object.mode_set(mode='OBJECT')
