// Small lights: torches in the host, and burning stones on their way into the city with a tail behind them.
// The size of a stone is how far it flies. Custom data of a torch: shade, marches. Of a stone: how much higher it lands (in 60 units), how far behind it is, nothing, when it starts.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, skip_vertex_transform;

global uniform float world_time;
uniform bool flies = false;
uniform float unit = 1.0;                                     // as in CapitalCommon

varying flat float strength;

vec3 flight(mat4 place, float higher, float t) {
	return place[3].xyz + place[2].xyz * t + vec3(0.0, higher * 60.0 * unit * t + length(place[0].xyz) * 1.5 * t * (1.0 - t), 0.0);
}

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	strength = 0.75 + 0.25 * sin(world_time * 9.0 + INSTANCE_CUSTOM.a * 50.0);

	vec3 way = normalize(CAMERA_POSITION_WORLD - at);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), way));
	float wide = size;

	if (flies) {
		float t = fract(world_time * 0.11 + INSTANCE_CUSTOM.a) * 1.9 - INSTANCE_CUSTOM.y * 0.13;
		strength *= step(0.0, t) * step(t, 1.0) * mix(0.95, 0.03, sqrt(INSTANCE_CUSTOM.y));
		size = mix(3.8, 1.9, INSTANCE_CUSTOM.y) * unit;
		// Twice as long as the gap to the next piece of the tail, so that the bright cores meet and it is one streak and no string of pearls.
		at = flight(MODEL_MATRIX, INSTANCE_CUSTOM.x, t);
		vec3 gone = at - flight(MODEL_MATRIX, INSTANCE_CUSTOM.x, t - 0.012);
		way = normalize(CAMERA_POSITION_WORLD - at);
		vec3 across = gone - way * dot(gone, way);
		wide = size + length(across) * 2.0;
		right = normalize(across + cross(vec3(0.0, 1.0, 0.0), way) * 0.001);
	} else {
		at.y += 0.1 * unit * sin(world_time * 5.0 + INSTANCE_CUSTOM.a * 40.0);
	}

	at += right * (UV.x - 0.5) * wide + cross(way, right) * (UV.y - 0.5) * size;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
}

void fragment() {
	float far = length(UV - 0.5) * 2.0;
	float core = smoothstep(0.42, 0.10, far);
	float glow = pow(max(0.0, 1.0 - far), 2.0);
	ALBEDO = (vec3(1.0, 0.62, 0.22) * core * 1.8 + vec3(1.0, 0.27, 0.05) * glow * 0.6) * strength;
}
