extends Node2D

const GROUND := Place.GROUND
const ZOOM := 1600.0 / Place.WIDE
## Sheets hold 217.6 pixels for a metre, the scene 272.
const SCALE := 1.25
const INK := Color(0.137, 0.094, 0.067)
const CREAM := Color(0.97, 0.91, 0.78)
const BLOOD := Color(0.56, 0.03, 0.03)
const DARK_BLOOD := Color(0.36, 0.02, 0.03)
const HEAD_RADIUS := 32.0
## How much bigger the final boss is, for shadows, blood and the severed head.
const GIANT := 1.42
const TICK := 1.0 / 240.0
static var BLOT_COLORS := _blot_colors()
const DEADZONE := 0.45
const SHOUTS := {"v1": ["victoire-levee-2"], "v2": ["victoire-plantee-2"], "v3": ["victoire-poing-1", "victoire-poing-2"]}
const SOUNDS := ["attaque-1", "choc-1", "touche-1", "parade-4", "pied-1", "roulade-2", "cri-attaque-voix3", "cri-douleur-voix2",
	"cri-douleur-voix4", "mort-voix1", "victoire-levee-2", "victoire-plantee-2",
	"victoire-poing-1", "victoire-poing-2", "musique-debut", "musique-troll", "musique-tete"]

## Optional until Bruno has chosen them.
const LAUGHS := ["rire-colosse", "rire-troll"]

var options := Options.new()
var menu: Menu
var place := Place.new()
var campaign := Campaign.new()
## The saved game being played, -1 in a free fight.
var slot := -1
var two_players := false
## A fight waits for its pictures.
var pending := false
## The game shows nothing until the first pictures are ready.
var booting := true
## The choice after a defeat was offered.
var asked := false
var sheets := Sheets.new()
var duel: Duel
var robot := Robot.new()
var cast := ["hero", "bandit"]
var playing := false
## Severed head: position from the ground line, speed, frame. Empty when nobody lost theirs.
var head := {}
var troll: Troll
## The special defeat, against the final boss.
var finale: Finale
var troll_clips: Dictionary
## Where the troll takes the feet, for each way of falling: from the fighter's place, in the direction they face.
var feet: Dictionary
## The final boss has their own moves, reach and strength.
var boss: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://regles-colosse.json")) if FileAccess.file_exists("res://regles-colosse.json") else {}
## The hero facing them: the common moves, and those of the special defeat.
var victim := {}
var troll_done := false
var stains: Array[Dictionary] = []
var trail := {}
## Drops still owed by the neck.
var spurt := 0.0
## All blood is sent to the graphics card in one go: a shape at a time, it slowed the whole game down.
var blots := PackedVector2Array()
var blot_order := PackedInt32Array()
var blot_colors := PackedColorArray()
var drops := PackedVector2Array()
var drop_colors := PackedColorArray()
var sparks: Array[Dictionary] = []
var left_over := 0.0
var banner := 0.0
var shake := 0.0
var shown_hp := [100.0, 100.0]
var over_since := 0.0
var sounds := {}
## Sounds to come: seconds left, name, volume, pitch.
var cues: Array[Array] = []
var voices: Array[AudioStreamPlayer] = []
var music := AudioStreamPlayer.new()
var music_fade := 0.0
## The gamepad of each player, -1 for none. A seat is kept while the other gamepad goes away.
var seats := [-1, -1]
var stick := {}
var world := Node2D.new()
var layers := {}
var title_font: Font = preload("res://titre.woff2")
var text_font: Font = preload("res://texte.woff2")
var art := {}
## Where the life gauge starts (guard) and ends (tip), and where its pictures go.
var gauge: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://ui/reperes.json"))


