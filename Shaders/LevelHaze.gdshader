// Smoke columns and valley mist that take the light of the scene. Vertex color: R how dark, G glow of fire from below, B density.
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled, specular_disabled, diffuse_lambert_wrap;

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec4 color : source_color = vec4(0.42, 0.38, 0.44, 1.0);
uniform vec4 glow_color : source_color = vec4(1.0, 0.28, 0.06, 1.0);
uniform vec2 scale = vec2(0.5, 0.28);
uniform vec2 drift = vec2(0.004, -0.018);
uniform float density : hint_range(0.0, 1.0) = 0.85;

void fragment() {
	vec2 uv = UV * scale + TIME * drift + COLOR.a * 7.3;
	float a = texture(noise_texture, uv).r;
	float b = texture(noise_texture, uv * 2.7 + TIME * drift * 0.8).g;
	float cloud = a * 0.7 + b * 0.42;
	float body = smoothstep(0.32, 0.85, cloud * (0.45 + COLOR.b));
	ALBEDO = color.rgb * mix(1.0, 0.45, COLOR.r) * (0.6 + 0.8 * b);
	EMISSION = glow_color.rgb * COLOR.g * (0.3 + cloud) * 0.6;
	NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	ROUGHNESS = 1.0;
	ALPHA = body * COLOR.b * density;
}
