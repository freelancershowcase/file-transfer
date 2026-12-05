# The Nights We Tell: handoff for the next round

Written 5 December 2026. This folder holds the current Shahrazad build, every texture and model you sent, the original game files, and the instructions for ChatGPT to carry on.

Paste section 6 into ChatGPT first. It points to everything else.

## 1. What is in this folder

```
00 HANDOFF - read first.md        this file
01 Shahrazad current build/
   Shahrazad_v02_fixed_PREVIEWED.blend     the version in the preview sheets (rig + all parts in one file)
   Shahrazad_v02_fixed_PREVIEWED.glb       same build exported for Godot
   Shahrazad_v02_robe-cloth-sim_NO-SHAWL_WIP.blend   robe drape simulated, shawl removed, not finished
   previews/                               sheet vs render comparisons, before/after
   scripts/                                the Blender Python that made every change (re-runnable)
02 Game files as sent/            your 2026-12-05 game development folder, unchanged
03 New textures and models as sent/   your 3d-stuff folder, unchanged
04 Credits and licences.md
```

## 2. Shahrazad: where she is now

### Changes in the previewed build

- Head scaled to 90% around the neck so she reads about 7.5 heads tall like the sheet. Rig bones, eyes, hair and hood moved with it; face shape keys still work.
- Hands scaled to 92% around the wrist for the same reason.
- Robe skirt flares from a high waist (z 1.16 m) into an A-line with folds. Bell sleeves are wider at the cuff.
- New waist tie and two short tie ends (`Robe | waist tie`, `Robe | waist tie ends`).
- Gold lapel bands rebuilt wider (4.6 cm) and laid on the outer robe layer, running from behind the neck towards the tie.
- Slippers rebuilt as low flats sized to the foot. `Slipper heel counter.L/R` were removed; the vamp now includes the heel.
- Old scarf replaced with a procedural cowl, back drape and hanging end. This is the part you called awful, and it is being redone (see 2.3).
- Duplicate materials merged (`Robe | smoked plum.001`, `Brocade old gold.001`, `Skin | warm olive.001`).
- Colours moved towards the sheet: robe brown-plum, trousers charcoal plum, slippers walnut, skin warm olive.

### Defects still open

| Area | What is wrong | Fix |
| --- | --- | --- |
| Shawl | Reads as stacked puffy rolls with a shelf edge on the shoulders; small gap on her right shoulder; back drape short and blocky | Rebuild with cloth simulation, recipe in 2.3 |
| Robe drape | Skirt is a sculpted cone, so it looks stiff | Cloth simulation, recipe in 2.4. The WIP file already has this done |
| Belly bulge | In the WIP file a bulge shows under the tie at the front | In `scripts/fixlib.py` the flare now starts below z 1.0. Re-run stage A then B |
| Robe hem | Gold specks show where the hem piping meets the skirt | Hide `Wrap | embroidered hem` or push it 3 mm outward after the drape |
| Hands | Fingers spread stiffly | Add a relaxed preview pose (curl each finger 10 to 15 degrees). Keep the rest pose for rigging |
| Brows | A little thinner than the sheet | Darken and widen them in the face texture; do not change the mesh |
| Fabric surfaces | Robe pattern and scarf weave are placeholders | Use the new textures, table in 2.2 |

### 2.2 Which new texture goes where

All tints are multiply values applied in linear colour, measured against the sheet.

| Part | Texture | Tint (R, G, B) | Scale |
| --- | --- | --- | --- |
| Shawl | Fabric016 (ambientCG), Color + NormalGL + Roughness | 0.95, 1.20, 0.80 | 1 tile = 28 cm of fabric |
| Robe and sleeves | floral_jacquard (Poly Haven), diff + nor_gl + arm (roughness is the green channel) | 1.22, 0.60, 0.54 | UV scale 0.45 on the existing robe UVs |
| Slipper leather | leather_red_03, coll1 + nor_gl + rough | 1.04, 2.60, 3.00 | 1.0 |
| Gold trims | keep the existing brocade textures; Metal042A works for metal fittings only | none | |

