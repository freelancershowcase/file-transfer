class_name Pantry
extends RefCounted
## The finite pantry and the story's booked dishes. Port of pantry_core.py (fixed 29 Nov 2026).
## Nothing is ever restocked. Story reservations (flan eggs, reserved hake, the last apple,
## the final goat) are protected from free cooking. Data lives in res://data/pantry.json.

var data: Dictionary
var night := 1
var stock := {}          # key -> float, in the unit named in data.stock[key][1]
var work := {}           # portion id -> {key, amount, state, used, cut, cook}
var jobs := {}           # ticket -> {recipe, state, minutes, cut, cook, chilled, output_committed}
var events: Array = []
var flags := {"crust_known": false, "jar_opened": false, "flan_chilled": false}
var flan_served := {}
var next_id := 1

func _init(path := "res://data/pantry.json") -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string(path))
	for k in data.stock:
		stock[k] = float(data.stock[k][0])

func unit(key: String) -> String:
	return data.stock[key][1]

func recipe(key: String) -> Dictionary:
	return data.recipes[key]

func _batch_made() -> bool:
	for j in jobs.values():
		if j.recipe == "flan_batch":
			return true
	return false

## How much of a key is held back for a later story moment.
func protected_amount(key: String, for_recipe := "") -> float:
	if not _batch_made() and for_recipe != "flan_batch":
		if key == "egg" and night <= 2: return 3.0
		if key == "milk" and night <= 2: return 500.0
	if key == "hake_reserved" and night < 4: return 1.0
	if key == "goat":
		if night < 6: return 600.0
		if night == 6: return 250.0
		return 0.0
	if key == "apple" and night == 3: return 1.0
	return 0.0

func available(key: String, for_recipe := "") -> float:
	return max(0.0, stock.get(key, 0.0) - protected_amount(key, for_recipe))

func _log(e: Dictionary) -> void:
	events.append(e)

## Take a raw amount for free cooking. Returns the portion id, or "" with an error in last_error.
var last_error := ""
func take(key: String, amount: float) -> String:
	last_error = ""
	if not stock.has(key) or amount <= 0.0:
		last_error = "Choose a positive stocked quantity"; return ""
	if key == "pepper_blend":
		if night != 7:
			last_error = "Hope keeps this jar sealed until night seven"; return ""
		if not _has_job("final_goat_stock", 2):
			last_error = "The jar opens only for the final soup, once the goat stock is tender"; return ""
	if key == "flan" and not flags.flan_chilled:
		last_error = "Flans have not chilled"; return ""
	if available(key) + 1e-6 < amount:
		last_error = "Not enough " + key.replace("_", " "); return ""
	stock[key] -= amount
	var id := "portion_%d" % next_id
	next_id += 1
	work[id] = {"key": key, "amount": amount, "state": 0, "used": false, "cut": 0.0, "cook": 0.0}
	if key == "pepper_blend":
		flags.jar_opened = true
	_log({"action": "take", "key": key, "amount": amount, "id": id})
	return id

func _has_job(recipe_key: String, min_state: int) -> bool:
	for j in jobs.values():
		if j.recipe == recipe_key and j.state >= min_state:
			return true
	return false

