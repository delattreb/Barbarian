## Duel rules without any drawing, so that they can be tested headless.
## Lengths are in scene pixels: 272 for a metre, 2240 for the width of the screen.
class_name Duel
extends RefCounted

## who is the fighter the event is about: the striker, the roller, the winner.
signal event(kind: String, at: Vector2, who: int)

const LEFT_EDGE := 240.0
const RIGHT_EDGE := 2000.0
const START := [800.0, 1440.0]
const GAP := 265.0
const AIR_SPEED := 330.0
const DAMAGE := {"a1": 12, "a2": 10, "a3": 16, "hi": 22, "lo": 14, "ki": 6, "es": 14, "hb": 5, "sc": 100}
## What the one who is struck plays: head, legs, or body for all others.
const HURT := {"hi": "hh", "hb": "hh", "lo": "hl"}
const HURTS := ["hit", "hh", "hl"]
## Beyond the reach of a normal blow, strike while advancing is a thrust.
const THRUST_FROM := 485.0
## Within this distance, a kick while advancing is a headbutt.
const HEADBUTT_FROM := 430.0
## A forward roll that starts closer than this ends behind the opponent.
const PASS_FROM := 690.0
const ROLL := 658.0
## Seconds the guard is held before it starts to whirl, then longest whirl, then rest before the next one.
const WHIRL_AFTER := 0.50
const WHIRL_MAX := 2.0
const WHIRL_REST := 1.5
const WHIRL_PUSH := 360.0
const FREE := ["idle", "ph", "crh"]
const CHAIN := {"a1": "a2", "a2": "a3"}
const RECOVER := {"a1": "a1r", "a2": "a2r", "a3": "a1r"}
const VICTORIES := ["v1", "v2", "v3"]
const ENTRANCE_STEPS := 7
## Nearly beaten, a giant goes down on one knee, once: only then can the spinning blow reach their neck.
const KNEEL_AT := 25
## Seconds before the knee touches the ground.
const KNEE_DOWN := 0.55


class Fighter:
	## The moves of this fighter, their timing and reach. A move that is not there cannot be played.
	var kit: Dictionary
	var x := 0.0
	var dir := 1
	var clip := "idle"
	var t := 0.0
	var struck := false
	## This blow touched the opponent.
	var landed := false
	## This kick broke a guard.
	var broke := false
	var hp := 100
	var push := 0.0
	## Height in pixels still to fall after being struck in the air.
	var lift := 0.0
	## Speed of the current clip: a headbutt stuns longer.
	var slow := 1.0
	## Length of the current roll, 1 for the full one, and whether it goes through the opponent.
	var stretch := 1.0
	var passing := false
	var held := 0.0
	var whirl := 0.0
	var rest := 0.0
	## The guard key was released since the last whirl.
	var fresh := true
	var steps := 0
	## Already went down on one knee in this fight.
	var knelt := false
	# held keys
	var left := false
	var right := false
	var down := false
	var block := false
	var up := false
	# buffered presses, in seconds left
	var strike := 0.0
	var strike_kind := "a1"
	var jump := 0.0
	var roll := 0.0

	func can(name: String) -> bool:
		return kit.clips.has(name)

	func play(name: String) -> void:
		clip = name
		t = 0.0
		struck = false
		landed = false
		broke = false
		slow = 1.0
		stretch = 1.0
		passing = false

	func press_strike() -> void:
		strike = 0.35
		strike_kind = "hi" if up else ("lo" if down else "a1")
		# up also starts a jump: a strike during the crouch before take-off turns it into a high blow
		if clip == "jp" and t < 0.10:
			strike_kind = "hi"
			jump = 0.0
			play("idle")

	func press_kick() -> void:
		strike = 0.35
		strike_kind = "ki"

	func press_roll() -> void:
		roll = 0.25

	func press_up() -> void:
		up = true
		jump = 0.15

	func airborne() -> bool:
		return clip == "jp" and t > 0.13 and t < 0.50

	func rolling() -> bool:
		return clip in ["ro", "rb"]

	func untouchable() -> bool:
		return rolling() and t > 0.08 and t < 0.50

	func low() -> bool:
		return clip in ["crh", "lo"] or (clip == "cr" and t > 0.06) or (clip == "cro" and t < 0.05)

	func guarding() -> bool:
		return clip in ["ph", "pb", "wi"] or (clip == "pi" and t > 0.03)

	func whirling() -> bool:
		return clip == "wh" or (clip == "wi" and t > 0.10)

	func kneeling() -> bool:
		return clip in ["gd", "gw"]

	func fallen() -> bool:
		return clip in ["die", "dec"]


