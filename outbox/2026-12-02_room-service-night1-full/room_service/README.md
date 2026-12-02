# Room Service · Godot project (night 1)

Tested in Godot 4.7.2 (Forward+). Open this folder in Godot 4.7 and press F5. The first open imports about 2,900 files and takes a while.

Main scene: scenes/night1.tscn, the whole of night one from script edition 2. scenes/night1_cook.tscn is the older single-plate cooking test.

## Controls
- WASD to walk, mouse to look, Esc frees the mouse.
- Left click: pick up, put down, pour, plate, open and use things (locker, phone, lift, warmer, sink).
- Right click: turn food in the pan (folds the omelette), pat food dry while you hold it, or probe it.
- Scroll over the pan or pot: heat up or down.
- Hold Space: let time pass at 12x. It stops when something happens in the pan.
- Hope says what she sees, hears and smells. There are no meters.

## The food lift
Raise the shutter, put trays in, press 1, 2, 3 or 3E on the brass plate left of the hatch, lower the shutter. Wrong landing or an unfinished plate is refused.

## Checks
    godot --headless --path . --script res://tools/night1_test.gd            # whole night, cook for 309 (24 checks)
    BRANCH=leave godot --headless --path . --script res://tools/night1_test.gd   # leave 309 (22 checks)
    godot --headless --path . --script res://tools/cook_play_test.gd         # single plate (22 checks)
    godot --headless --path . --script res://tools/cook_tests.gd             # cooking model (31 checks)

## Where things are
- scripts/night/night1.gd: the night, scene by scene. station.gd, lift_station.gd, story_ui.gd.
- scripts/cooking/: cook_sim.gd (real timings), pan_station.gd, pot_station.gd, plate_station.gd, ingredient.gd, interactor.gd, fridge_station.gd, pantry.gd.
- scripts/audio/kitchen_audio.gd plays your sound pack from assets/audio.
- assets/fonts: Bricolage Grotesque and Handjet, both SIL Open Font Licence (licence files beside them).
