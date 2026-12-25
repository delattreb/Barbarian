## Start and pause menu, and the options dialog. Arrows, mouse or gamepad. Laid out for 1920 x 1080.
class_name Menu
extends CanvasLayer

## -1 for a free fight, -2 for two players, else the saved game to play.
signal fight(slot: int)
signal retry
signal give_up
signal resume
signal quit
signal changed

## The interface has 1.2 pixels for one of the game's 1600 x 900.
const FINE := 1.2
const INK := Color8(18, 12, 9)
const CREAM := Color8(250, 235, 201)
const DIM := Color8(214, 196, 164)
const GOLD := Color8(236, 176, 84)
## Inner frame of each window; its picture runs over by 30 on the sides and 46 above.
const WINDOWS := {
	"tournoi": Rect2(360, 400, 1200, 600), "options": Rect2(170, 62, 1580, 972), "libre": Rect2(480, 430, 960, 530),
	"duo": Rect2(420, 410, 1080, 600), "coups": Rect2(30, 46, 1860, 1012), "pause": Rect2(640, 190, 640, 730),
	"defaite": Rect2(490, 330, 940, 480),
}
## Name, buttons, effect, counter.
const MOVES := {
	"Coups normaux": [
		["Se déplacer", "left ou right", "Avance ou recule en restant en garde.", ""],
		["Frapper", "strike", "Coup moyen. Trois appuis enchaînent trois coups.", "Parer, puis frapper."],
		["Coup haut", "up + strike", "Le plus fort des coups normaux.", "Parer ou se baisser."],
		["Coup bas", "down + strike", "Passe sous la garde.", "Sauter ou rouler."],
		["Coup de pied", "kick", "Casse la garde et repousse.", "Sauter ou rouler."],
		["Parer", "block", "Arrête les coups d'épée et déséquilibre l'attaquant.", "Coup bas ou coup de pied."],
		["Sauter, se baisser", "up ou down", "Évite un coup bas ; évite un coup haut.", ""],
		["Roulade", "roll", "Avance, ou recule avec la direction. Intouchable pendant le tour.", "Attendre le relevé."],
	],
	"Coups spéciaux": [
		["Décapitation", "Reculer + strike", "Tour complet, puis coup au cou : mortel s'il touche. Lent.", "Se baisser, parer, ou frapper pendant le tour."],
		["Décapiter Le Colosse", "Reculer + strike", "Seulement quand il a un genou à terre, presque vaincu.", "Il se relève après deux secondes."],
		["Garde tournoyante", "block (maintenu)", "Arrête tous les coups d'épée et repousse. Deux secondes au plus.", "Coup bas, coup de pied ou coup de tête."],
		["Estoc", "Avancer + strike", "De loin seulement : l'épée part tout droit.", "Parer."],
		["Coup de tête", "Avancer + kick", "De très près : étourdit et permet d'enchaîner.", "Se baisser ou garder ses distances."],
		["Passer derrière", "Avancer + roll", "De près : la roulade finit dans le dos de l'adversaire.", "Se retourner et frapper."],
	],
}

var options: Options
var campaign: Campaign
## A fight is under way: the menu can go back to it.
var paused := false
var art := {}
var _title_font: Font = preload("res://titre.woff2")
var _text_font: Font = preload("res://texte.woff2")
var _root := Control.new()
var _backdrop := TextureRect.new()
var _shade := ColorRect.new()
var _title := TextureRect.new()
var _version: Label
var _home := Control.new()
var _pause: Control
var _sheet: Control
var _help: Control
var _climb: Control
var _free: Control
var _duo: Control
var _loser: Control
var _help_back: Button
var _duo_go: Button
var _duo_pads: Label
## Seats that have a gamepad, told by the game.
var seated := [false, false]
var _loser_face := TextureRect.new()
var _loser_text := TextureRect.new()
var _loser_go: Button
var _slots: Array[Button] = []
var _free_go: Button
## The saved game whose erasing waits for a second press.
var _erasing := -1
## Whose keys the help shows.
var _help_player := 0
var _go: Button
var _resume: Button
var _binds: Array[Button] = []
## Waiting for a key or a button: [device, action].
var _listening := []
var _hint: Label
var _refreshers: Array[Callable] = []