func _ready() -> void:
	var rules: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rules.json"))
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://sprites/troll.json"))
	troll_clips = info.clips
	feet = info.feet
	if boss:
		victim = {"clips": rules.clips.merged(boss.victim)}
	duel = Duel.new(rules)
	duel.event.connect(_on_event)
	for n in SOUNDS:
		sounds[n] = load("res://sons/%s.wav" % n)
	for n in LAUGHS:
		if ResourceLoader.exists("res://sons/%s.wav" % n):
			sounds[n] = load("res://sons/%s.wav" % n)
	var loop: AudioStreamWAV = sounds["musique-troll"]
	loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
	loop.loop_end = roundi(loop.get_length() * loop.mix_rate)
	add_child(music)
	for i in 14:
		var p := AudioStreamPlayer.new()
		add_child(p)
		voices.append(p)
	world.scale = Vector2(ZOOM, ZOOM)
	add_child(world)
	_layer("sky", place.sky)
	_layer("light", place.light.bind(0.24), true)
	_layer("back", place.back)
	_layer("glow", place.glow, true)
	_layer("fire", place.fire)
	layers.fire.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_layer("near", place.near)
	_layer("actors", _draw_actors)
	_layer("front", place.front)
	_layer("keeper", _draw_keeper)
	_layer("motes", place.motes, true)
	var over := CanvasLayer.new()
	add_child(over)
	var hud := Node2D.new()
	# the interface is drawn for 1920 x 1080
	hud.scale = Vector2.ONE / Menu.FINE
	hud.draw.connect(func() -> void: _draw_hud(hud))
	over.add_child(hud)
	layers.hud = hud
	for n in ["plaque", "epee", "perte", "sang", "sang-bout", "bouclier", "bandeau", "combattez", "tournoi-gagne", "emporte-joueur1", "emporte-joueur2"]:
		art[n] = load("res://ui/%s.png" % n)
	for n in campaign.everyone():
		art["emporte-" + n] = load("res://ui/emporte-%s.png" % n)
	add_child(sheets)
	menu = Menu.new(options, campaign)
	for d in Input.get_connected_joypads():
		_seat(d, true)
	Input.joy_connection_changed.connect(_seat)
	menu.fight.connect(_start)
	menu.retry.connect(_bout)
	menu.give_up.connect(_give_up)
	menu.resume.connect(_resume)
	menu.quit.connect(func() -> void: get_tree().quit())
	menu.changed.connect(_on_options)
	add_child(menu)
	if campaign.rank(options.foe) < 0:
		options.foe = campaign.foes[0].id
	for i in 2:
		if not options.duo[i] in campaign.fighters():
			options.duo[i] = campaign.fighters()[i]
	cast[1] = options.foe
	_want()
	menu.hide()
	music.volume_db = linear_to_db(maxf(options.music, 0.0001))
	if not options.full_screen:
		_show_screen()


func _layer(n: String, draw_it: Callable, glow := false) -> void:
	var l := Node2D.new()
	if glow:
		l.material = CanvasItemMaterial.new()
		l.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	# the item comes first, whatever is bound comes after
	l.draw.connect(func() -> void: draw_it.call(l))
	world.add_child(l)
	layers[n] = l


## ---- menu and state

func _on_options() -> void:
	music.volume_db = linear_to_db(maxf(options.music, 0.0001))
	_show_screen()


func _is_full() -> bool:
	return DisplayServer.window_get_mode() in [DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN]


func _show_screen() -> void:
	if options.full_screen != _is_full():
		DisplayServer.window_set_mode(
			DisplayServer.WINDOW_MODE_FULLSCREEN if options.full_screen else DisplayServer.WINDOW_MODE_MAXIMIZED)


## A free fight, two players, or the saved game of this slot.
func _start(from: int) -> void:
	slot = from
	two_players = slot == -2
	cast[0] = options.duo[0] if two_players else "hero"
	cast[1] = options.duo[1] if two_players else options.foe if slot < 0 else campaign.next(slot)
	robot.level = options.level if slot < 0 else campaign.strength(slot, cast[1])
	_bout()


## What this fight needs in memory.
func _needs() -> Array:
	return [cast[0], cast[1], "lieu-" + str(campaign.foe(cast[1]).place), "troll"]


func _want() -> void:
	for n in _needs():
		sheets.want(n)


func _bout() -> void:
	menu.hide()
	menu.paused = true
	playing = true
	pending = true
	duel.equip(cast.map(func(n: String) -> Dictionary: return boss if n == "colosse" else victim if cast[1] == "colosse" else {}))
	music.stop()
	_clear()
	sheets.keep(_needs())
	_want()


func _give_up() -> void:
	playing = false
	menu.paused = false
	slot = -1
	_clear()
	music.stop()
	menu.open()


func _resume() -> void:
	menu.hide()
	music.stream_paused = false


func _open_menu() -> void:
	_let_go(0)
	_let_go(1)
	music.stream_paused = true
	menu.open()


func _again() -> void:
	_clear()
	duel.restart(true)
	_play_music("musique-debut")


func _clear() -> void:
	duel.restart()
	asked = false
	head = {}
	troll = null
	finale = null
	troll_done = false
	stains.clear()
	sparks.clear()
	trail = {}
	cues.clear()
	banner = 0.0
	over_since = 0.0
	shown_hp = [100.0, 100.0]
	left_over = 0.0
	spurt = 0.0
	music_fade = 0.0


func _strike_pressed(i: int) -> void:
	if pending:
		return
	if duel.entering:
		duel.skip_entrance()
	elif over_since > 1.6:
		_go_on()
	else:
		duel.fighters[i].press_strike()


## After a fight: the same again when it is a free one, else the next opponent, or the choice left to the loser.
func _go_on() -> void:
	if slot < 0:
		_again()
	elif duel.winner == 1:
		asked = true
		_let_go(0)
		music.stream_paused = true
		menu.ask_loser(cast[1])
	elif campaign.next(slot) == "":
		_give_up()
		menu.open_campaign()
	else:
		_start(slot)


## ---- input

func _input(e: InputEvent) -> void:
	if menu.visible and menu.capture(e):
		get_viewport().set_input_as_handled()
		return
	var shown := menu.visible
	_take(e)
	# the press that opens a menu must not also choose in it
	if menu.visible and not shown:
		get_viewport().set_input_as_handled()


