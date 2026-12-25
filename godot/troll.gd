## The troll that takes the fallen fighter away: walks in on the side of the head, kicks a severed head on the way,
## grabs the feet and leaves on the other side.
class_name Troll
extends RefCounted

signal kicked
signal gone

const HEAD_AT := 150.0
const RATE := {"tw": 1.35, "tk": 1.0, "tg": 1.0, "td": 1.45}
const KICK_AT := 0.36
const GRAB_AT := 0.44

var x := 0.0
var dir := 1
var clip := "tw"
var t := 0.0
## How far the body has moved, and how high its feet are held: 0 on the ground, 1 once dragged.
var holding := false
var raised := 0.0
var body_x := 0.0
var _clips: Dictionary
var _feet := 0.0
var _kicked := false


## feet: where the troll's hand meets the feet. offset: from the feet to the origin of the body's picture.
func _init(clips: Dictionary, from_right: bool, feet: float) -> void:
	_clips = clips
	dir = -1 if from_right else 1
	x = Duel.RIGHT_EDGE + 400.0 if from_right else Duel.LEFT_EDGE - 400.0
	_feet = feet


func frame() -> int:
	var c: Dictionary = _clips[clip]
	return mini(int(c.n) - 1, int(t * float(c.fps)))


func hand() -> Vector2:
	var h: Array = _clips[clip].hand[frame()]
	return Vector2(x + dir * float(h[0]), float(h[1]))


## head_x is NAN when there is no head to kick.
func step(dt: float, head_x: float) -> void:
	var c: Dictionary = _clips[clip]
	var fps := float(c.fps)
	var a := frame()
	t += dt * float(RATE[clip])
	x += dir * float(c.dx[a]) * dt * float(RATE[clip]) * fps
	match clip:
		"tw":
			if not _kicked and not is_nan(head_x) and (head_x - x) * dir < HEAD_AT:
				_kicked = true
				if (head_x - x) * dir > -60.0:
					_play("tk")
			elif (_feet - x) * dir < float(_grab()[0]):
				_play("tg")
		"tk":
			if t >= KICK_AT and t - dt < KICK_AT:
				kicked.emit()
		"tg":
			if t >= GRAB_AT:
				holding = true
	if t * fps >= float(c.n):
		if clip in ["tw", "td"]:
			t = fmod(t, float(c.n) / fps)
		else:
			_play("td" if clip == "tg" else "tw")
	# from the grab on, the feet go where the hand goes
	if holding:
		body_x = hand().x - _feet
		var low := float(_grab()[1])
		raised = 1.0 if clip == "td" else maxf(raised, clampf((low - hand().y) / (low - float(_clips.td.hand[0][1])), 0.0, 1.0))
	if x < -900.0 or x > Place.WIDE + 900.0:
		gone.emit()


## The hand when it closes on the feet, from the troll's place, facing right.
func _grab() -> Array:
	return _clips.tg.hand[int(GRAB_AT * float(_clips.tg.fps))]


func _play(n: String) -> void:
	clip = n
	t = 0.0
