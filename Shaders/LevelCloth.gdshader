// Torn cloth with an alpha picture that moves a little. Vertex color B is how freely it hangs (0 at the pole).
shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled, depth_prepass_alpha;

#include "res://Shaders/LevelThin.gdshaderinc"

global uniform float world_time;
uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float wind = 0.09;
uniform float cut : hint_range(0.0, 1.0) = 0.5;
uniform vec4 tint : source_color = vec4(1.0);

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float wave = sin(world_time * 1.6 + world.x * 1.7 + world.z * 1.7 + UV.y * 5.0) + 0.5 * sin(world_time * 2.9 + UV.x * 6.0 + world.x);
	VERTEX += NORMAL * wave * wind * COLOR.b * COLOR.b;
}

void fragment() {
	if (!IN_SHADOW_PASS && makes_way(VERTEX, FRAGCOORD.xy)) {
		discard;
	}

	vec4 t = texture(albedo_texture, UV);
	ALBEDO = t.rgb * tint.rgb * (0.75 + 0.5 * texture(noise_texture, UV * 0.7).g);
	ALPHA = t.a;
	ALPHA_SCISSOR_THRESHOLD = cut;
	ROUGHNESS = 0.95;
	AO = COLOR.r;
	BACKLIGHT = t.rgb * 0.25;
}