func _take(e: InputEvent) -> void:
	if e is InputEventKey:
		if e.echo:
			return
		if e.pressed and e.keycode == KEY_F11:
			options.full_screen = not _is_full()
			options.save()
			menu.seat(menu.seated)
			_show_screen()
		if e.pressed and e.keycode == KEY_ESCAPE:
			_escape()
			return
		if menu.visible:
			return
		for i in 2:
			if i == 1 and not two_players:
				continue
			for a in Options.ACTIONS:
				if options.keys[i][a] == e.keycode:
					_act(i, a, e.pressed)
	elif e is InputEventJoypadButton:
		if e.pressed and e.button_index == JOY_BUTTON_START:
			_escape()
			return
		if menu.visible:
			if e.pressed and e.button_index == JOY_BUTTON_B:
				menu.back()
			return
		for a in Options.ACTIONS:
			if options.pad[a] == e.button_index:
				_act(_pad_player(e.device), a, e.pressed)
	elif e is InputEventJoypadMotion and not menu.visible and e.axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var names := ["left", "right"] if e.axis == JOY_AXIS_LEFT_X else ["up", "down"]
		for k in 2:
			var on: bool = (e.axis_value < -DEADZONE) if k == 0 else (e.axis_value > DEADZONE)
			var id := "%d%s" % [e.device, names[k]]
			if stick.get(id, false) != on:
				stick[id] = on
				_act(_pad_player(e.device), names[k], on)


## With two players, each gamepad moves its own fighter, and a third one nobody (-1).
func _pad_player(device: int) -> int:
	return seats.find(device) if two_players else 0


func _seat(device: int, on: bool) -> void:
	var at := seats.find(device)
	if on and at < 0 and -1 in seats:
		seats[seats.find(-1)] = device
	elif not on and at >= 0:
		seats[at] = -1
	menu.seat(seats.map(func(d: int) -> bool: return d >= 0))
	_let_go(0)
	_let_go(1)


func _escape() -> void:
	if booting or pending:
		return
	if not menu.visible:
		_open_menu()
	elif not menu.back() and playing:
		_resume()


func _act(i: int, a: String, on: bool) -> void:
	if i < 0 or booting:
		return
	var f := duel.fighters[i]
	match a:
		"strike":
			if on:
				_strike_pressed(i)
		"kick":
			if on:
				f.press_kick()
		"roll":
			if on:
				f.press_roll()
		"up":
			if on:
				f.press_up()
			else:
				f.up = false
		_:
			f.set(a, on)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and duel:
		_let_go(0)
		_let_go(1)


func _let_go(i: int) -> void:
	for k in ["left", "right", "up", "down", "block"]:
		duel.fighters[i].set(k, false)
	stick.clear()


## ---- time

func _process(delta: float) -> void:
	delta = minf(delta, 0.05)
	var here: String = campaign.foe(cast[1]).place
	if place.id != here and sheets.has("lieu-" + here):
		place.enter(here, sheets.packs["lieu-" + here])
	if booting and _needs().all(sheets.has):
		booting = false
		menu.open()
	if pending and _needs().all(sheets.has):
		pending = false
		_again()
	place.time += delta
	place.gaze_at = (duel.fighters[0].x + duel.fighters[1].x) / 2.0
	place.watch(delta)
	if menu.visible:
		if not playing:
			for f in duel.fighters:
				f.t = fmod(f.t + delta, 2.0)
	elif not pending and not booting:
		_play(delta)
	shake *= pow(0.0005, delta)
	world.position = Vector2(0.0, GROUND * (1.0 - ZOOM)) + Vector2(randf() - 0.5, randf() - 0.5) * shake
	for l in layers.values():
		l.queue_redraw()


func _play(delta: float) -> void:
	left_over += delta
	while left_over >= TICK:
		left_over -= TICK
		if not two_players and not duel.entering:
			robot.play(duel, 1, TICK)
		duel.step(TICK)
	if duel.entering:
		banner = 1.1
	else:
		banner = maxf(0.0, banner - delta)
	if duel.winner >= 0:
		over_since += delta
		if duel.fighters[1 - duel.winner].clip in ["kn", "kl", "kd"]:
			_play_finale(delta)
		else:
			if duel.stop <= 0.0:
				_bleed(delta)
			_walk_troll(delta)
		if slot >= 0 and duel.winner == 1 and troll_done and not asked:
			_go_on()
	for i in 2:
		shown_hp[i] = move_toward(shown_hp[i], duel.fighters[i].hp, delta * 40.0)
	for s in sparks:
		s.t += delta
		s.v.y += 1500.0 * delta
		s.p += s.v * delta
		if s.c == BLOOD and s.p.y >= 4.0 and s.t < s.l:
			s.t = s.l
			_stain(s.p.x, randf_range(4.0, 11.0), 0.0)
	sparks.assign(sparks.filter(func(s: Dictionary) -> bool: return s.t < s.l and s.p.y < 40.0))
	for s in stains:
		s.r = move_toward(s.r, s.to, delta * s.to * 0.45)
	for c in cues:
		c[0] -= delta
		if c[0] <= 0.0:
			_sound(c[1], c[2], c[3])
	cues.assign(cues.filter(func(c: Array) -> bool: return c[0] > 0.0))
	if music_fade > 0.0:
		music_fade = maxf(0.0, music_fade - delta)
		music.volume_db = linear_to_db(maxf(options.music * music_fade / 1.2, 0.0001))
		if music_fade == 0.0:
			music.stop()


