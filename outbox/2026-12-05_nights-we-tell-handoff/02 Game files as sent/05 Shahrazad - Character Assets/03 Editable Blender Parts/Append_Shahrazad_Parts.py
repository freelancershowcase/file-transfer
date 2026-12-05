"""Run from Blender's Text Editor with a copy of 01_Rig.blend open.

Edit PARTS to assemble a subset. Keep the part files together when running this
script. The script appends editable data and reconnects it to the scene's rig.
"""
from pathlib import Path

import bpy

PARTS = (
    "02_Head_and_Face", "03_Body_and_Hands", "04_Loose_Waves",
    "05_Removable_Scarf", "06_Wrap_Robe", "07_Underlayers",
    "08_Leather_Slippers",
)


def retarget_mesh(obj, rig):
    if obj.parent and obj.parent.type == "ARMATURE" and obj.parent != rig:
        world = obj.matrix_world.copy()
        obj.parent = rig
        obj.matrix_world = world
    for modifier in obj.modifiers:
        if modifier.type == "ARMATURE":
            modifier.object = rig
    keys = obj.data.shape_keys
    if not keys or not keys.animation_data:
        return
    for channel in keys.animation_data.drivers:
        for variable in channel.driver.variables:
            for target in variable.targets:
                if target.id and isinstance(target.id, bpy.types.Object) and target.id.type == "ARMATURE":
                    target.id = rig


def append_parts(folder, parts=PARTS):
    scene = bpy.context.scene
    rig = scene.objects.get("Shahrazad_Rig")
    if rig is None or rig.type != "ARMATURE":
        raise RuntimeError("Open a copy of 01_Rig.blend before running this script.")
    missing = [str(folder / (name+".blend")) for name in parts
               if name not in scene.collection.children and not (folder / (name+".blend")).is_file()]
    if missing:
        raise FileNotFoundError("Missing part file(s): "+", ".join(missing))
    for name in parts:
        if name in scene.collection.children:
            continue
        path = folder / (name+".blend")
        existing_armatures = {obj for obj in bpy.data.objects if obj.type == "ARMATURE"}
        with bpy.data.libraries.load(str(path), link=False) as (available, imported):
            if name not in available.collections:
                raise ValueError(f"{path.name} does not contain {name}")
            imported.collections = [name]
        collection = imported.collections[0]
        scene.collection.children.link(collection)
        for obj in collection.all_objects:
            if obj.type == "MESH":
                retarget_mesh(obj, rig)
        for obj in list(bpy.data.objects):
            if obj.type == "ARMATURE" and obj not in existing_armatures:
                bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.view_layer.update()
    return rig


if __name__ == "__main__":
    root = Path(bpy.path.abspath("//"))
    append_parts(root)
    print("Editable Shahrazad modules appended to the shared rig.")
