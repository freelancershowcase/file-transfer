# Room Service · Godot project (night 1 slice)

Tested in Godot 4.7.2 (Forward+ and Compatibility). Open this folder in Godot 4.4 or newer and press F5.

- WASD to walk, mouse to look, Esc frees the mouse. Counters and walls have collision.
- The kitchen model is assets/kitchen/kitchen_game.glb: 62 meshes, about 554,000 triangles drawn, 2K textures.
- scripts/kitchen.gd: triplanar mapping for the baked steel, concrete and beech; tile colour set to the identity's Tile green;
  steel made partly metallic so it stays brushed grey; the exported steam box hidden (steam becomes particles later);
  burner flicker; furniture collision.
- scripts/cooking/cook_sim.gd: the cooking model from doc 06 (browning, surface water, sizzle, fish skin, eggs,
  garlic, potatoes, lentils, safe temperatures, lift cooling, the tray verdict).
- scripts/cooking/pantry.gd + data/pantry.json: the finite pantry and booked story dishes, with the new stock.
- shaders/cooking_food.gdshader: one mesh per ingredient; browning, wet sheen, char and "turning opaque" change live.

## Checks (all pass in 4.7.2)

    godot --headless --path . --script res://tools/cook_tests.gd     # 31 checks against the real cooking behaviours
    godot --headless --path . --script res://tools/walk_test.gd      # walking stops at the prep table
    godot --path . --script res://tools/shot.gd -- /tmp/kitchen.png  # screenshot from the doorway

Not in yet: Hope, the food meshes, the cooking controls, tickets, the lift.
