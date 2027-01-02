// The river at the capital: ripples, the glow of the sky, and a mirror image of what stands beyond it, found on the screen as in LevelWater.
// UV.y runs from bank to bank.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_always;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D ripple_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform float mirror_far = 190.0;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float view_depth(vec2 uv, mat4 inverse_projection) {
	vec4 p = inverse_projection * vec4(uv * 2.0 - 1.0, texture(depth_texture, uv).r, 1.0);
	return -p.z / p.w;
}

// Follows the mirrored ray over the screen: rgb what it meets, a how sure that is.
vec4 mirrored(vec3 from, vec3 ray, mat4 projection, mat4 inverse_projection, float jitter) {
	float last = 0.0;
	for (int i = 1; i <= 26; i++) {
		float t = (float(i) + jitter) / 26.0;
		float far = (mirror_far * t * t + 0.4) * unit;
		vec3 p = from + ray * far;
		vec4 c = projection * vec4(p, 1.0);
		vec2 uv = c.xy / c.w * 0.5 + 0.5;
		if (c.w <= 0.0 || uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
			return vec4(0.0);
		}
		float behind = -p.z - view_depth(uv, inverse_projection);
		if (behind > 0.0) {
			if (behind > (far - last) * 1.5 + 6.0 * unit) {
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
	vec3 at = landed(world);
	vec2 flow = vec2(-world_time * 0.010, world_time * 0.004);
	vec3 a = texture(ripple_texture, at.xz / 26.0 - flow).rgb;
	vec3 b = texture(ripple_texture, at.xz / 11.0 + flow * 1.6 + 0.37).rgb;
	float wide = texture(noise_texture, at.xz * 0.012 + flow * 0.4).r;
	vec2 slope = ((a.xy + b.xy) - 1.0) * mix(0.05, 0.16, wide);
	vec3 up = normalize(vec3(slope.x, 1.0, slope.y));
	vec3 way = normalize(world - CAMERA_POSITION_WORLD);
	vec3 back = reflect(way, up);
	back.y = abs(back.y);
	// Low toward the horizon it mirrors the glow of the fires, higher up the dark of the smoke.
	vec3 light = horizon(turn * back) * mix(1.5, 0.45, smoothstep(0.0, 0.6, back.y)) * (0.75 + 0.5 * wide);
	vec3 calm = normalize(vec3(slope.x * 0.35, 1.0, slope.y * 0.35));
	vec4 met = mirrored(VERTEX, mat3(VIEW_MATRIX) * reflect(way, calm), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, fract(sin(dot(FRAGCOORD.xy, vec2(12.99, 78.23))) * 43758.5) * 0.8 - 0.4);
	light = mix(light, min(met.rgb, vec3(3.0)), met.a * 0.9);
	float fresnel = 0.10 + 0.90 * pow(1.0 - clamp(dot(-way, up), 0.0, 1.0), 4.0);
	vec3 deep = mix(vec3(0.030, 0.016, 0.014), vec3(0.060, 0.052, 0.058), morning) * (0.7 + 0.6 * wide);
	float fire = texture(war_map, on_map(world)).g;
	float under = view_depth(SCREEN_UV, INV_PROJECTION_MATRIX) + VERTEX.z;
	under /= unit;
	float shore = smoothstep(0.0, 5.0, under);
	vec3 color = mix(deep, light, fresnel) + firelight(fire, 0.0, at.x * 0.1) * 0.05;
	color = mix(color * 1.10 + vec3(0.01), color, shore);
	ALBEDO = color;
	ALPHA = smoothstep(0.0, 0.8, under);
	vec4 air = haze(world, CAMERA_POSITION_WORLD);
	FOG = air;
}
