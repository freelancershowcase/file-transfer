import bpy, sys, addon_utils
r=bpy.ops.extensions.package_install_files(filepath="/home/claude/mpfb.zip", repo="user_default", enable_on_install=True)
print("INSTALL", r)
print("MODS", [m for m in sys.modules if m.endswith('mpfb')][:3])
bpy.ops.wm.save_userpref()
