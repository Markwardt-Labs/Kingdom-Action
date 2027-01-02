// The light every character is drawn in: soft wrapped shading with a warm edge between light and shadow, glossy highlights and a rim from lights behind.

uniform vec3 wrap = vec3(0.3);
uniform float gloss = 1.0;
uniform float rim = 1.0;
// The cool light of a dark place along the upper outline of whoever stands in it, set by the air.
global uniform vec3 figure_edge;
instance uniform vec4 flash : source_color = vec4(0.0);
instance uniform float vanish : hint_range(0.0, 1.0) = 0.0;
instance uniform float thinned : hint_range(0.0, 1.0) = 0.0;
instance uniform vec4 ember : source_color = vec4(1.0, 0.35, 0.05, 1.0);

varying vec3 strand;

#ifdef STRANDS
// How much of the light's own color the shine of the strands has, the rest is their own.
uniform float sheen : hint_range(0.0, 1.0) = 1.0;
#else
#define sheen 1.0
#endif

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float cloud(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Burns a character away for the vanish value and returns how brightly the edge of the hole glows.
float burn(vec3 place, vec2 screen, bool is_shadow) {
	// Whoever stands right before the camera thins out in a fine pattern.
	if (thinned > 0.0 && !is_shadow && fract(52.9829189 * fract(dot(floor(screen), vec2(0.06711056, 0.00583715)))) < thinned) {
		discard;
	}

	if (vanish <= 0.0) {
		return 0.0;
	}

	float n = cloud(place * 9.0) * 0.65 + cloud(place * 23.0) * 0.35;
	float left = n - vanish * 1.1 + 0.05;
	if (left < 0.0) {
		discard;
	}

	return 1.0 - smoothstep(0.0, 0.09, left);
}

// What a blow lights a body up with. It is strongest along the outline and keeps the colors below, or the body would become a flat shape.
vec3 flare(vec3 color, float facing) {
	float away = 1.0 - clamp(facing, 0.0, 1.0);
	return flash.rgb * flash.a * (0.05 + color * 0.8 + away * away * 1.2);
}

// Lifts a body off what is behind it where no lamp does.
vec3 outline(vec3 color, vec3 normal, vec3 view, mat4 inverse_view) {
	float away = 1.0 - clamp(dot(normal, view), 0.0, 1.0);
	float up = clamp((inverse_view * vec4(normal, 0.0)).y * 0.6 + 0.5, 0.0, 1.0);
	return figure_edge * (color + 0.04) * (away * away * up * rim);
}

// A normal map laid over the surface without needing tangents in the mesh.
vec3 bend(vec3 normal, vec3 vertex, vec2 uv, vec3 map, float depth) {
	vec3 m = map * 2.0 - 1.0;
	// Compressed maps only keep two of the three parts.
	m.z = sqrt(max(0.0, 1.0 - dot(m.xy, m.xy)));
	m.xy *= depth;
	vec3 px = dFdx(vertex);
	vec3 py = dFdy(vertex);
	vec2 ux = dFdx(uv);
	vec2 uy = dFdy(uv);
	vec3 across = cross(py, normal);
	vec3 up = cross(normal, px);
	vec3 t = across * ux.x + up * uy.x;
	vec3 b = -(across * ux.y + up * uy.y);
	float size = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-20));
	return normalize(t * size * m.x + b * size * m.y + normal * m.z);
}

float shine(float nh, float roughness) {
	float a = roughness * roughness;
	float d = nh * nh * (a * a - 1.0) + 1.0;
	return a * a / (PI * d * d);
}