var data: Dictionary
## One per fighter: the common moves, or their own for the final boss.
var kits: Array
## The least distance between the two.
var gap := GAP
var fighters: Array[Fighter] = []
var stop := 0.0
var winner := -1
## Fighters are still walking in.
var entering := false
## The victory being played, never the same twice in a row, and the seconds left to hold it.
var victory := ""
var cheer := 0.0


func _init(anim: Dictionary, entrance := false, own := []) -> void:
	data = anim
	equip(own)
	restart(entrance)


## own: one set of moves per fighter, {} for the common ones.
func equip(own: Array) -> void:
	kits = [data, data]
	for i in own.size():
		if own[i]:
			kits[i] = own[i]
	gap = maxf(kits[0].get("gap", GAP), kits[1].get("gap", GAP))


func restart(entrance := false) -> void:
	fighters.clear()
	for i in 2:
		var f := Fighter.new()
		f.kit = kits[i]
		f.dir = 1 if i == 0 else -1
		f.x = START[i]
		f.t = 0.7 * i
		if entrance:
			f.steps = int(f.kit.get("entrance", ENTRANCE_STEPS))
			f.play("fwd")
			f.x -= f.dir * f.steps * _travel(f.kit.clips.fwd.dx, 0.0, float(f.kit.clips.fwd.n))
		fighters.append(f)
	entering = entrance
	stop = 0.0
	winner = -1
	cheer = 0.0


func skip_entrance() -> void:
	if entering:
		restart()


func frame(f: Fighter) -> int:
	var c: Dictionary = f.kit.clips[f.clip]
	return mini(int(c.n) - 1, int(f.t * float(c.fps) + 1e-6))


func step(dt: float) -> void:
	for f in fighters:
		f.strike = maxf(0.0, f.strike - dt)
		f.jump = maxf(0.0, f.jump - dt)
		f.roll = maxf(0.0, f.roll - dt)
		f.rest = maxf(0.0, f.rest - dt)
		f.held = f.held + dt if f.block else 0.0
		if not f.block:
			f.fresh = true
	if stop > 0.0:
		stop -= dt
		return
	cheer = maxf(0.0, cheer - dt)
	for i in 2:
		_advance(i, dt)
	if entering:
		entering = fighters.any(func(f: Fighter) -> bool: return f.steps > 0)
	else:
		_separate(dt)


func _advance(i: int, dt: float) -> void:
	var f := fighters[i]
	if f.clip in FREE or (f.clip == "pb" and f.t > 0.12 and f.strike > 0.0):
		_decide(i)
	var c: Dictionary = f.kit.clips[f.clip]
	var fps := float(c.fps)
	var a := f.t * fps
	f.t += dt * _rate(f)
	var b := f.t * fps
	f.x += f.dir * _travel(c.dx, a, b) * f.stretch
	if f.airborne():
		f.x += AIR_SPEED * dt * (int(f.right) - int(f.left))
	f.lift = maxf(0.0, f.lift - 700.0 * dt)
	if f.push > 0.0:
		var k := f.push * minf(1.0, dt * 14.0)
		f.x -= f.dir * k
		f.push -= k
	if f.whirling():
		f.whirl += dt
		_whirl(i)
	if c.hit != null and not f.struck and b >= float(c.hit):
		f.struck = true
		_resolve(i, c)
	if b >= float(c.n):
		_next(i)


