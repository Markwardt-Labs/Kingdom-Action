// Dark clear water: what lies under it shows through and fades with depth, two layers of ripples, and a mirror
// image of what stands around it, found on the screen (Godot has no reflections of its own on transparent things).
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled, depth_draw_always;

global uniform float world_time;
uniform sampler2D ripple_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec4 shallow_color : source_color = vec4(0.42, 0.62, 0.62, 1.0);
uniform vec4 deep_color : source_color = vec4(0.07, 0.17, 0.18, 1.0);
uniform float clear_depth = 0.6;                              // meters of water until only the deep color is left
uniform float ripple_meters = 3.2;
uniform float ripple_speed = 0.025;
uniform float ripple_depth : hint_range(0.0, 2.0) = 0.45;
uniform float bend = 0.03;
uniform float rough : hint_range(0.0, 1.0) = 0.06;
uniform float mirror : hint_range(0.0, 2.0) = 1.0;            // strength of the reflection of what is on the screen
uniform float mirror_far = 26.0;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, -1.0);
}

float view_depth(vec2 uv, mat4 inverse_projection) {
	vec4 p = inverse_projection * vec4(uv * 2.0 - 1.0, texture(depth_texture, uv).r, 1.0);
	return -p.z / p.w;
}

// Follows the mirrored ray over the screen: rgb what it meets, a how sure that is.
vec4 mirrored(vec3 from, vec3 ray, mat4 projection, mat4 inverse_projection, float jitter) {
	float last = 0.0;
	for (int i = 1; i <= 22; i++) {
		float t = (float(i) + jitter) / 22.0;
		float far = mirror_far * t * t + 0.05;
		vec3 p = from + ray * far;
		vec4 c = projection * vec4(p, 1.0);
		vec2 uv = c.xy / c.w * 0.5 + 0.5;
		if (c.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			return vec4(0.0);
		}
		float behind = -p.z - view_depth(uv, inverse_projection);
		if (behind > 0.0) {
			if (behind > (far - last) * 1.5 + 0.6) {
				last = far;
				continue;                       // passes behind something that stands in front
			}
			float a = last, b = far;
			for (int k = 0; k < 5; k++) {
				float m = (a + b) * 0.5;
				vec3 q = from + ray * m;
				vec4 d = projection * vec4(q, 1.0);
				uv = d.xy / d.w * 0.5 + 0.5;
				if (-q.z - view_depth(uv, inverse_projection) > 0.0) {
					b = m;
				} else {
					a = m;
				}
			}
			vec2 rim = smoothstep(vec2(0.0), vec2(0.12), uv) * smoothstep(vec2(0.0), vec2(0.12), 1.0 - uv);
			return vec4(textureLod(screen_texture, uv, 1.0).rgb, rim.x * rim.y * (1.0 - t * t * 0.5));
		}
		last = far;
	}
	return vec4(0.0);
}

void fragment() {
	vec2 uv = world.xz / ripple_meters;
	vec3 a = texture(ripple_texture, uv + world_time * ripple_speed * vec2(1.0, 0.6)).rgb;
	vec3 b = texture(ripple_texture, uv * 1.7 + vec2(0.4, 0.1) - world_time * ripple_speed * vec2(0.7, 1.1)).rgb;
	vec3 r = (a + b) * 0.5;
	vec3 cloud = texture(noise_texture, world.xz * 0.05 + world_time * 0.004).rgb;
	float calm = mix(0.35, 1.0, cloud.r);
	vec2 slope = (r.xy * 2.0 - 1.0) * calm;
	vec3 up = normalize((VIEW_MATRIX * vec4(slope.x * ripple_depth, 1.0, -slope.y * ripple_depth, 0.0)).xyz);
	NORMAL = up;
	vec2 shift = slope * bend;
	float here = -VERTEX.z;
	float under = view_depth(SCREEN_UV + shift, INV_PROJECTION_MATRIX) - here;
	if (under < 0.0) {
		shift = vec2(0.0);
		under = view_depth(SCREEN_UV, INV_PROJECTION_MATRIX) - here;
	}
	float murk = 1.0 - exp(-max(under, 0.0) / clear_depth);
	vec3 seen = textureLod(screen_texture, SCREEN_UV + shift, murk * 2.0).rgb;
	float edge = smoothstep(0.0, 0.05, under);
	vec3 deep = deep_color.rgb * (0.6 + 0.8 * cloud.g);
	float facing = clamp(dot(up, VIEW), 0.0, 1.0);
	float fresnel = 0.03 + 0.97 * pow(1.0 - facing, 5.0);
	vec3 smoother = normalize((VIEW_MATRIX * vec4(slope.x * ripple_depth * 0.35, 1.0, -slope.y * ripple_depth * 0.35, 0.0)).xyz);
	vec4 met = mirrored(VERTEX, reflect(-VIEW, smoother), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, fract(sin(dot(FRAGCOORD.xy, vec2(12.99, 78.23))) * 43758.5) * 0.8 - 0.4);
	float share = clamp((0.30 + fresnel) * mirror, 0.0, 1.0) * met.a;
	ALBEDO = deep * murk;
	EMISSION = seen * mix(vec3(1.0), shallow_color.rgb, edge) * (1.0 - murk) * (1.0 - share) + min(met.rgb, vec3(4.0)) * share * edge;
	ROUGHNESS = rough;
	SPECULAR = 0.65;
	METALLIC = 0.0;
	ALPHA = edge;
}
