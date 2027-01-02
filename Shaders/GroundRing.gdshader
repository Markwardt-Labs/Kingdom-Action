shader_type spatial;
render_mode blend_add, depth_draw_never, depth_test_disabled, cull_front, unshaded, shadows_disabled, fog_disabled;

// A ring that runs outward over the ground: a box that paints it onto whatever lies in it, so that it goes over steps and ends at an edge.

#include "res://Shaders/Ring.gdshaderinc"

uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;

void fragment() {
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	vec3 seen = behind.xyz / behind.w;
	vec3 off = (INV_VIEW_MATRIX * vec4(seen, 1.0)).xyz - MODEL_MATRIX[3].xyz;
	vec3 up = normalize(MODEL_MATRIX[1].xyz);
	float size = length(MODEL_MATRIX[1].xyz);
	float high = dot(off, up);
	float far = length(off - up * high) * 2.0 / size;
	// Not on walls, nor on whoever stands there.
	float flat_on = smoothstep(0.6, 0.85, abs(dot(normalize(cross(dFdx(seen), dFdy(seen))), mat3(VIEW_MATRIX) * up)));
	ALBEDO = color.rgb * 2.4;
	ALPHA = ring(far) * flat_on * (1.0 - smoothstep(0.12, 0.3, abs(high) - far * size * 0.05));
}