## Reserve a booked dish for a ticket. Uses already-taken portions first, then the pantry.
## Either everything is charged or nothing is.
func reserve(recipe_key: String, ticket: String) -> bool:
	last_error = ""
	var r := recipe(recipe_key)
	var tonight := false
	for n in r.nights:   # JSON numbers load as floats
		if int(n) == night: tonight = true
	if not tonight:
		last_error = "Not available tonight"; return false
	if jobs.has(ticket):
		last_error = "That ticket is already in the kitchen"; return false
	if r.get("knowledge", false) and not flags.crust_known:
		last_error = "Ask 309 for the topping first"; return false
	if recipe_key == "flan_batch" and _batch_made():
		last_error = "There is only one batch of six flans"; return false
	if recipe_key == "flan_pair":
		if not flags.flan_chilled:
			last_error = "Bake and chill the flans first"; return false
		if flan_served.get(str(night), 0) >= 2:
			last_error = "Two flans are already booked tonight"; return false
	if r.has("requires") and not _has_job(r.requires, 2):
		last_error = "The goat stock must be tender before the spice goes in"; return false
	var plan := {}
	var withdraw := {}
	for key in r.cost:
		var need: float = r.cost[key]
		for id in work:
			var p: Dictionary = work[id]
			if p.key == key and not p.used and p.state < 4 and p.amount > 0.0 and need > 1e-6:
				var used: float = min(p.amount - plan.get(id, 0.0), need)
				if used > 0.0:
					plan[id] = plan.get(id, 0.0) + used
					need -= used
		if available(key, recipe_key) + 1e-6 < need:
			var sub: String = data.substitutes.get(key, "")
			if sub != "" and need > 0.0 and available(sub, recipe_key) - withdraw.get(sub, 0.0) + 1e-6 >= need:
				withdraw[sub] = withdraw.get(sub, 0.0) + need
				continue
			last_error = "Not enough " + key.replace("_", " "); return false
		withdraw[key] = withdraw.get(key, 0.0) + max(0.0, need)
	for id in plan:
		work[id].amount -= plan[id]
		if work[id].amount < 1e-6:
			work[id].used = true
	for key in withdraw:
		stock[key] -= withdraw[key]
	if recipe_key == "flan_pair":
		flan_served[str(night)] = flan_served.get(str(night), 0) + 2
	if recipe_key == "pepper_infusion":
		flags.jar_opened = true
	jobs[ticket] = {"recipe": recipe_key, "state": 0, "minutes": 0.0, "cut": 0.0, "cook": 0.0, "chilled": false, "output_committed": false}
	_log({"action": "reserve", "recipe": recipe_key, "ticket": ticket, "withdraw": withdraw, "transferred": plan})
	return true

func prepare(ticket: String) -> bool:
	var j: Dictionary = jobs[ticket]
	if j.state != 0:
		last_error = "Prepare this ticket once"; return false
	j.cut = 1.0
	j.state = 2 if recipe(j.recipe).get("already_cooked", false) else 1
	return true

func cook(ticket: String, minutes: float) -> bool:
	var j: Dictionary = jobs[ticket]
	var r := recipe(j.recipe)
	if j.state != 1:
		last_error = "Prepare the ticket before cooking"; return false
	j.minutes += minutes
	j.cook = min(1.0, j.minutes / max(1.0, float(r.minutes)))
	if j.minutes >= float(r.minutes):
		j.state = 2
		if r.has("batch_output") and not j.output_committed:
			for key in r.batch_output:
				stock[key] = stock.get(key, 0.0) + float(r.batch_output[key])
			j.output_committed = true
	return true

func chill(ticket: String) -> bool:
	var j: Dictionary = jobs[ticket]
	if j.recipe != "flan_batch" or j.state < 2:
		last_error = "Bake the six flans before chilling"; return false
	j.chilled = true
	flags.flan_chilled = true
	return true

func plate(ticket: String) -> bool:
	var j: Dictionary = jobs[ticket]
	if j.state != 2 or j.recipe == "flan_batch":
		last_error = "Finish cooking before plating"; return false
	j.state = 3
	return true

func serve(ticket: String) -> bool:
	var j: Dictionary = jobs[ticket]
	if j.state != 3:
		last_error = "Plate before serving"; return false
	j.state = 4      # returned food never goes back into stock
	return true

## Start the next night. Nothing is restocked; dated stock is cleared and logged.
func advance() -> bool:
	if night >= 7:
		last_error = "Night seven is the last"; return false
	night += 1
	var expired := []
	for key in data.expiry.get(str(night), []):
		if stock.get(key, 0.0) > 0.0:
			expired.append([key, stock[key]])
			stock[key] = 0.0
		for p in work.values():
			if p.key == key and not p.used:
				p.used = true
				p.state = 4
	# Chickpeas put to soak are ready the next night.
	if stock.get("chickpeas_soaking", 0.0) > 0.0:
		stock["chickpeas_soaked"] = stock.get("chickpeas_soaked", 0.0) + stock["chickpeas_soaking"]
		stock["chickpeas_soaking"] = 0.0
	_log({"action": "advance", "night": night, "expired": expired, "refill": false})
	return true

## Put dried chickpeas to soak; they can be cooked from the next night.
func soak_chickpeas(grams: float) -> bool:
	if available("chickpeas_dried") + 1e-6 < grams or grams <= 0.0:
		last_error = "Not enough dried chickpeas"; return false
	stock["chickpeas_dried"] -= grams
	stock["chickpeas_soaking"] += grams
	return true

func is_pork(key: String) -> bool:
	return key in data.pork
