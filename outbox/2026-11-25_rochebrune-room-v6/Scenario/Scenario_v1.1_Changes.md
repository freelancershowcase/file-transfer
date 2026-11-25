# The Second Toast: scenario 1.1 changes

Continuity fixes only. The plot, the proofs, the endings and the tone are unchanged.

## Story text

| # | Where | Was | Now |
|---|---|---|---|
| 1 | Backstory, three weeks ago | No reason for Colette's "keep that running" | Colette wanted proof that selling the house was Nadia's idea, in case the family could still be talked out of it. |
| 1 | Arrival, Elise | "Nadia… asked me to keep it." | "Colette asked me to keep it running. Nadia asked me to keep the file." |
| 2 | Backstory and F2 | Claire's suitcase at Rochebrune, unexplained | Claire left it after her last visit. Henri kept it locked in the archive room. Elise found it while digitizing and brought it down with the stored birthday furniture. |
| 3 | F3 | The buyer's private thank-you to Owen sat in the family binder | Owen forwarded the buyer's draft to the family without trimming the email thread. The thank-you is at the bottom. |
| 4 | Backstory | "the hall clock" | "the dining-room clock" |
| 5 | Étienne at the sideboard | "got the zip stuck in my shirt" (twice) | "got the buckle caught in my shirt". The repair is on one strap. |
| 6 | Cigarette case | Engraving "Twenty years. Your move. Papa." | Engraving "For N. Your move. Papa." Henri gave her the case twenty years ago. She quit sixteen years ago and kept the case. |
| 7 | Arrival | A camera "from the sideboard" finding focus | The sound comes from beyond the frame. The camera on the sideboard is the photographer's spare, with the price card propped against it. |
| 8 | Arrival | "settings menu above Henri's chair" | "On the screen above the sideboard, the projector is installing update 3 of 7." The test plays when the update finishes. |
| 9 | Arrival | Place cards "at the console"; Colette in the armchair indicating "the card beside her" | Colette leaves the armchair for her place beside the head chair. The cards are on the table. The tea stays at the console. |
| 10 | Chessboard meeting | "reveals the chess set on the window table" | Nadia moves the bouquet to the window sill and sets Henri's folding chessboard on the window table. |
| 11 | Arrival | "Which take did she give you?" | "Which take did Colette give you?" Colette left the approved edit at the desk, labelled in her hand. |
| 12 | E3 | "First review" | "The first Thursday check. The ninety-day review is still weeks away." |
| 13 | Rest of the room | "Henri's father" in the portrait | A photograph of Henri's grandfather. |
| 14 | F1 | No mention that the wake falls on Colette's Thursday | Today's page reads L. Renard, 4, crossed through, with "rang" beside it. |
| 15 | Corroboration G and handoff | Chair change "pending" | Footage v02 shows it. |

## Room and footage

- Birthday footage v02. In the original take, an ordinary spare chair stands empty at Étienne's mark. In the approved take, Étienne sits on Nadia's scuffed chair, and her place card stands up from the back slat beside his head. Audio and captions are unchanged from v01. The new fireplace's flames move in both takes.
- Grandfather clock hands set to 6:40.
- New nodes:

| Node | What it is |
|---|---|
| Prop_ReelTin | Reel tin, with the suitcase key under it |
| Prop_MemorialProgram | Memorial program, beside the camcorder |
| Decor_FamilyPhotograph | Removable family photograph in a heavy gilt frame, right of the hearth |
| Mark_BouquetMoved | Where the bouquet goes when the chess set appears |

- Hidden nodes, which start hidden: Prop_PocketWatch at the sideboard, and Prop_ChessSet as a 34 cm folding board on the window table.
- Suitcase: green ribbon on the handle.
- Story properties on each node, exported to Godot as extras: story_id, owner, state, unlock, start_hidden and note.

## Update, 25 November 2026

| Where | Before | After |
| --- | --- | --- |
| Chessboard preview | Nadia moves the bouquet during the preview | She moves it before the preview, while Camille looks elsewhere. The move is never shown; the player notices later that the flowers have gone from the window table. |
| Family photograph | Placeholder print | Yas's garden photograph of the family with Henri and Colette. |
