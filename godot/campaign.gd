## The opponents in rising order, and the three saved games.
class_name Campaign
extends RefCounted

const PATH := "user://parties.cfg"
const SLOTS := 3
const FOES := [
	{"id": "bandit", "name": "Le Bandit", "place": "foret"},
	{"id": "pirate", "name": "Le Pirate", "place": "foret"},
	{"id": "barbare", "name": "Le Barbare", "place": "neige"},
	{"id": "berserker", "name": "Le Berserker", "place": "neige"},
	{"id": "pretre", "name": "Le Prêtre Guerrier", "place": "temple"},
	{"id": "sicaire", "name": "Le Sicaire", "place": "temple"},
	{"id": "gladiateur", "name": "Le Gladiateur", "place": "arene"},
	{"id": "legionnaire", "name": "Le Légionnaire", "place": "arene"},
	{"id": "mercenaire", "name": "Le Mercenaire", "place": "trone"},
	{"id": "noble", "name": "Le Noble Déchu", "place": "trone"},
	{"id": "colosse", "name": "Le Colosse", "place": "trone"},
]

## Those whose pictures are in the game.
var foes: Array[Dictionary] = []
## One per saved game: {} when empty, else {"level": int, "won": Array of ids}.
var slots: Array[Dictionary] = []
var _path: String


func _init(path := PATH) -> void:
	_path = path
	foes.assign(FOES.filter(func(f: Dictionary) -> bool: return FileAccess.file_exists("res://sprites/%s.json" % f.id)))
	var file := ConfigFile.new()
	file.load(path)
	for i in SLOTS:
		var level: Variant = file.get_value("partie%d" % (i + 1), "niveau", "")
		var won: Variant = file.get_value("partie%d" % (i + 1), "vaincus", [])
		slots.append({"level": clampi(level, 0, Robot.LEVELS.size() - 1), "won": won} if level is int and won is Array else {})


func save() -> void:
	var file := ConfigFile.new()
	for i in SLOTS:
		if slots[i]:
			file.set_value("partie%d" % (i + 1), "niveau", slots[i].level)
			file.set_value("partie%d" % (i + 1), "vaincus", slots[i].won)
	# written apart, then renamed: a crash never leaves half a file
	if file.save(_path + ".tmp") == OK:
		DirAccess.rename_absolute(ProjectSettings.globalize_path(_path + ".tmp"), ProjectSettings.globalize_path(_path))


func begin(slot: int, level: int) -> void:
	slots[slot] = {"level": level, "won": []}
	save()


func erase(slot: int) -> void:
	slots[slot] = {}
	save()


func win(slot: int, foe: String) -> void:
	if not foe in slots[slot].won:
		slots[slot].won.append(foe)
		save()


## The first opponent not beaten yet, "" when all are.
func next(slot: int) -> String:
	for f in foes:
		if not f.id in slots[slot].won:
			return f.id
	return ""


func foe(id: String) -> Dictionary:
	for f in FOES:
		if f.id == id:
			return f
	return FOES[0]


## Those whose pictures are in the game, the hero first.
func everyone() -> Array:
	return ["hero"] + foes.map(func(f: Dictionary) -> String: return f.id)


## Those a player can be: the final boss cannot jump, roll or whirl, and only the computer plays them.
func fighters() -> Array:
	return everyone().filter(func(n: String) -> bool: return n != "colosse")


func title(id: String) -> String:
	return "Le Héros" if id == "hero" else str(foe(id).name)


func rank(id: String) -> int:
	return foes.find(foe(id))


## The whole climb is worth one level; the chosen level moves it by half a level.
func strength(slot: int, id: String) -> float:
	return slots[slot].level * 0.5 + float(FOES.find(foe(id))) / (FOES.size() - 1)
