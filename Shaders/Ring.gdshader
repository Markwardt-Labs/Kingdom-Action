shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

// A ring that runs outward over the ground.

uniform vec4 color : source_color = vec4(1.0, 0.8, 0.5, 1.0);
instance uniform float at : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	float far = length(UV * 2.0 - 1.0);
	float edge = mix(0.15, 0.95, 1.0 - pow(1.0 - at, 2.0));
	float wide = mix(0.16, 0.05, at);
	float ring = smoothstep(edge - wide, edge, far) * smoothstep(edge + 0.03, edge, far);
	float fill = smoothstep(edge, 0.0, far) * 0.18;
	ALBEDO = color.rgb * 2.4;
	ALPHA = (ring + fill) * color.a * (1.0 - at) * (1.0 - at);
}