## ---- sound

func _sound(n: String, volume := 1.0, pitch := 1.0) -> void:
	var v := voices[0]
	for p in voices:
		if not p.playing:
			v = p
			break
	v.stream = sounds[n]
	v.volume_db = linear_to_db(maxf(volume * options.effects, 0.0001))
	v.pitch_scale = pitch * randf_range(0.96, 1.04)
	v.play()


func _cue(after: float, n: String, volume := 1.0, pitch := 1.0) -> void:
	cues.append([after, n, volume, pitch])


func _play_music(n: String) -> void:
	music_fade = 0.0
	music.stream = sounds[n]
	music.volume_db = linear_to_db(maxf(options.music, 0.0001))
	music.stream_paused = false
	music.play()


## ---- what the rules report

func _on_event(kind: String, at: Vector2, who: int) -> void:
	var f := duel.fighters[who]
	var c: Dictionary = f.kit.clips[f.clip]
	match kind:
		"swing":
			_cue(maxf(0.0, float(c.hit) / float(c.fps) - 0.10), "attaque-1", 0.8)
			if randf() < 0.30:
				_cue(0.05, "cri-attaque-voix3", 0.8)
			return
		"kick":
			_cue(0.08, "attaque-1", 0.35, 0.7)
			return
		"roll":
			_sound("roulade-2", 0.9)
			return
		"whirl":
			for i in 5:
				_cue(0.1 + i * 0.40, "attaque-1", 0.5, 0.75)
			return
		"victory":
			var shout: String = SHOUTS[duel.victory].pick_random()
			_cue(0.25, shout)
			duel.cheer = sounds[shout].get_length() + 0.25
			return
		"block":
			_sound("parade-4")
		"ward":
			_sound("choc-1")
		"boot", "butt":
			_sound("pied-1", 1.0, 1.0 if kind == "boot" else 0.8)
			_pain()
		"hit":
			_sound("touche-1")
			_pain()
		"kneel":
			_sound("touche-1", 1.0, 0.8)
			_sound("cri-douleur-voix4", 1.0, 0.7)
			_cue(Duel.KNEE_DOWN, "choc-1", 0.7, 0.55)
		"kill":
			_sound("touche-1", 1.0, 0.9)
			_sound("cri-douleur-voix2" if duel.fighters[1 - who].clip == "kn" else "mort-voix1")
		"behead":
			_sound("touche-1", 1.0, 0.8)
			_sound("choc-1", 0.5, 0.7)
	if duel.winner == 0 and slot >= 0:
		campaign.win(slot, cast[1])
	shake = {"hit": 9.0, "block": 6.0, "ward": 5.0, "boot": 8.0, "butt": 9.0, "kneel": 14.0, "kill": 18.0, "behead": 22.0}[kind]
	var clash := kind in ["block", "ward"]
	var red := options.blood and kind in ["hit", "kneel", "kill", "behead"]
	for i in 34 if kind in ["kill", "behead"] else 20:
		var v := Vector2.from_angle(randf_range(0.0, TAU)) * randf_range(200.0, 900.0)
		sparks.append({"p": at, "v": v + Vector2(0, -150), "t": 0.0, "l": randf_range(0.18, 0.48), "w": randf_range(2.0, 6.0),
			"c": Color(1.0, 0.96, 0.86) if clash else Color(1.0, 0.80, 0.45), "flash": false})
	if red:
		for i in 14 if kind == "hit" else 30:
			_drop(at, Vector2(f.dir * randf_range(60.0, 520.0), randf_range(-420.0, 60.0)), 1.2)
	sparks.append({"p": at, "v": Vector2.ZERO, "t": 0.0, "l": 0.12, "w": 8.0, "c": CREAM, "flash": true})
	if kind == "behead":
		var loser := duel.fighters[1 - who]
		# the giant's head was bowed: four pictures of the 24
		head = {"p": _neck(loser) + Vector2(0, -45) * _size(loser), "v": Vector2(-loser.dir * 360.0, -640.0), "a": 4.0 if loser.can("gd") else 0.0, "kicked": false}


func _pain() -> void:
	if randf() < 0.6:
		_cue(0.05, ["cri-douleur-voix2", "cri-douleur-voix4"].pick_random(), 0.9)


## ---- after the last blow

func _drop(p: Vector2, v: Vector2, life: float) -> void:
	if options.blood:
		sparks.append({"p": p, "v": v, "t": 0.0, "l": life, "w": 2.0 + 7.0 * pow(randf(), 2.0), "c": BLOOD, "flash": false})


