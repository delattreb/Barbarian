## Computer opponent. Reads the duel, holds and presses the same keys as a player.
class_name Robot
extends RefCounted

## react: seconds before it notices a move. defend, punish: chance to answer a blow, an opening.
## chop: how often an attack is the spinning blow, which is slow and can be seen coming.
## pace: pause between two decisions, in seconds. bold: chance to attack when in reach.
const LEVELS := [
	{"name": "facile", "react": 0.24, "defend": 0.35, "punish": 0.25, "pace": [0.22, 0.45], "bold": 0.30, "chop": 0.02},
	{"name": "moyen", "react": 0.17, "defend": 0.60, "punish": 0.60, "pace": [0.12, 0.28], "bold": 0.42, "chop": 0.04},
	{"name": "difficile", "react": 0.11, "defend": 0.85, "punish": 0.95, "pace": [0.06, 0.16], "bold": 0.55, "chop": 0.06},
]
const RECOVERING := ["cl", "a1r", "a2r", "wo"]
## Added to the length of a blow, the distance from which it is worth trying.
const MARGIN := 95.0

var rng := RandomNumberGenerator.new()
## From 0, the easy level, to 2, the hard one. Tournament opponents stand in between.
var level := 1.0:
	set(v):
		level = clampf(v, 0.0, LEVELS.size() - 1.0)
		_me = _profile()
var _me := _profile()
var wait := 0.0
var blows := 0
## How often the opponent was found guarding, from 0 to 1: a wall gets kicks and low blows.
var walls := 0.3
var _clip := ""
var _seen := 0.0
var _answered := false
var _punished := false


func _profile() -> Dictionary:
	var a: Dictionary = LEVELS[int(level)]
	var b: Dictionary = LEVELS[ceili(level)]
	var k := level - int(level)
	var me := {"pace": [lerpf(a.pace[0], b.pace[0], k), lerpf(a.pace[1], b.pace[1], k)]}
	for n in ["react", "defend", "punish", "bold", "chop"]:
		me[n] = lerpf(a[n], b[n], k)
	return me


func play(duel: Duel, i: int, dt: float) -> void:
	var f := duel.fighters[i]
	var op := duel.fighters[1 - i]
	var me := _me
	var d := duel.distance()
	wait -= dt
	_seen += dt
	if op.clip != _clip:
		_clip = op.clip
		_seen = 0.0
		_answered = false
		_punished = false
	var striking: bool = op.clip in Duel.DAMAGE
	# a giant on one knee: now or never
	if op.kneeling() and not _punished and _seen >= float(me.react) and d < _reach(f, "sc") and f.clip in Duel.FREE:
		_punished = true
		if rng.randf() < float(me.punish):
			_release(f)
			_walk(f, -f.dir)
			f.press_strike()
			blows = 0
			wait = 0.6
			return
	if _seen >= float(me.react):
		if striking and not op.struck and not _answered and d < 620.0:
			_answered = true
			# the spinning blow kills but takes half a second: even the easy level often sees it
			if rng.randf() < float(me.defend) + (0.3 if op.clip == "sc" else 0.0):
				_defend(f, op)
				return
		var open: bool = op.clip in RECOVERING or (striking and op.struck)
		if open and not _punished and d < _reach(f, "a1") and not f.clip in Duel.HURTS:
			_punished = true
			if rng.randf() < float(me.punish):
				_release(f)
				f.press_strike()
				blows = rng.randi_range(0, 2)
				wait = 0.30
				return
	if wait > 0.0:
		return
	_release(f)
	wait = rng.randf_range(me.pace[0], me.pace[1])
	if op.whirling():
		_answer_whirl(f, op, d, me)
	elif blows > 0:
		blows -= 1
		f.press_strike()
		wait = 0.30
	elif d > 600.0:
		if rng.randf() < 0.10:
			_walk(f, f.dir)
			f.press_roll()
			wait = 0.6
		else:
			_walk(f, f.dir)
	elif rng.randf() < float(me.bold):
		_attack(f, op, d)
	elif d > _reach(f, "a1"):
		_walk(f, f.dir if rng.randf() < 0.65 else -f.dir)
	elif rng.randf() < 0.35:
		_walk(f, -f.dir if rng.randf() < 0.8 else f.dir)
		if rng.randf() < 0.25:
			f.press_roll()


func _defend(f: Duel.Fighter, op: Duel.Fighter) -> void:
	_release(f)
	blows = 0
	wait = 0.40
	match op.clip:
		"lo", "ki", "hb":
			if op.clip != "hb" and rng.randf() < 0.5:
				f.press_up()
			else:
				_walk(f, -f.dir)
				f.press_roll()
		"hi", "sc":
			f.down = true
		_:
			f.block = true
			# held longer, the guard whirls
			if rng.randf() < 0.15:
				wait = rng.randf_range(1.0, 1.9)


## A whirl is broken from below, or waited out. The easy level often strikes into it.
func _answer_whirl(f: Duel.Fighter, _op: Duel.Fighter, d: float, me: Dictionary) -> void:
	blows = 0
	if rng.randf() > float(me.defend):
		f.press_strike()
		wait = 0.40
	elif d > _reach(f, "a1"):
		wait = 0.15
	elif rng.randf() < 0.5:
		f.down = true
		f.press_strike()
		wait = 0.50
	else:
		_walk(f, -f.dir)


func _attack(f: Duel.Fighter, op: Duel.Fighter, d: float) -> void:
	walls = lerpf(walls, 1.0 if op.guarding() else 0.0, 0.15)
	if d > _reach(f, "a1"):
		_walk(f, f.dir)
		if d > Duel.THRUST_FROM and rng.randf() < 0.45:
			f.press_strike()
			wait = 0.35
		return
	if rng.randf() < float(_me.chop):
		_walk(f, -f.dir)
		f.press_strike()
		wait = 0.45
		return
	var breaks := 0.75 if op.guarding() else 0.15 + 0.5 * walls
	var pick := rng.randf()
	if d < _reach(f, "hb") and rng.randf() < 0.25:
		_walk(f, f.dir)
		f.press_kick()
		blows = 1
		wait = 0.35
	elif pick < breaks:
		if d < _reach(f, "ki") and rng.randf() < 0.6:
			f.press_kick()
			blows = 1
			wait = 0.30
		else:
			f.down = true
			f.press_strike()
			wait = 0.50
	elif pick < breaks + 0.15:
		f.up = true
		f.press_strike()
		wait = 0.30
	else:
		f.press_strike()
		blows = rng.randi_range(0, 2)
		wait = 0.30


func _reach(f: Duel.Fighter, clip: String) -> float:
	return float(f.kit.clips[clip].pt[0]) + MARGIN if f.can(clip) else 0.0


func _walk(f: Duel.Fighter, side: int) -> void:
	f.right = side > 0
	f.left = side < 0


func _release(f: Duel.Fighter) -> void:
	f.left = false
	f.right = false
	f.up = false
	f.down = false
	f.block = false
