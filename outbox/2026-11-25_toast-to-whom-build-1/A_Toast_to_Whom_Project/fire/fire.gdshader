// Animated fireplace flame for The Second Toast (Rochebrune dining room).
// Put this on the three flame planes: Fire_Flame_A, Fire_Flame_B and Fire_Flame_C.
// flame_texture: flame.png. noise_texture: flame_noise.png. Both ship next to this file.
shader_type spatial;
render_mode blend_add, unshaded, cull_disabled, depth_draw_never, shadows_disabled;

uniform sampler2D flame_texture : source_color, filter_linear, repeat_disable;
uniform sampler2D noise_texture : filter_linear, repeat_enable;
uniform float speed = 0.55;           // how fast the noise rises
uniform float sway = 0.07;            // sideways warp; stronger toward the top
uniform float lift = 0.05;            // vertical warp
uniform float brightness = 2.2;
uniform float flicker = 0.12;         // overall brightness wobble
uniform float seed = 0.0;             // give each plane a different value (0.0, 3.1, 7.4)

void fragment() {
	vec2 uv = UV;
	float t = TIME * speed + seed;
	vec2 n1 = texture(noise_texture, uv * vec2(1.0, 0.6) + vec2(0.0, -t)).rg - 0.5;
	vec2 n2 = texture(noise_texture, uv * vec2(2.1, 1.3) + vec2(0.37, -t * 1.7)).rg - 0.5;
	float height = 1.0 - uv.y;        // UV origin at the top in Godot, so the base stays steady
	vec2 warped = uv + vec2((n1.x + 0.5 * n2.x) * sway, (n1.y + 0.5 * n2.y) * lift) * height;
	vec4 f = texture(flame_texture, warped);
	float wobble = 1.0 + flicker * sin(TIME * 7.3 + seed * 2.0) * sin(TIME * 3.1 + seed);
	ALBEDO = f.rgb * brightness * wobble;
	ALPHA = f.a;
}
