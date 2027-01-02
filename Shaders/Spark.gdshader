shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// A soft round dot in the particle's color, for embers and motes of light, or a streak along the way it flies.
uniform float energy = 3.0;
uniform vec4 color : source_color = vec4(1.0);
uniform float stretch = 1.0;

void vertex() {
	vec3 side = normalize(INV_VIEW_MATRIX[0].xyz);
	vec3 up = normalize(INV_VIEW_MATRIX[1].xyz);
	vec3 place = MODEL_MATRIX[3].xyz;
	if (stretch > 1.0) {
		up = normalize(MODEL_MATRIX[1].xyz);
		vec3 across = cross(up, CAMERA_POSITION_WORLD - place);
		side = length(across) > 0.0001 ? normalize(across) : side;
	}
	mat4 turned = mat4(vec4(side * length(MODEL_MATRIX[0].xyz), 0.0), vec4(up * length(MODEL_MATRIX[1].xyz) * stretch, 0.0), vec4(normalize(INV_VIEW_MATRIX[2].xyz), 0.0), vec4(place, 1.0));
	MODELVIEW_MATRIX = VIEW_MATRIX * turned;
}

void fragment() {
	float d = length(UV - 0.5) * 2.0;
	float dot_ = smoothstep(1.0, 0.0, d);
	ALBEDO = COLOR.rgb * COLOR.a * color.rgb * energy * dot_ * dot_;
}
