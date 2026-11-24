# Rochebrune dining room

*The Second Toast* takes place in this dining room on the evening of Henri De Smet’s wake. The scene is built in meters, with full geometry around the camera and a walkable route beside the dining table. Crimson velvet, green-painted joinery, walnut, limestone and crystal sit under warm lamp light and cool blue-hour window light.

| File | Use |
|---|---|
| **Rochebrune_Dining_Room.blend** | Editable source. Includes packed material maps, the full lighting rig, named object groups, cameras and collision proxies. Open in Blender 4.3 or later. |
| **Rochebrune_Dining_Room.glb** | Engine import. Includes grouped meshes, material textures, named scene and prop anchors, three cameras, portable lights and simplified collision. |
| **Rochebrune_Crimson_Wake.png** | Render from the playable wide camera. |
| **Rochebrune_Sideboard_Detail.png** | Render from the inspection camera. |

## Layout and staging

The finished room is **6.72 × 9.54 m** with a **3.53 m** ceiling. The entrance faces the dining table and limestone hearth. The projector, green binder, camcorder and tabletop recorder sit on the west sideboard. The east aisle runs beside the window and gives the player a route from the entrance to the hearth. The west passage is modelled as a shallow adjoining hall. The forest beyond the window and the paintings are textured surfaces. The fire is a static sculpted effect.

| Scene element | Find it by name |
|---|---|
| Main dialogue and room view | CAM_Wake_Wide |
| Same angle for both historic takes | CAM_Birthday_Locked |
| Close shot of the clue props | CAM_Sideboard_Inspection |
| Character start and checked path | Walk_Spawn, Walk_Aisle_Waypoint, Walk_Fireplace_Waypoint |
| Story props | Prop_Projector, Prop_Binder, Prop_Camcorder, Prop_TableRecorder, Prop_ProjectionSurface |
| Dialogue and interaction markers | Anchor_Nadia, Anchor_Etienne, Anchor_Binder, Anchor_Tape, Anchor_Projector, Anchor_Screen |

## Swap in your own furniture

1. Find **Furniture_DiningTable**, **Furniture_Sideboard**, **Furniture_WindowConsole** or the individual chair roots. Each pivot is at floor level. The dedicated Replace markers for the table, sideboard and console duplicate their locations for placement.
2. Import your replacement at the same pivot. Match its footprint and height in meters. The installed dining table is 1.45 × 4.42 m and 0.806 m high. The sideboard top is approximately 1.03 m high.
3. Hide or remove the old visual mesh. Adjust the separate collision proxy below its furniture root to match the replacement. Move **Dressing_Tabletop** or the separate story props if the new surface is higher, lower or narrower.
4. Preserve the east aisle and check the route again with the game character’s collision shape. This layout uses a **0.29 m radius** and **1.76 m height** for its clearance check.

## Bring it into Godot

Import the GLB and instance its imported scene. Attach your controller at **Walk_Spawn** and wire the evidence interactions to the named anchors. Use the scene’s simplified collision for the floor, walls and main furniture. The imported scene has portable lights. The Blender file is the reference for film lighting, including its area lights, color grade and material sheen.

The game’s controller, UI, and evidence text are separate from the environment. Keep the paper clues legible in the inspection UI and use the 3D objects as interaction points.

The Godot 4.7.2 import check found 27 static collision bodies. It sampled the entrance-to-hearth route at 50 positions with the player-size capsule and checked for floor support and overlap at each sample. It also checked the named furniture, prop, camera and walk nodes. The GLB packs 31 material images and contains about 215,000 triangles. The Blender file includes all texture maps used by its materials.
