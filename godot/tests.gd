## Run: godot --headless --path . --script res://tests.gd
extends SceneTree

const TICK := 1.0 / 240.0
var failed := 0


func _initialize() -> void:
	var anim: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://rules.json"))
	# the parts run on their own, side by side: -- rules, -- fights, -- levels. All of them without a name.
	var part: String = OS.get_cmdline_user_args()[0] if OS.get_cmdline_user_args() else ""
	if part in ["", "rules"]:
		rules(anim)
	if part in ["", "fights"]:
		fights(anim)
	if part in ["", "levels"]:
		levels(anim)
	print("FAILED %d" % failed if failed else "ALL OK")
	quit(1 if failed else 0)


func rules(anim: Dictionary) -> void:
	for who in ["hero"] + Campaign.new().foes.map(func(f: Dictionary) -> String: return f.id):
		var path := "res://sprites/%s.json" % who
		check(FileAccess.file_exists(path), path)
		var frames: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path)).frames
		var kit: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://regles-colosse.json")) if who == "colosse" else anim
		for clip in kit.clips:
			check(frames.has(clip) and frames[clip].size() == int(kit.clips[clip].n), "frames of %s %s" % [who, clip])

	giant(anim)

	var d := near(anim)
	d.fighters[0].press_strike()
	run(d, 0.6)
	check(d.fighters[1].hp == 88, "a normal blow lands")

	d = near(anim)
	for i in 3:
		d.fighters[0].press_strike()
		run(d, 0.42)
	run(d, 0.3)
	check(d.fighters[1].hp == 62, "three presses chain three blows")

	d = near(anim)
	d.fighters[1].block = true
	d.fighters[0].press_strike()
	run(d, 0.45)
	check(d.fighters[1].hp == 100 and d.fighters[0].clip == "cl", "a parry stops the blow and throws the attacker off")
	d.fighters[1].press_strike()
	run(d, 0.75)
	check(d.fighters[0].hp == 88, "the riposte lands")

	d = near(anim)
	d.fighters[1].block = true
	d.fighters[0].down = true
	d.fighters[0].press_strike()
	run(d, 0.6)
	check(d.fighters[1].hp == 86, "a low blow goes under the guard")

	d = near(anim)
	d.fighters[1].down = true
	d.fighters[0].press_up()
	run(d, 0.05)
	check(d.fighters[0].clip == "jp", "Z alone jumps")
	d.fighters[0].press_strike()
	run(d, 0.6)
	check(d.fighters[0].clip == "hi" and d.fighters[1].hp == 100, "Z then Space is a high blow, ducked by crouching")

	d = near(anim)
	d.fighters[0].down = true
	run(d, 0.3)
	d.fighters[0].press_strike()
	d.fighters[1].press_up()
	run(d, 0.6)
	check(d.fighters[1].hp == 100, "a jump clears a low blow")

	d = near(anim, 380.0)
	d.fighters[1].block = true
	run(d, 0.3)
	d.fighters[0].press_kick()
	run(d, 0.4)
	check(d.fighters[1].hp == 94 and d.fighters[1].clip in Duel.HURTS, "a kick breaks a parry")
	d.fighters[0].press_strike()
	run(d, 0.55)
	check(d.fighters[1].hp == 82, "a blow follows a broken parry")

	d = near(anim)
	d.fighters[0].press_kick()
	run(d, 0.6)
	check(d.fighters[1].hp == 94 and d.distance() > 480.0, "a kick shoves the opponent away")

	d = near(anim, 300.0)
	d.fighters[1].x = Duel.RIGHT_EDGE
	d.fighters[0].x = Duel.RIGHT_EDGE - 300.0
	for i in 60:
		d.fighters[0].press_kick()
		run(d, 0.1)
	check(d.fighters[1].hp >= 82, "kicks cannot pin an opponent against the edge")

	for back in [false, true]:
		d = near(anim, 1000.0)
		d.fighters[1].x = 1300.0
		d.fighters[0].x = 300.0
		d.fighters[1].right = back
		d.fighters[1].left = not back
		var x := d.fighters[1].x
		d.fighters[1].press_roll()
		run(d, 0.12)
		d.fighters[1].right = false
		d.fighters[1].left = false
		check(d.fighters[1].clip == ("rb" if back else "ro"), "L rolls, backward when retreating")
		check(d.fighters[1].untouchable(), "a roll cannot be hit")
		run(d, 0.7)
		var moved := (d.fighters[1].x - x) * (1.0 if back else -1.0)
		check(moved > 600.0 and d.fighters[1].clip == "idle", "a roll covers ground and ends on guard (%d)" % moved)

	d = near(anim)
	d.fighters[0].press_strike()
	run(d, 0.18)
	d.fighters[1].right = true
	d.fighters[1].press_roll()
	run(d, 0.6)
	check(d.fighters[1].hp == 100, "a roll escapes a blow")

	d = near(anim, 560.0)
	d.fighters[0].right = true
	d.fighters[0].press_strike()
	run(d, 0.45)
	check(d.fighters[0].clip == "es" and d.fighters[1].hp == 86, "advancing from afar then Space is a thrust")

	d = near(anim, 560.0)
	d.fighters[1].block = true
	d.fighters[0].right = true
	d.fighters[0].press_strike()
	run(d, 0.45)
	check(d.fighters[1].hp == 100 and d.fighters[0].clip == "cl", "a thrust can be parried")

	d = near(anim)
	d.fighters[0].right = true
	d.fighters[0].press_strike()
	run(d, 0.1)
	check(d.fighters[0].clip == "a1", "within reach, advancing then Space stays a normal blow")

	for blow in ["a1", "hi", "sc"]:
		d = near(anim)
		d.fighters[1].hp = 5
		d.fighters[0].up = blow == "hi"
		d.fighters[0].left = blow == "sc"
		d.fighters[0].press_strike()
		run(d, 1.0)
		check(d.fighters[1].clip == ("dec" if blow == "sc" else "die"), "only the spinning blow beheads")
	for how in ["", "block", "down", "whirl", "strike"]:
		d = near(anim)
		if how == "whirl":
			d.fighters[1].block = true
			run(d, 0.95)
			d.fighters[1].x = d.fighters[0].x + 400.0
		elif how in ["block", "down"]:
			d.fighters[1].set(how, true)
		d.fighters[0].left = true
		d.fighters[0].press_strike()
		run(d, 0.1)
		check(d.fighters[0].clip == "sc", "strike while retreating spins")
		d.fighters[0].left = false
		if how == "strike":
			d.fighters[1].press_strike()
		run(d, 0.5)
		check((d.fighters[1].hp == 0) == (how == ""), "the spinning blow kills at full health unless answered: " + how)
	for pair in [["hi", "hh"], ["lo", "hl"], ["a1", "hit"]]:
		d = near(anim)
		d.fighters[0].up = pair[0] == "hi"
		d.fighters[0].down = pair[0] == "lo"
		d.fighters[0].press_strike()
		var seen := []
		for i in 60:
			run(d, 0.01)
			if not d.fighters[1].clip in seen:
				seen.append(d.fighters[1].clip)
		check(pair[1] in seen, "%s is felt as %s" % pair)
	check(anim.clips.dec.neck.size() == int(anim.clips.dec.n), "the neck is known on each frame")

	d = near(anim, 400.0)
	d.fighters[0].right = true
	d.fighters[0].press_roll()
	run(d, 0.75)
	d.fighters[0].right = false
	run(d, 0.2)
	check(d.fighters[0].x > d.fighters[1].x + 250.0, "a close forward roll ends behind the opponent")
	check(d.fighters[0].dir == -1 and d.fighters[1].dir == 1, "both then face each other")
	d.fighters[0].press_strike()
	run(d, 0.5)
	check(d.fighters[1].hp == 88, "a blow lands from the other side")

	d = near(anim, 300.0)
	d.fighters[1].x = Duel.RIGHT_EDGE
	d.fighters[0].x = Duel.RIGHT_EDGE - 300.0
	d.fighters[0].right = true
	d.fighters[0].press_roll()
	run(d, 0.75)
	d.fighters[0].right = false
	run(d, 0.5)
	check(d.fighters[0].x > d.fighters[1].x and d.distance() > 260.0, "a roll at the edge makes room")

	for blow in ["a1", "hi", "es"]:
		d = near(anim, 450.0 if blow != "es" else 560.0)
		d.fighters[1].block = true
		run(d, 0.95)
		check(d.fighters[1].whirling(), "a held guard whirls")
		d.fighters[0].up = blow == "hi"
		d.fighters[0].right = blow == "es"
		d.fighters[0].press_strike()
		run(d, 0.42)
		check(d.fighters[1].hp == 100 and d.fighters[0].clip == "cl", "a whirl stops " + blow)
	d = near(anim, 300.0)
	d.fighters[1].block = true
	run(d, 1.1)
	check(d.distance() > 360.0, "a whirl pushes a close opponent back")
	run(d, 2.0)
	check(not d.fighters[1].whirling(), "a whirl ends")
	for low in [true, false]:
		d = near(anim, 395.0)
		d.fighters[1].block = true
		run(d, 0.95)
		d.fighters[0].down = low
		if low:
			d.fighters[0].press_strike()
		else:
			d.fighters[0].press_kick()
		run(d, 0.45)
		check(d.fighters[1].hp < 100 and d.fighters[1].clip in Duel.HURTS, "a low blow or a kick breaks a whirl")

	d = near(anim, 300.0)
	d.fighters[0].right = true
	d.fighters[0].press_kick()
	run(d, 0.3)
	check(d.fighters[0].clip == "hb" and d.fighters[1].hp == 95, "advancing and kicking up close is a headbutt")
	d.fighters[0].press_strike()
	run(d, 0.65)
	check(d.fighters[1].hp == 83, "a blow follows a headbutt")
	d = near(anim, 700.0)
	d.fighters[0].right = true
	d.fighters[0].press_kick()
	run(d, 0.1)
	check(d.fighters[0].clip == "ki", "from afar it stays a kick")

	campaign()
	if FileAccess.file_exists("res://regles-colosse.json"):
		finale(anim)

	d = Duel.new(anim, true)
	check(d.fighters[0].x < 60.0, "fighters enter from the sides")
	run(d, 4.0)
	check(not d.entering and absf(d.fighters[0].x - 800.0) < 2.0 and d.fighters[1].clip == "idle", "and reach their marks")

	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://sprites/troll.json"))
	for right in [true, false]:
		var troll := Troll.new(info.clips, right, 1100.0)
		var was := 0.0
		var most := 0.0
		for i in 240 * 6:
			troll.step(TICK, NAN)
			if troll.holding:
				most = maxf(most, absf(troll.body_x - was))
				was = troll.body_x
		# the pull itself peaks at 8.5 px per picture; the defect this guards against was 132 px
		check(troll.holding and most < 12.0, "the body follows the troll's hand without a jump (%.1f)" % most)

	var last := ""
	d = near(anim)
	for g in 12:
		d.restart()
		d.fighters[1].hp = 1
		d.fighters[1].x = d.fighters[0].x + 400.0
		d.fighters[0].press_strike()
		run(d, 2.2)
		check(d.victory != "" and d.victory != last, "victories vary")
		last = d.victory
	run(d, 5.0)
	check(d.fighters[0].clip == "idle", "the winner is back on guard")

	d = Duel.new(anim)
	d.fighters[0].press_strike()
	run(d, 1.0)
	check(d.fighters[1].hp == 100, "a blow from afar misses")


