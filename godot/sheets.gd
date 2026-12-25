## Loads sprite sheets stored as WebP, which are small on disk, and packs them for the graphics card (BC7).
class_name Sheets
extends Node

signal ready_for(who: String)

var _port: SubViewport
var _quad: TextureRect
## who: {"frames": Dictionary, "pages": Array[Texture2D]}, or for "lieu-NAME": {"info": Dictionary, "pics": Dictionary}
var packs := {}
var _wanted: Array[String] = []
var _busy := false


func _ready() -> void:
	_port = SubViewport.new()
	_port.disable_3d = true
	_port.transparent_bg = true
	_port.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_port)
	_quad = TextureRect.new()
	var m := ShaderMaterial.new()
	m.shader = preload("res://bc7.gdshader")
	_quad.material = m
	_quad.texture = PlaceholderTexture2D.new()
	_quad.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_port.add_child(_quad)


func has(who: String) -> bool:
	return packs.has(who)


func want(who: String) -> void:
	if packs.has(who) or who in _wanted:
		return
	_wanted.append(who)
	if not _busy:
		_work()


## Frees everything but these.
func keep(only: Array) -> void:
	for who in packs.keys():
		if not who in only:
			packs.erase(who)


func _work() -> void:
	_busy = true
	while not _wanted.is_empty():
		var who := _wanted[0]
		if who.begins_with("lieu-"):
			packs[who] = await _load_place(who.trim_prefix("lieu-"))
		else:
			packs[who] = await _load(who)
		_wanted.pop_front()
		ready_for.emit(who)
	_busy = false


func _load(who: String) -> Dictionary:
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://sprites/%s.json" % who))
	var count := int(info.pages)
	var images := await _decode(range(count).map(func(i: int) -> String: return "res://sprites/%s-%d.bin" % [who, i]))
	var pages: Array[Texture2D] = []
	for i in count:
		pages.append(await pack(images[i]))
		images[i] = null
	return {"frames": info.frames, "pages": pages}


func _load_place(place: String) -> Dictionary:
	var names := []
	for f in DirAccess.get_files_at("res://lieux/" + place):
		if f.ends_with(".bin"):
			names.append(f.trim_suffix(".bin"))
	var images := await _decode(names.map(func(n: String) -> String: return "res://lieux/%s/%s.bin" % [place, n]))
	var pics := {}
	for i in names.size():
		var im := images[i]
		if names[i].begins_with("serpent"):
			im.crop(ceili(im.get_width() / 4.0) * 4, ceili(im.get_height() / 4.0) * 4)
			pics[names[i]] = await pack(im)
		else:
			pics[names[i]] = ImageTexture.create_from_image(im)
	return {"info": JSON.parse_string(FileAccess.get_file_as_string("res://lieux/%s/data.json" % place)), "pics": pics}


func _decode(paths: Array) -> Array[Image]:
	var images: Array[Image] = []
	images.resize(paths.size())
	var decode := func(i: int) -> void:
		var im := Image.new()
		im.load_webp_from_buffer(FileAccess.get_file_as_bytes(paths[i]))
		im.convert(Image.FORMAT_RGBA8)
		images[i] = im
	var task := WorkerThreadPool.add_group_task(decode, paths.size())
	while not WorkerThreadPool.is_group_task_completed(task):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_group_task_completion(task)
	return images


## BC7 texture of an image whose sides are multiples of 4. Falls back to the plain image where the card cannot.
func pack(im: Image) -> Texture2D:
	var size := im.get_size()
	_port.size = Vector2i(size.x, size.y / 4)
	_quad.size = Vector2(_port.size)
	(_quad.material as ShaderMaterial).set_shader_parameter("source", ImageTexture.create_from_image(im))
	_port.render_target_update_mode = SubViewport.UPDATE_ONCE
	await RenderingServer.frame_post_draw
	var raw := _port.get_texture().get_image()
	if raw == null or raw.get_size() != _port.size:
		return ImageTexture.create_from_image(im)
	raw.convert(Image.FORMAT_RGBA8)
	var packed := Image.create_from_data(size.x, size.y, false, Image.FORMAT_BPTC_RGBA, raw.get_data())
	if not _same(im, packed):
		push_warning("BC7 packing failed, plain texture used")
		return ImageTexture.create_from_image(im)
	return ImageTexture.create_from_image(packed)


## Compares one opaque-ish corner of the sheet before and after.
func _same(im: Image, packed: Image) -> bool:
	var high := mini(256, im.get_height())
	var part := packed.get_region(Rect2i(0, 0, 256, high)) if not packed.is_compressed() else null
	if part == null:
		var data := packed.get_data()
		# up to 64 rows of 64 blocks from the top left
		var bytes := PackedByteArray()
		for y in high / 4:
			var from := y * (im.get_width() / 4) * 16
			bytes.append_array(data.slice(from, from + 64 * 16))
		part = Image.create_from_data(256, high, false, Image.FORMAT_BPTC_RGBA, bytes)
		if part.decompress() != OK:
			return false
		part.convert(Image.FORMAT_RGBA8)
	var gap := 0.0
	for y in range(0, high, 5):
		for x in range(0, 256, 5):
			var a := im.get_pixel(x, y)
			var b := part.get_pixel(x, y)
			gap += absf(a.a - b.a) + (absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b)) * a.a
	return gap / (ceili(high / 5.0) * 52) < 0.05
