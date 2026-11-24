# Rochebrune dining room: assets in the scene and credits

Version 5 (room) with scenario 1.1. Story roles for each object are in Rochebrune_Story_Objects.md and Story_Object_Bindings_v1.1.csv. Everything below is placed in Rochebrune_Dining_Room.blend and the GLB. Poly Haven files are CC0, so credit is optional but listed anyway. Sketchfab files are CC BY 4.0, so the credit is required: name the author, the title, the source and the licence.

## What is in the room now

| Asset | Where it is | Node name | Source | Licence |
|---|---|---|---|---|
| Chandelier 01, brass with six fabric shades, at 1.25x | Over the table, hung from the ceiling. Six candle lights sit inside the shades. | Light_Chandelier | Poly Haven, Kirill Sannikov | CC0 |
| Arm Chair 01, fabric re-dyed in forest green velvet | West corner by the hall door, turned to the table | Furniture_ArmChair_Green | Poly Haven, Kirill Sannikov | CC0 |
| Classic Console 01 | North wall under the left painting | Furniture_Console_North | Poly Haven, Kirill Sannikov | CC0 |
| Tea Set 01 (teapot, sugar bowl, two cups and saucers) | On the north console | Dressing_ConsoleTea | Poly Haven, author not confirmed | CC0 |
| Gothic Cabinet 01 | West hall, replacing the box bookcase | Furniture_GothicCabinet_Hall | Poly Haven, Kirill Sannikov | CC0 |
| Grandfather Clock | North-east corner beside the window table. The sconce there moved 25 cm toward the window to make room. | Furniture_GrandfatherClock | Sketchfab, Lyskilde | CC BY 4.0 |
| Brass Vase 01 | Floor between the hearth and the window table | Decor_BrassVase | Poly Haven, Rico Cilliers | CC0 |
| Wine Bottles 01 | Back of the sideboard, south end | Dressing_SideboardWine | Poly Haven, author not confirmed | CC0 |
| Brass Goblets | Front of the sideboard, south end | Dressing_SideboardGoblets | Poly Haven, made by Tina (per a Blender Artists post) | CC0 |
| Eumig Film Projector | Sideboard, north end, as part of the family archive Elise digitised. The screening still uses the modern projector. | Prop_ArchiveProjector | Sketchfab, AleixoAlonso | CC BY 4.0 |
| Fancy Victorian Square Picture Frame, with the photo it comes with | West wall above the green armchair, as a De Smet ancestor | Decor_AncestorPortrait | Sketchfab, Jamie McFarlane | CC BY 4.0 |
| Wooden Chair 01, at 0.85x (1.93 m) | Henri's head chair | Henri_head_chair | Poly Haven, Jake Mobley | CC0 |
| Fireplace with animated flame | North wall, replacing the limestone hearth | Furniture_Fireplace, Fire_Flame_A/B/C | Yas | Your own work |
| Chinese Screen Panels | Across the hall doorway, hiding the retake chair | Prop_ServiceScreen | Poly Haven, author to confirm | CC0 |
| Cigarette Case | Window table (Nadia) | Prop_CigaretteCase | Poly Haven, author to confirm | CC0 |
| Binder Notebook, closed copy | North console (Colette's appointment book) | Prop_AppointmentBook | Poly Haven, author to confirm | CC0 |
| Cassette Player | Sideboard, on the correspondence (Louise's message) | Prop_VoicemailTape | Poly Haven, author to confirm | CC0 |
| Vintage Suitcase, one case | By the hall door (Claire's) | Prop_ClaireSuitcase | Poly Haven, author to confirm | CC0 |
| Vintage Binocular | East window sill (the surveyor's) | Prop_SurveyorBinoculars | Poly Haven, author to confirm | CC0 |
| Life Jacket, at 0.85x | Hook by the hall door (Étienne's) | Prop_FloodLifeJacket | Poly Haven, author to confirm | CC0 |
| Camera 01 | Sideboard south end (the photographer's spare) | Prop_PhotographerCamera | Poly Haven, author to confirm | CC0 |
| Vintage Pocket Watch | Hidden at the sideboard (Henri's, now Étienne's) | Prop_PocketWatch | Poly Haven, author to confirm | CC0 |
| Chess Set, at 0.62x | Hidden on the window table (Henri and Nadia) | Prop_ChessSet | Poly Haven, author to confirm | CC0 |
| Evening Field HDRI, cooled toward blue hour | The view through the window and the room's sky light | World | Poly Haven, Sergej Majboroda | CC0 |

Made for this scene: place cards, the correspondence, the price card, the surveyor's tag, the reel tin and key, the memorial program, the ribbon, clock hands at 6:40, the family photograph print (composited from the cast portraits) and its gilt frame, and the projector update screen ("Installing update 3 of 7") on Prop_ProjectionSurface. The blank screen material is still in the file for when the video plays.

The GLB is 71 MB and about 700,000 triangles. Its textures are capped at 1024 px and its fireplace and chess set are lighter copies; the Blender file keeps everything at full size.

## Files that need downloading again

These came through as Poly Haven "522 connection timed out" pages instead of real files.

| File | What it affects now | Fix |
|---|---|---|
| Armchair_01_nor_gl_2k.jpg | The armchair has no normal map, so the fabric folds look flatter up close. | Download again |
| brass_goblet_01_arm_2k.jpg | One goblet uses fixed roughness instead of its wear map. | Download again |
| tea_set_01_arm_2k.jpg | The tea set uses fixed roughness instead of its map. | Download again |

## About the BlendKit zip

blendkit-godot_v0.7.2 is a Godot editor plugin for browsing and importing BlendKit assets. It does not contain a chair. If you download a chair through it, send me the model file. BlendKit assets carry their own licence, so check it on the asset page before the game ships.

## Game credits, ready to paste

```
3D MODELS

"Grandfather Clock" by Lyskilde
sketchfab.com/longtail
Licensed under CC BY 4.0

"Fancy Victorian Square Picture Frame" by Jamie McFarlane
sketchfab.com/jamiemcfarlane
Licensed under CC BY 4.0
Modified: rescaled

"Eumig Film Projector" by AleixoAlonso
sketchfab.com/AleixoAlonso
Licensed under CC BY 4.0

From Poly Haven (polyhaven.com), CC0:
Chandelier 01, Arm Chair 01, Classic Console 01
and Gothic Cabinet 01 by Kirill Sannikov
Brass Vase 01 by Rico Cilliers
Brass Goblets by Tina
Tea Set 01 and Wine Bottles 01
Wooden Chair 01 by Jake Mobley
Chinese Screen Panels, Cigarette Case, Binder Notebook,
Cassette Player, Vintage Suitcase, Vintage Binocular,
Life Jacket, Camera 01, Vintage Pocket Watch and Chess Set
Evening Field HDRI by Sergej Majboroda

Licence text: creativecommons.org/licenses/by/4.0
```

Before shipping, open the Poly Haven page of every asset marked "author to confirm" and add the author's name to the credits.

## Still open

- The room's original textures (walnut, velvet, plaster, rug, brick) have no listed source. If the tool that made the first room used outside textures, they need credits too.
- The ancestor portrait uses the photograph that ships with the frame model. Replace that texture with your own portrait art if you want the face to belong to the story.
