class_name CookSim
extends RefCounted
## Room Service cooking model (doc 06, v0.2). Each food piece carries a few real numbers and
## simple rules from food science move them on. The player never sees the numbers, only sound,
## colour, smell lines, the probe and the tasting spoon. Values are starting points for tuning.

enum Heat { OFF, LOW, MEDIUM_LOW, MEDIUM, MEDIUM_HIGH, HIGH }
const HEAT_TARGET_C := {Heat.OFF: 20.0, Heat.LOW: 120.0, Heat.MEDIUM_LOW: 150.0, Heat.MEDIUM: 180.0, Heat.MEDIUM_HIGH: 205.0, Heat.HIGH: 240.0}

# Browning (Maillard) speeds up between about 140 and 165°C at the surface; burning starts near 180°C.
const BROWN_START := 140.0
const BROWN_FULL := 165.0
const BURN_START := 180.0
const SAFE_CHICKEN := 74.0   # USDA poultry; Hope won't send chicken below this
const SAFE_FISH := 63.0      # USDA fish, or opaque and flaking

## Thickness in millimetres by cut, used for how fast heat reaches the centre.
const CUT_MM := {"whole": 0.0, "peeled": 0.0, "halved": 0.0, "sliced": 4.0, "diced": 8.0, "minced": 2.0, "beaten": 8.0}

## Per-ingredient behaviour. whole_mm = thickness when whole; moisture = surface water after washing
## (patting dry brings it down to 0.2); brown_mult / burn_mult / burn_at = how fast the surface browns and burns.
const KINDS := {
	"hake_fresh": {"whole_mm": 25.0, "moisture": 1.0, "brown_mult": 1.0, "burn_mult": 1.0, "burn_at": 190.0, "skin": true},
	"hake_reserved": {"whole_mm": 25.0, "moisture": 1.2, "brown_mult": 1.0, "burn_mult": 1.0, "burn_at": BURN_START, "skin": true},
	"chicken": {"whole_mm": 22.0, "moisture": 0.8, "brown_mult": 1.0, "burn_mult": 1.0, "burn_at": BURN_START},
	"potato": {"whole_mm": 45.0, "moisture": 0.6, "brown_mult": 0.8, "burn_mult": 1.0, "burn_at": BURN_START},
	"onion": {"whole_mm": 60.0, "moisture": 0.9, "brown_mult": 0.6, "burn_mult": 0.8, "burn_at": 190.0},
	"garlic": {"whole_mm": 12.0, "moisture": 0.15, "brown_mult": 6.0, "burn_mult": 6.0, "burn_at": 165.0},
	"egg": {"whole_mm": 8.0, "moisture": 0.5, "brown_mult": 1.4, "burn_mult": 1.0, "burn_at": BURN_START, "egg": true},
	"bacon": {"whole_mm": 3.0, "moisture": 0.5, "brown_mult": 1.6, "burn_mult": 1.2, "burn_at": BURN_START, "pork": true},
	"sausage": {"whole_mm": 24.0, "moisture": 0.4, "brown_mult": 1.0, "burn_mult": 1.0, "burn_at": BURN_START, "pork": true},
	"bread": {"whole_mm": 12.0, "moisture": 0.1, "brown_mult": 2.0, "burn_mult": 1.5, "burn_at": 175.0},
	"lentils": {"whole_mm": 3.0, "moisture": 1.0, "brown_mult": 0.0, "burn_mult": 1.0, "burn_at": 200.0, "pulse": true},
}

class FoodItem:
	var key: String
	var cut := "whole"
	var grams := 100.0
	var core_c := 5.0          # straight from a 3°C fridge, warming a little on the board
	var surface_c := 5.0
	var moisture := 1.0
	var brown := 0.0           # 0 pale .. 1 deep brown
	var burnt := 0.0           # 0 .. 1, bitter above ~0.15
	var salt_g := 0.0
	var salted_at_min := -1.0  # minute of cooking when salt went in (for the lentil argument)
	var mush := 0.0            # outside cooked to pieces while the centre lagged
	var tender := 0.0          # pulses: 0 hard .. 1 tender
	var split := 0.0           # pulses burst by a hard boil
	var stuck := false         # skin still bonded to the pan
	var torn := false          # moved before it released
	var pork_contact := false  # touched a board, pan or oil that had pork
	var stir := 0.0            # 0 untouched .. 1 stirred and shaken constantly
	var minutes := 0.0
	var precooked := false     # cooked earlier in the day: boiled potatoes, roast chicken, cooked lentils
	func _init(k: String, c := "whole", g := 100.0) -> void:
		key = k; cut = c; grams = g
		var kind: Dictionary = KINDS.get(k, {})
		moisture = kind.get("moisture", 0.8)
		if kind.get("pork", false): pork_contact = true
	func kind() -> Dictionary:
		return KINDS.get(key, {})
	func thickness_mm() -> float:
		var t: float = CUT_MM.get(cut, 0.0)
		return t if t > 0.0 else float(kind().get("whole_mm", 20.0))
	func pat_dry() -> void:
		moisture = min(moisture, 0.2)

