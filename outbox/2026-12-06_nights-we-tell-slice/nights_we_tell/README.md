# The Nights We Tell: vertical slice

One playable night in the storytelling chamber, with the Morgiana tale. Godot 4.4, Compatibility renderer.

## Play it
Open the folder in Godot 4.4 and press F5, or build it on Colab with `godot_build(...)`.

- Choose the seed: point at something in the room. Only the oil jar opens a tale tonight; the others open margin notes.
- Continue: the button, Space or Enter.
- Point at a page (or use the buttons) where the book offers two tellings.
- 1, 2, 3 switch to the doorway, gameplay and reverse cameras. M opens the margin. F3 shows the hidden values (curiosity, suspicion, dawn) for testing.

## What is built
- The king's body language: four listening poses blend from two hidden values. No meters on screen.
- Dawn on the floor: the window light moves toward the daybed each scene. You choose where to stop once it is close.
- Dunyazad's questions at three scenes.
- The page: two tellings on the left and right page for the five kept choices; the page turns left to right after each scene.
- Name her act at the jars and at the dance.
- Props as seeds: the lamp, feast, garden, shelf and slippers open margin notes about other nights.
- Margin read-back after night one, with editions, your words, Dunyazad's answers, where you stopped, how the king listens, and the Ali Baba provenance note.
- Night two opens with the king's retelling of your words; you correct him, let it stand, or use it.

## Files
- `assets/chamber_cast.glb`: room and cast, exported by `export_game.py`.
- `assets/materials.json`: how `scripts/materials.gd` rebuilds the room materials.
- `assets/morgiana.json`: the night: Housman and Wiggin & Smith passages, kept choices, act words, Dunyazad's questions, retellings.
- Testing: `godot --path . -- --autoplay --shots=/some/dir` plays itself and saves screenshots; add `--watch` for reading speed.