func _init(o: Options, saved: Campaign) -> void:
	options = o
	campaign = saved
	layer = 5
	for n in ["fond-titre.webp", "fond-vide.webp", "titre.png", "bouton.png", "bouton-choisi.png"]:
		art[n.get_basename()] = load("res://ui/" + n)
	for n in WINDOWS:
		art[n] = load("res://ui/fenetre-%s.webp" % n)
	for f in campaign.foes:
		for n in ["portrait-", "vaincu-"]:
			art[n + f.id] = load("res://ui/%s%s.png" % [n, f.id])


func _ready() -> void:
	# Godot binds no gamepad button to "accept"; A always chooses, whatever it does in a fight
	var press := InputEventJoypadButton.new()
	press.device = -1
	press.button_index = JOY_BUTTON_A
	InputMap.action_add_event("ui_accept", press)
	_shade.color = Color(0, 0, 0, 0.5)
	_shade.size = Vector2(1920, 1080)
	_root.size = Vector2(1920, 1080)
	_root.scale = Vector2.ONE / FINE
	_root.theme = _theme()
	add_child(_root)
	_title.texture = art.titre
	for c in [_shade, _backdrop, _title]:
		_root.add_child(c)
	_version = _label(_root, "Version " + str(ProjectSettings.get_setting("application/config/version")), 23, 1594, 1041, 300, DIM, HORIZONTAL_ALIGNMENT_RIGHT)
	_root.add_child(_home)
	var help := ["Tous les coups", _open_help]
	var setup := ["Options", _open_sheet]
	var leave := ["Quitter", func() -> void: quit.emit()]
	var plays := [["Tournoi", open_campaign], ["Combat libre", _open_free], ["Deux joueurs", _open_duo], help, setup, leave]
	for i in plays.size():
		var b := _button(_home, plays[i][0], plays[i][1], Rect2(1146, 550 + i * 84, 492, 64), 39)
		b.add_theme_font_override("font", _title_font)
		for look in [["normal", "bouton"], ["hover", "bouton"], ["pressed", "bouton-choisi"], ["focus", "bouton-choisi"]]:
			var box := StyleBoxTexture.new()
			box.texture = art[look[1]]
			box.set_expand_margin_all(14)
			box.expand_margin_top = 13
			box.expand_margin_bottom = 13
			b.add_theme_stylebox_override(look[0], box)
		if i == 0:
			_go = b
	_pause = _window("pause")
	plays.push_front(["Reprendre", func() -> void: resume.emit()])
	for i in plays.size():
		var b := _button(_pause, plays[i][0], plays[i][1], Rect2(740, 262 + i * 88, 440, 64), 34)
		if i == 0:
			_resume = b
	_build_sheet()
	_build_help()
	_build_campaign()
	_build_free()
	_build_duo()
	_build_loser()
	_refresh()
	open()


func open() -> void:
	_only(_pause if paused else _home)
	_refresh()
	(_resume if paused else _go).grab_focus()


## Goes back one step; true when the menu had something to close.
func back() -> bool:
	if not _listening.is_empty():
		_listening = []
		_refresh()
		return true
	if _sheet.visible or _help.visible or _climb.visible or _free.visible or _duo.visible:
		open()
		return true
	return false


func _only(part: Control) -> void:
	show()
	for p in [_home, _pause, _sheet, _help, _climb, _free, _duo, _loser]:
		p.visible = p == part
	# the fight stays in sight behind these two
	var over := part in [_pause, _loser]
	_shade.visible = over
	_backdrop.visible = not over
	_backdrop.texture = art["fond-titre" if part == _home else "fond-vide"]
	_title.visible = part in [_home, _climb, _free, _duo]
	_title.scale = Vector2.ONE * (1.0 if part == _home else 0.7)
	_title.position = Vector2.ZERO if part == _home else Vector2(288, -4)
	_version.visible = part != _help


