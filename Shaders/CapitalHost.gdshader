// The army before the walls. Vertex color: paint, and in A how much a part moves with the arms. Custom data: shade, whether they march
// (each walks on by one place and starts again, which looks like a column that never ends), nothing, chance.
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform bool is_giant = false;
uniform float gap = 0.968;                                   // of the column, in the size of one of them

varying vec3 world;
varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	float pace = (is_giant ? 0.9 : 5.0) * (0.85 + 0.3 * own.a);
	float beat = world_time * pace + own.a * 40.0;
	float arm = COLOR.a;
	float shoulder = is_giant ? 0.74 : 0.46;

	if (is_giant) {
		float swing = (0.5 + 0.5 * sin(beat)) * 0.55 * arm;
		vec2 off = VERTEX.yz - vec2(shoulder, 0.0);
		VERTEX.yz = vec2(shoulder, 0.0) + mat2(vec2(cos(swing), sin(swing)), vec2(-sin(swing), cos(swing))) * off;
		VERTEX.x += sin(beat * 0.5) * 0.022 * VERTEX.y;
		VERTEX.z += sin(beat + 0.6) * 0.030 * VERTEX.y;
	} else if (own.y > 0.5) {
		VERTEX.z += fract(world_time * 0.62) * gap;
		VERTEX.y += abs(sin(world_time * 0.62 * 6.283 + own.a * 6.0)) * 0.04;
		VERTEX.x += sin(world_time * 0.62 * 6.283 + own.a * 6.0) * 0.02;
	} else {
		VERTEX.y += max(0.0, sin(beat)) * 0.10 + arm * (0.10 + 0.14 * sin(beat + 0.8));
		VERTEX.x += sin(beat * 0.43) * 0.05;
	}

	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 at = landed(world);
	vec3 color = paint(COLOR.rgb) * mix(0.65, 1.25, own.x);
	float fire = max(texture(war_map, on_map(world)).g, is_giant ? 0.5 : 0.55);
	ALBEDO = color;
	ROUGHNESS = 0.9;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = (color * 1.5 + 0.03 * edge) * firelight(fire, 0.0, own.a * 30.0);
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
