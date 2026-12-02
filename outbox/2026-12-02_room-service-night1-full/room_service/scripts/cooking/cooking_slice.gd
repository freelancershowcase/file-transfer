extends Node3D
## Night 1 cooking slice. Hope is the player. Real-time cooking from CookSim; hold Space to wait and time runs
## faster until something worth noticing happens. The screen shows senses only: sound, colour, steam, smoke and
## Hope's short lines. Numbers appear only when she probes. Everything on the counters came out of the Pantry.

const S := "res://assets/food/states/"
const WAIT_SPEED := 12.0
var pan: PanStation
var plate: PlateStation
var fridge: FridgeStation
var pantry: Pantry
var hands: Interactor
var food_root: Node3D
var hud_prompt: Label
var hud_ticket: Label
var hud_lines: Label
var hud_wait: Label
var fridge_panel: PanelContainer
var lines: Array[String] = []
var kitchen_minutes := 0.0
var ready_done := false
var wait_blocked := false          # an event stopped the wait; release Space to wait again
var seen := {}                     # event flags already announced, per object id + event

func _ready() -> void:
	_setup.call_deferred()

func _setup() -> void:
	var k := get_parent()
	pantry = Pantry.new()
	pan = PanStation.new(); pan.name = "FryingPan"
	k.add_child(pan); pan.position = Vector3(-2.1, 0.995, 0.41)
	plate = PlateStation.new(); plate.name = "Plate"
	k.add_child(plate); plate.position = Vector3(-2.3, 0.925, -1.0)
	fridge = FridgeStation.new(); fridge.name = "Fridge"; fridge.pantry = pantry
	k.add_child(fridge); fridge.position = Vector3(2.15, 0.0, 3.12)
	food_root = Node3D.new(); food_root.name = "Ingredients"; k.add_child(food_root)
	# Hope's mise en place for room 304, taken from stock like everything else
	_from_stock("hake_fresh", 1.0, S + "hake_fresh__raw.glb", "raw", Vector3(0.36, 0.976, -1.47), 8.0, "hake", "whole", 180.0)
	_from_stock("garlic", 1.0, S + "garlic__sliced.glb", "sliced", Vector3(0.52, 0.976, -1.36), 0.0, "garlic", "sliced", 10.0)
	_from_stock("potato", 2.0, S + "potato__slices.glb", "slices", Vector3(0.12, 0.976, -1.30), 0.0, "potato", "sliced", 120.0)
	ToolItem.spawn(food_root, S + "oil__bottle.glb", "bottle", Vector3(-2.55, 0.925, -1.35), 0.0, "oil", "olive oil")
	ToolItem.spawn(food_root, S + "salt__cellar.glb", "cellar", Vector3(-2.2, 0.925, -1.55), 0.0, "salt", "salt")
	ToolItem.spawn(food_root, S + "butter__block_open.glb", "block_open", Vector3(-2.45, 0.925, -1.7), 0.0, "butter", "butter")
	var dani: Node3D = (load("res://assets/characters/dani_game.glb") as PackedScene).instantiate()
	dani.position = Vector3(0.3, 0.0, -2.3); dani.rotation_degrees.y = 15.0
	k.add_child(dani)
	play_loop(dani, "Dani_idle")
	var cam := k.get_node_or_null("Player/Head/Camera3D") as Camera3D
	if cam:
		hands = Interactor.new(); hands.name = "Hands"
		cam.add_child(hands)
		hands.said.connect(_say)
		hands.fridge_opened.connect(_open_fridge)
	var player := k.get_node_or_null("Player") as Node3D
	if player:
		player.position = Vector3(-1.35, 0.05, 0.1); player.rotation_degrees.y = 90.0
	_build_hud()
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka:
		ka.music("n01_work_loop")
		ka.bed("room", "kitchen_fluorescent_hum")
		ka.bed("fridge", "refrigerator_compressor", fridge.global_position + Vector3(0, 1.2, 0))
	_say("Room 304 wants the hake. Pat it dry, get the pan hot, skin side down.")
	ready_done = true