## Blood on the ground: grows up to its size.
func _stain(x: float, size: float, grown := 1.0) -> void:
	if options.blood and stains.size() < 160:
		stains.append({"x": x, "y": randf_range(-3.0, 16.0) if size < 20.0 else 5.0, "r": size * (1.0 if grown == 0.0 else 0.15), "to": size,
			"seed": randf() * 9.0})


func _neck(f: Duel.Fighter) -> Vector2:
	var at: Array = f.kit.clips.dec.neck[duel.frame(f)]
	return Vector2(f.x + f.dir * at[0], at[1])


## Fallen forward, the feet behind. Beheaded, all fall on their back but the giant, who was on one knee.
func _face_down(f: Duel.Fighter) -> bool:
	return f.clip == "die" or f.can("gd")


func _size(f: Duel.Fighter) -> float:
	return GIANT if f.can("gd") else 1.0


## Moves the severed head, makes the neck spurt for a second, then spreads the blood.
func _bleed(delta: float) -> void:
	var loser := duel.fighters[1 - duel.winner]
	if loser.t > 1.45 and not trail.has("pool"):
		trail.pool = true
		if loser.clip == "dec":
			_stain(_neck(loser).x - loser.dir * 20.0, 130.0 * _size(loser))
		else:
			_stain(loser.x + loser.dir * 270.0 * _size(loser), 95.0 * _size(loser))
	if head.is_empty():
		return
	if loser.t < 1.1:
		# as many on a fast screen as on a slow one
		spurt += delta * 180.0
		while spurt >= 1.0:
			spurt -= 1.0
			_drop(_neck(loser), Vector2(randf_range(-130.0, 130.0), randf_range(-620.0, -250.0) * (1.2 - loser.t)), 1.0)
	head.v.y += 1700.0 * delta
	head.p += head.v * delta
	var radius := HEAD_RADIUS * _size(loser)
	if head.p.y > -radius:
		head.p.y = -radius
		if head.v.y > 260.0:
			_stain(head.p.x, 16.0)
		head.v.y *= -0.35 if head.v.y > 120.0 else 0.0
		head.v.x = move_toward(head.v.x, 0.0, (0.0 if head.kicked else 260.0) * delta)
	if not head.kicked and (head.p.x < 150.0 or head.p.x > Place.WIDE - 150.0):
		head.p.x = clampf(head.p.x, 150.0, Place.WIDE - 150.0)
		head.v.x *= -0.5
	# one turn of the 24 frames for one circumference
	head.a += loser.dir * head.v.x * delta * 24.0 / (TAU * radius)


func _play_finale(delta: float) -> void:
	var loser := duel.fighters[1 - duel.winner]
	if finale == null:
		finale = Finale.new(troll_clips, loser)
		finale.cut.connect(func(at: Vector2) -> void:
			_sound("touche-1", 1.0, 0.8)
			_sound("choc-1", 0.5, 0.7)
			shake = 22.0
			for i in 46:
				_drop(at, Vector2(loser.dir * randf_range(-476.0, 336.0), randf_range(-728.0, -84.0)), 1.2))
		finale.booted.connect(func(at: Vector2) -> void:
			_sound("pied-1")
			_sound("musique-tete", options.music)
			shake = 10.0
			for i in 22:
				_drop(at, Vector2(loser.dir * randf_range(-868.0, -56.0), randf_range(-588.0, -56.0)), 1.2))
		finale.caught.connect(func(at: Vector2) -> void:
			_sound("roulade-2", 0.8)
			for i in 14:
				_drop(at, Vector2(loser.dir * randf_range(-84.0, 336.0), randf_range(-336.0, 56.0)), 1.2))
		finale.laughed.connect(func() -> void:
			for n in LAUGHS:
				if sounds.has(n):
					_cue(0.0 if n == LAUGHS[0] else 0.35, n))
		finale.over.connect(func() -> void:
			troll_done = true
			music_fade = 1.2)
		_play_music("musique-troll")
	if duel.stop > 0.0:
		return
	finale.step(delta, loser, duel.fighters[duel.winner])
	if loser.clip != "kd":
		return
	var neck := Vector2(loser.x + loser.dir * Finale.NECK.x, Finale.NECK.y)
	if loser.t < 0.67:
		spurt += delta * 112.0
		while spurt >= 1.0:
			spurt -= 1.0
			_drop(neck, Vector2(loser.dir * randf_range(-126.0, 168.0), randf_range(-602.0, -336.0) * (1.0 - 0.75 * loser.t)), 1.2)
	elif loser.t > 1.0 and not trail.has("pool"):
		trail.pool = true
		_stain(loser.x + loser.dir * 135.0, 100.0)


