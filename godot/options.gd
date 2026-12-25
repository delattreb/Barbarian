## Settings kept between two games.
class_name Options
extends RefCounted

const PATH := "user://options.cfg"
const ACTIONS := ["left", "right", "up", "down", "strike", "block", "kick", "roll"]
const LABELS := {"left": "Gauche", "right": "Droite", "up": "Sauter", "down": "Se baisser", "strike": "Frapper",
	"block": "Parer", "kick": "Coup de pied", "roll": "Roulade"}
## Keys are read by their label, so Q and Z are the AZERTY ones.
const KEYS := [
	{"left": KEY_Q, "right": KEY_D, "up": KEY_Z, "down": KEY_S, "strike": KEY_SPACE, "block": KEY_J, "kick": KEY_K, "roll": KEY_L},
	{"left": KEY_LEFT, "right": KEY_RIGHT, "up": KEY_UP, "down": KEY_DOWN, "strike": KEY_ENTER, "block": KEY_CTRL,
		"kick": KEY_M, "roll": KEY_BACKSPACE},
]
const PAD := {"left": JOY_BUTTON_DPAD_LEFT, "right": JOY_BUTTON_DPAD_RIGHT, "up": JOY_BUTTON_DPAD_UP, "down": JOY_BUTTON_DPAD_DOWN,
	"strike": JOY_BUTTON_X, "block": JOY_BUTTON_RIGHT_SHOULDER, "kick": JOY_BUTTON_B, "roll": JOY_BUTTON_A}
const PAD_NAMES := {JOY_BUTTON_A: "A", JOY_BUTTON_B: "B", JOY_BUTTON_X: "X", JOY_BUTTON_Y: "Y", JOY_BUTTON_LEFT_SHOULDER: "LB",
	JOY_BUTTON_RIGHT_SHOULDER: "RB", JOY_BUTTON_LEFT_STICK: "Stick gauche", JOY_BUTTON_RIGHT_STICK: "Stick droit",
	JOY_BUTTON_DPAD_LEFT: "Croix gauche", JOY_BUTTON_DPAD_RIGHT: "Croix droite", JOY_BUTTON_DPAD_UP: "Croix haut",
	JOY_BUTTON_DPAD_DOWN: "Croix bas", JOY_BUTTON_BACK: "Affichage"}

var keys: Array[Dictionary] = []
var pad := {}
var blood := true
var full_screen := true
var music := 0.8
var effects := 1.0
var foe := "bandit"
## Fighters chosen by the two players.
var duo := ["hero", "bandit"]
## Computer level in a free fight.
var level := 0
## Level of the next tournament to begin.
var climb := 0


func _init() -> void:
	reset_controls()
	var f := ConfigFile.new()
	if f.load(PATH) != OK:
		return
	for a in ACTIONS:
		for i in 2:
			keys[i][a] = int(f.get_value("joueur%d" % (i + 1), a, keys[i][a]))
		pad[a] = int(f.get_value("manette", a, pad[a]))
	blood = bool(f.get_value("jeu", "sang", blood))
	full_screen = bool(f.get_value("jeu", "plein_ecran", full_screen))
	music = clampf(float(f.get_value("jeu", "musique", music)), 0.0, 1.0)
	effects = clampf(float(f.get_value("jeu", "effets", effects)), 0.0, 1.0)
	foe = str(f.get_value("jeu", "adversaire", foe))
	for i in 2:
		duo[i] = str(f.get_value("joueur%d" % (i + 1), "combattant", duo[i]))
	level = clampi(int(f.get_value("jeu", "niveau", level)), 0, Robot.LEVELS.size() - 1)
	climb = clampi(int(f.get_value("jeu", "niveau_tournoi", climb)), 0, Robot.LEVELS.size() - 1)


func reset_controls() -> void:
	keys.assign([KEYS[0].duplicate(), KEYS[1].duplicate()])
	pad = PAD.duplicate()


func save() -> void:
	var f := ConfigFile.new()
	for a in ACTIONS:
		for i in 2:
			f.set_value("joueur%d" % (i + 1), a, keys[i][a])
		f.set_value("manette", a, pad[a])
	for i in 2:
		f.set_value("joueur%d" % (i + 1), "combattant", duo[i])
	f.set_value("jeu", "sang", blood)
	f.set_value("jeu", "plein_ecran", full_screen)
	f.set_value("jeu", "musique", music)
	f.set_value("jeu", "effets", effects)
	f.set_value("jeu", "adversaire", foe)
	f.set_value("jeu", "niveau", level)
	f.set_value("jeu", "niveau_tournoi", climb)
	f.save(PATH)


## device: 0 and 1 for the keys of each player, 2 for the gamepads, which share their buttons.
func bind(device: int, action: String, code: int) -> void:
	var map: Dictionary = pad if device == 2 else keys[device]
	# the action that had this button takes the old one, so that none is left without
	for d in [2] if device == 2 else [0, 1]:
		var other: Dictionary = pad if d == 2 else keys[d]
		for a in ACTIONS:
			if other[a] == code:
				other[a] = map[action]
	map[action] = code


func label(device: int, action: String) -> String:
	if device == 2:
		return PAD_NAMES.get(pad[action], "Bouton %d" % pad[action])
	return {KEY_SPACE: "Espace", KEY_ENTER: "Entrée", KEY_BACKSPACE: "Retour arrière", KEY_CTRL: "Ctrl", KEY_SHIFT: "Maj",
		KEY_LEFT: "Flèche gauche", KEY_RIGHT: "Flèche droite", KEY_UP: "Flèche haut", KEY_DOWN: "Flèche bas"}.get(
		keys[device][action], OS.get_keycode_string(keys[device][action]))