## Take from the Pantry and put it on the counter. Nothing appears that isn't in stock.
func _from_stock(key: String, amount: float, path: String, state: String, pos: Vector3, yaw: float, label: String, cut: String, grams: float) -> Ingredient:
	if pantry.take(key, amount) == "":
		_say("No more %s." % label.trim_prefix("a ").trim_prefix("an ").trim_prefix("two "))
		return null
	return Ingredient.spawn(food_root, path, state, pos, yaw, key, label, cut, grams)

static func play_loop(n: Node, anim: String) -> void:
	for ap in n.find_children("*", "AnimationPlayer", true, false):
		var p := ap as AnimationPlayer
		if p.has_animation(anim):
			p.get_animation(anim).loop_mode = Animation.LOOP_LINEAR
			p.play(anim)

func _physics_process(dt: float) -> void:
	if not ready_done: return
	var waiting := hands != null and hands.waiting and not wait_blocked
	if hands and not hands.waiting: wait_blocked = false
	var speed := WAIT_SPEED if waiting else 1.0
	advance(dt * speed, waiting)
	if hud_prompt and hands: hud_prompt.text = hands.prompt()
	if hud_wait: hud_wait.visible = waiting
	if hud_ticket:
		hud_ticket.text = "%02d:%02d   Room %s: %s" % [23 + int(kitchen_minutes) / 60, int(kitchen_minutes) % 60, plate.order["room"], plate.order["dish"]]

## Moves kitchen time forward and announces what Hope would notice.
func advance(cdt: float, stop_on_event := false) -> void:
	kitchen_minutes += cdt / 60.0
	# step in small slices so a long wait doesn't skip past an event
	var left := cdt
	while left > 0.0:
		var d := minf(left, 0.25)
		pan.tick(d)
		left -= d
		if _notice() and stop_on_event:
			wait_blocked = true
			break

func _once(obj: Object, ev: String) -> bool:
	var key := str(obj.get_instance_id()) + ev
	if seen.has(key): return false
	seen[key] = true
	return true

## Senses, as lines. Returns true when something happened that should stop a wait.
func _notice() -> bool:
	var hit := false
	var p := pan.pan
	if p.medium != "dry" and p.temp_c > 165.0 and _once(pan, "shimmer"):
		_say("The oil's shimmering." if p.medium == "oil" else "The butter's stopped foaming. Hot now."); hit = true
	if p.temp_c > 235.0 and _once(pan, "smoke"):
		_say("The pan's smoking. Too hot."); hit = true
	for ing in pan.contents:
		var f := ing.food
		if CookSim.KINDS.get(ing.key, {}).get("skin", false) and ing.down == 0 and not f.stuck and f.brown > 0.6 and _once(ing, "release"):
			_say("The skin's let go. It's crisp."); hit = true
		if ing.key == "garlic" and f.brown > 0.35 and f.burnt < 0.2 and _once(ing, "golden"):
			_say("The garlic's golden. Smells sweet."); hit = true
		if f.burnt > 0.08 and _once(ing, "catch"):
			_say("Something's catching. Smells bitter."); hit = true
		if f.burnt > 0.4 and _once(ing, "burnt"):
			_say("The %s is burnt." % ing.label); hit = true
		if ing.set_amount() > 0.55 and _once(ing, "setting"):
			_say("The %s is turning opaque at the edges." % ing.label); hit = true
	return hit

func _say(line: String) -> void:
	lines.append(line)
	if lines.size() > 4: lines.pop_front()
	if hud_lines: hud_lines.text = "\n".join(lines)
	print("HOPE: ", line)

