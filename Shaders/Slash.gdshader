shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

// What a blade leaves behind in the air. UV.x is how old it is, UV.y how far along the blade.

uniform vec4 color : source_color = vec4(0.8, 0.85, 1.0, 1.0);

void fragment() {
	float young = 1.0 - clamp(UV.x, 0.0, 1.0);
	float along = clamp(UV.y, 0.0, 1.0);
	float edge = smoothstep(0.7, 1.0, along);
	float streak = 0.55 + 0.45 * sin(along * 46.0 + UV.x * 3.0);
	float body = along * along * along * young * young * mix(streak, 1.0, edge);
	ALBEDO = mix(color.rgb, vec3(1.0), edge * young * 0.5) * (0.7 + edge * 1.1);
	ALPHA = clamp(body * 0.6, 0.0, 1.0) * color.a * smoothstep(1.02, 0.98, along);
}
