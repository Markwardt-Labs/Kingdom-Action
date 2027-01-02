shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled, fog_disabled;

// A pillar of light around the vertical: bright where it is looked through the most, with streaks that run up along it.

global uniform float world_time;
uniform vec4 color : source_color = vec4(0.7, 0.45, 1.0, 1.0);
instance uniform float strength = 0.0;
uniform float speed = 1.6;

float noise(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

float smooth_noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float low = mix(noise(vec2(mod(i.x, 24.0), i.y)), noise(vec2(mod(i.x + 1.0, 24.0), i.y)), f.x);
	float high = mix(noise(vec2(mod(i.x, 24.0), i.y + 1.0)), noise(vec2(mod(i.x + 1.0, 24.0), i.y + 1.0)), f.x);
	return mix(low, high, f.y);
}

void fragment() {
	// The side of a cylinder has only the upper half of the texture.
	float along = UV.y * 2.0;
	float facing = abs(dot(normalize(NORMAL), normalize(VIEW)));
	float core = pow(facing, 2.2);
	float streak = smooth_noise(vec2(UV.x * 24.0, along * 5.0 + world_time * speed)) * 0.7 + smooth_noise(vec2(UV.x * 24.0 + 7.0, along * 13.0 + world_time * speed * 2.3)) * 0.5;
	float ends = smoothstep(0.0, 0.16, along) * smoothstep(1.0, 0.7, along);
	ALBEDO = mix(color.rgb, vec3(1.0), core * 0.35) * (0.35 + streak * 1.5) * 1.6;
	ALPHA = clamp(core * ends * strength, 0.0, 1.0);
}
