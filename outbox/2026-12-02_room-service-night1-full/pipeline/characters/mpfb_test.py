import bpy, sys, importlib, addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
def imp(p,k):
    for m in list(sys.modules):
        if m.endswith(p): return getattr(importlib.import_module(m),k)
HumanService=imp("mpfb.services.humanservice","HumanService")
HOP=imp("mpfb.entities.objectproperties","HumanObjectProperties")
TS=imp("mpfb.services.targetservice","TargetService")
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
h=HumanService.create_human()
for k,v in dict(gender=0.0, age=0.55, african=1.0, asian=0.0, caucasian=0.0, muscle=0.6, weight=0.55, height=0.62).items(): HOP.set_value(k,v,entity_reference=h)
TS.reapply_macro_details(h)
print("HUMAN", h.name, len(h.data.vertices), "shape keys", len(h.data.shape_keys.key_blocks) if h.data.shape_keys else 0)
print("MATS", [m.name for m in h.data.materials])
