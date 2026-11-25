# A Toast to Whom? · full-length character prompts

The game seats people at the table using their portrait busts. People who stand (at the window, the sideboard, the hearth) need a full-length picture. Make one per person with ChatGPT, then drop it into the project:

`characters/<name>/<name>_standing.png`, for example `characters/nadia/nadia_standing.png`.

The game picks it up the next time you press F5. It trims empty space around the figure and scales them to their height, so the exact framing doesn't matter. Their heights are set in `story/staging.json`.

## How to run each prompt

1. Start a new ChatGPT chat for each person, so details don't leak between characters.
2. Attach that person's portrait from `characters/<name>/` (the default face listed below) and the expression guide `Character_Expression_Guide.jpg`.
3. Paste the shared part, then that person's block.
4. Check the result against the portrait: same face, hair and clothes. Ask for a fix in the same chat if anything drifts.
5. Download it as PNG. The background must be transparent; if it comes back on white, reply "Make the background transparent and give me the PNG."

## Shared part (paste first, every time)

Make a full-length picture of the person in the attached portrait, for a 2.5D mystery game set at a wake in a Belgian country house dining room.

- Same face, hair, age, skin tone and clothing as the portrait. Match the painted, realistic style of the portrait and the expression guide exactly.
- Full body, head to feet, nothing cropped. They stand upright on an invisible floor, facing the viewer, body turned about 15 degrees, arms relaxed.
- Transparent background. No floor, no shadow on the ground, no props except the one named below.
- Soft, warm light from a table lamp on the viewer's left, a little low and dim, like an evening room lit by lamps and a fire. No rim light, no glow.
- Tall portrait canvas, 1024 × 1536. Leave a small even margin around the figure.
- Mourning clothes for a wake: dark, well kept, nothing shiny.

## Colette De Smet

Attach `colette_hosting.png`. Height 1.62 m.

Henri's widow, late seventies, short silver hair, small gold earrings and a small gold cross on a chain. Dark green velvet suit: fitted jacket and wide velvet trousers, a dark pinstriped high-necked blouse underneath, black lace-up ankle boots. She holds a dark wooden rosary loosely in her right hand. Expression: the host's polite half-smile from the portrait.

## Étienne De Smet

Attach `etienne_composed.png`. Height 1.82 m.

Henri's grandson, early forties, lean, wavy brown hair. Navy suit, grey shirt, dark green tie, black oxford shoes. Hands empty, one slightly forward as if about to offer it. Expression: composed, the practised calm from the portrait.

## Nadia De Smet

Attach `nadia_assessing.png`. Height 1.71 m.

Henri's daughter from his first marriage, around sixty, short grey-black curls, small stud earrings. Charcoal blazer over a grey high-necked ruched blouse, charcoal trousers, black low heels. Arms loosely folded. Expression: assessing, measuring how much the other person already knows.

## Owen Mercer

Attach `owen_sociable.png`. Height 1.86 m.

Henri's American grandson, about forty, tousled sandy hair and stubble. Navy jacket over a light blue shirt, dark red tie pulled loose, charcoal trousers, brown leather shoes. He holds a phone, screen down, in his left hand. Expression: the sociable grin from the portrait, a little tired.

## Elise Han

Attach `elise_appraising.png`. Height 1.65 m.

Camille's stepsister, late thirties, black chin-length bob. Taupe tweed blazer, burgundy crew-neck top, matching taupe tweed trousers, dark flat shoes. She holds a small SD card between two fingers of her right hand. Expression: appraising, the look of someone who knows which take you were given.

## Later, if you want more life in the room

Each person can also get a listening version in profile (turned 70 degrees to the side). Use the same prompt with "body turned 70 degrees to the viewer's right, listening" and save it as `<name>_standing_listening.png`. I'll wire those in when they exist.
