// The land around the capital: a picture near the city, vertex paint beyond it (A how much of it is rock). War burns and tramples it.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D land_texture : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D rock_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;       // R scorched, G firelight, B trampled

varying vec3 world;
varying vec3 direction;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	direction = NORMAL;
}

void fragment() {
	vec3 at = world - home;
	vec2 uv = on_map(world);
	vec2 rim = smoothstep(vec2(0.0), vec2(0.09), uv) * smoothstep(vec2(0.0), vec2(0.09), 1.0 - uv);
	float inside = rim.x * rim.y;
	vec3 w = pow(abs(normalize(direction + vec3(0.0, 0.0001, 0.0))), vec3(3.0));
	w /= w.x + w.y + w.z;
	vec3 p = at / 150.0;
	vec3 rock = texture(rock_texture, vec2(p.z, -p.y)).rgb * w.x + texture(rock_texture, p.xz).rgb * w.y + texture(rock_texture, vec2(p.x, -p.y)).rgb * w.z;
	vec3 cloud = texture(noise_texture, at.xz * 0.013).rgb;
	vec3 fine = texture(noise_texture, at.xz * 0.11).rgb;
	// Turned against each other, so that nobody sees them repeat.
	float wide = texture(noise_texture, mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * at.xz * 0.0041).b;
	float middle = texture(noise_texture, mat2(vec2(0.45, 0.89), vec2(-0.89, 0.45)) * at.xz * 0.0173).r;
	vec3 far = paint(COLOR.rgb) * mix(0.50 + 0.55 * wide + 0.45 * middle, dot(rock, vec3(0.3, 0.59, 0.11)) / 0.36, COLOR.a);
	vec3 color = mix(far, texture(land_texture, uv).rgb * (0.80 + 0.40 * fine.g), inside);
	vec3 state = texture(war_map, uv).rgb * inside;
	float gray = dot(color, vec3(0.3, 0.59, 0.11));
	vec3 dead = mix(vec3(gray) * vec3(0.72, 0.52, 0.40), color * vec3(0.55, 0.42, 0.34), 0.35);
	vec3 burnt = mix(dead, vec3(0.020, 0.016, 0.015) + gray * 0.10, smoothstep(0.55, 0.95, state.r * (0.55 + 0.9 * cloud.r)));
	burnt = mix(burnt, vec3(0.058, 0.038, 0.027) * (0.6 + 0.8 * fine.b), state.b * 0.75);
	ALBEDO = mix(color, mix(dead, burnt, inside), war);
	ROUGHNESS = 1.0;
	EMISSION = (ALBEDO * 1.6 + 0.012) * firelight(state.g, 0.0, at.x * 0.13 + at.z * 0.09);
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