## The special defeat goes through to its end, wherever the hero falls, on either side.
func finale(anim: Dictionary) -> void:
	var boss: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://regles-colosse.json"))
	var clips: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://sprites/troll.json")).clips
	var kits := [{"clips": anim.clips.merged(boss.victim)}, boss]
	for mirrored in [false, true]:
		for x in [240.0, 900.0, 1700.0]:
			var d := Duel.new(anim, false, kits)
			var hero := d.fighters[0]
			hero.x = Place.WIDE - x if mirrored else x
			d.fighters[1].x = hero.x + (-390.0 if mirrored else 390.0)
			hero.dir = -1 if mirrored else 1
			d.fighters[1].dir = -hero.dir
			hero.hp = 1
			d.fighters[1].press_strike()
			run(d, 1.0)
			check(hero.clip == "kn" and d.winner == 1, "the hero falls to their knees")
			var f := Finale.new(clips, hero)
			var seen := []
			f.cut.connect(func(_at: Vector2) -> void: seen.append("cut"))
			f.booted.connect(func(_at: Vector2) -> void: seen.append("booted"))
			f.caught.connect(func(_at: Vector2) -> void: seen.append("caught"))
			f.laughed.connect(func() -> void: seen.append("laughed"))
			f.over.connect(func() -> void: seen.append("over"))
			var time := 0.0
			var jump := 0.0
			var was := Vector2.ZERO
			while time < 14.0 and not "over" in seen:
				d.step(TICK)
				f.step(TICK, hero, d.fighters[1])
				if f.stage != "" and was != Vector2.ZERO:
					jump = maxf(jump, was.distance_to(f.head))
				was = f.head if f.stage != "" else Vector2.ZERO
				time += TICK
			check(seen == ["cut", "booted", "caught", "laughed", "over"], "the whole scene plays from %d: %s" % [x, seen])
			check(jump < 25.0 and time < 11.0, "the head never leaps (%.0f), the scene ends (%.1f s)" % [jump, time])
			check(d.fighters[1].clip == "la" and hero.clip == "kd", "the boss laughs over the body")


