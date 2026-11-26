A Toast to Whom?  (Godot 4.3 or newer; tested with 4.7.2)  ·  build 5

Open: Godot > Import > pick project.godot > Import & Edit. Wait for the import bar. Press F5.
The first launch shows the title screen. Space, Enter or "Begin the evening" starts.

Playing
  Move the mouse          Camille looks around; the crosshair is where she's looking
  Click                   use what the corner marks frame: look, take or talk
  E                       start the scene for the place you're standing at (the prompt names it)
  W A S D, Shift          walk, walk faster          Ctrl  crouch
  Space or click          next line                  1 2 3  pick a choice
  Tab                     notebook: the goal, questions, clues, who's who, and the edit desk
  Esc                     close the notebook; otherwise free the mouse
  R                       play again (on the end screen)
  F12                     debug panels; then V flies freely

The look (from the identity boards)
  Night ground, Linen text, Ash labels. Claret marks one thing only: the choice still open.
  The notebook and evidence are the one paper surface: Ink on Paper.
  Gap Sans for everything you read to play; Garamont Plus Bold for reel and chapter titles.
  Chapters open on a film-reel card with the time of evening as timecode. The story clock runs
  top left. Film decisions at the screening read as Take 1, Take 2, Take 3.
  Files: scripts/ui/style.gd (colours, type, sizes), fonts/ (with LICENCES.txt), ui/ (wordmark, icon, splash).

Story files (edit freely, then press F5)
  story/script.md            the script, downloaded from the Google Doc as Markdown (version 1.4)
  story/chapters.json        the six chapters: cards, goals, who's who, story clock (180 s), end-screen lines
  story/staging.json         where everyone is in each scene, the welcome walk, the endings' chairs
  story/evidence_sources.json  which object opens which evidence
  story/object_names.json    what the crosshair calls each thing, and its verb

Tests (Godot headless; all pass on build 5)
  godot --headless --path . res://game.tscn -- --autotest
  godot --headless --path . res://tools/route_test.tscn -- E1      (E1 ... E6, GATE, CLOCK)
  godot --headless --path . res://tools/play_test.tscn
  godot --headless --path . res://tools/layout_check.tscn
  godot --headless --path . --script res://tools/check_script.gd    the script reader's report
  godot --headless --path . --script res://tools/check_beats.gd     every named beat is written
  godot --headless --path . --script res://tools/player_view.gd     the whole script as the player meets it
Screenshots of any moment:
  godot --path . res://tools/game_shot.tscn -- --shot title out.png   (title, card, welcome, person,
  crosshair, takes, notebook, evidence, ending, endscreen)
