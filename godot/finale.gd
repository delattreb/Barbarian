## The special defeat, against the final boss only: the hero falls to their knees, the boss beheads them and kicks
## the head, the troll stops it like a goalkeeper, and both laugh. Approved scene: do not retime without asking.
class_name Finale
extends RefCounted

signal cut(at: Vector2)
signal booted(at: Vector2)
signal caught(at: Vector2)
signal laughed
signal over

const FALL := 1700.0
## From the hero's place: where the boss stands, the neck, the head once on the ground, and the troll's goal.
const STAND := 420.0
const NECK := Vector2(-20.0, -188.0)
const TOP := 31.0
const SPOT := Vector2(157.0, -50.0)
const GOAL := -644.0
const THROW := Vector2(210.0, -462.0)
const RADIUS := 50.0
## Seconds into the blow, the kick and the save when things meet, and how long the head flies.
const CUT_AT := 0.935
const KICK_AT := 0.36
const SAVE_AT := 0.17
const FLY := 0.40
## From the hero's fall to the first swing at the soonest, and from there to the kick.
const PATIENCE := 1.567
const BEFORE_KICK := 2.06
const LAUGHS := 3.4
const TROLL_RATE := 1.35

var head := Vector2.ZERO
## In 24ths of a turn.
var turned := 0.0
## "" until the cut, then falling, flying, held.
var stage := ""
var troll_x := 0.0
var troll_clip := "tw"
var troll_t := 0.0
var _troll: Dictionary
var _clock := 0.0
## Seconds since the cut, then since the kick.
var _since := 0.0
var _goal := 0.0
var _side := 1
var _way := 0
var _flight := Vector2.ZERO
var _from := 0.0
var _swung := false
var _laughing := false
var _ended := false


func _init(clips: Dictionary, victim: Duel.Fighter) -> void:
	_troll = clips
	_side = victim.dir
	# close to the edge, the troll stands nearer, in front of the pillar
	_goal = clampf(victim.x + _side * GOAL, 170.0, Place.WIDE - 170.0)
	troll_x = -150.0 if _side > 0 else Place.WIDE + 150.0


func troll_frame() -> int:
	var c: Dictionary = _troll[troll_clip]
	var i := int(troll_t * float(c.fps))
	return mini(i, int(c.n) - 1) if troll_clip == "gs" else i % int(c.n)


func step(dt: float, victim: Duel.Fighter, boss: Duel.Fighter) -> void:
	_clock += dt
	_move_boss(victim, boss)
	_move_troll(dt)
	if stage != "":
		_since += dt
		_move_head(dt, victim)


func _move_boss(victim: Duel.Fighter, boss: Duel.Fighter) -> void:
	if boss.clip == "ex":
		if stage == "" and boss.t >= CUT_AT:
			stage = "falling"
			_since = 0.0
			victim.play("kd")
			head = _place(victim, NECK - Vector2(0.0, TOP))
			cut.emit(_place(victim, NECK))
	elif boss.clip == "kk":
		if stage == "falling" and boss.t >= KICK_AT:
			stage = "flying"
			_since = 0.0
			_from = turned
			head = _place(victim, SPOT)
			var to := _hand(10, Vector2(20.0, 6.0))
			_flight = (to - head) / FLY - Vector2(0.0, FALL * FLY / 2.0)
			booted.emit(head)
	elif boss.clip == "idle":
		if stage == "flying" or stage == "held":
			boss.play("li")
		elif stage == "falling":
			boss.play("kk")
		elif victim.clip == "kl" and not _swung:
			_approach(victim, boss)


## Whole steps, a little shorter or longer, to the right distance, then the blow.
func _approach(victim: Duel.Fighter, boss: Duel.Fighter) -> void:
	var gap := victim.x + _side * STAND - boss.x
	if absf(gap) < 2.0:
		if _clock >= PATIENCE:
			_swung = true
			boss.play("ex")
		return
	var forward := gap * boss.dir > 0.0
	var clip := "fwd" if forward else "back"
	var one := absf(boss.kit.clips[clip].dx.reduce(func(a: float, b: float) -> float: return a + b, 0.0))
	boss.play(clip)
	boss.stretch = absf(gap) / maxf(1.0, roundf(absf(gap) / one)) / one


func _move_troll(dt: float) -> void:
	var c: Dictionary = _troll[troll_clip]
	troll_t += dt * (TROLL_RATE if troll_clip == "tw" else 1.0)
	match troll_clip:
		"tw":
			var speed := float(c.dx.reduce(func(a: float, b: float) -> float: return a + b, 0.0)) / float(c.n) * float(c.fps) * TROLL_RATE
			var left := absf(_goal - troll_x)
			# not before it is needed, so that all eyes stay on the blow
			if _clock < PATIENCE + BEFORE_KICK - 0.25 - absf(_goal - (-150.0 if _side > 0 else Place.WIDE + 150.0)) / speed:
				troll_t = 0.0
				return
			troll_x += _side * minf(left, speed * dt)
			if left <= speed * dt:
				_troll_plays("gk")
		"gk":
			if stage == "flying" and _since >= FLY - SAVE_AT:
				_troll_plays("gs")
		"gs":
			if troll_t >= float(c.n) / float(c.fps):
				_troll_plays("tl")


func _troll_plays(clip: String) -> void:
	troll_clip = clip
	troll_t = 0.0


func _move_head(dt: float, victim: Duel.Fighter) -> void:
	match stage:
		"falling":
			var start := NECK - Vector2(0.0, TOP)
			var high := start.y - SPOT.y
			var landing := (-THROW.y + sqrt(THROW.y * THROW.y - 2.0 * FALL * high)) / FALL
			var at: Vector2
			if _since < landing:
				at = start + THROW * _since + Vector2(0.0, FALL * _since * _since / 2.0)
			else:
				# a low bounce, then it rolls to a stop in front of the boss's foot
				var u := _since - landing
				var e := minf(u / 0.7, 1.0)
				at = Vector2(lerpf(start.x + THROW.x * landing, SPOT.x, 1.0 - pow(1.0 - e, 2.0)),
					SPOT.y - (4.0 * 36.0 * u / 0.24 * (1.0 - u / 0.24) if u < 0.24 else 0.0))
			head = _place(victim, at)
			turned = (at.x - start.x) / RADIUS * 24.0 / TAU
		"flying":
			_flight.y += FALL * dt
			head += _flight * dt
			turned = _from - 13.0 * _since * 24.0 / TAU
			if _since >= FLY and troll_clip == "gs":
				stage = "held"
				_since = 0.0
				_from = fposmod(turned + 12.0, 24.0) - 12.0
				caught.emit(head)
		"held":
			# from the palms to hanging by the hair
			var e := smoothstep(0.0, 0.75, _since)
			head = _hand(troll_frame(), Vector2(20.0, 6.0).lerp(Vector2(18.0, 56.0), e))
			turned = _from * (1.0 - e)
			if not _laughing and _since >= 0.5:
				_laughing = true
				laughed.emit()
			if not _ended and _since >= LAUGHS:
				_ended = true
				over.emit()


func _place(victim: Duel.Fighter, p: Vector2) -> Vector2:
	return Vector2(victim.x + _side * p.x, p.y)


func _hand(i: int, off: Vector2) -> Vector2:
	var c: Dictionary = _troll[troll_clip if troll_clip in ["gs", "tl"] else "gs"]
	var h: Array = c.hand[i % c.hand.size()]
	return Vector2(troll_x + _side * (float(h[0]) + off.x), float(h[1]) + off.y)
