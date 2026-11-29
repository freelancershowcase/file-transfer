# Room Service · the cooking system

Version 0.1, 29 November 2026. Draft for Yas to approve. The decisions already taken are marked as decided. Everything marked "your call" waits for her answer.

## Decided

- Free cooking with orders (Yas, 29 Nov). Any ingredient, any real method. Guests judge the result against what they asked for and what Hope knows about them. The scripted story dishes still exist as the ones a guest is hoping for.
- Night 1 is built and playable first, then the system grows night by night.
- The pantry stays finite. Free cooking draws on the same ledger as the story dishes, and the story reservations stay protected.

## The idea in one paragraph

Every piece of food in the kitchen carries a few real numbers: how hot its centre is, how brown its surface is, how wet its surface is, how it's cut, how much salt is on it. Every pan and pot carries a heat setting and what's in it (dry, oil, water, stock). The game moves those numbers forward with simple rules taken from food science, and shows them only the way a cook would notice them: sound, colour, smell lines, how the food moves in the pan, and two tools Hope actually uses, a probe thermometer and a tasting spoon. There are no stars, scores or progress bars. The only verdict is the tray that comes back.

## What a piece of food knows

| Value | Range | What it drives |
| --- | --- | --- |
| Core temperature | °C | Doneness and food safety |
| Surface browning | 0 to 1 | Colour, flavour line, crust |
| Surface moisture | 0 to 1 | Whether it can brown at all, the sizzle sound |
| Cut | whole, peeled, halved, sliced, diced, minced | How fast heat gets in |
| Salt | grams | Taste line, "sin sal" orders |
| Fat taken up | grams | Greasy if too much (frying too cool) |
| Burnt | 0 to 1 | Bitter flavour line, smoke |
| Moved too early | yes/no | Torn fish skin, broken omelette |

## The rules, with where they come from

Each rule is a real behaviour the player can learn by watching and listening. Numbers are starting values for tuning.

### Browning needs a dry surface and real heat

Browning (the Maillard reaction) speeds up once the food's surface reaches about 140 to 165°C. Water at the surface holds the food at 100°C, which is why wet food steams instead of browning, and why you can't brown food by boiling it. Above roughly 180°C the surface starts to burn instead.

In the game: patting food dry is a real action. Crowding a pan adds steam and lowers browning. A wet fillet hisses loudly and stays pale until its surface water is gone.

### The sizzle is information

Wet food hitting hot oil is loud, and the noise fades as its surface water cooks off. Fluid-dynamics researchers have shown that the sound of hot oil bubbles tells you its temperature, the same thing cooks do when they dip a wet chopstick in oil and listen.

In the game: sizzle volume and crackle follow the surface water leaving the food. A good sear sounds loud, then settles to a steady fry. Silence in a hot pan means the food is drying out. Every sound cue also has a caption.

### Fish skin

Dry the skin well, lay the fish skin-side down in shimmering oil, press it for 10 to 30 seconds so it doesn't curl, and don't move it. The skin sticks at first and releases by itself once it's crisp. Most of the cooking happens skin-side down; flip once to finish.

In the game: the fillet is "stuck" until the skin's browning passes a threshold. Moving it before then tears the skin, and the tear stays on the plate. Hake is done when the flesh turns opaque and flakes. The food-safety line for fish is 63°C (145°F) or flesh that's opaque and flakes easily. Cooks often stop moist white fish a little below that and let it carry over; Hope's probe shows both.

### Eggs

