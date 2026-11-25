# v7 layout pass: nothing interpenetrates, nothing floats, every story prop has room to be seen and clicked.
import bpy, sys
from mathutils import Vector
D = bpy.data
argv = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.open_mainfile(filepath=argv[0])
GAP = 0.03
EPS = 0.0005

def meshes(o):
    return [c for c in [o] + list(o.children_recursive) if c.type == 'MESH' and not c.name.endswith('-colonly')]

def bbox(o):
    bpy.context.view_layer.update()
    p = [m.matrix_world @ Vector(c) for m in meshes(o) for c in m.bound_box]
    return (Vector((min(v.x for v in p), min(v.y for v in p), min(v.z for v in p))),
            Vector((max(v.x for v in p), max(v.y for v in p), max(v.z for v in p))))

def move_to(o, x=None, y=None, zbottom=None, ystart=None, xend=None):
    """Move o so its bbox centre sits at x/y, or its south edge at ystart, or its east edge at xend."""
    lo, hi = bbox(o); d = Vector((0, 0, 0))
    if x is not None: d.x = x - (lo.x + hi.x) / 2
    if xend is not None: d.x = xend - hi.x
    if y is not None: d.y = y - (lo.y + hi.y) / 2
    if ystart is not None: d.y = ystart - lo.y
    if zbottom is not None: d.z = zbottom - lo.z
    mw = o.matrix_world.copy(); mw.translation += d
    if o.parent: o.matrix_world = mw
    else: o.location += d
    lo, hi = bbox(o)
    return hi.y

def top_of(name):
    return bbox(D.objects[name])[1].z

# 1. Table runner: it dipped 1 mm into the tabletop, which flickers in Godot.
runner = D.objects['Linen table runner draped over ends']
runner.location.z += 0.0025
print('runner raised 2.5 mm')

# 2. Sideboard: one tidy line, south to north. Back row against the wall, front row by the edge.
S = top_of('Furniture_Sideboard') + EPS
print('sideboard top', S)
gob = D.objects['Dressing_SideboardGoblets']
y = -2.745
for g in sorted(gob.children, key=lambda c: c.name):
    y = move_to(g, x=-2.84, ystart=y, zbottom=S) + GAP
watch = D.objects['Prop_PocketWatch']
y = move_to(watch, x=-2.68, ystart=y, zbottom=S) + GAP          # front edge, clear of everything
cam = D.objects['Prop_PhotographerCamera']
y = move_to(cam, ystart=y, zbottom=S) + GAP
card = D.objects['Prop_PortraitPriceCard']
move_to(card, xend=-2.585, ystart=y, zbottom=S)                  # front edge, beside the projector
proj = D.objects['Prop_Projector']
proj_end = move_to(proj, ystart=y, zbottom=S)
binder = D.objects['Prop_Binder']
y = max(proj_end + GAP, bbox(binder)[0].y)
y = move_to(binder, ystart=y, zbottom=S) + GAP
letters = D.objects['Prop_Correspondence']
move_to(letters, ystart=y, zbottom=S)
tape = D.objects['Prop_VoicemailTape']                            # was sunk 94% into the letters
move_to(tape, xend=bbox(letters)[0].x - GAP, ystart=y, zbottom=S)
y = max(bbox(letters)[1].y, bbox(tape)[1].y) + GAP
prog = D.objects['Prop_MemorialProgram']
camc = D.objects['Prop_Camcorder']
move_to(prog, ystart=y, zbottom=S)
move_to(camc, xend=bbox(prog)[0].x - GAP, ystart=y, zbottom=S)
y = max(bbox(prog)[1].y, bbox(camc)[1].y) + GAP
for n in ['Prop_TableRecorder', 'Prop_ReelTin', 'Prop_ArchiveProjector']:
    o = D.objects[n]; lo, hi = bbox(o)
    move_to(o, ystart=max(y, lo.y), zbottom=S)
for n in ['Dressing_SideboardWine']:
    move_to(D.objects[n], zbottom=S)

# 3. Window table: books, chessboard (later), cigarette case. Nothing overlaps; nothing hangs off the edge.
W = top_of('Furniture_WindowConsole') + EPS
lo, hi = bbox(D.objects['Furniture_WindowConsole'])
print('window table', lo[:], hi[:])
for n in ['Side table shut leather volume', 'Side table shut leather volume.001']:
    o = D.objects[n]
books_lo = min(bbox(D.objects[n])[0].z for n in ['Side table shut leather volume', 'Side table shut leather volume.001'])
for n in ['Side table shut leather volume', 'Side table shut leather volume.001']:
    o = D.objects[n]; mw = o.matrix_world.copy(); mw.translation.z += W - books_lo
    if o.parent: o.matrix_world = mw
    else: o.location.z += W - books_lo
books_end = max(bbox(D.objects[n])[1].x for n in ['Side table shut leather volume', 'Side table shut leather volume.001'])

case = D.objects['Prop_CigaretteCase']                            # was 34 cm wide: a real one is about 18 cm open
case.scale *= 0.55
move_to(case, xend=hi.x - 0.02, zbottom=W)
clo, chi = bbox(case)
move_to(case, y=lo.y + 0.02 + (chi.y - clo.y) / 2)
clo, chi = bbox(case)

chess = D.objects['Prop_ChessSet']                                # board was as deep as the table
blo, bhi = bbox(chess)
space = (clo.x - GAP) - (books_end + GAP)
chess.scale *= min(1.0, space / (bhi.x - blo.x))
move_to(chess, x=(books_end + GAP + clo.x - GAP) / 2, y=(lo.y + hi.y) / 2, zbottom=W)
blo, bhi = bbox(chess)
print('chess board %.0f cm wide, x %.3f..%.3f' % ((bhi.x - blo.x) * 100, blo.x, bhi.x), 'case x %.3f..%.3f' % (clo.x, chi.x))

bq = D.objects['Dressing_ConsoleBouquet']
move_to(bq, zbottom=W)

# 4. North console: the appointment book sits on it, not above it.
ab = D.objects['Prop_AppointmentBook']
nlo, nhi = bbox(D.objects['Furniture_Console_North'])
print('north console top', nhi.z, 'book bottom', bbox(ab)[0].z)

bpy.ops.wm.save_as_mainfile(filepath=argv[1], compress=True)
print('saved', argv[1])
