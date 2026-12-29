// A column of smoke: a tall card that faces the eye, widens on its way up and leans with the wind. The size is how wide it is, the turn how high
// (in 20 sizes). Custom data: 0 the smoke of a hearth or 1 of a burning street, how thick, how large, chance.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;

varying vec3 world;
varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	float size = length(MODEL_MATRIX[0].xyz);
	float tall = atan(MODEL_MATRIX[2].x, MODEL_MATRIX[2].z) * 20.0 * size;
	vec3 foot = MODEL_MATRIX[3].xyz;
	float h = UV.y;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), CAMERA_POSITION_WORLD - foot));
	vec3 at = foot + vec3(tall * 0.42 * pow(h, 1.5), tall * h, 0.0);
	at.x += sin(h * 5.0 - TIME * 0.15 + own.a * 30.0) * size * 0.35 * h;
	at += right * (UV.x - 0.5) * 2.0 * size * mix(0.40 + 1.9 * h, 0.55 + 2.1 * pow(h, 0.8), own.x);
	world = at;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
}

float thickness(vec2 uv, float seed, float wide) {
	vec2 rise = vec2(0.0, TIME * mix(0.05, 0.022, own.x));
	float a = texture(noise_texture, uv * vec2(0.20, 0.55) + seed - rise * 0.55).r;
	float b = texture(noise_texture, uv * vec2(0.52, 1.35) + seed * 1.7 - rise * 1.35 + a * 0.06).g;
	float c = texture(noise_texture, uv * vec2(1.30, 3.30) + seed * 2.3 - rise * 3.3).b;
	float x = uv.x * 2.0 - 1.0;
	return a * 0.60 + b * 0.45 + c * 0.13 - 0.10 - x * x * (0.62 + 0.25 * wide);
}

void fragment() {
	float seed = own.a * 11.0;
	float here = thickness(UV, seed, UV.y);
	float left = thickness(UV - vec2(0.12, -0.02), seed, UV.y);
	float body = smoothstep(0.18, 0.48, here) * smoothstep(0.0, 0.02, UV.y) * smoothstep(1.0, 0.45, UV.y);
	float light = clamp(0.45 + (here - left) * 2.2, 0.0, 1.0);
	vec3 hearth = mix(vec3(0.62, 0.60, 0.64), vec3(0.98, 0.90, 0.80), light);
	vec3 soot = mix(vec3(0.018, 0.014, 0.016), vec3(0.115, 0.058, 0.045), light);
	soot += vec3(1.0, 0.26, 0.05) * exp(-UV.y * 9.0) * (0.10 + 0.9 * light) * 0.75;
	ALBEDO = mix(hearth, soot, own.x);
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	float behind = -p.z / p.w + VERTEX.z;
	ALPHA = body * own.y * mix(1.0, 0.94, own.x) * mix(0.42, 1.0, own.x) * smoothstep(0.0, mix(1.0, 7.0, own.x), behind);
	vec4 air = haze(world, CAMERA_POSITION_WORLD);
	FOG = vec4(air.rgb, air.a * 0.8);
}
