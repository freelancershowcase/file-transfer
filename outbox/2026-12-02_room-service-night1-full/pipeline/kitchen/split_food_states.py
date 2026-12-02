"""Split each food .glb into one file per state (<id>__<state>.glb), textures capped at 1024 px (512 for small items).
FOOD_IN=<dir of glbs> FOOD_OUT=<dir>"""
import bpy, os, json, glob, re
IN, OUT = os.environ["FOOD_IN"], os.environ["FOOD_OUT"]
os.makedirs(OUT, exist_ok=True)
specs = {i["id"]: i for i in json.load(open("/home/claude/rs-chatgpt-food/food_specs.json"))["items"]}
NAME = re.compile(r"^([a-z0-9_]+)__([a-z0-9_]+)__")
report = {}
for path in sorted(glob.glob(IN + "/*.glb")):
    fam = os.path.basename(path)[:-4]
    cap = 1024 if specs.get(fam, {}).get("max_texture_px", 2048) >= 2048 else 512
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    for img in bpy.data.images:
        if img.size[0] > cap or img.size[1] > cap:
            s = cap / max(img.size); img.scale(max(1, int(img.size[0] * s)), max(1, int(img.size[1] * s)))
        # write real bytes in a format that matches the data: PNG where there's alpha, JPEG otherwise
        has_alpha = img.channels == 4 and any(px < 0.999 for px in list(img.pixels)[3::4][::97])
        img.file_format = 'PNG' if has_alpha else 'JPEG'
        img.pack()
    states = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        m = NAME.match(o.name)
        if m: states.setdefault(m.group(2), []).append(o)
    for st, objs in states.items():
        for o in bpy.data.objects: o.select_set(False)
        for o in objs:
            o.select_set(True)
            p = o.parent
            while p: p.select_set(True); p = p.parent
        bpy.ops.export_scene.gltf(filepath=f"{OUT}/{fam}__{st}.glb", use_selection=True, export_image_format='AUTO',
                                  export_extras=True, export_yup=True)
    report[fam] = len(states)
print("SPLIT_DONE", sum(report.values()), json.dumps(report))
