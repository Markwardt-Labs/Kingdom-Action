shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// A soft round dot in the particle's color, for embers and motes of light.
uniform float energy = 3.0;

void vertex() {
	mat4 turned = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	turned *= mat4(vec4(length(MODEL_MATRIX[0].xyz), 0.0, 0.0, 0.0), vec4(0.0, length(MODEL_MATRIX[1].xyz), 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * turned;
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float dot_ = smoothstep(1.0, 0.0, d);
	ALBEDO = COLOR.rgb * COLOR.a * energy * dot_ * dot_;
}
