// Trees, bushes, rocks and sheep around the capital. Vertex color: paint. Custom data: two shades, nothing, chance.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;

varying vec3 world;
varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	VERTEX.x += sin(TIME * 1.3 + own.a * 40.0 + VERTEX.y * 0.6) * VERTEX.y * 0.012;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 at = world - home;
	vec3 color = paint(COLOR.rgb) * mix(vec3(0.72, 0.84, 0.80), vec3(1.34, 1.18, 0.86), own.x) * mix(0.85, 1.12, own.y);
	color *= 0.72 + 0.56 * texture(noise_texture, at.xz * 0.19 + at.y * 0.13).r;
	float gray = dot(color, vec3(0.3, 0.59, 0.11));
	color = mix(color, mix(color, gray * vec3(1.0, 0.74, 0.55), 0.65) * 0.50, war);
	float fire = texture(war_map, on_map(world)).g;
	ALBEDO = color;
	ROUGHNESS = 1.0;
	EMISSION = (color * 1.5 + 0.008) * firelight(fire, max(at.y - 40.0, 0.0), own.a * 30.0);
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
