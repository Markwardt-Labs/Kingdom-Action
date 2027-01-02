shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// A flame that always faces the camera, painted out of rising noise.
global uniform float world_time;
uniform vec3 core : source_color = vec3(1.0, 0.78, 0.36);
uniform vec3 body : source_color = vec3(1.0, 0.3, 0.03);
uniform vec3 tail : source_color = vec3(0.65, 0.06, 0.01);
uniform float energy = 1.7;
uniform float speed = 1.0;
instance uniform float seed = 0.0;
instance uniform float strength = 1.0;

varying float far;
varying float large;

// Of whole numbers and exact: in fractions, neighboring cells disagree about their shared corner and leave straight edges.
float hash(vec2 p) {
	uvec2 q = uvec2(ivec2(p)) * uvec2(1597334673u, 3812015801u);
	uint n = (q.x ^ q.y) * 1597334673u;
	return float(n >> 8u) / 16777216.0;
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	// Turns with the camera around its own upright axis.
	vec3 to_eye = CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz;
	vec3 ahead = normalize(vec3(to_eye.x, to_eye.y * 0.35, to_eye.z));
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), ahead));
	vec3 up = normalize(cross(ahead, side));
	float size = length(MODEL_MATRIX[1].xyz);
	float wide = length(MODEL_MATRIX[0].xyz);
	vec3 place = MODEL_MATRIX[3].xyz + side * VERTEX.x * wide + up * VERTEX.y * size + ahead * 0.08 * size;
	vec4 seen = VIEW_MATRIX * vec4(place, 1.0);
	far = length(seen.xyz);
	large = clamp(size, 1.0, 2.0);
	POSITION = PROJECTION_MATRIX * seen;
}

void fragment() {
	float x = (UV.x - 0.5) * 2.0;
	float y = 1.0 - UV.y;
	float t = world_time * speed + seed * 17.0;
	float slow = noise(vec2(x * 1.4 + seed * 9.0, y * 1.6 - t * 1.5));
	float fast = noise(vec2(x * 3.6 - seed * 5.0, y * 3.4 - t * 3.1));
	float lick = (slow - 0.5) * 1.1 + (fast - 0.5) * 0.5;
	float bent = x + lick * y * 0.75;
	float wide = mix(0.52, 0.04, pow(clamp(y, 0.0, 1.0), 0.75)) * smoothstep(-0.08, 0.16, y);
	float inside = 1.0 - abs(bent) / max(wide, 0.001);
	float tall = 1.0 - smoothstep(0.35, 0.98, y + (0.5 - slow) * 0.55);
	float heat = clamp(inside, 0.0, 1.0) * tall * strength;
	// Right before the camera the coarse noise is one smooth blob, so finer tongues show there.
	float near = 1.0 - smoothstep(2.5, 8.0, far);
	float strands = noise(vec2(bent * 9.0 + seed * 3.0, y * 4.5 - t * 3.6)) * 0.65 + noise(vec2(bent * 19.0 - seed * 7.0, y * 9.0 - t * 5.2)) * 0.35;
	heat *= mix(1.0, smoothstep(0.1, 0.75, strands) * 0.75 + 0.25, near);
	float glow = exp(-dot(vec2(x * 1.7, (y - 0.3) * 2.2), vec2(x * 1.7, (y - 0.3) * 2.2)) * 2.4) * 0.12 * strength;
	vec3 color = mix(tail, body, smoothstep(0.05, 0.4, heat));
	color = mix(color, core, smoothstep(0.42, 0.95, heat * (1.15 - y * 0.55)));
	float edge = smoothstep(0.0, 0.05, 0.5 - abs(UV.x - 0.5)) * smoothstep(0.0, 0.06, 1.0 - UV.y) * smoothstep(0.0, 0.05, UV.y);
	ALBEDO = (color * smoothstep(0.02, 0.35, heat) * energy * mix(1.0, 0.7, near) + body * glow) * edge * smoothstep(0.9, 2.2 * large, far);  // nobody looks through a fire that is right before the lens
}
