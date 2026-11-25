shader_type spatial;
// A thin cream outline around whatever Camille is looking at. Drawn as a slightly larger
// back-facing shell, so only the edge shows around the object.
render_mode unshaded, cull_front, depth_draw_never, shadows_disabled;
uniform vec4 color : source_color = vec4(0.93, 0.88, 0.76, 0.85);
uniform float width = 0.006;
void vertex() {
	float s = length(MODEL_MATRIX[0].xyz);
	VERTEX += NORMAL * width / max(s, 0.0001);
}
void fragment() {
	ALBEDO = color.rgb;
	ALPHA = color.a;
}
