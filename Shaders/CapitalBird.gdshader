// Birds that circle around a place: the size of each is how far out it flies, its turn where on the way it begins. Vertex color A is 1 at the tips of the wings.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, skip_vertex_transform;

#include "res://Shaders/CapitalCommon.gdshaderinc"

varying vec3 world;

void vertex() {
	float reach = length(MODEL_MATRIX[0].xyz);
	float speed = 5.0 + 2.0 * INSTANCE_CUSTOM.y;
	float a = atan(MODEL_MATRIX[2].x, MODEL_MATRIX[2].z) + TIME * speed / reach;
	vec3 out_way = vec3(sin(a), 0.0, cos(a));
	vec3 ahead = vec3(cos(a), 0.0, -sin(a));
	float beat = sin(TIME * (8.0 + 3.0 * INSTANCE_CUSTOM.x) + INSTANCE_CUSTOM.a * 40.0) * smoothstep(-0.3, 0.4, sin(TIME * 0.7 + INSTANCE_CUSTOM.a * 20.0));
	vec3 p = VERTEX * 1.5;
	p.y += COLOR.a * (0.15 + 0.5 * beat);
	world = MODEL_MATRIX[3].xyz + out_way * reach + vec3(0.0, sin(a * 2.0 + INSTANCE_CUSTOM.x * 6.0) * 2.0, 0.0) + ahead * p.z + out_way * p.x + vec3(0.0, p.y, 0.0);
	VERTEX = (VIEW_MATRIX * vec4(world, 1.0)).xyz;
}

void fragment() {
	ALBEDO = vec3(0.10, 0.085, 0.09);
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
