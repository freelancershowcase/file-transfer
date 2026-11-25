# The Second Toast: story objects in Rochebrune

Version 1.1, matched to scenario 1.1. Story_Object_Bindings_v1.1.csv is the source of truth for node names and unlocks.

Every object below belongs to a person and a path in the case. An object that could not earn a place in the story was left out (list at the end). The game only shows three views of the room (the wide shot, the birthday camera and the sideboard), so every placed object sits where one of those views can see it.

## Three ways an object enters the game

| State | Meaning |
|---|---|
| Placed | In the room from the start. Clickable. Clicking gives a short look and, later in the case, a deeper read. |
| Hidden | In the room but behind something clickable (a screen, a lock). It opens once the player has a specific piece of evidence or conversation. |
| Later | A hidden node at its spawn point (start_hidden). It appears when its scene starts. |

Evidence letters follow the game plan: A first toast, B service register, C reserve statement, D payment papers, E audio between takes, F signed pledge, G seating plan, H current proposals.

## New objects

| # | Object (file) | Belongs to | Where | State and unlock | What it tells the player | Ties into |
|---|---|---|---|---|---|---|
| 1 | Henri's chair (WoodenChair_01) | Henri | Head of the table, by the hearth. Node Henri_head_chair. | Placed. Nobody sits in it all evening. | The chair in the toast is a real object. Colette keeps it empty, Étienne avoids looking at it, the guests walk around it. | A, both takes. Endings 3 and 6 stage the epilogue around it: who sits in it, or that nobody does. |
| 2 | Service screen and the retake chair (chinese_screen_panels, plus a spare dining chair) | Nadia, Elise | The screen stands across the hall doorway to hide the caterers' passage. Behind it, a dining chair with a scuffed leg. Nodes Prop_ServiceScreen, Prop_RetakeChair. | Hidden. The screen opens after the player hears E ("A chair scrapes"). | The chair that was carried into frame for the retake. Nadia's birthday place card is still wedged in its back slat. | Physical support for G: Nadia sat beyond the edge of frame, then her chair moved. Optional, like G. |
| 3 | Nadia's cigarette case (cigarette_case, with its note) | Nadia | Window table, where she stands to smoke by the glass. | Placed. The note inside opens only once the player has E. Before that, Nadia takes the case back if asked. | Engraved "For N. Your move. Papa." Henri gave it to her twenty years ago. The folded note in her hand: "House first. Both of them sign. Then his name." | E and F: what Nadia wanted in return for the retake. Feeds the "confront Nadia first" branch. |
| 4 | Colette's appointment book (binder_notebook, closed) | Colette | North console, beside the tea set. | Placed. The page that matters reads as plain once the player has heard the voicemail (object 5). | Four Thursdays: "L. Renard, 4. Groceries." Today's entry is crossed through with "rang" beside it. | "Other truths": Colette kept visiting a family while the money story stayed intact. Opens the private scene with Colette. |
| 5 | The family voicemail (cassette_player, with its tape) | One of the thirty-one families, via Colette | Sideboard, between the binder and the camcorder, on top of the correspondence. | Placed. Plays once the player opens the correspondence (Prop_Correspondence). Louise Renard's message. | "My father's friends keep asking for the date. I've started saying it already happened." | The public case uses the count of thirty-one. The private scene keeps this voice. Links 4 and B. |
| 6 | Claire's suitcase (vintage_suitcase, one case) | Owen, through his late mother Claire | Floor by the west wall, between the end of the sideboard and the hall door. Monogram C.D.S., green ribbon on the handle. | Hidden. Locked. Claire left it after her last visit; Henri kept it in the archive room; Elise found it while digitizing. The key is under the reel tin (Prop_ReelTin) and can be taken after Camille asks Owen about the sale terms. | Claire's letter agreeing to lend the business money, and proof she was repaid. The family remembers her as the one who fled. | Owen's thread. Ending 4: Owen hands Nadia his copy of the letter. |
| 7 | The surveyor's binoculars (vintage_binocular) | Owen, through the buyer | East window sill. A luggage tag on the strap from the buyer's surveyor. | Placed. | Tag: "Site survey / east gate / Tuesday 08:15". With the memorial program (Prop_MemorialProgram, Henri died Monday) and the buyer's thanks at the bottom of the email thread Owen forwarded with the draft. | F3: Owen's urgency. H, the buyer's draft. |
| 8 | The flood life jacket (life_jacket) | Étienne | On a hook by the hall door, visible past the edge of the screen. | Placed. | The chapel's life jacket. One strap sewn back with blue thread. Étienne cut himself out of it after getting the staff out, and caught the buckle in his shirt. | Sets the flood timeline (eighteen months ago). Étienne's real courage, next to the promise he put in a drawer. Use in the sideboard scene. |
| 9 | The photographer's camera (Camera_01) | The company photographer | Sideboard, south end, by the goblets: the photographer's spare body. He shoots offscreen. | Placed. | The card propped against it (Prop_PortraitPriceCard): "Memorial portrait package. Additional households charged separately." On the back, in Colette's hand: "One household." The comedy beat of the evening. | Arrival ("sit for the photographer"). Endings 2 and 6 use the portrait: unhooking it, or the chair missing from the frame. |
| 10 | Henri's pocket watch (vintage_pocket_watch) | Henri, now Étienne | Hidden node Prop_PocketWatch at the sideboard by the goblets. | Later. Appears when the sideboard interview starts. | Colette gave him Henri's watch this morning as the heir's due. If Camille shows him the pledge, he can set it on the table. | Étienne's hurt and accountability. Who holds the watch at the end can mark the ending. |
| 11 | Henri's chess set (chess_set) | Henri and Nadia | Hidden node Prop_ChessSet: a 34 cm folding board on the window table. | Later. Appears in the chessboard preview. The bouquet has already moved offscreen to Mark_BouquetMoved; the player notices later that the flowers are gone from the window table (Mark_BouquetGap). | Their Sunday game, paused since the birthday. Nadia never made her move. | Nadia's bond with Henri. Ending 3 (she sits beside Camille at the review meeting). |

