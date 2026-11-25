# Post-process a Blender GLB for Godot:
#  1. texCoord -1 (Blender export bug) -> 0
#  2. re-encode embedded images without ICC/EXIF (Godot showed these textures as white)
# usage: python3 fix_glb.py in.glb out.glb
import sys, json, struct, io
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
f = open(src, 'rb')
magic, ver, _ = struct.unpack('<III', f.read(12))
jl, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(jl))
bl, _ = struct.unpack('<II', f.read(8)); binb = f.read(bl)

fixed_tc = 0
def walk(o):
    global fixed_tc
    if isinstance(o, dict):
        if 'index' in o and o.get('texCoord', 0) < 0:
            o['texCoord'] = 0; fixed_tc += 1
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(j['materials'])

img_views = {im['bufferView']: i for i, im in enumerate(j['images']) if 'bufferView' in im}
out = bytearray(); new_views = []; reenc = 0
for vi, bv in enumerate(j['bufferViews']):
    o = bv.get('byteOffset', 0); data = binb[o:o + bv['byteLength']]
    if vi in img_views:
        im = j['images'][img_views[vi]]
        x = Image.open(io.BytesIO(data))
        if x.info.get('icc_profile') or x.info.get('exif'):
            x.load(); buf = io.BytesIO()
            if x.format == 'JPEG':
                x.convert('RGB').save(buf, 'JPEG', quality=92, optimize=True)
                im['mimeType'] = 'image/jpeg'
            else:
                x.save(buf, 'PNG', optimize=True); im['mimeType'] = 'image/png'
            data = buf.getvalue(); reenc += 1
    while len(out) % 4: out.append(0)
    nb = dict(bv); nb['byteOffset'] = len(out); nb['byteLength'] = len(data)
    out += data; new_views.append(nb)
while len(out) % 4: out.append(0)
j['bufferViews'] = new_views; j['buffers'][0]['byteLength'] = len(out)

js = json.dumps(j, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
total = 12 + 8 + len(js) + 8 + len(out)
with open(dst, 'wb') as g:
    g.write(struct.pack('<III', magic, ver, total))
    g.write(struct.pack('<II', len(js), 0x4E4F534A)); g.write(js)
    g.write(struct.pack('<II', len(out), 0x004E4942)); g.write(out)
print(f'texCoord fixed: {fixed_tc}; images re-encoded: {reenc}; {total/1e6:.1f} MB')
