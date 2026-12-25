## Where a fight takes place. Coordinates are those of the screen's 2240 scene pixels; pictures start 160 to the left.
class_name Place
extends RefCounted

const WIDE := 2240.0
const MARGIN := 160.0
const GROUND := 772.0
## sky: colours of the glow behind the far picture. shaft: colour of the sun rays. wind: speed of the mist.
const KINDS := {
	"foret": {"weather": "leaves", "shade": Color8(28, 24, 16), "wind": 1.0, "motes": Color(1.0, 0.94, 0.7),
		"sky": [Color("fbe9b3"), Color("b3bd96"), Color("5f7f74")], "shaft": Color(1.0, 0.925, 0.69)},
	"neige": {"weather": "snow", "shade": Color8(18, 24, 40), "wind": -7.0},
	"temple": {"weather": "crows", "shade": Color8(20, 12, 18), "wind": 1.0, "motes": Color8(255, 150, 80)},
	"arene": {"weather": "fire", "shade": Color8(8, 8, 16), "wind": 1.0, "sparks": 0.56, "motes": Color8(255, 150, 60)},
	"trone": {"weather": "fire", "shade": Color8(6, 4, 8), "wind": 1.0, "sparks": 0.92, "motes": Color8(255, 150, 60)},
}
## Sheet of the flame: 16 pictures of 50 x 68, 8 per row, foot at 64. One of its pixels is a big one in the scene.
const FLAME := Vector2(50, 68)

var time := 0.0
## Middle of the fight, which the spectators follow.
var gaze_at := WIDE / 2.0
var id := ""
var shade: Color = KINDS.foret.shade
var _kind := {}
var _info := {}
var _pics := {}
var _gaze := [[WIDE / 2.0, WIDE / 2.0], [WIDE / 2.0, WIDE / 2.0]]
var _sky := GradientTexture2D.new()
var _dark := GradientTexture2D.new()
var _halo := GradientTexture2D.new()
var _fire: ImageTexture
var _motes: Array[Dictionary] = []
var _leaves: Array[Dictionary] = []
var _crows: Array[Dictionary] = []
var _flakes: Array[Dictionary] = []


func _init() -> void:
	var im := Image.new()
	im.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://lieux/flamme.bin"))
	_fire = ImageTexture.create_from_image(im)
	_radial(_halo, [0.0, 0.35, 1.0], [Color(1.0, 0.59, 0.24, 0.50), Color(0.86, 0.35, 0.12, 0.17), Color(0.63, 0.2, 0.08, 0.0)])
	for i in 70:
		_motes.append({"x": randf_range(40, 2200), "y": randf_range(80, 760), "r": randf_range(1.2, 3.4),
			"s": randf_range(4, 14), "p": randf() * 7.0})
	for i in 12:
		_leaves.append({"x": randf_range(90, 2150), "t": randf() * 20.0, "v": randf_range(52, 76), "p": randf() * 7.0,
			"c": [Color("b9641c"), Color("c98a2b"), Color("8d9a35")].pick_random()})
	for i in 6:
		_crows.append({"t": i * 5 + randf_range(0, 3), "y": randf_range(-190, 120), "s": randf_range(0.7, 1.25), "p": randf() * 7.0,
			"v": randf_range(105, 150)})
	# the first 240 fall behind the fighters, the others in front
	for i in 360:
		_flakes.append({"x": randf_range(0, 2700), "y": randf_range(0, 1300), "p": randf() * 7.0,
			"n": randf_range(0.5, 1.0) if i < 240 else randf_range(1.1, 2.0)})


## pack: what Sheets loaded for this place.
func enter(name: String, pack: Dictionary) -> void:
	id = name
	_kind = KINDS[name]
	_info = pack.info
	_pics = pack.pics
	shade = _kind.shade
	if _kind.has("sky"):
		_radial(_sky, [0.0, 0.4, 1.0], _kind.sky)
	_radial(_dark, [0.2, 1.0], [Color(shade, 0.75), Color(shade, 0.0)])


func _radial(t: GradientTexture2D, offsets: Array, colors: Array) -> void:
	t.gradient = Gradient.new()
	t.gradient.offsets = PackedFloat32Array(offsets)
	t.gradient.colors = PackedColorArray(colors)
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 256
	t.height = 256


## Behind the fighters, drawn on layers: sky, light, back, glow, near.
func sky(c: CanvasItem) -> void:
	if id == "":
		return
	if _kind.has("sky"):
		c.draw_texture_rect(_sky, Rect2(1180 - 1500, 330 - 1500, 3000, 3000), false)
	if _pics.has("far"):
		c.draw_texture(_pics.far, Vector2(-90 - MARGIN, -483))
	if _kind.weather == "crows":
		_birds(c)


