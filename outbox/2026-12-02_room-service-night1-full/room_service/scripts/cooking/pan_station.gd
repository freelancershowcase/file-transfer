class_name PanStation
extends Node3D
## A pan on a burner: heat dial, oil, contents. CookSim.step runs on it every physics tick.

const HEAT_NAMES := ["off", "low", "medium-low", "medium", "medium-high", "high"]
var pan: CookSim.Cookware
var contents: Array[Ingredient] = []
var sizzle := 0.0
var flame: MeshInstance3D
var flame_mat: StandardMaterial3D
var oil_disc: MeshInstance3D
var light: OmniLight3D
var smoke: CPUParticles3D
var steam: CPUParticles3D
var body: StaticBody3D
var surface_y := 0.03             # inside base of the pan, local
var audio: AudioStreamPlayer3D
var playback: AudioStreamGeneratorPlayback
var _lp := 0.0
var _crackle := 0.0
var want_smoke := false            # set by the sim, applied once a frame: restarting puffs
var want_steam := false            # many times in one frame draws them black for a frame

func _init() -> void:
	pan = CookSim.Cookware.new("frying pan", "dry", 20.0)

func _ready() -> void:
	var steel := StandardMaterial3D.new()
	steel.albedo_color = Color(0.32, 0.32, 0.33)
	steel.metallic = 0.8
	steel.roughness = 0.38
	# carbon-steel style frying pan, 26 cm
	var shell := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.13; cyl.bottom_radius = 0.105; cyl.height = 0.045; cyl.radial_segments = 48
	shell.mesh = cyl; shell.position.y = 0.0225; shell.material_override = steel
	add_child(shell)
	var inner := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = 0.103; disc.bottom_radius = 0.103; disc.height = 0.004; disc.radial_segments = 48
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.12, 0.115, 0.11); dark.metallic = 0.6; dark.roughness = 0.45
	inner.mesh = disc; inner.position.y = 0.027; inner.material_override = dark
	add_child(inner)
	var handle := MeshInstance3D.new()
	var hb := BoxMesh.new(); hb.size = Vector3(0.2, 0.018, 0.03)
	handle.mesh = hb; handle.position = Vector3(0.22, 0.05, 0.0); handle.rotation_degrees.z = 12.0
	handle.material_override = steel
	add_child(handle)
	oil_disc = MeshInstance3D.new()
	var od := CylinderMesh.new(); od.top_radius = 0.1; od.bottom_radius = 0.1; od.height = 0.002
	var oil := StandardMaterial3D.new()
	oil.albedo_color = Color(0.78, 0.62, 0.22, 0.28); oil.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	oil.roughness = 0.35; oil.metallic_specular = 0.45   # a near-mirror see-through disc reads as a black hole
	oil_disc.mesh = od; oil_disc.material_override = oil; oil_disc.position.y = 0.03; oil_disc.visible = false
	add_child(oil_disc)
	# gas flame ring under the pan
	flame = MeshInstance3D.new()
	var tor := TorusMesh.new(); tor.inner_radius = 0.045; tor.outer_radius = 0.06
	flame_mat = StandardMaterial3D.new()
	flame_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flame_mat.albedo_color = Color(0.35, 0.55, 1.0, 0.8); flame_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	flame_mat.emission_enabled = true; flame_mat.emission = Color(0.3, 0.5, 1.0)
	flame.mesh = tor; flame.material_override = flame_mat; flame.position.y = -0.02; flame.scale = Vector3(1, 0.25, 1)
	add_child(flame)
	light = OmniLight3D.new(); light.light_color = Color(1.0, 0.6, 0.3); light.omni_range = 0.9; light.position.y = 0.0
	add_child(light)
	if true:
		smoke = _particles(Color(0.55, 0.54, 0.52, 0.18), 0.3)
		steam = _particles(Color(0.92, 0.92, 0.9, 0.22), 0.45)
	body = StaticBody3D.new(); body.collision_layer = 1 << (Ingredient.LAYER - 1); body.collision_mask = 0
	var cs := CollisionShape3D.new(); var sh := CylinderShape3D.new(); sh.radius = 0.14; sh.height = 0.06
	cs.shape = sh; cs.position.y = 0.03; body.add_child(cs); add_child(body)
	body.set_meta("pan", self)
	if OS.get_environment("RS_NO_AUDIO") == "" and not _pack_audio():
		_make_audio()
	_update_visuals()

func _pack_audio() -> bool:
	var ka := get_node_or_null("/root/KitchenAudio")
	return ka != null and ka.has_cue("fry_settled_crackle")

## The pan's sound follows what's in it: wet food spits, settled food crackles, a dry crust ticks.
func _update_beds() -> void:
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka == null: return
	var at := global_position + Vector3(0, 0.05, 0)
	ka.bed("gas", "gas_flame_low" if pan.heat > 0 else "", at, 0.4 + 0.12 * pan.heat)
	if contents.is_empty() or sizzle < 0.02:
		ka.set_level("fry", 0.0)
		return
	var m := 0.0
	for ing in contents: m += ing.food.moisture
	m /= contents.size()
	var id := "fry_wet_initial" if m > 0.5 else ("fry_settled_crackle" if m > 0.12 else "fry_crisp_low_moisture")
	ka.bed("fry", id, at, clampf(0.35 + sizzle, 0.0, 1.0))

func _make_audio() -> void:
	audio = AudioStreamPlayer3D.new()
	var gen := AudioStreamGenerator.new(); gen.mix_rate = 22050.0; gen.buffer_length = 0.3
	audio.stream = gen; audio.unit_size = 3.0; audio.position.y = 0.05
	add_child(audio)
	audio.play()
	playback = audio.get_stream_playback() as AudioStreamGeneratorPlayback