## A pending action shortens the end of a step or of a stance change.
func _rate(f: Fighter) -> float:
	var hurry := f.strike > 0.0 or f.jump > 0.0 or f.roll > 0.0 or f.block or f.down
	if f.clip in ["fwd", "back"] and hurry and f.steps == 0:
		return 2.2
	if f.clip == "fwd" and f.steps > 0:
		return 1.25
	if f.clip in ["po", "cro", "cr", "a1r", "a2r"] and (f.strike > 0.0 or f.roll > 0.0):
		return 2.2
	# otherwise a held guard is back before the follow-up lands
	if (f.broke or (f.clip == "hb" and f.landed)) and f.strike > 0.0:
		return 2.2
	# exposed: a headbutt that missed, the end of a whirl
	if f.clip == "hb" and f.struck and not f.landed:
		return 0.6
	if f.clip == "wo":
		return 0.5
	# the turn in progress ends sooner once the guard key is released
	if f.clip == "wh" and not _keeps_whirling(f):
		return 1.6
	return f.slow


func _keeps_whirling(f: Fighter) -> bool:
	return f.block and f.whirl < WHIRL_MAX and winner < 0 and f.strike <= 0.0 and f.roll <= 0.0


func _travel(dx: Array, a: float, b: float) -> float:
	var s := 0.0
	var i := int(a)
	while i < b and i < dx.size():
		s += float(dx[i]) * (minf(b, i + 1) - maxf(a, i))
		i += 1
	return s


func _next(i: int) -> void:
	var f := fighters[i]
	if f.steps > 0:
		f.steps -= 1
		f.play("fwd" if f.steps > 0 else "idle")
		return
	match f.clip:
		"die", "dec":
			f.t = float(f.kit.clips[f.clip].n) / float(f.kit.clips[f.clip].fps)
		"pi", "pb", "ph":
			f.play("ph")
			_decide(i)
		"wi", "wh":
			if _keeps_whirling(f):
				f.play("wh")
			else:
				f.play("wo")
				f.rest = WHIRL_REST
		"cr", "lo", "crh":
			f.play("crh")
			_decide(i)
		"a1", "a2", "a3":
			if CHAIN.has(f.clip) and f.can(CHAIN[f.clip]) and f.strike > 0.0 and f.strike_kind == "a1" and _ahead(f) > 0.0:
				f.strike = 0.0
				_strike(i, CHAIN[f.clip])
			else:
				f.play(RECOVER[f.clip])
		"gd":
			f.play("gw")
			# out of breath: long enough to end one's combo and still try the spinning blow
			f.slow = 0.6
		"gw":
			f.play("gu")
		"kn", "kl":
			f.play("kl")
		"kd":
			f.t = float(f.kit.clips.kd.n) / float(f.kit.clips.kd.fps)
		"li", "la":
			f.play("la")
		"v1", "v2", "v3":
			f.play(f.clip + "h")
		"v1h", "v2h", "v3h":
			f.play(f.clip if cheer > 0.0 else f.clip.left(2) + "o")
		_:
			f.play("idle")
			_decide(i)


func _strike(i: int, clip: String) -> void:
	fighters[i].play(clip)
	event.emit("kick" if clip in ["ki", "hb"] else "swing", Vector2(fighters[i].x, -350.0), i)


## How far the opponent stands in front of this fighter, negative behind.
func _ahead(f: Fighter) -> float:
	var op := fighters[1] if fighters[0] == f else fighters[0]
	return (op.x - f.x) * f.dir