func light(c: CanvasItem, strength: float) -> void:
	if not _kind.has("shaft"):
		return
	var none := Color(_kind.shaft, 0.0)
	for i in 8:
		var a := strength * (0.5 + 0.5 * sin(time * (0.23 + i * 0.05) + i * 1.9))
		var x := 1480.0 - i * 74.0
		var w := 30.0 + i % 3 * 26.0
		var l := 460.0 + i * 46.0
		var top := [Vector2(x, -260), Vector2(x + w, -260)]
		var foot := [Vector2(x - w * 1.6 - l, 780), Vector2(x + w * 2.6 - l, 780)]
		var mid := [top[0].lerp(foot[0], 0.25), top[1].lerp(foot[1], 0.25)]
		var full := Color(_kind.shaft, a)
		c.draw_polygon([top[0], top[1], mid[1], mid[0]], [none, none, full, full])
		c.draw_polygon([mid[0], mid[1], foot[1], foot[0]], [full, full, none, none])


func back(c: CanvasItem) -> void:
	if id == "":
		return
	_mist(c, 400, 240, 9, 0.55)
	c.draw_texture(_pics.mid, Vector2(-90 - MARGIN, -483))
	if _info.has("public0"):
		_crowd(c)


func glow(c: CanvasItem) -> void:
	light(c, 0.11)
	var fires: Array = _info.get("feux", [])
	for i in fires.size():
		var z: float = fires[i][2] if fires[i].size() > 2 else 1.0
		var r := 330.0 * z * _flicker(i)
		c.draw_texture_rect(_halo, Rect2(fires[i][0] - MARGIN - r, fires[i][1] - 50.0 * z - r, 2.0 * r, 2.0 * r), false)


func near(c: CanvasItem) -> void:
	if id == "":
		return
	if _kind.weather == "snow":
		_snow(c, 0, 240, 0.55)
	_mist(c, 520, 230, -14, 0.42)


## In front of the fighters.
func front(c: CanvasItem) -> void:
	if id == "":
		return
	if _kind.weather == "leaves":
		_fall(c)
	for x in [70.0, WIDE - 70.0]:
		c.draw_texture_rect(_dark, Rect2(x - 270, 838 - 43, 540, 86), false)
	_cell(c, "troncL", 0, 0.0)
	_cell(c, "troncR", 0, -2.0 * MARGIN)
	_cell(c, "serpentL", int(time * 15.0), 0.0)
	_cell(c, "serpentR", int(time * 15.0) + 21, -2.0 * MARGIN)
	_plant(c, 2, 20, 0.0)
	_plant(c, 3, 2540, -2.0 * MARGIN)
	_plant(c, 0, 150, 0.0)
	_plant(c, 1, 2410, -2.0 * MARGIN)
	_mist(c, 740, 220, 20, 0.30)
	if _kind.weather == "snow":
		_snow(c, 240, _flakes.size(), 0.85)


## Pollen in the forest, embers near a fire.
func motes(c: CanvasItem) -> void:
	if not _kind.has("motes"):
		return
	for m in _motes:
		var a := 0.25 + 0.55 * pow(0.5 + 0.5 * sin(time * 0.9 + m.p), 2.0)
		c.draw_circle(Vector2(m.x + sin(time * 0.3 + m.p) * 34.0, fposmod(m.y - time * m.s, 740.0) + 40.0), m.r, Color(_kind.motes, a))


func _fall(c: CanvasItem) -> void:
	for l in _leaves:
		var t := fmod(time + l.t, 20.0)
		var y: float = t * l.v - 440.0
		if y > GROUND + 60.0:
			continue
		c.draw_set_transform(Vector2(l.x + sin(t * 1.3 + l.p) * 46.0, y), sin(t * 1.9 + l.p) * 1.1,
			Vector2(1.0, 0.35 + 0.6 * absf(sin(t * 2.3))))
		var shape := PackedVector2Array([Vector2(-8, 0), Vector2(-3, -3), Vector2(2, -3.5), Vector2(9, 0), Vector2(2, 3.5), Vector2(-3, 3)])
		c.draw_colored_polygon(shape, l.c)
		shape.append(shape[0])
		c.draw_polyline(shape, Color("241a10"), 1.5)
	c.draw_set_transform(Vector2.ZERO)


## Streaks along the wind.
func _snow(c: CanvasItem, from: int, to: int, a: float) -> void:
	var w := 1.0 + 0.35 * sin(time * 0.4) + 0.2 * sin(time * 1.3)
	for i in range(from, to):
		var f := _flakes[i]
		var n: float = f.n
		var x := fposmod(f.x - time * 330.0 * n - sin(time * 0.4) * 90.0 * n + sin(time * 2.0 + f.p) * 12.0, 2700.0) - 230.0
		var y := fposmod(f.y + time * 150.0 * n + sin(time * 1.7 + f.p) * 10.0, 1300.0) - 330.0
		c.draw_line(Vector2(x, y), Vector2(x + 9.0 * n * w, y - 4.0 * n), Color(0.91, 0.945, 0.98, a), 2.6 * n, true)