class Cookware:
	var name := "pan"
	var medium := "dry"         # dry, oil, butter, water, stock
	var heat: int = Heat.OFF
	var temp_c := 20.0          # pan surface, or the liquid
	var lid := false
	var contents: Array = []
	var had_pork := false
	func _init(n := "pan", m := "dry", start_c := 20.0) -> void:
		name = n; medium = m; temp_c = start_c
	func liquid() -> bool:
		return medium == "water" or medium == "stock"

## Advance one cookware by dt seconds. Returns the sizzle loudness 0..1 for the sound system.
static func step(pan: Cookware, dt: float) -> float:
	var target: float = HEAT_TARGET_C[pan.heat]
	var load := 0.0
	for f in pan.contents:
		load += (f.grams / 400.0) * (0.3 + f.moisture)
	if pan.liquid():
		# A pot of liquid heats slowly and stops at a simmer or boil; a lid speeds it up.
		var cap := 100.0 if pan.heat >= Heat.MEDIUM else (96.0 if pan.heat >= Heat.LOW else 20.0)
		var tau := 420.0 if not pan.lid else 300.0
		pan.temp_c += (min(target, cap) - pan.temp_c) * (dt / tau)
	else:
		# A heavy pan heats over ~40 s; wet and crowded food pulls it down.
		pan.temp_c += (target - pan.temp_c) * (dt / 40.0) - load * 0.6 * dt
		pan.temp_c = max(pan.temp_c, 20.0)
	var sizzle := 0.0
	for f in pan.contents:
		if pan.had_pork: f.pork_contact = true
		if f.pork_contact and pan.contents.size() > 0: pan.had_pork = true
		sizzle += _step_food(f, pan, dt)
	if not pan.liquid():
		pan.temp_c -= sizzle * 6.0 * dt   # boiling off surface water takes heat out of the pan
	return clamp(sizzle, 0.0, 1.0)

static func _step_food(f: FoodItem, pan: Cookware, dt: float) -> float:
	var kind := f.kind()
	f.minutes += dt / 60.0
	var evap := 0.0
	var contact := pan.temp_c
	var one_sided := 0.22      # a pan heats one face; a liquid wraps the whole piece
	if pan.liquid():
		f.surface_c = pan.temp_c
		f.moisture = 1.0
		one_sided = 1.0
	else:
		if pan.medium == "dry": contact = pan.temp_c * 0.85
		else: contact = pan.temp_c * (0.88 if f.thickness_mm() >= 15.0 else 0.97)   # a thick wet piece stays cooler at the surface than a thin slice
		# Water at the surface holds it at 100°C until it has boiled off.
		if f.moisture > 0.02 and contact > 100.0:
			evap = (contact - 100.0) * 0.0009
			f.moisture = max(0.0, f.moisture - evap * dt)
			f.surface_c = 100.0
		else:
			f.surface_c += (contact - f.surface_c) * min(1.0, dt / 4.0)
		if f.core_c < 60.0:
			f.moisture = min(1.0, f.moisture + 0.0008 * dt)  # cooking flesh pushes a little water out
		# Stirring and shaking keep the surface from sitting on the hot metal.
		var exposure := 1.0 - 0.85 * f.stir
		if f.surface_c > BROWN_START:
			var rate: float = 0.004 * (min(f.surface_c, BROWN_FULL) - BROWN_START) / (BROWN_FULL - BROWN_START)
			if f.surface_c > BROWN_FULL: rate *= 1.0 + (f.surface_c - BROWN_FULL) / 40.0
			f.brown = min(1.0, f.brown + rate * float(kind.get("brown_mult", 1.0)) * exposure * dt)
		var burn_at: float = kind.get("burn_at", BURN_START)
		if f.surface_c > burn_at:
			f.burnt = min(1.0, f.burnt + 0.01 * (f.surface_c - burn_at) / 20.0 * float(kind.get("burn_mult", 1.0)) * exposure * dt)
		if kind.get("skin", false):
			f.stuck = f.brown < 0.6   # skin bonds to the pan, then lets go once crisp
	# Heat reaches the centre more slowly the thicker the piece.
	var k := 4.0 / pow(f.thickness_mm(), 2.0) * one_sided
	var heat_source := f.surface_c if not pan.liquid() else pan.temp_c
	f.core_c += (heat_source - f.core_c) * min(1.0, k * dt)
	if pan.liquid() and f.key == "potato":
		# Dropped into already-hot water, the outside cooks to pieces before the centre is done.
		if pan.temp_c > 95.0 and f.core_c < 80.0:
			f.mush = min(1.0, f.mush + 0.0012 * (95.0 - (f.core_c * 0.5)) / 50.0 * dt)
	if kind.get("pulse", false) and pan.liquid():
		if pan.temp_c >= 94.0:
			var t := dt / 1500.0     # brown lentils: about 20 to 30 minutes at a gentle simmer
			if f.salted_at_min >= 0.0 and f.salted_at_min < 10.0: t *= 0.92   # disputed; kept small
			f.tender = min(1.0, f.tender + t)
		if pan.heat >= Heat.HIGH and pan.temp_c >= 99.0:
			f.split = min(1.0, f.split + dt / 900.0)   # a hard boil bursts them
	return evap * 6.0 * (f.grams / 150.0)

