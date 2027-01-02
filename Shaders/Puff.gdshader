shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_lambert_wrap, specular_disabled, shadows_disabled;

// A soft cloud of dust or smoke that always faces the camera and thins out near walls.

uniform sampler2D depth_texture : hint_depth_texture, filter_nearest;
varying vec4 tone;
varying vec2 seed;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	tone = COLOR;
	seed = vec2(INSTANCE_CUSTOM.x, float(INSTANCE_ID % 17)) * 3.7;
	float turn = INSTANCE_CUSTOM.x + float(INSTANCE_ID % 11);
	mat4 face = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	mat4 spin = mat4(vec4(cos(turn), -sin(turn), 0.0, 0.0), vec4(sin(turn), cos(turn), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * face * spin * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
}

void fragment() {
	vec2 at = UV * 2.0 - 1.0;
	float far = length(at);
	float cloud = noise(at * 2.2 + seed) * 0.6 + noise(at * 5.1 - seed) * 0.4;
	// It ends before the rim of its square whatever the noise says, or straight edges would show.
	float body = smoothstep(1.0, 0.25, far + (cloud - 0.5) * 0.9) * smoothstep(1.0, 0.6, far);
	float depth = texture(depth_texture, SCREEN_UV).r;
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, depth, 1.0);
	float gap = clamp((VERTEX.z - behind.z / behind.w) * 2.2, 0.0, 1.0);
	// Lit from above by the room, or it would glow in the dark. A little cold, or the warm lamps would make it pink.
	ALBEDO = tone.rgb * vec3(1.12, 1.32, 1.42) * (0.7 + 0.5 * cloud - at.y * 0.18);
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz + vec3(0.0, 0.0, 0.6));
	ROUGHNESS = 1.0;
	ALPHA = tone.a * body * gap;
}