func open_campaign() -> void:
	_only(_climb)
	_erasing = -1
	_refresh()
	for b in _slots:
		if not b.disabled:
			b.grab_focus()
			break


func _open_free() -> void:
	_only(_free)
	_free_go.grab_focus()


func _open_duo() -> void:
	_only(_duo)
	_refresh()
	_duo_go.grab_focus()


## A gamepad came or went.
func seat(now: Array) -> void:
	seated = now
	_refresh()


## After a defeat in the tournament.
func ask_loser(foe: String) -> void:
	_only(_loser)
	_loser_face.texture = art["portrait-" + foe]
	_loser_text.texture = art["vaincu-" + foe]
	_loser_text.position = Vector2(roundf(960.0 - _loser_text.texture.get_width() / 2.0), 430)
	_loser_go.grab_focus()


func _window(n: String) -> Control:
	var w := TextureRect.new()
	w.texture = art[n]
	w.position = WINDOWS[n].position - Vector2(30, 46)
	var all := Control.new()
	all.add_child(w)
	_root.add_child(all)
	return all


func _build_campaign() -> void:
	_climb = _window("tournoi")
	_label(_climb, "Battez chaque adversaire pour affronter le suivant. La partie est enregistrée après chaque victoire.", 26, 360, 478, 1200)
	for i in Campaign.SLOTS:
		var y := 518.0 + i * 96.0
		var b := _button(_climb, "", func() -> void:
			if campaign.slots[i].is_empty():
				campaign.begin(i, options.climb)
			fight.emit(i), Rect2(432, y, 760, 72), 33)
		_slots.append(b)
		var e := _button(_climb, "", func() -> void:
			if _erasing == i:
				campaign.erase(i)
			_erasing = i if _erasing != i else -1
			_refresh()
			if campaign.slots[i].is_empty():
				b.grab_focus(), Rect2(1248, y, 240, 72), 31)
		_refreshers.append(func() -> void:
			b.text = _slot_text(i)
			b.disabled = not campaign.slots[i].is_empty() and campaign.next(i) == ""
			b.focus_mode = Control.FOCUS_NONE if b.disabled else Control.FOCUS_ALL
			b.size.x = 1056 if campaign.slots[i].is_empty() else 760
			e.visible = not campaign.slots[i].is_empty()
			e.text = "Confirmer ?" if _erasing == i else "Effacer")
	_rule(_climb, 450, 1470, 824)
	_toggle(_climb, func() -> String: return "Nouvelle partie : " + str(Robot.LEVELS[options.climb].name),
		func() -> void: options.climb = (options.climb + 1) % Robot.LEVELS.size(), Rect2(610, 862, 440, 64))
	_button(_climb, "Retour", open, Rect2(1094, 862, 216, 64), 30)


func _slot_text(i: int) -> String:
	var s := campaign.slots[i]
	if s.is_empty():
		return "Partie %d : nouvelle partie" % (i + 1)
	var level := str(Robot.LEVELS[s.level].name)
	var foe := campaign.next(i)
	if foe == "":
		return "Partie %d : %d adversaires vaincus (%s)" % [i + 1, campaign.foes.size(), level]
	return "Partie %d : %s, combat %d sur %d (%s)" % [i + 1, campaign.foe(foe).name, campaign.rank(foe) + 1, campaign.foes.size(), level]


func _build_free() -> void:
	_free = _window("libre")
	_free_go = _button(_free, "Combattre", func() -> void: fight.emit(-1), Rect2(590, 506, 740, 72), 36)
	_chooser(_free, Rect2(590, 606, 740, 72), func(by: int) -> void:
		options.foe = campaign.foes[posmod(campaign.rank(options.foe) + by, campaign.foes.size())].id,
		func() -> String: return "Adversaire : " + str(campaign.foe(options.foe).name))
	_toggle(_free, func() -> String: return "Ordinateur : " + str(Robot.LEVELS[options.level].name),
		func() -> void: options.level = (options.level + 1) % Robot.LEVELS.size(), Rect2(590, 706, 740, 72), 33)
	_rule(_free, 570, 1350, 812)
	_button(_free, "Retour", open, Rect2(810, 846, 300, 64), 30)


