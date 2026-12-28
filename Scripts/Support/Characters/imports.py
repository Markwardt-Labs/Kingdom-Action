"""Writes the import settings of models and textures of characters that have none yet, or of all of them with --force.

Run by Scripts/BuildCharacters.cs after building and before Godot imports."""
import glob
import os
import sys

root = os.path.abspath(f"{os.path.dirname(os.path.abspath(__file__))}/../../..")

texture = '''[remap]

importer="texture"
type="CompressedTexture2D"

[deps]

source_file="res://%s"

[params]

compress/mode=2
compress/high_quality=%s
compress/lossy_quality=0.7
compress/hdr_compression=1
compress/normal_map=%d
compress/channel_pack=0
mipmaps/generate=true
mipmaps/limit=-1
roughness/mode=0
roughness/src_normal=""
process/fix_alpha_border=true
process/premult_alpha=false
process/normal_map_invert_y=false
process/size_limit=0
detect_3d/compress_to=0
'''

scene = '''[remap]

importer="scene"
importer_version=1
type="PackedScene"

[deps]

source_file="res://%s"

[params]

nodes/root_type=""
nodes/root_name=""
nodes/apply_root_scale=true
nodes/root_scale=1.0
nodes/import_as_skeleton_bones=false
nodes/use_node_type_suffixes=false
nodes/use_name_suffixes=false
meshes/ensure_tangents=false
meshes/generate_lods=true
meshes/create_shadow_meshes=true
meshes/light_baking=0
meshes/lightmap_texel_size=0.2
meshes/force_disable_compression=false
skins/use_named_skins=true
animation/import=true
animation/fps=30
animation/trimming=false
animation/remove_immutable_tracks=false
animation/import_rest_as_RESET=false
import_script/path=""
materials/extract=0
materials/extract_format=0
materials/extract_path=""
_subresources={}
gltf/naming_version=2
gltf/embedded_image_handling=0
'''


def settings(path):
    """What Godot has to know about a file, or None if it needs nothing."""
    name = os.path.relpath(path, root)
    if path.endswith((".webp", ".jpg", ".png")):
        is_normal = path.rsplit(".", 1)[0].endswith("_N")
        return texture % (name, "false" if is_normal else "true", 1 if is_normal else 0)
    return scene % name if path.endswith(".glb") else None


def main():
    count = 0
    for path in sorted(glob.glob(f"{root}/Assets/Characters/*/*") + glob.glob(f"{root}/Assets/Animations/*.glb")):
        text = settings(path)
        if text and ("--force" in sys.argv or not os.path.exists(f"{path}.import")):
            with open(f"{path}.import", "w") as file:
                file.write(text)
            count += 1
    print(count, "import files written")


main()