## Crows cross the sky one after the other, wings beating between glides.
func _birds(c: CanvasItem) -> void:
	for b in _crows:
		var t := fmod(time + b.t, 34.0)
		var up: float = sin(t * 9.0 + b.p) * maxf(0.0, sin(t * 0.9 + b.p) + 0.55) * 13.0
		c.draw_set_transform(Vector2(2340.0 - t * b.v, b.y + sin(t * 0.7 + b.p) * 34.0), 0.0, Vector2(b.s, b.s))
		var ink := Color("120a12")
		c.draw_colored_polygon(PackedVector2Array([Vector2(-17, 1), Vector2(-9, -4), Vector2(1, -3), Vector2(9, 2), Vector2(19, 5), Vector2(6, 5), Vector2(-6, 3)]), ink)
		# wings, each one a simple triangle pair whatever the beat
		c.draw_colored_polygon(PackedVector2Array([Vector2(-1, -3), Vector2(25, -9 - up * 1.5), Vector2(9, 2)]), ink)
		c.draw_colored_polygon(PackedVector2Array([Vector2(-10, 2), Vector2(-30, -5 - up * 1.5), Vector2(-4, -3)]), ink)
	c.draw_set_transform(Vector2.ZERO)


## Spectators keep still and slowly turn the head after the fight, only once it has moved away from where they look.
func watch(delta: float) -> void:
	for i in 2:
		var g: Array = _gaze[i]
		var m := clampf(gaze_at, 400.0, 1840.0)
		if absf(m - g[1]) > 150.0 + i * 60.0:
			g[1] = m
		g[0] += (g[1] - g[0]) * minf(1.0, delta * (1.5 - i * 0.35))


func _crowd(c: CanvasItem) -> void:
	for i in 2:
		var n := "public%d" % i
		var q: float = clampf((_gaze[i][0] - 400.0) / 1440.0, 0.0, 1.0) * 24.0
		var foot: float = _info[n].oy + _info[n].h
		var breath := 1.0 + sin(time * 1.3 + i * 2.0) * 0.004
		c.draw_set_transform(Vector2(-MARGIN, foot * (1.0 - breath)), 0.0, Vector2(1.0, breath))
		_cell(c, n, int(q), 0.0)
		if fmod(q, 1.0) > 0.02 and q < 24.0:
			_cell(c, n, int(q) + 1, 0.0, fmod(q, 1.0))
	c.draw_set_transform(Vector2.ZERO)


func _flicker(i: int) -> float:
	return 1.0 + 0.07 * sin(time * 9.0 + i * 2.4) + 0.05 * sin(time * 17.0 + i * 7.2)


## An inked flame in three nested tongues, and its sparks.
## Flames and sparks in big square pixels: this layer must not smooth its pictures.
func fire(c: CanvasItem) -> void:
	var fires: Array = _info.get("feux", [])
	for i in fires.size():
		var z: float = fires[i][2] if fires[i].size() > 2 else 1.0
		var big := 4.2 if z > 1.0 else 2.8
		var n := int(time * 12.0 + i * 5.92) % 16
		c.draw_set_transform(Vector2(fires[i][0] - MARGIN, fires[i][1] + 5.0 * z), 0.0, Vector2(-big if i % 2 else big, big))
		c.draw_texture_rect_region(_fire, Rect2(Vector2(-25, -64), FLAME), Rect2(Vector2(n % 8, n / 8) * FLAME, FLAME))
		c.draw_set_transform(Vector2.ZERO)
		var s: float = z * _kind.sparks
		for j in 6:
			var t := fmod(time * (0.42 + j * 0.05) + j * 0.37 + i * 0.21, 1.0)
			var at := Vector2(fires[i][0] - MARGIN + (sin(t * 7.0 + j * 2.0 + i) * 26.0 + (j - 2.5) * 9.0) * s, fires[i][1] - (90.0 + t * 230.0) * s)
			c.draw_rect(Rect2((at / 4.2).round() * 4.2, Vector2.ONE * (8.4 if t < 0.5 else 4.2)), Color("ffd050") if t < 0.35 else Color("f0641a"))


func _mist(c: CanvasItem, y: float, h: float, v: float, a: float) -> void:
	var x := -fposmod(time * v * _kind.wind, 1600.0)
	while x < WIDE:
		c.draw_texture_rect(_pics.brume, Rect2(x, y, 1600, h), false, Color(1, 1, 1, a))
		x += 1600.0


## Pictures of the left side are kept against the left edge, those of the right side against the right one.
func _cell(c: CanvasItem, n: String, i: int, shift: float, a := 1.0) -> void:
	var s: Dictionary = _info[n]
	i %= int(s.n)
	var cols := int(s.cols)
	c.draw_texture_rect_region(_pics[n], Rect2(s.ox + shift, s.oy, s.w, s.h),
		Rect2(i % cols * s.w, i / cols * s.h, s.w, s.h), Color(1, 1, 1, a))


func _plant(c: CanvasItem, i: int, root: float, shift: float) -> void:
	var s: Dictionary = _info["plante%d" % i]
	# no wind under a roof
	var k := 0.0 if _kind.weather == "fire" else sin(time * 1.1 + i * 1.7) * 0.028 + sin(time * 2.3 + i) * 0.012
	c.draw_set_transform_matrix(Transform2D(Vector2(1, 0), Vector2(-k, 1), Vector2(root + shift, 890)))
	c.draw_texture(_pics["plante%d" % i], Vector2(s.ox - root, s.oy - 890))
	c.draw_set_transform(Vector2.ZERO)