func fights(anim: Dictionary) -> void:
	var d: Duel
	var wins := [0, 0]
	var seconds := 0.0
	var beheaded := 0
	var spins := [0]
	for g in 40:
		d = Duel.new(anim)
		d.event.connect(func(kind: String, _at: Vector2, who: int) -> void:
			spins[0] += int(kind == "swing" and d.fighters[who].clip == "sc"))
		var bots := [Robot.new(), Robot.new()]
		for i in 2:
			bots[i].rng.seed = g * 2 + i
		var n := 0
		while d.winner < 0 and n < 240 * 300:
			for i in 2:
				bots[i].play(d, i, TICK)
			d.step(TICK)
			n += 1
			var a := d.fighters[0].x
			var b := d.fighters[1].x
			if minf(a, b) < Duel.LEFT_EDGE - 1.0 or maxf(a, b) > Duel.RIGHT_EDGE + 1.0:
				check(false, "fighters stay on screen")
				break
		check(d.winner >= 0, "fight %d ends" % g)
		if d.winner >= 0:
			wins[d.winner] += 1
			run(d, 1.8)
			check(d.fighters[d.winner].clip.begins_with("v") and d.fighters[1 - d.winner].clip in ["die", "dec"], "fight %d has its final poses" % g)
		seconds += n * TICK
		beheaded += int(d.fighters[0].clip == "dec" or d.fighters[1].clip == "dec")
	print("spinning blows: %d, beheaded: %d of 40" % [spins[0], beheaded])
	print("robots: wins %s, mean fight %.0f s" % [wins, seconds / 40.0])