## Objects already in the room, with their meaning

| Object | Node | Belongs to | Meaning |
|---|---|---|---|
| Meeting binder | Prop_Binder | The family | Holds B, C, D and F. The core papers. |
| Camcorder | Prop_Camcorder | Elise | Her camera card holds the first take. |
| Table recorder | Prop_TableRecorder | Elise | The mic recording between takes (E). |
| Modern projector and screen | Prop_Projector, Prop_ProjectionSurface | The company | The screening. The update screen keeps the priest waiting. |
| Super 8 projector | Prop_ArchiveProjector | Elise | The family archive she digitised. One reel can hold Claire's home films, which ties it to Owen (object 6). |
| Grandfather clock | Furniture_GrandfatherClock | Colette | Dining room. Hands at 6:40, the time Henri died. Colette stopped it and will start it tomorrow. |
| Ancestor portrait | Decor_AncestorPortrait | The family | A photograph of Henri's grandfather. Owen's "Was he always that colour?" |
| Family photograph | Decor_FamilyPhotograph | Colette | Right of the hearth, heaviest frame Henri could buy. Henri, Colette, Camille, Elise, Étienne, Nadia and Owen in the garden (Yas's print). Taken down in E2; the wall behind is paler. |
| Reel tin | Prop_ReelTin | Elise | Beside the Super 8 projector. The suitcase key is under it. |
| Memorial program | Prop_MemorialProgram | The family | Beside the camcorder. Henri died on Monday (F3). |
| Place cards | in Dressing_Tabletop | Colette | The seating fight: the seat beside Colette meant for Camille's partner, and the offer to lead grace. |
| Tea set on the console | Dressing_ConsoleTea | Colette | Her hospitality. The plate she packs for Camille's partner. |
| Green velvet armchair | Furniture_ArmChair_Green | Colette | Where she says the rosary before the guests arrive. |
| Wine and goblets | Dressing_SideboardWine, Dressing_SideboardGoblets | Colette | The birthday bottle and the washed glasses, brought back out for the wake. |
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

## Answered by scenario 1.1

1. The voicemail and the appointment book are the same family: Louise Renard.
2. Henri died on Monday at 6:40.
3. The engraving reads "For N. Your move. Papa."
4. Owen recognizes the suitcase but has never read the letter.