func _build_duo() -> void:
	_duo = _window("duo")
	_duo_go = _button(_duo, "Combattre", func() -> void: fight.emit(-2), Rect2(530, 486, 860, 72), 36)
	for i in 2:
		_chooser(_duo, Rect2(530, 586 + i * 96, 860, 72), func(by: int) -> void:
			var who := campaign.fighters()
			options.duo[i] = who[posmod(who.find(options.duo[i]) + by, who.size())],
			func() -> String: return "Joueur %d : %s" % [i + 1, campaign.title(options.duo[i])])
	_duo_pads = _label(_duo, "", 27, 420, 804, 1080, DIM)
	_refreshers.append(func() -> void:
		var by := []
		for i in 2:
			by.append("Joueur %d : %s" % [i + 1, "manette ou clavier" if seated[i] else "clavier (pas de manette %d)" % (i + 1)])
		_duo_pads.text = "      ".join(by))
	_rule(_duo, 510, 1410, 850)
	_button(_duo, "Retour", open, Rect2(810, 886, 300, 64), 30)


## "<", the present choice, ">".
func _chooser(parent: Control, at: Rect2, turn: Callable, text: Callable) -> void:
	var by := func(step: int) -> void:
		turn.call(step)
		_save()
	_button(parent, "<", by.bind(-1), Rect2(at.position, Vector2(80, at.size.y)), 36)
	var b := _button(parent, "", by.bind(1), at.grow_individual(-126, 0, -126, 0), 33)
	_refreshers.append(func() -> void: b.text = text.call())
	_button(parent, ">", by.bind(1), Rect2(at.end.x - 80, at.position.y, 80, at.size.y), 36)


func _build_loser() -> void:
	_loser = _window("defaite")
	_loser_face.position = Vector2(700, 158)
	_loser.add_child(_loser_face)
	_loser.add_child(_loser_text)
	_loser_go = _button(_loser, "Recommencer", func() -> void: retry.emit(), Rect2(690, 542, 540, 76), 37)
	_button(_loser, "Abandonner", func() -> void: give_up.emit(), Rect2(690, 638, 540, 76), 37)
	_label(_loser, "Votre partie est enregistrée : vous pourrez la reprendre plus tard.", 25, 490, 756, 940)


func _open_sheet() -> void:
	_only(_sheet)
	_binds[0].grab_focus()


func _open_help() -> void:
	_only(_help)
	_refresh()
	_help_back.grab_focus()


func _build_help() -> void:
	_help = _window("coups")
	var wide := [258, 276, 276, 456, 396]
	var y := 102.0
	for group in MOVES:
		var x := 82.0
		for i in 5:
			_label(_help, [group, "Clavier", "Manette", "Effet", "Comment le contrer"][i], 29, x, y + 15, wide[i], GOLD, HORIZONTAL_ALIGNMENT_LEFT)
			x += wide[i] + 22
		_line(_help, Rect2(82, y + 35, 1756, 2), Color8(110, 72, 40))
		y += 42.0
		for k in MOVES[group].size():
			var m: Array = MOVES[group][k]
			var lines := 1
			for i in [2, 3]:
				lines = maxi(lines, roundi(_text_font.get_multiline_string_size(m[i], HORIZONTAL_ALIGNMENT_LEFT, wide[i + 1], 23).y / _text_font.get_height(23)))
			var high := maxf(46.0, lines * 25.0 + 9.0)
			if k % 2 == 0:
				_line(_help, Rect2(76, y, 1768, high), Color(0, 0, 0, 0.27))
			x = 82.0
			for i in 5:
				var l := _label(_help, m[[0, 1, 1, 2, 3][i]], 25 if i < 3 else 23, x, y + high / 2.0, wide[i], GOLD if i in [1, 2] else CREAM, HORIZONTAL_ALIGNMENT_LEFT)
				l.add_theme_constant_override("line_spacing", int(25.0 - _text_font.get_height(23)))
				if i in [1, 2]:
					_refreshers.append(func() -> void: l.text = _keys_of(m[1], 2 if i == 2 else _help_player))
				x += wide[i] + 22
			y += high
		y += 10.0
	_label(_help, "Avancer : vers l'adversaire. Reculer : à l'opposé. Sur la manette, le stick gauche déplace aussi.", 23, 30, 954, 1860, DIM)
	_toggle(_help, func() -> String: return "Touches : joueur %d" % (_help_player + 1), func() -> void: _help_player = 1 - _help_player, Rect2(630, 976, 370, 50), 29)
	_help_back = _button(_help, "Retour", open, Rect2(1060, 976, 250, 50), 29)