func levels(anim: Dictionary) -> void:
	var d: Duel
	for pair in [[1, 0], [2, 1]]:
		var better := 0
		for g in 40:
			d = Duel.new(anim)
			var bots := [Robot.new(), Robot.new()]
			for i in 2:
				bots[i].rng.seed = 1000 + g * 2 + i
				bots[i].level = pair[(i + g) % 2]
			for n in 240 * 300:
				if d.winner >= 0:
					break
				for i in 2:
					bots[i].play(d, i, TICK)
				d.step(TICK)
			if d.winner >= 0 and bots[d.winner].level == pair[0]:
				better += 1
		print("level %d beats level %d: %d of 40" % [pair[0], pair[1], better])
		check(better >= 26, "a higher level is stronger")


## A fighter with their own moves, who goes down on one knee when nearly beaten.
func giant(anim: Dictionary) -> void:
	var kit := {"clips": anim.clips.duplicate(), "gap": 300.0, "force": 1.25, "frail": 0.7, "entrance": 5}
	if FileAccess.file_exists("res://regles-colosse.json"):
		kit = JSON.parse_string(FileAccess.get_file_as_string("res://regles-colosse.json"))
	else:
		for n in ["jp", "ro", "rb", "sc", "wi", "wh", "wo", "a2", "a3", "v1", "v2", "v3"]:
			kit.clips.erase(n)
		kit.clips.gd = {"n": 42, "fps": 60, "hit": null, "dx": []}
		kit.clips.gw = {"n": 42, "fps": 30, "hit": null, "dx": []}
		kit.clips.gu = {"n": 48, "fps": 60, "hit": null, "dx": []}
	var fresh := func(hp: int) -> Duel:
		var d := Duel.new(anim, false, [{}, kit])
		d.fighters[1].x = d.fighters[0].x + 400.0
		d.fighters[1].hp = hp
		return d
	var spin := func(d: Duel) -> void:
		d.fighters[0].left = true
		d.fighters[0].press_strike()
		run(d, 0.1)
		d.fighters[0].left = false
		run(d, 0.5)
	var d: Duel = fresh.call(100)
	spin.call(d)
	check(d.fighters[1].hp == 70 and d.winner < 0, "the spinning blow only wounds a standing giant")
	d = fresh.call(30)
	d.fighters[0].press_strike()
	run(d, 0.6)
	check(d.fighters[1].clip == "gd" and d.fighters[1].hp > 0, "nearly beaten, the giant goes down on one knee")
	run(d, 0.6)
	d.fighters[0].press_strike()
	run(d, 0.5)
	check(d.fighters[1].kneeling() and d.fighters[1].hp > 0, "another blow does not get the giant up")
	run(d, 3.0)
	check(not d.fighters[1].kneeling() and d.winner < 0, "the giant gets up when nothing is done")
	d.fighters[1].hp = 5
	d.fighters[1].x = d.fighters[0].x + 400.0
	d.fighters[0].press_strike()
	run(d, 0.6)
	check(d.fighters[1].clip == "die" and d.winner == 0, "a second time, the blow kills")
	d = fresh.call(30)
	d.fighters[0].press_strike()
	run(d, 1.0)
	spin.call(d)
	check(d.fighters[1].clip == "dec" and d.winner == 0, "on one knee, the spinning blow beheads")
	d = fresh.call(10)
	d.fighters[1].knelt = true
	spin.call(d)
	check(d.fighters[1].clip == "die", "standing, the last spinning blow kills without beheading")
	d = Duel.new(anim, true, [{}, kit])
	check(d.fighters[1].x > 2400.0, "the giant enters from outside (%d)" % d.fighters[1].x)
	for w in ["press_roll", "press_up"]:
		d = fresh.call(100)
		d.fighters[1].call(w)
		run(d, 0.3)
		check(d.fighters[1].clip == "idle", "the giant neither rolls nor jumps")
	for level in [0.0, 1.0, 2.0]:
		var won := 0
		var off := 0
		var time := 0.0
		for g in 16:
			d = Duel.new(anim, false, [{}, kit])
			var bots := [Robot.new(), Robot.new()]
			for i in 2:
				bots[i].rng.seed = 500 + g * 2 + i
				bots[i].level = level
			for n in 240 * 200:
				if d.winner >= 0:
					break
				for i in 2:
					bots[i].play(d, i, TICK)
				d.step(TICK)
				time += TICK
			check(d.winner >= 0, "a fight against the giant ends")
			won += int(d.winner == 0)
			off += int(d.fighters[1].clip == "dec")
		print("giant, level %d: beaten %d of 16, beheaded %d, mean %.0f s" % [level, won, off, time / 16.0])


