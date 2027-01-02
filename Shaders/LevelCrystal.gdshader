// The Heartquake: dark crystal with veins of violet and cyan light at several depths. Set energy to 0 for the drained stone.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

global uniform float world_time;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 body : source_color = vec4(0.16, 0.05, 0.30, 1.0);
uniform vec4 violet : source_color = vec4(0.62, 0.20, 1.0, 1.0);
uniform vec4 cyan : source_color = vec4(0.18, 0.85, 1.0, 1.0);
uniform float energy = 1.5;
uniform float pulse = 0.35;
uniform float vein_scale = 5.0;

varying vec3 local;
varying vec3 local_normal;
varying vec3 local_eye;

void vertex() {
	local = VERTEX;
	local_normal = NORMAL;
	local_eye = (inverse(MODEL_MATRIX) * vec4(CAMERA_POSITION_WORLD, 1.0)).xyz;
}

vec3 hash(vec3 p) {
	p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6)));
	return fract(sin(p) * 43758.5453);
}

// Distance to the walls between random cells: the veins.
float vein(vec3 p) {
	vec3 cell = floor(p), f = fract(p);
	float d1 = 8.0, d2 = 8.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			for (int z = -1; z <= 1; z++) {
				vec3 g = vec3(float(x), float(y), float(z));
				float d = length(g + hash(cell + g) - f);
				if (d < d1) {
					d2 = d1;
					d1 = d;
				} else if (d < d2) {
					d2 = d;
				}
			}
		}
	}
	return d2 - d1;
}

void fragment() {
	vec3 eye = normalize(local - local_eye);
	float beat = 1.0 + pulse * sin(world_time * 1.9) * (0.6 + 0.4 * sin(world_time * 0.7));
	vec3 light = vec3(0.0);
	float line = 0.0;
	for (int i = 0; i < 3; i++) {
		vec3 p = local + eye * float(i) * 0.035;                 // deeper layers slide under the surface
		float v = vein(p * vein_scale * (1.0 + float(i) * 0.35) + float(i) * 3.7);
		float glow = exp(-v * (34.0 - float(i) * 7.0)) * (1.0 - float(i) * 0.25);
		float shift = texture(noise_texture, p.xy * 1.4 + p.z + world_time * 0.03).r;
		light += mix(violet.rgb, cyan.rgb, smoothstep(0.35, 0.65, shift + float(i) * 0.12 - 0.1)) * glow;
		line = max(line, glow);
	}
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	float core = smoothstep(0.24, 0.0, length(cross(eye, local)));
	float facet = 0.6 + 0.8 * hash(floor(normalize(local_normal) * 9.0 + 0.5)).x;
	ALBEDO = body.rgb * facet * (1.0 - 0.5 * line * step(energy, 0.01));
	EMISSION = (light * 1.1 + violet.rgb * rim * 0.35 + mix(violet.rgb, cyan.rgb, 0.35) * core * 0.22 * facet * facet) * energy * beat;
	ROUGHNESS = 0.12 + 0.15 * facet;
	SPECULAR = 0.7;
	AO = COLOR.r;
}