func _process(_dt: float) -> void:
	if smoke and smoke.emitting != want_smoke: smoke.emitting = want_smoke
	if steam and steam.emitting != want_steam: steam.emitting = want_steam
	if playback == null: return
	var n := playback.get_frames_available()
	var hiss := 0.02 * float(pan.heat) / 5.0
	var amp := sizzle * 0.55
	for i in n:
		var w := randf() * 2.0 - 1.0
		_lp += (w - _lp) * 0.35                      # take the edge off pure white noise
		var hp := w - _lp                            # sizzle lives in the highs
		if randf() < sizzle * 0.004: _crackle = 1.0  # spits and pops
		_crackle *= 0.93
		var s := hp * amp + _lp * hiss + (randf() * 2.0 - 1.0) * _crackle * 0.5 * amp
		playback.push_frame(Vector2(s, s))

func _particles(c: Color, speed: float) -> CPUParticles3D:
	## Soft wisps: small, mostly transparent, growing and fading as they rise.
	var p := CPUParticles3D.new()
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.amount = 14; p.lifetime = 1.8; p.emitting = false
	p.direction = Vector3.UP; p.spread = 12.0; p.initial_velocity_min = speed * 0.5; p.initial_velocity_max = speed
	p.gravity = Vector3(0, 0.08, 0); p.damping_min = 0.3; p.damping_max = 0.6
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE; p.emission_sphere_radius = 0.06
	p.scale_amount_min = 0.6; p.scale_amount_max = 1.0
	var grow := Curve.new(); grow.add_point(Vector2(0, 0.3)); grow.add_point(Vector2(1, 1.6))
	p.scale_amount_curve = grow
	var fade := Gradient.new()
	fade.set_color(0, Color(c.r, c.g, c.b, 0.0)); fade.set_color(1, Color(c.r, c.g, c.b, 0.0))
	fade.add_point(0.15, Color(c.r, c.g, c.b, c.a)); fade.add_point(0.6, Color(c.r, c.g, c.b, c.a * 0.5))
	p.color_ramp = fade
	var q := QuadMesh.new(); q.size = Vector2(0.07, 0.07)
	var m := StandardMaterial3D.new()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.vertex_color_use_as_albedo = true
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.albedo_texture = _puff_texture()
	q.material = m; p.mesh = q; p.position.y = 0.06
	add_child(p)
	return p

static var _puff: Texture2D = null
static func _puff_texture() -> Texture2D:
	## A soft round puff, made once.
	if _puff: return _puff
	var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 1)); g.set_color(1, Color(1, 1, 1, 0))
	var t := GradientTexture2D.new(); t.gradient = g; t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5); t.fill_to = Vector2(1.0, 0.5); t.width = 64; t.height = 64
	_puff = t
	return _puff

func heat_name() -> String:
	return HEAT_NAMES[pan.heat]

func set_heat(h: int) -> void:
	var before := pan.heat
	pan.heat = clampi(h, CookSim.Heat.OFF, CookSim.Heat.HIGH)
	var ka := get_node_or_null("/root/KitchenAudio")
	if ka and pan.heat != before:
		var at := global_position
		if before == 0: ka.play("gas_ignite", at)
		elif pan.heat == 0: ka.play("turn_pan_off", at)
		elif pan.heat < before: ka.play("burner_knob_down", at)
		else: ka.play("burner_knob_down", at)
	_update_visuals()
	_update_beds()

func add_oil(kind := "oil") -> void:
	pan.medium = kind
	oil_disc.visible = true

func add(ing: Ingredient) -> void:
	contents.append(ing)
	pan.contents.append(ing.food)
	ing.in_pan = self
	if ing.get_parent() != self:
		ing.reparent(self, false)
	_arrange()

func remove(ing: Ingredient) -> void:
	CookSim.move(ing.food)
	contents.erase(ing)
	pan.contents.erase(ing.food)
	ing.in_pan = null

func _arrange() -> void:
	var n := contents.size()
	for i in n:
		var ing := contents[i]
		var a := TAU * float(i) / float(maxi(n, 1))
		var r := 0.0 if n == 1 else 0.05
		var flip_up := 1.0 if ing.down == 0 else -1.0
		ing.transform = Transform3D(Basis(Vector3.RIGHT, 0.0 if ing.down == 0 else PI), Vector3(cos(a) * r, surface_y + 0.002 + (0.0 if ing.down == 0 else ing.half_height * 2.0), sin(a) * r))
		if flip_up < 0.0:
			pass

func tick(dt: float) -> void:
	sizzle = CookSim.step(pan, dt)
	for ing in contents:
		ing.after_step()
	var burnt := 0.0
	for ing in contents:
		burnt = maxf(burnt, ing.food.burnt)
	_update_beds()
	want_smoke = burnt > 0.12 or (pan.temp_c > 230.0 and pan.medium != "dry")
	want_steam = sizzle > 0.15

func _update_visuals() -> void:
	var h := float(pan.heat) / 5.0
	flame.visible = pan.heat > 0
	flame.scale = Vector3(0.6 + h * 0.6, 0.15 + h * 0.35, 0.6 + h * 0.6)
	light.light_energy = 0.15 + h * 0.6 if pan.heat > 0 else 0.0
	flame_mat.emission_energy_multiplier = 1.0 + h * 3.0

func status() -> String:
	var s := "Pan %s, %d°C" % [heat_name(), int(pan.temp_c)]
	if pan.medium != "dry": s += ", " + pan.medium
	if sizzle > 0.5: s += ", loud sizzle"
	elif sizzle > 0.15: s += ", sizzling"
	elif contents.size() > 0 and pan.temp_c < 110.0: s += ", quiet"
	return s
