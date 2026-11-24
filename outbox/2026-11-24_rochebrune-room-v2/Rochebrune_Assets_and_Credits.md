# Rochebrune dining room: assets to download and credits

Everything here is free for a commercial game. Poly Haven files are CC0, so credit is optional. They are listed anyway because it costs one line. Sketchfab files are CC BY 4.0, so the credit is required, and the game credits must name the author, the model title, the source and the licence.

Positions are in Blender meters, Z up, taken from the room file. Godot swaps Y and Z on import, so place things in Blender first and re-export when you can.

## Download list

| # | Asset | Where it goes | Source | Licence | Download |
|---|---|---|---|---|---|
| 1 | WoodenChair_01, Victorian Gothic chair with tracery back, 20K tris | Replaces Henri_head_chair at the head of the table (-0.71, 2.43). It is 2.3 m tall, a throne for a man who wanted one. If it hides too much of the hearth from CAM_Wake_Wide, scale it to about 1.7 m. Re-cover the seat in the crimson velvet material. | polyhaven.com/a/WoodenChair_01 | CC0 | glTF, 2K |
| 2 | ArmChair_01, carved Victorian armchair, 6K tris | West corner by the hall door, about (-2.85, 3.5), turned toward the table. Swap its fabric for "Forest green velvet upholstery". Keeps the walk route clear. | polyhaven.com/a/ArmChair_01 | CC0 | glTF, 2K |
| 3 | ClassicConsole_01, carved Gothic console, 1.5 m wide, 8K tris | Against the north wall under the left painting, about (-1.75, 4.15). Put the mantel candlesticks or a decanter on it. | polyhaven.com/a/ClassicConsole_01 | CC0 | glTF, 2K |
| 4 | Chandelier_01, brass with six fabric shades, 0.8 m wide, 27K tris | Swap for the stand-in chandelier now in the room. Parent it to the empty Light_Chandelier and keep the eight candle lights. | polyhaven.com/a/Chandelier_01 | CC0 | glTF, 2K |
| 5 | brass_vase_01, 0.7 m antique brass floor vase, 21K tris | Floor, west of the entrance, about (-3.05, -4.6), under the foreground sconce. | polyhaven.com/a/brass_vase_01 | CC0 | glTF, 1K is enough |
| 6 | evening_field, dusk HDRI with birch trees | The view through the window and the sky reflections in Godot. In Blender, set it as the World and delete the plane "Blue-hour woodland beyond glass". Rotate it so the birches sit in the window, and lower the strength until it reads as late blue hour. | polyhaven.com/a/evening_field | CC0 | 2K HDR |
| 7 | GothicCabinet_01, 2.4 m carved cabinet, 12K tris (optional) | Replaces the plain box bookcase in the west hall. | polyhaven.com/a/GothicCabinet_01 | CC0 | glTF, 2K |
| 8 | Grandfather Clock, 11.2K tris | Entrance corner, east side, about (3.0, -4.98), facing the table. The player sees it on the way in, and a stopped clock is a free clue if you want one. | sketchfab.com/3d-models/grandfather-clock-cef39f1bd3df43578236f273f273a873 | CC BY 4.0 | glTF |
| 9 | Fancy Victorian Square Picture Frame, 1.6K tris | Replaces the plain walnut frames on both woodland paintings. Scale it to each canvas. A third copy can hold a portrait of Henri on the sideboard or mantel. | sketchfab.com/3d-models/fancy-victorian-square-picture-frame-772e7ca1bdc64a2ea537c2d191ab8918 | CC BY 4.0 | glTF |
| 10 | Eumig Film Projector, Super 8, 24.6K tris (only if the birthday footage is old film) | Would replace the modern projector on the sideboard. Skip it if the takes were shot on the camcorder that sits on the sideboard. | skfb.ly/o6ESx | CC BY 4.0 | blend or fbx |

Budget: the room is about 223K triangles. Items 1 to 9 add about 130K, which Godot handles easily on desktop.

## Sketchfab downloads

Sketchfab needs a free account to download. Choose glTF, or "Autoconverted format (glTF)" when that is the only option. Keep the license.txt that comes in the zip next to the model in your project.

## Things to make yourself

- A portrait of Henri for the third frame. If you make it with ChatGPT, credit it in the game as AI-generated.
- Labels on the binder spine and the tape. Leave them blank in 3D and show the text in the inspection UI, as the room handoff says.

## Not on the list, and why

- The crimson damask armchair on Sketchfab is AI-generated from a photo, so it is left out.
- The Chesterfield V2 chair on Sketchfab is 146K triangles, more than half the room.
- Paid marketplaces (CGTrader, TurboSquid) are out because the brief was free assets.
- The Poly Haven pocket watch would make a good clue, but its page could not be opened to check the author. Check it before you use it.

## Game credits, ready to paste

Paste this into the credits screen. Delete any line for an asset you did not use.

```
ENVIRONMENT ART

Rochebrune dining room
Built for The Second Toast

3D MODELS

"Grandfather Clock" by Lyskilde (@longtail)
Sketchfab, licensed under CC BY 4.0

"Fancy Victorian Square Picture Frame" by Jamie McFarlane
Sketchfab, licensed under CC BY 4.0
Modified: rescaled to fit the paintings

"Eumig Film Projector" by AleixoAlonso
Sketchfab, licensed under CC BY 4.0

From Poly Haven (polyhaven.com), CC0:
Wooden Chair 01 by Jake Mobley
Arm Chair 01, Classic Console 01, Chandelier 01
and Gothic Cabinet 01 by Kirill Sannikov
Brass Vase 01 by Rico Cilliers
Evening Field HDRI by Sergej Majboroda

Licence text: creativecommons.org/licenses/by/4.0
```

## One open question for the existing room

The handoff does not say where the room's own textures (walnut, velvet, plaster, rug, brick) came from. If whoever built the room used outside textures, they need a line in the credits too. Ask the tool or person that made the original file.
