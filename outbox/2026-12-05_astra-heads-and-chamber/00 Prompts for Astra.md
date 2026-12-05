# The Nights We Tell: work for Astra

Three jobs, in this order. Paste the shared rules first, then one job at a time. Show renders before saving final files.

Everything Astra needs is in this folder:

```
Shahrazad-v04b.blend        current Shahrazad: Ara 3D Gen body, her stylised head, kaftan, hood and wrap
bodies/                     generator bodies for Dunyazad (162 cm) and Shahryar (183 cm), rigged, A-pose
references/                 all turnaround sheets, the approved chamber stills, the chamber v04 renders
scripts/graft.py            how Shahrazad's head was put on her generator body (reference)
scripts/garments_v04.py     how her kaftan and shawl were built (reference, Claude keeps doing garments)
```

## Shared rules (paste first)

> I'm making a narrative game in Godot called The Nights We Tell, in a stylised animated-film look. Characters are built in Blender 4.5 on bodies from Ara 3D Gen (MakeHuman CC0 base) with its game rig. Bone names follow Mixamo: Hips, Spine, Spine1, Spine2, Neck, Head, Jaw, LeftEye, RightEye, LeftShoulder, LeftArm and so on.
>
> Rules for every file:
> 1. Faces face -Y, Z is up, metres. Do not move, rename or re-pose any bone.
> 2. Head parts are separate objects with an Armature modifier first in the stack, parented to the rig, weighted to Head (and Jaw, LeftEye, RightEye where they move).
> 3. Keep the face controls working. The rig carries custom properties Blink_L, Blink_R, Brows_Up, Brows_Knit, Smile, Thoughtful, Speech_A, Speech_E, Speech_I, Speech_O, Speech_U, Speech_MBP, Speech_FV, Speech_LTDN, Speech_SZSh and Scarf_Fit. Shape keys with those names on the head, lashes, mouth and teeth are driven by them. When you reshape a face, change the basis and every shape key by the same offset so expressions still work.
> 4. Skin tone of the new head must match the generator body at the neck. No visible seam at the neck in a front or side view.
> 5. Render front, three-quarter and profile on a plain warm grey background next to the matching sheet, and show me before saving.
> 6. Save as a new file, never over the source. Pack all textures.
> 7. Tell me plainly if something can't be done in your environment.

## Job 1: Dunyazad's head

> Open `Shahrazad-v04b.blend`. Duplicate the head parts in collections `02_Head_and_Face` and `04_Loose_Waves` (head sculpt, eyes, lashes, ears, mouth, teeth, hair, temple curls) into a new scene, then reshape them into Dunyazad from `references/Dunyazad-head-v01.png` and `references/Dunyazad-body-v01.png`.
>
> Dunyazad is Shahrazad's younger sister, a young woman of about 18. Compared with Shahrazad: rounder, softer cheeks, a slightly shorter and softer jaw, a little larger eyes, fuller brows, a smaller nose, the same dark brown eyes and the same skin family. Her dark wavy hair frames her face and is mostly hidden by an indigo hood. Match the sheet's face from all six head views.
>
> Then put the head on `bodies/Dunyazad_body.glb`: delete the generator's own head above the neck, scale and place the new head so chin and crown line up with where the generator's head was, blend the neck edge onto the head, rebind the parts to the generator rig as in rule 2, and copy the face-control properties and drivers onto the new rig as in rule 3. `scripts/graft.py` does this for Shahrazad and shows the steps. Do not make clothes or the hood; I build those.
>
> Save as `Dunyazad-v01-head-on-body.blend`. Render her head front, left three-quarter, left profile and back, and the full body front, next to her sheets.

## Job 2: Shahryar's head

> Same method as Job 1, for King Shahryar from `references/Shahryar-head-v01.png` and `references/Shahryar-body-v01.png`, on `bodies/Shahryar_body.glb`.
>
> Start from Shahrazad's stylised head so the three characters share one style, then make it male and mid-thirties: broader jaw and chin, heavier straight brows, deep-set tired brown eyes, a strong straight nose, slightly thinner lips, an Adam's apple at the neck. Add as separate meshes:
> - short dark curly hair swept back, as in all six views of the sheet, with the curls' volume at the crown and the back
> - a full, trimmed dark beard and moustache that follow the jaw line, with a clean cheek line
> Weight hair to Head, and the beard to Head and Jaw so it moves when he speaks. Keep the face controls working.
>
> Save as `Shahryar-v01-head-on-body.blend` and render the same views next to his sheets.

## Job 3: Storytelling chamber v05

> Open your `Storytelling-Chamber-v04-review.blend`. Compare `references/Chamber-v04-render-*.png` with `references/Approved-*.png` and fix these, in order:
> 1. Doorway shot: the open door leaves fill the foreground as dark slabs. Swing them flat against the inside walls, frame the arch like the approved still (rounded arch, carved and painted frame panels), and narrow the lens so the room is not stretched.
> 2. Lighting: warm low evening sun through the lattice window, casting the star pattern across the floor; brighter wall lanterns and wick lamp with a warm glow; slightly darker corners. Match the warmth of the approved stills.
> 3. Floor: polished limestone with soft reflections of the lamps and window, as in the approved doorway still.
> 4. Daybed: replace the stepped back with a low carved back panel with small arches, as in the approved stills; mattress and cushions deep plum, not grey.
> 5. Floor cushions: patterned plum and indigo jacquard with tassels instead of plain pink.
> 6. Bookcase: rounded arch top.
> 7. Reverse shot: one plain rectangular double door with ring handles centred on the wall, as in the approved reverse still. Fix the book stand there, the book sits tilted and upside down.
> 8. Keep the indigo rug, the walls, the frieze, the food tray, the X-frame book stand and the niche lamps as they are.
>
> Render frames 1 to 3 at 1280 by 720 with denoising on, next to the approved stills, and show me before saving `Storytelling-Chamber-v05.blend`.

## Credits

Ara 3D Gen bodies: MakeHuman CC0 data, no attribution required; chair animations from the CMU Graphics Lab Motion Capture Database. Textures: Poly Haven and ambientCG, CC0. Persian Malayer Carpet by mfb64 and Hair Cards by POLYTRICITY are CC-BY 4.0 and need a credit line if used.