## Moving or flipping a fillet before the skin lets go tears it.
static func move(f: FoodItem) -> void:
	if f.stuck:
		f.torn = true

static func season(f: FoodItem, grams: float) -> void:
	f.salt_g += grams
	if f.salted_at_min < 0.0:
		f.salted_at_min = f.minutes

## Short words for the probe and the tasting spoon. Hope speaks plainly.
static func probe_c(f: FoodItem) -> int:
	return int(round(f.core_c))

static func can_send(f: FoodItem) -> Dictionary:
	if f.key == "chicken" and not f.precooked and f.core_c < SAFE_CHICKEN:
		return {"ok": false, "line": "Not yet. Chicken goes up at seventy-four."}
	return {"ok": true, "line": ""}

## What the guest finds on the plate. Returns a list of plain tags the tray logic reads.
static func assess(f: FoodItem) -> Array:
	var tags := []
	match f.key:
		"hake_fresh", "hake_reserved":
			if f.core_c < 50.0: tags.append("fish_underdone")
			elif f.core_c <= 65.0: tags.append("fish_moist")
			elif f.core_c > 70.0: tags.append("fish_dry")
			if f.brown >= 0.6 and not f.torn: tags.append("skin_crisp")
			if f.torn: tags.append("skin_torn")
		"chicken":
			if not f.precooked and f.core_c < SAFE_CHICKEN: tags.append("chicken_unsafe")
			elif f.core_c > 85.0: tags.append("chicken_dry")
		"egg":
			var set_frac: float = clamp((f.core_c - 62.0) / 13.0, 0.0, 1.0)
			if f.cut == "beaten" and set_frac >= 0.3: tags.append("egg_soft")   # a French omelette is soft inside on purpose
			elif set_frac < 0.5: tags.append("egg_runny")
			elif set_frac < 0.95: tags.append("egg_soft")
			else: tags.append("egg_firm")
			tags.append("egg_pale" if f.brown < 0.08 else "egg_browned")
		"potato":
			if not f.precooked and f.core_c < 88.0: tags.append("potato_hard_centre")
			if f.mush > 0.25: tags.append("potato_broken")
		"lentils":
			if f.tender < 0.8: tags.append("lentils_hard")
			if f.split > 0.4: tags.append("lentils_mushy")
	if f.burnt > 0.15: tags.append("bitter" if f.key == "garlic" else "burnt")
	if f.salt_g > 0.0: tags.append("salted")
	if f.pork_contact: tags.append("pork")
	return tags

## Read a plate against an order. order: {kind, dish, rules: ["no_pork", "no_salt", "warm"]}.
## Returns the tray: "clean", "mostly", "picked", "untouched", plus the reasons it can show.
static func judge(plate: Array, order: Dictionary, arrive_c: float) -> Dictionary:
	var tags := []
	for f in plate:
		tags.append_array(assess(f))
	var rules: Array = order.get("rules", [])
	var bad := 0
	var reasons := []
	if "no_pork" in rules and "pork" in tags:
		return {"tray": "untouched", "reasons": ["pork"]}
	if "chicken_unsafe" in tags:
		return {"tray": "untouched", "reasons": ["chicken_unsafe"]}
	if "no_salt" in rules and "salted" in tags:
		bad += 2; reasons.append("salted")
	if "warm" in rules and arrive_c < 50.0:
		bad += 1; reasons.append("cold")
	for t in ["fish_dry", "fish_underdone", "skin_torn", "potato_hard_centre", "potato_broken", "lentils_hard", "lentils_mushy", "burnt", "bitter", "egg_runny"]:
		if t in tags:
			bad += 1; reasons.append(t)
	var tray := "clean" if bad == 0 else ("mostly" if bad == 1 else ("picked" if bad <= 3 else "untouched"))
	return {"tray": tray, "reasons": reasons, "tags": tags}

## Food cools in the lift. Warm plates and a cover slow it down. Returns the temperature on arrival.
static func lift_cooling(start_c: float, minutes: float, warm_plate: bool, covered: bool) -> float:
	var k := 0.11
	if warm_plate: k *= 0.7
	if covered: k *= 0.55
	return 20.0 + (start_c - 20.0) * exp(-k * minutes)
