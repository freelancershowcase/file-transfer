import bpy, bmesh, sys, math, numpy as np, mathutils
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F, simlib as S
args=sys.argv[sys.argv.index('--')+1:]; src, dst = args[0], args[1]
FR_HOOD=int(args[2]) if len(args)>2 else 45; FR_LOOP=int(args[3]) if len(args)>3 else 50
bpy.ops.wm.open_mainfile(filepath=src)
rig=F.O('Shahrazad_Rig'); coll=bpy.data.collections['05_Removable_Scarf']
COLL_NAMES=['Shahrazad | portrait sculpt','Ear | helix, bowl and lobe.L','Ear | helix, bowl and lobe.R','Loose waves | back fall.L','Loose waves | back fall.R','Loose waves | front sweep.L','Loose waves | front sweep.R','Loose temple curl.L','Loose temple curl.R','Body | torso, clavicles and throat','Robe | wrap bodice and skirt','Robe | bell sleeve.L','Robe | bell sleeve.R','Inner gown | raised wrap collar','Inner gown | woven neckband','Wrap | embroidered neckline.L','Wrap | embroidered neckline.R','Arm.L','Arm.R']

def grid_obj(name, P, uvs, R, C, closed_u=False):
    bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap')
    vs=[bm.verts.new(p) for p in P]
    cols=C if closed_u else C-1
    for r in range(R-1):
        for c in range(cols):
            c2=(c+1)%C
            f=bm.faces.new((vs[r*C+c],vs[r*C+c2],vs[(r+1)*C+c2],vs[(r+1)*C+c]))
            for l,idx in zip(f.loops,[r*C+c,r*C+c2,(r+1)*C+c2,(r+1)*C+c]):
                u,v=uvs[idx]
                if closed_u and c2==0 and idx%C==0: u=uvs[idx-0][0]+ (C)*(uvs[1][0]-uvs[0][0])
                l[uvl].uv=(u,v)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); coll.objects.link(o); return o

TILE=0.28   # metres of fabric per texture tile
# ---------- hood + back fall ----------
cx,cy,cz=0.0,0.02,1.56; a=0.158; bf=0.150; bb=0.185; c=0.152
th0,th1=math.radians(48),math.radians(232); phim=math.radians(112)
NR_D=40; NR_B=16; NC=42; ext=0.36
P=[];UV=[]
def sag(th):
    bb_=bf if math.cos(th)>0 else bb
    return -bb_*math.cos(th), c*math.sin(th)
arc=[0.0]
ths=np.linspace(th0,th1,NR_D)
for i in range(1,NR_D):
    y0,z0=sag(ths[i-1]); y1,z1=sag(ths[i]); arc.append(arc[-1]+math.hypot(y1-y0,z1-z0))
for i in range(NR_D+NR_B):
    for j in range(NC):
        u=j/(NC-1)*2-1; ph=u*phim
        if i<NR_D:
            py,pz=sag(ths[i]); dz=0
        else:
            py,pz=sag(th1); dz=-ext*(i-NR_D+1)/NR_B
        x=math.sin(ph)*pz*(a/c); z=math.cos(ph)*pz
        P.append((cx+x, cy+py, cz+z+dz))
        vv=(arc[i] if i<NR_D else arc[-1]+ext*(i-NR_D+1)/NR_B)
        UV.append((u*phim*0.15/TILE, vv/TILE))
hood=grid_obj('Madder shawl | hood and back fall', P, UV, NR_D+NR_B, NC)
pin=hood.vertex_groups.new(name='Pin')
for i in range(2):
    for j in range(NC):
        u=j/(NC-1)*2-1
        if abs(u)<0.72: pin.add([i*NC+j], 1.0 if i==0 else 0.6, 'REPLACE')
cols=S.add_collision(COLL_NAMES, outer=0.007, inner=0.003)
S.cloth(hood, pin_group='Pin', mass=0.25, tension=25, bending=0.8, shear=8, quality=8, air=2.0, dist=0.005, self_coll=False)
S.run(FR_HOOD); S.apply_mod(hood,'Cloth')
print('hood done', flush=True)
# ---------- wrapped loop ----------
bpy.context.scene.frame_set(1)
cols+=S.add_collision(['Madder shawl | hood and back fall'], outer=0.007, inner=0.003)
NRL=22; NCL=72; H=0.40; z0=1.37
bvh=F.obstacle_bvh(COLL_NAMES+['Madder shawl | hood and back fall'])
P=[];UV=[]
for i in range(NRL):
    z=z0+H*i/(NRL-1)
    for j in range(NCL):
        ph=2*math.pi*j/NCL
        P.append((0.06*math.cos(ph), 0.02+0.06*math.sin(ph), z))
P=F.push_out(np.array(P),bvh,clearance=0.025)
# keep each ring smooth: radius per angle = max over the ring column neighbours
P=np.array(P)
circ=0
for i in range(NRL):
    ring=P[i*NCL:(i+1)*NCL]
    seg=np.linalg.norm(np.diff(np.vstack([ring,ring[:1]]),axis=0),axis=1); circ=max(circ,seg.sum())
for i in range(NRL):
    for j in range(NCL): UV.append((j/NCL*circ/TILE, i/(NRL-1)*H/TILE))
loop=grid_obj('Madder shawl | wrapped loop', [tuple(p) for p in P], UV, NRL, NCL, closed_u=True)
S.cloth(loop, mass=0.3, tension=25, bending=1.5, shear=8, quality=8, air=2.0, dist=0.005, self_coll=True)
S.run(FR_LOOP); S.apply_mod(loop,'Cloth')
S.remove_collision(cols)
bpy.context.scene.frame_set(1)
# ---------- finish: thickness, material, weights ----------
for o in (hood,loop):
    if 'Pin' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['Pin'])
    sol=o.modifiers.new('Fabric thickness','SOLIDIFY'); sol.thickness=0.007; sol.offset=1.0
    F.set_weights(o, F.scarf_weight, rig); F.add_armature(o, rig)
bpy.ops.wm.save_as_mainfile(filepath=dst); print('ok')
