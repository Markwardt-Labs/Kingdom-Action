shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded, shadows_disabled;

// A ring that runs outward over water or through the air.

#include "res://Shaders/Ring.gdshaderinc"

void fragment() {
	ALBEDO = color.rgb * 2.4;
	ALPHA = ring(length(UV * 2.0 - 1.0));
}
