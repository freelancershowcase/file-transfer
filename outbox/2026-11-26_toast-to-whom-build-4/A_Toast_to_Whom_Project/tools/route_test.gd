extends Node
## godot --headless --path . res://tools/route_test.tscn -- E1   (or E2 ... E6, or all)
## Plays the whole evening to one ending without a person: the proofs, a promise, the cut, the vote.
const ROUTES := {
	"E1": {"proofs": [], "meeting": "", "picks": ["Get ready", "Go without", "Play the approved", "Keep the house"]},
	"E2": {"proofs": ["D1", "D2", "D3"], "meeting": "At the glasses", "picks": ["Get ready", "Bring the signed", "Play the approved", "List the house"]},
	"E3": {"proofs": ["D1", "D2", "D3"], "meeting": "At the chessboard", "picks": ["Get ready", "Put my name", "Play the shorter", "Use our money"]},
	"E4": {"proofs": ["D2"], "meeting": "At the window", "picks": ["Get ready", "Get those two", "Play the approved", "Sell on the terms"]},
	"E5": {"proofs": ["D1", "D2", "D3"], "meeting": "", "picks": ["Get ready", "Go without", "Review the public", "Show our cut", "Put my hand up"]},
	"E6": {"proofs": ["D1", "D2", "D3"], "meeting": "", "picks": ["Get ready", "Go without", "Play the shorter", "I won"]},
}
var game
var ev

func _ready() -> void:
	var which: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args().size() > 0 else "E1"
	game = load("res://game.tscn").instantiate()
	add_child(game)
	await get_tree().process_frame
	ev = game.evening
	if which == "GATE":
		await _gate_test()
		return
	if which == "CLOCK":
		await _clock_test()
		return
	var r: Dictionary = ROUTES[which]
	game.dialogue.pick_queue = ["Lead", "Stay"] + r["picks"]
	# Chapter I: welcome walk, opening, grace
	await ev.start()
	for e in ev.places_open():
		if e["sub"]["title"].begins_with("Grace"):
			await ev.on_place(e)
	print("ROUTE ", which, " chapter after grace: ", ev.chapter_id(), " flags ", ev.flags.keys())
	# Chapter II: keep the right pins and prove what the route needs
	for d in r["proofs"]:
		for pin in ev.rules["investigation"]["deductions"][d]:
			ev.kept[pin] = true
		var ok: bool = ev.try_deduction(d, ev.rules["investigation"]["deductions"][d])
		await ev.run_proof(d)
		print("ROUTE proved ", d, " ", ok, " chapter ", ev.chapter_id())
	if ev.chapter_id() == "toast":
		await ev.begin_chapter("family")            # what the story clock does if D1-D3 aren't proved
	# Chapter III -> IV via Colette
	await ev._ready_for_screening()
	print("ROUTE chapter ", ev.chapter_id(), " phase ", ev.phase)
	if r["meeting"] != "":
		for e in ev.places_open():
			if e["sub"]["loc"] == r["meeting"]:
				await ev.on_place(e)
				break
	else:
		await ev._go_without_deal()
	# screening() and breakfast() run on from the meeting; wait for the ending
	var t := 0
	while not game.finished and t < 6000:
		await get_tree().process_frame
		t += 1
	print("ROUTE meeting=", ev.meeting, " screening flags=", ev.flags.keys().filter(func(f): return f.ends_with("tribute") or f == "public_cut"))
	print("ROUTE picked: ", game.dialogue.picked_log)
	print("ROUTE RESULT ", which, " -> ", ev.ending, " finished=", game.finished, " head chair: ", _head())
	get_tree().quit()

func _head() -> String:
	for k in game.cast.people:
		if game.cast.people[k]["mark"] == "head":
			return k
	return "empty"


func _gate_test() -> void:
	game.dialogue.pick_queue = ["Lead", "Stay", "Get ready"]
	await ev.start()
	for e in ev.places_open():
		if e["sub"]["title"].begins_with("Grace"):
			await ev.on_place(e)
	ev.found["D2"] = true                       # D3 missing: the house promise must be refused
	await ev.begin_chapter("family")
	await ev._ready_for_screening()
	for e in ev.places_open():
		if e["sub"]["loc"] == "At the glasses":
			await ev.on_place(e)
	print("GATE house refused without D3: ", ev.meeting == "" and not ev.flags.has("listing_agreed"), " chapter still ", ev.chapter_id())
	for e in ev.places_open():
		if e["sub"]["loc"] == "At the window":
			game.dialogue.pick_queue = ["Get those two"]
			await ev.on_place(e)
			break
	print("GATE buyer allowed with D2: ", ev.meeting == "buyer")
	get_tree().quit()


func _clock_test() -> void:
	game.dialogue.pick_queue = ["Lead", "Stay"]
	await ev.start()
	var seen := [ev.chapter_id()]
	for i in 12:
		if game.finished:
			break
		if ev.running or game.busy():
			await get_tree().process_frame
			continue
		await ev._clock_runs_on()
		var t := 0
		while (ev.running or game.busy()) and t < 3000:
			await get_tree().process_frame
			t += 1
		if seen.back() != ev.chapter_id():
			seen.append(ev.chapter_id())
	var t2 := 0
	while not game.finished and t2 < 6000:
		await get_tree().process_frame
		t2 += 1
	print("CLOCK chapters passed: ", seen, " ending ", ev.ending, " finished ", game.finished)
	get_tree().quit()
