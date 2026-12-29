// Flags and banners. UV across and down, vertex color A how freely a part moves. Custom data: whose (0 the kingdom, 1 the Overlords), how wild, nothing, chance.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled, cull_disabled;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;

varying vec3 world;
varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	float wave = TIME * 4.0 - (UV.x * 5.0 + UV.y * 3.0) * (0.6 + own.y) + own.a * 40.0;
	VERTEX.z += sin(wave) * 0.22 * COLOR.a * (0.4 + own.y);
	VERTEX.y += sin(wave * 0.7) * 0.12 * COLOR.a * own.y;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 rim = abs(UV - 0.5) * 2.0;
	vec3 blue = mix(vec3(0.030, 0.105, 0.42), vec3(0.85, 0.55, 0.12), max(step(0.84, max(rim.x, rim.y)), 1.0 - smoothstep(0.24, 0.30, length((UV - vec2(0.5, 0.45)) * vec2(1.0, 1.6)))));
	float link = abs(length((fract(UV * vec2(1.0, 2.5)) - 0.5) * vec2(1.3, 1.0)) - 0.27);
	vec3 red = mix(vec3(0.36, 0.022, 0.018), vec3(0.012), 1.0 - smoothstep(0.06, 0.10, link));
	vec3 color = mix(blue, red, own.x);
	float torn = texture(noise_texture, UV * 0.4 + own.a).r * 0.5 + UV.y * 0.62 * step(0.5, own.x) + war * 0.10 * UV.x;

	if (torn > 0.88) {
		discard;
	}

	float fire = max(texture(war_map, on_map(world)).g, 0.35 * own.x);
	ALBEDO = color * mix(1.0, 0.7, war);
	BACKLIGHT = color * 0.35;
	ROUGHNESS = 1.0;
	EMISSION = color * 0.8 * firelight(fire, 0.0, own.a * 30.0);
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