## "up + strike" as the player's own buttons. Words that are not actions stay as they are.
func _keys_of(combo: String, device: int) -> String:
	var parts := []
	for p in combo.split(" "):
		parts.append(options.label(device, p) if p in Options.ACTIONS else p)
	return " ".join(parts)


func _save() -> void:
	options.save()
	_refresh()
	changed.emit()


func _refresh() -> void:
	_hint.text = "Choisissez une commande, puis appuyez sur la nouvelle touche ou le nouveau bouton."
	for r in _refreshers:
		r.call()


func _build_sheet() -> void:
	_sheet = _window("options")
	var tops := [
		[func() -> String: return "Sang : " + ("oui" if options.blood else "non"), func() -> void: options.blood = not options.blood],
		[func() -> String: return "Musique : %d %%" % roundi(options.music * 100.0), func() -> void: options.music = fposmod(options.music + 0.2, 1.19)],
		[func() -> String: return "Effets : %d %%" % roundi(options.effects * 100.0), func() -> void: options.effects = fposmod(options.effects + 0.2, 1.19)],
		[func() -> String: return "Écran : " + ("plein" if options.full_screen else "fenêtre"), func() -> void: options.full_screen = not options.full_screen],
	]
	for i in 4:
		_toggle(_sheet, tops[i][0], tops[i][1], Rect2(236 + i * 368, 128, 344, 58))
	_rule(_sheet, 250, 1670, 212)
	for d in 3:
		_label(_sheet, ["Clavier joueur 1", "Clavier joueur 2", "Les deux manettes"][d], 30, 610 + d * 366, 244, 324, GOLD)
	for j in Options.ACTIONS.size():
		var a: String = Options.ACTIONS[j]
		var y := 270.0 + j * 62.0
		_label(_sheet, Options.LABELS[a], 31, 300, y + 25, 300, CREAM, HORIZONTAL_ALIGNMENT_LEFT)
		for d in 3:
			var b := _button(_sheet, "", _listen.bind(d, a), Rect2(610 + d * 366, y, 324, 50), 28)
			_refreshers.append(func() -> void:
				b.text = "..." if _listening == [d, a] else options.label(d, a))
			_binds.append(b)
	_hint = _label(_sheet, "", 26, 170, 790, 1580)
	_label(_sheet, "Les coups spéciaux combinent ces commandes (garde tournoyante : maintenir Parer). Tous sont dans « Tous les coups ».", 25, 170, 826, 1580, DIM)
	_rule(_sheet, 250, 1670, 862)
	_button(_sheet, "Rétablir les commandes", func() -> void:
		options.reset_controls()
		_save(), Rect2(400, 894, 420, 64), 30)
	_button(_sheet, "Tous les coups", _open_help, Rect2(870, 894, 340, 64), 30)
	_button(_sheet, "Retour", open, Rect2(1260, 894, 260, 64), 30)


func _toggle(parent: Control, text: Callable, act: Callable, at: Rect2, size := 30) -> void:
	var b := _button(parent, "", func() -> void:
		act.call()
		_save(), at, size)
	_refreshers.append(func() -> void: b.text = text.call())


