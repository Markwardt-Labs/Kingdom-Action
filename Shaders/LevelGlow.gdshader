// The burning sky seen through a hole in a vault: drifting clouds of red and violet light.
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;

global uniform float world_time;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 low : source_color = vec4(0.10, 0.03, 0.12, 1.0);
uniform vec4 high : source_color = vec4(1.0, 0.33, 0.10, 1.0);
uniform float energy = 1.6;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float a = texture(noise_texture, world.xz * 0.06 + world_time * 0.010).r;
	float b = texture(noise_texture, world.xz * 0.17 - world_time * 0.014).g;
	ALBEDO = mix(low.rgb, high.rgb, smoothstep(0.25, 0.9, a * 0.7 + b * 0.5)) * energy;
}
