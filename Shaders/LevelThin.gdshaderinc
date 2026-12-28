// For what no wall keeps the camera away from: it dissolves in a fine pattern as it gets too close, but keeps its shadow.

uniform float near_fade = 2.5;                               // from which distance on it makes way for the camera

bool makes_way(vec3 view_place, vec2 pixel) {
	float closeness = 1.0 - smoothstep(near_fade * 0.45, near_fade, length(view_place));
	return fract(52.9829189 * fract(dot(floor(pixel), vec2(0.06711056, 0.00583715)))) < closeness;
}
