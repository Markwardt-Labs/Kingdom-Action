// Burnt wood and glowing coals. Vertex color B is how hot a piece is.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://Shaders/LevelThin.gdshaderinc"

global uniform float world_time;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 cold : source_color = vec4(0.035, 0.028, 0.03, 1.0);
uniform vec4 hot : source_color = vec4(1.0, 0.27, 0.04, 1.0);
uniform float energy = 5.0;

varying vec3 local;

void vertex() {
	local = VERTEX;
}

void fragment() {
	if (!IN_SHADOW_PASS && makes_way(VERTEX, FRAGCOORD.xy)) {
		discard;
	}

	float n = texture(noise_texture, local.xz * 0.9 + local.y).r;
	float m = texture(noise_texture, local.xy * 1.7 + local.z + world_time * 0.02).g;
	float breath = 0.75 + 0.25 * sin(world_time * 1.7 + n * 14.0);
	float heat = smoothstep(0.35, 0.8, m * 0.7 + n * 0.5) * COLOR.b * breath;
	ALBEDO = cold.rgb * (0.6 + n);
	ROUGHNESS = 0.95;
	EMISSION = hot.rgb * heat * energy;
	AO = COLOR.r;
}
