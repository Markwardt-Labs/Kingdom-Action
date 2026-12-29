"""The materials of the capital, and how Godot is to import its files."""
import json
import os

import imports as options
import materials as other
from vault_core import ROOT

OUT = os.path.join(ROOT, "Assets", "Capital")
HOME = "res://Assets/Capital/"
NOISE = "res://Assets/Vault/Textures/Noise.png"
WAR = {"war_map": HOME + "War.png"}
VAULT = "res://Assets/Vault/Textures/"
MATERIALS = {
    "Land": ("CapitalLand", {"land_texture": HOME + "Land.png", "rock_texture": VAULT + "Mountain.jpg", "noise_texture": NOISE, **WAR}),
    "Water": ("CapitalWater", {"ripple_texture": VAULT + "Ripples_n.png", "noise_texture": NOISE, **WAR}),
    "Town": ("CapitalTown", {"noise_texture": NOISE, **WAR}),
    "Vessel": ("CapitalTown", {"noise_texture": NOISE, "floats": True, **WAR}),
    "Sails": ("CapitalTown", {"noise_texture": NOISE, "turns": True, **WAR}),
    "Growth": ("CapitalGrowth", {"noise_texture": NOISE, **WAR}),
    "Host": ("CapitalHost", {**WAR}),
    "Giant": ("CapitalHost", {"is_giant": True, **WAR}),
    "Flag": ("CapitalFlag", {"noise_texture": NOISE, **WAR}),
    "Bird": ("CapitalBird", {}),
    "Blaze": ("CapitalBlaze", {"noise_texture": NOISE}),
    "Torch": ("CapitalTorch", {}),
    "Shot": ("CapitalTorch", {"flies": True}),
    "Smoke": ("CapitalSmoke", {"noise_texture": NOISE}),
    "Heaven": ("CapitalHeaven", {"noise_texture": NOISE}),
}


def materials():
    os.makedirs(os.path.join(OUT, "Materials"), exist_ok=True)
    for name, (shader, values) in MATERIALS.items():
        externals = []
        lines = [f"shader_parameter/{k} = {other.text(v, externals)}" for k, v in values.items()]
        out = ['[gd_resource type="ShaderMaterial" format=3]', "", f'[ext_resource type="Shader" path="res://Shaders/{shader}.gdshader" id="1"]']
        out += [f'[ext_resource type="Texture2D" path="{p}" id="{i + 2}"]' for i, p in enumerate(externals)]
        out += ["", "[resource]", "render_priority = 0", 'shader = ExtResource("1")'] + lines
        with open(os.path.join(OUT, "Materials", name + ".tres"), "w") as file:
            file.write("\n".join(out) + "\n")


def imports():
    path = os.path.join(OUT, "Highcrown.glb")
    made = {m: {"use_external/enabled": True, "use_external/path": f"{HOME}Materials/{m}.tres"} for m in options.material_names(path)}
    count = options.change(path + ".import", {"meshes/ensure_tangents": "false", "meshes/force_disable_compression": "true", "meshes/generate_lods": "false", "meshes/create_shadow_meshes": "false"}, json.dumps({"materials": made}, indent=0))
    for name in ("Land.png", "War.png"):
        count += options.change(os.path.join(OUT, name + ".import"), {"compress/mode": 2, "compress/high_quality": "true", "mipmaps/generate": "true", "detect_3d/compress_to": 0})
    print(count, "import files changed")
