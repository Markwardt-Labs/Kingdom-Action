// Leaves and twigs on cards. Vertex color B is how freely the point moves in the wind, A the tone of the bunch.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, depth_prepass_alpha;

global uniform float world_time;
uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float wind = 0.16;
uniform float cut : hint_range(0.0, 1.0) = 0.42;
uniform vec4 tint : source_color = vec4(1.0);
uniform vec4 other_tint : source_color = vec4(0.85, 0.75, 0.6, 1.0);
uniform float glow = 0.35;                       // light that falls through from behind

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float gust = texture(noise_texture, world.xz * 0.02 + world_time * vec2(0.035, 0.02)).r;
	float sway = sin(world_time * 2.1 + world.x * 1.3 + world.z * 0.9) * 0.35 + (gust - 0.3) * 2.0;
	VERTEX.xz += vec2(0.85, 0.5) * sway * wind * COLOR.b;
	VERTEX.y -= abs(sway) * wind * 0.25 * COLOR.b;
}

void fragment() {
	vec4 t = texture(albedo_texture, UV);
	vec3 c = t.rgb * mix(tint.rgb, other_tint.rgb, COLOR.a) * (0.75 + 0.5 * texture(noise_texture, world.xz * 0.08).g);
	ALBEDO = c * mix(0.45, 1.0, COLOR.r);
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = cut;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(0.0, 1.0, 0.0) + (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz * 0.25), 0.0)).xyz);
	ROUGHNESS = 0.95;
	BACKLIGHT = c * glow;
}
