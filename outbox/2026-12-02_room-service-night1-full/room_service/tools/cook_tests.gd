extends SceneTree
## Checks the cooking model against the real behaviours in doc 06, and the pantry against the story.
## Run: godot --headless --path . --script res://tools/cook_tests.gd
var fails := 0
var passes := 0

func ok(cond: bool, label: String) -> void:
	if cond: passes += 1; print("  ok   ", label)
	else: fails += 1; print("  FAIL ", label)

func run(pan: CookSim.Cookware, seconds: float, dt := 0.5) -> Array:
	var loud := []
	var t := 0.0
	while t < seconds:
		loud.append(CookSim.step(pan, dt)); t += dt
	return loud

func hot_pan(heat: int, medium := "oil") -> CookSim.Cookware:
	var p := CookSim.Cookware.new("pan", medium)
	p.heat = heat
	run(p, 90.0)   # preheat
	return p

func _initialize() -> void:
	print("Cooking model")
	# 1. A wet fillet stays at 100°C at the surface and browns later than a patted-dry one.
	var wet := CookSim.FoodItem.new("hake_fresh", "whole", 160.0)
	var dry := CookSim.FoodItem.new("hake_fresh", "whole", 160.0); dry.pat_dry()
	var p1 := hot_pan(CookSim.Heat.MEDIUM_HIGH); p1.contents = [wet]
	var p2 := hot_pan(CookSim.Heat.MEDIUM_HIGH); p2.contents = [dry]
	run(p1, 60.0); run(p2, 60.0)
	ok(dry.brown > wet.brown + 0.05, "patted-dry fish browns sooner (dry %.2f vs wet %.2f after 60 s)" % [dry.brown, wet.brown])
	# 2. The skin sticks, then lets go once crisp; moving it early tears it.
	var early := CookSim.FoodItem.new("hake_fresh", "whole", 160.0); early.pat_dry()
	var p3 := hot_pan(CookSim.Heat.MEDIUM_HIGH); p3.contents = [early]
	run(p3, 20.0); CookSim.move(early)
	ok(early.torn, "moving the fillet at 20 s tears the skin")
	run(p2, 180.0)
	ok(not dry.stuck, "the patient fillet releases by itself (brown %.2f at 4 min)" % dry.brown)
	CookSim.move(dry)
	ok(not dry.torn, "moving it after release leaves the skin whole")
	ok(dry.core_c > 45.0 and dry.core_c < 75.0, "after 4 min skin-side the centre is %d°C (opaque range)" % CookSim.probe_c(dry))
	# 3. The sizzle is loud at first and settles as the surface water goes.
	var fresh := CookSim.FoodItem.new("hake_fresh", "whole", 160.0)
	var p4 := hot_pan(CookSim.Heat.MEDIUM_HIGH); p4.contents = [fresh]
	var loud := run(p4, 120.0)
	var first: float = (loud[0] + loud[1] + loud[2]) / 3.0
	var later: float = (loud[loud.size() - 3] + loud[loud.size() - 2] + loud[loud.size() - 1]) / 3.0
	ok(first > later * 1.5, "sizzle fades: %.2f at the start, %.2f after 2 min" % [first, later])
	# 4. Garlic burns in seconds on high, more slowly on medium.
	var gh := CookSim.FoodItem.new("garlic", "minced", 10.0)
	var gm := CookSim.FoodItem.new("garlic", "minced", 10.0)
	var ph := hot_pan(CookSim.Heat.HIGH); ph.contents = [gh]
	var pm := hot_pan(CookSim.Heat.MEDIUM); pm.contents = [gm]
	var t_high := 0.0
	while gh.burnt <= 0.15 and t_high < 120.0: CookSim.step(ph, 0.5); t_high += 0.5
	var t_med := 0.0
	while gm.burnt <= 0.15 and t_med < 300.0: CookSim.step(pm, 0.5); t_med += 0.5
	ok(t_high <= 25.0, "garlic turns bitter on high in %.0f s (sources: about 15)" % t_high)
	ok(t_med > t_high * 1.5, "on medium it takes %.0f s (sources: about 30 to golden)" % t_med)
	# 5. A French omelette on medium-low, stirred and shaken, stays pale; on high it browns.
	var om := CookSim.FoodItem.new("egg", "beaten", 120.0); om.stir = 1.0
	var pl := hot_pan(CookSim.Heat.MEDIUM_LOW, "butter"); pl.contents = [om]
	run(pl, 45.0)
	var hi := CookSim.FoodItem.new("egg", "beaten", 120.0); hi.stir = 0.3
	var phh := hot_pan(CookSim.Heat.HIGH, "butter"); phh.contents = [hi]
	run(phh, 45.0)
	ok("egg_pale" in CookSim.assess(om), "stirred omelette on medium-low is pale (brown %.2f)" % om.brown)
	ok("egg_browned" in CookSim.assess(hi), "omelette on high browns (brown %.2f)" % hi.brown)
	# 6. Potatoes started cold cook evenly; dropped into boiling water they break outside.
	var pc := CookSim.FoodItem.new("potato", "halved", 120.0)
	var cold_pot := CookSim.Cookware.new("pot", "water", 15.0); cold_pot.heat = CookSim.Heat.MEDIUM_HIGH; cold_pot.contents = [pc]
	var ph2 := CookSim.FoodItem.new("potato", "halved", 120.0)
	var hot_pot := CookSim.Cookware.new("pot", "water", 100.0); hot_pot.heat = CookSim.Heat.MEDIUM_HIGH; hot_pot.contents = [ph2]
	run(cold_pot, 1800.0, 1.0); run(hot_pot, 1500.0, 1.0)
	ok(ph2.mush > pc.mush, "hot start breaks more than cold start (mush %.2f vs %.2f)" % [ph2.mush, pc.mush])
	ok(pc.core_c > 88.0, "cold-start potato is cooked through at %d°C" % CookSim.probe_c(pc))
	# 7. Brown lentils: tender after about 25 minutes at a simmer; a hard boil bursts them.
	var l1 := CookSim.FoodItem.new("lentils", "whole", 250.0)
	var sim := CookSim.Cookware.new("pot", "stock", 95.0); sim.heat = CookSim.Heat.MEDIUM; sim.contents = [l1]
	run(sim, 25.0 * 60.0, 2.0)
	var l2 := CookSim.FoodItem.new("lentils", "whole", 250.0)
	var boil := CookSim.Cookware.new("pot", "stock", 100.0); boil.heat = CookSim.Heat.HIGH; boil.contents = [l2]
	run(boil, 25.0 * 60.0, 2.0)
	ok(l1.tender >= 0.8 and l1.split < 0.4, "simmered lentils are tender and whole (tender %.2f)" % l1.tender)
	ok(l2.split >= 0.4, "hard-boiled lentils burst (split %.2f)" % l2.split)
	# 8. Hope won't send chicken under 74°C.
	var ch := CookSim.FoodItem.new("chicken", "whole", 180.0); ch.core_c = 68.0
	ok(not CookSim.can_send(ch).ok, "chicken at 68°C is refused")
	ch.core_c = 75.0
	ok(CookSim.can_send(ch).ok, "chicken at 75°C can go up")
	# 9. Salma: no pork. A pan that cooked bacon carries it.
	var bacon := CookSim.FoodItem.new("bacon", "sliced", 40.0)
	var shared := hot_pan(CookSim.Heat.MEDIUM); shared.contents = [bacon]; run(shared, 30.0)
	var onion := CookSim.FoodItem.new("onion", "diced", 80.0)
	shared.contents = [onion]; run(shared, 30.0)
	ok(CookSim.judge([onion], {"rules": ["no_pork"]}, 70.0).tray == "untouched", "onion from the bacon pan comes back untouched from 118")
	# 10. 309's omelette: sin sal. Salt it and the tray says so.
	var om2 := CookSim.FoodItem.new("egg", "beaten", 120.0); om2.stir = 1.0; om2.core_c = 70.0
	CookSim.season(om2, 1.0)
	ok("salted" in CookSim.judge([om2], {"rules": ["no_salt"]}, 60.0).reasons, "a salted Menú 4 is noticed")
	# 11. The lift cools food; cover and warm plate help.
	var bare := CookSim.lift_cooling(70.0, 4.0, false, false)
	var kept := CookSim.lift_cooling(70.0, 4.0, true, true)
	ok(kept > bare + 5.0, "covered on a warm plate arrives at %d°C, bare at %d°C" % [int(kept), int(bare)])

	print("Pantry")
	var pa := Pantry.new()
	ok(pa.take("egg", 10.0) == "", "can't take 10 eggs on night 1 (3 kept for the flans)")
	ok(pa.take("goat", 1.0) == "", "goat is protected before night 6")
	ok(pa.take("pepper_blend", 1.0) == "", "the spice jar stays sealed")
	var half := pa.take("onion", 0.5)
	ok(pa.reserve("lentils", "N1-118") and is_equal_approx(pa.stock.onion, 11.5), "the half onion already taken is used, not charged twice")
	pa.prepare("N1-118"); pa.cook("N1-118", 25.0)
	ok(is_equal_approx(pa.stock.lentil_base, 1.0), "night-one lentils leave one chilled portion")
	pa.advance()
	ok(pa.reserve("lentils_reheat", "N2-118"), "night-two lentils reheat that portion, with bread for the roll")
	ok(pa.stock.roll == 0.0, "no rolls on night 2")
	var pb := Pantry.new()
	for i in 3: pb.advance()
	ok(pb.reserve("graham_reserved_fish", "N4-311"), "night 4: the reserved hake can go to Graham")
	pb.advance()
	ok(not pb.reserve("caldillo_pair", "N5-402"), "then there is no fish for the caldillo on night 5")
	var pc2 := Pantry.new()
	ok(pc2.soak_chickpeas(200.0), "chickpeas go to soak")
	pc2.advance()
	ok(is_equal_approx(pc2.stock.chickpeas_soaked, 200.0), "and are ready the next night")
	ok(pc2.is_pork("sausage") and not pc2.is_pork("tuna_tin"), "sausages count as pork, tuna doesn't")

	print("\nCOOK TESTS %d passed, %d failed" % [passes, fails])
	quit(1 if fails > 0 else 0)
