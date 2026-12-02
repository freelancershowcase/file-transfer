shader_type spatial;
render_mode cull_disabled;
// One mesh per ingredient and cut; cooking changes the surface live instead of swapping models.
// CookSim drives: brown (Maillard), moisture (wet sheen), burnt (char), set_amount (egg/fish turning opaque).
uniform sampler2D raw_albedo : source_color, hint_default_white;
uniform vec3 raw_tint : source_color = vec3(1.0);
uniform vec3 brown_colour : source_color = vec3(0.55, 0.32, 0.12);   // golden-brown crust
uniform vec3 char_colour : source_color = vec3(0.08, 0.05, 0.03);
uniform vec3 set_colour : source_color = vec3(0.93, 0.91, 0.86);     // opaque cooked flesh
uniform float brown : hint_range(0.0, 1.0) = 0.0;
uniform float moisture : hint_range(0.0, 1.0) = 0.6;
uniform float burnt : hint_range(0.0, 1.0) = 0.0;
// Two faces cook separately in a pan: brown/burnt are the face on the metal (object -Y), *_top the face that's up.
// Leave use_sides off for things that cook evenly (pots, oven).
uniform bool use_sides = false;
uniform float brown_top : hint_range(0.0, 1.0) = 0.0;
uniform float burnt_top : hint_range(0.0, 1.0) = 0.0;
uniform float set_amount : hint_range(0.0, 1.0) = 0.0;
uniform float translucency : hint_range(0.0, 1.0) = 0.35;              // raw flesh lets light in
uniform float base_roughness : hint_range(0.0, 1.0) = 0.6;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

// A cut sandwich: each quarter keeps one triangle of the stack (both diagonals) and shows the inside on the cut.
uniform int quarter = -1;
uniform vec4 clip_x = vec4(1.0, 0.0, 0.0, 0.0);
uniform vec4 clip_y = vec4(0.0, 1.0, 0.0, 0.0);
uniform vec4 clip_z = vec4(0.0, 0.0, 1.0, 0.0);
uniform vec3 inner_colour : source_color = vec3(0.86, 0.8, 0.66);

varying vec3 obj_n;
varying vec3 stack_p;
void vertex() {
	obj_n = NORMAL;
	vec4 v = vec4(VERTEX, 1.0);
	stack_p = vec3(dot(clip_x, v), dot(clip_y, v), dot(clip_z, v));
}

void fragment() {
	if (quarter >= 0) {
		vec2 q = stack_p.xz;
		bool keep = quarter == 0 ? (q.y < -abs(q.x)) : (quarter == 1 ? (q.x > abs(q.y)) : (quarter == 2 ? (q.y > abs(q.x)) : (q.x < -abs(q.y))));
		if (!keep) discard;
	} else if (!FRONT_FACING) {
		discard;
	}
	float top = use_sides ? smoothstep(-0.35, 0.35, obj_n.y) : 0.0;
	float brown_here = mix(brown, brown_top, top);
	float burnt_here = mix(burnt, burnt_top, top);
	vec3 col = texture(raw_albedo, UV).rgb * raw_tint;
	col = mix(col, set_colour * col * 1.6, set_amount);              // raw to opaque
	// Browning is patchy: high points and edges colour first.
	float patch = noise(UV * 38.0) * 0.6 + noise(UV * 9.0) * 0.4;
	float b = smoothstep(patch - 0.25, patch + 0.25, brown_here * 1.3);
	col = mix(col, brown_colour * (0.8 + 0.4 * patch), b);
	float c = smoothstep(patch - 0.2, patch + 0.2, burnt_here * 1.4);
	col = mix(col, char_colour, c);
	if (!FRONT_FACING) { col = inner_colour * (0.85 + 0.3 * noise(stack_p.xz * 160.0)); }
	ALBEDO = col;
	// Wet surfaces are glossy; a dry crust is matt.
	ROUGHNESS = clamp(mix(base_roughness, 0.18, moisture * (1.0 - b * 0.7)) + c * 0.3, 0.05, 1.0);
	SPECULAR = 0.5;
	// SSS_STRENGTH = translucency * (1.0 - set_amount) * (1.0 - b);
}