func _walk_troll(delta: float) -> void:
	var loser := duel.fighters[1 - duel.winner]
	if troll == null:
		if over_since < 2.4 or troll_done:
			return
		var spot: Dictionary = loser.kit.get("feet", feet)[loser.clip]
		var ahead := _face_down(loser)
		# in on the side of the head, out on the side of the feet
		troll = Troll.new(troll_clips, ahead == (loser.dir > 0), loser.x + loser.dir * float(spot.x))
		troll.kicked.connect(_kick_head)
		troll.gone.connect(func() -> void:
			troll_done = true
			music_fade = 1.2)
		_play_music("musique-troll")
	if troll_done:
		return
	troll.step(delta, head.p.x if not head.is_empty() and not head.kicked else NAN)
	if troll.holding and troll.clip == "td":
		# the body leaves a trail from where it lay
		var way := loser.dir * (1.0 if _face_down(loser) else -1.0)
		var at := loser.x + troll.body_x + way * (250.0 if loser.clip == "die" else 380.0) * _size(loser)
		if absf(at - float(trail.get("x", 1e9))) > 15.0:
			trail.x = at
			if loser.clip == "dec" or randf() < 0.4:
				_stain(at, randf_range(11.0, 19.0), 0.0)


func _kick_head() -> void:
	head.kicked = true
	head.v = Vector2(troll.dir * 1050.0, -760.0)
	_sound("pied-1")
	_sound("musique-tete", options.music)
	shake = 10.0
	for i in 18:
		_drop(head.p, Vector2(troll.dir * randf_range(80.0, 700.0), randf_range(-560.0, -60.0)), 1.2)


## ---- drawing

static func _blot_colors() -> PackedColorArray:
	var all := PackedColorArray()
	for color in [INK, DARK_BLOOD, BLOOD]:
		for i in 66:
			all.append(color)
	return all


func _sprite(c: CanvasItem, who: String, clip: String, i: int, at: Vector2, side: float, turned := 0.0) -> void:
	if not sheets.has(who):
		return
	var pack: Dictionary = sheets.packs[who]
	var fr: Array = pack.frames[clip][i]
	c.draw_set_transform(at, turned, Vector2(side * SCALE, SCALE))
	c.draw_texture_rect_region(pack.pages[int(fr[0])], Rect2(fr[5], fr[6], fr[3], fr[4]), Rect2(fr[1], fr[2], fr[3], fr[4]))


func _shadow(c: CanvasItem, x: float, wide: float) -> void:
	c.draw_set_transform(Vector2(x, GROUND + 3.0), 0.0, Vector2(1.0, 0.085))
	c.draw_circle(Vector2.ZERO, wide, Color(place.shade, 0.42))


func _draw_actors(c: CanvasItem) -> void:
	_draw_stains(c)
	for f in duel.fighters:
		if f.fallen() and f.t > 0.9:
			_shadow(c, f.x + (troll.body_x if troll else 0.0) + f.dir * (210.0 if _face_down(f) else -210.0) * _size(f), 250.0 * _size(f))
		else:
			_shadow(c, f.x + f.dir * 12.0, 130.0 if f.airborne() else 165.0 * _size(f))
	if troll:
		_shadow(c, troll.x, 95.0)
	# the striker is drawn in front, and the one who rolls
	var first := 0 if duel.fighters[1].clip in Duel.DAMAGE or duel.fighters[1].rolling() or duel.winner == 1 else 1
	for i in [first, 1 - first]:
		_draw_fighter(c, i)
	if troll:
		_sprite(c, "troll", troll.clip, troll.frame(), Vector2(troll.x, GROUND), troll.dir)
	if finale and finale.stage == "falling":
		_draw_loose_head(c)
	if not head.is_empty():
		var turn: Array = sheets.packs[cast[1 - duel.winner]].frames.hd if sheets.has(cast[1 - duel.winner]) else []
		if turn:
			# the nearest of the 24 pictures, turned by what is left: a slow roll has no steps
			var side := duel.fighters[1 - duel.winner].dir
			var near := roundf(head.a)
			_sprite(c, cast[1 - duel.winner], "hd", posmod(int(near), turn.size()), Vector2(head.p.x, GROUND + head.p.y),
				side, side * (head.a - near) * TAU / turn.size())
	c.draw_set_transform(Vector2(0.0, GROUND))
	drops.clear()
	drop_colors.clear()
	for s in sparks:
		var k: float = 1.0 - s.t / s.l
		if s.flash:
			for a in 8:
				var way := Vector2.from_angle(a * 0.785 + 0.3) * (26.0 + 90.0 * (1.0 - k))
				c.draw_line(s.p + way * 0.5, s.p + way * 1.2, s.c, s.w * k, true)
		elif s.c == BLOOD:
			_add_drop(s, s.w + 2.5, INK)
			_add_drop(s, s.w, BLOOD)
		else:
			_add_drop(s, s.w * k * 0.7, s.c)
	_draw_triangles(c, drops, drop_colors, PackedInt32Array(range(drops.size())))
	c.draw_set_transform(Vector2.ZERO)


## The troll of the special defeat and the head they catch, in front of the pillars.
func _draw_keeper(c: CanvasItem) -> void:
	if finale == null:
		return
	# once caught, the head is in the fingers
	if finale.stage == "held":
		_draw_loose_head(c)
	_shadow(c, finale.troll_x, 95.0)
	_sprite(c, "troll", finale.troll_clip, finale.troll_frame(), Vector2(finale.troll_x, GROUND), duel.fighters[1 - duel.winner].dir)
	if finale.stage == "flying":
		_draw_loose_head(c)
	c.draw_set_transform(Vector2.ZERO)


