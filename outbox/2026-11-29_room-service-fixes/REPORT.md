# Room Service · review of the 29 Nov drop

All 73 files arrived intact (every SHA-256 matched the manifest).

## What's in this folder

| File | What it is |
| --- | --- |
| `code/pantry_core.py` | Fixed pantry logic (3 bugs, see below) |
| `code/room_service_food_controls.py` | Fixed Blender add-on (3 bugs) |
| `code/apply_fixes_in_blender.py` | Puts both fixes inside your kitchen .blend in one click |
| `code/verify_pantry.py`, `code/verify_blender_controls.py` | The original tests, unchanged. Both pass with the fixes |
| `ingredients_clean/` | The 12 ingredient sheets with their backgrounds cleaned |

I didn't send back a fixed .blend. I tested in Blender 5.3, and a file saved there may not open in an older Blender. The apply script does the same job in your own version.

## How to apply the code fixes

1. Put `pantry_core.py`, `room_service_food_controls.py` and `apply_fixes_in_blender.py` next to `Hotel_Levante_Kitchen_Interactive_Food.blend`.
2. Open the .blend, go to the Scripting tab, Text > Open `apply_fixes_in_blender.py`, Run Script.
3. Save the .blend.

## Bugs fixed

1. Night 2 lentils could never be cooked. The recipe needed a bread roll, and rolls are thrown out at the start of night 2, so Salma's second order always failed. The script also says night 2 reheats yesterday's pot, but the code charged a whole new pot. Now night-one lentils leave one chilled portion, a new `lentils_reheat` recipe uses it on night 2, and a sliced bread stands in when rolls are gone.
2. The Mama Bola jar could be opened early. Taking the spice by hand on night 7 skipped the rule that the goat stock must be tender first, and the paper seal stayed on screen. Now the jar only opens after the stock, and the seal disappears when it does.
3. The add-on crashed on install. Enabling it in Blender with any other file open stopped with an error. Now it waits until the kitchen file is open.
4. Running the add-on script twice in one session failed with "already registered". Fixed.
5. Older saved states would break on the new recipe. They now load and fill new ingredients at zero.

I tested every fix in Blender: the original operator test still passes, and a new night 1 to night 2 lentils test passes.

## The script (7 nights, edition 2)

It holds together. The logic checker ran 47,232 story paths without a contradiction, and I read the logic document, all of night 1 and the risky spots in the other nights. The goat question works: Hope starts the pot at 23:15 as a closing staff stock, so the last ticket still changes what it's for.

It changes the bible in 8 places, all improvements:
- Hope never rides the food lift. Remedios sends down a spare service-stair key instead.
- The lift has a second third-floor stop (3E) behind the fire door, so Dani never walks the sealed corridor.
- The radio voice is on Sunday at 3am (the Saturday night show runs past midnight).
- Graham can't undo the sale. He can refuse a second payment.
- Mercy's old number belongs to Hanan in Tangier, who joined the app on Sunday. Only new messages reach her.
- New people: Sue (Graham's wife, voice only), Lucía (photo only), Hanan (voice only).
- A flan thread: six flans on night 2, given out two a night on nights 3 to 5.
- Two apples, both baked for named guests.

The bible should be updated to match, or the next tool you use will work from old facts.

## The Blender files: not ready for Godot yet

| File | Objects | Triangles | Problem |
| --- | --- | --- | --- |
| Kitchen | 3,160 | 243,000, about 894,000 once its bevels are applied | 3,130 separate meshes to draw, and 28 of 30 materials are node-built, so they turn flat grey on export |
| Food library | 7,876 | 4,000,000 | Every food state is separate high-detail geometry |
| Kitchen plus food | 11,767 | 4,600,000 | Both of the above together |

I test-exported the kitchen to glTF: 39 MB, 894,000 triangles, 2 textured materials. In Godot it would run slowly and look much plainer than the renders.

The fix is standard and I can script it in Blender here:
- join objects that share a material
- bake the node materials into textures
- apply the bevels
- for food, export only the dishes a night needs, simplified, with baked normal maps

## The images

- The 9 character sheets are strong and consistent with Hope's turnaround.
- The 12 ingredient sheets had broken backgrounds: tomato and greens sat on half-transparent white, potato and carrot had a glow and white grid lines, and several had a faint haze that would show in the game. All fixed in `ingredients_clean/`.
- The kitchen renders (pale green tile, cold) and `kitchen_mood.png` (wood shelves, concrete floor, warmer) don't match. Pick one as the target.
- `dish_omelette.png` is too yellow and glossy next to the other dishes.
- Hope's headwrap came out slate grey, not faded indigo. Either is fine, but the bible should say which.
- Check that Remedios's scar is on her left palm in C01. It's hard to tell at that size.
- The batch-1 list paused before the dish and prop sheets (F01 to F13, P01 to P07). Now that food is 3D, most of them aren't needed.
