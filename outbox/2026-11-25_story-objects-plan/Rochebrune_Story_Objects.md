# The Second Toast: story objects in Rochebrune

Every object below belongs to a person and a path in the case. An object that could not earn a place in the story was left out (list at the end). The game only shows three views of the room (the wide shot, the birthday camera and the sideboard), so every placed object sits where one of those views can see it.

## Three ways an object enters the game

| State | Meaning |
|---|---|
| Placed | In the room from the start. Clickable. Clicking gives a short look and, later in the case, a deeper read. |
| Hidden | In the room but behind something clickable (a screen, a lock). It opens once the player has a specific piece of evidence or conversation. |
| Later | Not in the room yet. Someone produces it in a dialogue. I have related it to a person and a scene here, and it gets placed once you write that scene. |

Evidence letters follow the game plan: A first toast, B service register, C reserve statement, D payment papers, E audio between takes, F signed pledge, G seating plan, H current proposals.

## New objects

| # | Object (file) | Belongs to | Where | State and unlock | What it tells the player | Ties into |
|---|---|---|---|---|---|---|
| 1 | Henri's chair (WoodenChair_01) | Henri | Head of the table, by the hearth. Node Henri_head_chair. | Placed. Nobody sits in it all evening. | The chair in the toast is a real object. Colette keeps it empty, Étienne avoids looking at it, the guests walk around it. | A, both takes. Endings 3 and 6 stage the epilogue around it: who sits in it, or that nobody does. |
| 2 | Service screen and the retake chair (chinese_screen_panels, plus a spare dining chair) | Nadia, Elise | The screen stands across the hall doorway to hide the caterers' passage. Behind it, a dining chair with a scuffed leg. Nodes Prop_ServiceScreen, Prop_RetakeChair. | Hidden. The screen opens after the player hears E ("A chair scrapes"). | The chair that was carried into frame for the retake. Nadia's birthday place card is still wedged in its back slat. | Physical support for G: Nadia sat beyond the edge of frame, then her chair moved. Optional, like G. |
| 3 | Nadia's cigarette case (cigarette_case, with its note) | Nadia | Window table, where she stands to smoke by the glass. | Placed. The note inside opens only once the player has E. Before that, Nadia takes the case back if asked. | The lid is engraved by Henri for her twenty years at the company. The folded note is her own order of events from the birthday night: the pledge first, Étienne and Colette sign, then the name. | E and F: what Nadia wanted in return for the retake. Feeds the "confront Nadia first" branch. |
| 4 | Colette's appointment book (binder_notebook, closed) | Colette | North console, beside the tea set. | Placed. The page that matters reads as plain once the player has heard the voicemail (object 5). | Weekly entries: a family's name, a time, "groceries". One entry matches the caller's date on the voicemail. | "Other truths": Colette kept visiting a family while the money story stayed intact. Opens the private scene with Colette. |
| 5 | The family voicemail (cassette_player, with its tape) | One of the thirty-one families, via Colette | Sideboard, between the binder and the camcorder, on top of the correspondence. | Placed. Plays once the player opens the correspondence. | "My father's friends keep asking for the date. I've started saying it already happened." | The public case uses the count of thirty-one. The private scene keeps this voice. Links 4 and B. |
| 6 | Claire's suitcase (vintage_suitcase, one case) | Owen, through his late mother Claire | Floor by the west wall, between the end of the sideboard and the hall door. Monogram C.D.S. | Hidden. Locked. Elise brought it down from the attic. It opens after Camille discusses sale terms with Owen. | Claire's letter agreeing to lend the business money, and proof she was repaid. The family remembers her as the one who fled. | Owen's thread. Ending 4: Owen hands Nadia his copy of the letter. |
| 7 | The surveyor's binoculars (vintage_binocular) | Owen, through the buyer | East window sill. A luggage tag on the strap from the buyer's surveyor. | Placed. | The buyer had the grounds walked this week, during the mourning. Owen arranged it. | Owen's urgency (he needs the payout sooner than he admits). H, the buyer's draft. |
| 8 | The flood life jacket (life_jacket) | Étienne | Hanging inside the hall passage, visible past the edge of the screen. | Placed. | Stencilled with the name of the riverside chapel. Étienne wore it the night he got the staff out. Colette will not let anyone throw it away. | Sets the flood timeline (eighteen months ago). Étienne's real courage, next to the promise he put in a drawer. Use in the sideboard scene. |
| 9 | The photographer's camera (Camera_01) | The company photographer | Sideboard, south end, by the goblets, with a price card. | Placed. | The card sells a "memorial portrait package" at the family rate. The comedy beat of the evening. | Arrival ("sit for the photographer"). Endings 2 and 6 use the portrait: unhooking it, or the chair missing from the frame. |
| 10 | Henri's pocket watch (vintage_pocket_watch) | Henri, now Étienne | Later. In Étienne's waistcoat. | Later. Étienne shows it in the sideboard scene. | Colette gave him Henri's watch this morning as the heir's due. If Camille shows him the pledge, he can set it on the table. | Étienne's hurt and accountability. Who holds the watch at the end can mark the ending. |
| 11 | Henri's chess set (chess_set) | Henri and Nadia | Later. In the room where the private meeting with Nadia happens. | Later. | Their Sunday game, paused since the birthday. Nadia never made her move. | Nadia's bond with Henri. Ending 3 (she sits beside Camille at the review meeting). |

