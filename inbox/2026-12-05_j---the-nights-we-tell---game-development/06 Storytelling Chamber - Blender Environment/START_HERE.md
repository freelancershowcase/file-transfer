# The Nights We Tell · Storytelling Chamber

Open `Storytelling-Chamber.blend` in Blender 4.3 or newer to see the furnished room. It opens in the wide camera. The scene uses meters, and the interior is approximately 7.52 × 7.20 × 3.55 m. Image textures and the approved page artwork are packed in the Blender scene.

## Find the views

| Frame | Camera |
| --- | --- |
| 1 | Wide chamber view through the open doors |
| 2 | Gameplay view looking past the open book |
| 3 | Reverse view from Shahryar's daybed |
| 4 | Golden food tray detail |

The timeline markers select the camera automatically. The doorway is open for the establishing view and closed for the reverse view. The two leaves have independent pivots. Use the Outliner to hide the ceiling or a wall while editing. Three placement empties mark the seating positions for Shahrazad, Dunyazad, and Shahryar.

The doorway still determines the furniture layout. The reverse view looks back toward the same carved double doors, and the other two approved stills guide the prop shapes and details. The room is a reusable environment with empty character seats.

## Reuse a prop

The `Props` folder contains 32 independently editable Blender assets, including the architectural pieces. The file names match the collections in the room. `Prop-Inventory.tsv` lists every collection and standalone file. Open a prop to edit it by itself, or use **File → Append → [prop file] → Collection** to bring it into another scene. Each collection has a neutral origin in the standalone file. The master scene carries the original room placement.

| Group | Included |
| --- | --- |
| Architecture | Four walls with recessed openings, limestone floor, ceiling beams, painted frieze, lattice window, paired doors with hinge empties, alcove bookcase with editable books, dusk window backdrop |
| Furniture and textiles | Two chests, carved daybed with separate mattress, gold bolster, indigo rug, storyteller and listener cushions, low walnut table, folding reading stand |
| The book | Leather boards, binding and page-edge geometry, equal-sized leaves, separate right-page illustration, left and right alignment empties |
| Food | Hammered tray, opened pomegranate with individual arils, whole and cut figs, dates, flatbread |
| Small objects | Two wall lanterns, niche lamp, wick lamp, blue ewer, blue vase and blossom branches, Shahryar's leather slippers |

## Book and lighting

The left page is blank. Align your text with `Left_Rect`, and use the plane dimensions stored on that empty. Its local X and Y axes follow the page. The approved miniature is mapped to a separate surface on the right page and can be replaced without changing the page mesh.

Lights on the wick lamp, niche light, and wall lanterns sit inside their prop collections. Broad ambient lights and the evening sun live in the master light rig. The practicals are editable in Blender. The asset files retain procedural surface detail and separate subparts for scene authoring.

`Previews` contains actual Blender renders. `References` contains the three approved stills. This delivery is Blender source geometry and materials. A later game build can bake procedural surfaces and consolidate repeating meshes where needed.