Egg white starts setting around 60 to 65°C and yolk around 62 to 70°C; beaten egg sets slightly higher, around 69°C. A classic French omelette is cooked over medium-low heat while stirring and shaking constantly, so it stays pale with no browning and a soft inside. Brown freckles mean the pan was too hot. A browned country omelette is a different, equally valid dish (Jacques Pépin's point), so the game doesn't call it wrong: it matters only if the guest asked for the other kind.

In the game: 309's Menú 4 is a tortilla francesa, sin sal. Salt is tracked, so salting it is a real mistake on that ticket and nowhere else.

### Onions and garlic

The same onion can be sweated (low heat, a slightly crowded pan, soft and translucent in about 5 minutes when diced, 10 to 15 when sliced), sautéed (medium-high, light browning, a few minutes) or caramelised (low, slow, close to an hour). Garlic has little water and a lot of sugar, so it burns fast: as little as 15 seconds over high heat, about 30 over medium. It goes in after the onions, and once burnt it turns bitter.

In the game: garlic has its own burn timer. Burnt garlic adds a bitter line that the guest notices.

### Potatoes

Boiled potatoes start in cold salted water so the outside and centre heat together. Dropped into boiling water, the outside goes mushy before the centre is done. America's Test Kitchen found cold-start potatoes were also creamier, and even finished sooner.

In the game: the centre lags the outside. A knife-test action tells you when it slides in.

### Lentils

Brown lentils need about 20 to 30 minutes at a gentle simmer. A hard boil splits them into mush. Whether early salt toughens their skins is disputed: some cooks say it does, others say that's a myth. The game gives early salt only a small effect, so nobody gets punished for one side of a real argument.

### Frying

Crisp fried potatoes are fried twice: once around 150°C to cook through, then hot, around 190°C, to crisp. Wet potatoes splatter and won't crisp. Frying too cool makes food greasy.

### Olive oil

Extra virgin olive oil smokes somewhere around 190 to 210°C, depending on the oil. A 2018 lab study found it more stable under heat than seed oils, so smoke point is a weak guide to what's "safe". In the game, smoke means the pan is too hot for garlic and eggs, not that olive oil is wrong for frying.

### Safe temperatures

The US food-safety chart: poultry 74°C (165°F), fish 63°C (145°F), egg dishes 71°C (160°F), leftovers reheated to 74°C (165°F). The script already says returned food is never re-served and frozen food is thawed for its stated service.

Your call: what happens if the player tries to send chicken under 74°C? (a) Hope refuses to send it, with a short line. (b) It can be sent, and the guest's return shows it. (c) No check at all.

## Free cooking: how the routes work

Any ingredient can go through any method the kitchen has: raw prep, boil, simmer, poach, steam (lid on), sweat, sauté, sear, shallow fry, deep fry, bake, toast, reheat. The plate is then read as a dish:
- Known combinations get their real name: hake seared skin-side with boiled potatoes and green garlic-parsley sauce is merluza a la plancha.
- Anything else gets a plain description built from what's on the plate: "seared hake, fried potatoes, lemon".

Each guest's order is one of four kinds, all from the script:

| Kind | Example | What counts |
| --- | --- | --- |
| Exact | Graham's club sandwich | Did you make what he named? |
| Open | Inés: "whatever you recommend" | Anything good; what she eats tells you about her |
| Rules | Salma: "anything warm, no pork" | Warm, and nothing that touched pork. Separate board and pot are tracked |
| Coded | 309: "Menú 4, sin sal" | Work out the dish, then respect the rule |

What decides how a tray comes back:
1. Did it meet the order and its rules?
2. Was it cooked well (doneness, seasoning, burnt or not)?
3. Did it arrive hot? The lift ride cools food. Warm plates and a cover slow that down.
4. Does it fit what Hope has learned about this guest? These preferences are discovered, never shown as stats.

The answer comes only through the returned tray: clean plate, a quarter left, the fish untouched, the bread wrapped, a note. That keeps the bible's rule that Hope reads people through their trays.

## What the player does with their hands

Wash and pat dry. Peel. Cut (the cut changes cooking speed). Season with a pinch, a spoon or none. Pour oil. Set the heat dial. Lid on or off. Stir, shake, press, flip. Taste with a spoon (Hope says one short line about salt, acid or doneness). Probe for core temperature. Warm plates. Plate and arrange. Cover. Send.

Every hold action has a toggle option, and story decisions pause the clock, as the script already requires.

## Time

Short actions run close to real time (a sear takes about two real minutes). Long ones (simmering lentils, the goat stock) run in compressed story time while the player does other tasks, as the script asks: "a labelled time ellipsis, not long real waits".

Your call: is a two-minute real-time sear too slow, or right?

## New ingredients: proposal, nothing added yet

More ingredients mean more routes. Each fits the closing-hotel pantry (stock that was already there, no deliveries) and the existing look. Each one also costs 3D work, so pick the ones you want:

| Ingredient | Why it adds routes |
| --- | --- |
| Butter, one block | The classic French omelette uses it; sauces; a real choice next to olive oil |
| Chorizo | The first pork in the kitchen, so "no pork" becomes a real risk to manage with separate boards |
| Tinned tuna and sardines | Spanish pantry staples: quick cold plates, toast toppings |
| Dried chickpeas | Need soaking overnight, so the player plans a night ahead |
| Fideos (thin noodles) | Andalusian fish broths, a second route for the caldillo stock |
| Manchego wedge | Fillings, toast, a plate for someone who can't face cooking |
| Fresh mint and green tea | Moroccan mint tea for Salma at 3am: a small, kind route |
| Honey | Tea, baked apple, toast |
| Green peppers and piquillos in a jar | Colour, sofrito, a vegetarian main |
| Saffron, a tiny tin | Precious and limited: using it is a choice |

## Sources

- [Maillard reaction temperature range, Jessica Gavin](https://www.jessicagavin.com/maillard-reaction/)
- [Why wet food can't brown, MasterClass](https://www.masterclass.com/articles/maillard-reaction-explained)
- [Dryness and temperature control browning, Modernist Cuisine](https://modernistcuisine.com/mc/the-maillard-reaction/)
- [Burning above about 180°C, Escoffier](https://www.escoffier.edu/?p=7399)
- [Egg coagulation temperatures, Modern Pastry (BCcampus)](https://opentextbc.ca/modernpastryandplateddesserts/chapter/coagulation/)
- [Beaten egg sets around 69°C, Hong Kong EDB](https://www.edb.gov.hk/attachment/en/curriculum-development/kla/technology-edu/resources/technology-and-living/STEM02_Proteins_Eng.pdf)
- [Jacques Pépin's two omelettes, PBS](https://www.pbs.org/wnet/americanmasters/learn-jacques-pepins-famous-omelette-techniques/8589/)
- [French omelette heat and colour, Saveur](https://www.saveur.com/culture/france-omelet-breakfast/)
- [Crispy fish skin: dry, press, don't move, RecipeTin Eats](https://www.recipetineats.com/how-to-cook-fish-with-crispy-skin/)
- [Skin releases when crisp, Blue Apron](https://blog.blueapron.com/crispy-fish-skin/)
- [Safe minimum internal temperatures, FoodSafety.gov](https://www.foodsafety.gov/print/pdf/node/10)
- [Fish 145°F or opaque and flakes, UC ANR](https://ucanr.edu/sites/MFPOC/Food_Safety/cook)
- [Sweating onion times, The Daily Meal](https://www.thedailymeal.com/1544383/how-long-take-sweat-onions/)
- [Sweat, sauté, caramelise, Reluctant Gourmet](https://reluctantgourmet.com/cooking-onions-at-home/)
- [Garlic burn times, The Takeout](https://www.thetakeout.com/1739231/why-garlic-burns-how-to-fix/)
- [Cold-start potatoes, America's Test Kitchen](https://www.americastestkitchen.com/how-tos/5964-boiling-potatoes)
- [Brown lentil times, Food Network](https://www.foodnetwork.com/recipes/articles/how-to-cook-lentils)
- [Salt and lentils, both sides: Cookie and Kate](https://cookieandkate.com/perfect-lentils-recipe/) and [Culinary Hill](https://www.culinaryhill.com/?p=132201)
- [Double frying, NPR](https://www.npr.org/sections/thesalt/2016/03/24/470396393/fry-and-fry-again-the-science-secrets-to-the-double-fry)
- [Olive oil smoke point and stability, Mediterranean Dish](https://www.themediterraneandish.com/cooking-with-olive-oil) and [North American Olive Oil Association](https://www.aboutoliveoil.org/evoo-most-stable-cooking-oil)
- [The sound of frying oil, Physics Today](https://physicstoday.aip.org/news/the-sound-of-deep-frying) and [NPR](https://www.npr.org/2021/11/17/1056212520/how-do-you-know-if-the-oil-is-hot-enough-to-cook-this-thanksgiving)