func _draw_loose_head(c: CanvasItem) -> void:
	var side := duel.fighters[1 - duel.winner].dir
	var near := roundf(finale.turned)
	_sprite(c, cast[1 - duel.winner], "hd", posmod(int(near), 24), Vector2(finale.head.x, GROUND + finale.head.y), side,
		side * (finale.turned - near) * TAU / 24.0)


## A drop in flight: a round head and a tail that thins out behind it.
func _add_drop(s: Dictionary, r: float, color: Color) -> void:
	if r < 0.4:
		return
	var back: Vector2 = -s.v.normalized() if s.v != Vector2.ZERO else Vector2.UP
	var tip: Vector2 = s.p + back * maxf(r, r + minf(s.v.length() * 0.035, r * 6.0))
	var last: Vector2 = s.p + back.orthogonal() * r
	for i in 6:
		var next: Vector2 = s.p + back.orthogonal().rotated(-(i + 1) * PI / 6.0) * r
		drops.append_array([tip, last, next])
		last = next
	for i in 18:
		drop_colors.append(color)


## Inked blots lying flat on the ground. Each keeps its triangles, worked out again only while it grows.
func _draw_stains(c: CanvasItem) -> void:
	var fresh := stains.is_empty()
	for s in stains:
		if s.get("drawn", -1.0) != s.r:
			s.drawn = s.r
			s.shape = _blot(s)
			fresh = true
	if fresh:
		blots.clear()
		blot_colors.clear()
		for s in stains:
			blots.append_array(s.shape)
			blot_colors.append_array(BLOT_COLORS)
		blot_order = PackedInt32Array(range(blots.size()))
	_draw_triangles(c, blots, blot_colors, blot_order)


func _blot(s: Dictionary) -> PackedVector2Array:
	var shape := PackedVector2Array()
	var flat := Vector2(1.0, 0.17)
	var middle := Vector2(s.x, GROUND + s.y)
	for layer in [[1.0, 3.0], [1.0, 0.0], [0.72, 0.0]]:
		var rim := PackedVector2Array()
		for i in 22:
			var a := i * TAU / 22.0
			var r: float = s.r * layer[0] * (1.0 + 0.16 * sin(a * 3.0 + s.seed) + 0.10 * sin(a * 5.0 + s.seed * 2.0)) + layer[1]
			rim.append(middle + Vector2.from_angle(a) * r * flat)
		for i in 22:
			shape.append_array([middle, rim[i], rim[(i + 1) % 22]])
	return shape


func _draw_triangles(c: CanvasItem, points: PackedVector2Array, colors: PackedColorArray, order: PackedInt32Array) -> void:
	if not points.is_empty():
		RenderingServer.canvas_item_add_triangle_array(c.get_canvas_item(), order, points, colors)


func _draw_fighter(c: CanvasItem, i: int) -> void:
	var f := duel.fighters[i]
	var jolt := (randf() - 0.5) * 7.0 if duel.stop > 0.0 and (f.clip in Duel.HURTS or f.clip in ["pb", "die", "dec"]) else 0.0
	var clip := f.clip
	var n := duel.frame(f)
	var at := Vector2(f.x + jolt, GROUND - f.lift)
	if f.fallen() and troll and troll.holding:
		# the sword stays where it fell
		var back := f.clip == "dec"
		_sprite(c, cast[i], "sb" if back else "sf", 0, at, f.dir)
		if troll_done:
			return
		clip = "gb" if back else "gf"
		# the 18 frames lift the feet along a smooth step: undo it so that they stay in the hand
		n = roundi(17.0 * (0.5 - sin(asin(1.0 - 2.0 * troll.raised) / 3.0)))
		at.x += troll.body_x
	_sprite(c, cast[i], clip, n, at, f.dir)


