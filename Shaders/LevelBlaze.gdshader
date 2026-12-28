// Fire far away: upright cards with licking flames (UV from the lower left), or lit windows where vertex color B is 0.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 core : source_color = vec4(1.0, 0.72, 0.28, 1.0);
uniform vec4 rim : source_color = vec4(0.95, 0.16, 0.03, 1.0);
uniform float energy = 1.15;
uniform float speed = 0.22;

void fragment() {
	vec2 uv = vec2(UV.x, UV.y);                                  // y 0 at the foot, 1 at the tip
	float seed = COLOR.a * 17.0;
	float a = texture(noise_texture, vec2(uv.x * 0.45 + seed, uv.y * 0.30 - TIME * speed)).r;
	float b = texture(noise_texture, vec2(uv.x * 1.10 + seed * 0.7, uv.y * 0.75 - TIME * speed * 1.7)).g;
	float side = 1.0 - abs(uv.x * 2.0 - 1.0);
	float round = 1.0 - pow(abs(uv.x * 2.0 - 1.0 + (a - 0.5) * 0.5 * uv.y), 2.0);
	float body = (a * 0.75 + b * 0.6) * round - uv.y * 0.85 + 0.02;
	float flame = smoothstep(0.05, 0.62, body) * smoothstep(0.0, 0.3, uv.y) * smoothstep(0.0, 0.25, side);
	float flicker = 0.75 + 0.25 * sin(TIME * 7.0 + seed * 9.0) * sin(TIME * 3.1 + seed);
	float strength = mix(flicker, flame, COLOR.b);
	ALBEDO = mix(rim.rgb, core.rgb, smoothstep(0.25, 0.9, strength)) * strength * energy * COLOR.r;
}
