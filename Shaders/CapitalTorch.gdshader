// Small lights: torches in the host, and burning stones on their way into the city with a tail behind them.
// The size of a stone is how far it flies. Custom data of a torch: shade, marches. Of a stone: how much higher it lands (in 60 units), how far behind it is, nothing, when it starts.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, skip_vertex_transform;

uniform bool flies = false;
uniform float unit = 1.0;                                     // as in CapitalCommon

varying flat float strength;

void vertex() {
	vec3 at = MODEL_MATRIX[3].xyz;
	float size = length(MODEL_MATRIX[0].xyz);
	strength = 0.75 + 0.25 * sin(TIME * 9.0 + INSTANCE_CUSTOM.a * 50.0);

	if (flies) {
		float t = fract(TIME * 0.11 + INSTANCE_CUSTOM.a) * 1.9 - INSTANCE_CUSTOM.y * 0.13;
		float reach = size;
		at += MODEL_MATRIX[2].xyz * t + vec3(0.0, INSTANCE_CUSTOM.x * 60.0 * unit * t + reach * 1.5 * t * (1.0 - t), 0.0);
		strength *= step(0.0, t) * step(t, 1.0) * mix(1.3, 0.06, sqrt(INSTANCE_CUSTOM.y));
		size = mix(3.8, 1.9, INSTANCE_CUSTOM.y) * unit;
	} else {
		at.y += 0.1 * unit * sin(TIME * 5.0 + INSTANCE_CUSTOM.a * 40.0);
	}

	vec3 way = normalize(CAMERA_POSITION_WORLD - at);
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), way));
	at += (right * (UV.x - 0.5) + cross(way, right) * (UV.y - 0.5)) * size;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
}

void fragment() {
	float far = length(UV - 0.5) * 2.0;
	float core = smoothstep(0.42, 0.10, far);
	float glow = pow(max(0.0, 1.0 - far), 2.0);
	ALBEDO = (vec3(1.0, 0.62, 0.22) * core * 1.8 + vec3(1.0, 0.27, 0.05) * glow * 0.6) * strength;
}
