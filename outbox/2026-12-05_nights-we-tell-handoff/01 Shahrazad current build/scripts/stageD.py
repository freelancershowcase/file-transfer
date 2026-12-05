import bpy, sys, os
sys.path.insert(0,'/home/claude/scripts'); import fixlib as F
args=sys.argv[sys.argv.index('--')+1:]; src,dst=args[0],args[1]
bpy.ops.wm.open_mainfile(filepath=src)
RES='/home/claude/res/'
TINT_KNIT=(0.95,1.2,0.8); TINT_ROBE=(1.22,0.6,0.54); TINT_LEATHER=(1.04,2.6,3.0); ROBE_UV=0.45
def img(path, color=True):
    im=bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name='sRGB' if color else 'Non-Color'
    return im
def pbr(mat_name, color, normal=None, rough=None, tint=(1,1,1), uv_scale=1.0, normal_strength=0.8, new=False, sheen=None, sheen_tint=None):
    m=bpy.data.materials.get(mat_name)
    if m is None or new:
        m=bpy.data.materials.new(mat_name); m.use_nodes=True
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    for n in [n for n in nt.nodes if n.name.startswith('PBR ') or n.type in ('TEX_IMAGE','MIX','MIX_RGB','BRIGHTCONTRAST','NORMAL_MAP','TEX_WAVE','TEX_NOISE','VALTORGB','BUMP','MATH','MAPPING','TEX_COORD')]:
        nt.nodes.remove(n)
    uv=nt.nodes.new('ShaderNodeTexCoord'); uv.name='PBR uv'
    mp=nt.nodes.new('ShaderNodeMapping'); mp.name='PBR map'; mp.inputs['Scale'].default_value=(uv_scale,uv_scale,1)
    nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
    tc=nt.nodes.new('ShaderNodeTexImage'); tc.name='PBR color'; tc.image=img(color,True); nt.links.new(mp.outputs['Vector'],tc.inputs['Vector'])
    mix=nt.nodes.new('ShaderNodeMix'); mix.name='PBR tint'; mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1.0
    mix.inputs[7].default_value=(*tint,1); nt.links.new(tc.outputs['Color'],mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    if normal:
        tn=nt.nodes.new('ShaderNodeTexImage'); tn.name='PBR normal'; tn.image=img(normal,False); nt.links.new(mp.outputs['Vector'],tn.inputs['Vector'])
        nm=nt.nodes.new('ShaderNodeNormalMap'); nm.name='PBR nmap'; nm.inputs['Strength'].default_value=normal_strength
        nt.links.new(tn.outputs['Color'],nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
    if rough:
        tr=nt.nodes.new('ShaderNodeTexImage'); tr.name='PBR rough'; tr.image=img(rough,False); nt.links.new(mp.outputs['Vector'],tr.inputs['Vector'])
        if rough.endswith('_arm_2k.jpg'):
            sep=nt.nodes.new('ShaderNodeSeparateColor'); sep.name='PBR arm'; nt.links.new(tr.outputs['Color'],sep.inputs['Color']); nt.links.new(sep.outputs['Green'], b.inputs['Roughness'])
        else:
            nt.links.new(tr.outputs['Color'], b.inputs['Roughness'])
    if sheen is not None: b.inputs['Sheen Weight'].default_value=sheen
    if sheen_tint is not None: b.inputs['Sheen Tint'].default_value=(*sheen_tint,1)
    return m
knit=pbr('Madder shawl | Fabric016 knit', RES+'Fabric016_2K-JPG/Fabric016_2K-JPG_Color.jpg', RES+'Fabric016_2K-JPG/Fabric016_2K-JPG_NormalGL.jpg', RES+'Fabric016_2K-JPG/Fabric016_2K-JPG_Roughness.jpg', tint=TINT_KNIT, uv_scale=1.0, normal_strength=1.0, new=True, sheen=0.3, sheen_tint=(1,0.6,0.5))
for n in ['Madder shawl | hood and back fall','Madder shawl | wrapped loop']:
    o=F.O(n)
    if o: o.data.materials.clear(); o.data.materials.append(knit)
pbr('Robe | smoked plum', RES+'floral_jacquard_2k.gltf/textures/floral_jacquard_diff_2k.jpg', RES+'floral_jacquard_2k.gltf/textures/floral_jacquard_nor_gl_2k.jpg', RES+'floral_jacquard_2k.gltf/textures/floral_jacquard_arm_2k.jpg', tint=TINT_ROBE, uv_scale=ROBE_UV, normal_strength=0.6, sheen=0.08, sheen_tint=(0.5,0.38,0.4))
pbr('Slippers | dyed walnut leather', RES+'leather_red_03_2k.gltf/textures/leather_red_03_coll1_2k.jpg', RES+'leather_red_03_2k.gltf/textures/leather_red_03_nor_gl_2k.jpg', RES+'leather_red_03_2k.gltf/textures/leather_red_03_rough_2k.jpg', tint=TINT_LEATHER, uv_scale=1.0, normal_strength=0.5)
for im in list(bpy.data.images):
    if im.users==0: bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=dst); print('ok')