## Objects already in the room, with their meaning

| Object | Node | Belongs to | Meaning |
|---|---|---|---|
| Meeting binder | Prop_Binder | The family | Holds B, C, D and F. The core papers. |
| Camcorder | Prop_Camcorder | Elise | Her camera card holds the first take. |
| Table recorder | Prop_TableRecorder | Elise | The mic recording between takes (E). |
| Modern projector and screen | Prop_Projector, Prop_ProjectionSurface | The company | The screening. The update screen keeps the priest waiting. |
| Super 8 projector | Prop_ArchiveProjector | Elise | The family archive she digitised. One reel can hold Claire's home films, which ties it to Owen (object 6). |
| Grandfather clock | Furniture_GrandfatherClock | Colette | Stopped at the hour Henri died, an old Belgian Catholic custom. Shows her faith before she speaks. |
| Ancestor portrait | Decor_AncestorPortrait | The family | The founder's father. Three generations in one frame. |
| Place cards | in Dressing_Tabletop | Colette | The seating fight: the seat beside Colette meant for Camille's partner, and the offer to lead grace. |
| Tea set on the console | Dressing_ConsoleTea | Colette | Her hospitality. The plate she packs for Camille's partner. |
| Green velvet armchair | Furniture_ArmChair_Green | Colette | Where she says the rosary before the guests arrive. |
| Wine and goblets | Dressing_SideboardWine, Dressing_SideboardGoblets | Henri | Left from his birthday dinner, three weeks ago. |
| Brass vase | Decor_BrassVase | None | Dressing only. Remove it if you want every object to carry story. |

## Left out, and why

| File | Why it is out |
|---|---|
| vintage_crutches_01 | Nobody in the case is injured, and a second flood object would repeat the life jacket. |
| fire_alarm | A pull station reads as office or hotel, and the house-as-business point is already carried by the binoculars. |
| all_purpose_cleaner, spray_paint_bottles | No character or clue uses them. |
| dartboard, Ukulele_01, rubber_duck_toy | Wrong tone for the room and no thread to carry. |
| CoffeeCart_01 | Too big for the room and its joke duplicates the photographer's card. |
| covered_car | Outdoors. The room has no view of a garage. |

## Questions to answer while you write

1. Which family left the voicemail, and is it the same family in Colette's appointment book? (The plan assumes yes.)
2. What time did Henri die? The clock shows it.
3. What does Nadia's cigarette case engraving say, in her and Henri's words?
4. Does Owen know the suitcase exists before Elise mentions it?

The same table is in story_objects.csv, with node names and unlock conditions, so Claude can wire the clicks in Godot later on the same IDs.
