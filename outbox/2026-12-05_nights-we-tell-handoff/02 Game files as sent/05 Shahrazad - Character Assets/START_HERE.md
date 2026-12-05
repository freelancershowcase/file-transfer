# Shahrazad · Blender character kit

Version 0.1 for The Nights We Tell. The Blender files use meters and Z-up. Each part shares the same approximately 1.74 m standing reference and armature. The target game assets are the editable meshes in the Blender files.

## Pick a starting file

| File | What it contains |
| --- | --- |
| `00_Shahrazad_Assembly-Preview.blend` | Fully assembled example, shared armature, material setup and sample seated gesture. |
| `01_Rig.blend` | Shared skeleton for your own assembly. |
| `02_Head_and_Face.blend` | Head, lids, brows, eyes, mouth surfaces and facial shape keys. |
| `03_Body_and_Hands.blend` | Editable torso, neck, arms, palms, five fingers per hand, legs and feet. |
| `04_Loose_Waves.blend` | Full hair with separate crown and waves, with weighted hair motion. |
| `05_Removable_Scarf.blend` | Hood, neckline drape and bound edges with tail bones. |
| `06_Wrap_Robe.blend` | Plum wrap robe, matching sleeves, sash, gold lapel, cuffs and hem. |
| `07_Underlayers.blend` | Tunic, trouser waist and loose trouser legs. |
| `08_Leather_Slippers.blend` | Soles and leather uppers with foot and toe weights. |

The assembly preview is an example. Open any part independently for edits or use the rig-only file to make your own assembly. Packed image textures travel with the Blender files.

## Assemble your own copy in Blender

1. Keep the numbered Blender files and `Append_Shahrazad_Parts.py` in the same directory. Open `01_Rig.blend` and save a copy in that directory under your own name.
2. In the Scripting workspace, open `Append_Shahrazad_Parts.py` in the Text Editor. To pick a subset, edit the `PARTS` tuple at the top. Run the script with **Run Script** or **Alt+P** with the Text Editor active.
3. The script appends your chosen collections as editable local data and reconnects their modifiers and facial drivers to the scene's rig. It skips parts already present. Build in rest pose so the unposed pieces align.
4. To remove the scarf, hide `05_Removable_Scarf` for both viewport and rendering and set `Scarf_Fit` on the rig to **0**. Put it back to **1** with the scarf on. This adjusts the volume of the same loose hairstyle. The face-framing locks stay loose.

## Animate in Blender

The armature uses direct FK controls. Unhide it in the Outliner if needed. The Hands, Face and Costume bone collections expose the finger, eye, hair, scarf and skirt controls. Adjust the skirt hem with its bones during seated moves. Use the assembly preview timeline for an example. Frame 1 is rest, frame 32 is a blink and frame 53 shows the seated speaking gesture.

In Object Properties → Custom Properties on `Shahrazad_Rig`, key the facial sliders from 0 to 1. The relevant shape keys across the separate objects follow each slider. Use the Eye bones for gaze.

| Control | Pronunciation or expression cue |
| --- | --- |
| `Speech_A`, `Speech_E`, `Speech_I` | Open, mid-spread and close-spread vowel poses |
| `Speech_O`, `Speech_U` | Wider and tighter rounded vowel poses |
| `Speech_MBP` | Lips closed for M, B and P |
| `Speech_FV` | Lower lip toward upper teeth |
| `Speech_LTDN` | Open mouth cue for tongue-tip consonants |
| `Speech_SZSh` | Narrow mouth cue for sibilants |
| `Blink_L`, `Blink_R`, `Brows_Up`, `Brows_Knit`, `Smile`, `Thoughtful` | Expression shapes |

These are hand-keyable poses. For the eventual narration, blend between them to match the recorded performance.

## Use in Godot

`Export/Shahrazad-Godot.glb` imports as a rest-pose rig with named mesh nodes, skin weights, packed material textures, and blend shapes. It includes no demo animation tracks. Animate in Blender and export baked animation clips for your Godot project, or animate the shared shape names on the affected MeshInstance3D nodes inside Godot. The Blender Custom Property drivers do not transfer to glTF. If animating directly in Godot, set the same blend-shape value on every affected part.

## Read the references

The Drive **Character Sheets** folder holds the approved concept face and the full-body and hair design sheets. The images in **Previews** are rendered from the actual Blender model. Use them to check how the parts currently fit in 3D.

This is a first-pass rig and sculpt. The mesh simplifies some facial and textile detail compared with the concept. Clothing is bone-weighted and can be adjusted with the costume controls. Check collar, cuffs and hem against your final staging poses. The first pass uses a single-detail export. Runtime optimization and lip sync to the recorded narration are future production work.
