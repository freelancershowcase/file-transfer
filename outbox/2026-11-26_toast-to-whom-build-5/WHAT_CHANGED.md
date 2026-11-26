# A Toast to Whom? · build 5

The whole game, with script 1.4 and the identity from the boards. Open A_Toast_to_Whom_Project as a new project in Godot. The Blender room file did not change, so it isn’t in this folder; use the one from build 4. FIRST_PLAYTHROUGH.md is the checklist for your first run.

## The script (1.4)

The full rewrite from earlier today: the welcome walk, Colette’s lines in chapters II and III, an opening for chapter IV, a second toast for every ending, clear chapter goals, Elise’s hints and a line for every object. All the fixes in that note are in here too.

## The look

- Colours: Night ground, Linen text, Ash for labels. Claret marks only the choice still open. The notebook and evidence pages are Ink on Paper.
- Type: Gap Sans for everything you read to play. Garamont Plus Bold (our heavier cut of Garamon(d/t)) for reel and chapter titles. Licences are in fonts/LICENCES.txt.
- Title screen: the stacked wordmark with Henri’s chair in the h, over the room at a quarter of its light, plus the controls.
- Chapter cards: a film-reel card with the reel number, the title, the time of evening as timecode and a ruler showing where the reel sits in the evening. It cuts in and out, with no fade.
- Story clock: a running timecode top left, counted from each chapter’s time of evening.
- Crosshair: four corner marks frame what you’re looking at, people head and shoulders, with a verb-first label such as LOOK · CAMCORDER. They replace the 3D outline.
- Subtitles: a Night band low on the left, the speaker in Ash capitals, staging in a slanted Gap Sans.
- Choices: at the screening they read TAKE 1, TAKE 2, TAKE 3. Elsewhere they are numbered. The one under the mouse turns claret with a claret line under it.
- End screen: the second toast, who sits in Henri’s chair, the ending’s name and the wordmark. The chair in the wordmark is Linen when someone took the seat and Claret when it stays empty.
- App icon: the chair mark on Night. The boot splash is the stacked lockup.
- The interface now scales with the window (base 1600 × 900).

## Fixed while testing

- The crosshair still showed, and the room could still be clicked, after the end screen appeared.
- Two variable names would have raised shadowing warnings in the editor.

## Checked

Script reader: 0 problems. All named beats present. Autotest, all six endings (each with the right person in Henri’s chair), the meeting gate, the story clock, the real-input play test, the layout check and an editor scan all pass. Screens/ has a picture of each new screen.

The wordmark images are drawn from Nyght Serif. The font file isn’t in the project. Confirm its licence before a public release.
