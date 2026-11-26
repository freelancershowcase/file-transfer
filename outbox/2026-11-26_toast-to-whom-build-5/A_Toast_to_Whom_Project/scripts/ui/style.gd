extends RefCounted
## The game's look in one place, from the identity boards.
## Night ground, Linen text, Ash for labels, Claret for one job only: the choice still open.
## The notebook is the one paper surface: Ink on Paper, deep claret for the open question.
## Two typefaces: Gap Sans for everything you read to play, Garamont Plus Bold for reel and chapter titles.
## Square corners, hairlines, no shadows. Text sits flush left, low on the screen.

const NIGHT := Color("12151c")
const LINEN := Color("e8e0ce")
const ASH := Color("9a9384")
const HAIRLINE := Color("2e323b")
const CLARET := Color("b8383b")
const FILM := Color("1b1e26")
const PAPER := Color("ebe3d1")
const PAPER_DEEP := Color("e1d7c2")
const INK := Color("1b1e26")
const INK_QUIET := Color("5e5a50")
const CLARET_DEEP := Color("8e2a2e")

# Four sizes on the 1600 x 900 base (the 1080p scale of 96 / 48 / 30 / 20, times 0.83).
const TITLE := 80
const NAME := 40
const BODY := 25
const LABEL := 16

const MARGIN := 96            # left margin for everything that reads
const LOW := 54               # distance from the bottom edge

static var _cache := {}


static func sans() -> Font:
	if not _cache.has("sans"):
		_cache["sans"] = load("res://fonts/GapSans-Regular.ttf")
	return _cache["sans"]


static func display() -> Font:
	# Garamont Plus Bold has no · or €, so Gap Sans fills in.
	if not _cache.has("display"):
		var f: FontFile = load("res://fonts/GaramontPlus-Bold.ttf")
		var v := FontVariation.new()
		v.base_font = f
		v.fallbacks = [sans()]
		_cache["display"] = v
	return _cache["display"]


static func caps_font() -> Font:
	# Labels: Gap Sans in capitals, tracked about 8%.
	if not _cache.has("caps"):
		var v := FontVariation.new()
		v.base_font = sans()
		v.spacing_glyph = 2
		_cache["caps"] = v
	return _cache["caps"]


static func oblique() -> Font:
	# Staging lines. Gap Sans has no italic, so the outline is slanted a little.
	if not _cache.has("oblique"):
		var v := FontVariation.new()
		v.base_font = sans()
		v.variation_transform = Transform2D(Vector2(1.0, 0.0), Vector2(0.18, 1.0), Vector2.ZERO)
		_cache["oblique"] = v
	return _cache["oblique"]


static func label(text: String, size: int, color: Color, font: Font = null, wrap := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font if font != null else sans())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if wrap:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return l


static func caps(text: String, color := ASH) -> Label:
	return label(text.to_upper(), LABEL, color, caps_font())


static func plate(alpha := 0.88, left := 22, right := 26, top := 12, bottom := 14) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = Color(NIGHT, alpha)
	s.content_margin_left = left
	s.content_margin_right = right
	s.content_margin_top = top
	s.content_margin_bottom = bottom
	return s


static func line_box(color: Color, width := 1, radius := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.draw_center = false
	s.border_color = color
	s.set_border_width_all(width)
	s.set_corner_radius_all(radius)
	return s


static func theme() -> Theme:
	# Default look for the night screens: Gap Sans, Linen text, flat Night buttons.
	if _cache.has("theme"):
		return _cache["theme"]
	var t := Theme.new()
	t.default_font = sans()
	t.default_font_size = BODY
	t.set_color("font_color", "Label", LINEN)
	t.set_color("default_color", "RichTextLabel", LINEN)
	t.set_font("italics_font", "RichTextLabel", oblique())
	_cache["theme"] = t
	return t


static func paper_theme() -> Theme:
	# The notebook and the evidence pages.
	if _cache.has("paper"):
		return _cache["paper"]
	var t := Theme.new()
	t.default_font = sans()
	t.default_font_size = BODY
	t.set_color("font_color", "Label", INK)
	for st in ["normal", "hover", "pressed", "focus", "disabled"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = PAPER_DEEP if st != "disabled" else Color(PAPER_DEEP, 0.5)
		sb.content_margin_left = 16
		sb.content_margin_right = 16
		sb.content_margin_top = 8
		sb.content_margin_bottom = 8
		if st in ["hover", "focus"]:
			sb.border_color = CLARET_DEEP
			sb.border_width_bottom = 3
		t.set_stylebox(st, "Button", sb)
	t.set_color("font_color", "Button", INK)
	t.set_color("font_hover_color", "Button", CLARET_DEEP)
	t.set_color("font_focus_color", "Button", CLARET_DEEP)
	t.set_color("font_pressed_color", "Button", CLARET_DEEP)
	t.set_color("font_disabled_color", "Button", INK_QUIET)
	t.set_font_size("font_size", "Button", LABEL + 4)
	t.set_color("font_color", "CheckBox", INK)
	t.set_color("font_hover_color", "CheckBox", CLARET_DEEP)
	t.set_color("font_pressed_color", "CheckBox", INK)
	t.set_color("font_focus_color", "CheckBox", INK)
	t.set_color("font_hover_pressed_color", "CheckBox", CLARET_DEEP)
	t.set_icon("checked", "CheckBox", load("res://ui/check_on.png"))
	t.set_icon("unchecked", "CheckBox", load("res://ui/check_off.png"))
	for st in ["normal", "hover", "pressed", "focus", "hover_pressed"]:
		var e := StyleBoxEmpty.new()
		e.content_margin_top = 6
		e.content_margin_bottom = 6
		t.set_stylebox(st, "CheckBox", e)
	_cache["paper"] = t
	return t


# ---------- the evening clock ----------

static func clock_seconds(time_text: String) -> int:
	# "Thursday, 7:45 pm" -> seconds after midnight. -1 when there is no time.
	var re := RegEx.new()
	re.compile("(\\d{1,2}):(\\d{2})\\s*(am|pm)")
	var m := re.search(time_text.to_lower())
	if m == null:
		return -1
	var h := int(m.get_string(1)) % 12
	if m.get_string(3) == "pm":
		h += 12
	return h * 3600 + int(m.get_string(2)) * 60


static func day_of(time_text: String) -> String:
	return time_text.split(",")[0].strip_edges() if "," in time_text else ""


static func timecode(seconds: float) -> String:
	# Hours, minutes, seconds and frames at 24 fps, the way an edit timeline counts.
	var s := fposmod(seconds, 86400.0)
	var frames := int((s - floor(s)) * 24.0)
	var whole := int(s)
	return "%02d:%02d:%02d:%02d" % [whole / 3600, (whole / 60) % 60, whole % 60, frames]