Target colours from the full-body sheet (sRGB): robe 72, 49, 50. Scarf 100, 43, 36. Trousers 58, 41, 38. Slippers 96, 62, 48. Skin 185, 115, 83.

### 2.3 Shawl recipe (cloth simulation)

A real shawl is about 200 × 70 cm. The sheet shows it worn as a hood with the length wrapped round the neck into heavy folds. Build it as two cloth pieces in collection `05_Removable_Scarf`:

1. Hood and back fall. A grid of about 42 × 56 points shaped as a dome 2 to 3 cm outside the hair (hair top is z 1.694, width x ±0.132, back y 0.144), with 36 cm extra hanging straight down the back. Pin the front edge row across the middle 70% so it frames the forehead. Collide with head, ears, all `Loose waves` parts, body, robe, sleeves, collar and lapels. Cloth settings that behaved: mass 0.25, tension 25, bending 0.8, air 2, quality 8, collision distance 5 mm, collider outer thickness 7 mm. About 45 frames.
2. Wrapped loop. A closed tube 40 cm tall started round the hooded head, then dropped so it catches on the shoulders and folds. Self collision on. Mass 0.3, tension 25, bending 1.5. This step is slow: self collision ran past 40 minutes on a 2-core machine, so give it a faster computer or lower the grid to about 60 × 18.
3. After applying the sims: Solidify 7 mm, smooth shading, Fabric016 material, weights from `scarf_weight()` in `fixlib.py`, Armature modifier on `Shahrazad_Rig`.
4. Keep `Scarf_Fit` on the rig at 1.0 while simulating so the hair is in its flattened state.

### 2.4 Robe drape recipe

Simulate only `Robe | wrap bodice and skirt` (10,100 points). Pin everything above z 1.14, fading to free at z 0.90. Bind `outer wrap panel`, `wrap selvedge`, `hem piping`, `embroidered hem` and `waist tie ends` to the skirt with Surface Deform before simulating, with the robe Solidify switched off while binding.

Do not use the real legs or trousers as colliders. The leg tops sit inside the robe at the hips and the simulation explodes. Use two plain cylinders instead (radius 8.5 cm, centred at x ±0.095, from z 0.11 to 0.83). Settings that worked: mass 0.3, tension 40, bending 6, shear 12, air 3, quality 10, 35 frames.

### 2.5 Rules to keep the rig working

- Keep collection names `02_Head_and_Face` to `08_Leather_Slippers` and the rig name `Shahrazad_Rig`.
- Every new mesh needs an Armature modifier first in the stack and vertex groups named after rig bones.
- Shape keys on the head and hair: move every key block by the same offset as the basis, never the basis alone.
- Godot export: glTF binary, Y up, apply modifiers, skins and morphs on, no animation.

## 3. Dunyazad and Shahryar: what the approved stills show

Both appear in the three approved chamber stills (`02 Game files as sent/06 Storytelling Chamber - Blender Environment/03 Approved Stills`). Use those stills as the reference image in each prompt.

Dunyazad. Shahrazad's younger sister, a young woman of about 18 with a softer, rounder face. Dark wavy hair, mostly hidden. Deep indigo shawl worn as a hood, dark blue robe. She sits hugging her knees on a floor cushion and listens.

Shahryar. Mid-thirties king. Broad shoulders, short dark curly hair, full trimmed dark beard, heavy brows. Deep aubergine robe with gold embroidered trim over a cream inner tunic. Reclines on the walnut daybed against a gold bolster. Brown leather slippers on the floor.

## 4. Storytelling chamber: defects I found

I compared the three Blender renders in `02 Blender Renders` with the matching approved stills.

