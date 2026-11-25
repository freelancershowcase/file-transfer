A Toast to Whom?  (Godot 4.3 or newer; tested with 4.7.2)

Open: Godot > Import > pick project.godot > Import & Edit. Wait for the import bar. Press F5.

Playing
  Move the mouse          Camille looks around; the crosshair is where she's looking
  Click                   use whatever the crosshair shows: look, take or talk
  E                       start the scene for the place you're standing at (the prompt names it)
  W A S D, Shift          walk, walk faster          Ctrl  crouch
  Space or click          next line                  1 2 3  pick a choice
  Tab                     notebook: the goal, clues, who's who, and the edit desk
  R                       play again (on the end screen)
  F12                     debug panels; then V flies freely

Story files (edit freely, then press F5)
  story/script.md            the script, downloaded from the Google Doc as Markdown
  story/chapters.json        the six chapters: cards, goals, who's who, story clock (180 s)
  story/staging.json         where everyone is in each scene, the welcome walk, the endings' chairs and toasts
  story/evidence_sources.json  which object opens which evidence
  story/object_names.json    what the crosshair calls each thing, and its verb

Tests (Godot headless; all pass on build 4)
  godot --headless --path . res://game.tscn -- --autotest
  godot --headless --path . res://tools/route_test.tscn -- E1      (E1 ... E6, GATE, CLOCK)
  godot --headless --path . res://tools/play_test.tscn
  godot --headless --path . res://tools/layout_check.tscn
