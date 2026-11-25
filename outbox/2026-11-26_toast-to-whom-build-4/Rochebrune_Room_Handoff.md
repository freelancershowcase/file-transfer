# Rochebrune dining room, version 5

*The Second Toast* takes place in this dining room on the evening of Henri De Smet's wake. Version 2 fixes the bugs found in version 1 and relights the room: warm candle and wall light at the table, cool blue-hour light from the window. The scene is still built in meters with the same names, anchors and collision.

| File | Use |
|---|---|
| Rochebrune_Dining_Room.blend | Editable source. Open in Blender 5.3 or later (it was saved in 5.3, so older versions may refuse it). Textures are packed. |
| Rochebrune_Dining_Room.glb | Engine import, 31 MB. Same node structure as version 1, plus the new furniture, the chandelier and one new game light. |
| Rochebrune_Crimson_Wake.png | Render from CAM_Wake_Wide. |
| Rochebrune_Sideboard_Detail.png | Render from CAM_Sideboard_Inspection. |
| Rochebrune_Birthday_Locked.png | Render from CAM_Birthday_Locked. |
| Rochebrune_Assets_and_Credits.md | Every asset in the room, where it is, and the credits text. |
| evening_field_2k.hdr | The sky for Godot's WorldEnvironment. |
| fire/ | fire.gdshader, flame.png and flame_noise.png for the animated flames. |
| Footage/ | Birthday footage v02: both takes as MP4 and OGV, plus the two locked plates. |
| Scenario/ | Scenario 1.1 (md and docx), its change list, Story_Object_Bindings_v1.1.csv and Rochebrune_Story_Objects.md. |

## Version 5: story objects, new fireplace, scenario 1.1

Every story object from scenario 1.1 is in the room or waits as a hidden node at its spawn point. Rochebrune_Story_Objects.md says what each one means. Story_Object_Bindings_v1.1.csv lists node names and unlocks.

What is new:
- Henri's head chair is Poly Haven's Wooden Chair 01 (1.93 m), at the head of the table.
- Yas's fireplace replaces the limestone hearth. The three flame planes stay separate nodes (Fire_Flame_A, Fire_Flame_B, Fire_Flame_C). In Godot, give each one a ShaderMaterial with fire.gdshader, set flame_texture to flame.png and noise_texture to flame_noise.png, and set seed to 0.0, 3.1 and 7.4. The GLB copy of the fireplace is lighter (40% of its triangles). The Blender file keeps the full model.
- Story nodes carry their data as glTF extras, which Godot imports as node metadata: story_id, owner, state, unlock, start_hidden, clickable and note. Read these to wire the clicks. Hide every node where start_hidden is true when the scene loads.
- Hidden nodes: Prop_PocketWatch (sideboard) and Prop_ChessSet (window table). Before the chess set appears, move Dressing_ConsoleBouquet to Mark_BouquetMoved while it is off screen, never on camera. Mark_BouquetGap (an empty on the window table) becomes clickable after that, so the player can notice the bouquet is gone.
- The grandfather clock reads 6:40. The family photograph (Decor_FamilyPhotograph) hangs right of the hearth.
- Birthday footage v02 is in Footage/. Same audio, captions and timing as v01, rebuilt on the new room. The approved take shows Nadia's chair and place card under Étienne.

## Version 3: furnished

The room now has the downloaded assets placed, the window shows the Poly Haven evening_field sky, and the screen shows the projector update the priest is waiting for. Rochebrune_Assets_and_Credits.md lists every asset, its node name, its position and its credit.

New named nodes for the game: Furniture_ArmChair_Green, Furniture_Console_North, Furniture_GothicCabinet_Hall, Furniture_GrandfatherClock, Decor_BrassVase, Decor_AncestorPortrait, Prop_ArchiveProjector, Dressing_ConsoleTea, Dressing_SideboardWine, Dressing_SideboardGoblets. Each piece of furniture has its own -colonly collision box (32 in total now). The place cards are part of Dressing_Tabletop_Mesh.

Changes that affect the game:
- Room_WindowView is gone. The window now shows the world sky, so in Godot add a WorldEnvironment with evening_field_2k.hdr as the sky or the window will look empty.
- Chandelier_Mount is gone. Light_Chandelier now pivots at the ceiling.
- Prop_ProjectionSurface uses the material "Projector update screen". Replace it with the video when the toast plays.
- The sconce north of the window moved 25 cm toward the window.

## Version 2 changes