| Area | Approved still | Current render | Fix |
| --- | --- | --- | --- |
| Lighting | Warm evening light, sun patches through the lattice on the floor, lamps glowing | Flat beige light, no sun pattern, weak lamps | Warm sun (about 3200 K) through the window with the lattice casting shadows; raise lantern and wick lamp emission; darker room fill |
| Walls | Smooth warm plaster, blue painted frieze band under the ceiling | Grainy, sandpaper look; frieze faint | white_plaster_02 tinted warm (multiply about 1.05, 0.88, 0.70), lower bump; repaint the frieze stronger |
| Floor | Large polished limestone tiles with soft reflections | Grainy small tiles, matte | Larger tiles, roughness about 0.35, keep limestone colour |
| Ceiling | Dark walnut beams with painted ornament | Light ceiling, a visible gap above the doorway in the wide shot | Close the gap; beams with wood_trunk_wall or old_wooden_floor_02, darkened |
| Doorway (wide shot) | Rounded arch, carved and painted frame panels | Pointed arch, plain thick wood | Rebuild the arch rounded; use wooden_gate for the leaves |
| Doors (reverse shot) | Rectangular double doors, plain wood, ring handles | Pointed-arch carved doors | Match the reverse still or decide one door design for both views |
| Rug | Deep indigo with a patterned border | Light blue-teal with a centre medallion | Darken to indigo. The Persian Malayer carpet (red) fits as a second rug under the daybed or by the chests |
| Book stand | Carved walnut X-frame folding stand | Plain stand; in the reverse shot the book tilts the wrong way | Rebuild as an X-frame rehal; fix the book's rotation |
| Daybed | Tall carved back, deep plum mattress | Low stepped back, plain | Taller carved back panel; wooden_panels texture; plum mattress |
| Bolster and cushions | Large gold brocade bolster with tassel; patterned plum and indigo cushions with tassels | Small plain bolster; plain pink cushions | Scale the bolster up, add tassels; apply jacquard fabric recoloured |
| Window backdrop | Pink-violet dusk sky with cypress silhouettes | Flat pale backdrop | Paint or texture the backdrop to the still |
| Furniture wood | Rich walnut with carving | Plain, procedural | wooden_panels on chests, bookcase, daybed and table |

New props: the `Breads` model (round loaves on wooden racks) can replace the flatbread on the tray or sit on a chest; it fits the food theme of the room. There was no fruit basket in the package. The kitchen model is a modern fitted kitchen and does not fit this room. `Hair.blend` is a complete long hair model; keep it for Dunyazad if her hood ever comes off.

## 5. Image prompts for ChatGPT

Attach the matching reference image to each prompt. Ask for one image per prompt.

### 5.1 Dunyazad full-body turnaround

Attach: `Shahrazad-Full-Body-Turnaround.png` (for layout and style) and `Approved-Gameplay.png` (for Dunyazad herself).

> Character turnaround sheet in exactly the same style, lighting, camera height and layout as the attached Shahrazad full-body turnaround: four full-body views in a row, labelled FRONT, PROFILE, BACK, THREE-QUARTER in the same small serif capitals, plain warm grey background, soft studio light, stylised 3D animated-film rendering. The character is Dunyazad, the younger sister of Shahrazad, as she appears in the second attached image: a young woman of about 18, slightly shorter and slimmer than Shahrazad, softer rounder face, large dark brown eyes, dark wavy hair mostly covered. She wears a deep indigo wool shawl worn as a hood and wrapped once round the neck, a dark blue ankle-length robe with a narrow muted gold border at the neckline and cuffs, loose dark trousers and plain dark leather flat slippers. Standing in a relaxed A-pose with arms slightly away from the body so the sleeves are readable. Same proportions system as Shahrazad. No props, no text other than the four labels.

### 5.2 Dunyazad head turnaround

Attach: `Shahrazad-Head-Turnaround-v01.png` and `Approved-Gameplay.png`.

> Head and shoulders turnaround in the same style and six-panel layout as the attached Shahrazad head sheet: FRONT, LEFT 3/4, LEFT PROFILE on the top row, RIGHT 3/4, RIGHT PROFILE, BACK on the bottom row, same labels and background. The character is Dunyazad from the second image: young woman of about 18, softer rounder face than Shahrazad, dark brown eyes, dark wavy hair framing the face inside a deep indigo knitted wool hood that wraps round the neck in heavy natural folds, dark blue robe neckline with a narrow muted gold band. Calm attentive expression, mouth closed.