func _listen(device: int, action: String) -> void:
	_listening = [device, action]
	_refresh()
	_hint.text = "Appuyez sur le nouveau bouton de la manette..." if device == 2 else "Appuyez sur la nouvelle touche... (Échap pour annuler)"


## Takes the key or button being chosen. True when the event was used.
func capture(e: InputEvent) -> bool:
	if _listening.is_empty():
		return false
	var code := -1
	if _listening[0] == 2:
		if e is InputEventJoypadButton and e.pressed and e.button_index not in [JOY_BUTTON_START, JOY_BUTTON_GUIDE]:
			code = e.button_index
	elif e is InputEventKey and e.pressed and not e.echo and e.keycode not in [KEY_ESCAPE, KEY_F11]:
		code = e.keycode
	if code >= 0:
		options.bind(_listening[0], _listening[1], code)
		_listening = []
		_save()
	return code >= 0 or e is InputEventKey or e is InputEventJoypadButton


func _button(parent: Control, text: String, act: Callable, at: Rect2, size: int) -> Button:
	var b := Button.new()
	b.text = text
	b.position = at.position
	b.size = at.size
	b.add_theme_font_size_override("font_size", size)
	b.theme_type_variation = "Fer%d" % (50 if at.size.y <= 50 else 64 if at.size.y <= 64 else 76)
	b.pressed.connect(act)
	# one chosen button at a time, with the mouse too
	b.mouse_entered.connect(func() -> void:
		if not b.disabled:
			b.grab_focus())
	parent.add_child(b)
	return b


## y is the middle of the line.
func _label(parent: Control, text: String, size: int, x: float, y: float, wide: float, color := CREAM,
		side := HORIZONTAL_ALIGNMENT_CENTER) -> Label:
	var l := Label.new()
	l.text = text
	l.horizontal_alignment = side
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	if side == HORIZONTAL_ALIGNMENT_LEFT:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.position = Vector2(x, y - 40)
	l.size = Vector2(wide, 80)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_color_override("font_outline_color", INK)
	l.add_theme_constant_override("outline_size", 5)
	parent.add_child(l)
	return l


func _line(parent: Control, at: Rect2, color: Color) -> void:
	var r := ColorRect.new()
	r.position = at.position
	r.size = at.size
	r.color = color
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(r)


## A thin line with a gold lozenge in the middle.
func _rule(parent: Control, from: float, to: float, y: float) -> void:
	_line(parent, Rect2(from, y - 1, to - from, 2), Color8(92, 60, 34))
	for g in [[14.0, 8.0, INK], [12.0, 6.0, Color8(190, 140, 66)]]:
		var p := Polygon2D.new()
		p.polygon = [Vector2(-g[0], 0), Vector2(0, -g[1]), Vector2(g[0], 0), Vector2(0, g[1])]
		p.position = Vector2((from + to) / 2.0, y)
		p.color = g[2]
		parent.add_child(p)


func _theme() -> Theme:
	var t := Theme.new()
	t.default_font = _text_font
	t.set_color("font_color", "Button", CREAM)
	for n in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
		t.set_color(n, "Button", Color8(255, 247, 226))
	t.set_color("font_disabled_color", "Button", Color8(150, 132, 112))
	t.set_color("font_outline_color", "Button", INK)
	t.set_constant("outline_size", "Button", 5)
	for high in [76, 64, 50]:
		var kind := "Fer%d" % high
		t.set_type_variation(kind, "Button")
		for look in [["normal", ""], ["hover", ""], ["pressed", "-choisi"], ["focus", "-choisi"], ["disabled", "-inactif"]]:
			var box := StyleBoxTexture.new()
			box.texture = load("res://ui/bouton-%d%s.png" % [high, look[1]])
			box.texture_margin_left = 70
			box.texture_margin_right = 70
			box.texture_margin_top = 36
			box.texture_margin_bottom = 40
			box.expand_margin_left = 46
			box.expand_margin_right = 46
			box.expand_margin_top = 16
			box.expand_margin_bottom = 20
			box.set_content_margin_all(4)
			t.set_stylebox(look[0], kind, box)
	return t