func _decide(i: int) -> void:
	var f := fighters[i]
	var op := fighters[1 - i]
	if entering:
		return
	if winner >= 0:
		if f.clip == "crh":
			f.play("cro")
		elif f.clip in ["ph", "pb"]:
			f.play("po")
		elif winner == i and victory == "" and f.can("v1"):
			victory = VICTORIES.pick_random() if _last == "" else VICTORIES.filter(
				func(v: String) -> bool: return v != _last).pick_random()
			_last = victory
			cheer = 3.0
			f.play(victory)
			event.emit("victory", Vector2(f.x, -400.0), i)
		return
	if _ahead(f) < 0.0 and not op.passing:
		f.dir = -f.dir
	var toward := f.right if f.dir > 0 else f.left
	var away := f.left if f.dir > 0 else f.right
	if f.clip == "crh":
		if f.strike > 0.0 and f.strike_kind == "lo":
			f.strike = 0.0
			_strike(i, "lo")
		elif not f.down or f.strike > 0.0 or f.roll > 0.0:
			f.play("cro")
	elif f.clip in ["ph", "pb"]:
		if not f.block or f.strike > 0.0 or f.jump > 0.0 or f.roll > 0.0:
			f.play("po")
		elif f.clip == "ph" and f.can("wi") and f.held > WHIRL_AFTER and f.fresh and f.rest <= 0.0:
			f.fresh = false
			f.whirl = 0.0
			f.play("wi")
			event.emit("whirl", Vector2(f.x, -350.0), i)
	elif f.roll > 0.0:
		f.roll = 0.0
		if f.can("ro"):
			_roll(i, away or (not toward and distance() < gap + 80.0))
	elif f.strike > 0.0:
		if f.strike_kind == "lo":
			f.play("cr")
		else:
			f.strike = 0.0
			if f.strike_kind == "a1" and away and f.can("sc"):
				_strike(i, "sc")
			elif f.strike_kind == "a1" and toward and distance() > THRUST_FROM:
				_strike(i, "es")
			elif f.strike_kind == "ki" and toward and distance() < HEADBUTT_FROM:
				_strike(i, "hb")
			else:
				_strike(i, f.strike_kind)
	elif f.block:
		f.play("pi")
	elif f.jump > 0.0:
		f.jump = 0.0
		if f.can("jp"):
			f.play("jp")
	elif f.down:
		f.play("cr")
	elif toward and distance() > gap + 60.0:
		f.play("fwd")
	elif away and (f.x > LEFT_EDGE + 5.0 if f.dir > 0 else f.x < RIGHT_EDGE - 5.0):
		f.play("back")


var _last := ""


## Rolls the full length, or just enough to stop in front of the opponent or to end behind them.
func _roll(i: int, back: bool) -> void:
	var f := fighters[i]
	var d := distance()
	f.play("rb" if back else "ro")
	if not back:
		f.passing = d < PASS_FROM
		var long := clampf(d + gap + 10.0, 526.0, 900.0) if f.passing else minf(ROLL, d - gap)
		f.stretch = long / ROLL
	event.emit("roll", Vector2(f.x, -100.0), i)


func distance() -> float:
	return absf(fighters[1].x - fighters[0].x)


## Keeps the opponent off the whirling blade.
func _whirl(i: int) -> void:
	var me := fighters[i]
	var op := fighters[1 - i]
	if winner >= 0 or distance() > WHIRL_PUSH or op.push > 5.0 or op.airborne() or op.rolling() or op.clip in ["ki", "lo", "hb"]:
		return
	var room := op.x - LEFT_EDGE if op.dir > 0 else RIGHT_EDGE - op.x
	op.push = 95.0
	me.push = maxf(me.push, op.push - room)
	event.emit("ward", Vector2(me.x + signf(op.x - me.x) * 190.0, -340.0), i)


