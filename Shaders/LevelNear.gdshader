// Painted level surface that makes way where it comes too close to the camera: swinging blades, trees beside the path, torches on the walls.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#define NEAR
#include "res://Shaders/LevelPainted.gdshaderinc"
