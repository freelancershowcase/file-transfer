# A Toast to Whom? · script 1.4

Copy the A_Toast_to_Whom_Project folder over your build 4 project and say yes to replacing files. Only these files change: story/script.md, story/chapters.json and two new test tools. No code, room, staging or character file changed.

Your Google Doc master is now one version behind. Replace its text with script.md before you next download it, or the download will overwrite 1.4.

## Written for the first time

- The welcome walk: Colette at the door, then Elise, Nadia, Étienne and Owen. The film is at ten (the screening card says 9:50), the vote is at breakfast.
- Colette · Too early (chapter II) and Colette · Ready (chapter III).
- An opening for chapter IV. Elise says who wants which promise and where they stand, and that talking to Colette starts the film.
- A second toast for every ending: Colette to Henri (E1), Colette to the families (E2), Nadia with coffee (E3), Owen to Claire (E4), Elise to the thirty-one (E5), nobody (E6).
- New chapter goals in chapters.json. Each one says what to do next.
- Elise at the projector now gives hints. Her questions change with what you have proved. Owen has a short conversation at the hearth.
- A line for every object you can click, before grace and after. No more notes like "Chapel name; Etienne's night of the flood" on screen.

## Fixed

- Writer notes appeared on screen. Examples: "Return to the desk", "Do not offer a dialogue choice that gets him back", and "E1 and E6 remain available…". Every italic line is now something the player sees, and every instruction is a plain note.
- Lines inside With and Without showed up with asterisks, like "**Étienne**, to Nadia How much…". They now sit in quotes and display properly.
- E2 never played its main scene, because it waited for a click during an ending. It now plays straight through.
- The binder exchange between Étienne and Nadia was used up if you opened the binder before proving D2. It now plays when D2 is proved.
- The scuffed chair scene behind the screen never played. It now plays on the first look, and Elise's line arrives with D3.
- The interview callbacks ("Was he wearing the watch?", "my grandmother's house") were written as notes and never played. The script now records who you talked to first and plays them.
- In chapter IV, talking to Colette opened the house meeting, so there was no way to go without a deal. The meeting is now Étienne's, and talking to Colette asks whether to start the film.
- You could never talk to Nadia about her chessboard plan. Her name is now in that meeting's heading.
- If you said "Leave it there" at the suitcase once, F2 was blocked for good. The question now stays until you ask it.
- Louise's message played while the tape was still locked inside the letters. It now waits until the letters are open.
- E3 and E5 described people as absent while they sat at the table. The lines now match what you see.

## Checked

Script checker: 0 problems, 303 spoken lines, 42 choices, 58 click reactions. Autotest, all six endings, the meeting gate, the story clock, the play test and the layout check pass. To see the whole script as the player meets it, run:

godot --headless --path . --script res://tools/player_view.gd

To confirm every named beat is written, run:

godot --headless --path . --script res://tools/check_beats.gd