| Problem in version 1 | Fix |
|---|---|
| The ceiling used the limestone texture tiled every meter, so it looked water-stained. | Painted lime plaster with a soft tonal variation and a fine bump. |
| The walnut texture repeated every 1.6 m, so the grain on the sideboard and table looked huge. | Grain repeats three times tighter. Polished walnut has a thin clear coat. |
| Denoising was off, so renders were grainy. | Denoising on, 128 samples, adaptive. |
| Brass and silver were half metal and the silver was yellow. Crystal glass was yellow. Plates were beige. | Real metal values, neutral silver, clear crystal, ivory porcelain. |
| No chandelier over a 4.4 m dining table. The warm light on the table came from invisible lamps. | A Flemish-style brass chandelier with eight candle lights in crimson shades. Two invisible fill lights removed or turned down. |
| The window light hit the ceiling and the glass was saturated blue. | The window light is aimed down at the floor and table, cooler and less saturated. Glass is near clear. |
| The view outside was a flat picture of stick trees. | Blurred and darkened so it reads as rain and dusk out of focus. Replace it with the Poly Haven HDRI in the asset list for a real view. |
| The projection screen clipped to pure white. | Matte grey screen fabric. |
| The fire flames clipped to white because two fire lights sat a few centimetres away and the flames reflected them. | Flames no longer reflect light and glow a deeper orange. The cone shapes are still the static sculpted fire, so use a particle fire in Godot. |
| Glass rims rendered black because light ran out of bounces inside the glass. | More transmission bounces. |
| The binder read as a green box. | Brass label holder on the spine and three index tabs at the back. |
| Henri's chair was named with a curly apostrophe (’), which is easy to mistype in code. | Renamed Henri_head_chair and Collision_Henri_head_chair-colonly. Update any script that used the old name. |
| Anchor_Camille_Entry existed but was not listed. | Listed below. |

## Layout and staging

The room is 6.72 × 9.54 m with a 3.53 m ceiling. The entrance faces the table and the limestone hearth. The projector, green binder, camcorder and tabletop recorder sit on the west sideboard. The east aisle runs beside the window from the entrance to the hearth. The chandelier hangs over the middle of the table with its lowest point about 2.5 m above the floor.

| Scene element | Find it by name |
|---|---|
| Main dialogue and room view | CAM_Wake_Wide |
| Same angle for both historic takes | CAM_Birthday_Locked |
| Close shot of the clue props | CAM_Sideboard_Inspection |
| Character start and checked path | Walk_Spawn, Walk_Aisle_Waypoint, Walk_Fireplace_Waypoint |
| Story props | Prop_Projector, Prop_Binder, Prop_Camcorder, Prop_TableRecorder, Prop_ProjectionSurface |
| Dialogue and interaction markers | Anchor_Nadia, Anchor_Etienne, Anchor_Camille_Entry, Anchor_Binder, Anchor_Tape, Anchor_Projector, Anchor_Screen |
| Chandelier | Light_Chandelier |
| Henri's empty seat | Henri_head_chair |

## Lighting

Blender uses area lights for the window and soft fills. Godot cannot import area lights, so the GLB carries point lights that stand in for them:

- The three wall lights and their plaster bounces
- The three votives and two fire lights
- Chandelier warm light (one light standing in for the six candles; it is hidden in Blender renders)
- GameFill_BlueHour for the window side

In Godot, add a WorldEnvironment with the evening_field HDRI from the asset list as the sky, at low energy, so the glass and brass have something to reflect.

## Swap in your own furniture

1. Find any Furniture_ root, Light_Chandelier or the chair roots. Each pivot is at floor level, except the chandelier, which pivots at the ceiling.
2. Import the replacement at the same pivot and match its size in meters. The table is 1.45 × 4.42 m and 0.806 m high. The sideboard top is about 1.03 m high.
3. Hide or delete the old mesh. Resize the collision proxy under the furniture root to fit.
4. Keep the east aisle clear and check the route with a capsule of 0.29 m radius and 1.76 m height.

## Bring it into Godot

Import the GLB and instance its scene. Attach the controller at Walk_Spawn and wire the evidence interactions to the named anchors. Meshes ending in -colonly import as collision only. Keep the paper clues legible in the inspection UI and use the 3D objects as interaction points.

This version was checked in Blender 5.3: every name listed above exists in the GLB, there are 32 collision bodies, and the GLB has about 394,000 triangles. It was not opened in Godot. Walk the route once after importing.

## v6 (25 November 2026)

- Yas's family photograph is in the gilt frame right of the hearth (Decor_FamilyPhotograph).
- The bouquet now moves offscreen before the chessboard preview. New clickable empty: Mark_BouquetGap.
- Godot test project: Rochebrune_Test_Project. It loads the room, animates the fire, fixes the glass, hides the two later objects, and runs an on-screen checklist.

## v7 (25 November 2026)

- Godot showed 27 textures as white (Poly Haven furniture, the family photograph). Cause: Blender embedded a colour profile when it shrank them for the game file, and wrote an invalid UV reference (texCoord -1) on 43 texture slots. `Source/fix_glb.py` re-encodes the images without the profile and sets the UV references to 0. The GLB now passes the Khronos glTF validator with 0 errors. Run it after every export: `python3 fix_glb.py exported.glb Rochebrune_Dining_Room.glb`.
- New sky: `rochebrune_blue_hour.hdr`, the evening field graded to a dim, cold blue hour with bare trees, matching the wake stills.
- Test project: the cursor is Camille's gaze (head look), dim cool room fill so lamps and fire carry the scene, shadows only on the chandelier and fire, FXAA instead of MSAA, FPS counter on screen.
- The .blend from v6 is still the source; it didn't change.

