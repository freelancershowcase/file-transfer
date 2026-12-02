import bpy, sys
sys.path.insert(0,'/home/claude/rs-blend'); import room_service_food_controls as ui
try: ui.register(); print('register OK on empty file')
except Exception as e: print('BUG register on empty file:', type(e).__name__, e)