func near(anim: Dictionary, gap := 400.0) -> Duel:
	var d := Duel.new(anim)
	d.fighters[1].x = d.fighters[0].x + gap
	return d


func run(d: Duel, time: float) -> void:
	for i in int(time / TICK):
		d.step(TICK)


func check(ok: bool, what: String) -> void:
	if not ok:
		failed += 1
		print("FAIL: ", what)


func campaign() -> void:
	var path := "user://essai.cfg"
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	var c := Campaign.new(path)
	check(c.slots.size() == 3 and c.slots.all(func(s: Dictionary) -> bool: return s.is_empty()), "saved games start empty")
	c.begin(1, 2)
	check(c.next(1) == "bandit", "the climb starts with the Bandit")
	c.win(1, "bandit")
	c.win(1, "bandit")
	c = Campaign.new(path)
	check(c.slots[1].won == ["bandit"] and c.slots[1].level == 2 and c.next(1) == "pirate", "a win is saved and leads to the next one")
	check(c.slots[0].is_empty() and c.slots[2].is_empty(), "the other games are untouched")
	var before := -1.0
	for f in Campaign.FOES:
		check(c.strength(1, f.id) > before, "each opponent is stronger")
		before = c.strength(1, f.id)
		check(Place.KINDS.has(f.place) and FileAccess.file_exists("res://lieux/%s/data.json" % f.place), "place of " + str(f.id))
	c.win(1, "pirate")
	check(Campaign.new(path).next(1) == "barbare", "a game saved with two opponents goes on with the third")
	for f in c.foes:
		c.win(1, f.id)
	check(c.next(1) == "", "the tournament ends")
	c.erase(1)
	check(Campaign.new(path).slots[1].is_empty(), "an erased game stays erased")
	var broken := FileAccess.open(path, FileAccess.WRITE)
	broken.store_string("[partie1]\nniveau=\"x\"\nvaincus=3\n")
	broken.close()
	check(Campaign.new(path).slots[0].is_empty(), "a damaged save is read as empty")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	var r := Robot.new()
	r.level = 0.5
	check(absf(r._me.react - 0.205) < 0.001, "strength lies between two levels")
	r.level = 2.0
	check(r._me.react == 0.11, "the hardest level")
