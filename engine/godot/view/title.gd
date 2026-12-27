extends Node2D
## Title screen and end cards: a heading, a line of text and a column of choices. Keyboard, pad or mouse.

const W := 960.0
const H := 544.0

var hud
var heading := ""
var line := ""
var rows := []              ## [[label, Callable], ...]
var sel := 0


func setup(h) -> void:
	hud = h


func show_rows(h: String, s: String, r: Array) -> void:
	heading = h
	line = s
	rows = r
	sel = 0
	visible = true
	queue_redraw()


func press(k: String) -> void:
	if k in ["up", "left"]:
		sel = posmod(sel - 1, rows.size())
	elif k in ["down", "right"]:
		sel = posmod(sel + 1, rows.size())
	elif k in ["use", "jump"]:
		rows[sel][1].call()
	queue_redraw()


func _row(i: int) -> Rect2:
	return Rect2(W / 2 - 130, 330 + i * 40, 260, 34)


func click(at: Vector2) -> void:
	for i in rows.size():
		if _row(i).has_point(at):
			sel = i
			queue_redraw()
			rows[i][1].call()
			return


func _draw() -> void:
	draw_rect(Rect2(0, 0, W, H), Color(0.05, 0.035, 0.07, 0.96))
	hud_text(heading, 210, "o7", 44, Color("#efe6dc"))
	var y := 250
	for l in hud.fold(line, "b4", 18, 620):
		hud_text(l, y, "b4", 18, Color("#a89aa8"))
		y += 24
	for i in rows.size():
		var R := _row(i)
		draw_rect(R, Color("#d0703c") if i == sel else Color(1, 1, 1, 0.05))
		hud_text(rows[i][0], R.position.y + 24, "o6", 18, Color("#1a1018") if i == sel else Color("#efe6dc"))


func hud_text(s: String, y: float, f: String, size: int, col: Color) -> void:
	draw_string(hud.fonts[f], Vector2(W / 2 - hud.width(s, f, size) / 2, y), s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)
