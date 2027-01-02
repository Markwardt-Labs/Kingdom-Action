// A fire far away: an upright card that always faces the eye, with licking flames. Custom data: shade, two for nothing, chance.
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled, skip_vertex_transform;

global uniform float world_time;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;

varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;
	float size = length(MODEL_MATRIX[0].xyz);
	vec3 foot = MODEL_MATRIX[3].xyz;
	vec3 right = normalize(cross(vec3(0.0, 1.0, 0.0), CAMERA_POSITION_WORLD - foot));
	float lean = sin(world_time * 1.7 + own.a * 30.0) * 0.10 + 0.12;
	vec3 at = foot + right * ((UV.x - 0.5) * size * 0.95 + lean * UV.y * UV.y * size) + vec3(0.0, UV.y * size * 1.35, 0.0);
	// A little toward the eye, or the house it burns on would hide its foot.
	at += normalize(CAMERA_POSITION_WORLD - foot) * size * 0.35;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
}

void fragment() {
	float seed = own.a * 17.0;
	float a = texture(noise_texture, vec2(UV.x * 0.30 + seed, UV.y * 0.22 - world_time * 0.30)).r;
	float b = texture(noise_texture, vec2(UV.x * 0.80 + seed * 0.7, UV.y * 0.50 - world_time * 0.55)).g;
	float x = UV.x * 2.0 - 1.0 + (a - 0.5) * 1.9 * UV.y;
	float tongues = 0.5 + 0.5 * sin(UV.x * 13.0 + seed * 5.0 + (b - 0.5) * 5.0 + world_time * 1.3);
	float body = (a * 0.75 + b * 0.75) * (1.0 - x * x) - UV.y * (0.62 + 0.55 * tongues) + 0.06;
	float rim = smoothstep(0.0, 0.16, UV.x) * smoothstep(0.0, 0.16, 1.0 - UV.x) * smoothstep(0.0, 0.12, UV.y);
	float flame = smoothstep(0.05, 0.75, body) * rim;
	vec2 far = (UV - vec2(0.5, 0.30)) * vec2(2.0, 1.5);
	float glow = pow(max(0.0, 1.0 - dot(far, far)), 2.0) * 0.13;
	vec3 color = mix(vec3(0.85, 0.10, 0.015), vec3(1.0, 0.42, 0.08), smoothstep(0.10, 0.55, flame));
	color = mix(color, vec3(1.0, 0.70, 0.28), smoothstep(0.70, 1.0, flame));
	ALBEDO = color * flame * 0.72 + vec3(1.0, 0.24, 0.05) * glow * (0.85 + 0.15 * sin(world_time * 6.0 + seed));
}
