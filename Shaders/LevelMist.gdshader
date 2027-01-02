// Sheets of mist that hide the depth: slow clouds, soft where something stands in them and near the eye.
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;

global uniform float world_time;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_texture : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec4 color : source_color = vec4(0.10, 0.14, 0.30, 1.0);
uniform vec4 light_color : source_color = vec4(0.36, 0.30, 0.52, 1.0);
uniform float density : hint_range(0.0, 1.0) = 0.75;
uniform float meters = 46.0;
uniform float speed = 0.006;
uniform float soft = 7.0;

varying vec3 world;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 uv = world.xz / meters + world.y * 0.13;
	float a = texture(noise_texture, uv + world_time * speed * vec2(1.0, 0.35)).r;
	float b = texture(noise_texture, uv * 2.3 - world_time * speed * vec2(0.6, 1.0)).g;
	float cloud = smoothstep(0.18, 0.85, a * 0.65 + b * 0.45);
	vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_texture, SCREEN_UV).r, 1.0);
	float gap = -p.z / p.w + VERTEX.z;
	ALBEDO = mix(color.rgb, light_color.rgb, cloud * cloud);
	ALPHA = density * mix(0.35, 1.0, cloud) * smoothstep(0.0, soft, gap) * smoothstep(1.5, 9.0, -VERTEX.z) * COLOR.b;
}
