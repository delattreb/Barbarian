## Development only: plays scenes and saves pictures. godot --path . res://shots.tscn -- name
extends Node

var game: Node2D


func _ready() -> void:
	game = load("res://main.tscn").instantiate()
	# never the player's own saves
	game.campaign = Campaign.new("user://essai-images.cfg")
	for i in 3:
		game.campaign.erase(i)
	add_child(game)
	await snap("demarrage")
	var began := Time.get_ticks_msec()
	while game.booting:
		await get_tree().process_frame
	print("loaded in ms ", Time.get_ticks_msec() - began)
	var args := OS.get_cmdline_user_args()
	var what: String = args[0]
	if args.size() > 1:
		game.options.foe = args[1]
		game.options.duo[1] = args[1]
	if what == "menu":
		await snap("menu")
		game.menu._open_sheet()
		await snap("options")
		game.menu._open_help()
		await wait(0.1)
		await snap("aide")
		game.menu._open_free()
		await snap("libre")
		game._seat(0, true)
		game._seat(7, true)
		game.menu._open_duo()
		await snap("duo")
		game.campaign.begin(0, 1)
		game.campaign.win(0, "bandit")
		game.menu.open_campaign()
		await snap("tournoi")
		game.menu.fight.emit(0)
		await snap("chargement")
		await fighting()
		var a: Duel.Fighter = game.duel.fighters[0]
		a.hp = 1
		a.left = true
		while game.duel.winner < 0:
			await get_tree().process_frame
		await wait(4.0)
		await snap("perdu")
		game._act(0, "strike", true)
		await wait(0.1)
		await snap("choix")
		game.menu.retry.emit()
		await fighting()
		game.duel.fighters[1].hp = 1
		game.robot.level = 0.0
		game.duel.fighters[1].play("idle")
		while game.duel.winner < 0:
			game._act(0, "right", true)
			game._act(0, "strike", true)
			await wait(0.2)
		print("won by ", game.duel.winner, " saved ", game.campaign.slots[0])
		await wait(3.5)
		await snap("gagne")
	elif what in ["finale", "finale-bord", "genou"]:
		game._start(-1)
		await fighting()
		game.robot.level = 0.0
		var hero: Duel.Fighter = game.duel.fighters[0]
		var boss: Duel.Fighter = game.duel.fighters[1]
		game.two_players = true
		await wait(0.3)
		if what == "genou":
			boss.x = hero.x + 400.0
			boss.hp = 30
			game._act(0, "strike", true)
			for k in 4:
				await wait(0.35)
				await snap("genou-a%d" % k)
			game._act(0, "left", true)
			game._act(0, "strike", true)
			await wait(0.1)
			game._act(0, "left", false)
			var k := 0
			while not game.troll_done and k < 26:
				await wait(0.12 if k < 14 else 0.7)
				await snap("genou-b%02d" % k)
				k += 1
		else:
			if what == "finale-bord":
				hero.x = 260.0
			boss.x = hero.x + (430.0 if what == "finale" else 340.0)
			hero.hp = 3
			boss.press_strike()
			for i in 46:
				await wait(0.22)
				await snap("%s-%02d" % [what, i])
				if game.troll_done:
					break
			print("finale done ", game.troll_done, " boss at ", boss.x - hero.x, " time ", game.over_since)
	elif what == "aide":
		game.menu._open_help()
		await wait(0.1)
		await snap("aide")
	elif what == "lieux":
		game.menu.hide()
		for f in ["neige", "temple", "arene", "trone"]:
			game.sheets.want("lieu-" + f)
			while not game.sheets.has("lieu-" + f):
				await get_tree().process_frame
			game.set_process(false)
			game.place.enter(f, game.sheets.packs["lieu-" + f])
			game.place.time = 7.3
			for l in game.layers.values():
				l.queue_redraw()
			await snap("lieu-" + f)
	elif what == "tournoi":
		# a game saved when only two opponents existed goes on with the third
		game.campaign.begin(0, 0)
		game.campaign.win(0, "bandit")
		game.campaign.win(0, "pirate")
		# from a later opponent when one is named
		for f in Campaign.FOES:
			if args.size() < 2 or f.id == args[1]:
				break
			game.campaign.win(0, f.id)
		game.menu.open_campaign()
		game.menu.fight.emit(0)
		while game.playing:
			await fighting()
			print("fight against ", game.cast[1])
			while game.duel.winner < 0:
				game.duel.fighters[0].hp = 100
				game.duel.fighters[1].hp = 1
				game._act(0, "right", true)
				game._act(0, "strike", true)
				await wait(0.1)
			game._act(0, "right", false)
			await wait(1.8)
			if game.campaign.next(0) == "":
				await snap("fin")
			game._act(0, "strike", true)
			await wait(0.1)
		await snap("fin-menu")
		print("saved ", game.campaign.slots[0], " menu ", game.menu.visible)
	elif what == "perte":
		game.campaign.begin(0, 0)
		for f in Campaign.FOES:
			if f.id != "colosse":
				game.campaign.win(0, f.id)
		game.menu.open_campaign()
		await snap("tournoi")
		game.menu.fight.emit(0)
		await fighting()
		while game.duel.winner < 0:
			game.duel.fighters[0].hp = 1
			await get_tree().process_frame
		while not game.asked:
			await get_tree().process_frame
		await wait(0.2)
		await snap("choix")
		game.menu._open_free()
		await snap("libre")
	elif what == "manette":
		for device in [0, 1]:
			print("device ", device)
			game.menu.open()
			await tap(device, JOY_BUTTON_DPAD_DOWN)
			print(" menu, down: ", chosen())
			await tap(device, JOY_BUTTON_A)
			print(" A: ", chosen(), " free ", game.menu._free.visible)
			await tap(device, JOY_BUTTON_B)
			print(" B: home ", game.menu._home.visible)
			await tilt(device, 1.0)
			print(" stick down: ", chosen())
			game.campaign.begin(0, 0)
			game._start(0)
			await fighting()
			game.duel.fighters[0].hp = 1
			while game.duel.winner < 0:
				await get_tree().process_frame
			# the stick is held when the fight ends
			while not game.menu.visible:
				await get_tree().process_frame
			print(" lost, asked: ", chosen(), " paused ", game.music.stream_paused)
			await tap(device, JOY_BUTTON_DPAD_DOWN)
			print(" down: ", chosen())
			await tap(device, JOY_BUTTON_DPAD_UP)
			await tap(device, JOY_BUTTON_A)
			print(" A: menu hidden ", not game.menu.visible, " winner ", game.duel.winner)
			# asked for by the strike button
			game.duel.fighters[0].hp = 1
			while game.duel.winner < 0:
				await get_tree().process_frame
			await wait(2.0)
			await tap(device, JOY_BUTTON_X)
			print(" X asks: ", game.menu.visible, " ", chosen())
			await tap(device, JOY_BUTTON_A)
			print(" A: menu hidden ", not game.menu.visible)
			game._give_up()
	elif what == "vie":
		game.menu.fight.emit(-1)
		await fighting()
		for hp in [[97, 60], [35, 12], [3, 1]]:
			for i in 2:
				game.duel.fighters[i].hp = hp[i]
				game.shown_hp[i] = hp[i] + 15.0
			game.set_process(false)
			game.layers.hud.queue_redraw()
			await snap("vie-%s-%d" % [args[1], hp[0]])
			game.set_process(true)
			await wait(0.1)
		game._open_menu()
		await snap("pause-" + args[1])
		game.menu._open_help()
		await snap("aide")
	elif what == "roule":
		# time and place of the severed head at every picture shown
		game.campaign.begin(0, 0)
		game._start(0)
		await fighting()
		var a: Duel.Fighter = game.duel.fighters[0]
		var b: Duel.Fighter = game.duel.fighters[1]
		game.robot.level = 0.0
		var plain := FileAccess.open("res://../combat.csv", FileAccess.WRITE)
		var was := Time.get_ticks_usec()
		for i in 150:
			await RenderingServer.frame_post_draw
			var t := Time.get_ticks_usec()
			plain.store_line("%.1f;%d" % [(t - was) / 1000.0, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
			was = t
		plain.close()
		while game.head.is_empty():
			b.hp = 100
			a.hp = 100
			if absf(a.x - b.x) > 330.0:
				a.right = true
			else:
				a.right = false
				a.left = true
				a.press_strike()
				await wait(0.05)
				a.left = false
			await get_tree().process_frame
		var out := FileAccess.open("res://../roule.csv", FileAccess.WRITE)
		var last := Time.get_ticks_usec()
		while not game.troll_done and game.over_since < 12.0:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			out.store_line("%.3f;%.1f;%.2f;%.2f;%.3f;%d;%d;%d;%.2f;%s" % [game.over_since, (now - last) / 1000.0, game.head.p.x, game.head.p.y, game.head.a, game.stains.size(), game.sparks.size(), game.sheets.packs.size(), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), game.troll.clip if game.troll else ""])
			last = now
		out.close()
	elif what == "duo":
		game._seat(0, true)
		game._seat(7, true)
		game.options.duo = ["pretre", "legionnaire"]
		game.menu.fight.emit(-2)
		await fighting()
		var from: Array = [game.duel.fighters[0].x, game.duel.fighters[1].x]
		pad(7, JOY_BUTTON_DPAD_LEFT)
		await wait(0.5)
		print("second pad moves ", game.duel.fighters[0].x - from[0], " ", game.duel.fighters[1].x - from[1])
		game._seat(0, false)
		from = [game.duel.fighters[0].x, game.duel.fighters[1].x]
		pad(7, JOY_BUTTON_DPAD_LEFT)
		await wait(0.3)
		print("first pad gone, second moves ", game.duel.fighters[0].x - from[0], " ", game.duel.fighters[1].x - from[1])
		game._seat(0, true)
		pad(0, JOY_BUTTON_X)
		await wait(0.12)
		print("first pad strikes ", game.duel.fighters[0].clip, " ", game.duel.fighters[1].clip)
		await snap("duo-combat")
	else:
		game.menu.fight.emit(-2)
		await fighting()
		var a: Duel.Fighter = game.duel.fighters[0]
		var b: Duel.Fighter = game.duel.fighters[1]
		if what == "fight":
			await wait(1.3)
			await snap("garde")
			a.right = true
			a.press_roll()
			for i in 5:
				await wait(0.14)
				await snap("roule%d" % i)
			a.right = false
			b.block = true
			await wait(1.0)
			await snap("tournoie")
		else:
			b.hp = 5
			a.right = true
			await wait(1.0)
			a.right = false
			await wait(0.4)
			a.left = what == "tete"
			a.press_strike()
			for i in 20:
				await wait(0.45)
				a.left = false
				if i > 1:
					await snap("%s%02d" % [what, i])
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://essai-images.cfg"))
	get_tree().quit()


func chosen() -> String:
	var c := get_viewport().gui_get_focus_owner()
	return c.text if c is Button else "nothing"


func tap(device: int, button: JoyButton) -> void:
	for on in [true, false]:
		var e := InputEventJoypadButton.new()
		e.device = device
		e.button_index = button
		e.pressed = on
		Input.parse_input_event(e)
		await wait(0.1)


func tilt(device: int, y: float) -> void:
	for v in [y, 0.0]:
		var e := InputEventJoypadMotion.new()
		e.device = device
		e.axis = JOY_AXIS_LEFT_Y
		e.axis_value = v
		Input.parse_input_event(e)
		await wait(0.1)


func pad(device: int, button: JoyButton) -> void:
	var e := InputEventJoypadButton.new()
	e.device = device
	e.button_index = button
	e.pressed = true
	game._input(e)


func fighting() -> void:
	while game.pending:
		await get_tree().process_frame
	game.duel.skip_entrance()
	await wait(0.3)


func wait(s: float) -> void:
	for i in roundi(s * 60.0):
		await get_tree().process_frame


func snap(n: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_webp("res://../shots/%s.webp" % n)