## v8 (25 November 2026)

- Layout pass (`Source/furnish5.py`): nothing on the sideboard, window table or dining table interpenetrates or floats.
  - The runner dipped 1 mm into the tabletop and flickered; it is raised 2.5 mm.
  - Sideboard, south to north: three goblets in a spaced row, the pocket watch at the front edge, the photographer's camera, the price card in front of the projector, the binder, the letters with the voicemail tape beside them (it was sunk into them), the memorial program and camcorder, then the recorder, reel tin and archive projector. Every item sits on the top.
  - Window table: books, chessboard (26 cm, it was as deep as the table), cigarette case at a real size (about 18 cm open, it was 34 cm).
- CAM_Wake_Wide and CAM_Sideboard_Inspection now sit at Camille's eye height, 1.64 m. CAM_Birthday_Locked is unchanged so it keeps matching the footage.
- Test project: Camille is a body that walks on the floor and bumps into furniture. Eyes at 1.64 m, 1.05 m when crouching (hold Ctrl). V switches to free flying. Lamps default to x1.95. MSAA 4x is back, for smooth edges on the glasses and cutlery. Small objects get a bigger click target.

## v9 (25 November 2026): first game build, A Toast to Whom?

- F5 now starts the game (`game.tscn`). The room tester is still `main.tscn`: open it and press F6.
- The game reads `story/script.md` (the Google Doc as Markdown), `story/route_rules.json`, `story/bindings.csv` and `story/evidence_sources.json` (which object opens which evidence; edit freely).
- Playable now: ARRIVAL (the photograph, grace, the projector test, Elise's choice), then INVESTIGATE: inspections from the script, evidence with "Keep this detail", the interviews with Étienne and Nadia (first interview recorded), the notebook and the edit desk (exact pins prove D1 to F3 and play the proof scene), the unlock gates for the gap recording, correspondence, voicemail, appointment book, reel tin key, suitcase, cigarette case note and the screen.
- Next: PRIVATE MEETING, SCREENING, VOTE and the six endings, checkpoints and replay.
- Checked here with Godot 4.7.2 headless: `godot --headless --path . res://game.tscn -- --autotest` plays ARRIVAL, inspections, an interview and a D1 proof; no warnings or errors. `godot --headless --path . --script res://tools/check_script.gd` lists anything in script.md the game can't read (v1.3: none).

## Build 3 (25 November 2026): the family drawn for the room

- Characters come from the new sheets, sliced into `characters/<name>/standing|seated|armchair/<face>.png` (41 pictures, mipmapped). Standing figures stand on the floor at their height; seated figures rest their forearms on the real tabletop (0.806 m, measured from the table); Colette's armchair picture replaces the room's armchair while she sits in it.
- Faces change on cues from the script lines (staging.json "cues"), and reset at each new phase.
- Table scenes put Camille across the table from the people seated at it ("camille" in staging.json).
- Debug round: two hearth spots were inside the fireplace collision (moved forward); the table height was read from a mesh name that doesn't exist (now measured); clicking a person right after a scene change measured from where they were fading out (now from their spot); Esc no longer quits the game; free flying (V) is debug only (F12).
- Tests, all passing with Godot 4.7.2: `tools/layout_check.tscn` (nobody inside furniture, every conversation spot reachable), `tools/play_test.tscn` (plays the opening with key presses and clicks), and `game.tscn -- --autotest`.

## Build 4 (26 November 2026): chapters, the whole evening, the new UX

- Six chapters with time-of-evening cards (story/chapters.json). D1 to D3 end chapter II; the family mysteries open from their own clues; Colette moves chapters III and IV on; the screening, the vote and one of six endings follow the route rules (meeting gates, cuts, public and private ballots).
- Story clock: 180 seconds without progress starts the next scene by itself (grace, the next interview, the next chapter, going without a deal).
- Seeing: a soft face light per person on its own light layer, so the room stays dark; a centre crosshair that becomes look, take or talk with the thing's name; outlines on objects; the person under the crosshair brightens. Click uses the crosshair target; E starts the place's scene.
- Knowing: Colette meets Camille at the door and walks round introducing everyone (staging.json "welcome"); lines come from "## ARRIVAL · The welcome walk" once written.
- Notebook: goal, clues and who's who, with where each person is now.
- Ending: who sits in Henri's chair and who gives the second toast per ending (staging.json "endings"); lines come from "### Second toast" under each ending once written.
- Room: Elise moved to the projector, Étienne to the north end of the sideboard; Claire's suitcase now stands in the south-east corner under a box of birthday things (banner, candles, an unopened present), new clickable "birthday_store". Source: furnish6.py.
- Tests: route_test plays all six endings, the meeting gates and the story clock; play_test plays the opening with real input; layout_check covers every standing mark including the welcome route.
