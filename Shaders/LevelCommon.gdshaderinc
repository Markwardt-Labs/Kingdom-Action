// Shared by all level shaders of the Founder's Vault.
// Vertex color: R baked ambient occlusion, G edge wear, B mask (by material), A random tone of the piece.

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;

uniform vec4 tint : source_color = vec4(1.0);
uniform float tone_range : hint_range(0.0, 1.0) = 0.22;      // light and dark stones
uniform float warm_range : hint_range(0.0, 1.0) = 0.35;      // large scale drift between cold and warm
uniform float edge_light : hint_range(0.0, 2.0) = 0.45;      // worn, brighter edges
uniform vec4 shade_color : source_color = vec4(0.17, 0.15, 0.30, 1.0);  // what the occluded places drift to
uniform float occlusion : hint_range(0.0, 2.0) = 1.0;
uniform vec4 cover_color : source_color = vec4(0.27, 0.33, 0.12, 1.0);  // moss or dust on what looks up
uniform float cover : hint_range(0.0, 1.0) = 0.0;
uniform float cover_low : hint_range(0.0, 1.0) = 0.55;       // how far a surface has to look up
uniform float cover_scale = 0.35;
uniform float wetness : hint_range(0.0, 1.0) = 0.0;          // runs of water, by noise
uniform float roughness_scale = 1.0;
uniform float metal_scale : hint_range(0.0, 1.0) = 0.7;

vec3 cloud(vec3 p, vec3 n) {
	// The noise from above on floors, from the side on walls, without a visible seam.
	vec3 w = abs(n);
	w /= w.x + w.y + w.z;
	return texture(noise_texture, p.zy).rgb * w.x + texture(noise_texture, p.xz).rgb * w.y + texture(noise_texture, p.xy).rgb * w.z;
}

// Everything that is painted over the texture. Returns the color, changes roughness and specular.
vec3 weather(vec3 base, vec4 color, vec3 world, vec3 normal, float height, inout float rough, out float spec) {
	vec3 big = cloud(world * 0.043, normal);
	vec3 mid = cloud(world * 0.21, normal);
	float ao = pow(clamp(color.r, 0.0, 1.0), occlusion);
	base *= tint.rgb;
	base *= 1.0 + (color.a - 0.5) * 2.0 * tone_range;
	base *= mix(vec3(0.90, 0.97, 1.10), vec3(1.10, 1.01, 0.88), clamp((big.r - 0.5) * 2.0 * warm_range + 0.5, 0.0, 1.0));
	base *= 0.82 + 0.36 * mid.g;
	float worn = color.g * smoothstep(0.25, 0.75, mid.b) * edge_light;
	base = mix(base, base * 1.55 + vec3(0.035), clamp(worn, 0.0, 1.0));
	float up = smoothstep(cover_low, min(cover_low + 0.35, 1.0), normal.y + (mid.r - 0.5) * 0.35);
	float where = smoothstep(0.42, 0.62, cloud(world * cover_scale, normal).r + (1.0 - ao) * 0.22 + (0.5 - height) * 0.12);
	float covered = up * where * cover;
	base = mix(base, cover_color.rgb * (0.65 + 0.7 * mid.b), covered);
	rough = mix(rough * roughness_scale, 0.96, covered);
	float wet = wetness * smoothstep(0.35, 0.65, cloud(world * vec3(0.32, 0.06, 0.32), normal).g + (0.5 - height) * 0.4);
	base *= 1.0 - 0.38 * wet;
	rough = mix(rough, 0.16, wet * 0.8);
	spec = mix(0.42, 0.6, wet) * mix(0.35, 1.0, ao);
	base *= mix(shade_color.rgb, vec3(1.0), ao);
	return base;
}