### 5.3 Shahryar full-body turnaround

Attach: `Shahrazad-Full-Body-Turnaround.png` and `Approved-Doorway.png`.

> Character turnaround sheet in exactly the same style, lighting and layout as the attached Shahrazad full-body turnaround: FRONT, PROFILE, BACK, THREE-QUARTER, same labels, same grey background, stylised 3D animated-film rendering. The character is King Shahryar as he appears reclining on the daybed in the second image, shown standing: a man in his mid-thirties, about 1.85 m, broad shoulders, short dark curly hair, full trimmed dark beard, heavy dark brows, deep-set brown eyes. He wears a long deep aubergine wool robe open at the front with a wide gold embroidered band down both front edges and at the cuffs, a cream linen inner tunic, a dark sash, loose dark trousers and brown leather slippers. No crown, no jewellery except one gold ring. Relaxed A-pose. No props.

### 5.4 Shahryar head turnaround

Attach: `Shahrazad-Head-Turnaround-v01.png` and `Approved-Reverse.png`.

> Head and shoulders turnaround in the same six-panel layout, labels, background and style as the attached Shahrazad head sheet. The character is King Shahryar: mid-thirties, short dark curly hair, full trimmed dark beard, heavy brows, tired watchful eyes, strong nose. Deep aubergine robe collar with a wide gold embroidered band, cream inner tunic at the neck. Neutral expression, mouth closed.

### 5.5 Shahrazad shawl reference (to guide the 3D fix)

Attach: `Shahrazad-Head-Turnaround-v01.png`.

> Photographic-style reference of a real deep madder-red chunky knitted wool shawl, about 200 by 70 cm, worn exactly as in the attached sheet: draped over the head as a hood, both ends wrapped once round the neck so the fabric falls in three heavy rounded folds over the shoulders and chest, the back panel falling to the shoulder blades. Show it on a plain grey mannequin from front, side and back. Natural fabric weight, soft creases, no stiff shelf edges.

## 6. Prompt to paste into ChatGPT

> I'm building a narrative game in Godot called The Nights We Tell. This folder has my character and environment files. Read `00 HANDOFF - read first.md` in full before doing anything.
>
> Tasks, in this order:
> 1. Shahrazad. Open `01 Shahrazad current build/Shahrazad_v02_robe-cloth-sim_NO-SHAWL_WIP.blend`. Rebuild the shawl with cloth simulation following section 2.3, apply the textures in section 2.2, and fix the open defects in section 2. Match `02 Game files as sent/05 Shahrazad - Character Assets/02 Character Sheets` as closely as possible. Do not change her face. Keep every rule in 2.5. Render the four full-body views and six head views on a grey background next to the sheets, and show me before exporting anything.
> 2. Generate the four turnaround sheets in section 5 (5.1 to 5.4), one image each, using the attached reference images.
> 3. Storytelling chamber. Open `02 Game files as sent/06 Storytelling Chamber - Blender Environment/Storytelling-Chamber.blend` and fix each row of the table in section 4 using the textures in `03 New textures and models as sent`. Render frames 1 to 3 next to the approved stills and show me before saving.
>
> Credit the CC-BY models as listed in `04 Credits and licences.md`. Tell me plainly if a step can't be done in your environment, and what you need from me.

## 7. Re-running my scripts

Blender 4.5 Python (`bpy`). Run in order, each reads the previous file:

1. `stageA.py`: every fix except the drape and shawl, removes the old scarf.
2. `stageB.py -- 35`: robe cloth simulation.
3. `stageC.py -- <in.blend> <out.blend> 45 50`: shawl simulation (slow, see 2.3).
4. `stageD.py -- <in.blend> <out.blend>`: new textures.
5. `b_render.py -- <file.blend> <outdir> eevee body 16 front,profile,back,threeq`: preview renders.

Paths at the top of each script point at `/home/claude/...`; change them to your folders.