# ---------- fridge: real stock ----------
func _open_fridge(f: FridgeStation) -> void:
	if fridge_panel: fridge_panel.queue_free()
	fridge_panel = PanelContainer.new()
	var sb := StyleBoxFlat.new(); sb.bg_color = Color(0.118, 0.106, 0.098, 0.94)
	sb.content_margin_left = 18; sb.content_margin_right = 18; sb.content_margin_top = 14; sb.content_margin_bottom = 14
	fridge_panel.add_theme_stylebox_override("panel", sb)
	fridge_panel.anchor_left = 0.36; fridge_panel.anchor_right = 0.64; fridge_panel.anchor_top = 0.22; fridge_panel.anchor_bottom = 0.22
	var box := VBoxContainer.new(); fridge_panel.add_child(box)
	var title := Label.new(); title.text = "Fridge and dry store"; box.add_child(title)
	for row in FridgeStation.OFFER:
		var key: String = row[0]
		var b := Button.new()
		var nm := str(row[2]); b.text = "%s   (%s left)" % [nm.substr(0, 1).to_upper() + nm.substr(1), f.left(key)]
		b.disabled = not f.can_take(key, float(row[1]))
		b.pressed.connect(_take_from_fridge.bind(key, float(row[1]), str(row[2])))
		box.add_child(b)
	var close := Button.new(); close.text = "Close"; close.pressed.connect(_close_fridge); box.add_child(close)
	get_node("HUD").add_child(fridge_panel)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	if hands: hands.enabled = false

func _close_fridge() -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka and fridge_panel: ka.play("fridge_door_close", fridge.global_position + Vector3(0, 1.0, 0))
	if fridge_panel: fridge_panel.queue_free()
	fridge_panel = null
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	if hands: hands.enabled = true

const FRIDGE_MODELS := {
	"hake_fresh": ["hake_fresh__raw.glb", "raw", "hake", "whole", 180.0],
	"chicken": ["chicken__raw.glb", "raw", "chicken", "whole", 200.0],
	"egg": ["egg__raw_open.glb", "raw_open", "egg", "beaten", 55.0],
	"bacon": ["bacon__raw.glb", "raw", "bacon", "whole", 30.0],
	"potato": ["potato__slices.glb", "slices", "potato", "sliced", 120.0],
	"garlic": ["garlic__sliced.glb", "sliced", "garlic", "sliced", 10.0],
	"bread": ["bread__slice.glb", "slice", "bread", "whole", 40.0],
}

func _take_from_fridge(key: String, amount: float, label: String) -> void:
	var m: Array = FRIDGE_MODELS[key]
	# lands on the steel worktop beside the range
	var spot := Vector3(-2.15 - randf() * 0.35, 0.925, -1.25 - randf() * 0.45)
	var ing := _from_stock(key, amount, S + str(m[0]), str(m[1]), spot, randf() * 360.0, str(m[2]), str(m[3]), float(m[4]))
	if ing: _say(label.substr(0, 1).to_upper() + label.substr(1) + ", on the worktop.")
	_close_fridge()

# ---------- HUD ----------
func _build_hud() -> void:
	var layer := CanvasLayer.new(); layer.name = "HUD"; add_child(layer)
	var dot := ColorRect.new(); dot.color = Color(0.93, 0.9, 0.84, 0.8); dot.size = Vector2(4, 4)
	dot.anchor_left = 0.5; dot.anchor_top = 0.5; dot.anchor_right = 0.5; dot.anchor_bottom = 0.5
	dot.position = Vector2(-2, -2); layer.add_child(dot)
	hud_prompt = _label(layer, 0.5, 0.56, HORIZONTAL_ALIGNMENT_CENTER, 16)
	hud_ticket = _label(layer, 0.02, 0.03, HORIZONTAL_ALIGNMENT_LEFT, 16)
	hud_lines = _label(layer, 0.02, 0.74, HORIZONTAL_ALIGNMENT_LEFT, 17)
	hud_wait = _label(layer, 0.5, 0.08, HORIZONTAL_ALIGNMENT_CENTER, 16)
	hud_wait.text = "Waiting"
	hud_wait.visible = false

func _label(layer: CanvasLayer, x: float, y: float, align: HorizontalAlignment, size: int) -> Label:
	var l := Label.new()
	l.anchor_left = x; l.anchor_top = y; l.anchor_right = x; l.anchor_bottom = y
	if align == HORIZONTAL_ALIGNMENT_CENTER:
		l.anchor_left = 0.1; l.anchor_right = 0.9
	l.horizontal_alignment = align
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color(0.93, 0.9, 0.84))
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.11, 0.1))
	l.add_theme_constant_override("outline_size", 4)
	layer.add_child(l)
	return l
