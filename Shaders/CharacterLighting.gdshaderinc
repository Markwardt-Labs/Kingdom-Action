// The light function of the character shaders, included after the fragment function has been written.

#ifndef BARED
#define BARED 1.0
#endif

void light() {
	vec3 to_light = normalize(LIGHT);
	// Right beside a fire the skin keeps its color instead of burning out.
	vec3 lit = LIGHT_COLOR * ATTENUATION;
	float strong = max(lit.r, max(lit.g, lit.b));
	lit *= strong > 7.0 ? (7.0 + (strong - 7.0) * 0.15) / strong : 1.0;
	float nl = dot(NORMAL, to_light);
	vec3 soft = clamp((vec3(nl) + wrap) / (1.0 + wrap), 0.0, 1.0);
	soft *= soft * 0.35 + 0.65;
	DIFFUSE_LIGHT += soft * lit / PI;

	vec3 halfway = normalize(to_light + VIEW);
	float nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float nh = clamp(dot(NORMAL, halfway), 0.0, 1.0);
	float edge = pow(1.0 - nv, 5.0);
	vec3 mirror = mix(vec3(0.045), ALBEDO, METALLIC);
	vec3 bright = (mirror + (1.0 - mirror) * edge * 0.5) * min(shine(nh, max(ROUGHNESS, 0.12)), 12.0) * clamp(nl * 1.5 + 0.1, 0.0, 1.0) * 0.6;
#ifdef STRANDS
	float along = dot(strand, halfway);
	float across = sqrt(max(1.0 - along * along, 0.0));
	float facing = smoothstep(-0.2, 0.5, nl);
	bright = ((ALBEDO * 0.14 + 0.03 * sheen) * pow(across, 80.0) + (ALBEDO * 0.32 + 0.012 * sheen) * pow(across, 18.0)) * facing;
#endif
	// Light from behind catches the outline.
	float back = pow(1.0 - nv, 3.0) * clamp(0.65 - dot(to_light, VIEW), 0.0, 1.0) * clamp(nl + 0.55, 0.0, 1.0);
#ifndef MATTE
	SPECULAR_LIGHT += (bright * gloss + (ALBEDO * 0.75 + 0.06 * sheen) * back * rim * 1.1) * lit * BARED;
#endif
}