func _resolve(i: int, c: Dictionary) -> void:
	var me := fighters[i]
	var op := fighters[1 - i]
	var ahead := _ahead(me)
	var reach := float(c.pt[0]) + (120.0 if me.clip == "ki" else 110.0)
	if winner >= 0 or ahead < 0.0 or ahead > reach:
		return
	if op.untouchable() or (me.clip in ["hi", "hb", "sc"] and op.low()) or (me.clip in ["lo", "ki"] and op.airborne()):
		return
	var at := Vector2(me.x + me.dir * minf(float(c.pt[0]), ahead - 30.0), float(c.pt[1]))
	# a guard only covers the side it faces, a whirl covers both
	var guarded := op.guarding() and _ahead(op) > 0.0
	if op.whirling() and not me.clip in ["lo", "ki", "hb"]:
		me.play("cl")
		me.strike = 0.0
		me.push = 75.0
		stop = 0.06
		event.emit("ward", at, 1 - i)
		return
	if guarded and not me.clip in ["lo", "ki", "hb"]:
		me.play("cl")
		me.strike = 0.0
		me.push = 30.0
		op.play("pb")
		op.push = 22.0
		stop = 0.07
		event.emit("block", at, i)
		return
	me.landed = true
	if op.kneeling():
		_strike_kneeling(me, op, at, i)
		return
	op.hp = maxi(0, op.hp - _harm(me, op))
	var kneels := op.can("gd") and not op.knelt and op.hp <= KNEEL_AT
	if kneels:
		op.hp = maxi(op.hp, 10)
	op.strike = 0.0
	op.roll = 0.0
	if op.airborne():
		var p := (op.t - 0.10) / 0.40
		op.lift = 500.0 * p * (1.0 - p)
	# pushes go backward: one who is struck turns to the blow
	op.dir = -me.dir
	op.push = 26.0
	if me.clip == "ki":
		me.broke = guarded or op.whirling()
		op.push = 60.0 if me.broke else 110.0  # a broken guard stays within reach of a follow-up
		# with its back to the edge, it is the kicker who moves back: no endless kicking
		var room := op.x - LEFT_EDGE if op.dir > 0 else RIGHT_EDGE - op.x
		me.push = maxf(0.0, op.push - room)
	stop = 0.085
	if op.hp == 0:
		winner = i
		victory = ""
		stop = 0.22
		op.push = 70.0
		# only the spinning blow takes the head off
		var off := me.clip == "sc" and not op.can("gd")
		# the final boss has another end in store for the hero
		op.play("dec" if off else "kn" if me.can("ex") and op.can("kn") else "die")
		event.emit("behead" if off else "kill", at, i)
	elif kneels:
		op.knelt = true
		op.push = 26.0
		me.push = 0.0
		op.play("gd")
		event.emit("kneel", at, i)
	else:
		op.play(HURT.get(me.clip, "hit"))
		if me.clip == "hb":
			op.slow = 0.55
		event.emit("butt" if me.clip == "hb" else ("boot" if me.clip == "ki" else "hit"), at, i)


## The spinning blow ends it. All the others wound, without getting the giant up or killing them.
func _strike_kneeling(me: Fighter, op: Fighter, at: Vector2, i: int) -> void:
	stop = 0.085
	if me.clip == "sc" and (op.clip == "gw" or op.t > KNEE_DOWN):
		op.hp = 0
		winner = i
		victory = ""
		stop = 0.22
		op.play("dec")
		event.emit("behead", at, i)
		return
	op.hp = maxi(1, op.hp - _harm(me, op))
	event.emit("hit", at, i)


## The spinning blow cannot reach the neck of a standing giant: it only wounds.
func _harm(me: Fighter, op: Fighter) -> int:
	if me.clip == "sc" and op.can("gd"):
		return 30
	return roundi(float(DAMAGE[me.clip]) * float(me.kit.get("force", 1.0)) * float(op.kit.get("frail", 1.0)))


## Keeps fighters on screen and apart, whichever side they stand on.
func _separate(dt: float) -> void:
	for i in 2:
		var f := fighters[i]
		# one who is rolled past leaves the last pixels to the roller, who then stands behind
		var room := 2.0 if fighters[1 - i].passing else 0.0
		if winner >= 0 and f.can("ex"):
			room = -130.0
		f.x = clampf(f.x, LEFT_EDGE + room, RIGHT_EDGE - room)
	if fighters[0].passing or fighters[1].passing or winner >= 0:
		return
	var a := fighters[0] if fighters[0].x <= fighters[1].x else fighters[1]
	var b := fighters[1] if a == fighters[0] else fighters[0]
	var over := minf(gap - (b.x - a.x), 1600.0 * dt)
	if over <= 0.0:
		return
	# a rolling fighter does not shove the other one
	var share := 0.5
	if a.rolling() != b.rolling():
		share = 1.0 if a.rolling() else 0.0
	a.x -= over * share
	b.x += over * (1.0 - share)
	if a.x < LEFT_EDGE:
		b.x += LEFT_EDGE - a.x
		a.x = LEFT_EDGE
	if b.x > RIGHT_EDGE:
		a.x -= b.x - RIGHT_EDGE
		b.x = RIGHT_EDGE