func _draw_hud(c: CanvasItem) -> void:
	if booting or pending:
		_draw_loading(c)
		return
	if not playing or menu.visible:
		return
	var names := cast.map(campaign.title)
	for i in 2:
		var label: String = ("Joueur %d : " % (i + 1) if two_players else "") + names[i]
		var long := title_font.get_string_size(label, HORIZONTAL_ALIGNMENT_LEFT, -1, 34).x
		# the right side is the same drawing seen in a mirror, except for the words
		if i == 1:
			c.draw_set_transform(Vector2(1920, 0), 0.0, Vector2(-1, 1))
		_draw_life(c, duel.fighters[i].hp / 100.0, shown_hp[i] / 100.0, long + 104.0)
		c.draw_set_transform(Vector2.ZERO)
		_text(c, label, 320.0 if i == 0 else 1600.0 - long, -1.0, 154.0, 34, title_font, CREAM, HORIZONTAL_ALIGNMENT_LEFT)
	c.draw_texture(art.bouclier, Vector2(880, 4))
	if slot >= 0:
		_text(c, "Combat", 880.0, 160.0, 59.0, 21, title_font)
		_text(c, str(campaign.rank(cast[1]) + 1), 880.0, 160.0, 104.0, 58, title_font)
		_text(c, "sur %d" % campaign.foes.size(), 880.0, 160.0, 126.0, 20, title_font)
	elif not two_players:
		_text(c, "Niveau", 880.0, 160.0, 68.0, 21, title_font)
		_text(c, Robot.LEVELS[int(robot.level)].name, 880.0, 160.0, 102.0, 32, title_font)
	if duel.entering or banner > 0.0:
		_draw_banner(c, "combattez", 179.0, minf(1.0, banner * 2.0))
	elif over_since > 0.8 and (finale == null or troll_done):
		var champion := slot >= 0 and duel.winner == 0 and campaign.next(slot) == ""
		_draw_banner(c, "tournoi-gagne" if champion else "emporte-" + ("joueur%d" % (duel.winner + 1) if two_players else str(cast[duel.winner])), 189.0, 1.0)
		if champion:
			_text(c, "Le Colosse est tombé. Plus personne ne vous résiste.", 0.0, 1920.0, 410.0, 38)
	if duel.entering or over_since > 1.6:
		var what := "passer" if duel.entering else "un nouveau combat" if slot < 0 else "continuer"
		if slot >= 0 and duel.winner == 0 and campaign.next(slot) != "":
			what = "affronter " + str(campaign.foe(campaign.next(slot)).name)
		_text(c, "Frapper pour %s      Échap : menu" % what, 0.0, 1920.0, 1052.0, 34)


func _draw_loading(c: CanvasItem) -> void:
	c.draw_texture(menu.art["fond-titre" if booting else "fond-vide"], Vector2.ZERO)
	if booting:
		c.draw_texture(menu.art.titre, Vector2.ZERO)
	else:
		_text(c, " contre ".join(cast.map(campaign.title)), 0.0, 1920.0, 520.0, 100, title_font)
	var x := 1152.0 if booting else 720.0
	_text(c, "Chargement...", x, 480.0, 700.0, 40)
	c.draw_rect(Rect2(x - 4, 726, 488, 20), INK)
	c.draw_rect(Rect2(x, 730, 480.0 * _needs().filter(sheets.has).size() / _needs().size(), 12), BLOOD.lightened(0.15))


## Life as blood in the groove of a sword. It runs dry from the tip to the guard.
func _draw_life(c: CanvasItem, life: float, late: float, wide: float) -> void:
	var plate: Texture2D = art.plaque
	var high := plate.get_height()
	var inner := wide - 80.0
	c.draw_texture_rect_region(plate, Rect2(262, 113, 40, high), Rect2(0, 0, 40, high))
	c.draw_texture_rect_region(plate, Rect2(302, 113, inner, high), Rect2(40, 0, minf(inner, plate.get_width() - 80.0), high))
	c.draw_texture_rect_region(plate, Rect2(302 + inner, 113, 40, high), Rect2(plate.get_width() - 40, 0, 40, high))
	c.draw_texture(art.epee, _at(gauge.origine_epee))
	var from: float = gauge.gauge_x0
	var to: float = gauge.gauge_x1
	_draw_gauge(c, art.perte, _at(gauge.origine_perte), lerpf(from, to, late))
	if life <= 0.0:
		return
	var end := lerpf(from, to, life)
	var torn := end < to - 70.0
	_draw_gauge(c, art.sang, _at(gauge.origine_sang), end - 8.0 if torn else end)
	if torn:
		# the groove is narrower near the guard
		var thin := minf(1.0, remap(end, from, from + 34.0, 9.0, 14.5) / 14.5)
		var tip: Texture2D = art["sang-bout"]
		var cut := maxf(0.0, 170.0 - (end - from - 3.0))
		c.draw_texture_rect_region(tip, Rect2(end - 170.0 + cut, float(gauge.axe_y) - 20.0 * thin, tip.get_width() - cut, tip.get_height() * thin),
			Rect2(cut, 0, tip.get_width() - cut, tip.get_height()))


func _at(p: Array) -> Vector2:
	return Vector2(p[0], p[1])


func _draw_gauge(c: CanvasItem, t: Texture2D, at: Vector2, end: float) -> void:
	var w := minf(end - at.x, t.get_width())
	if w > 0.0:
		c.draw_texture_rect_region(t, Rect2(at, Vector2(w, t.get_height())), Rect2(0, 0, w, t.get_height()))


func _draw_banner(c: CanvasItem, words: String, y: float, a: float) -> void:
	c.draw_texture(art.bandeau, Vector2(210, 170), Color(1, 1, 1, a))
	var t: Texture2D = art[words]
	c.draw_texture(t, Vector2(roundf(960.0 - t.get_width() / 2.0), y), Color(1, 1, 1, a))


func _text(c: CanvasItem, text: String, x: float, w: float, y: float, size: int, font := text_font, color := CREAM,
		side := HORIZONTAL_ALIGNMENT_CENTER) -> void:
	c.draw_string_outline(font, Vector2(x, y), text, side, w, size, maxi(6, size / 7), Color(INK, color.a))
	c.draw_string(font, Vector2(x, y), text, side, w, size, color)
